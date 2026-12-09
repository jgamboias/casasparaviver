# How the atlas answers its questions

This page explains how each of the atlas's questions is answered. The questions, and where each one is in the atlas:

| Question | Where it is in the atlas |
|---|---|
| Q1. Where are the poorly insulated homes? · Q2. How much does building age explain? | 1 The homes (and the walls, windows and roofs pages) |
| Energy classes | 1 The homes (energy classes page) |
| Renters, rents and prices | 1 The homes |
| Q3. How far can the certificates be trusted? | 5 What the data see |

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

All numbers are from build `20261202T230000`. The code files are listed, with links, at the end. The terms used in the atlas are explained in its glossary.

> **Words used here**
> - **Certificate**: an energy certificate (Energy Certification System, SCE, run by ADENE) for one home or one whole building. "Homes" below always means *certified* homes, and counts are certificates, except for **homes lived in** (Q2, step 8), which are census habitual residences.
> - **Parish (freguesia), municipality (município), district (distrito)**: Portugal's three administrative levels. The atlas uses the 2,936 parishes of mainland Portugal and Madeira (2013 boundaries), in 289 municipalities (278 on the mainland, 11 in Madeira). The mainland has 18 districts; Madeira and Porto Santo are treated as two more.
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

  Certificates exist only for homes that were sold, rented, built or renovated, or certified voluntarily. They are **not a census of homes**. Question 3 measures how much of the stock they cover.
- **Census 2021 (INE, small-area statistics).** Per small area: dwellings, residents, ages, and buildings by construction period.
- **INE tables.** Mean income per taxpayer (2021 and 2024).
- **Monthly certificate statistics (ADENE).** Counts of certificates issued per month, municipality and energy class, 2014–2026. Used only for the energy classes and question 3.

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

Each certificate gets **one class per element**: the class of its main wall, roof or window, meaning the type that covers the largest area (by the area of each element type in the file, not by its heat loss). Ties go to the worse class, so a certificate is never counted as better than its data show.

Walls and roofs are read **as the certificate reads them**: insulation that the certifier could not document counts as none, as in the certificate's own calculation (Manual SCE, Despacho 6476-H/2021, §7–8 and Tabelas 25–26: the default walls and roofs are all uninsulated).

| Element | Weak when | Note |
|---|---|---|
| Walls | no insulation in the certificate | Recorded as uninsulated, or of the **default wall type**, "rendered single or double wall, after 1960". That type is a row of the manual's table of default values (Tabela 25, U = 0.96–2.20 W/m²·°C, all uninsulated): the type for walls whose make-up and insulation the certifier can't establish. It is the main wall of 55% of certificates. The atlas used to show walls as a range between two readings (that type counted as insulated, or as uninsulated); it now uses the certificate's own reading, and reports how many of these walls are physically uninsulated as a separate estimate (Q1). |
| Windows | single glazing | 23% of certificates describe no windows. They are concentrated in certificates issued in 2016–17 (43% describe windows, against 84% later; the issue date is approximated by the certificate number) and in homes built before 1961. Every home has windows, so these are gaps in the file. |
| Roof | no insulation in the certificate | Only 31% of certificates describe a roof. In a flat in the middle of a block the roof isn't part of the home, but only about half of the certificates for whole houses describe a roof either, at every issue date; the file doesn't show why. A missing roof is a gap in the file, not a home without a roof. |

Each share counts only the certificates that describe that element. For example, single glazing is a share of certificates with windows, not of all certificates.

Floors, ventilation and air-tightness, and thermal bridges also raise a home's heating needs, in old homes by as much as any one of these elements. The atlas doesn't map them; floors are in the certificate file and could be added the same way as roofs.

### Small parishes: adjusted estimates and intervals

**The idea.** A parish with 20 certificates gives a very noisy share: the true value could be about 20 points higher or lower, enough to move it two colour classes on the map. So every map built from certificates shows an **adjusted estimate** instead of the raw share.

- The estimate is a weighted average of the parish's own share and its municipality's share.
- The municipality's share counts as if it were about 15–25 extra certificates.
- A parish with 20 certificates therefore ends up roughly halfway between its own share and its municipality's. A parish with 2,000 moves by about 1%.
- Technically this is an empirical-Bayes beta-binomial model ("shrinkage").

