"""Reproduce the local ATP singles analysis: python tennis_analysis/analyze.py."""
from pathlib import Path
import re
import json
import platform
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.proportion import proportion_confint

parser = argparse.ArgumentParser(description='ATP or WTA singles analysis, 2010-2024')
parser.add_argument('--tour', choices=['atp', 'wta'], default='atp')
TOUR = parser.parse_args().tour
LABEL = TOUR.upper()
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ('tennis_analysis' if TOUR == 'atp' else 'tennis_analysis_wta')
OUT.mkdir(exist_ok=True)
DATA = ROOT / 'datasets/tennis-sackmann-archive' / TOUR
YEARS = range(2010, 2025)
for folder in ['charts', 'tables']:
    (OUT / folder).mkdir(exist_ok=True)
plt.rcParams.update({'figure.dpi': 140, 'savefig.dpi': 180,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titleweight': 'bold', 'font.size': 11})
COLORS = ['#287c9e', '#d27a41', '#5a9772', '#8c6bb1']

def savefig(name):
    plt.savefig(OUT / 'charts' / f'{name}.png', bbox_inches='tight')
    plt.savefig(OUT / 'charts' / f'{name}.svg', bbox_inches='tight')
    plt.close()

def table(df, name):
    df.to_csv(OUT / 'tables' / f'{name}.csv', index=False)

def rates(df, by, outcome):
    r = df.groupby(by, observed=True)[outcome].agg(successes='sum', n='count').reset_index()
    r['rate'] = r.successes / r.n
    r['ci_low'], r['ci_high'] = proportion_confint(r.successes, r.n, method='wilson')
    return r

def bar_rates(r, label, title, ylabel, filename, baseline=None):
    fig, ax = plt.subplots(figsize=(9, 5.4))
    x = np.arange(len(r))
    ax.bar(x, r.rate * 100, color=[COLORS[i % len(COLORS)] for i in x], width=.58)
    ax.errorbar(x, r.rate * 100,
                yerr=np.array([r.rate-r.ci_low, r.ci_high-r.rate])*100,
                fmt='none', color='#263238', capsize=5)
    for i, row in enumerate(r.itertuples()):
        ax.text(i, row.ci_high*100 + 1, f'{row.rate:.1%}\nn={row.n:,}', ha='center', fontsize=10)
    ax.set_xticks(x, r[label].astype(str))
    ax.set(title=title, ylabel=ylabel, ylim=(0, max(r.ci_high)*100+12))
    if baseline is not None:
        ax.axhline(baseline, color='#777', ls='--', label='50% reference (not strength-adjusted)')
        ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=.18)
    fig.text(.12, .01, f'{LABEL} singles, 2010–2024 | Completed matches | Error bars: 95% Wilson intervals', fontsize=9)
    fig.tight_layout(rect=(0, .035, 1, 1))
    savefig(filename)

frames = []
manifest = []
for year in YEARS:
    path = DATA / f'{TOUR}_matches_{year}.csv'
    d = pd.read_csv(path)
    d['season'] = year
    frames.append(d)
    manifest.append({'file': str(path.relative_to(ROOT)), 'rows': len(d)})
raw = pd.concat(frames, ignore_index=True)
table(pd.DataFrame(manifest), 'input_manifest')
duplicates = raw.duplicated(['tourney_id', 'match_num']).sum()
if duplicates:
    raise ValueError(f'{duplicates} duplicate match keys; inspect before analysis')

# Use standard tour events; team events, Olympics, exhibitions and NextGen have
# different selection/format structures and are excluded consistently.
level = raw.tourney_level.isin(['A', 'M', 'G', 'F'] if TOUR == 'atp' else ['I', 'P', 'PM', 'G', 'F', 'W'])
special = raw.tourney_name.str.contains('Cup|Olympics|Next.?Gen', case=False, regex=True, na=False)
standard = raw[level & ~special & raw.best_of.isin([3, 5])].copy()

def parse_score(row):
    score = str(row.score).strip()
    tokens = score.split()
    if not tokens or not all(re.fullmatch(r'\d+-\d+(?:\(\d+\))?', t) for t in tokens):
        return None
    sets = [tuple(map(int, re.match(r'(\d+)-(\d+)', t).groups())) for t in tokens]
    # Allow advantage sets and standard tie-break sets, but not unfinished sets.
    def finished(a, b):
        hi, lo = max(a,b), min(a,b)
        return (hi == 6 and lo <= 4) or (hi >= 7 and hi-lo == 2) or (hi == 7 and lo == 6)
    if not all(finished(a,b) for a,b in sets):
        return None
    need = int(row.best_of)//2+1
    wins = sum(a>b for a,b in sets)
    losses = len(sets)-wins
    if wins != need or losses >= need or sets[-1][0] <= sets[-1][1]:
        return None
    return sets[0][0] < sets[0][1]

parsed = standard.apply(parse_score, axis=1)
d = standard[parsed.notna()].copy()
d['comeback'] = parsed[parsed.notna()].astype(bool)
d['format'] = d.best_of.map({3: 'BO3', 5: 'BO5'})
flow = [{'stage':f'All {LABEL} singles rows, 2010–2024', 'n':len(raw)},
        {'stage':'Standard tour events and BO3/BO5', 'n':len(standard)},
        {'stage':'Completed, parseable matches', 'n':len(d)}]

# Q1: Every completed match supplies exactly one first-set loser.
comeback = rates(d, 'format', 'comeback')
table(comeback, 'first_set_comebacks')
bar_rates(comeback, 'format', 'Can the first-set loser still win?' if TOUR == 'atp' else 'WTA first-set comebacks (BO3 only; no BO5 comparison)',
          'First-set loser wins the match (%)', '01_first_set_comebacks')
annual = rates(d, ['season', 'format'], 'comeback')
table(annual, 'first_set_comebacks_by_year')
fig, ax = plt.subplots(figsize=(10, 5))
for color, fmt in zip(COLORS, sorted(d['format'].unique())):
    a = annual[annual['format']==fmt]
    ax.plot(a.season, a.rate*100, marker='o', color=color, label=fmt)
    ax.fill_between(a.season, a.ci_low*100, a.ci_high*100, color=color, alpha=.13)
ax.set(title='First-set comeback rates over time', ylabel='First-set loser wins the match (%)', xlabel='File season')
ax.legend(); ax.grid(alpha=.2)
fig.text(.12,.01,'Shading: 95% Wilson intervals | ' + ('Tournament settings differ between formats.' if TOUR == 'atp' else 'All eligible WTA matches are BO3; BO5 comparison unavailable.'), fontsize=9)
fig.tight_layout(rect=(0,.04,1,1)); savefig('02_comebacks_by_year')

# Q2: Rankings are tournament-start rankings, with smaller numbers stronger.
ranked = d[d.winner_rank.gt(0) & d.loser_rank.gt(0) & d.surface.notna() & d.winner_rank.ne(d.loser_rank)].copy()
ranked['upset'] = ranked.winner_rank > ranked.loser_rank
upsets = rates(ranked, 'surface', 'upset').sort_values('rate', ascending=False).reset_index(drop=True)
upsets_chart = upsets[upsets.surface.ne('Carpet')] if TOUR == 'wta' else upsets
table(upsets, 'upsets_by_surface')
table(rates(ranked, ['surface', 'format'], 'upset'), 'upsets_by_surface_and_format')
bar_rates(upsets_chart, 'surface', 'Where are ranking-based upsets most common?',
          'Lower-ranked player wins (%)', '03_upsets_by_surface')
ranked['rank_gap'] = (ranked.winner_rank-ranked.loser_rank).abs()
ranked['gap_band'] = pd.cut(ranked.rank_gap, [0,10,25,50,100,np.inf], labels=['1–10','11–25','26–50','51–100','101+'])
gaprates = rates(ranked, ['gap_band','surface'], 'upset')
table(gaprates, 'upsets_by_rank_gap')
fig, ax = plt.subplots(figsize=(10,5))
for color, surface in zip(COLORS, [s for s in ['Hard','Clay','Grass','Carpet'] if s in ranked.surface.unique()]):
    g = gaprates[gaprates.surface==surface]
    ax.plot(g.gap_band.astype(str),g.rate*100, marker='o', color=color, label=surface)
ax.set(title='Surface comparison within ranking gaps', xlabel='Absolute ranking difference', ylabel='Upset rate (%)')
ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); savefig('04_upsets_by_rank_gap')

