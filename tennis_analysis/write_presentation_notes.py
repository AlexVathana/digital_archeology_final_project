"""Build speaking notes for the four plots selected in each presentation folder."""
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent.parent

COMMON='''
AUDIENCE QUESTIONS THAT APPLY TO ALL FOUR GRAPHS

Q: Where did the data come from?
A: Jeff Sackmann / Tennis Abstract's match-level singles data, in the cloned
tennis-sackmann-archive repository. We used season files 2010 through 2024.
We did not combine this with the contributor-selected Match Charting Project.
The source includes score, format, surface, pre-event rankings, player sporting
nationality, aces and service points. Host country required a separate lookup.

Q: Is 2010-2024 fourteen years?
A: It is fifteen file seasons, counting both endpoints. The difference between
the endpoint numbers is fourteen, but there are fifteen annual files.
Tournament start-week dates can fall in the preceding calendar year.

Q: Are these all professional tennis matches?
A: No. We used the main ATP/WTA singles files and the selected standard-event
levels. Separate qualifying, challenger/ITF and doubles files were not loaded.
Team events, Olympics, NextGen and names containing Cup were excluded.
Occasional lower-tier entries in the WTA main files were retained as documented.
This is a defined study sample, not every professional match ever played.

Q: What did you remove, and could that change the results?
A: The outcome graphs require a completed, parseable score and a standard BO3
or BO5 format. Retirements, walkovers, defaults and nonstandard/incomplete
scores are excluded. Upsets additionally need two distinct positive rankings;
aces need valid statistics for both players. Excluding retirements or missing
statistics can select a different population, so findings apply to eligible
recorded matches. Missing values were not replaced with zero.

Q: What does n mean? Are these different people?
A: n is the number of eligible matches in that bar or group. It is not the
number of players, years, tournaments or independent people. A player can
appear many times. Each match contributes once to its category.

Q: Why do the graphs have different sample sizes?
A: Their eligibility requirements differ. A completed match can have a score
but lack rankings or ace statistics. The home graph further requires exactly
one home player. Do not assume its denominator is every completed match.

Q: What do the error bars and shaded bands mean?
A: They are uncertainty estimates around group rates, not the range of match
results or a prediction for one player. Proportion bars/bands use 95% Wilson
intervals. In repeated comparable sampling, intervals from the method would
cover the underlying rate about 95% of the time under its assumptions.
Ace intervals use 2,000 match-bootstrap resamples. Both methods treat different
matches as independent; repeated players/events can make uncertainty look
smaller than it really is. Intervals cannot fix missing data or confounding.
Overlapping intervals alone are not a formal test of the difference between
two groups. We did not run a causal study or formal trend test for these plots.

Q: Does a higher percentage mean that factor caused the outcome?
A: No. These plots are descriptive. Player strength, tournament entry, rankings,
surface specialization, match format, era, weather, equipment and other factors
can change the mix of matches. We can state observed differences and propose
mechanisms, but cannot identify a unique cause from these bars or lines.

Q: Why not use the latest files or every historical year?
A: We kept the same fixed 2010-2024 window for both tours and all questions,
matching the original analysis. Earlier years have different statistical
coverage, rankings, formats and playing conditions. Including them would be a
different study. The chosen window is a scope decision, not proof it is optimal.

Q: Why is 2020 unusual?
A: COVID-19 disrupted the calendar and Wimbledon was cancelled. This changes
sample size and the tournament mix. That context is established, but it does
not prove why a particular comeback rate moved. We retained 2020 rather than
silently dropping an unusual year. An excluding-2020 sensitivity check would
be useful before making stronger claims about trends.

Q: Can we generalize this to recreational players or an individual match?
A: Not directly. These are historical professional singles aggregates. An
individual's probability depends on the matchup and circumstances. We have
not tested generalization outside this sample.

HOME-GRAPH QUESTIONS THAT OFTEN CAUSE CONFUSION

Q: What is a home player?
A: A player whose represented sporting nationality matches the tournament's
host-country IOC code. It does not mean birthplace, residence, training base,
distance travelled or crowd popularity. A visitor may live nearby or receive
more crowd support than the home player.

Q: What if both players are home players? Or neither is?
A: Neither kind of match enters the raw home-versus-visitor bars. Including a
both-home match as one home win would artificially guarantee a home success;
counting both players would force a 50% player-level rate. We instead restrict
the comparison to exactly one home player and one visitor.

Q: How did you know the host country?
A: It is absent from the match CSVs. We added an explicit reviewable lookup,
with edition-specific rules for Finals events that moved countries. Lookup,
coverage and classification tables are saved alongside the analysis.
All completed matches in the current samples received a mapping. That is
coverage, not a guarantee that enrichment assumptions are error-free.
Monte Carlo follows the tour's listed host Monaco, even though the club is
physically across the border in France. That convention is documented.

Q: Does below 50% mean home is a disadvantage?
A: No. Equal strength would be needed to interpret 50% as a fair expected
benchmark. Home entrants can be lower-ranked players receiving local wildcards
and facing stronger visitors. This is a plausible selection explanation,
not something the raw bars separately measured. The graph does not compare
the same player against the same opponent at home and away.

Q: Does a country's player representation explain home advantage?
A: Representation is a different measure: unique home entrants divided by all
entrants in each event, pooled over editions. More home entrants can create
more opportunities to observe home matches without improving win probability.
Our separate representation chart counts one player per tournament edition;
the four presentation plots here use matches. Do not mix those denominators.

Q: Are the categories mutually exclusive? Are Slams ATP/WTA events too?
A: They all belong to the broader professional calendar, but our plotting
categories separate tournament levels. Each eligible match appears in only
one category. 'Other events' is not an umbrella that contains the other bars.

Q: Does Finals mean the last round of every tournament?
A: No. ATP Finals/WTA Finals names the main season-ending championship.
The group includes its round-robin, semifinal and championship matches.
A single annual edition therefore supplies several matches, and some years
supply no home-versus-visitor matches if nobody from the host country qualifies.

Q: Does winning at home mean home caused the win?
A: No. Local support, familiar conditions and less travel are plausible benefits;
expectation and pressure could work the other way. These mechanisms were not
measured. Rankings and entry selection can also explain raw win percentages.
Do not present a crowd-support or pressure story as a proven result.

Q: Do the four plots adjust for rankings or other confounders?
A: The upset definition uses rankings, but the plotted group comparisons are
not multivariable-adjusted. A separate home logistic model in the full analysis
controls log ranking ratio, age difference, event and season, with standard
errors clustered by tournament edition. It is not the same as chart 09.
It assumes a common ranking relationship and home association; unmeasured
strength, injuries, surface specialization and selection can remain.

Q: Why do some countries/events contribute more than others?
A: They host different numbers of events, have different draw sizes and have
different numbers of home entrants. Rates are successes divided by eligible
matches, so they are pooled and match-weighted, not averages giving each
country, event or year equal weight. More data improves precision, not fairness
or freedom from bias. Some strong players can contribute many observations.

SAFE WORDING WHEN YOU DO NOT KNOW THE CAUSE

Use: 'One plausible explanation is ..., but we did not directly test it.'
Use: 'This is the highest observed rate in this sample, not a proven ranking
of the underlying surfaces.'
Use: 'That would require a player-adjusted, event-adjusted analysis or an
additional sensitivity check. This plot alone cannot answer it.'
Avoid inventing a reason for every bump in a line. 'We cannot tell from these
data' is a stronger answer than attributing it to confidence, effort or pressure.

USEFUL FOLLOW-UP ANALYSES, IF ASKED WHAT WOULD MAKE THE STUDY STRONGER

Compare within ranking gaps, formats, years and tournament levels; use
surface-specific Elo or pre-match odds for upsets; model repeated players;
cluster or bootstrap by player/event; check missing-statistics bias; examine
results without 2020 and with alternate windows; adjust aces for server and
returner strength; compare the same players across home/away settings;
and avoid strong conclusions from tiny season-ending samples. Some ranking-gap
and format tables already exist, but the presentation does not establish all
these sensitivity results. Do not say we performed checks we have not performed.

SOURCE AND METHODS REFERENCES

Local analysis scripts:
  tennis_analysis/analyze.py
  tennis_analysis/extended_outputs.py
  tennis_analysis/host_countries.py
  tennis_analysis/wta_categories.py
Local source documentation:
  datasets/tennis-sackmann-archive/README.md
  datasets/tennis-sackmann-archive/atp/UPSTREAM_README.md
  datasets/tennis-sackmann-archive/atp/matches_data_dictionary.txt
  datasets/tennis-sackmann-archive/wta/UPSTREAM_README.md
Original data: https://github.com/JeffSackmann/tennis_atp
               https://github.com/JeffSackmann/tennis_wta
Court pace background, ITF:
  https://www.itftennis.com/en/about-us/tennis-tech/classified-surfaces/
  https://www.itftennis.com/media/15648/2026-technical-booklet.pdf
2020 schedule disruption and Wimbledon cancellation, official US Open:
  https://www.usopen.org/en_US/news/articles/2020-04-01/2020_wimbledon_canceled_due_to_covid19_pandemic_atp_and_wta_suspension_extends_to_july.html
WTA historical category background:
  https://www.wtatennis.com/news/3069329/by-the-numbers-wta-1000-season-kicks-off-in-dubai
Data attribution: Jeff Sackmann / Tennis Abstract. Derived data and figures
are CC BY-NC-SA 4.0. These notes use paraphrases, not extended quotations.
'''

