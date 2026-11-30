# Review of `methods.md`

Reviewed 30 Nov 2026 against the working tree and build `20261130T075951`, the build all four facts files carry. I checked every number and every claim about the method against:

- `pipeline/stats.py`, `envelope.py`, `parishes.py` and `census.py`;
- the four notebooks: the jupytext `.py` sources and the executed outputs in the `.ipynb`;
- `site/static/data/facts*.json`, `figures/sensitivity.csv` and the other figure files, `parish_*.csv` and `README.md`;
- for the readout rule only, `site/src/lib/server/data.js`.

Where the published files were not enough, I recomputed from the published parish counts with `pipeline/stats.py`. I did not run the build or the notebooks.

Each finding is marked:

- **[verified]**: checked against code, notebook output or data;
- **[judgement]**: a readability or method opinion.

## Summary

**Readability.** The document reads well for most of its length: short bullets, numbers in context, the same headings for every question. It has four main problems:

1. **The hardest part comes first.** "Small parishes: shrinkage and intervals", with its four-row table of open decisions (A–D), sits before Q1. A general reader meets √(G/(G−1)) and "the 97.5% point" before learning what the atlas maps. Explain the idea up front and move the open decisions to the end of that section, or to an appendix.
2. **Jargon is used without being explained.** Examples: beta-binomial, empirical Bayes, odds ratio, logistic or mixed model, penalised quasi-likelihood, Spearman, Cook's distance, ordinal model, log scale, "capped at the 95th percentile". The same goes for the climate zones (I1–I3, V1–V3) and the admin units (freguesia, município, distrito). A short "Words used here" box solves most of this (proposal in §0).
3. **Some steps give the method but not the result, or not the reason.** Examples: Q2 steps 1 and 6, Q6 step 5, Q7 (the heat result is missing), and Q9 (how many municípios would be flagged by chance).
4. **Code names appear in the prose.** For example `glass_single_imputed`, `*_age_effect_*`, `people.point.2` and "q1_q2 §3". They mean nothing to the intended reader. Keep them in "Where to look" or in brackets at the end of a sentence.

**Accuracy.** Most numbers match the facts and the notebook outputs exactly. These do not:

1. **Calibration in small municípios is overstated** [verified]. The notebook shows 86.7% coverage in one scenario and 96.7% in the other, on only 6 parishes. The document says 93%, and the "93.4% instead of 92.9%" in decision C has no source in the repo.
2. **The readout shows the observed share from 15 certificates, not 30** [verified, `server/data.js`].
3. **Bacelo e Senhora da Saúde is about 0.05%, not 0.07%** [verified]. 0.07% is the top of its interval.
4. **Decision A misdescribes what leave-one-out changes** [verified by recomputation]. It mostly moves mid-sized parishes that hold half or more of a small município's certificates, not "small neighbours of dominant parishes". It moves values by a median of 0.04 points and at most about 2.
5. **Decision D claims a per-indicator calibration would have caught the heat-map problem.** That is wrong [judgement], and the claim came from my own third review. A simulation drawn from the model cannot show that the model ignores the zone caps.
6. **The matching list leaves out the "multi-parish name" step** [verified]. That step places 4.2% of certificates, more than the union, prefix and fuzzy steps together.
7. **Q9's good and poor shares (10% → 13%, 33% → 30%) are not adjusted** [verified]. The text puts them under "adjusted for size and region".
8. **The area-weighted and "any weak element" alternatives exist only for glazing** [verified]. The document implies they exist for every element.
9. **Decision Q4-B describes only half of the widened intervals** [verified]. Three of the six strict cases are the opposite case: the município rate is near 100%. Those parishes also have intervals of zero width.

There are also smaller wording slips (§0, Q2, Q3, Q8).

**Fairness of the alternatives.** It is mostly neutral: each row names the method followed and the other options. Four places lean toward one choice:

- D: "would have caught…";
- A: "Cheap to do";
- Q9: "only worth it if…";
- Q2 and Q8: the dwelling weights "remove the caveat", without saying that the dwelling allocation is itself an approximation.

The PQL benefit in Q2 is stated as fact but was never tested. Only the shrinkage table says which decisions are open. The reader can't tell whether the alternatives in Q1–Q9 are open or were considered and set aside.

---

## §0 Introduction and "Before the questions"

### 0.1 Add a "Words used here" box [judgement]