# Q3: Keep the same eligible matches for raw aces and service-point rates.
ace = d[d.surface.notna() & d.w_ace.ge(0) & d.l_ace.ge(0) & d.w_svpt.gt(0) & d.l_svpt.gt(0)
        & d.w_ace.le(d.w_svpt) & d.l_ace.le(d.l_svpt)].copy()
ace['aces'] = ace.w_ace + ace.l_ace
ace['service_points'] = ace.w_svpt + ace.l_svpt
ace_rows = []
rng = np.random.default_rng(20261024)
for surface, a in ace.groupby('surface'):
    av = a[['aces','service_points']].to_numpy()
    # Match bootstrap: preserve within-match dependence between both players.
    boots = np.array([av[rng.integers(0,len(av),len(av))].sum(axis=0) for _ in range(2000)])
    bmean = boots[:,0] / (2*len(av))
    brate = boots[:,0] / boots[:,1] * 100
    ace_rows.append(dict(surface=surface,n=len(a),aces=int(a.aces.sum()),service_points=int(a.service_points.sum()),
                         aces_per_player_match=a.aces.mean()/2,
                         aces_per_100_service_points=a.aces.sum()/a.service_points.sum()*100,
                         mean_low=np.quantile(bmean,.025),mean_high=np.quantile(bmean,.975),
                         rate_low=np.quantile(brate,.025),rate_high=np.quantile(brate,.975)))
aces = pd.DataFrame(ace_rows).sort_values('aces_per_100_service_points', ascending=False).reset_index(drop=True)
table(aces, 'aces_by_surface')
from ace_charts import render_aces
render_aces(aces, OUT, TOUR)
ace_fmt=ace.groupby(['surface','format']).agg(n=('aces','size'),aces=('aces','sum'),service_points=('service_points','sum')).reset_index()
ace_fmt['aces_per_100_service_points']=ace_fmt.aces/ace_fmt.service_points*100
table(ace_fmt,'aces_by_surface_and_format')

# Q4: Expanded home analysis and tour-specific report.
from extended_outputs import finish
finish(locals())
