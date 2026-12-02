# ATP singles: first sets, surfaces and home country

## Findings

1. First-set losers won **21.8% of BO5** matches and **18.9% of BO3** matches, a 2.9 percentage-point difference. Losing the first set is less decisive in BO5 descriptively. Formats occur at different tournaments, so this is not a causal format estimate.
2. **Clay has the highest observed upset rate, 35.4%.** An upset means the winner has a larger (worse) numeric pre-event ranking. Surface differences are descriptive and may reflect player strength and tournament selection. See ranking-gap and format breakdowns.
3. **Grass has the highest normalized ace rate: 9.78 aces per 100 service points.** It averages 8.91 aces per player-match. Raw counts and normalized rates use the same matches.
4. **Home results now include non-Slam tour events.** Grand Slams: 44.2% (n=1,184); Other tour events: 47.4% (n=7,143). Overall the home player won **47.0%** of 8,327 home-versus-visitor matches. The model-adjusted home odds ratio is **1.14 (95% CI 1.08–1.20)**. The interval supports a positive home-country association under this model. This is an association, not proof of a causal advantage. An odds ratio is not a percentage-point increase in win probability.

## Coverage and definitions

- Analyze **36,804 completed ATP singles matches**, file seasons 2010–2024, from 42,571 input rows. Men and women are kept in separate folders and never pooled.
- Source: local `datasets/tennis-sackmann-archive/atp/atp_matches_YYYY.csv`. No qualifying, doubles or separate ITF/challenger files are loaded. The source files can contain occasional lower-tier entries; `tables/included_source_levels.csv` records included level codes. The WTA source's level W is retained as recorded rather than silently relabeled as a current tour category.
- For ATP retain levels A/M/G/F; for WTA retain I/P/PM/G/F/W. Exclude names containing Cup, Olympics or NextGen and formats other than BO3/BO5. These exclusions avoid team/exhibition/nonstandard settings. This is therefore a study of standard events in the main files, not every ATP/WTA match ever played.
- File season is used because tournament start-week dates can fall in the previous calendar year. Later files are intentionally unused to match the existing 2010–2024 study window.
- Completed matches require every score token to represent a completed set, the listed winner to win the required number of sets, and the final set to be won by that player. Retirements, walkovers, defaults, incomplete/nonstandard scores are excluded. Excluding retirements can cause selection bias.
- Each match contributes exactly one first-set loser. A comeback means that player eventually won. Proportion error bars are 95% Wilson intervals; repeated players and tournaments can make match-independent intervals optimistic.
- Upsets require distinct positive rankings for both players and a known surface. Rankings are general pre-event tour rankings, not betting odds or surface-specific Elo. Court means surface, not court number or indoor/outdoor status.
- Ace analysis requires both ace counts and both positive service-point totals; aces must be nonnegative and no larger than service points. Missing values are not zero-filled. Normalize as pooled aces divided by pooled service points. 95% intervals use 2,000 fixed-seed bootstrap resamples of matches, preserving both players within each match but not dependence across matches. Check annual coverage before making era comparisons.

## Expanded home analysis

- Host country is **not present in the match CSVs**. `host_countries.py` adds an explicit manual venue/country lookup. Each included edition, mapping rule and any external source URL is exported to `tables/host_country_lookup.csv`. 36,804/36,804 completed matches have a host mapping. Unmatched editions are listed separately and excluded; they are never counted as away.
- Most labels are cities mapped to their sporting host country. Moving ATP/WTA Finals and Tournament of Champions use edition-specific rules. Monte Carlo uses the tour's listed host MON (Monaco), rather than assigning French home status based on the physical club's position across the border. Other relocations within a country do not alter the home flag. This is an enrichment assumption, not an original source field.
- Home means represented sporting nationality (`winner_ioc`/`loser_ioc`) equals the tournament host IOC code. It does not measure birthplace, residence, travel distance or crowd support. Missing player nationality excludes that match from home analysis.
- Raw home win rates include **exactly one home player**. Both-home and neutral matches are excluded from those rate denominators. `home_wins_by_slam.csv` remains the four-Slam view. `home_wins_by_scope.csv` adds non-Slams; level, country and individual-tournament tables provide detail. Small groups have wide intervals and should not be ranked without considering sample size.
- The adjusted logistic model uses **all 36,704 eligible mapped matches**, including neutral/both-home, with positive rankings and known ages. Fixed-seed random player A/B orientation avoids coding the winner as a fixed response side. Outcome: A wins; covariates: log(rank B / rank A), age A minus age B, home A minus home B, event fixed effects and season fixed effects. Neutral/both-home matches have home difference zero. Standard errors cluster by tournament edition (950 clusters); model convergence is checked. Event controls partly account for surface, format and selection but do not establish causality.
- The common linear log-ranking effect only approximates player strength. Surface specialization, injuries, wildcards, travel and selection remain possible confounders. Country-specific home effects are not estimated. A below-50% raw home win rate can coexist with a positive adjusted coefficient when home players tend to face stronger opponents.

