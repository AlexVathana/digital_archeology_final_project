"""Home analysis and report generation shared by the two separate tour outputs."""
import json
from html import escape
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
from host_countries import host_country


def finish(context):
    d, raw = context['d'], context['raw']
    OUT, TOUR, LABEL = (context[k] for k in ['OUT','TOUR','LABEL'])
    rates, table, savefig, bar_rates = (context[k] for k in ['rates','table','savefig','bar_rates'])
    flow, ranked, ace, comeback, upsets, aces = (context[k] for k in ['flow','ranked','ace','comeback','upsets','aces'])

    # Look up each tournament edition once. Keep unmatched entries visible.
    lookup=d[['tourney_id','tourney_name','season','tourney_level']].drop_duplicates().copy()
    enrich=[host_country(r.tourney_name,r.season,TOUR) for r in lookup.itertuples()]
    lookup[['host_ioc','mapping_basis','source_url']]=pd.DataFrame(enrich,index=lookup.index)
    table(lookup,'host_country_lookup')
    table(lookup[lookup.host_ioc.isna()],'unmapped_tournament_editions')
    matched=d.merge(lookup[['tourney_id','host_ioc']],on='tourney_id',how='left',validate='many_to_one')
    coverage=matched.groupby(['season','tourney_level']).agg(completed=('score','size'),mapped=('host_ioc',lambda s:s.notna().sum())).reset_index()
    coverage['mapping_rate']=coverage.mapped/coverage.completed
    table(coverage,'home_mapping_coverage')
    # Country codes represent sporting nationality; explicitly do not treat missing as away.
    eligible=matched[matched.host_ioc.notna() & matched.winner_ioc.notna() & matched.loser_ioc.notna()].copy()
    eligible['winner_home']=eligible.winner_ioc.eq(eligible.host_ioc)
    eligible['loser_home']=eligible.loser_ioc.eq(eligible.host_ioc)
    eligible['event']=eligible.tourney_name.str.strip().replace({'Us Open':'US Open'})
    eligible['scope']=np.where(eligible.tourney_level.eq('G'),'Grand Slams','Other tour events')
    home=eligible[eligible.winner_home ^ eligible.loser_home].copy()
    home['home_win']=home.winner_home
    total=rates(home.assign(group='All mapped tour events'),'group','home_win')
    table(total,'home_wins_overall')
    byscope=rates(home,'scope','home_win')
    table(byscope,'home_wins_by_scope')
    byslam=rates(home[home.tourney_level.eq('G')],'event','home_win')
    table(byslam,'home_wins_by_slam')
    bar_rates(byslam,'event',f'{LABEL}: home vs visitor at Grand Slams','Home player wins (%)','06_home_wins_by_slam',baseline=50)
    bar_rates(byscope,'scope',f'{LABEL}: home vs visitor beyond Grand Slams','Home player wins (%)','08_home_wins_by_scope',baseline=50)
    levels={'A':'Other ATP events (250/500)','M':'Masters 1000','G':'Grand Slams','F':'ATP Finals' if TOUR == 'atp' else 'Finals','I':'International / 250','P':'Premier / 500 / 1000','PM':'Premier Mandatory','W':'Other source level W'}
    home['level_label']=home.tourney_level.map(levels)
    if TOUR == 'wta':
        from wta_categories import category
        home['level_label']=[category(r) for r in home.itertuples()]
    bylevel=rates(home,'level_label','home_win')
    table(bylevel,'home_wins_by_level')
    # Horizontal plot accommodates long labels without shrinking text.
    fig,ax=plt.subplots(figsize=(10,5.6))
    bylevel=bylevel.sort_values('rate').reset_index(drop=True)
    y=np.arange(len(bylevel))
    ax.barh(y,bylevel.rate*100,color='#287c9e')
    ax.errorbar(bylevel.rate*100,y,xerr=np.array([bylevel.rate-bylevel.ci_low,bylevel.ci_high-bylevel.rate])*100,fmt='none',color='#263238',capsize=4)
    ax.set_yticks(y,bylevel.level_label)
    for i,r in bylevel.iterrows():
        ax.text(r.ci_high*100+1,i,f'{r.rate:.1%} (n={r.n:,})',va='center',fontsize=10)
    ax.set(title=f'{LABEL}: home win rates by tournament category',xlabel='Home player wins (%)',xlim=(0,max(bylevel.ci_high)*100+24))
    ax.axvline(50,color='#777',ls='--'); ax.grid(axis='x',alpha=.15)
    fig.text(.04,.01,'2010–2024 | Exactly one home player | 95% Wilson intervals | Raw rates do not adjust for strength.',fontsize=9)
    fig.tight_layout(rect=(0,.04,1,1)); savefig('09_home_wins_by_level')
    bycountry=rates(home,'host_ioc','home_win')
    table(bycountry,'home_wins_by_country')
    table(rates(home,['event','host_ioc'],'home_win'),'home_wins_by_tournament')
    table(home[['tourney_id','match_num','season','event','tourney_level','host_ioc','winner_ioc','loser_ioc','winner_rank','loser_rank','home_win']],'home_vs_visitor_matches')

    # Same model design as before, extended to all mapped events.
    model=eligible[eligible.winner_rank.gt(0)&eligible.loser_rank.gt(0)&eligible.winner_age.notna()&eligible.loser_age.notna()].copy()
    orient=np.random.default_rng(42).choice([-1,1],len(model))
    model['a_wins']=(orient==1).astype(int)
    model['rank_adv']=orient*np.log(model.loser_rank/model.winner_rank)
    model['age_diff']=orient*(model.winner_age-model.loser_age)
    model['home_diff']=orient*(model.winner_home.astype(int)-model.loser_home.astype(int))
    fit=smf.glm('a_wins ~ rank_adv + age_diff + home_diff + C(event) + C(season)',data=model,family=sm.families.Binomial()).fit(cov_type='cluster',cov_kwds={'groups':model.tourney_id})
    assert fit.converged, 'Home model failed to converge'
    coef=float(fit.params['home_diff']); ci=fit.conf_int().loc['home_diff'].to_numpy()
    coef_table=pd.DataFrame({'term':fit.params.index,'coefficient':fit.params.values,'ci_low':fit.conf_int()[0].values,'ci_high':fit.conf_int()[1].values,'p_value':fit.pvalues.values})
    table(coef_table,'home_logistic_model')
    (OUT/'tables/home_model_summary.txt').write_text(fit.summary().as_text(),encoding='utf-8')
    fig,ax=plt.subplots(figsize=(10,3.8))
    odds=np.exp(coef); low,high=np.exp(ci)
    ax.errorbar([odds],[0],xerr=[[odds-low],[high-odds]],fmt='o',color='#287c9e',capsize=7,markersize=9)
    ax.axvline(1,ls='--',color='#777'); ax.set_yticks([0],['Home-country indicator'])
    ax.set(xlabel='Adjusted odds ratio (95% confidence interval)',title=f'{LABEL}: adjusted home association across mapped tour events',ylim=(-.6,.6))
    ax.text(.5,.08,f'OR {odds:.2f} (95% CI {low:.2f}–{high:.2f})',transform=ax.transAxes,ha='center')
    fig.text(.03,.01,'Controls: log ranking ratio, age difference, event and season. Standard errors clustered by tournament edition.',fontsize=9)
    fig.tight_layout(rect=(0,.06,1,1)); savefig('07_adjusted_home_association')

    flow += [{'stage':'Upset analysis: valid surface and distinct positive rankings','n':len(ranked)},
             {'stage':'Ace analysis: valid aces and service points','n':len(ace)},
             {'stage':'Completed matches with mapped host country','n':int(matched.host_ioc.notna().sum())},
             {'stage':'Mapped home analysis: known player countries','n':len(eligible)},
             {'stage':'Exactly one home player, all mapped tour events','n':len(home)},
             {'stage':'Home vs visitor, non-Slam events','n':int(home.tourney_level.ne('G').sum())},
             {'stage':'Adjusted model, all mapped events','n':len(model)}]
    table(pd.DataFrame(flow),'sample_flow')
    quality=d.groupby('season').agg(completed=('score','size'),surface_present=('surface',lambda s:s.notna().sum()),ace_present=('w_ace',lambda s:s.notna().sum()),rank_present=('winner_rank',lambda s:s.notna().sum())).reset_index()
    table(quality,'coverage_by_year')
    table(d.groupby('tourney_level').size().rename('n').reset_index(),'included_source_levels')
    audit=d.copy()
    audit['upset_eligible']=audit.index.isin(ranked.index)
    audit['ace_eligible']=audit.index.isin(ace.index)
    audit=audit.merge(lookup[['tourney_id','host_ioc']],on='tourney_id',how='left',validate='many_to_one')
    table(audit,'completed_matches_analysis')

    b3=comeback.set_index('format').loc['BO3']
    has_bo5='BO5' in comeback['format'].values
    h=total.iloc[0]; topu=upsets.iloc[0]; topa=aces.iloc[0]
    statement=('The interval supports a positive home-country association under this model.' if low>1 else
               'The interval supports a negative home-country association under this model.' if high<1 else
               'The interval includes 1, so an independent home association is not clearly established by this model.')
    if has_bo5:
        b5=comeback.set_index('format').loc['BO5']
        first=f'First-set losers won **{b5.rate:.1%} of BO5** matches and **{b3.rate:.1%} of BO3** matches, a {(b5.rate-b3.rate)*100:.1f} percentage-point difference. Losing the first set is less decisive in BO5 descriptively. Formats occur at different tournaments, so this is not a causal format estimate.'
    else:
        first=f'First-set losers won **{b3.rate:.1%}** of eligible BO3 matches (n={b3.n:,}). **BO3 versus BO5 cannot be compared in these WTA files:** all eligible matches use BO3. The first-set charts show the BO3 rate and yearly trend.'
    scope_text='; '.join(f'{r.scope}: {r.rate:.1%} (n={r.n:,})' for r in byscope.itertuples())
    source=f'datasets/tennis-sackmann-archive/{TOUR}'
    summary={'tour':LABEL,'years':[2010,2024],'raw_matches':len(raw),'completed_matches':len(d),
             'comeback_bo3':float(b3.rate),'comeback_bo5':float(b5.rate) if has_bo5 else None,
             'highest_upset_surface':topu.surface,'highest_ace_rate_surface':topa.surface,
             'home_win_rate':float(h.rate),'home_n':int(h.n),'home_scope':'All mapped standard tour events',
             'home_odds_ratio':odds,'home_odds_ratio_ci':[low,high],'home_model_n':len(model),
             'home_model_clusters':int(model.tourney_id.nunique()),'mapped_matches':int(matched.host_ioc.notna().sum()),
             'unmapped_matches':int(matched.host_ioc.isna().sum())}
    (OUT/'tables/key_results.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    images=sorted((OUT/'charts').glob('*.png'))
    chart_md='\n'.join(f'![{p.stem.replace("_"," ")}](charts/{p.name})' for p in images)
    report=f'''# {LABEL} singles: first sets, surfaces and home country

## Findings

1. {first}
2. **{topu.surface} has the highest observed upset rate, {topu.rate:.1%}.** An upset means the winner has a larger (worse) numeric pre-event ranking. Surface differences are descriptive and may reflect player strength and tournament selection. See ranking-gap and format breakdowns.
3. **{topa.surface} has the highest normalized ace rate: {topa.aces_per_100_service_points:.2f} aces per 100 service points.** It averages {topa.aces_per_player_match:.2f} aces per player-match. Raw counts and normalized rates use the same matches.
4. **Home results now include non-Slam tour events.** {scope_text}. Overall the home player won **{h.rate:.1%}** of {h.n:,} home-versus-visitor matches. The model-adjusted home odds ratio is **{odds:.2f} (95% CI {low:.2f}–{high:.2f})**. {statement} This is an association, not proof of a causal advantage. An odds ratio is not a percentage-point increase in win probability.

## Coverage and definitions

- Analyze **{len(d):,} completed {LABEL} singles matches**, file seasons 2010–2024, from {len(raw):,} input rows. Men and women are kept in separate folders and never pooled.
- Source: local `{source}/{TOUR}_matches_YYYY.csv`. No qualifying, doubles or separate ITF/challenger files are loaded. The source files can contain occasional lower-tier entries; `tables/included_source_levels.csv` records included level codes. The WTA source's level W is retained as recorded rather than silently relabeled as a current tour category.
- For ATP retain levels A/M/G/F; for WTA retain I/P/PM/G/F/W. Exclude names containing Cup, Olympics or NextGen and formats other than BO3/BO5. These exclusions avoid team/exhibition/nonstandard settings. This is therefore a study of standard events in the main files, not every ATP/WTA match ever played.
- File season is used because tournament start-week dates can fall in the previous calendar year. Later files are intentionally unused to match the existing 2010–2024 study window.
- Completed matches require every score token to represent a completed set, the listed winner to win the required number of sets, and the final set to be won by that player. Retirements, walkovers, defaults, incomplete/nonstandard scores are excluded. Excluding retirements can cause selection bias.
- Each match contributes exactly one first-set loser. A comeback means that player eventually won. Proportion error bars are 95% Wilson intervals; repeated players and tournaments can make match-independent intervals optimistic.
- Upsets require distinct positive rankings for both players and a known surface. Rankings are general pre-event tour rankings, not betting odds or surface-specific Elo. Court means surface, not court number or indoor/outdoor status.
- Ace analysis requires both ace counts and both positive service-point totals; aces must be nonnegative and no larger than service points. Missing values are not zero-filled. Normalize as pooled aces divided by pooled service points. 95% intervals use 2,000 fixed-seed bootstrap resamples of matches, preserving both players within each match but not dependence across matches. Check annual coverage before making era comparisons.

## Expanded home analysis

- Host country is **not present in the match CSVs**. `host_countries.py` adds an explicit manual venue/country lookup. Each included edition, mapping rule and any external source URL is exported to `tables/host_country_lookup.csv`. {matched.host_ioc.notna().sum():,}/{len(matched):,} completed matches have a host mapping. Unmatched editions are listed separately and excluded; they are never counted as away.
- Most labels are cities mapped to their sporting host country. Moving ATP/WTA Finals and Tournament of Champions use edition-specific rules. Monte Carlo uses the tour's listed host MON (Monaco), rather than assigning French home status based on the physical club's position across the border. Other relocations within a country do not alter the home flag. This is an enrichment assumption, not an original source field.
- Home means represented sporting nationality (`winner_ioc`/`loser_ioc`) equals the tournament host IOC code. It does not measure birthplace, residence, travel distance or crowd support. Missing player nationality excludes that match from home analysis.
- Raw home win rates include **exactly one home player**. Both-home and neutral matches are excluded from those rate denominators. `home_wins_by_slam.csv` remains the four-Slam view. `home_wins_by_scope.csv` adds non-Slams; level, country and individual-tournament tables provide detail. Small groups have wide intervals and should not be ranked without considering sample size.
- The adjusted logistic model uses **all {len(model):,} eligible mapped matches**, including neutral/both-home, with positive rankings and known ages. Fixed-seed random player A/B orientation avoids coding the winner as a fixed response side. Outcome: A wins; covariates: log(rank B / rank A), age A minus age B, home A minus home B, event fixed effects and season fixed effects. Neutral/both-home matches have home difference zero. Standard errors cluster by tournament edition ({model.tourney_id.nunique():,} clusters); model convergence is checked. Event controls partly account for surface, format and selection but do not establish causality.
- The common linear log-ranking effect only approximates player strength. Surface specialization, injuries, wildcards, travel and selection remain possible confounders. Country-specific home effects are not estimated. A below-50% raw home win rate can coexist with a positive adjusted coefficient when home players tend to face stronger opponents.

## Charts

{chart_md}

## Reproduction and attribution

Run `python tennis_analysis/analyze.py --tour {TOUR}` from the project root. Dependencies are pandas, numpy, matplotlib, scipy and statsmodels. Results include PNG/SVG charts, CSV summaries, the cleaned match audit, input manifest, sample flow, mapping coverage, model coefficients and model summary. No raw cloned data is changed.

Data compiled by **Jeff Sackmann / Tennis Abstract**, from the local tennis-sackmann-archive mirror. Original: https://github.com/JeffSackmann/tennis_{TOUR} . Consult the source README and data dictionary. Data and derived figures/tables: **CC BY-NC-SA 4.0**, attribution, noncommercial use, share alike: https://creativecommons.org/licenses/by-nc-sa/4.0/ .

Historical mapping references: [ATP Finals hosts](https://www.nittoatpfinals.com/en/heritage/singles-champions), [WTA Finals historical hosts](https://www.wtatennis.com/news/1438221/from-singapore-to-shenzhen-wta-finals-handover-takes-place), [2011 Tournament of Champions in Bali](https://www.wtatennis.com/tournaments/1043/sofia/2011), [2012 Tournament of Champions in Sofia](https://www.wtatennis.com/tournaments/1043/sofia/2012). These supplement the cloned match data only for host-country enrichment.
'''
    (OUT/'REPORT.md').write_text(report,encoding='utf-8')
    cards=''.join(f'<section><img src="charts/{p.name}" alt="{escape(p.stem.replace("_"," "))}"><p><a href="charts/{p.stem}.svg">SVG</a> · <a href="charts/{p.name}">PNG</a></p></section>' for p in images)
    first_html=(f'First-set comeback: BO5 {b5.rate:.1%}, BO3 {b3.rate:.1%}.' if has_bo5 else f'First-set comeback: BO3 {b3.rate:.1%}. No BO5 matches are available for a WTA format comparison.')
    html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{LABEL} tennis analysis</title>
<style>body{{font:17px/1.6 system-ui;margin:40px auto;max-width:1100px;padding:0 20px;color:#183344;background:#f4f7f8}}section,header{{background:white;padding:24px;margin:24px 0;border-radius:12px}}img{{width:100%;height:auto}}a{{color:#216984}}</style>
<header><h1>{LABEL} singles: first sets, surfaces and home country</h1><p>2010–2024 · {len(d):,} completed matches · Separate {'men’s' if TOUR=='atp' else 'women’s'} analysis</p>
<ul><li>{first_html}</li><li>Highest observed ranking-based upset rate: {topu.surface} ({topu.rate:.1%}).</li><li>Highest ace rate: {topa.surface} ({topa.aces_per_100_service_points:.2f} per 100 service points).</li><li>Home vs visitor: {h.rate:.1%} home wins across mapped tour events. {scope_text}.</li><li>Adjusted home odds ratio {odds:.2f} (95% CI {low:.2f}–{high:.2f}). {statement}</li></ul>
<p>Observational results. Home analysis now includes non-Slam events. <a href="REPORT.md">Full report and methods</a> · <a href="tables/sample_flow.csv">Sample counts</a> · <a href="tables/host_country_lookup.csv">Host lookup</a></p></header>{cards}<footer>Jeff Sackmann / Tennis Abstract. Data and derived figures: CC BY-NC-SA 4.0.</footer></html>'''
    (OUT/'index.html').write_text(html,encoding='utf-8')
    print(json.dumps(summary,indent=2))
    print(byscope.to_string(index=False))
