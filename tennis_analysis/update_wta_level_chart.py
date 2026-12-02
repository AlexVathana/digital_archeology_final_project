"""Refresh chart 09 without rerunning unrelated statistical models."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from statsmodels.stats.proportion import proportion_confint
from wta_categories import category

p=Path(__file__).resolve().parent.parent/'tennis_analysis_wta'
d=pd.read_csv(p/'tables/home_vs_visitor_matches.csv')
d['level_label']=[category(r) for r in d.itertuples()]
d.to_csv(p/'tables/home_level_match_classification.csv',index=False)
t=d.groupby('level_label').home_win.agg(successes='sum',n='count').reset_index()
t['rate']=t.successes/t.n
t['ci_low'],t['ci_high']=proportion_confint(t.successes,t.n,method='wilson')
t.to_csv(p/'tables/home_wins_by_level.csv',index=False)
t=t.sort_values('rate').reset_index(drop=True)
plt.rcParams.update({'font.size':11,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(12,5.6))
y=np.arange(len(t))
ax.barh(y,t.rate*100,color='#287c9e')
ax.errorbar(t.rate*100,y,xerr=np.array([t.rate-t.ci_low,t.ci_high-t.rate])*100,fmt='none',color='#263238',capsize=4)
ax.set_yticks(y,t.level_label)
for i,r in t.iterrows():
    ax.text(r.ci_high*100+1,i,f'{r.rate:.1%} ({r.n:,} matches)',va='center',fontsize=10)
ax.axvline(50,color='#777',ls='--',zorder=0)
ax.set(title='WTA: home win rates by tournament category',xlabel='Home player wins (%)',xlim=(0,max(t.ci_high)*100+27))
ax.grid(axis='x',alpha=.15)
fig.text(.03,.035,'2010–2024. Exactly one home player. 95% Wilson intervals. Raw rates do not adjust for strength.',fontsize=9)
fig.text(.03,.01,'1000 includes former Premier 5 / Mandatory events. Other events include lower-tier and secondary season-ending events.',fontsize=9)
fig.tight_layout(rect=(0,.065,1,1))
for ext in ['png','svg']:
    fig.savefig(p/'charts'/f'09_home_wins_by_level.{ext}',dpi=180,bbox_inches='tight')
plt.close(fig)
note='''\n\n## Chart 09: comparable tournament groups\n\nThe four groups now mirror the men's comparison: Other WTA events (mainly 250/500), WTA 1000 / historical equivalents, Grand Slams, and WTA Finals. WTA 1000 includes former Premier Mandatory and Premier 5 events. Edition-specific rules distinguish Doha/Dubai, Tokyo through 2013, and Guadalajara's 2022–2023 top-tier editions. WTA Finals means the main season-ending championship, including its former WTA Championships name and the 2015 edition coded W in the source. Secondary season-ending competitions (Zhuhai and Tournament of Champions) are grouped with other events, not WTA Finals. Other events also include the occasional lower-tier tournament present in the main match files, so the label says mainly 250/500. All original 6,420 home-versus-visitor matches remain included exactly once. Match counts are not years or annual tournament counts.\n\nClassification audit: `tables/home_level_match_classification.csv`. Reproduce this chart with `python tennis_analysis/update_wta_level_chart.py`.\n\nSources: [WTA historical 1000 categories](https://www.wtatennis.com/news/3069329/by-the-numbers-wta-1000-season-kicks-off-in-dubai), [historical Premier 5 events](https://www.wtatennis.com/news/1572058/player-health-and-transparency-highlight-wta-2020-rule-changes), [Guadalajara category history](https://www.wtatennis.com/news/4083467/zheng-collins-ostapenko-defending-champ-sakkari-enter-guadalajara).\n'''
f=p/'REPORT.md'
s=f.read_text(encoding='utf-8').split('\n\n## Chart 09: comparable tournament groups')[0]
f.write_text(s+note,encoding='utf-8')
assert t.n.sum()==len(d)==6420
assert len(t)==4
assert t.successes.sum()==d.home_win.sum()
print(t.to_string(index=False))
