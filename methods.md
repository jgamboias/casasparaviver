# How the atlas answers its questions

This page explains how each of the atlas's questions is answered. The nine questions, and where each one is in the atlas:

| Question | Where it is in the atlas |
|---|---|
| Q1. Where are the poorly insulated homes? · Q2. How much does building age explain? | 1 The homes (and the walls, windows and roofs pages) |
| Q3. Are homes in the coldest zones better insulated? · Q4. Where are homes at risk of overheating? · Q5. What if summers get one class hotter? | 2 The climate |
| Q6. Does income show in home renovation? · Q7. Who is exposed? | 3 The people |
| Q9. Are newly certified homes getting better? | 4 The change |
| Q8. How far can the certificates be trusted? | 5 What the data see |

Each question opens with a short summary in plain words. The detail follows, and the alternatives that were considered are folded away under "Alternatives considered".

For each question it covers:

- what is measured;
- how it is computed, and why that way;
- other methods that could have been used, and which one was followed;
- the limits of the answer.

Every alternative carries a **status**:
- **under review**: a choice that may still change; published values use the method described;
- **kept as a check**: computed and published beside the main result;
- **set aside**: considered and not used, with the reason.

All numbers are from build `20261130T145725`. The code files are listed, with links, at the end. The terms used in the atlas are explained in its glossary.

