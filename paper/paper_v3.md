---
lang: en
link-citations: true
---

# Inside the Network: What Happens to Clubs, and to the Players They Move, When They Join a Multi-Club Ownership Group

**Track:** Business of Sports · **Code and data:** [PUBLIC REPOSITORY LINK]

## Abstract

Multi-club ownership (MCO) is spreading across football, and regulators worry about how sister clubs trade players with each other. I ask two linked questions. First, what happens to a club when it joins an MCO group? Second, how do sister clubs trade, and are those trades priced or used differently from outside deals? I assemble Transfermarkt league placings and full transfer histories for 116 clubs under about 30 owner groups, and for 313 never-MCO comparison clubs from the same leagues and similar table positions. For the 48 clubs that joined between 1999 and 2021 with enough data, a stacked difference-in-differences design finds that clubs gain 0.17 points per game (95% interval 0.09 to 0.26) and 0.15 of a finishing percentile (0.09 to 0.22) relative to matched clubs, and spend about €8.9m a season more (2.2 to 16.9). Pre-entry gaps are flat for points and finishing position, and a placebo entry three seasons early finds nothing for those outcomes or for spending (it does flag a pre-entry drift in league tier, which I do not interpret). Gains are larger for clubs already in the top flight (+0.28 points per game vs +0.06) and for clubs that joined before 2015 (+0.41 vs +0.13). Only five clubs that left a group have enough data to study; they show no clear change. Across the larger network, sister-club trade is a small share of what clubs do (0.6% of moves), but ownership ties are what create it: same-owner pairs trade about 16 times as often as other pairs (95% interval 11 to 23; shuffled-label p < .005), and trade between two clubs rises about twelve-fold once they share an owner. Sister-club sales show a similar median markup to outside sales (1.25x vs 1.07x, Mann-Whitney p = .083), but sister-club loans are followed more often by a sale (22.5% vs 8.9%; adjusted odds ratio 1.9, p = .031) and less often by the player staying. Sister clubs paid each other €645m in disclosed fees; players bought from a sister club and resold outside returned a €308m margin over the internal price, with about half of resales at a loss or break-even. Joining a group is not random, so these are before-and-after comparisons against matched clubs and not causal effects.

## 1. Introduction

Multi-club ownership has become a standard way to run football clubs. One owner or investor group holds stakes in several clubs, often a flagship in a top league and feeder clubs elsewhere. UEFA, the Premier League and national regulators have each tightened their rules in response, because the structure raises two concerns: that sister clubs trade players at prices chosen to improve the group's accounts rather than reflect market value, and that the network distorts competition [@uefa2025palacelyon; @uefa2017salzburgleipzig; @premierleague2025aptvoid]. The first is an old idea from corporate finance, where deals between related parties are a classic way to move value across entities [@johnson2000tunneling; @gordon2004relatedparty].

A more basic question comes before either concern: what does joining a group do to a club? Owners and fans often claim that a club gains investment, expertise and access to a player pipeline; critics claim that it becomes a feeder with little local control. Existing evidence is thin. The closest academic work studies transfer dynamics and sports integrity in MCOs [@quansah2025mco], ownership type and sporting success [@quansah2026sporting] and flagship and feeder clubs [@krakau2026flagshipfeeder]. I know of no study that follows clubs before they join a group, while they are in it and after they leave, against comparable clubs that never joined.

This paper does that for 116 clubs under about 30 owner groups, using league placings and full transfer histories from Transfermarkt, and then asks how the trading inside the network works. I ask:

1. **What happens to a club's league results and spending when it joins an MCO group, and what happens when it leaves?** (Sections 5.1 to 5.5)
2. **How much do sister clubs trade, and does ownership create the trade?** (Sections 5.6 to 5.7)
3. **Are sister-club deals priced, used and financed differently from outside deals?** (Sections 5.8 to 5.10)

**Contributions.** First, I build a documented data set of league placings and transfers for 429 clubs: 116 MCO clubs and 313 matched never-MCO comparison clubs, with every Transfermarkt identifier checked against the club page. Second, I estimate what happens to club results and spending around entry with a stacked difference-in-differences design, an event-study profile, a placebo test and heterogeneity splits. Third, I extend the network analysis (prevalence, pricing, loans, money flows, pair-level trade) from three groups to all of them, and compare with the three-group results. Fourth, I am explicit about what the data cannot show: joining a group is a choice, the sample is small once I require data on both sides of the event, and few clubs have left a group.

**What I find.** Clubs that join a group do better on the pitch and spend more, relative to matched clubs, and the gains show up in the season of entry or the year after, with no sign of a prior trend in points or finishing position. The gains are concentrated in clubs that were already in the top division and in the earlier entrants, a pattern that fits investment but also fits owners choosing clubs on the way up. Inside the network, sister-club trade is rare in proportion to all moves, yet large relative to what other pairs of clubs do, and it is concentrated in a few routes. Sister-club pricing is not clearly different from outside pricing once a few extreme sales are set aside. Sister-club loans differ most in what follows: more sales and less staying.

## 2. Background