The document promises "plain terms", but these words are never explained: certificate (SCE), parish/freguesia, município, distrito, BGRI, climate zones, share, 95% interval, shrinkage, rank correlation. Proposed box, right after the opening list:

> **Words used here**
> - **Certificate**: an energy certificate (SCE, issued by ADENE) for one home or one whole building. "Homes" below always means *certified* homes, and counts are certificates.
> - **Parish (freguesia), município, distrito**: Portugal's three administrative levels. The atlas uses the 2,936 parishes of mainland Portugal and Madeira (2013 boundaries), in 289 municípios (278 on the mainland, 11 in Madeira). The mainland has 18 distritos; Madeira and Porto Santo are treated as two more.
> - **Climate zones**: the building regulation puts every place in a winter zone, from I1 (mildest) to I3 (coldest), and a summer zone, from V1 (mildest) to V3 (hottest). The zone depends on location and altitude.
> - **Share**: the percentage of certificates with a given feature, for example single glazing.
> - **95% interval**: the range the true value very probably lies in, given how many certificates there are.
> - **Rank correlation (Spearman's ρ)**: from −1 to +1. It measures how far two parish rankings agree: 0 is no relation, and ±0.5 is a clear but loose relation.

The counts are verified from `parish_q1q2.csv`: 289 município codes, and distrito codes 01–18, 31 and 32.

### 0.2 "2013 official parish list (2,936 parishes)" [verified]

The 2013 list has more parishes. `ine_parishes` drops the Azores (codes starting with 4), which have no certificates.

- **Current:** "That text is matched to the 2013 official parish list (2,936 parishes) in this order:"
- **Proposed:** "That text is matched to the 2013 official parish list for mainland Portugal and Madeira (2,936 parishes; the Azores publish no certificates), in this order:"

### 0.3 The matching steps leave one out [verified]

`parishes.py` has six steps: manual, exact, component, prefix, **multi**, fuzzy. In the run, `multi` (a name listing several old parishes that all point to one 2013 union) placed 71,817 certificates (4.2%). Component placed 1.2%, prefix 0.04% and fuzzy 0.29%. The code also tries `prefix` before `multi`. The order in the document is right otherwise.

- **Current:** "1. a hand-made table … 2. exact name; 3. part of a union's name; 4. prefix; 5. fuzzy matching."
- **Proposed:**
  > 1. a hand-made table of old or variant names (1.1% of certificates);
  > 2. exact name (93%);
  > 3. the name of one of the parishes merged into a 2013 union (1.2%);
  > 4. the start of a longer name (under 0.1%);
  > 5. a list of several old parishes that all belong to one union (4.2%);
  > 6. close spelling (0.3%).

The 2,886 unmatched certificates (2,850 unmatched plus 36 with no name) are correct.

### 0.4 Element table [verified, readability]

All three numbers are right: the ambiguous wall type is the main wall of 54.7% of certificates, 23% have no windows and 31% have a roof. Two readability points:

- "Ties go to the worse class" needs its reason. **Proposed:** "Ties go to the worse class, so a certificate is never counted as better than its data show."
- "Each element has its own denominator" is jargon. **Proposed:** "Each share counts only the certificates that record that element: single glazing is a share of certificates with windows, not of all certificates."

### 0.5 Shrinkage: lead with the idea, give the size of the pull [judgement; numbers verified]

The opening sentence is accurate but abstract. The notebook's prior strengths (14–27 certificates for the Q1 maps, about 50 for the heat maps) allow a concrete explanation.

- **Current:** "A parish with 20 certificates gives a very noisy share. Its 95% interval is about ±20 points, as wide as one colour class on the map. Every share on the maps is therefore **"shrunk"** (an empirical-Bayes beta-binomial model, `pipeline/stats.py`):"
- **Proposed:**
  > A parish with 20 certificates gives a very noisy share: the true value could be about 20 points higher or lower, which is enough to move it two colour classes on the map. So every map built from certificates shows a **"shrunk"** estimate instead of the raw share. The estimate is a weighted average of the parish's own share and its município's share. The município's share counts as if it were about 15–25 extra certificates (about 50 for the heat maps). A parish with 20 certificates therefore ends up roughly halfway between its own share and its município's, and a parish with 2,000 moves by about 1%. (Technically, an empirical-Bayes beta-binomial model; see `pipeline/stats.py`.)

"Every share on the maps" is too broad: income, age and coverage maps are not shrunk. The proposal says "every map built from certificates".

### 0.6 "Small municípios" gives the wrong reason [verified]

The code's reason (`eb_shares` docstring) is that a município with one or two parishes would pull a parish toward a value that is mostly its own. It is not about reliability. The threshold also counts parishes that have certificates *for that indicator*. This affects 16 parishes on the Q1 maps and 54–62 on the climate maps.

- **Current:** "A município with fewer than 3 parishes is too small to give a reliable share, so its parishes are pulled toward their **distrito** instead."
- **Proposed:** "In a município with fewer than 3 parishes that have data for the map, the município's share would be mostly the parish's own, so the pull would go nowhere. Those parishes are pulled toward their **distrito** instead."

### 0.7 Calibration numbers [verified]

Notebook q1_q2 §3 output, coverage of the 95% intervals (parishes with at least 15 certificates, 5 runs):

| | Fitted (single glazing) | Low shares |
|---|---|---|
| Overall | 0.950 | 0.945 |
| True share < 3% | – | 0.935 |
| Município total < 200 certificates | 0.967 | **0.867** |

Only 6 parishes fall in the last row, so it rests on 30 checks and is too small to read either way. The document's "93% … when the município is small" matches neither column.

- **Current:** "The 95% intervals contain the true value 94–95% of the time. They contain it 93% of the time when shares are very small or the município is small."
- **Proposed:** "The 95% intervals contained the true value 95% of the time (94.5% when shares are generally low, 93.5% when the true share is under 3%). Small municípios have too few parishes for this check to say much: 6 parishes, with 97% in one scenario and 87% in the other."

### 0.8 Display rule: the readout shows the observed share from 15 [verified]

`server/data.js` `mapValues` returns `raw` whenever `show` is true, and `show` is `show_*_eb` (15 certificates or more). So the readout prints "Observed: …" for parishes with 15–29 certificates too. The README rule says to use the raw share only from 30 certificates. Either the sentence or the site is wrong. This is a decision for the owner, so I only describe both:

- **If the site is kept as it is:** "The site shows the shrunk value from 15 certificates, with the observed share beside it in the readout. The raw share alone is considered usable from 30 certificates."
- **If the readout should follow the 30 rule:** the sentence stays, and `mapValues` changes.

### 0.9 Open decisions A–D [mixed]

**Structure** [judgement]. Put the table after a closing sentence such as "The shrinkage has four open choices, listed below." Give each row a one-line plain question first. For example:

- A: "Should a parish's own certificates count in the target it is pulled toward?"
- B: "What target is used when the distrito has fewer than 3 parishes with data?"
- C: "How much uncertainty is allowed for the município's share?"
- D: "How often is the method tested?"

**A. Leave the parish out** [verified by recomputation]. I recomputed single-glazing estimates with leave-one-out município targets (published counts, same ρ), for parishes with at least 15 certificates in municípios with 3 or more parishes:

- median change 0.04 points, 95th percentile 0.5, maximum 2.1;
- 25 parishes move by more than 1 point;
- the largest moves are mid-sized parishes that hold 40–66% of a small município's certificates. Examples: Freixo de Espada à Cinta e Mazouco +2.1 (n = 170, 66% of its município), Alcoutim e Pereiro +1.7, Oleiros-Amieira +1.6.

Small neighbours of a dominant parish barely move: without themselves, their target is still mostly the dominant parish.

- **Current (alternative):** "Mostly changes small neighbours of dominant parishes. Cheap to do."
- **Proposed:** "Values change little: by a median of 0.04 points and at most about 2 points on the glazing map. The largest changes are in mid-sized parishes that hold half or more of a small município's certificates. Small neighbours of a dominant parish hardly move, because without themselves their target is still mostly the dominant parish. It is a small code change."

The "method followed" cell says the small neighbours are pulled toward the dominant parish. That is true, but leave-one-out doesn't change it. Proposed: "Includes the parish itself. Where one parish holds most of a município's certificates, its target is mostly its own share."

**B. National target** [verified]. Bacelo e Senhora da Saúde is the only parish on any map that uses the national target. Its published estimate is 0.05% (interval 0.03–0.07%). Its raw share is 0.17%: 1 at-risk certificate in V2, out of 573 assessable.

- **Current:** "Its value is about 0.07%."
- **Proposed:** "Its estimate is 0.05% (interval 0.03–0.07%); its own share is 0.17% (1 of 573 assessable homes)."

The alternatives need their consequences, to be fair [judgement]:

- (1) uses the parish's own share: value 0.17%;
- (2) needs a rule for which neighbouring distrito;
- (3) blanks a parish that has data.

**C. The √(G/(G−1)) scaling** [verified, arithmetic and source]. A resample of G parishes understates the *variance* of the mean by a factor (G−1)/G. That is a third at G = 3 for the variance, but only about a fifth for the spread (standard deviation). The "93.4% instead of 92.9%" figures are not in any notebook output or facts file; the nearest are in my third review's own simulation, which predates the scaling. Cite where they come from, or replace them with a statement that can be checked.

- **Current:** "Resampling 3 parishes understates the real spread by a third. With the scaling, the calibration in small municípios (under 200 certificates) reaches 93.4% instead of 92.9%."
- **Proposed:** "Resampling only 3 parishes makes the município's share look about a fifth less uncertain than it is; the scaling corrects that. Its effect on the maps is small: it widens intervals only in municípios with few parishes."

Also say in plain words what G is: "G = number of parishes with data in the município (or distrito, where that is the target)".

**D. Calibration per indicator** [judgement; this corrects my own review]. My third review said a per-indicator calibration "would have caught R1". That was wrong. The check simulates data *from the fitted model*. The heat-map problem was that the model ignored the zone caps. Data drawn from that model have no caps, so the check would have passed. What catches this kind of problem is a check against the data's own structure, such as the zone-cap assert now in q3_q5. The time cost is also an estimate.

- **Current:** "About 4 more minutes per build. The review notes that such a check would have caught the heat-map problem (question 4) before publication."
- **Proposed:** "About 3–4 more minutes per build (estimate). It checks that the intervals are honest *if the model is right*. It cannot show that the model is wrong for an indicator. The heat-map problem was of that second kind, and was caught by checking estimates against the zone caps."

---

## Q1. Where are the worst-insulated homes?

### 1.1 Alternatives exist only for glazing [verified]

`sensitivity.csv` has the area-weighted share (44.40%) and "any single-glazed window" (46.8%) for single glazing only. There are no such rows for walls or roofs.

- **Current:** "**Shares of certificates, not of area.** Area-weighted versions are kept as checks in `figures/sensitivity.csv`." and the table row "Both are in the sensitivity table."
- **Proposed:** "**One class per certificate: the element type with the largest area.** For single glazing, two other readings were computed: by area (44.4%, the same) and 'any single-glazed window' (46.8%). They were not computed for walls or roofs."

### 1.2 Imputed windows [verified]

The imputed value is 44.34% against 44.40%, a difference of 0.06 points. "Only 0.1 point" is fine; "less than 0.1 point" is exact. The reason missing windows still matter is not given. Within a period, certificates without windows have worse walls (1961–2005: 16–34% uninsulated against 12–19%), so the imputation, which assumes missing windows are like recorded ones, is optimistic.

- **Current (Limits):** "Missing windows are concentrated in old homes, so single glazing is probably understated where few windows are recorded."
- **Proposed:** "Certificates without windows also have worse walls than others of the same age. If their windows are worse too, single glazing is understated. Filling them in from similar certificates barely moves it (less than 0.1 point), but that assumes they are like the recorded ones."

### 1.3 "At least one weak element" is a lower bound [verified]

The notebook (§3) says so, and the document doesn't. It can only see recorded elements, and 69% of certificates record no roof. Add to Limits: "'At least one weak element' can only count elements that were recorded, so it is a lower bound where roofs or windows are missing."

### 1.4 Readability [judgement]

- Q1 is the only section with a "Choices and why" heading; the others fold that into "How". Use the same headings in every section.
- "Raw shares are published for every parish, with a 'show' flag from 30 certificates" is about the data files, not the method. Proposed: "The raw share of every parish is in the downloadable data; it is considered reliable from 30 certificates."

---

## Q2. Is it just building age?

### 2.1 "Parishes differ 2–10 times more than chance" [verified]

The 2.2–9.7 is a ratio of *variances*. In spread (standard deviation) terms, it is 1.5–3 times.

- **Proposed:** "Within a period, the differences between parishes are 1.5 to 3 times as large as chance alone would produce."

Or keep "2–10 times" and say "variance".

### 2.2 Step 3, expected vs observed [judgement]

- **Current:** "Each parish's expected share is its own mix of periods × the national rate per period."
- **Proposed:** "Each parish's expected share is what it would have if every home had the national rate for its construction period. The period mix explains 63% of the differences between parishes for glazing and 78% for roofs. The rest, observed minus expected, is the 'not just age' part. It is also shrunk, here toward the expected value."

The pull is toward the expected value, not the município; "also shrunk" alone suggests the same method as the maps [verified, `shrunk_residual`].

### 2.3 Step 4, the logistic model [verified; readability]

The simulated coverage is 0.935 (glazing) and 0.926 (roofs), so "93–94%" should be "about 93%". The facts text rounds glazing to 94%. The odds ratio needs a plain reading.

- **Current:** "Two parishes with the same age and type mix differ, at the median, by an odds ratio of 1.59 for single glazing, or 1.37 within one município."
- **Proposed:** "Take two parishes with the same mix of building ages and types. Typically, the odds of single glazing in the worse one are 1.6 times those in the better one (1.4 times if both are in the same município). For a share near 45%, 1.6 times the odds is roughly 45% against 57%."

The 45%/57% example is arithmetic, not a published number.

"numpy approximation of a mixed model" means nothing to a general reader. Proposed: "a simplified version of the standard model for this (a 'mixed' logistic model), written by hand because the usual statistics library isn't installed."

### 2.4 Step 5, retrofit shares [verified]

These are three separate shares, one per element. Walls count only explicitly insulated or uninsulated types; the ambiguous type is left out. "With double glazing, insulated walls or an insulated roof" reads like one combined indicator.

- **Proposed:** "Three separate shares: among pre-1961 certificates, the share with double or triple glazing, with explicitly insulated walls, and with an insulated roof (36%, 9% and 21%). Post-1990 certificates with single glazing, explicitly uninsulated walls or an uninsulated roof count as 'still poor' (23%, 19% and 46%)."

### 2.5 Steps 1 and 6 give no result [verified]

- Step 1 could say: "Single glazing is 63–72% in every period before 1981, and 3% after 2006."
- Step 6 asks a question it doesn't answer. Proposed: "The four age groups explain 60% of the differences between periods for glazing and 90% for roofs. Walls can't test them: the wall types are defined by age. The certificates can't confirm the 1981–2005 'cavity wall' group, because 60–80% of its walls are recorded with the ambiguous type, and single glazing changes sharply inside it (67% in 1991–95, 15% in 2001–05)."

### 2.6 Step 7, re-weighting [verified; detail]

The weights use the census's 5 construction bands, not the certificates' 13 periods. A band's rate falls back from parish to município to distrito when the parish has fewer than 10 certificates in it. A parish's value is published only when bands with a rate cover at least 80% of its buildings. One clause is enough: "…re-weighted to the census's count of buildings in each of its five age bands (using the município's or distrito's rate where the parish has too few certificates in a band)."

The 47.0%, 56.6% and 56.3% figures, and the split (base 2.6, period selection 9.3, unit 0.3 points), are correct.

### 2.7 Alternatives: balance [judgement]

- **PQL:** "It would remove most of the remaining under-estimate of the município variance" is an expectation from my third review, not a tested result. Proposed: "It is expected to reduce the remaining under-estimate of the município-level differences; it would need its own simulation check." Also, the median odds ratios this document quotes (1.59, 1.37) would change too, so "no site text quotes them" is true, but this document does.
- **Dwellings everywhere:** add the cost. Spreading a small area's dwellings over its buildings' periods assumes they are evenly spread. Where a block of flats stands among older houses, some of its dwellings go to the houses' periods. Proposed addition: "It is itself an approximation: it assumes dwellings are spread evenly over a small area's buildings. The exact source, an INE table of dwellings by building period, is not held."

---

## Q3. Poor envelopes in the coldest winters

### 3.1 What is mapped [verified]

The map (`indicators.js`) shows one indicator: **I2 + I3, high reading**, shrunk. The I3-only shares are published raw but not mapped or shrunk.

- **Current:** "**Per parish.** The share among certificates in the cold zones only, shrunk."
- **Proposed:** "**Per parish.** The map shows the share of uninsulated walls among certificates in I2 or I3 (high reading: the ambiguous wall type counted as uninsulated), shrunk like the Q1 maps. I3 alone has too few certificates for a map (298 parishes with 30 or more)."

### 3.2 Numbers [verified]

20–74% against 19–76%, 46k (45,969) and 2.7% are all correct. The comparison is of certificates on the mainland only; say "of certified homes on the mainland".

### 3.3 The "Alternatives" row is not an alternative [judgement]

It describes a hypothetical future indicator. Either move it to a note ("If an I3-only map is ever added, it should be built like the heat maps (Q4), because then the zone would cap the value."), or drop it. As it stands, the reader looks for a choice that isn't there.

---

## Q4. Where will homes overheat?

### 4.1 Numbers [verified]

All correct: 4.9 and 3.6 m², 22%, 28%, 13%, ρ = −0.71, five variants, and Folgosinho and Sabugueiro not applicable. One addition helps the "fragile" point: "Across the five variants the national share runs from 20% to 30%, and parish rankings agree with the default at ρ 0.50–0.96."

### 4.2 Step 2 readability [judgement]

- **Current:** "The two ingredients run in opposite directions between parishes (Spearman −0.71), so the flag is fragile."
- **Proposed:** "Parishes with many uninsulated roofs (old, rural) tend to have small windows, and parishes with large windows (recent) tend to have insulated roofs (ρ −0.71). A flag that needs both picks out the parishes in between, and small changes in the threshold change which ones."

### 4.3 Widened intervals: the description covers half the cases [verified by recomputation]

I recomputed with `eb_shares` from the published counts. The estimate falls outside its own interval in:

- **"exposed if V2 warms":** 6 parishes, 3 of them shown. The 3 shown have 1 in-zone certificate; the other 3 have 1, 3 and 7.
- **strict (V3):** 6 parishes, all with 1 in-zone certificate. In three (Vilaça e Fradelos, Nogueiró e Tenões, Braga São Vicente) the município rate is very small, as the document says. In the other three, all in Vila Nova de Gaia (Gulpilhares e Valadares, Oliveira do Douro, Mafamude e Vilar do Paraíso), the município's rate is close to 100%: every V3 assessable certificate in Gaia is at risk. Their estimate lies *below* its own 2.5% point.

These Gaia parishes, and São Félix da Marinha, also have intervals of zero width in the published file (`lo` = `eb` = `hi`, for example 0.25% [0.25–0.25]). The strict indicator is not mapped, so nothing shows on the site.

- **Current:** "With one certificate and a very small município rate, the estimate's distribution is extremely lopsided: its average (the published value) lies above its own 97.5% point."
- **Proposed:** "When a parish has only one certificate in the zone and its município's rate is close to 0% or to 100%, the estimate's distribution is so lopsided that its average (the published value) falls outside its own 95% interval."

The "all under 0.25%" claim holds: the largest is 0.155%.

### 4.4 Alternatives: consequences [judgement]

- (1) Median: say that the published values would no longer add up to the certificate counts (the "pooled check" Σn·estimate ≈ Σk would hold only approximately).
- (2) Hiding: say how many parishes would disappear at a given threshold.
- (3) Relaxing the rule: say that the site would then show an estimate outside its own interval for those parishes.

---

## Q5. What if summers get one class hotter?

### 5.1 Numbers [verified]

59,356, 48,232 and 1,345 are correct. These are certificates; the text says "homes".

### 5.2 Readability [judgement]

"Under the strict definition ('in V3'), being in V3 after the shift is the same as being in V2 or V3 today" is right but takes two readings. Proposed:

> Moving every zone up one class turns V2 into V3. So the homes that would newly count as "at risk in the hottest zone" are exactly the at-risk homes in V2 today: 59,356, which would join the 48,232 already at risk in V3. Under the broader definition (V2 or V3), only homes now in V1 can enter: 1,345.

---

## Q6. Who can pay to fix it?

### 6.1 Numbers [verified]

All correct: −0.08, +0.22, +0.25, +0.47, 2.0 (1.0–2.4), 1.3–2.1, the deciles and the 39.9% roof coverage. Two precisions:

- "Lisboa alone held a third of the weight" means the Lisboa **município** (21 parishes) under weighting by certificate count. Proposed: "the 21 parishes of Lisboa held a third of the weight".
- The regression uses only the 593 parishes with at least 30 pre-1961 certificates with windows. Say so: it explains why big urban parishes weigh so much.

### 6.2 Readability [judgement]

- Step 1: add a scale for ρ, from the glossary or inline: "(0 = no relation, 1 = same ranking)".
- Step 2: "capped at the 95th percentile" → "no parish counts for more than the parish at the 95th percentile of certificate counts".
- "+10% income goes with 2.0 more points of upgraded windows" → "Comparing parishes in the same distrito and of similar density, 10% more income goes with about 2 percentage points more old homes with upgraded windows (for example 36% instead of 34%)."
- Step 5 gives no result and no reason. The values (lowest to highest quarter) are 30%, 32%, 47% and 24%. Either give them, or drop the step as a notebook-only check.

### 6.3 Alternatives [judgement]

"Cook's distance" needs a plain gloss: "how much each parish alone moves the result".

---

## Q7. Who is exposed?

### 7.1 The heat result is missing [verified]

The question covers heat, but the text gives only glazing. From `figures/q7_representation.csv`, for heat risk 32.2% of people over 65 live in the worst fifth, against 32.6% of residents (ratio 0.99). Add: "For heat risk, people over 65 are spread like everyone else (ratio 0.99)."

### 7.2 Readability [judgement]

"The worst fifth" is a fifth of *parishes*, which hold 18.5% of residents. Proposed: "Take the fifth of parishes with the highest estimated single glazing. They are home to 18.5% of all residents and 19.9% of people over 65: a ratio of 1.08 (95% interval 1.00–1.17), so about the same, or slightly more."

### 7.3 Limits [verified]

The spatial check gave a strong result: Moran's I of the residuals is 0.37–0.57, p = 0.001 (`figures/q67_spatial.csv`). One clause helps: "Neighbouring parishes are similar (a spatial check confirms it strongly), so the intervals come from resampling whole municípios."

---

## Q8. How far can the certificates be trusted?

### 8.1 Numbers [verified]

All correct: 28%, 40%, 15%, 64–71% (79%), and 12–13 points.

### 8.2 Wording [verified]

- "vacant homes" → "vacant or second homes" (`vacant_second`).
- "the two newest periods" → "the two newest census age bands (2001–2010 and 2011–2021)".

### 8.3 Readability [judgement]

- "Log coverage is modelled…" → "Coverage is compared with … on a ratio scale (so a parish going from 10% to 20% counts the same as one going from 20% to 40%)."
- "These account for 64–71% of the variation" → add "(depending on whether big parishes weigh more)".

### 8.4 Alternative: dwellings [judgement]

The cost is the same as in 2.7: the allocation is an approximation. Add it here too, so the "removes the unit caveat" claim is balanced.

---

## Q9. Are newly certified homes getting better?

### 9.1 The good and poor shares are not adjusted [verified]

`q9_good_*` and `q9_poor_*` come from the raw yearly class mix. Only the mean-score slope is adjusted, and the adjustment barely changes it (−0.027 raw, −0.026 adjusted, per year).

- **Current:** "**National trend.** It is adjusted for the falling size of certified homes and for region. Good classes (A+ to B-) went from 10% to 13%, poor ones (E–F) from 33% to 30%."
- **Proposed:** "**National trend.** Between 2017 and 2025, certificates in the good classes (A+ to B-) went from 10% to 13%, and those in the poor classes (E–F) from 33% to 30%. The average class improved by about 0.03 class steps a year, roughly one step in 35 years. Allowing for the smaller size of homes certified lately, and for region, changes this very little."

### 9.2 Chance flags [verified]

At 95%, about 13 of 254 municípios would be flagged by chance alone. Without that, "64 improving" can't be judged. Proposed: "… 64 improving, 6 worsening, 184 with no clear trend (about 13 would be flagged by chance alone)."

### 9.3 Breaks [judgement]

"Two amendments of the calculation rules for the reference building" is more specific than the notebook, which names Portaria 379-A/2015 and Portaria 319/2016 as REH amendments, "to be confirmed". Either name the two Portarias, or say "two amendments of the regulation's calculation rules".

### 9.4 Readability [judgement]

"Its uncertainty is the larger of two estimates: one from sample sizes, one from year-to-year scatter" is good plain language. The alternative row should drop "It needs statsmodels or a few hundred lines of numpy" in favour of "It needs software not installed, or substantial new code", and drop "only worth it if…", which is a recommendation. Proposed:

> An **ordinal model** treats the classes as ordered categories rather than as numbers 1–8, which is the standard model for class counts. It needs software not installed here, or substantial new code. The national sentences would change little; the município map would get better-founded trends.

---

## "Where to look"

Correct [verified]: every file and function named exists. Two additions:

- `notebooks/` for "every number in this document";
- `site/static/data/facts*.json` for "every number quoted on the site".