> **Words used here**
> - **Certificate**: an energy certificate (Energy Certification System, SCE, run by ADENE) for one home or one whole building. "Homes" below always means *certified* homes, and counts are certificates.
> - **Parish (freguesia), municipality (município), district (distrito)**: Portugal's three administrative levels. The atlas uses the 2,936 parishes of mainland Portugal and Madeira (2013 boundaries), in 289 municipalities (278 on the mainland, 11 in Madeira). The mainland has 18 districts; Madeira and Porto Santo are treated as two more.
> - **Climate zones**: the building regulation puts every place in a winter zone, from I1 (mildest) to I3 (coldest), and a summer zone, from V1 (mildest) to V3 (hottest). The zone depends on location and altitude.
> - **Share**: of all the certificates in a parish that describe an element (for example, windows), how many in every 100 have a given feature (for example, single glazing).
> - **Adjusted estimate**: a parish's share, steadied against chance. In parishes with few certificates it is pulled toward the municipality's share, so chance doesn't create extremes (see "Small parishes" below).
> - **Uncertainty range (95% interval)**: the range the true value very probably lies in, given how many certificates there are.
> - **Rank correlation (Spearman's ρ)**: from −1 to +1. It measures how far two parish rankings agree: 0 is no relation, and ±0.5 is a clear but loose relation.

---

## Before the questions: what every answer rests on

### The data

- **Energy certificates.** 1,711,592 valid residential certificates (February 2026 release). Each one describes one home, or one whole building, as the certifier found it:
  - its walls, roof and windows;
  - its construction period;
  - its climate zone.

  Certificates exist only for homes that were sold, rented, built or renovated, or certified voluntarily. They are **not a census of homes**. Question 8 measures how much of the stock they cover.
- **Census 2021 (INE, small-area statistics).** Per small area: dwellings, residents, ages, and buildings by construction period.
- **INE tables.** Mean income per taxpayer (2021 and 2024), overcrowding and rooms per person.
- **Monthly certificate statistics (ADENE).** Counts of certificates issued per month, municipality and energy class, 2014–2026. Used only for question 9.

### From a certificate to a parish

The certificate file gives the parish as free text. That text is matched to the 2013 official parish list for mainland Portugal and Madeira (2,936 parishes; the Azores publish no certificates), in this order:

1. a hand-made table of old or variant names (1.1% of certificates);
2. exact name (93%);
3. the name of one of the parishes merged into a 2013 union (1.2%);
4. the start of a longer name (under 0.1%);
5. a list of several old parishes that all belong to one union (4.2%);
6. close spelling (0.3%).

99.8% of certificates are matched. The other 2,886 count in municipality and national figures, but not in parish figures.

Boundaries are the 2013 ones, as in the census geography (BGRI 2021). The parishes restored by Law 25-A/2025, in effect from the installation of the bodies elected in the 2025 local elections, appear within the unions they belonged to: the census counts and boundaries the atlas relies on follow the 2013 map.

### What counts as a "weak" element

Each certificate gets **one class per element**: the class of its main wall, roof or window, meaning the type that covers the largest area. Ties go to the worse class, so a certificate is never counted as better than its data show.

| Element | Weak when | Note |
|---|---|---|
| Walls | no insulation | One wall type in the certificate list, "rendered single or double wall, after 1960", doesn't say whether it is insulated. It is the main wall of 55% of certificates. So walls are always shown as a **range**: a low reading counts that type as insulated, a high reading as uninsulated. |
| Windows | single glazing | 23% of certificates describe no windows, more often in old buildings. |
| Roof | no insulation | Only 31% of certificates describe a roof, mostly houses and top-floor flats. |

Each share counts only the certificates that describe that element. For example, single glazing is a share of certificates with windows, not of all certificates.

### Small parishes: adjusted estimates and intervals

**The idea.** A parish with 20 certificates gives a very noisy share: the true value could be about 20 points higher or lower, enough to move it two colour classes on the map. So every map built from certificates shows an **adjusted estimate** instead of the raw share.

- The estimate is a weighted average of the parish's own share and its municipality's share.
- The municipality's share counts as if it were about 15–25 extra certificates (about 50 for the heat maps).
- A parish with 20 certificates therefore ends up roughly halfway between its own share and its municipality's. A parish with 2,000 moves by about 1%.
- Technically this is an empirical-Bayes beta-binomial model ("shrinkage").

Maps not built from certificates (income, age, coverage) are not adjusted.

**Details.**

- **Small municipalities.** In a municipality with fewer than 3 parishes that have data for the map, the municipality's share would be mostly the parish's own, so the pull would go nowhere. Those parishes are pulled toward their **district** instead. Porto Santo, a district of one parish, uses Madeira's.
- **The interval.** Each estimate has a 95% interval. It accounts for three things:
  - the parish's own number of certificates;
  - the uncertainty in how strong the pull should be;
  - the uncertainty in the municipality's own share.
- **Calibration check.** Shares are simulated from the fitted model, using the real parish sizes and municipality structure, and the method is run on them.
  - The 95% intervals contained the true value 95% of the time.
  - When shares are generally low it was 94.5%, and 93.5% when the true share is under 3%.
  - Small municipalities have too few parishes for this check to say much: 6 parishes, with 97% in one scenario and 87% in the other.
- **Display rule.** The site shows the estimate from 15 certificates, with the observed share beside it in the readout. The raw share on its own is considered usable from 30 certificates.

::: details Alternatives considered: choices under review in the adjusted estimates

| Question | Method followed | Alternatives |
|---|---|---|
| **A. Should a parish's own certificates count in the target it is pulled toward?** *Under review.* | Yes, the parish is included. Where one parish holds most of a municipality's certificates, its target is mostly its own share. | **Leave the parish out**: the target becomes the municipality's share without that parish (in municipalities with 3 or more parishes). Values change little, by a median of 0.04 points and at most about 2 points on the glazing map. The largest changes are in mid-sized parishes that hold half or more of a small municipality's certificates. Small neighbours of a dominant parish hardly move: without themselves, their target is still mostly the dominant parish. |
| **B. What target is used when the district has fewer than 3 parishes with data?** *Under review.* | The national share. Today this affects one parish on one map: Bacelo e Senhora da Saúde (Évora), on "If V2 gets hotter". It is the only parish in its district with assessable homes in summer zone V2. Its estimate is 0.05% (interval 0.03–0.07%); its own share is 0.17% (1 of 573 assessable homes). | (1) Use the parish's own share: the value becomes 0.17%, which breaks the rule that a parish is never pulled toward itself. (2) Use a neighbouring district: needs a rule for which one. (3) Mark the parish "not applicable": blanks a parish that has data. |
| **C. How much uncertainty is allowed for the municipality's share?** *Under review.* | The municipality's share is re-estimated many times from its parishes, picked again at random. With only a few parishes, that makes the share look less uncertain than it is: with 3 parishes, about a fifth less. So the spread is scaled up by √(G/(G−1)), where G is the number of parishes with data in the municipality (or district, where that is the target). It widens intervals only in municipalities with few parishes; its effect on the maps is small. | Drop the scaling and accept slightly narrower intervals in municipalities with few parishes. |
| **D. How often is the method tested?** *Under review.* | One calibration check, for single glazing. | **One calibration check per map** built from certificates: walls, roofs, any weak element, cold-zone walls and the three heat maps. It checks that the intervals are honest *if the model is right*; it cannot show that the model is wrong for an indicator. The heat-map problem (Q4) was of that second kind, and was caught by checking estimates against the zone caps. |

:::

---

## Q1. Where are the poorly insulated homes?

**In short.** For each parish, we counted how many certificates describe uninsulated walls, single glazing or an uninsulated roof, out of those that describe that element. In parishes with few certificates, the value is pulled toward the municipality's to avoid chance extremes. Walls have two values because one very common wall type doesn't say whether it is insulated.

**What is measured.** Per parish, four shares of certificates:

- uninsulated walls (lower and upper reading);
- single glazing;
- uninsulated roof;
- at least one weak element.

**How, and why.**

1. Each share counts only the certificates that describe that element.
2. The maps show the adjusted estimate with its uncertainty range (95% interval). The raw share of every parish is in the downloadable data; it is considered reliable from 30 certificates.
3. Nationally:
   - single glazing 44%;
   - uninsulated roofs 62%;
   - uninsulated walls 21% (lower reading) to 75% (upper reading);
   - at least one weak element 55–77%.
4. **One class per certificate: the element type with the largest area.** For single glazing two other readings were computed: by area (44.4%, the same) and "any single-glazed window" (46.8%). They were not computed for walls or roofs.
5. **Missing windows are not filled in.** Filling them in from certificates of the same parish and period moves single glazing by less than 0.1 point.
6. **Madeira is a special case for walls.** Its certifiers rarely use the ambiguous wall type, which makes its lower wall reading look worse. The site text says so.

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Class of the largest-area element | For single glazing: area-weighted share, and "any single-glazed window". *Kept as checks.* |
| Missing windows left out | Missing windows filled in from parish × period (published as a separate column). *Kept as a check.* |

:::

**Limits.**

- These are certificates, not homes.
- Roofs are recorded for only a third of certificates.
- Certificates without windows also have worse walls than others of the same age (1961–2005: 16–34% uninsulated against 12–19%). If their windows are worse too, single glazing is understated. Filling them in moves it by less than 0.1 point, but that assumes they are like the recorded ones.
- "At least one weak element" can only count elements that were described, so it is a lower bound where roofs or windows are missing.

---

## Q2. How much does building age explain?

**In short.** Older homes were built without insulation, so part of every map is simply building age. We worked out what each parish would have if its homes, period by period, were like the national average, and mapped the difference ("allowing for age"). Age explains most of the differences between parishes, but not all: within the same construction period, parishes differ more than chance alone would give.

**What is measured.** Old homes were built without insulation, so a map of weak elements is partly a map of building age. Q2 asks how much is left once age is taken out, and where old homes have been upgraded or recent ones have weak elements.

**How, and why.**

1. **Rates by construction period**, nationally. Single glazing is 63–72% in every period before 1981, and 3% after 2006.
2. **Spread between parishes within one period**, compared with what chance alone would give. Within a period, the differences between parishes are 1.5 to 3 times as large as chance alone would produce.
3. **Expected vs observed.** A parish's expected share is what it would have if every home had the national rate for its construction period.
   - The period mix explains 63% of the differences between parishes for glazing and 78% for roofs.
   - The rest, observed minus expected, is the part that age does not explain. It is also adjusted, here toward the expected value. The site shows it as the **"allowing for age"** view of the walls, windows and roofs maps.
4. **A model that separates municipality from parish differences.** This is a simplified version of the standard model for this (a "mixed" logistic model), checked by simulation. It also accounts for building type (house or flat).
   - Take two parishes with the same mix of building ages and types. Typically, the odds of single glazing in the worse one are 1.6 times those in the better one (1.4 times if both are in the same municipality).
   - For a share near 45%, 1.6 times the odds is roughly 45% against 57%.
   - Its 95% intervals contained the true value about 93% of the time in simulation.
5. **Old homes upgraded, recent homes with weak elements.** Three separate shares each.
   - Among pre-1961 certificates: double or triple glazing 36%, explicitly insulated walls 9%, insulated roof 21%. These homes were built without insulation, so these are retrofits.
   - Among post-1990 certificates: single glazing 23%, explicitly uninsulated walls 19%, uninsulated roof 46%.
   - The ambiguous wall type is left out of both.
6. **Do the four building age groups hold?** The groups are: masonry before 1960, concrete frame 1961–80, cavity wall 1981–2005, and after 2005.
   - The four groups explain 60% of the differences between periods for glazing and 90% for roofs.
   - Walls can't test them, because the wall types are defined by age.
   - The certificates can't confirm the 1981–2005 "cavity wall" group: 60–80% of its walls are recorded with the ambiguous type, and single glazing changes sharply inside it (67% in 1991–95, 15% in 2001–05).
7. **Re-weighting to the census stock.** Certificates over-represent recent homes. So each parish's rate per age band is re-weighted to the census's count of buildings in each of its five age bands, using the municipality's or district's rate where the parish has too few certificates in a band.
   - Single glazing among certificates that describe both windows and construction period, for homes built before the census, is 47% (44% among all certificates that record windows).
   - Re-weighted to the census age mix it is 57%: 56.6% by buildings, 56.3% by dwellings.
   - Of the gap from the 44% national figure, 2.6 points come from leaving out post-census homes, 9.3 from which periods get certified, and 0.3 from counting buildings rather than dwellings.

::: details Alternatives considered

| | Method followed | Alternatives |
|---|---|---|
| Model for step 4 | Simplified moment-based version, checked by simulation (about 93%) | (1) The full mixed model. *Set aside for now;* the simplified version is checked by simulation. (2) **Penalised quasi-likelihood**: the current estimate repeated 3–5 times on adjusted data. It is expected to reduce the remaining under-estimate of the municipality-level differences, but would need its own simulation check. It would change the downloadable parish effects and the odds ratios quoted above; no site text quotes them. *Under review.* |
| Census weights | Buildings per age band for the parish values, and for the version also adjusted by building size. Dwelling weights are computed only nationally. | **Dwellings per age band everywhere.** Each small area's dwellings are spread over its buildings' age bands. This removes the "buildings, not dwellings" caveat. It is itself an approximation: it assumes dwellings are spread evenly over a small area's buildings. The exact source, an INE table of dwellings by building period, is not held. Nationally the difference is 0.3 points; in parishes of blocks of flats it could be larger. *Under review.* |

:::

**Limits.**

- The wall types partly encode age, so walls are a weak test of how much age explains.
- Retrofit shares are upper bounds, because the old homes that describe windows or roofs may be the renovated ones.

---

## Q3. Are homes in the coldest zones better insulated?

**In short.** We compared walls in the coldest winter zones with walls in the mild zone, for homes of the same age. Walls are uninsulated about as often in the cold zones as in the mild zone: certified homes in the cold zones are not better insulated.

**What is measured.** Uninsulated walls among certificates in winter zone I3, the coldest. I2 + I3 are also taken together, because I3 holds only 2.7% of certificates (45,969).

**How, and why.**

1. **Has the stock adapted to the cold?** Element shares are compared by winter zone. Each zone's rates are re-weighted to the same national mix of construction periods, so that the older stock of the interior doesn't drive the comparison. Madeira is left out because of how its certifiers record walls.
   - Answer: certified homes on the mainland are not better insulated in the cold zones.
   - Walls are uninsulated in 20–74% of homes in I2 + I3, against 19–76% in I1.
2. **Per parish.** The map shows the share of uninsulated walls among certificates in I2 or I3 (high reading: the ambiguous wall type counted as uninsulated), adjusted like the Q1 maps.
   - I3 alone has too few certificates for a map: 298 parishes have 30 or more.
   - Parishes with no cold-zone certificates are **not applicable** and left blank, which is different from "too few".

**Note.** If an I3-only map is ever added, it should be built like the heat maps (Q4), because then the zone would cap the value.

**Limits.** A parish can span two zones because of altitude.

---

## Q4. Where are homes at risk of overheating?

**In short.** A home is counted as at risk of overheating when it combines an uninsulated roof, more sun-facing glass than half of similar homes, and a hot summer zone. This can only be judged for certificates that describe the roof and which way the windows face, mostly houses and top-floor flats. The result depends a lot on what counts as "a lot of glass".

**What is measured.** A certificate is **at risk** when all three hold:

- its main roof is uninsulated;
- its south, south-west and west glazing is at or above the median for its building type (4.9 m² for houses, 3.6 m² for flats);
- it is in a hot summer zone: V2 or V3 (V3 only, for the strict version).

The risk can only be judged when both a roof and oriented windows are described: 22% of certificates, mostly houses and top floors. Among those, 28% are at risk nationally, and 13% in V3.

**How, and why.**

1. **"Large glazing" is relative to the building type.** Houses have more glass than flats, so one national threshold would flag mostly houses. Window rows without an orientation are handled by scaling the oriented south and west share up to the certificate's total glass.
2. **Sensitivity.** Parishes with many uninsulated roofs (old, rural) tend to have small windows. Parishes with large windows (recent) tend to have insulated roofs (ρ −0.71).
   - A flag that needs both picks out the parishes in between, and small changes in the threshold change which ones.
   - Across five threshold variants the national share runs from 20% to 30%, and parish rankings agree with the default at ρ 0.50–0.96.
3. **Per parish, respecting the climate zone.** The zone is set by location and altitude, not by chance, so a parish whose assessable homes are all in mild zone V1 cannot have any risk. The share is therefore split in two:
   - (share of assessable homes in V2/V3) × (share at risk among them);
   - only the second part is adjusted toward the municipality, and the zone share is taken as observed;
   - no parish can show more risk than its zone mix allows;
   - parishes with every assessable home in V1 (for example Folgosinho and Sabugueiro) are **not applicable**.

::: details Alternatives considered

| | Method followed | Alternatives |
|---|---|---|
| Threshold for "large glazing" | Median for the building type, on scaled area | National median (raw or scaled), top third, "half of all glass faces south or west". *Kept as checks.* |
| Parishes with very few in-zone certificates. *Under review.* | When a parish has only one certificate in the zone and its municipality's rate is close to 0% or to 100%, the estimate's distribution is so lopsided that its average (the published value) falls outside its own 95% interval. The interval is **widened to contain the estimate**. Affected parishes: 3 shown on "If V2 gets hotter", and 6 on the strict version (which has no map); all values are under 0.25%. Four strict-version parishes, all in Vila Nova de Gaia, have an interval of zero width. | (1) Publish the **median** instead of the average as the estimate, for every parish. The median always lies inside the interval, but all values would move slightly, and the estimates would no longer add up exactly to the certificate counts. (2) Hide parishes with few in-zone certificates: with a threshold of 5, 120 of the 1,563 parishes now shown on "If V2 gets hotter" would disappear. (3) Relax the site's "estimate inside its interval" rule: the site would then show an estimate outside its own interval for these parishes. |

:::

**Limits.**

- The flag describes houses and top floors only.
- Shading is not usable in the data.
- The flag is sensitive to its threshold.

---

## Q5. What if summers get one class hotter?

**In short.** We moved every home up one summer zone and counted again. It is an exercise on today's zones, not a climate forecast.

**What is measured.** Every certificate's summer zone moves up one class (V1→V2, V2→V3; V3 stays V3), and the Q4 flag is recomputed.

**What it turns out to be.** Moving every zone up one class turns V2 into V3. So the homes that would newly count as "at risk in the hottest zone" are exactly the at-risk homes in V2 today: 59,356 certificates, which would join the 48,232 already at risk in V3. Under the broader definition (V2 or V3), only homes now in V1 can enter: 1,345 certificates. The site states it as that: a what-if on today's zones, not a projection.

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| One-class shift of today's zones | A real warming scenario: shift the regulation's reference summer temperatures (+1 °C, +2 °C, by region and altitude) and score how far each place sits from each threshold. *Set aside:* those tables are not held locally. |

:::

**Limits.** V3 has no class above it, so the hottest places can't get hotter in this exercise.

---

## Q6. Does income show in home renovation?

**In short.** We compared parish income with how many weak elements homes have, and with how many old homes have been improved. Richer parishes have about as many weak elements as poorer ones, but more of their old homes have an upgraded element (an upper bound).

**What is measured.** Parish mean income per taxpayer (2021) against two things:

- the **level** of weak elements;
- **upgrades of old homes**: pre-1961 homes with a better element, which is what "getting fixed" means.

**How, and why.**

1. **Rank correlations**, nationally and within each district. The within-district version removes the north/south and coast/interior contrasts. Intervals come from resampling whole municipalities, because neighbouring parishes resemble each other.
   - Levels show almost no relation with income: single glazing −0.08.
   - Upgrades do: windows +0.22, walls +0.25, roofs +0.47.
2. **A regression** of window upgrades on income.
   - It compares parishes in the same district and of similar density.
   - It uses the 593 parishes with at least 30 pre-1961 certificates with windows.
   - **Weights.** Big urban parishes have many certificates. Weighted by certificate count, the 21 parishes of Lisboa held a third of the weight. So no parish counts for more than the parish at the 95th percentile of certificate counts.
   - **Result.** 10% more income goes with about 2 percentage points more old homes with upgraded windows, for example 36% instead of 34% (95% interval 1.0–2.4). Across weightings it is 1.3 to 2.1 points. The direction holds in every version; the size depends on how much the cities weigh.
3. **Income tenths of residents.** Parishes are ranked by income and cut into ten groups of equal population, with shares pooled over all their certificates.
   - Window upgrades stay at 29–35% in the eight poorest tenths, then reach 38% and 50% in the two richest.
   - Roof upgrades go from 13% to 30% (37% in the ninth tenth).
4. **Exceptions.** Wealthy parishes with poor glazing (144) and poor parishes with good glazing (62). A parish is counted only when its whole interval sits in its glazing third.
5. **Residents in high single-glazing parishes, by income quarter** (lowest to highest): 30%, 32%, 47% and 24%, with intervals.

::: details Alternatives considered

| | Method followed | Alternatives |
|---|---|---|
| Regression weights. *Under review.* | Certificate counts, capped at the 95th percentile. Unweighted, square-root, uncapped and without-Lisboa fits are kept as checks. | Make another weighting the default, or report only the range. |
| Checking how much single places drive the result. *Under review.* | For this regression: the largest municipality's share of the weight, the fit without it, and the middle value of the resampled fits. | Also show which 10 parishes alone move the result most (Cook's distance), for this regression and for the Q8 coverage model, and the Q8 fit without its largest municipality. |
| Caveat sentence on the site | "These are upper bounds: only about half of these certificates describe the windows, and about 40% the roof, and the old homes that describe them may be the very ones that were renovated." The roof share (39.9% of pre-1961 certificates describe a roof) is a published number. | The earlier version mentioned windows only. *Replaced.* |