**Rules.** UEFA's integrity rule (Article 5) keeps clubs under common control or decisive influence out of the same UEFA club competition; recent decisions show it is applied strictly to the 1 March assessment date, as in the 2025 Crystal Palace and Lyon case, while Salzburg and Leipzig were admitted in 2017 after changing their structures [@uefa2025palacelyon; @uefa2017salzburgleipzig; @uefa2025circular69]. In England, the Premier League's associated-party transaction (APT) rules require deals with related parties to be at fair market value; a tribunal in 2024 and 2025 upheld the regime overall but held the earlier version of the rules unenforceable as a whole, and a revised set has applied since November 2024 [@premierleague2024aptaward; @premierleague2025aptvoid]. UEFA's club licensing and financial sustainability regulations allow player registration costs to be amortized over at most five years for squad-cost purposes and, in the 2025 edition as I read it, adjust related-party player trades [@uefa2025clfs]. FIFA limits international loans, including to three loans between any two clubs [@fifa2022loanexplanatory], and CIES has noted that multi-ownership may be a way around such limits [@cies2023loans].

**Prior evidence.** Quansah and Breuer [@quansah2025mco] report that network clubs use loans more within the network and that membership has a small positive association with fees, which they read as development and retention rather than manipulation. Later work finds that ownership type alone does not explain sporting success [@quansah2026sporting] and studies flagship and feeder clubs separately [@krakau2026flagshipfeeder]. The finance literature supplies the frame for the pricing question: related-party transactions can be a channel for moving value, or an efficient arrangement, and which one applies is empirical [@johnson2000tunneling; @gordon2004relatedparty]. Work on transfer fees shows that observable player and club characteristics explain most of the variation in fees [@poli2024transferfees; @muller2017marketvalue; @frick2007labormarket]; I cannot run such a model because my data contain no age, position or contract length (Section 7).

## 3. Data

**Source.** All data come from Transfermarkt, collected for this paper. For each club I collected (i) the all-transfers page, which lists every arrival and departure by season with fees, and (ii) the league-placings page, which lists each season's league, tier, wins, draws, losses, goals, points and final position. Pages were fetched slowly (one request every 2.5 seconds), cached, and the collection was set to stop on any refusal. I used the euro version of the site. The raw pages are kept locally; the repository holds the derived tables.

**Clubs and ownership.** The MCO clubs and owner spells come from a list of group holdings compiled for this project (Table A1). It names 128 club-owner entries. I resolved each to a Transfermarkt club identifier, excluded women's teams and entries I could not resolve to a men's first team (nine), and checked every remaining identifier against the title of the club page. Clubs listed under two owners (for example Nice under INEOS and NewCity Capital) appear once, leaving 116 distinct clubs, and all 116 identifiers matched their pages. An owner spell runs from the acquisition season to the season before the exit season. A club is treated in a season if any owner spell covers it, so successive or overlapping owners count as one continuous spell. For a club that left (an owner "until" or "inactive as of" year), the first season after the spell is the first post-exit season. I did not audit these dates against external sources.

**Phases.** Each club-season from 1995/96 to 2025/26 (labelled by the start year, 1995 to 2025) is *before*, *during* or *after* the club's MCO membership. The current season is dropped as incomplete.

**Outcomes.** From the placings pages: points per game (3 per win plus draws, over games played), finishing percentile (1 minus (rank minus 1) over (teams minus 1), so 1 is the champion), and league tier (1 is the top division). From the all-transfers pages: *spend* is the sum of fees paid for arrivals in a season, *net spend* is fees paid minus fees received, and *arrivals* is the count of arrivals. Spending is in nominal euros. A club with no recorded fee has zero spend, which includes clubs in leagues where Transfermarkt coverage of fees is thin.

**Comparison clubs.** For each treated club with a league table for the season before entry (or two seasons before), I take that season's table for the club's league, drop every club on the MCO list, and keep the six clubs ranked closest to the treated club's position (313 distinct clubs for 89 treated clubs). Comparison clubs are therefore from the same league and at similar table positions at the time just before the treated club joined, and they never belonged to a group on my list.

**Sample for the entry analysis.** Of the 116 MCO clubs, 68 entered between 1999 and 2021 (a window that leaves at least some seasons both before and after), 50 of these have matched comparison clubs, and 48 have at least two seasons of data on each side. The median entry season in the full list is 2020, so many clubs have only a few post-entry seasons.

**Sample for the network analysis.** The 116 clubs have 107,127 club-side transfer rows. Each move between two clubs on the list appears in both clubs' pages; I drop 6,028 mirrored duplicates, leaving 101,099 unique moves. A move is *sister-club* when both clubs are on the list, share an owner spell in the season of the move, and neither is a youth or reserve side; links between a club and its designated farm club (Salzburg and Liefering; Bragantino and Bragantino II) are excluded as a development structure rather than a trade between two clubs. Applied to the 24 clubs of three groups for which the source recorded a flag, this rule agrees with the flag on 8,719 of 8,728 moves with no false positives. I find 485 sister-club moves in loans, permanent transfers and free moves.

**Move types.** *Loan*, *Loan return*, *Permanent* (disclosed or undisclosed fee), *Free*, *Youth promotion* and other exits.

**Open data.** Code, derived tables and instructions are in the repository [PUBLIC REPOSITORY LINK]. Every table and figure is produced by `code/99_run_all.py`.