Maps not built from certificates (coverage) are not adjusted.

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
| **B. How much uncertainty is allowed for the municipality's share?** *Under review.* | The municipality's share is re-estimated many times from its parishes, picked again at random. With only a few parishes, that makes the share look less uncertain than it is: with 3 parishes, about a fifth less. So the spread is scaled up by √(G/(G−1)), where G is the number of parishes with data in the municipality (or district, where that is the target). It widens intervals only in municipalities with few parishes; its effect on the maps is small. | Drop the scaling and accept slightly narrower intervals in municipalities with few parishes. |
| **C. How often is the method tested?** *Under review.* | One calibration check, for single glazing. | **One calibration check per map** built from certificates: walls, roofs and any weak element. It checks that the intervals are honest *if the model is right*; it cannot show that the model is wrong for an indicator. |

:::

---

## Q1. Where are the poorly insulated homes?

**In short.** For each parish, we counted how many certificates describe uninsulated walls, single glazing or an uninsulated roof, out of those that describe that element. In parishes with few certificates, the value is pulled toward the municipality's to avoid chance extremes. Walls count as uninsulated when the certificate gives them no insulation, as in its own calculation; a separate estimate says how many of them are physically uninsulated.

**What is measured.** Per parish, four shares of certificates:

- walls without insulation in the certificate;
- single glazing;
- uninsulated roof;
- at least one weak element.

**How, and why.**

1. Each share counts only the certificates that describe that element.
2. The maps show the adjusted estimate with its uncertainty range (95% interval). The raw share of every parish is in the downloadable data; it is considered reliable from 30 certificates.
3. Nationally:
   - single glazing 44%;
   - uninsulated roofs 62%;
   - walls without insulation in the certificate 75%: 21% recorded as uninsulated and 55% of the default type;
   - at least one weak element 77% (55% counting only walls recorded as uninsulated).
4. **One class per certificate: the element type with the largest area.** For single glazing two other readings were computed: by area (44.4%, the same) and "any single-glazed window" (46.8%). They were not computed for walls or roofs.
5. **Missing windows are not filled in.** Filling them in from certificates of the same parish, period and issue-date band moves single glazing by 0.3 points (44.7% against 44.4%).
6. **How many default-type walls are physically uninsulated?** The file can't say for each wall, but the other elements of the same homes can. In every period before 1991, homes with a default-type wall have single glazing and uninsulated roofs as often as homes whose wall is recorded as uninsulated, and far more often than homes with insulated walls (1981–90: 75% single glazing and 93% uninsulated roofs, against 76% and 92% with walls recorded as uninsulated, and 34% and 36% with insulated walls; see `figures/q1_wall_default_evidence.csv`). Before 1991 there were no thermal rules. So:
   - counting default-type walls as uninsulated before 1991 only gives 49% of walls physically uninsulated;
   - counting them as uninsulated before 2006 (1991–2005 homes look like uninsulated ones on windows but not on roofs) gives 72%;
   - so between about half and three quarters of walls are physically uninsulated. The certificate's 75% is close to the top of that range.
   This rests on the assumption that certificates issued before July 2021, under earlier manuals, used the default type in the same way; their manuals are not held.
7. **Madeira.** Its certifiers rarely use the default wall type (7% of its walls, against 55% nationally); in 1961–2005 they record 88% of walls explicitly as uninsulated. With the certificate's reading, its walls (80% without insulation) compare with the mainland's, and the site no longer marks them.
8. **Wall labels that contradict the period.** 29,512 certificates (1.7%) have a main wall labelled "before 1960" in a home built later, or "after 1960" in a home built before; in 1946–1960 the "after 1960" label is 13%. Either label is uninsulated, so the wall class doesn't change.

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Class of the largest-area element | For single glazing: area-weighted share, and "any single-glazed window". *Kept as checks.* |
| Missing windows left out | Missing windows filled in from parish × period (published as a separate column). *Kept as a check.* |

:::

**Limits.**

- These are certificates, not homes.
- Roofs are recorded for only a third of certificates, and for only about half of those for whole houses.
- Certificates without windows also have worse walls than others of the same age (1961–2005: 16–34% uninsulated against 12–19%). If their windows are worse too, single glazing is understated. Filling them in moves it by 0.3 points, but that assumes they are like the recorded ones.
- "Weak" is a yes/no: an uninsulated wall can lose two or three times as much heat as another uninsulated wall, and single glazing about twice as much as double glazing; the labels don't give U-values.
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
   - The default wall type is left out of both.