:::

**Limits.**

- These are parish-level co-locations, not proof that the same people live in the homes.
- Income is a mean per taxpayer, not per household; the median is withheld for most parishes.
- Upgrade shares are upper bounds.

---

## Q7. Who is exposed?

**In short.** We checked whether older people and overcrowded households live mostly in the parishes with the weakest homes. They live there in about the same proportion as everyone else, perhaps slightly more.

**What is measured.** Are people aged 65 or over, and overcrowded households, concentrated where homes are worst insulated (cold) or most at risk of overheating (heat)?

**How, and why.**

1. **Rank correlations** of each population layer with each indicator, nationally and within district. Older residents live in older buildings: the over-65 share correlates at ρ 0.60 with the glazing *expected from building age*, against 0.46 with the observed glazing.
2. **Over- or under-represented in the top fifth.** Parishes are ranked on the estimate, so small parishes don't fill the top.
   - The fifth of parishes with the highest estimated single glazing is home to 18.5% of all residents and 19.9% of people over 65. The ratio is 1.08 (95% interval 1.00–1.17): about the same, or slightly more.
   - Overcrowded households: ratio 1.14.
   - For heat risk, people over 65 are spread like everyone else: ratio 0.99.
3. **Two-variable maps** (thirds × thirds): over-65 × heat risk, and income × single glazing.

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Top fifth of shown parishes, ranked on estimates | Other cut-offs (top tenth, top third). *Under review.* Ranking on raw shares. *Set aside:* it was the earlier method, and small parishes filled the top. |