MEN='''
MEN'S PRESENTATION: SPEAKING NOTES AND AUDIENCE Q&A
=================================================

OPENING (about 20 seconds)

"I examined men's professional singles from 2010 to 2024. After filtering for
standard events and completed scores, the sample contains 36,804 matches.
The four graphs describe first-set comebacks, ranking-based upsets, aces and
home-player wins. They show historical patterns, not randomized causal effects."

PLOT 02: FIRST-SET COMEBACKS BY YEAR
----------------------------------
What to say:
"The vertical axis is the percentage of first-set losers who eventually won.
Across the full period, that happened in 21.8% of BO5 matches and 18.9% of BO3
matches. The 2.9-percentage-point difference suggests losing the opening set
is less decisive in the longer format in this sample. The yearly lines show
that the size of the difference varies; BO5 is not higher in every year."

Why this pattern is plausible:
In BO3, after losing set one, a player must win both remaining sets. In BO5,
that player has more remaining sets in which to win three and can lose one
more set. There is more opportunity to recover from a poor start and adjust.
That is a structural explanation, not proof that tactical adjustment caused
our observed difference. Fitness, matchup quality and event selection matter.

Exact evidence:
BO3: 5,604 comebacks / 29,630 matches = 18.91%.
BO5: 1,563 / 7,174 = 21.79%.
If someone asks for the complement, first-set losers still lost about 81.1%
of BO3 and 78.2% of BO5 matches. Losing set one remains a substantial setback.

Questions:
- 'Does BO5 itself cause the increase?'
  We cannot isolate that. In this filtered window the BO5 sample consists of
  Grand Slams; BO3 contains other events. Entrants, draws and conditions differ.
- 'Why is BO5 lower in 2020?'
  2020 BO5 was 18.5% (69/372), compared with BO3 19.9% (172/865).
  The calendar was disrupted and the estimates have uncertainty. We have not
  identified the cause of this reversal; one year does not overturn the pooled
  result or prove a pandemic effect on player resilience.
- 'Why is BO5 so high in 2024?'
  It was 26.7% (130/486), the highest BO5 point in these annual summaries.
  We have not decomposed it by player, tournament or matchup. Do not attribute
  it to improved fitness, a generation change or particular champions without
  checking those claims. A high final point is not a demonstrated time trend.
- 'Why is BO5 shading often wider?'
  There are fewer BO5 matches per year. Smaller denominators generally produce
  less precise rate estimates, though the underlying rate also affects width.
- 'Are these percentages averages of annual percentages?'
  No. Pooled rates divide all comebacks by all eligible matches. Years with
  more matches contribute more weight.

Transition: "Next, I looked at whether overall rankings predict outcomes
equally well across surfaces."

PLOT 03: UPSETS BY SURFACE
--------------------------
What to say:
"An upset here means the winner had a worse pre-event ATP ranking than the
loser. Clay has the highest observed upset rate at 35.4%, grass is 34.6%, and
hard is 34.1%. These are fairly small differences, not evidence that clay
dramatically changes the odds of an upset."

Possible explanations, explicitly not tested causes:
General ATP rankings combine results across surfaces. A clay specialist can
be lower-ranked overall yet particularly strong on clay, so a ranking-based
'upset' need not be a surprise to an informed observer. Entry lists, ranking
gaps, seeds and tournament formats also differ across surfaces. These are
reasons to investigate the pattern, not explanations established by this graph.
Do not say 'clay is random' or assume its slower pace must create more upsets.

Questions:
- 'Is a rank 21 win over rank 20 really an upset?'
  Under our definition, yes. It treats a one-place and a large ranking gap
  equally as binary upsets. That is transparent but crude. Rank-gap tables
  are provided; a minimum-gap definition or odds-based favorite would differ.
- 'Does clay have the most upsets in total?'
  No. Hard has 7,150 ranking-based upsets, clay 4,072 and grass 1,459.
  The chart compares rates because hard also has many more eligible matches.
- 'Are the differences statistically significant?'
  We have not supplied a formal adjusted difference test for this chart.
  Intervals overlap, and repeated players and event selection matter. Safest
  conclusion: clay is highest descriptively, with small surface differences.
- 'Why is grass less precise?'
  Grass has 4,212 eligible matches, versus 11,494 clay and 20,998 hard.
  The shorter grass season and tournament mix produce fewer observations.

Transition: "The surface pattern is clearer for aces, especially when we
account for the number of service opportunities."

PLOT 05: ACES BY SURFACE
------------------------
What to say:
"Grass leads both measures. Players average 8.91 aces per match on grass,
6.94 on hard and 4.28 on clay. Even after dividing by service points, grass
still leads: 9.78 aces per 100 service points, versus 8.66 on hard and 5.38
on clay. So the observed ordering is not explained only by longer matches."

Plausible mechanism:
Ball-surface interaction changes pace and bounce. Conditions that give a
returner less time can plausibly make an untouched serve more likely, while
slower conditions can allow more returns. This fits the observed ordering.
However, the CSV contains surface labels, not measured court speed or bounce.
Grass, hard and clay are broad categories; balls, weather, altitude, court
preparation, server ability and returner quality can also affect ace rates.
Normalization removes the service-opportunity scale, not all confounding.

Questions:
- 'Are those aces per match or per player?'
  The left panel is per player-match: total aces by both players divided by
  twice the number of matches. An average grass match therefore has about
  17.83 combined aces, not 8.91 combined aces.
- 'How is the right panel calculated?'
  100 times combined aces divided by combined service points. Every service
  point is an opportunity. This is a pooled rate, not the average of each
  player's percentage, and includes both first- and second-serve aces.
- 'Can BO5 inflate grass averages?'
  Yes, Wimbledon contributes BO5 matches while many other events are BO3.
  The service-point rate helps with length but does not remove player and
  tournament selection. Format-specific tables exist for a further check.
- 'Does grass have the largest total number of aces?'
  No. Hard has 292,246 recorded aces, grass 75,296 and clay 98,426 in the
  eligible sample. Grass leads the average/rate, not the overall count.
- 'Are missing statistics important?'
  The ace comparison contains 36,786 of 36,804 completed matches. Coverage
  is high here, but this does not prove that missingness is random.

Transition: "Finally, I asked whether players representing the host country
win more often against visitors."

PLOT 09: HOME WINS BY TOURNAMENT LEVEL
-------------------------------------
What to say:
"Home players won 47.7% in other ATP events, 46.2% in Masters 1000 and 44.2%
in Grand Slams. The ATP Finals bar is 63.0%, but it comes from only 27 matches,
so its uncertainty is much larger. These are raw matchup outcomes, not a
direct estimate of the benefit of playing at home."

Category definitions:
Other ATP events: the source's A category, mainly ATP 250/500 events.
Masters 1000: source M; Grand Slams: G; ATP Finals: the main season-ending
championship, source F. Categories are separate for this chart.

Why the bars might differ:
Fields and local entrants differ by level. Local wildcards could lower raw
home win rates in some events. At the Finals, qualifying home players are
already elite and a few successful campaigns can dominate a tiny sample.
These are selection mechanisms to consider, not a measured causal explanation.

Exact match counts:
Other ATP events: 2,641 home wins / 5,537 matches = 47.7%.
Masters 1000: 729 / 1,579 = 46.2%.
Grand Slams: 523 / 1,184 = 44.2%.
ATP Finals: 17 / 27 = 63.0%; 95% Wilson interval about 44.2%-78.5%.
That interval includes 50%, so do not call the Finals bar compelling evidence
that home players have an advantage there.

Questions:
- 'How can there be 27 Finals if it happens once a year?'
  They are matches within annual editions. The 27 qualifying observations
  come from 2010, 2011, 2012, 2014, 2015, 2016, 2021 and 2024. Not every
  edition had an eligible home player. The event was in London through 2020
  and Turin from 2021, changing which nationality counts as home.
- 'Why do you say there might be home advantage when bars are below 50%?'
  Raw rates mix unequal players. The separate adjusted model gives a home
  odds ratio of 1.14 (95% CI 1.08-1.20) across all mapped events after its
  measured controls. That is a modest positive association, not proof of a
  cause. It does NOT mean a 14-percentage-point higher win probability.
- 'Can the Finals be compared directly with Slams?'
  Only descriptively. The Finals has a small selected elite field and
  multiple matches per entrant; Slams have large draws, many home entrants
  and BO5 matches. Composition and repeated players differ substantially.

CLOSING (about 20 seconds)

"Men's first-set losers recovered more often in BO5 in the pooled sample.
Surface differences in ranking-based upsets were small, while grass led
ace rates even per service point. Home win percentages depend strongly on
who enters and whom they face, so they should not be read as causal home
advantages, especially with the tiny ATP Finals sample."
'''