## 4. Methods

**Before, during and after.** Pooled means by phase, and within-club changes between phases for clubs observed in both.

**Stacked difference-in-differences.** For each treated club with entry season E, let k = season − E. The club's change is the mean of its outcome over k = 0 to 4 minus the mean over k = −4 to −1; the same change is computed for the average of its comparison clubs over the same calendar seasons, and the difference is the club's effect. Each side needs at least two seasons of data. The headline estimate is the mean of these club-level effects, with a 95% interval from a club-level bootstrap (10,000 draws) and a p-value from a sign-flip randomisation test. Because each treated club is compared with its own matched clubs, league-wide changes (including inflation in fees) are netted out, and clubs are not compared with each other across eras.

**Event-study profile.** For each k from −5 to +6 I compute the mean gap between treated and comparison clubs relative to the gap in seasons −1 and −2. Flat pre-entry gaps are the visible check on the parallel-trends assumption.

**Placebo.** I pretend that entry happened three seasons earlier and compare seasons −3 to −1 with −6 to −4, using only pre-entry data. A real effect should not show up.

**Heterogeneity.** Effects are estimated separately for clubs in the top tier at entry versus lower tiers, and for entry before 2015 versus 2015 or later.

**Leaving.** For clubs whose last owner spell ended by 2025 (exit season X), I compare seasons X−3 to X−1 with X to X+2, net of the same change in the club's matched comparison clubs. Only clubs with at least two seasons on each side are used; I report each club and a rough average.