6. **Do the age groups hold?** The groups follow the breaks of the thermal regulation, not construction methods: before 1961; 1961–1990 (no thermal rules); 1991–2005 (first regulation, RCCTE, Decree-Law 40/90); 2006–2013 (RCCTE 2006); 2014 on (REH 2013 and the 2021 rules). The regulation itself treats buildings from before 1960, 1960–1990 and after 1990 differently (Portaria 349-B/2013, Tabela I.04). The certificate label "after 2006" is open-ended (2006 to today) and is left out.
   - The five groups explain 79% of the differences between periods for glazing and 97% for roofs.
   - Walls can't test them, because the wall labels are split by age.
   - Among walls with an explicit type, insulated ones go from 20% in 1981–90 to 31% in 1991–95, 45% in 1996–2000 and 68% in 2001–05: the first regulation is a break. Single glazing also changes inside 1991–2005 (67% in 1991–95, 15% in 2001–05).
   - These replace the earlier groups (masonry before 1960, concrete frame 1961–80, cavity wall 1981–2005, after 2005), which explained 60% and 90%: "cavity wall" named a construction method that spans the 1990 break.
7. **Re-weighting to the census stock.** Certificates over-represent recent homes. So each parish's rate per age band is re-weighted to the census's count of buildings in each of its five age bands, using the municipality's or district's rate where the parish has too few certificates in a band.
   - Certificates labelled "after 2006" are split over the census bands 2001–2010 and 2011–2021, and the part after the census, in proportion to their municipality's certificates in 2006–2010, 2011–2013, 2014–2020 and "after 2021" (`pipeline/census.py`, `band_weights`). They used to go to 2001–2010 whole.
   - Single glazing among certificates that describe both windows and construction period, for homes built before the census, is 48% (44% among all certificates that record windows).
   - Re-weighted to the census age mix it is 57%: 56.9% by buildings, 56.5% by dwellings.
   - Of the gap from the 44% national figure, 3.5 points come from leaving out post-census homes, 9.0 from which periods get certified, and 0.4 from counting buildings rather than dwellings.
