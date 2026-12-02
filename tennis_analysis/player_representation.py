"""Plot home-player representation, counting one appearance per player/edition.

Run: python tennis_analysis/player_representation.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from host_countries import host_country

ROOT=Path(__file__).resolve().parent.parent
NAMES={'USA':'United States','AUS':'Australia','FRA':'France','GBR':'Great Britain',
       'ESP':'Spain','GER':'Germany','ITA':'Italy','CHN':'China','JPN':'Japan',
       'RUS':'Russia','CAN':'Canada','ARG':'Argentina','SUI':'Switzerland',
       'BRA':'Brazil','SWE':'Sweden','AUT':'Austria','NED':'Netherlands',
       'MEX':'Mexico','NZL':'New Zealand','TUR':'Turkey','IND':'India',
       'ROU':'Romania','CZE':'Czech Republic','POL':'Poland','KOR':'South Korea',
       'BEL':'Belgium','SRB':'Serbia','MAR':'Morocco','QAT':'Qatar','UAE':'United Arab Emirates'}

def generate(tour):
    out=ROOT/('tennis_analysis' if tour=='atp' else 'tennis_analysis_wta')
    raw=pd.concat([pd.read_csv(ROOT/'datasets/tennis-sackmann-archive'/tour/f'{tour}_matches_{year}.csv').assign(season=year) for year in range(2010,2025)],ignore_index=True)
    levels=['A','M','G','F'] if tour=='atp' else ['I','P','PM','G','F','W']
    selected=raw[raw.tourney_level.isin(levels)&raw.best_of.isin([3,5])&~raw.tourney_name.str.contains('Cup|Olympics|Next.?Gen',case=False,na=False)].copy()
    editions=selected[['tourney_id','tourney_name','season']].drop_duplicates().copy()
    editions['host_ioc']=[host_country(r.tourney_name,r.season,tour)[0] for r in editions.itertuples()]
    selected=selected.merge(editions[['tourney_id','host_ioc']],on='tourney_id',validate='many_to_one')
    selected=selected[selected.host_ioc.notna()]
    frames=[]
    for side in ['winner','loser']:
        cols=['tourney_id','tourney_name','season','host_ioc',f'{side}_id',f'{side}_name',f'{side}_ioc']
        frames.append(selected[cols].rename(columns={f'{side}_id':'player_id',f'{side}_name':'player_name',f'{side}_ioc':'player_ioc'}))
    p=pd.concat(frames,ignore_index=True).dropna(subset=['player_id'])
    assert p.groupby(['tourney_id','player_id']).player_ioc.nunique().max()<=1
    p=p.sort_values('player_ioc',na_position='last').drop_duplicates(['tourney_id','player_id'])
    p['is_home']=p.player_ioc.eq(p.host_ioc)
    p['country_unknown']=p.player_ioc.isna()
    p.to_csv(out/'tables/player_tournament_appearances.csv',index=False)
    per=p.groupby(['tourney_id','tourney_name','season','host_ioc']).agg(total_players=('player_id','size'),home_players=('is_home','sum'),unknown_country=('country_unknown','sum')).reset_index()
    per['home_percentage']=per.home_players/per.total_players*100
    per.to_csv(out/'tables/home_player_representation_by_edition.csv',index=False)
    summary=per.groupby('host_ioc').agg(tournament_editions=('tourney_id','nunique'),player_appearances=('total_players','sum'),home_player_appearances=('home_players','sum'),unknown_country=('unknown_country','sum')).reset_index()
    summary['home_percentage']=summary.home_player_appearances/summary.player_appearances*100
    unique=p[p.is_home].groupby('host_ioc').player_id.nunique()
    summary['distinct_home_players']=summary.host_ioc.map(unique).fillna(0).astype(int)
    summary['country']=summary.host_ioc.map(NAMES).fillna(summary.host_ioc)
    summary=summary.sort_values('home_player_appearances',ascending=False)
    summary.to_csv(out/'tables/home_player_representation_by_country.csv',index=False)
    top=summary.head(15).iloc[::-1]
    fig,axes=plt.subplots(1,2,figsize=(14,8),sharey=True)
    y=np.arange(len(top))
    axes[0].barh(y,top.home_player_appearances,color='#287c9e')
    axes[0].set_yticks(y,top.country)
    axes[0].set(title='Number of home-player appearances',xlabel='Player-tournament appearances')
    axes[1].barh(y,top.home_percentage,color='#5a9772')
    axes[1].set(title='Home share of all player appearances',xlabel='Home players (%)')
    for i,r in enumerate(top.itertuples()):
        axes[0].text(r.home_player_appearances+top.home_player_appearances.max()*.015,i,f'{r.home_player_appearances:,}',va='center',fontsize=10)
        axes[1].text(r.home_percentage+.3,i,f'{r.home_percentage:.1f}%',va='center',fontsize=10)
    axes[0].set_xlim(0,top.home_player_appearances.max()*1.2)
    axes[1].set_xlim(0,max(top.home_percentage.max()*1.25,10))
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='x',alpha=.15)
    fig.suptitle(f'{tour.upper()}: how many players represent the host country?',fontsize=18,fontweight='bold')
    fig.text(.05,.035,'2010–2024. Top 15 host countries by home appearances. Each player counted once per tournament edition.',fontsize=10)
    fig.text(.05,.01,'A player entering 10 home tournaments contributes 10 appearances. Representation does not measure a home advantage.',fontsize=10)
    fig.tight_layout(rect=(0,.065,1,.95))
    stem='10_home_player_representation_by_country'
    for ext in ['png','svg']:
        fig.savefig(out/'charts'/f'{stem}.{ext}',dpi=180,bbox_inches='tight')
    plt.close(fig)
    note=f'''\n\n## Home-country player representation\n\n![Home-player counts and shares](charts/{stem}.png)\n\nThe chart groups tournaments by **host country** and counts players representing that same country. It shows the top 15 countries by home-player appearances; the CSV contains all countries. Each player is counted once per tournament edition, regardless of rounds played. A player appearing at ten home tournaments contributes ten appearances, so these are not distinct people across the whole study. `distinct_home_players` in the country CSV provides that separate count. Countries hosting more tournaments can have higher totals.\n\nPercentage = home-player appearances / all player appearances at events in that host country × 100. This is a pooled, draw-size-weighted share, not an unweighted average of tournament percentages. Unlike the match outcome analysis, this uses all recorded main-file match participants, including retirement/walkover rows, to avoid omitting players whose only match was unfinished. The same season/event filters and host-country lookup apply. Missing player IDs are omitted. There are {int(summary.unknown_country.sum())} appearances with missing nationality; these stay in the denominator and are not classified as home. Source rows describe observed participants, not an independently verified entry list.\n\nTables: `home_player_representation_by_country.csv`, `home_player_representation_by_edition.csv`, and `player_tournament_appearances.csv`. Reproduce with `python tennis_analysis/player_representation.py`. Counts and shares describe representation, not a causal home-country advantage. Source: Jeff Sackmann / Tennis Abstract, local ATP/WTA archive. Derived data and chart: CC BY-NC-SA 4.0.\n'''
    report=out/'REPORT.md'
    text=report.read_text(encoding='utf-8').split('\n\n## Home-country player representation')[0]
    report.write_text(text+note,encoding='utf-8')
    gallery=out/'index.html'
    html=gallery.read_text(encoding='utf-8')
    # Replace on repeat runs instead of appending duplicate cards.
    start='<!-- representation-start -->'; end='<!-- representation-end -->'
    if start in html:
        html=html.split(start)[0]+html.split(end,1)[1]
    card=f'{start}<section><h2>Home-country player representation</h2><p>Player counts and shares by host country. Each player counts once per tournament edition; these are appearances across events, not distinct people across all years.</p><img src="charts/{stem}.png" alt="Home-player appearances and percentages by host country"><p><a href="charts/{stem}.svg">SVG</a> · <a href="tables/home_player_representation_by_country.csv">All-country table</a></p></section>{end}'
    html=html.replace('<footer>',card+'<footer>')
    gallery.write_text(html,encoding='utf-8')
    assert not p.duplicated(['tourney_id','player_id']).any()
    assert (summary.home_player_appearances<=summary.player_appearances).all()
    assert summary.player_appearances.sum()==len(p)
    print(tour.upper(),summary.head(5)[['country','home_player_appearances','home_percentage','distinct_home_players']].to_string(index=False),sep='\n')

if __name__=='__main__':
    for tour in ['atp','wta']:
        generate(tour)