**Prevalence and pricing.** Sister-club moves as a share of all unique moves of tracked clubs. For a spell with acquisition fee A > 0 and sale fee S > 0, markup is S / A; I compare sister-club and outside sales with medians, a Mann-Whitney test, a regression of log markup on a sister-club indicator and group fixed effects (standard errors clustered by player) and a permutation test, and repeat the comparison without the four Salzburg to Leipzig sales. Book profit is S minus the book value at sale under straight-line amortization over five years (the maximum in UEFA's rules) [@uefa2025clfs; @iasb2001ias38; @amir2005contracts]; it is reported for all sales and for fee-bearing sales only. Disclosure compares the share of ownership-ending exits that are undisclosed or free.

**Loans.** For each completed loan (a loan departure matched to a return from the same club) I record what the player's club did next in the return season: sold, released, loaned again, or none (stay). Sister-club loans are compared with outside loans with Fisher tests and logit models controlling for acquisition route, log acquisition fee, whether the fee is known, log loan fee, era and group (standard errors clustered by player). I also train three models to predict loan outcomes with and without the sister-club flag (regularised multinomial logit, random forest, gradient boosting) using 40 splits grouped by player.

**Flows.** Net fees paid and received on sister-club permanent transfers, and for players a club bought from a sister club for a positive fee and later sold to an outside club with a known fee, the resale margin (outside sale fee minus internal price).

**Pair-level model.** The unit is a pair of tracked clubs in a season (2000 to 2025, from the later of the two clubs' first covered season). The outcome is the count of moves between the pair; the treatment is *same owner*, defined from the owner spells. I fit a Poisson pseudo-maximum-likelihood model [@santossilva2006log] with an indicator for both clubs being owned by any group, same country, log activity of each club and season effects, standard errors clustered by pair. Variants drop academy and farm pairs, restrict to seasons when both clubs are owned, drop Red Bull or City Football Group pairs, start in 2015, and add pair fixed effects. A permutation test shuffles owner labels across spells 200 times and re-estimates, and gradient boosting predicts whether a pair trades at all, with and without the same-owner flag, on held-out pairs. A pair-level event study with pair and season fixed effects, event-time dummies (reference −1) and a random-fake-entry placebo asks whether trade rises after two clubs come under one owner.

**Reproducibility.** All code is deterministic (seeded). Software: Python with pandas, statsmodels, SciPy, scikit-learn and matplotlib.

## 5. Results

### 5.1 Before, during and after

**Table 1.** Club-seasons by phase (means).

| Phase | Clubs | Club-seasons | Tier | Points per game | Finish percentile | Spend (€m) | Median spend (€m) | Net spend (€m) |
|---|---|---|---|---|---|---|---|---|
| Before | 108 | 2,391 | 1.51 | 1.48 | 0.59 | 8.7 | 0.0 | +1.7 |
| During | 113 | 822 | 1.37 | 1.57 | 0.64 | 32.0 | 4.75 | +9.9 |
| After | 13 | 28 | 1.57 | 1.54 | 0.62 | 8.9 | 0.06 | −14.1 |

Clubs in a group finish higher (0.64 vs 0.59 of the league), win more points per game (1.57 vs 1.48) and spend about four times as much per season. These pooled means mix different clubs and eras; within the 91 clubs observed in both phases, points per game rise by 0.07 on average (median 0.01) and finish percentile by 0.06 (median 0.01); spending per season rises by €26.6m on average for the 104 clubs with spend data, but the median is only €3.6m and 77% of clubs spend more, so the average is carried by a few large clubs (Figure 1). The after phase has only 13 clubs and 28 club-seasons, so I treat it separately (Section 5.5). Pooled differences cannot separate the effect of the group from the fact that groups choose clubs, which is why I turn to matched comparison clubs.

![Figure 1. League results and spending by phase of MCO membership (club-season means, 95% intervals; bars for spend also show the median).](../output/figures/fig1_phases.png)

### 5.2 Joining a group: difference-in-differences

**Table 2.** Change after joining, relative to matched never-MCO clubs (48 clubs, entry 1999 to 2021; mean club-level effect, 95% bootstrap interval, sign-flip p).

| Outcome | Effect | 95% interval | p | Treated mean before → after | Pre-entry gap to controls |
|---|---|---|---|---|---|
| Points per game | +0.17 | 0.09 to 0.26 | <.001 | 1.39 → 1.52 | −0.01 |
| League finish percentile | +0.15 | 0.09 to 0.22 | <.001 | 0.55 → 0.62 | −0.02 |
| League tier (1 = top) | −0.01 | −0.14 to 0.12 | .87 | 1.50 → 1.51 | −0.07 |
| Spend (€m per season) | +8.9 | 2.2 to 16.9 | .012 | 13.2 → 26.3 | +1.1 |
| Net spend (€m per season) | +9.9 | 3.2 to 18.0 | .007 | −0.1 → 9.3 | −2.2 |
| Arrivals (count) | −0.7 | −2.5 to 0.8 | .41 | 19.1 → 17.7 | +0.7 |

Relative to matched clubs, a club that joins a group gains about 0.17 points per game, which is roughly 6.5 points over a 38-game season, and 0.15 of a finishing percentile, which is about three places in a 20-team league. It spends about €9m more per season and also nets about €10m more, so it is buying, not only selling. It does not buy more players (arrivals are unchanged), so spending rises through bigger fees per player. League tier does not change on average. The treated and comparison clubs are balanced before entry on points and finishing percentile (pre-entry gaps of −0.01 and −0.02), as matching on table position implies.

### 5.3 Timing and the placebo test

Figure 2 shows the gap between treated and comparison clubs by season relative to entry. For points per game and finishing percentile, the gap is close to zero in all five seasons before entry and jumps in the entry season (+0.13 and +0.20) or the next (+0.25 points per game in season 1), and stays elevated through season 6, although the intervals widen as clubs drop out of the sample. Spending shows no trend before entry and rises to €14m in season 1, with a noisier path afterwards. Panel C shows a pattern that matters for how far to trust the design: league tier shows a drift before entry (treated clubs were in a higher division than their matched clubs four and five seasons earlier, then converge), and the placebo test finds a significant tier effect (+0.13, p = .005). For points, finishing percentile, spending and net spending, the placebo effect is small and not significant (0.03, 0.01, −1.4 and −2.3; all p > .2). I therefore read the tier result as uninformative and take the placebo as a warning that clubs may be joined after a dip and then recover, which a design based on matching one season before entry only partly controls for. The flat pre-trends in points and finishing position are evidence against this explanation for those outcomes, not proof.

![Figure 2. Gap between clubs that joined an MCO and matched never-MCO clubs, by season relative to entry (reference: seasons -1 and -2; 95% bootstrap intervals).](../output/figures/fig2_event_profile.png)

### 5.4 Who gains most

**Table 3.** Difference-in-differences by subgroup (mean club-level effect; 95% interval).

| Outcome | Top tier at entry (25) | Lower tier at entry (23) | Entered before 2015 (8) | Entered 2015 or later (40) |
|---|---|---|---|---|
| Points per game | +0.28 (0.15 to 0.40) | +0.06 (−0.06 to 0.18) | +0.41 (0.22 to 0.62) | +0.13 (0.03 to 0.22) |
| Finish percentile | +0.16 (0.09 to 0.24) | +0.14 (0.04 to 0.26) | +0.28 (0.16 to 0.41) | +0.13 (0.06 to 0.20) |
| Spend (€m) | +13.1 (1.1 to 27.3) | +4.3 (0.3 to 9.5) | +31.3 (4.2 to 67.1) | +4.4 (−0.5 to 10.1) |
| Net spend (€m) | +16.5 (4.4 to 30.4) | +2.8 (−0.3 to 7.2) | +25.8 (−1.8 to 61.1) | +6.8 (1.5 to 13.2) |

The gain in points is concentrated in clubs that were already in their top division (+0.28 against +0.06) and in the eight clubs that joined before 2015 (+0.41 against +0.13), which include City, Red Bull's earliest clubs and other long-standing members (Figure 3). Finishing percentile rises in both groups, so lower-division clubs do move up their own league but do not earn many more points per game. The early entrants also spend far more (+€31m a season), which is the strongest pattern in the table and fits investment in the squad. Every subgroup is small (8 to 25 clubs), so the intervals are wide and the splits are descriptive.

![Figure 3. Effect of joining an MCO by subgroup (mean club-level difference-in-differences; 95% intervals; number of clubs in brackets).](../output/figures/fig3_did_forest.png)

### 5.5 After leaving

Of the 116 clubs, 12 have an owner spell that ended by 2025. Table 4 lists them. Three seasons before and after exit, five have enough data (two seasons on each side) for a comparison with their matched clubs; the others are youth and farm sides with no league table, clubs in leagues without data on both sides, or exits that are too recent.

**Table 4.** Clubs that left a group: change in points per game and spending, three seasons before vs three after, relative to matched clubs.

| Club | Entered | Left | Points per game before → after | Change vs controls | Spend before → after (€m) |
|---|---|---|---|---|---|
| ATK | 2014 | 2017 | 1.54 → 1.37 | −0.15 | 0.10 → 0.07 |
| Lille | 2017 | 2020 | 1.57 → 1.80 | +0.28 | 68.3 → 30.8 |
| Barnsley | 2017 | 2022 | 1.14 → 1.62 | +0.58 | 3.5 → 0.3 |
| Den Bosch | 2021 | 2024 | 1.01 → 1.39 | +0.44 | 0.0 → 0.0 |
| Esbjerg | 2021 | 2024 | 1.85 → 1.52 | −0.48 | 0.0 → 0.2 |

On average, points per game rise by 0.14 after leaving (interval −0.23 to 0.47, p = .56) and finishing percentile by 0.13 (−0.11 to 0.38). Spending falls by €13m on average (−28.9 to 0.05), but that is two clubs: Lille cut spending from €68m to €31m after its owner left and Barnsley from €3.5m to €0.3m; the median change is about zero. Three of the five clubs improve their points per game after exit, so I cannot say that leaving a group harms results. Five clubs are too few for any claim about what leaving does; I report them because exit is half of the question the competition abstract posed.

![Figure 4. Change in points per game after leaving an MCO, relative to matched clubs (five clubs with data).](../output/figures/fig4_exit.png)

### 5.6 Sister-club trade is small in total

Across all 116 clubs, 485 of 77,486 unique loans, permanent transfers and free moves (0.63%) are sister-club moves; the shares are 1.3% of loans (276 of 21,403), 0.5% of permanent transfers (146 of 28,996) and 0.2% of free moves (63 of 27,087). The denominator includes every move of a tracked club, mostly with clubs outside the list. In the three-group sample of the earlier version of this study (24 clubs) the sister-club share is 1.8%; adding the other groups lowers it because most groups are loosely connected. Of 30 owner groups, 12 have no sister-club permanent transfer with a recorded fee. In money terms, sister-club permanent fees total €644.8m, 1.9% of the €34.2bn that the group clubs paid in disclosed permanent fees. The share is highest for Udinese and Watford's owner (12.7%), followed by Marinakis (3.4%), BlueCo (3.1%), Eagle Football Holdings (2.8%) and City Football Group (2.8%).

### 5.7 Ownership creates the trade

A small share of any club's moves does not mean ownership ties are unimportant: a club has thousands of possible partners, and the right comparison is with other pairs of clubs. Among the 6,670 pairs of tracked clubs, same-owner pairs average 42.9 moves per 100 pair-seasons (498 moves in 1,161 pair-seasons) against 2.6 for other pairs (4,043 in 154,630). When both clubs are owned but by different groups, the rate is 3.5 per 100 pair-seasons (848 moves in 24,521), so group membership alone does not generate trade.

**Table 5.** Same-owner pairs against other pairs: incidence-rate ratios from Poisson pseudo-maximum-likelihood models (SEs clustered by pair).

| Specification | Pair-seasons | Moves | IRR | 95% interval |
|---|---|---|---|---|
| Baseline | 155,791 | 4,541 | 15.9 | 11.0 to 23.2 |
| Drop academy and farm pairs | 155,751 | 4,495 | 16.9 | 11.1 to 25.5 |
| Only seasons when both clubs are owned | 25,682 | 1,346 | 14.8 | 10.9 to 20.1 |
| Drop Red Bull pairs | 131,233 | 3,940 | 16.7 | 10.7 to 26.1 |
| Drop City Football Group pairs | 127,704 | 3,878 | 16.2 | 10.5 to 24.8 |
| 2015 onward | 70,971 | 2,471 | 14.7 | 10.6 to 20.4 |
| Pair fixed effects | 34,123 | 4,541 | 12.0 | 7.5 to 19.2 |

Same-owner pairs trade about 16 times as often (Table 5; Figure 5); the estimate stays between 14.7 and 16.9 across the variants and is 12.0 with pair fixed effects. Shuffling owner labels gives a null median of 0.9 and a 95th percentile of 2.1; none of 200 draws reaches the observed value. Gradient boosting agrees in direction, but its gain is modest because most of the prediction comes from being in the same country (the flag raises held-out AUC from 0.849 to 0.857). The largest pair flows are Udinese and Watford (72 moves), Salzburg and Liefering (46, a farm pair excluded from the main estimate), Pachuca and León (46) and Salzburg and Leipzig (27). With all groups included the ratio is 16, below the 26 estimated on the three largest groups alone: the larger groups trade more with their sister clubs, and the estimate for the largest three was imprecise (interval 10 to 69).

![Figure 5. Pair-level model: incidence-rate ratios for same-owner pairs under seven specifications (A) and the shuffled-owner null (B).](../output/figures/fig5_dyad_model.png)

**Table 6.** Event study: moves between a pair of clubs relative to the season before both are owned by one group (IRR; pair and season fixed effects; 235 treated pairs).

| Event time | IRR | 95% interval |
|---|---|---|
| 4 or more seasons before | 0.35 | 0.16 to 0.77 |
| 3 before | 0.61 | 0.18 to 2.15 |
| 2 before | 0.96 | 0.39 to 2.36 |
| Season 0 | 5.7 | 2.9 to 11.1 |
| 1 after | 7.5 | 3.8 to 14.8 |
| 2 after | 6.2 | 2.8 to 13.8 |
| 3 after | 4.1 | 2.0 to 8.5 |
| 4 or more after | 4.1 | 1.9 to 8.8 |

Trade between a pair is close to its season −1 level in the seasons before entry (the earliest bin is lower, 0.35) and jumps by roughly sixfold in the entry season (Table 6; Figure 6). A single post-entry dummy gives a ratio of 12.2 (7.7 to 19.4). The placebo assigns each treated pair a random fake entry season; its median ratio is 2.9 (95% range 2.2 to 4.7). That the placebo median is above one means part of the rise reflects when pairs happen to trade, not only the entry date, and I do not fully separate the two; the observed 12.2 is still well outside the placebo range. Only 74 of the 528 moves in treated pairs occur before entry, so the pre-entry coefficients are imprecise. First trades often accompany the purchase itself, and groups may buy clubs partly because they expect to trade with them, so the estimate is a descriptive before and after comparison and not a causal effect.

![Figure 6. Event study of trade between two clubs around the season they come under one owner (IRR relative to season -1, log scale).](../output/figures/fig6_network_event_study.png)

### 5.8 Pricing

Among sales with both fees above zero, 57 are sister-club sales and 3,102 are outside sales. Sister-club sales have a median markup of 1.25x against 1.07x (mean 3.7x against 3.4x); a Mann-Whitney test gives p = .083, a regression with group fixed effects gives a geometric ratio of 1.28 (p = .14), and a permutation test on mean markup gives p = .89. Without the four Salzburg to Leipzig sales (Haidara 23.8x, Keïta 19.8x, Šeško 12.7x, Upamecano 8.4x) the mean markup is 2.8x, below the outside mean, and the geometric ratio is 1.08 (p = .63). Other extreme sister-club sales include Botafogo to Lyon (Jeffinho, 33.3x on a €0.3m purchase) and Udinese to Watford (Peñaranda, 13.8x). At the same time, the sample also contains sister-club sales at a heavy loss (Watford to Udinese, Isaac Success, 0.12x; Roberto Pereyra, 0.11x), so sister-club prices spread widely in both directions. The earlier three-group sample, with 18 sister-club sales, found a significant median gap (1.97x vs 1.12x); with 57 sales the gap narrows to a non-significant 1.25x against 1.07x, which suggests the earlier result came from a few Salzburg transfers.

**Table 7.** Pricing comparisons, sister-club vs outside sales (all groups).

| Outcome | Sister | Outside | Test |
|---|---|---|---|
| Markup, median (n) | 1.25x (57) | 1.07x (3,102) | Mann-Whitney p = .083 |
| Markup, geometric ratio, group FE | 1.28 | | p = .14 |
| Markup excl. Salzburg to Leipzig, mean (n) | 2.8x (53) | 3.4x (3,102) | geometric ratio 1.08, p = .63 |
| Book profit, 5-year, all sales, mean (n) | €3.1m (128) | €1.5m (17,220) | Welch p = .005; FE diff €1.4m, p = .010 |
| Book profit, fee-bearing sales only, mean (n) | €5.3m (76) | €5.2m (5,234) | Welch p = .88; FE diff −€0.1m, p = .90 |
| Share of exits that are undisclosed | 29.2% (195) | 26.1% (26,576) | Fisher p = .33; adjusted OR 1.68 (0.96 to 2.95), p = .069 |
| Share of exits that are free | 29.7% (195) | 52.5% (26,576) | Fisher p < .001; adjusted OR 0.42 (0.29 to 0.62), p < .001 |

**Book profit.** Over all sales, sister-club sales show higher mean book profit (€3.1m against €1.5m, p = .01), but the outside sample includes many free exits that produce zero profit mechanically. Among fee-bearing sales alone, the gap is gone (€5.3m against €5.2m, p = .88). Sister-club exits are far less often free (29.7% against 52.5%), which fits the fact that sister-club moves are more often loans or purchases than contract expiries. My book-profit measure is a straight-line measure, not UEFA's squad-cost adjustment, which neutralises related-party gains by design [@uefa2025clfs]. The share of undisclosed fees is slightly higher among sister-club exits (29.2% against 26.1%) and the adjusted odds ratio is 1.68 (p = .069), so there is weak evidence of somewhat more opacity in the larger sample, where the three-group sample suggested none.

### 5.9 Loans

I find 6,974 completed loans, 6,856 once returns in the current season are dropped; 6,763 are sister-club or outside loans, of which 80 are sister-club loans.

**Table 8.** Outcome after a completed loan.

| Outcome | Sister (n = 80) | Outside (n = 6,683) | Fisher p | Adjusted OR (95% CI), p |
|---|---|---|---|---|
| Stay (no exit in return season) | 28.8% | 44.6% | .005 | 0.70 (0.43 to 1.15), p = .16 |
| Sold | 22.5% | 8.9% | <.001 | 1.89 (1.06 to 3.38), p = .031 |
| Released | 12.5% | 10.1% | .46 | 0.99 (0.46 to 2.09), p = .97 |
| Loaned again | 36.2% | 36.4% | 1.00 | |

Sister-club loans are followed less often by the player staying and more often by a sale (Figure 7). The adjusted odds ratio for a sale is 1.89 and holds in every robustness check (first loan only, no academy-route players, leaving out Red Bull, City Football Group or BlueCo in turn, and resolved outcomes only: odds ratios 1.63 to 2.23, p between .015 and .13); the odds ratio for staying is 0.58 to 0.78 and not significant on its own after adjustment. A multinomial model gives a relative risk of 2.16 for a sale against staying (p = .023). Sister-club loans often involve players the lender paid a fee for, so the pattern fits a group using loans to hold or showcase players it later sells, but I observe neither the player's age nor the reason for the loan, and 80 loans is a small sample. Prediction models trained on acquisition route, fees, timing, duration and group confirm that the flag adds almost no information: adding it changes held-out log loss by −0.0003 to +0.0026 and AUC by under 0.002, while loan duration is by far the most important feature.

![Figure 7. Outcomes after a completed loan, sister-club vs outside loans (A), and held-out log-loss gain from adding the sister-club flag to prediction models (B).](../output/figures/fig7_loans.png)

### 5.10 Where the money goes

Sister clubs paid each other €644.8m in 86 transfers with a recorded fee. Flagships are net payers and feeders net recipients: RB Leipzig paid a net €197.8m to sister clubs, Manchester City €61.9m, Chelsea €56.0m, Olympiacos €27.4m and Udinese €18.7m; Red Bull Salzburg received a net €198.4m, Strasbourg €56.0m and Troyes €45.8m. Leipzig's payments are almost the mirror image of Salzburg's receipts, and Salzburg to Leipzig alone accounts for €198.7m in 13 transfers.

I follow the 49 players a club bought from a sister club for a positive fee and later sold to an outside club with a known fee. The clubs paid €360.3m internally and resold the players for €668.3m, a margin of €308.0m, 53% of resales had a positive margin and the median margin is €0.5m. Leipzig bought 13 such players for €181.3m and resold them for €306.4m (margin €125.1m); Manchester City bought four for €41.9m and resold them for €109.3m (margin €67.4m); Strasbourg's single resale returned a margin of €41.5m. The margin is concentrated, and it should not be read as profit created by the network: it includes the development that happens at the flagship after purchase, a general market rise for the player and the survival of players who were resold at all. Watford, which bought six players from Udinese, lost €0.9m overall on them and Udinese lost €8.0m on three.

## 6. Robustness

- **Comparison clubs.** Results use six comparison clubs per treated club by table position the season before entry; the matching is on level, not on trend, so the pre-entry gap is the visible check (Figure 2).
- **Windows.** Entry between 1999 and 2021 and k = −4 to −1 versus 0 to 4. I did not vary these.
- **Clustering.** Effects are inferred by bootstrap over treated clubs, so clubs under the same owner (for example the six NewCity Capital clubs) are treated as independent; with 25 owners in the sample, this makes the intervals somewhat too narrow.
- **Placebo.** Time placebo is clean for points, finishing percentile, spending and net spending, and fails for league tier (Section 5.3).
- **Three-group sample.** Restricting the network analysis to the 24 clubs of City Football Group, Red Bull and BlueCo reproduces the earlier version of the paper: same-owner pairs trade 26 times as often (10 to 69), and post-entry trade rises 10.5-fold (3.7 to 29.5; placebo median 1.7). With all groups the ratios are 16 and 12.2. Pricing on three groups gave a significant median gap (1.97x vs 1.12x, p = .029) that disappears without four Salzburg to Leipzig sales and with the wider sample.
- **Definition of sister-club move.** Farm and academy links are excluded; counting them as sister-club sales moves the markup ratio from 1.28 to 1.29 (p = .14).
- **Permutation.** The shuffled-owner null uses 200 draws (500 in the three-group sample).

## 7. Limitations

1. **Selection.** Groups choose clubs. A club may be bought because its owner expects it to rise, because it is cheap after a dip, or because of its league or city. The matched-control design handles level at entry and the pre-trend check supports it for points and finishing position, but it cannot remove selection on unobserved prospects, and the tier placebo shows the problem is real for at least one outcome.
2. **Sample size and period.** Only 48 clubs support the entry analysis, 8 of them entered before 2015, and entry dates cluster in the late 2010s and early 2020s (the median entry season in the list is 2020), so most clubs have only a few seasons after entry. Five clubs support the exit analysis.
3. **Spending is a partial measure.** It counts transfer fees on Transfermarkt only. It excludes wages, infrastructure, and fees Transfermarkt does not report; it is in nominal euros; and a club with no recorded fees has zero spend, which is common in lower leagues.
4. **Fees are reported, not audited.** Transfermarkt fees can exclude add-ons, and undisclosed fees are not recorded [@herm2014crowd; @peeters2018wisdom; @coates2022wisdom; @poli2022econometric].
5. **No player characteristics.** I have no age, position or contract length, which are the main drivers of fees [@poli2024transferfees; @muller2017marketvalue; @frick2007labormarket]. A fair-value test needs them, and the loan analysis cannot control for ability or age.
6. **Ownership dates are not audited.** Entry and exit seasons come from the holdings list. They match widely reported acquisition years for the largest clubs (for example Salzburg 2005, Manchester City 2008, Leipzig 2009), but I did not audit each club against external sources, and owner structures change in ways a single date cannot capture (for example 777 Partners' holdings now under A-Cap).
7. **Matching of loans and spells.** Loans and spells are matched by player and club, and some returns or exits are missing from the source.
8. **Right-censoring.** The current season is incomplete and is dropped.
9. **Group and club coverage.** The list covers 116 men's clubs. Clubs I could not resolve to a Transfermarkt page (nine) are excluded, and the list reflects my compilation and not the full set of MCOs.
10. **Pair-level scope.** The pair and event-study models use only pairs of tracked clubs, so they speak to who trades within and across the networks, not to the whole market. Only 79 same-owner pairs record any move.
11. **Prediction check.** The loan models use few features and, with 80 sister-club loans, cannot detect small differences. Performance across splits is not an independent sampling interval.

## 8. Discussion

**What joining a group does.** Relative to comparable clubs, clubs that join a group win more points and finish higher, and spend more on transfers. The gain is not visible before entry and appears in the entry season or the next. This fits a story in which group money and a pipeline of players lift a club, and it is strongest for clubs that were already in the top division and for the earliest entrants. It also fits a story in which owners pick clubs on the way up. The data can neither confirm nor rule out either; what they do rule out is a story in which membership reliably drags results down, in this sample.

**For regulators.** The share of moves that are sister-club moves is small, 0.6% overall, and the share of permanent spending is about 2%. A rule about related-party pricing would therefore apply to few deals, and in the sample pricing is not clearly different from outside pricing. The risk lies in concentration and in how deals are used: a few routes (Salzburg to Leipzig, Udinese and Watford, Strasbourg to Chelsea) carry most of the money, and sister-club loans lead to sales much more often than other loans do. The finding that ownership explains who trades with whom (16 times the rate of other pairs) argues for monitoring named routes between sister clubs rather than the whole market, and for requiring full fee disclosure: the share of undisclosed fees is not lower for sister-club exits. Because UEFA's squad-cost rules already neutralise related-party book profit [@uefa2025clfs], pricing matters most for statutory accounts and for league-level related-party rules such as the Premier League's [@premierleague2025aptvoid].

**For clubs and owners.** The results are consistent with groups raising spending and results at the clubs they buy, and with feeder clubs serving as a source of players who can be bought at a low price and resold elsewhere at a margin, although half of the resales lose money or break even. A club considering a group should expect more spending and a better league finish on average, but also a greater chance that its loans end in a sale.

**For future work.** The natural next steps are a fair-value model for each sister-club fee using player age, position, contract length and performance [@poli2024transferfees; @muller2017marketvalue; @frick2007labormarket]; owner-level clustering and staggered-adoption estimators for the entry analysis; and wages and financial statements to measure investment directly. A longer panel will make the exit analysis possible.

## 9. Conclusion

Clubs that join a multi-club ownership group do better in the league and spend more on transfers than comparable clubs that do not, with no sign of a prior trend in points or finishing position; gains are concentrated in clubs that were already in the top flight and in earlier entrants. Too few clubs have left a group to say what leaving does. Inside the networks, sister-club moves are a small share of all moves but ownership is what creates them, with same-owner pairs trading about 16 times as often as other pairs; pricing is not clearly different from outside deals; sister-club loans lead to sales more often; and the money and the resale margin run along a few routes. Because joining a group is a choice, these are before and after comparisons against matched clubs, not causal effects. For regulators, the practical implication is to focus on the few routes that carry the value and on how loans are used, and to require full fee disclosure.

## References

::: {#refs}
:::

## Appendix

**Table A1.** Owner groups and number of clubs included (from the holdings list).

| Owner group | Clubs |
|---|---|
| City Football Group | 12 |
| Red Bull GmbH | 10 |
| NewCity Capital (Chien Lee) | 9 |
| A-Cap (formerly 777 Partners) | 6 |
| Blitzer Global Football Holdings (David Blitzer) | 6 |
| Public Investment Fund (PIF) | 5 |
| Eagle Football Holdings (John Textor), Tony Bloom, Gérard López, Grupo Pachuca, V Sports, Black Knight Football Group | 4 each |
| Marinakis group, DSM Football World, United World Group, Amber Capital, The Friedkin Group, RedBird Capital Partners, Atlético Madrid, Qatar Sports Investments, INEOS, Core Sports Capital | 3 each |
| Mansour Group, Pozzo Family, Kroenke Sports & Entertainment, King Power, Joe Mansueto, ALK Capital, Hobra (Dietmar Hopp), BlueCo | 2 each |

The full list with entry and exit seasons, Transfermarkt identifiers and verification results is in `data/tm/mco_clubs_final.csv` and `data/tm/id_verification.csv`.