WOMEN='''
WOMEN'S PRESENTATION: SPEAKING NOTES AND AUDIENCE Q&A
===================================================

OPENING (about 20 seconds)

"I analyzed women's professional singles separately from the men's data,
using the same 2010-2024 window. There are 34,399 completed eligible matches.
The graphs cover first-set recovery, ranking-based upsets, aces and home wins.
The women's sample contains BO3 only, so it cannot test a BO3/BO5 difference."

PLOT 02: FIRST-SET COMEBACKS BY YEAR
----------------------------------
What to say:
"First-set losers eventually won 17.6% of eligible women's matches overall.
The yearly rate varies, roughly from 16.4% to 19.3%. Losing the opening set
is therefore a substantial setback, although recovery remains possible.
There is only one line because all these matches are BO3."

Why the result is plausible:
After losing set one in BO3, a player must win the next two sets. Winning a
first set can also reveal an existing ability or matchup advantage; this is
why first-set results and final results are associated even without an effect
of 'momentum.' Tactical adaptation and temporary form could matter, but the
graph does not measure them or establish psychological mechanisms.

Exact evidence:
6,051 comebacks / 34,399 matches = 17.59%. Conversely, the first-set loser
lost about 82.4% of these matches. The denominator is first-set losers, one
per match, not all player appearances in the dataset.

Questions:
- 'Where is BO5? Can you compare it with the men's BO5 line?'
  There is no WTA BO5 observation in the selected window. Comparing women's
  BO3 to men's BO5 mixes tour, player populations, formats and tournament
  settings; it would not isolate a format effect.
- 'Why does the rate rise or fall in a particular year?'
  Entrants, matchups, events and random variation change across seasons.
  We have not decomposed each annual movement. Do not assert it reflects
  improved fitness, confidence or a particular player without checking.
- 'What happened in 2020?'
  The sample has only 1,060 eligible matches, compared with around 2,300-2,400
  in many other years. Its 19.34% comeback estimate is based on 205 matches
  won by first-set losers. The disrupted calendar changes precision and
  composition; it does not demonstrate that COVID caused more comebacks.
- 'Is there a clear upward trend?'
  Not established by this plot. There is fluctuation, and we did not fit or
  test a trend. The 2019 and 2020 estimates are almost identical, while
  2024 is also around 19.3%; choosing favorable endpoints would be misleading.
- 'Does the lower pooled rate than men's BO3 prove women are less resilient?'
  No. It is a descriptive difference between different match populations.
  Resilience was not measured, and strength gaps, serving patterns and
  event composition may differ. Avoid psychological or gender stereotypes.

Transition: "Next, I compared how often the lower-ranked player won on each
surface, using rates rather than the number of matches."

PLOT 03: UPSETS BY SURFACE
--------------------------
What to say:
"Grass is highest descriptively at 36.03%, but clay is nearly identical at
35.92%. Hard is 34.68%, and carpet is 32.59% in a very small sample. The
main message is that grass and clay are very close, not that grass is
clearly the most unpredictable surface."

Possible explanations, not established causes:
Overall rankings are not surface-specific. A lower-ranked player can have
skills better suited to a particular surface. Event entry, rank gaps and
which opponents meet can all affect the observed rates. Grass might reward
serve patterns differently, but this plot does not establish a link between
ace production and upsets. Avoid explaining a tiny ordering as a physical law.

Questions:
- 'How small is the grass-clay difference?'
  About 0.11 percentage points, approximately one additional upset per
  900 comparable matches if that difference were stable. The intervals
  overlap substantially; this is not a demonstrated underlying difference.
- 'What are the denominators?'
  Grass: 1,374 upsets / 3,813 matches.
  Clay: 3,288 / 9,153. Hard: 7,335 / 21,148. Carpet: 44 / 135.
  Hard has the most total upsets because it has far more matches; grass
  has the highest observed percentage, by a tiny margin over clay.
- 'What is carpet, and why is it included?'
  Carpet is a distinct surface label in the source for synthetic court
  coverings. It is not automatically the same as indoor hard, and the
  data does not identify every material or measured court speed.
  We retained the source label rather than silently recoding or deleting it.
- 'Does carpet really prevent upsets?'
  We cannot conclude that. Its 135 matches come from a limited event/era
  mix, and its 95% interval is roughly 25.3%-40.9%. That is wide. The bar
  does not represent an equally broad or equally precise sample.
- 'What does upset mean?'
  A larger numeric pre-event WTA rank won. Even rank 21 beating rank 20
  counts. This is not necessarily a betting upset, a seed upset or an
  unexpected outcome after accounting for surface specialization.

Transition: "For aces, grass also leads, and the ordering persists after
accounting for service opportunities."

PLOT 05: ACES BY SURFACE
------------------------
What to say:
"Grass averages 3.43 aces per player-match, compared with 2.80 on hard
and 2.10 on clay. Per 100 service points, the figures are 4.75, 3.93 and
2.93 respectively. Grass is highest on both measures. The surface order,
colors and axis scales match the men's chart."

Why this is plausible:
Surface interaction changes bounce and pace. Less return time can plausibly
favor aces, while slower conditions can allow more serves to be returned.
These are plausible mechanisms, not causes directly tested here. Server and
returner ability, weather, balls and event selection also matter.

Questions:
- 'Why normalize if women's matches are all BO3?'
  BO3 matches still differ in two versus three sets, games and service points.
  Per-100-service-point rates account for those serving opportunities.
- 'Is the left panel the combined match total?'
  No. It is aces per player-match; grass has about 6.86 combined aces per match.
- 'What does the right panel measure?'
  Pooled aces divided by all service points, multiplied by 100. It is not
  first-serve-only ace percentage or a prediction for an individual player.
- 'How many matches contribute?'
  Grass: 3,707; hard: 19,900; clay: 8,765. Missing statistics are excluded.
- 'Does grass have the most aces in total?'
  No. Hard has the most total aces because many more matches were played there.
  The chart compares averages and rates.
- 'Why show only three surfaces?'
  To keep the same surface comparison for men and women. The original source
  data remains unchanged. Surface-specific selection still limits causal claims.

Transition: "Finally, I separated home wins by comparable tournament levels,
while keeping an important warning about the Finals sample."

PLOT 09: HOME WINS BY TOURNAMENT LEVEL
-------------------------------------
What to say:
"Home players won 44.2% in other WTA events, 45.4% in WTA 1000 and historical
equivalents, and 45.9% in Grand Slams. These raw rates are similar. The WTA
Finals shows 0%, but that is zero wins in only six eligible matches, all from
one edition. It is not evidence that women cannot win at home."

Category definitions:
The broad groups parallel the men's: other events (mainly 250/500), top-tier
1000, Grand Slams and the main season-ending Finals. WTA 1000 includes former
Premier Mandatory and Premier 5 events; it is not called Masters 1000.
Historical rules account for Dubai/Doha, Tokyo and Guadalajara changing tiers.
Other events includes occasional lower-tier main-file entries and secondary
season-ending competitions such as Zhuhai/Tournament of Champions. These are
not assigned to the main WTA Finals bar. It is a comparable broad grouping,
not a claim that the two tours' category structures are identical.

Exact evidence:
Other WTA events: 1,744 / 3,947 = 44.2% home wins.
WTA 1000 / historical equivalents: 615 / 1,355 = 45.4%.
Grand Slams: 510 / 1,112 = 45.9%.
WTA Finals: 0 / 6 = 0%; 95% Wilson interval about 0%-39.0%.
All 6,420 home-versus-visitor matches are assigned exactly once.

Questions:
- 'How can the Finals bar be zero? Was there no Finals tournament?'
  The main Finals events took place across many host countries. A home
  qualifier was absent in many editions, so those editions contribute no
  home-versus-visitor observations. All six included matches are from
  Fort Worth, USA, in 2022. Two American entrants each lost three matches
  against visitors. Six matches from one edition is an extremely narrow
  sample, not fifteen years of repeated home failures.
- 'Does the 0%-39% interval prove a disadvantage?'
  It summarizes these selected match outcomes under a simple independence
  assumption. The sample is two home players at one tournament edition,
  with repeated players and unequal opponents. It cannot establish the
  causal effect of home conditions or a general WTA Finals home win rate.
- 'Why not combine secondary Finals to increase n?'
  That would change the category. The main WTA Finals is the comparable
  season-ending elite championship. Adding lower-tier events simply to
  obtain a more attractive number would obscure the comparison.
- 'Do home players need to win more than 50% to have an advantage?'
  Not necessarily: they may face stronger visitors. The separate adjusted
  model's home odds ratio is 1.04 (95% CI 0.99-1.11), which includes no
  association. There is no clear independent home association under that
  model, and the model still cannot establish causality.
- 'Why do women differ from men's 63% Finals bar?'
  Men have 27 selected matches across several editions; women's six are
  concentrated in one edition. Different home qualifiers, opponents and
  host countries dominate this comparison. It is not a fair test of a
  gender difference in coping with pressure or benefiting from a crowd.

CLOSING (about 20 seconds)

"Women's first-set losers won about 18% of matches in this BO3 sample.
Grass and clay had almost identical upset rates, and grass led ace rates
even per service point. The home bars do not establish a causal advantage;
the six-match WTA Finals result especially should not be generalized."
'''

for sex,body in [('men',MEN),('women',WOMEN)]:
    out=ROOT/f'presentation_{sex}'/'PRESENTATION_NOTES.txt'
    out.write_text(body+COMMON,encoding='utf-8')
    assert all(name in {p.name for p in out.parent.glob('*.png')} for name in
               ['02_comebacks_by_year.png','03_upsets_by_surface.png','05_aces_by_surface.png','09_home_wins_by_level.png'])
    print(f'{out}: {len((body+COMMON).split()):,} words')