## Charts

![01 first set comebacks](charts/01_first_set_comebacks.png)
![02 comebacks by year](charts/02_comebacks_by_year.png)
![03 upsets by surface](charts/03_upsets_by_surface.png)
![04 upsets by rank gap](charts/04_upsets_by_rank_gap.png)
![05 aces by surface](charts/05_aces_by_surface.png)
![06 home wins by slam](charts/06_home_wins_by_slam.png)
![07 adjusted home association](charts/07_adjusted_home_association.png)
![08 home wins by scope](charts/08_home_wins_by_scope.png)
![09 home wins by level](charts/09_home_wins_by_level.png)

## Reproduction and attribution

Run `python tennis_analysis/analyze.py --tour atp` from the project root. Dependencies are pandas, numpy, matplotlib, scipy and statsmodels. Results include PNG/SVG charts, CSV summaries, the cleaned match audit, input manifest, sample flow, mapping coverage, model coefficients and model summary. No raw cloned data is changed.

Data compiled by **Jeff Sackmann / Tennis Abstract**, from the local tennis-sackmann-archive mirror. Original: https://github.com/JeffSackmann/tennis_atp . Consult the source README and data dictionary. Data and derived figures/tables: **CC BY-NC-SA 4.0**, attribution, noncommercial use, share alike: https://creativecommons.org/licenses/by-nc-sa/4.0/ .

Historical mapping references: [ATP Finals hosts](https://www.nittoatpfinals.com/en/heritage/singles-champions), [WTA Finals historical hosts](https://www.wtatennis.com/news/1438221/from-singapore-to-shenzhen-wta-finals-handover-takes-place), [2011 Tournament of Champions in Bali](https://www.wtatennis.com/tournaments/1043/sofia/2011), [2012 Tournament of Champions in Sofia](https://www.wtatennis.com/tournaments/1043/sofia/2012). These supplement the cloned match data only for host-country enrichment.


## Home-country player representation

![Home-player counts and shares](charts/10_home_player_representation_by_country.png)

The chart groups tournaments by **host country** and counts players representing that same country. It shows the top 15 countries by home-player appearances; the CSV contains all countries. Each player is counted once per tournament edition, regardless of rounds played. A player appearing at ten home tournaments contributes ten appearances, so these are not distinct people across the whole study. `distinct_home_players` in the country CSV provides that separate count. Countries hosting more tournaments can have higher totals.

Percentage = home-player appearances / all player appearances at events in that host country × 100. This is a pooled, draw-size-weighted share, not an unweighted average of tournament percentages. Unlike the match outcome analysis, this uses all recorded main-file match participants, including retirement/walkover rows, to avoid omitting players whose only match was unfinished. The same season/event filters and host-country lookup apply. Missing player IDs are omitted. There are 0 appearances with missing nationality; these stay in the denominator and are not classified as home. Source rows describe observed participants, not an independently verified entry list.

Tables: `home_player_representation_by_country.csv`, `home_player_representation_by_edition.csv`, and `player_tournament_appearances.csv`. Reproduce with `python tennis_analysis/player_representation.py`. Counts and shares describe representation, not a causal home-country advantage. Source: Jeff Sackmann / Tennis Abstract, local ATP/WTA archive. Derived data and chart: CC BY-NC-SA 4.0.


## Revised ace-chart comparison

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