8. **Homes, not certificates.** "2.3 million homes" is easier to grasp than a share of certificates, so the atlas also counts **homes lived in**: habitual residences in the census (classic family dwellings used as someone's usual home, 4,057,507 in 2021). Vacant and second homes are left out, because nobody lives in them.
   - Each small census area's homes lived in are spread over its buildings' age bands, and the parish's rate per band (step 7) is applied to them. This assumes homes are spread evenly over a small area's buildings: an approximation.
   - Homes with a problem = that re-weighted share × the parish's homes lived in. A parish count is published where its re-weighted share is (at least 80% of its homes in age bands with a rate, and at least 30 certificates describing the element). Municipality and national counts are sums of the parish counts, so they add up.
   - Nationally: single glazing in about 2.29 million homes lived in (56%; 95% interval 2.22 to 2.35 million); walls between 1.14 million (recorded as uninsulated) and 3.52 million (not credited with insulation); uninsulated roofs 3.20 million (79%); at least one weak element 3.61 million (89%). These shares are higher than the certificate shares because the census stock is older than the certified homes.
   - Intervals. National: the municipalities are resampled 1,000 times (cluster bootstrap); each resample gives a share of homes with the problem, applied to all homes lived in. Parish: the adjusted estimate's 95% interval, moved by the re-weighting (re-weighted share minus adjusted estimate), times its homes. Municipality: the same with the plain (Wilson) interval of its certificates. Parish and municipality intervals are approximate.
   - Limits: homes built after the 2021 census are not counted; many certificates describe no windows or roof, so each rate uses the certificates that describe that element. For roofs, the rate among certificates that describe a roof is applied to every home, so the count reads as homes in buildings with an uninsulated roof: a flat in the middle of a block is not directly under it.
9. **Houses or flats?** Work on the walls and roof of a building with several homes needs the condominium's agreement; windows are usually each owner's own decision.
   - The file says whether a whole building was certified (Edifício, 31%) or a unit under horizontal property (Fração, 69%). A Fração is usually a flat, but not always: 12% of Fração certificates are in buildings of 1–2 floors, possibly houses. The strict reading counts only a Fração in a building of 3 or more floors; the two readings give almost the same shares.
   - The share of Fração rises with the period: 46–55% of certificates before 1961, 75% in 1981–1990. In 1961–1990 houses and flats have weak elements equally often (97%), so the 1961–1990 peak is not a flat effect; before 1961, houses are worse (96% against 90%). See `figures/q2_type_period.csv`, with Wilson intervals.
   - Homes: within each parish, the cells age band × type are fitted (iterative proportional fitting, as for the version adjusted by building size) to its homes lived in by age band and to its homes in buildings with 1–2 and with 3+ dwellings. The census counts *buildings* by size, not homes, so the homes in 3+ dwelling buildings are a range: all classic family dwellings minus those in 1–2 dwelling buildings, which are between 1 and 2 per such building (and at least 3 per building with 3 or more). Nationally that is 32% to 49% of homes lived in; occupancy is assumed the same in both kinds of building. INE's published tables seen so far don't give this total for a check.
   - Result: of the 3.61 million homes lived in with a weak element, between 32% and 49% (1.17 to 1.77 million) are in buildings with 3 or more homes. The split is the same for windows (32–48%) and for walls or roof (32–49%). Parish shares are in `share_weak_multi_lo`/`_hi`.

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

## Q3. How far can the certificates be trusted?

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
   - Even counting only whole-building certificates (closer to the census's unit), the two newest census age bands (2001–2010 and 2011–2021) weigh 10–12 points more among certificates than in the census, whether coverage is high or low. Certificates labelled "after 2006" are split over the bands as in Q2.
   - The effect on single glazing is shown in Q2 (48% among certificates with windows and period described → 57% with each period's real weight).

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Census mix by buildings, compared with whole-building certificates | Census mix by **dwellings** (each small area's dwellings spread over its buildings' age bands), compared with all certificates. This removes the unit caveat, but it is itself an approximation: it assumes dwellings are spread evenly over a small area's buildings. *Under review.* |
| How much single places drive the model: not shown for this model | Show the largest municipality's share of the weight, the fit without it, and the 10 parishes that alone move the result most (Cook's distance). *Under review.* |

:::

**Limits.**

- Residential certificates are valid for 10 years (Decree-Law 101-D/2020, art. 23(1)(b)). The file holds the certificates ADENE calls valid: its notes (`Pressupostos.xlsx`) define these as certificates not replaced (by a correction or a newer certificate). They say nothing about the 10-year period.
- Detached single-family buildings with 50 m² of floor area or less are exempt from certification (art. 18(2)(a), referring to art. 9(1)), so very small houses may be under-represented.
- The file has no issue date per certificate. The certificate number rises with the issue date: calibrated against the monthly statistics, numbers below 25 million are about 2016–17 and numbers from 30 million about July 2021 on. The atlas uses this only to group certificates (missing windows, Q1).
- Certificates are also required for financing programmes and tax benefits (art. 18(1)(f)–(g)), so part of the coverage comes from subsidised renovations.
- **Counts that don't reconcile.** The file (10 February 2026) holds 1,711,592 residential certificates. The monthly statistics count 1,475,893 issued for homes (existing, and completed new or renovated) in the 120 months before it, February 2016 to January 2026: the file holds 16% more. The gap is in 99% of municipalities (8% to 20% more, 10th to 90th percentile) and in the non-residential file too (231,314 against 195,924, 18% more). Two readings fit: the file keeps certificates older than 10 years that were never replaced, or the two sources count differently. A per-municipality fit of the file's count on certificates issued before and within the window cannot separate them (95% intervals: −0.08 to 1.11 per earlier certificate, 0.94 to 1.16 per certificate in the window). It doesn't change any share, but under the first reading coverage is up to 16% too high. To be asked of ADENE.
- There is no sales variable to compare the number of certificates with.

---

## Energy classes

**In short.** The energy classes page and the classes chart on the homepage show the energy class of the certificates issued for existing homes from July 2021, when the current calculation rules took effect.

**What is measured.** The energy class mix of certificates issued for **existing homes**, nationally and per municipality, from ADENE's monthly statistics: 700,981 certificates from July 2021 to September 2026. The homepage shows the last full year (2025). This is the **flow** of new certificates, not the stock.

**Why only from July 2021.** The class comes from the ratio of the home's energy to that of a *reference version of the same home* (Manual SCE, Eq. 162 and Tabela 108). A stricter reference worsens the class of an unchanged home; a looser one improves it. The rules changed three times since 2014:

- **January 2016, confirmed.** The monthly mean class jumps by +0.64 while floor area and CO₂ per m² stay flat. Portaria 349-B/2013, Tabela I.01, scheduled stricter reference U-values from 31 December 2015 (walls in zone I1 0.50 → 0.40 W/m²·°C, roofs 0.40 → 0.35, windows 2.90 → 2.80).
- **January 2017, probable.** A drop of 0.19 in one month; the timing matches Portaria 319/2016, whose tables are not held.
- **July 2021, known.** The 2020 regime (Decree-Law 101-D/2020, Portaria 138-I/2021, Manual SCE) took effect on 1 July 2021 and set the reference U-values back to their 2013 values (Manual SCE, Tabela 96: walls in I1 0.50). The mean class improves by about 0.09 between the quarters either side. June 2021 also has a rush of certificates (15,445, against about 10,000 in a normal month).

Certificates from before July 2021 were rated under other rules, so they are not pooled with later ones.

**Limits.**

- This is a flow, not the stock; the mix of homes that change hands varies by year.
- The class is relative and nominal: it compares the home with a reference version of itself, heated to 18 °C all day for the whole season; homes without heating are rated as if heated by electric heaters. It is not the energy a household uses.

---

## Renters, rents and prices

**In short.** Two comparisons on the homes page, both between areas, not between homes: parishes with more rented homes against their weak elements, and municipalities with more E and F certificates against their rents and prices. No source says whether a certified home is rented, nor links a certificate to a rent or a price.

**Renters or owners (by parish).**

- **Rented share**: rented habitual residences ÷ all habitual residences, per parish (2021 census, BGRI). Nationally 22%.
- **Correlation**: weighted Spearman of the rented share with the parish's adjusted shares, over the parishes shown on the maps, weighted by certificates; 95% intervals from resampling municipalities. Single glazing: +0.16 (0.06 to 0.24); at least one weak element: +0.11 (−0.03 to 0.23).
- **Adjusted difference**: weighted least squares of the adjusted share on the rented share, with the parish's building age mix (shares before 1946, 1946–80, 1981–2000), density (log) and income per taxpayer (log, 2021) as controls; weights = certificates capped at their 95th percentile; errors clustered by municipality. Rented homes are concentrated in cities (Spearman with density 0.69), so the controls matter. Single glazing: +2.3 points per 10 points more rented homes before the controls, −0.6 after (−2.1 to 1.0). At least one weak element: +1.4 before, 0.0 after (−1.6 to 1.5).
- **Chart**: parishes ranked by rented share and cut into five groups with the same number of homes lived in; each group's shares pooled over its certificates.

**Rents and prices (by municipality).**

- **Rents**: INE 0012600, median rent per m² of new lease contracts of family dwellings, 2024 (latest year). INE withholds it where there are too few contracts: 29% of municipalities; 205 remain.
- **Prices**: INE 0012255, median value per m² of sales of existing family dwellings, 2024; 285 municipalities.
- **E/F share**: certificates for existing homes in classes E or F since July 2021 (energy classes section).
- **Model**: log rent (or price) per m² on the E/F share, with the share of homes lived in with a weak element, income per taxpayer (log, 2024), density (log), building age mix and NUTS III region fixed effects, so each municipality is compared with its neighbours; errors clustered by NUTS III region. Per 10 points more E/F certificates: rents −10% (−14% to −6%), prices of existing homes −13% (−16% to −9%). Without the region effects: −16% and −24%. Rank correlations without controls: −0.85 (rents), −0.90 (prices).

**Limits.**

- Both are associations between areas. A lower municipal rent where E and F are common does not show that an E or F home rents for less; other differences between municipalities may remain.
- Rents are for new leases only, and are missing where there are few.
- The certificate's reason (sale or rental) is not recorded, so certificates can't be split into rented and owner-occupied homes.

---

## Where to look

| Topic | File |
|---|---|
| Every number in this document | the notebooks: [q1_q2_insulation](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q1_q2_insulation.py), [q6_q7_people](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q6_q7_people.py) (renters, rents and prices), [q8_q9_coverage_flow](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q8_q9_coverage_flow.py), and [scripts/class_mix.py](https://github.com/jgamboias/casasparaviver/blob/main/scripts/class_mix.py) for the energy classes |
| Every number quoted on the site | [site/static/data/](https://github.com/jgamboias/casasparaviver/tree/main/site/static/data) (`facts*.json`) |
| Matching certificates to parishes | [pipeline/parishes.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/parishes.py), [pipeline/crosswalk_manual.csv](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/crosswalk_manual.csv) |
| Element classes | [pipeline/envelope.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/envelope.py) |
| Adjusted estimates, intervals, calibration | [pipeline/stats.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/stats.py) (`eb_shares`, `eb_calibration`) |
| Every method choice and its effect | [sensitivity.csv](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/figures/sensitivity.csv) |
| Published columns | the data dictionary on the site; technical notes in [README.md](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/README.md) |
| Full rebuild | [scripts/build_data.sh](https://github.com/jgamboias/casasparaviver/blob/main/scripts/build_data.sh) |
