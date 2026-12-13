# How the atlas answers its questions

This page describes the method used to answer each of the atlas's questions. The table shows where in the atlas each question is covered.

| Question | Where it is in the atlas |
|---|---|
| [Where are the poorly insulated homes?](#q1) · [How much does building age explain?](#q2) | [The homes](../the-homes/) (and the [walls](../the-homes/walls/), [single glazing](../the-homes/single-glazing/) and [roofs](../the-homes/roofs/) pages) |
| [Energy classes](#classes) | [The homes: energy classes](../the-homes/energy-classes/) |
| [Renters, rents and prices](#rented) | [Income: renting](../income/renting/) |
| [The people: income, age and deaths](#people) | [The people](../the-people/) · [Income](../income/) · The climate (winter deaths; coming soon) |
| [How far can the certificates be trusted?](#q3) | [What the data cover](../data/) |

Each section opens with a short summary in plain words. It then sets out what is measured, how it is computed and why that way, and the limits of the answer. Other methods that could have been used are collected in folded tables headed "Alternatives considered", which also show which one was followed.

Each alternative has one of three statuses:

- **under review**: the choice may still change; published values use the method described;
- **kept as a check**: the alternative is computed and published beside the main result;
- **set aside**: it was considered and is not used; the reason is given.

All numbers are from the version of {built}. The code files are listed, with links, at the end of the page. The terms used in the atlas are explained in its glossary.

> **Terms used on this page**
> - **Certificate**: an energy certificate for one home or one whole building, issued under the Energy Certification System (SCE), run by ADENE. On this page "homes" always means *certified* homes, and counts are of certificates. The exception is **occupied homes** ([building age](#q2), step 8), which are census habitual residences.
> - **Parish (freguesia), municipality (município), district (distrito)**: Portugal's three administrative levels. The atlas covers the 2,936 parishes of mainland Portugal and Madeira (2013 boundaries), in 289 municipalities (278 on the mainland and 11 in Madeira). The mainland has 18 districts; Madeira and Porto Santo are treated as two more.
> - **Share**: of the certificates in a parish that describe an element (for example, windows), how many in every 100 have a given feature (for example, single glazing).
> - **Adjusted estimate**: a parish's share, corrected to reduce the effect of chance. In parishes with few certificates the share is pulled toward the municipality's share, so that chance does not produce extreme values (see "Small parishes" below).
> - **Uncertainty range (95% interval)**: the range that, given the number of certificates, very probably contains the true value.
> - **Rank correlation (Spearman's ρ)**: a measure, from −1 to +1, of how far two rankings of parishes agree. A value of 0 means no relation; ±0.5 means a clear but far from perfect relation.

---

## Before the questions: what every answer rests on

### The data

- **Energy certificates.** 1,711,592 valid residential certificates (February 2026 release). Each certificate describes one home, or one whole building, as the certifier found it: its walls, roof and windows, its construction period and its climate zone.

  Certificates exist only for homes that were sold, rented, built or renovated, or that the owner chose to have certified. **Certificates are not a census of homes.** Question 3 measures how much of the housing stock they cover.
- **Census 2021 (INE, small-area statistics).** For each small area: dwellings, residents, ages, and buildings by construction period.
- **INE tables.** Mean income per taxpayer (2021 and 2024).
- **Monthly certificate statistics (ADENE).** Number of certificates issued per month, municipality and energy class, between 2014 and 2026. They are used only for the energy classes and question 3.

### From a certificate to a parish

The certificate file gives the parish as free text. That text is matched to the 2013 official list of parishes of mainland Portugal and Madeira (2,936 parishes; no certificates are published for the Azores). The matching rules are applied in this order, with the share of certificates each one matches:

1. a hand-made table of old or variant names (1.1% of certificates);
2. the exact name (93%);
3. the name of one of the parishes merged into a parish union in 2013 (1.2%);
4. the start of a longer name (under 0.1%);
5. a list of several old parishes that all belong to the same union (4.2%);
6. a close spelling (0.3%).

99.8% of certificates are matched. The other 2,886 count in municipality and national figures, but not in parish figures.

Parish boundaries are those of 2013, which are the ones used in the census geography (BGRI 2021). The parishes restored by Law 25-A/2025, in effect from the installation of the bodies elected in the 2025 local elections, appear within the unions they belonged to, because the census counts and boundaries the atlas relies on follow the 2013 map.

### What counts as a "weak" element

Each certificate gets **one class per element**: the class of its main wall, roof or window, meaning the type that covers the largest area. What counts is the area of each element type recorded in the file, not its heat loss. Ties go to the worse class, so that no certificate counts as better than its data show.

Walls and roofs are read **as the certificate reads them**: insulation that the certifier could not document counts as none, as in the certificate's own calculation (Manual SCE, Despacho 6476-H/2021, §7–8 and Tabelas 25–26, where the default walls and roofs are all uninsulated).

| Element | Weak when | Note |
|---|---|---|
| Walls | no insulation in the certificate | The wall is recorded as uninsulated or is of the **default wall type**, "rendered single or double wall, after 1960". That type is a row of the manual's table of default values (Tabela 25, U = 0.96–2.20 W/m²·°C, all uninsulated) and applies to walls whose make-up and insulation the certifier cannot establish. It is the main wall of 55% of certificates. The atlas used to show walls as a range between two readings, with that type counted as insulated or as uninsulated. It now uses the certificate's own reading, and reports separately an estimate of how many of these walls are physically uninsulated ([“Where are the poorly insulated homes?”](#q1)). |
| Windows | single glazing | 23% of certificates describe no windows. These are concentrated in certificates issued in 2016–17 (only 43% describe windows, against 84% later; the issue date is approximated by the certificate number) and in homes built before 1961. Every home has windows, so these are gaps in the file. |
| Roof | no insulation in the certificate | Only 31% of certificates describe a roof. In a flat in the middle of a block the roof is not part of the home, but only about half of the certificates for houses describe a roof either, whatever the issue date; the file does not show why. A missing roof is a gap in the file, not a home without a roof. |

Each share counts only the certificates that describe the element in question. For example, the share of single glazing is computed over certificates that describe windows, not over all certificates.

Floors, ventilation and air-tightness, and thermal bridges also raise a home's heating needs; in old homes, by as much as any one of the three elements above. The atlas does not map them. Floors are in the certificate file and could be added in the same way as roofs.

### Small parishes: adjusted estimates and intervals

In a parish with 20 certificates, the observed share is very unstable: the true value could be about 20 points higher or lower, enough to move it two colour classes on the map. For that reason, maps built from certificates show an **adjusted estimate** instead of the observed share.

The adjusted estimate is a weighted average of the parish's share and its municipality's share. The municipality's share weighs as much as about 15–25 extra certificates. A parish with 20 certificates therefore ends up roughly halfway between its own share and its municipality's, while a parish with 2,000 certificates moves by about 1%. Technically, this is an empirical-Bayes beta-binomial model ("shrinkage").

Maps not built from certificate shares (the coverage map, of certificates per home) are not adjusted.

**Details.**

- **Small municipalities.** In a municipality with fewer than 3 parishes that have data for the map, the municipality's share would be almost entirely the parish's own, and the adjustment would have no effect. Those parishes are pulled toward their **district's** share instead. Porto Santo, a district of one parish, uses Madeira's.
- **The interval.** Each estimate has a 95% interval, which allows for three sources of uncertainty: the parish's number of certificates, the strength of the adjustment, and the municipality's own share.
- **Calibration check.** Shares were simulated from the fitted model, using the real parish sizes and municipality structure, and the method was run on them. The 95% intervals contained the true value 95% of the time. When shares are generally low they contained it 94.5% of the time, and 93.5% when the true share is under 3%. Small municipalities have too few parishes for this check to be conclusive: 6 parishes, with 97% in one scenario and 87% in the other.
- **Display rule.** The site shows the adjusted estimate from 15 certificates, with the observed share beside it. The observed share on its own is considered usable from 30 certificates.

::: details Alternatives considered: choices under review in the adjusted estimates

| Question | Method followed | Alternatives |
|---|---|---|
| **A. Should a parish's own certificates count in the target it is pulled toward?** *Under review.* | Yes, the parish is included. Where one parish holds most of a municipality's certificates, its target is mostly its own share. | **Leave the parish out**: the target becomes the municipality's share without that parish (in municipalities with 3 or more parishes). Values change little: by 0.04 points at the median and at most about 2 points on the glazing map. The largest changes are in mid-sized parishes that hold half or more of a small municipality's certificates. Small neighbours of a dominant parish hardly change, because even without them the target is still mostly the dominant parish. |
| **B. How much uncertainty is allowed for the municipality's share?** *Under review.* | The municipality's share is re-estimated many times from its parishes, drawn again at random each time. With only a few parishes, this makes the share look less uncertain than it is: with 3 parishes, about a fifth less. So the spread is multiplied by √(G/(G−1)), where G is the number of parishes with data in the municipality (or district, where that is the target). The correction widens intervals only in municipalities with few parishes and has little effect on the maps. | Drop the correction and accept slightly narrower intervals in municipalities with few parishes. |
| **C. How often is the method tested?** *Under review.* | One calibration check, for single glazing. | **One calibration check per map** built from certificates: walls, roofs and any weak element. Such a check shows that the intervals are reliable *if the model is right*; it cannot show that the model is wrong for an indicator. |

:::

---

## Where are the poorly insulated homes? {#q1}

**In short.** In each parish, among the certificates that describe each element, we counted how many record uninsulated walls, single glazing or an uninsulated roof. In parishes with few certificates, the value is pulled toward the municipality's value to avoid extremes caused by chance. A wall counts as uninsulated when the certificate gives it no insulation, as in the certificate's own calculation. A separate estimate gives how many walls are physically uninsulated.

**What is measured.** Four shares of certificates, per parish:

- walls without insulation in the certificate;
- single glazing;
- uninsulated roof;
- at least one weak element.

**How it is computed.**

1. Each share counts only the certificates that describe the element.
2. The maps show the adjusted estimate with its uncertainty range (95% interval). The observed share of every parish is in the downloadable data and is considered reliable from 30 certificates.
3. National values:
   - single glazing: 44%;
   - uninsulated roofs: 62%;
   - walls without insulation in the certificate: 75.2% (20.5% recorded as uninsulated and 54.7% of the default type);
   - at least one weak element: 77% (55% counting only walls recorded as uninsulated).
4. **One class per certificate, that of the element type with the largest area.** For single glazing two other readings were computed: area-weighted (44.4%, the same value) and "at least one single-glazed window" (46.8%). These readings were not computed for walls or roofs.
5. **Missing windows are not filled in.** Filling them in from certificates of the same parish, construction period and issue-date band moves single glazing by 0.3 points (44.7% against 44.4%).
6. **How many default-type walls are physically uninsulated?** The file does not say for each wall, but the other elements of the same homes allow an estimate. In every period before 1991, homes with a default-type wall have single glazing and uninsulated roofs as often as homes whose wall is recorded as uninsulated, and far more often than homes with insulated walls. For example, in 1981–90 they have 75% single glazing and 93% uninsulated roofs, against 76% and 92% in homes with walls recorded as uninsulated and 34% and 36% in homes with insulated walls (see `figures/q1_wall_default_evidence.csv`). Before 1991 there were no thermal rules. This gives two values:
   - if default-type walls count as uninsulated only before 1991, 49% of walls are physically uninsulated;
   - if they count as uninsulated before 2006, the share rises to 72% (1991–2005 homes resemble uninsulated ones on windows but not on roofs).

   So between about half and three quarters of walls are physically uninsulated. The certificate's 75% is close to the top of that range. The calculation assumes that certificates issued before July 2021, under earlier manuals, used the default type in the same way; those manuals are not held.
7. **Madeira.** Madeira's certifiers rarely use the default wall type (7% of the region's walls, against 55% nationally); in 1961–2005 they record 88% of walls explicitly as uninsulated. With the certificate's reading, Madeira's walls (80% without insulation) are comparable with the mainland's, and the site no longer marks them.
8. **Wall types that contradict the construction period.** In 29,512 certificates (1.7%), the main wall is labelled "before 1960" in a home built later, or "after 1960" in a home built before. In 1946–1960, the "after 1960" label accounts for 13%. Both labels are uninsulated, so the wall class does not change.

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Class of the largest-area element | For single glazing: area-weighted share, and "at least one single-glazed window". *Kept as checks.* |
| Missing windows left out | Missing windows filled in from parish × period (published as a separate column). *Kept as a check.* |

:::

**Limits.**

- The data are certificates, not homes.
- Roofs are described in only a third of certificates, and in only about half of the certificates for houses.
- Certificates without windows also have worse walls than other certificates of the same age (in 1961–2005, 16–34% uninsulated, against 12–19%). If their windows are worse too, the share of single glazing is understated. Filling in the missing windows moves it by 0.3 points, but assumes they are like the described ones.
- "Weak" is a yes-or-no classification. An uninsulated wall can lose two or three times as much heat as another uninsulated wall, and single glazing about twice as much as double glazing; the recorded types do not give U-values.
- "At least one weak element" can only count the elements described. Where roofs or windows are missing, it is a lower bound.

---

## How much does building age explain? {#q2}

**In short.** Old homes were built without insulation, so every map partly reflects nothing more than building age. We worked out the value each parish would have if its homes, period by period, were like the national average, and mapped the difference (the "allowing for age" view). Age explains most of the differences between parishes, but not all: within the same construction period, parishes differ more than chance would explain.

**What is measured.** Because old homes were built without insulation, a map of weak elements is partly a map of building age. The section [“How much does building age explain?”](#q2) assesses how much is left once age is taken out, and where there are upgraded old homes or recent homes with weak elements.

**How it is computed.**

1. **Rates by construction period**, nationally. Single glazing is between 63% and 72% in every period before 1981, and 3% after 2006.
2. **Differences between parishes within each period**, compared with what chance would produce. Within one period, the differences between parishes are 1.5 to 3 times as large as chance alone would produce.
3. **Expected and observed values.** A parish's expected share is what it would have if every home had the national rate for its construction period.
   - The age mix explains 63% of the differences between parishes for glazing and 78% for roofs.
   - The rest (observed minus expected) is the part that age does not explain. This value is also adjusted, here toward the expected value. The site shows it as the **"allowing for age"** view of the walls, windows and roofs maps.
4. **A model that separates municipality differences from parish differences.** This is a simplified version of the standard model for this purpose (a "mixed" logistic model), checked by simulation. The model also accounts for building type (house or flat).
   - In two parishes with the same mix of building ages and types, the odds of single glazing in the worse one are typically 1.6 times those in the better one (1.4 times if both are in the same municipality).
   - For a share near 45%, odds 1.6 times higher correspond roughly to 45% against 57%.
   - In simulation, the 95% intervals contained the true value about 93% of the time.
5. **Upgraded old homes and recent homes with weak elements.** Three shares are computed for each.
   - Among certificates for homes built before 1961: double or triple glazing 36%, explicitly insulated walls 9%, insulated roof 21%. These homes were built without insulation, so these are retrofits.
   - Among certificates for homes built after 1990: single glazing 23%, explicitly uninsulated walls 19%, uninsulated roof 46%.
   - The default wall type is left out of both.
6. **Are the age groups sound?** The groups follow the changes in thermal regulation, not construction methods: before 1961; 1961–1990 (no thermal rules); 1991–2005 (first regulation, RCCTE, Decree-Law 40/90); 2006–2013 (RCCTE 2006); 2014 on (REH 2013 and the 2021 rules). The regulation itself treats buildings from before 1960, from 1960–1990 and from after 1990 differently (Portaria 349-B/2013, Tabela I.04). The certificate label "after 2006" has no end (it runs from 2006 to today) and is left out.
   - The five groups explain 79% of the differences between periods for glazing and 97% for roofs.
   - Walls cannot test them, because the wall types themselves are split by age.
   - Among walls with an explicit type, the share that is insulated goes from 20% in 1981–90 to 31% in 1991–95, 45% in 1996–2000 and 68% in 2001–05: the first regulation marks a break. Single glazing also changes within 1991–2005 (67% in 1991–95, 15% in 2001–05).
   - These groups replace the earlier ones (masonry before 1960, concrete frame in 1961–80, cavity wall in 1981–2005, after 2005), which explained 60% and 90%. "Cavity wall" named a construction method that spans the 1990 break.
7. **Re-weighting to the census stock.** Certificates over-represent recent homes. So each parish's rate in each period is re-weighted by the number of buildings the census counts in each of its five periods. Where the parish has too few certificates in a period, the municipality's or district's rate is used.
   - Certificates labelled "after 2006" are split over the census periods 2001–2010 and 2011–2021 and the period after the census, in proportion to their municipality's certificates in 2006–2010, 2011–2013, 2014–2020 and "after 2021" (`pipeline/census.py`, `band_weights`). They used to be assigned to 2001–2010 whole.
   - Among certificates for homes built before the census that describe both windows and construction period, single glazing is 48% (44% among all certificates that describe windows).
   - Re-weighted to the age of the census stock, it becomes 57%: 56.9% with building weights and 56.5% with dwelling weights.
   - Of the gap from the 44% national figure, 3.5 points come from leaving out post-census homes, 9.0 from which periods get certified more or less often, and 0.4 from counting buildings rather than dwellings.
8. **Homes, not certificates.** "2.3 million homes" is easier to grasp than a share of certificates. So the atlas also counts **occupied homes**: census habitual residences, that is, classic family dwellings used as someone's usual home (4,057,507 in 2021). Vacant and second homes are left out, because nobody lives in them.
   - Each small census area's occupied homes are spread over its buildings' construction periods, and the parish's rate for each period (step 7) is applied to them. This assumes homes are spread evenly over a small area's buildings, which is an approximation.
   - Number of homes with the weak element = re-weighted share × the parish's occupied homes. A parish count is published where its re-weighted share is, that is, where at least 80% of its homes are in periods with a rate and at least 30 certificates describe the element. Municipality and national counts are sums of the parish counts, so they are consistent with each other.
   - Nationally: single glazing in about 2.29 million occupied homes (56%; 95% interval 2.22 to 2.35 million); walls between 1.14 million (recorded as uninsulated) and 3.52 million (without insulation in the certificate); uninsulated roofs in 3.20 million (79%); at least one weak element in 3.61 million (89%). These shares are higher than the certificate shares because the census stock is older than the certified homes.
   - Intervals. Nationally, the municipalities are resampled 1,000 times (cluster bootstrap); each resample gives a share of homes with the weak element, which is applied to all occupied homes. For a parish, the adjusted estimate's 95% interval is used, moved by the re-weighting (re-weighted share minus adjusted estimate) and multiplied by the parish's occupied homes. For a municipality, the same is done with the plain (Wilson) interval of its certificates. Parish and municipality intervals are approximate.
   - Limits. Homes built after the 2021 census are not counted. Many certificates describe no windows or roof, so each rate uses only the certificates that describe the element. For roofs, the rate among certificates that describe a roof is applied to every home; the count should be read as homes in buildings with an uninsulated roof, since a flat in the middle of a block is not directly under it.
9. **Houses or flats?** Work on the walls and roof of a building with several homes needs the condominium's agreement; windows are usually each owner's own decision.
   - The file says whether a whole building was certified (Edifício, 31%) or a unit under horizontal property (Fração, 69%). A Fração is usually a flat, but not always: 12% of Fração certificates are in buildings of 1–2 floors, possibly houses. The strict reading counts only a Fração in a building of 3 or more floors; the two readings give almost the same shares.
   - The share of Fração rises with the construction period: 46–55% of certificates before 1961, 75% in 1981–1990. In 1961–1990 houses and flats have a weak element equally often (97%), so the 1961–1990 peak is not due to flats. Before 1961, houses are worse (96% against 90%). See `figures/q2_type_period.csv`, with Wilson intervals.
   - Homes. Within each parish, the cells period × type are fitted (by iterative proportional fitting, as for the version adjusted by building size) to its occupied homes by period and to its homes in buildings with 1–2 and with 3 or more dwellings. The census counts *buildings* by size, not homes, so the number of homes in buildings with 3 or more dwellings is a range: all classic family dwellings minus those in buildings with 1–2 dwellings, which have between 1 and 2 dwellings each (and buildings with 3 or more have at least 3). Nationally that is 32% to 49% of occupied homes; occupancy is assumed to be the same in both kinds of building. The INE tables published and seen so far do not give this total, so it could not be checked.
   - Result: of the 3.61 million occupied homes with a weak element, between 32% and 49% (1.17 to 1.77 million) are in buildings with 3 or more homes. The split is the same for windows (32–48%) and for walls or roof (32–49%). Parish shares are in the columns `share_weak_multi_lo`/`_hi`.

::: details Alternatives considered

| | Method followed | Alternatives |
|---|---|---|
| Model for step 4 | Simplified version, estimated by the method of moments and checked by simulation (about 93%) | (1) The full mixed model. *Set aside for now;* the simplified version is checked by simulation. (2) **Penalised quasi-likelihood**: the current estimate repeated 3–5 times on adjusted data. It is expected to reduce the remaining under-estimate of the differences between municipalities, but would need its own simulation check. It would change the parish effects in the downloadable data and the odds ratios quoted above; no site text quotes them. *Under review.* |
| Census weights | Buildings per period, for the parish values and for the version also adjusted by building size. Dwelling weights are computed only nationally. | **Dwellings per period at every level.** Each small area's dwellings are spread over its buildings' periods. This removes the "buildings, not dwellings" caveat, but it is itself an approximation: it assumes dwellings are spread evenly over a small area's buildings. The exact source, an INE table of dwellings by the building's construction period, is not held. Nationally the difference is 0.3 points; in parishes of blocks of flats it could be larger. *Under review.* |

:::

**Limits.**

- The wall types partly depend on age, so walls are a poor test of how much age explains.
- Retrofit shares are upper bounds, because the old homes whose certificates describe windows or roofs may be precisely the renovated ones.

---

## How far can the certificates be trusted? {#q3}

**In short.** We compared, parish by parish, the number of certificates with the number of homes in the census, and the age of certified homes with the age of all homes. Certificates cover about a quarter of homes, more in areas with more renting, more recent construction and higher incomes, and they over-represent recent homes. For that reason the atlas's figures tend to be optimistic.

**What is measured.** **Certificates per home** (coverage) = valid certificates ÷ family dwellings (census 2021), by parish. Certificates for homes built after the census are left out of the count.

- Nationally: 28% of family dwellings, or 40% if divided by dwellings of usual residence only.
- Median parish: 15%.

**How it is computed.**

1. **Factors associated with the number of certificates per home.** The number of certificates per home is compared with income, the rented share, recent construction, blocks of flats, vacant or second homes, and density. The comparison is on a ratio scale: a parish going from 10% to 20% counts the same as one going from 20% to 40%.
   - Together these characteristics account for 64–71% of the variation, depending on whether big parishes weigh more or not (79% once the district is added).
   - Parishes with more renting, more recent construction and higher incomes have more certificates in every variant.
   - These are associations, not causes.
2. **Does the number of certificates per home bias what the certificates show?** Within each parish, the construction periods of the certificates are compared with those of the census.
   - Even counting only whole-building certificates (closer to the census's unit), the two newest census periods (2001–2010 and 2011–2021) weigh 10–12 points more among certificates than in the census, whether there are many or few certificates per home. Certificates labelled "after 2006" are split over the periods as in [“How much does building age explain?”](#q2).
   - The effect on single glazing is shown in [“How much does building age explain?”](#q2) (48% among certificates with windows and period described; 57% with each period's real weight).

::: details Alternatives considered

| Method followed | Alternatives |
|---|---|
| Age of the census stock measured in buildings, compared with whole-building certificates | Age of the stock measured in **dwellings** (each small area's dwellings spread over its buildings' periods), compared with all certificates. This removes the caveat about the unit, but it is itself an approximation: it assumes dwellings are spread evenly over a small area's buildings. *Under review.* |
| Influence of single places on the model: not shown for this model | Show the largest municipality's share of the weight, the result without it, and the 10 parishes that each, on their own, move the result most (Cook's distance). *Under review.* |

:::

**Limits.**

- Residential certificates are valid for 10 years (Decree-Law 101-D/2020, art. 23(1)(b)). The file holds the certificates ADENE considers valid. The file's notes (`Pressupostos.xlsx`) define these as certificates that have not been replaced (by a correction or a newer certificate) and say nothing about the 10-year period.
- Detached single-family buildings with 50 m² of floor area or less are exempt from certification (art. 18(2)(a), referring to art. 9(1)), so very small houses may be under-represented.
- The file does not give the issue date of each certificate. The certificate number rises with the issue date: calibrated against the monthly statistics, numbers below 25 million correspond to about 2016–17, and numbers from 30 million to about July 2021 on. The atlas uses this only to group certificates (missing windows, see [“Where are the poorly insulated homes?”](#q1)).
- Certificates are also required for financing programmes and tax benefits (art. 18(1)(f)–(g)), so part of the coverage comes from subsidised renovations.
- **Counts that don't reconcile.** The file (10 February 2026) holds 1,711,592 residential certificates. The monthly statistics count 1,475,893 certificates issued for homes (existing, and completed new or renovated) in the 120 months before it, February 2016 to January 2026: the file holds 16% more. The gap appears in 99% of municipalities (8% to 20% more, 10th to 90th percentile) and also in the non-residential file (231,314 against 195,924, 18% more). Two explanations fit: the file keeps certificates older than 10 years that were never replaced, or the two sources count differently. A per-municipality fit of the file's count on certificates issued before and within the period cannot tell them apart (95% intervals: −0.08 to 1.11 per earlier certificate; 0.94 to 1.16 per certificate in the period). The gap does not change any share, but under the first explanation coverage is up to 16% too high. The question is to be put to ADENE.
- There is no sales variable to compare the number of certificates with.

---

## Energy classes {#classes}

**In short.** The energy classes page and the classes chart on the homepage show the energy class of the certificates issued for existing homes from July 2021, when the current calculation rules took effect.

**What is measured.** The distribution by energy class of the certificates issued for **existing homes**, nationally and per municipality, from ADENE's monthly statistics: 700,981 certificates from July 2021 to September 2026. The homepage shows the last full year (2025). This is the **flow** of new certificates, not the stock.

**Why only from July 2021.** The class comes from the ratio of the home's energy to that of a *reference version of the same home* (Manual SCE, Eq. 162 and Tabela 108). A stricter reference worsens the class of a home that has not changed; a looser one improves it. The rules have changed three times since 2014:

- **January 2016 (confirmed).** The monthly mean class jumps by +0.64 while floor area and CO₂ per m² stay flat. Portaria 349-B/2013, Tabela I.01, set stricter reference U-values from 31 December 2015 (walls in zone I1: 0.50 → 0.40 W/m²·°C; roofs: 0.40 → 0.35; windows: 2.90 → 2.80).
- **January 2017 (probable).** A drop of 0.19 in a single month; the timing matches Portaria 319/2016, whose tables are not held.
- **July 2021 (known).** The 2020 regime (Decree-Law 101-D/2020, Portaria 138-I/2021, Manual SCE) took effect on 1 July 2021 and set the reference U-values back to their 2013 values (Manual SCE, Tabela 96: walls in I1, 0.50). The mean class improves by about 0.09 between the quarters before and after. June 2021 also saw a rush of certificates (15,445, against about 10,000 in a normal month).

Certificates from before July 2021 were rated under other rules, so they are not pooled with later ones.

**Limits.**

- This is a flow, not the stock; the mix of homes that change hands varies from year to year.
- The class is relative and nominal. It compares the home with a reference version of itself, heated to 18 °C all day for the whole season; homes without heating are rated as if heated by electric heaters. It is not the energy a household uses.

---

## Renters, rents and prices {#rented}

**In short.** The renting page (under Income) makes two comparisons, both between areas and not between homes: parishes with more rented homes against their weak elements, and municipalities with more E and F certificates against their rents and prices. No source says whether a certified home is rented, nor links a certificate to a rent or a price.

**Renters or owners (by parish).**

- **Rented share**: rented habitual residences ÷ all habitual residences, per parish (2021 census, BGRI). Nationally, 22%.
- **Correlation**: Spearman correlation between the rented share and the parish's adjusted shares, over the parishes shown on the maps, weighted by number of certificates; 95% intervals from resampling municipalities. Single glazing: +0.16 (0.06 to 0.24); at least one weak element: +0.11 (−0.03 to 0.23).
- **Adjusted difference**: weighted least-squares regression of the adjusted share on the rented share, with controls for the parish's building age mix (shares before 1946, 1946–80 and 1981–2000), density (log) and income per taxpayer (log, 2021). Weights are the number of certificates, capped at the 95th percentile; errors are clustered by municipality. Rented homes are concentrated in cities (Spearman correlation with density: 0.69), so the controls matter. Single glazing: +2.3 points per 10 points more rented homes without controls, −0.6 with them (−2.1 to 1.0). At least one weak element: +1.4 without controls, 0.0 with them (−1.6 to 1.5).
- **Chart**: parishes are ranked by rented share and cut into five groups with the same number of occupied homes; each group's shares are pooled over all its certificates.

**Rents and prices (by municipality).**

- **Rents**: INE 0012600, median rent per m² of new lease contracts of family dwellings, 2024 (latest year). INE withholds the value where there are too few contracts, which is the case in 29% of municipalities; 205 remain.
- **Prices**: INE 0012255, median value per m² of sales of existing family dwellings, 2024; 285 municipalities.
- **E/F share**: certificates for existing homes in classes E or F since July 2021 (see the energy classes section).
- **Model**: regression of log rent (or price) per m² on the E/F share, with controls for the share of occupied homes with a weak element, income per taxpayer (log, 2024), density (log) and building age mix, and with NUTS III region fixed effects, so that each municipality is compared with its neighbours; errors clustered by NUTS III region. Per 10 points more E/F certificates: rents −10% (−14% to −6%); prices of existing homes −13% (−16% to −9%). Without the region effects: −16% and −24%. Rank correlations without controls: −0.85 (rents) and −0.90 (prices).

**Limits.**

- Both are associations between areas. A lower municipal rent where E and F certificates are common does not show that an E or F home rents for less; other differences between municipalities may remain.
- Rents cover new leases only, and are missing where there are few.
- The reason for the certificate (sale or rental) is not recorded, so certificates cannot be split into rented and owner-occupied homes.

---

## The people: income, age and deaths {#people}

**In short.** The people and income pages compare parishes, not people: they set income, age, tenure and overcrowding beside the weak elements of the homes. The climate page, in preparation, will show the deaths of people aged 65 or over in winter; the July 2022 heatwave was also measured (step 7), but will not be shown on the site. Richer parishes have about as many weak elements as poorer ones, but more of their old homes have an upgraded element (a value that is an upper bound). Older people and overcrowded households live in the parishes with the weakest homes in about the same proportion as the population as a whole. Deaths are published only by region, so they cannot be linked to homes.

**What is measured.**

- **Income**: mean gross income declared for income tax per taxpayer (*sujeito passivo*), 2021, by parish (INE 0012748). It is a mean per taxpayer, not household income; the median (INE 0012757) is withheld for 74.5% of parishes.
- **People**: residents and residents aged 65 or over (2021 census, BGRI); rented habitual residences (BGRI); dwellings of usual residence by occupancy, to measure overcrowding (INE 0011500).
- **Deaths**: deaths by week, place of residence (NUTS III) and age group, from week 1 of 2021 (INE 0012100). Only deaths of people aged 65 or over are used.
- **Context**: people unable to keep their home adequately warm, in Portugal and the EU-27 (Eurostat `ilc_mdes01`, EU-SILC). The indicator is shown on the people page as Eurostat publishes it, as a share of the population each year. It comes from a sample survey designed for each country and has no regional values.

**How it is computed.**

1. **Groups with the same number of residents.** Parishes are ranked by income and cut into ten groups with the same number of residents; each parish goes to the group holding its population midpoint. The groups have equal numbers of residents, not of parishes: the poorest group spans 1,278 parishes, the richest 40. For each group, shares are pooled over all its certificates or residents.
   - Single glazing in occupied homes (the estimate in [“How much does building age explain?”](#q2), step 8) stays at 56–59% in the eight poorest groups, then 54% and 47%. In certificates, it is 44% in the poorest group and 40% in the richest, with no steady fall. The rank correlation between a parish's single glazing and its income is −0.08.
   - The estimate for occupied homes exists for parishes holding 81% of the poorest group's occupied homes, and 97–100% in the other groups.
   - Certificates per 100 residents rise with income: 9.3 in the poorest group, 24.1 in the richest. The poorest places are therefore seen through far fewer certificates.
2. **Who lives in each group.** In the poorest group, 29% of residents are 65 or over (21–24% in groups 6 to 10), 8% of occupied homes are rented (32% in the richest) and 10% of households are overcrowded, the lowest of any group.
3. **Renovation of old homes.** Certificates for homes built before 1961 with an upgraded element are counted, pooled per group from every parish's counts. Double or triple glazing: 29–35% in the eight poorest groups, 38% and 50% in the two richest. Insulated roofs: 13% to 30% (37% in the ninth group). These values are upper bounds: only 52% of these certificates describe the windows and 40% the roof, and those that do may be the renovated ones. Rank correlations with income: windows +0.22, walls +0.25, roofs +0.47.
4. **The worst fifth.** For each indicator, the worst fifth is the fifth of shown parishes with the highest adjusted value (the adjusted value is used so that small parishes don't fill the top). The share of people aged 65 or over (or of overcrowded households) living there is divided by the share of residents (or of households); a value of 1 means the same proportion. 95% intervals come from resampling whole municipalities. Single glazing: 18.5% of residents and 19.9% of people aged 65 or over, a ratio of 1.08 (1.00–1.17); overcrowded households, 1.14. Heat risk: 0.98 for people aged 65 or over.
5. **Where people aged 65 or over live.** Of these people, 59% live in parishes where under a quarter of residents are 65 or over; the 629 parishes where they are 40% or more hold 5% of them. So the share map has a count view: one circle per parish, with its area proportional to the number of people aged 65 or over.
6. **Excess winter deaths** (the ONS definition): deaths per week from December to March ÷ deaths per week in the four months before (August–November) and after (April–July) − 1. Each week is placed in the month of its Thursday. Pooled over the five winters 2021/22 to 2025/26: 23.8% (95% interval 16.3–31.8%, from the variation between winters). By winter: 14.9% to 31.2%. The lowest value, for 2021/22, comes from comparison with an April–July 2022 that had more deaths than usual (2,018 a week, against 1,624–1,871 in the other years), with a COVID-19 wave (Omicron BA.5) in May and June and the July heatwave. By NUTS III region: 11.8% to 27.2%, but 23 of the 25 regional intervals contain the national value, so the regions are shown in a chart with their intervals, not on a map.
7. **The July 2022 heatwave.** Deaths in ISO weeks 28–29 of 2022 (11–24 July), compared with the same weeks of every other year with both weeks published (2021 and 2023 to 2026): 4,348 against 3,272–3,697, that is, 24.7% more (18.0–31.9%, from Poisson noise and the variation between the other years).

::: details Alternatives considered

| | Method followed | Alternatives |
|---|---|---|
| Deaths against homes, by region | Not compared. Across the 25 regions, the share of occupied homes with a weak element runs only from 83% to 94%, there are no regional temperature data, and the regions' intervals overlap. *Set aside.* | Rank correlations and a regression across regions, with income and the colder winter zones as controls; kept as a check in `figures/q7_health_nuts3.csv` and `facts_q6q7.json`. For heat the simple rank correlation is −0.04 and the adjusted slope positive: the sign comes from the controls. |
| Winter deaths by region | A chart of the 25 regions with their 95% intervals and the national value. | A map painting each municipality with its region's value. *Set aside:* it suggests local detail the data don't have. |
| Heatwave baseline | Every other year with weeks 28–29 published (2021, 2023–2026). | 2021 and 2023–2025 only (the earlier version: 26.7%). *Replaced.* |
| Income and upgrades | Groups with the same number of residents. | A regression of window upgrades on income (593 parishes with at least 30 certificates for pre-1961 homes that describe windows; district and density controls; weights capped at the 95th percentile): +2.0 points per 10% more income (1.0–2.4); 1.3 to 2.1 depending on the weighting. *Kept as a check* (`figures/q6_upgrades_income.csv`). |
| Two-variable maps (income × single glazing, 65+ × heat risk); residents in high single-glazing parishes by income quarter | Not shown. The two variables barely correlate, so the maps scatter over nine colours; the quarter figures have overlapping intervals and no order. *Set aside;* the columns stay in `parish_q6q7.csv` and `figures/q6_income_quartiles.csv`. | |

:::

**Limits.**

- These are co-locations of areas; they do not prove that the same people live in the homes with weak elements.
- Income is a mean per taxpayer: it shows where incomes are low, not who can afford works.
- Certificates cover the poorer parishes less, and possibly different homes.
- Upgrade shares are upper bounds. Certificates are also required for renovation subsidies and tax benefits (Decree-Law 101-D/2020, art. 18(1)(f)–(g)), so part of the upgrades may have been subsidised.
- Deaths are counted by region of residence, with no cause of death and no age standardisation within the 65-or-over group. Comparing each region with itself over the year takes care of most of the effect of its age structure.
- There are no official energy-poverty figures (cold homes, arrears) below the country level.

---

## Where to look

| Topic | File |
|---|---|
| Every number in this document | the notebooks: [q1_q2_insulation](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q1_q2_insulation.py), [q6_q7_people](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q6_q7_people.py) (the people; renters, rents and prices), [q8_q9_coverage_flow](https://github.com/jgamboias/casasparaviver/blob/main/notebooks/q8_q9_coverage_flow.py), and [scripts/class_mix.py](https://github.com/jgamboias/casasparaviver/blob/main/scripts/class_mix.py) for the energy classes |
| Every number quoted on the site | [site/static/data/](https://github.com/jgamboias/casasparaviver/tree/main/site/static/data) (`facts*.json`) |
| Matching certificates to parishes | [pipeline/parishes.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/parishes.py), [pipeline/crosswalk_manual.csv](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/crosswalk_manual.csv) |
| Element classes | [pipeline/envelope.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/envelope.py) |
| Adjusted estimates, intervals, calibration | [pipeline/stats.py](https://github.com/jgamboias/casasparaviver/blob/main/pipeline/stats.py) (`eb_shares`, `eb_calibration`) |
| Every method choice and its effect | [sensitivity.csv](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/figures/sensitivity.csv) |
| Published columns | the data dictionary on the site; technical notes in [README.md](https://github.com/jgamboias/casasparaviver/blob/main/site/static/data/README.md) |
| Full rebuild | [scripts/build_data.sh](https://github.com/jgamboias/casasparaviver/blob/main/scripts/build_data.sh) |