:::

**Limits.**

- These are co-locations, not proof that the same people live in the least insulated homes.
- Neighbouring parishes are similar (a spatial check confirms it strongly), so the intervals come from resampling whole municipalities.

---

## Q8. How far can the certificates be trusted?

**In short.** We compared the number of certificates with the number of homes in the census, parish by parish, and the age of certified homes with the age of all homes. Certificates cover about a quarter of homes, more in rented, newer and richer areas, and they over-represent recent homes, so the atlas's figures tend to be optimistic.

**What is measured.** **Certificates per home** (coverage) = valid certificates ÷ family dwellings (census 2021), by parish. Certificates for homes built after the census are left out of the count.

- Nationally: 28% of family dwellings, or 40% if divided by homes of usual residence only.
- Median parish: 15%.

**How, and why.**

1. **What goes with the number of certificates per home.** It is compared with income, rented share, recent construction, blocks of flats, vacant or second homes and density. The comparison is on a ratio scale, so a parish going from 10% to 20% counts the same as one going from 20% to 40%.
   - Together these account for 64–71% of the variation, depending on whether big parishes weigh more (79% once the district is added).
   - Rented, recent and richer parishes have more certificates in every version.
   - This describes associations, not causes.
2. **Does coverage bias what the certificates show?** Inside each parish, certificates' construction periods are compared with the census mix.
   - Even counting only whole-building certificates (closer to the census's unit), the two newest census age bands (2001–2010 and 2011–2021) weigh 12–13 points more among certificates than in the census, whether coverage is high or low.
   - The effect on single glazing is shown in Q2 (47% among certificates with windows and period described → 57% with each period's real weight).

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Census mix by buildings, compared with whole-building certificates | Census mix by **dwellings** (each small area's dwellings spread over its buildings' age bands), compared with all certificates. This removes the unit caveat, but it is itself an approximation: it assumes dwellings are spread evenly over a small area's buildings. *Under review.* |
| How much single places drive the model: not shown for this model | See Q6. *Under review.* |

:::

**Limits.**

- Residential certificates are valid for 10 years (Decree-Law 101-D/2020, art. 23(1)(b)); the atlas uses only valid ones.
- Detached single-family buildings with 50 m² of floor area or less are exempt from certification (art. 18(2)(a), referring to art. 9(1)), so very small houses may be under-represented.
- The file has no issue date per certificate.
- There is no sales variable to compare the number of certificates with.

---

## Q9. Are newly certified homes getting better?

**In short.** We followed the energy class of the certificates issued each year for existing homes. The average class improves by about 0.027 class steps a year: at this pace, one step in about 37 years. Most municipalities show no clear trend.

**What is measured.** The energy class mix of certificates issued each year for **existing homes**, 2014–2026, nationally and per municipality. Classes are scored A+ = 1 … F = 8. This is the **flow** of new certificates, not the stock.

**How, and why.**

1. **Breaks in the series.** The monthly mean class jumps in January 2016 and January 2017, while floor area and CO₂ per m² stay flat.
   - The timing matches two amendments of the regulation's calculation rules (Portaria 379-A/2015 and Portaria 319/2016).
   - So these are probably method changes, not changes in the homes. This is probable, not confirmed.
   - Trends are therefore computed only after the last break: 2017–2025.
2. **National trend.**
   - Between 2017 and 2025, certificates in the good classes (A+ to B-) went from 10% to 13%, and those in the poor classes (E–F) from 33% to 30%.
   - The average class improved by about 0.027 class steps a year, roughly one step in 37 years.
   - Allowing for the smaller size of homes certified lately, and for region, changes this very little.
3. **Per municipality.** A weighted straight-line trend in the yearly mean class.
   - Its uncertainty is the larger of two estimates: one from sample sizes, one from year-to-year scatter.
   - Municipalities need at least 30 certificates every year.
   - A municipality is "improving" or "worsening" only when its 95% interval excludes zero: 64 improving, 6 worsening, 184 with no clear trend. About 13 would be flagged by chance alone.
   - The map shows each municipality's class (improving, worsening, no clear trend). The trend adjusted toward the national one is in the data file (`slope_eb`).

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Weighted straight-line trend of the mean class, with conservative uncertainty | An **ordinal model**, which treats the classes as ordered categories rather than as numbers 1–8; it is the standard model for class counts. It needs substantial new code. The national sentences would change little; the municipality map would get better-founded trends. *Under review.* |

:::

**Limits.**

- This is a flow, not the stock; the mix of homes that change hands varies by year.
- The cause of the two breaks still needs confirming against the amendments.
- 2026 is partial.

---

## Where to look

| Topic | File |
|---|---|
| Every number in this document | the four notebooks: [q1_q2_insulation](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q1_q2_insulation.py), [q3_q5_climate](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q3_q5_climate.py), [q6_q7_people](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q6_q7_people.py), [q8_q9_coverage_flow](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q8_q9_coverage_flow.py) |
| Every number quoted on the site | [site/static/data/](https://github.com/jgamboias/casasparaviver/tree/main/site/static/data) (`facts*.json`) |
| Matching certificates to parishes | [pipeline/parishes.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/parishes.py), [pipeline/crosswalk_manual.csv](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/crosswalk_manual.csv) |
| Element classes | [pipeline/envelope.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/envelope.py) |
| Adjusted estimates, intervals, calibration | [pipeline/stats.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/stats.py) (`eb_shares`, `eb_calibration`) |
| Every method choice and its effect | [sensitivity.csv](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/figures/sensitivity.csv) |
| Published columns | the data dictionary on the site; technical notes in [README.md](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/README.md) |
| Full rebuild | [scripts/build_data.sh](https://github.com/jgamboias/casasparaviver/blob/main/scripts/build_data.sh) |
