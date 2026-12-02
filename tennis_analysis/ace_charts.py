"""Comparable ATP/WTA ace figures using fixed surface colors and shared scales."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from pathlib import Path

SURFACE_COLORS={'Grass':'#5a9772','Hard':'#287c9e','Clay':'#d27a41','Carpet':'#8c6bb1'}

def render_aces(aces,out,tour,appendix=False):
    order=['Grass','Hard','Clay'] if not appendix else ['Grass','Hard','Clay','Carpet']
    a=aces.set_index('surface').reindex(order).dropna(subset=['n']).reset_index()
    fig,axes=plt.subplots(1,2,figsize=(12,5.7))
    for ax,metric,lo,hi,title in [(axes[0],'aces_per_player_match','mean_low','mean_high','Aces per player per match'),
                                 (axes[1],'aces_per_100_service_points','rate_low','rate_high','Aces per 100 service points')]:
        ax.bar(a.surface,a[metric],color=[SURFACE_COLORS[s] for s in a.surface])
        ax.errorbar(np.arange(len(a)),a[metric],yerr=[a[metric]-a[lo],a[hi]-a[metric]],fmt='none',color='#263238',capsize=5)
        for i,r in a.iterrows():
            ax.text(i,r[hi]+.2,f'{r[metric]:.2f}\nn={int(r.n):,}',ha='center',fontsize=10)
        ax.set(title=title,ylim=(0,11.5))
        ax.grid(axis='y',alpha=.18)
        ax.spines[['top','right']].set_visible(False)
    fig.suptitle(f'{tour.upper()}: aces by surface'+(' (all recorded surfaces)' if appendix else ''),fontweight='bold',fontsize=16)
    fig.text(.05,.045,'2010–2024. Same surface colors, order and axis scales for men and women. 95% match-bootstrap intervals.',fontsize=9)
    fig.text(.05,.015,('Carpet: 119 WTA matches coded as Paris, 2010–2014; a small, event-specific sample.' if appendix else
        'Shared surfaces: Grass, Hard and Clay. Match length varies even within BO3.'),fontsize=9)
    fig.tight_layout(rect=(0,.08,1,.94))
    name='05b_aces_by_surface_all_recorded' if appendix else '05_aces_by_surface'
    for ext in ['png','svg']:
        fig.savefig(Path(out)/'charts'/f'{name}.{ext}',dpi=180,bbox_inches='tight')
    plt.close(fig)

if __name__=='__main__':
    from shutil import copyfile
    root=Path(__file__).resolve().parent.parent
    for tour,sex in [('atp','men'),('wta','women')]:
        out=root/('tennis_analysis' if tour=='atp' else 'tennis_analysis_wta')
        a=pd.read_csv(out/'tables/aces_by_surface.csv')
        render_aces(a,out,tour)
        copyfile(out/'charts/05_aces_by_surface.png',root/f'presentation_{sex}/05_aces_by_surface.png')
        report=out/'REPORT.md'
        s=report.read_text(encoding='utf-8').split('\n\n## Revised ace-chart comparison')[0]
        s+='''\n\n## Revised ace-chart comparison

Plot 05 now compares the shared surfaces Grass, Hard and Clay, with green,
blue and orange respectively, and identical 0–11.5 axes in both tours.
This changes presentation only; underlying estimates for the shared surfaces
are unchanged. Carpet is excluded from these ace charts for consistent
comparison between tours. The original source data and historical tables
remain available; no carpet appendix is included.

Aces per 100 service points remains useful in BO3 because two-set and
three-set matches, tiebreaks, and extended games supply different numbers
of service opportunities. The denominator includes all service points, not
just first serves. This controls the number of opportunities, not server
ability, returner ability or all tournament selection. It is also a fairer
descriptive cross-tour comparison than raw aces per player-match because
the men's data includes BO5. It does not isolate an effect of gender.
'''
        report.write_text(s,encoding='utf-8')
