# Civil-engineering review of the atlas

Reviewer's angle: building physics and the SCE certification method (perito qualificado practice under DL 118/2013 and DL 101-D/2020). The question is whether what the atlas computes means what it says, in physical terms and in the terms of the regulation.

Marks used throughout:

- **[Reg]**: what the regulation says (document, section, table, page).
- **[Data]**: what the data show. Every figure was recomputed by me from `data/raw/`, and the code is given.
- **[Judg]**: my engineering judgement.

Scope read: `data/raw/regulation/txt/*` (the Manual SCE in full where relevant: §3, §5.3, §6.6, §7, §8.1, §16, §17; Despacho 6476-H/2021 Tabela 25 as published; DL 101-D/2020; Portaria 138-I/2021; Portaria 349-B/2013; Despachos 15793-E, F, I, K/2013), `pipeline/`, `notebooks/q*.py`, `scripts/`, `site/static/data/` (facts and figures), `methods.md`, the site texts in `site/src/lib/i18n/en.json` (the pt copy mirrors it), `site/src/lib/dictionary.js`, and the earlier reviews.

Recomputation: the raw SCE CSVs were read with pandas, and `pipeline.envelope.certificate_flags` was imported unchanged. It reproduces the published national figures: walls 20.5% (lower) and 75.2% (upper); main wall of the ambiguous type 54.5%. The scratch scripts are not in the repo; the key code is quoted inline.

---

## 1. How a certificate is made

### 1.1 What the perito does

1. **Frames the building.** The perito sets its life-cycle phase (Manual SCE §3.2, Tabela 3, p. 21–24): new, renovated, major renovation, or existing. Existing buildings are split by the law in force when licensing started: before DL 79/80-2006 (to 3 Jul 2006), DL 79/80-2006 (to Nov 2013), DL 118/2013 (to Jun 2021). Anything licensed from 1 July 2021 is "new". The open dataset's `Período_Construcao_Geral` is a construction-period band, not this phase.
2. **Places it in a climate.** The perito sets the NUTS III from the concelho and corrects for altitude, X = X_REF + a(z − z_REF) (Manual §5.3.1, Eq. 2, p. 32). That gives the winter zone from degree-days at base 18 °C: I1 ≤ 1300, I2 ≤ 1800, I3 > 1800 (Tabela 7). It gives the summer zone from the mean outdoor temperature of the cooling season: V1 ≤ 20 °C, V2 ≤ 22 °C, V3 > 22 °C (Tabela 8). The 2013 criteria are identical (Despacho 15793-F/2013, Tabelas 02–03). The zone is therefore a property of the certificate (place plus altitude), not of the parish.
3. **Surveys the dwelling** (§6.6, Tabela 18, p. 45). The perito measures floor areas, envelope areas by element and orientation, ceiling height, and shading. For the envelope (§7, p. 46) the perito characterises each opaque element by layers. The sources follow a fixed hierarchy (§7.1, p. 46): (a) project drawings and specifications; (b) technical sheet; (c) CE marking; (d) energy label; (e) LNEC reference publications (ITE 50, ITE 54); (f) **default values**. Evidence from the visit (photos, probing, optionally ISO 9869 in-situ measurement) must support the choice. The 2013 regime had the same hierarchy (Despacho 15793-E/2013 §2.1.1). It adds that, when in doubt between LNEC solutions, the perito must adopt "a solução mais conservadora" (the most conservative solution) consistent with what can be seen on site (§2.1.1, n.º 3).
4. **Assigns U-values.** U = 1/R_tot (EN ISO 6946; Manual Eq. 5–8, p. 48–52). With no better information, the defaults apply: Tabela 25 for walls and Tabela 26 for floors and roofs (Manual p. 53). Every default solution in those two tables is an uninsulated construction (see §2). For existing buildings, planar thermal bridges may be covered by a 35% surcharge on U (p. 54; 2013: Despacho 15793-E §2.1.2). Windows take their U from ITE 50 Annex III (§8.1.1, p. 73); unframed glass follows Tabela 46 (single glass U_g 5.8; double 2.8; low-e double 1.9).
5. **Computes the energy balance** under nominal conditions: 18 °C held 24 h a day for the whole heating season, and 25 °C in summer (Manual §16, p. 142–143). The heating need N_ic follows EN ISO 13790 (seasonal method): transmission plus ventilation losses minus useful gains. The perito then computes the cooling need N_vc, hot water, and mechanical ventilation. Primary energy is N_tc = Σ(needs × share ÷ system efficiency) × F_pu, less renewable self-consumption (Eq. 140, p. 168). Where a dwelling has no system for a use, a **default system** is assumed: electric resistance heating (η = 1.00), an air-to-air split for cooling (EER 3.00), and a gas boiler (0.89) or electric storage heater (0.95) for hot water (Tabela 95, p. 169).
6. **Computes the reference.** N_t is the primary energy of the *same* dwelling with reference U-values, reference ψ, glazing capped at 20% of floor area, R_ph capped at 0.6 h⁻¹, and no renewables (§16.2, Tabelas 96–97, p. 170–171).
7. **Derives the class** from R_Nt = N_tc / N_t (Eq. 162, Tabela 108, p. 196): A+ ≤ 0.25; A ≤ 0.50; B ≤ 0.75; B- ≤ 1.00; C ≤ 1.50; D ≤ 2.00; E ≤ 2.50; F > 2.50. The 2013 regime used the same R_Nt bands. That comes from Despacho 15793-J/2013, which is *not* among the local copies, so I give it from memory and have not verified it here.
8. **Lists improvement measures** (§18), each with the class it would reach.

### 1.2 What this means for the atlas

- **[Reg] The class is relative, not absolute.** It compares the dwelling with a reference version of itself in the same climate. Two dwellings of the same class can need very different amounts of energy (an I3 house against an I1 flat). The needs are *nominal*: full heating to 18 °C, 24 hours a day. Portuguese homes are mostly under-heated, so nominal needs are far above real consumption.
- **[Reg] The reference moved over time.** Uref for walls in I1/I2/I3 was:
  - 0.50/0.40/0.35 at the start of the 2013 regime;
  - 0.40/0.35/0.30 from 31 December 2015 (Portaria 349-B/2013, Tabela I.01, second column);
  - back to 0.50/0.40/0.35 from 1 July 2021 (Manual Tabela 96).

  Roofs and windows moved the same way. A tighter reference lowers N_t, which raises R_Nt and worsens the class; a looser one does the opposite. This matters for Q9 and the classes page (§3, findings F9–F10).
- **[Reg] Two regimes, one dataset.** Certificates are valid for 10 years (DL 101-D/2020 art. 23(1)(b), checked), so the February 2026 file holds certificates issued from about 2016. Those issued before July 2021 follow DL 118/2013, Portaria 349-B/2013 and the 2013 Despachos; those issued later follow DL 101-D/2020, Portaria 138-I/2021 and the Manual. The default-U tables, the reference values and parts of the method differ between them.

### 1.3 What the open dataset keeps and drops

**[Data]** `Pressupostos.xlsx` (in the SCE zip) states that the file holds valid certificates only, with replaced ones removed.

| File | Kept | Dropped (exists in the certificate) |
|---|---|---|
| Detalhe (1,711,592 rows, one per certificate) | district, concelho, fiscal parish, construction-period band, building/fraction, floors, winter/summer zone | issue date, regime, life-cycle phase, floor area, **energy class**, N_ic/N_i, N_vc, N_tc/N_t, systems, improvement measures |
| Paredes / Coberturas / Pavimentos | one row per element type: a solution label from a fixed list, and area | **U-value**, thickness, boundary condition (exterior / unheated space / adjacent building), information source (project, LNEC, default) |
| Envidraçados | frame/glass label, area, area by orientation | U_w, g-value, shading (the "Solução implementada" column holds one value, "Com proteção solar pelo exterior", on all 2,330,808 rows, so it carries no information) |
| Estatísticas (monthly) | counts by concelho × document type × class, mean area, CO₂ | parish, any envelope data |

**[Data] The certificate ID is a time proxy.** IDs rise monotonically with issue date. Certificates for buildings "após 2021" all have ID ≥ 30,765,162, while the file runs from 23,057,626 to 38,593,780. I calibrated the IDs against the cumulative monthly CE counts in `estatisticas/` (Habitação, documents other than projects, Feb 2016–Jan 2026). The regime change (1 July 2021) falls near ID ≈ 30.0 million, with a margin of a few hundred thousand. The calibration is rough: the stats count 1.48 M certificates issued in that window, while the file holds 1.71 M valid ones. I could not reconcile the two (see F14). Even so, the ID is the only issue-date handle in the parish-level file, and it is useful (F7, F11).

```python
det["idn"] = pd.to_numeric(det.Det_ID_Certificado)
det.groupby("Período_Construcao_Geral").idn.min()   # 'após 2021' -> 30,765,162; all others -> ~23.06 M
```

---

## 2. The lower and upper wall readings

### 2.1 What the label is, under the regulation

**[Reg]** «Parede simples ou dupla rebocada posterior a 1960» (single or double rendered wall, after 1960) is a row of **Tabela 25, "Coeficientes de transmissão térmica por defeito para paredes"** (default U-values for walls; Manual SCE p. 53; identical in Despacho 6476-H/2021 as published, DR p. 330-(120); unchanged by the 2021–2024 amendments):

| Thickness [cm] | 11–17 | 18–22 | 23–29 | 30 | 35 |
|---|---|---|---|---|---|
| U [W/(m²·°C)] | 2.20 | 1.70 | 1.30 | 1.10 | 0.96 |

The density is given as 1,000 kg/m³ for a single wall and 750 kg/m³ for a double wall. The two neighbouring rows are «Parede simples rebocada anterior a 1960» (U 3.80 to 1.20 for 10–120 cm) and «Paredes simples de cantaria e de alvenaria aparelhada» (dressed stone, U 3.70 to 1.80).

- These are **values of last resort**: level (f) of the hierarchy in §7.1, "na ausência de melhor informação" (in the absence of better information, §7.1.3.1, p. 52).
- **Every U in the row is that of a wall without insulation.** The lowest, 0.96 for a 35 cm double wall, is the textbook value for a 15 + 11 cm hollow-brick cavity wall with an unventilated air gap. It is about twice the 2021 reference (Uref 0.50 in I1, Tabela 96). [Judg: the values match the uninsulated hollow-brick solutions of LNEC ITE 50. I recognise them, but no copy of ITE 50 is held locally, so this is not checked here.]
- The "single or double" in the label is about **the number of brick leaves**, not about insulation. The list has separate labels for insulated walls: «Parede dupla com isolamento térmico no espaço de ar» (double wall with insulation in the cavity), «… pelo exterior» (from outside), «… pelo interior» (from inside), and separate labels for walls known to be uninsulated: «Parede simples/dupla sem isolamento térmico».

**Conclusion [Reg + Judg].** Under the Manual the label is not ambiguous about insulation. A wall recorded with it is **calculated as uninsulated** in the certificate, with U between 0.96 and 2.2 (plus the 35% thermal-bridge surcharge when that simplification is used). What the label leaves open is whether the wall *is* uninsulated or merely *could not be shown* to be insulated. A perito with no project drawings and no visible evidence must use the default (and, under the 2013 rules, the most conservative option). The atlas's text "doesn't say whether it is insulated" (`en.json:167`, `:453`, `methods.md:75`) misstates this: the certificate does say. It treats the wall as uninsulated.

**[Data] Caveat on the 2013 regime.** No 2013-regime default-U table with this wording exists in the local documents: Despacho 15793-E/2013 points to project documents and LNEC publications only. Yet the label is used at the same rate across the whole ID range, with no break at the July 2021 regime change:

| ID band (millions) | 23–24 | 25–26 | 28–29 | 29.5–30 | 30–30.2 | 30.5–31 | 33–34 | 36–37 | 38–39 |
|---|---|---|---|---|---|---|---|---|---|
| ambiguous share of wall rows | 54.2% | 55.7% | 53.1% | 48.3% | 47.5% | 49.1% | 52.0% | 51.3% | 53.7% |

So the open file's wall labels are a fixed ADENE list used across both regimes. For pre-2021 certificates the label's link to a default U is my inference: the 2013-era SCE portal list and the LNEC tables the Manual later codified share the same solution names. I could not find the 2013 portal list or an ADENE field dictionary online (searches listed in §6). **ADENE should be asked** what U-value range each label carried in the 2013-era platform.

### 2.2 Can other fields settle it?

The file has no U-value, thickness, issue date, energy class or improvement measures per certificate. That leaves four indirect handles.

**(a) Other wall rows in the same certificate. [Data]** 963,852 certificates have at least one ambiguous row. In 907,440 of them (94%) it is the only wall type. 47,427 also carry an explicitly uninsulated type and 7,527 an explicitly insulated one. This settles almost nothing.

**(b) Construction period. [Data] [Judg]** Its usefulness depends on the age band:

| Period | Ambiguous share of main walls (mainland) | Insulated, among explicit labels |
|---|---|---|
| 1961–70 | 73.6% | 17.0% |
| 1971–80 | 80.0% | 16.9% |
| 1981–90 | 80.4% | 20.7% |
| 1991–95 | 80.8% | 33.3% |
| 1996–2000 | 76.8% | 48.5% |
| 2001–05 | 62.5% | 74.2% |
| 2006–10 | 35.4% | 91.0% |
| "após 2006" | 21.4% | 92.5% |
| 2014–20 | 3.5% | 97.2% |

- **Before 1991** (482,636 ambiguous main walls): built before the first thermal regulation (RCCTE, DL 40/90, in force 1991). Insulation in these walls is rare unless added later, and a later ETICS or internal lining is visible and would be recorded with an «… com isolamento» label. Physically, these walls are almost all uninsulated. [Judg]
- **1991–2005** (398,050): RCCTE 1990 made thin cavity insulation (2–4 cm) common practice, unevenly. Physically uncertain. [Judg] The regulation itself treats 1990 as a break: Portaria 349-B/2013 Tabela I.04 sets different limits for buildings from before 1960, 1960–1990 and after 1990.
- **After 2006** (51,741): RCCTE 2006 (DL 80/2006) made insulation unavoidable in practice. A default "uninsulated" label here almost certainly means *insulation not documented*, not *no insulation*. These are the clearest cases where the certificate (and the upper reading) is physically pessimistic. They are 5.5% of ambiguous certificates.

**(c) The other elements of the same certificate. [Data]** This is the strongest evidence. Within each period (mainland), certificates with an ambiguous main wall look, on their roofs and windows, like certificates with an *explicitly uninsulated* wall, and not like those with an insulated one:

| Period | Main wall | n | Single glazing | Uninsulated roof |
|---|---|---|---|---|
| 1981–90 | ambiguous | 256,336 | 74.5% | 92.7% |
| | uninsulated | 49,511 | 75.9% | 92.0% |
| | insulated | 12,895 | 33.9% | 36.3% |
| 1991–95 | ambiguous | 118,615 | 68.2% | 92.8% |
| | uninsulated | 18,868 | 71.5% | 92.4% |
| | insulated | 9,405 | 39.1% | 51.1% |
| 2001–05 | ambiguous | 146,336 | 14.7% | 88.7% |
| | uninsulated | 22,613 | 19.1% | 85.9% |
| | insulated | 65,123 | 7.0% | 35.0% |
| "após 2006" | ambiguous | 21,415 | 16.3% | 79.5% |
| | uninsulated | 5,859 | 15.1% | 61.1% |
| | insulated | 72,750 | 0.9% | 8.2% |

```python
det.groupby([P, "wall"]).agg(single=("glass", lambda s: (s=="single").sum()/s.notna().sum()),
                             roof_unins=("roof", lambda s: (s=="uninsulated").sum()/max(s.notna().sum(),1)))
```

There are two readings of this table, and both point the same way.

- *Physical:* homes whose walls are recorded with the default are, element by element, the unrenovated ones.
- *Procedural:* a perito without documents defaults every element, so the roof also goes to «sem isolamento» (Tabela 26 holds only uninsulated roofs too).

Either way, the ambiguous certificates behave as uninsulated ones, including in 1991–2005. A simple mixing calculation puts the ambiguous group on roofs at about 100% "uninsulated-like" in every period shown. On windows it is 97% in 1981–90 and about 65% in 2001–05. [Judg: this assumes the link between walls and the other elements is the same in the ambiguous and explicit groups. That is plausible, but it cannot be checked with this file.]

**(d) Madeira as a natural experiment. [Data]** Madeira's certifiers hardly use the label: 6.8% of main walls, against 55.7% on the mainland. They write out what they find instead. The result for 1961–2005 is 88–90% explicitly uninsulated and 2–6% insulated. Madeira's climate (I1, Uref 0.70) gives less reason to insulate, so this overstates what the mainland would show. Still, it is what a population of the same wall construction looks like when labelled explicitly, and it sits at the **upper** reading. The atlas presents Madeira as "can't be compared" (`en.json:168`). The better statement is that Madeira's figure is roughly what the mainland's upper reading measures.

### 2.3 Is a range right, and are the bounds right?

- **The upper reading (75.2%) is what the certificates assert.** It is the share of certificates whose main wall the certificate does not credit with insulation, which is the wall the energy class was computed with. It is exact for that definition, not an upper *bound*. [Reg + Data]
- **The lower reading (20.5%) is not a plausible value for the stock.** It counts 483k pre-1991 rendered brick walls as insulated, against the regulation (they are default uninsulated solutions), against building history, and against the co-element evidence. It is a valid count of "walls *explicitly* recorded as uninsulated", but as an estimate of uninsulated walls it is an arithmetic floor that nobody believes. Showing it as a map with equal weight invites readers to think the truth may be near 21%. It is not. [Judg]
- **"The truth lies in between"** (`en.json:167`, `:453`) is true but uninformative, and it implies a midpoint. On the evidence, the physical share is in the upper part of the range. A period-informed bracket counts ambiguous walls as uninsulated before 1991 and as insulated after 2005, and lets 1991–2005 vary. It gives **48.8% to 72.1%** nationally:

```python
lo = (un | (amb & pre1991)).mean()                  # 0.488
hi = (un | (amb & (pre1991 | y1991_2005))).mean()   # 0.721
```

  The co-element evidence then puts the 1991–2005 ambiguous walls near the top of this bracket. My estimate of the share of certified homes whose main wall is physically uninsulated is about **65–72%**, against a certified (as-recorded) share of 75%.

**Recommendation.**

1. **Make the upper reading the wall indicator**, and define it as what it is: *"main wall not credited with insulation in the certificate (recorded as uninsulated, or with the regulation's default value for an uninsulated rendered wall)"*. This is the quantity that drives the energy class and that a renovation programme would face. It is also consistent with how roofs are already treated (see F3).
2. **Keep the explicit-only share as a component, not as a "lower reading" map**: "of which recorded explicitly as uninsulated: 20.5%; recorded with the default value: 54.7%". The default share is itself informative, as a map of where peritos lacked documents, which is a map of the documentation gap.
3. **Publish the period-informed bracket (49–72%) as the physical estimate in the method text**, with the co-element evidence, instead of 21–75%.
4. **Rewrite the label description** everywhere: not "doesn't say whether it is insulated" but "is the regulation's default for an uninsulated rendered brick wall, used when insulation can't be documented". Text changes in `en.json:20, 34, 43, 95/344, 167, 175, 453`, `pt.json` likewise, `dictionary.js` (`wall_uninsulated_low/high`), `methods.md:75, 120, 136`.
5. **Madeira:** say its walls are labelled explicitly and are comparable with the mainland's upper reading, not "not comparable".
6. **Ask ADENE** for U per wall row (or at least the information source: project / LNEC / default) and for the issue date. With U, the whole question disappears: U ≤ 0.5 (or ≤ the Uref of the zone) is "insulated to today's reference", and U > 0.9 (the Portaria 138-I/2021 cap for exempt homes) is "poor".

Cost: text changes plus one map dropped (or demoted), a small notebook change for the bracket, and an email to ADENE.

---

## 3. Findings on everything else

Each finding gives where it is, what was found, how much it matters, and the change suggested.

### F1. "Weak" as a binary hides a factor of two to three in U, for walls and for windows

- **Where:** `pipeline/envelope.py:11–36`; `gloss.elemento.d` (`en.json:451`); `methods.md:71–79`.
- **[Reg] Walls.** Default U for "uninsulated" walls runs from 0.96 (35 cm double brick) to 3.80 (10 cm old wall) (Tabela 25). "Insulated" covers anything from 1990s 2–3 cm cavity insulation (U ≈ 0.6–0.8, above today's Uref 0.40–0.50) to post-2021 ETICS (≤ 0.35–0.50; Portaria 138-I/2021 Tabela 1). AAC block (`envelope.py:27`, 276 rows) is reasonably "insulated" (U ≈ 0.5–0.7 at 25–30 cm) [Judg].
- **[Reg] Windows.** For unframed glass, U_g is 5.8 single and 2.8 double (Tabela 46). The frame matters a lot, and the window labels say whether metal frames have a thermal break. [Judg, ITE 50 Annex III from memory, not checked locally: metal frame without break and double glass U_w ≈ 4.0–4.5; timber or PVC with double ≈ 2.7–3.1; timber with single ≈ 5.1; metal with single ≈ 6.0.]
- **[Data]** «Caixilharia metálica sem corte térmico com vidro duplo» (metal frame, no thermal break, double glass) is 31% of window rows (728,689) and counts as "multiple = good". Physically it sits closer to timber single glazing than to PVC double glazing.
- **Matters:** moderately. The single-glazing share is correct as a share. The site's "far more heat" (`glass.why`, `en.json:114`) holds for metal single against PVC double, but not for metal-no-break double against timber single.
- **Change:** add an **approximate U_w band** per window label (three tiers: ≥ 5, 3.5–5, < 3.5), and an approximate U band for walls (default uninsulated / explicitly uninsulated / insulated). The labels are fixed, so this is a lookup table plus a sentence of source; it needs ITE 50 Annex III. Soften `glass.why` to "loses about twice as much heat through the glass".

### F2. The "main element" rule (largest area, ties to worse) is sound but uses label area, not heat loss

- **Where:** `pipeline/envelope.py:41–47`.
- **[Data]** 94% of certificates with an ambiguous row have only one wall type. Certificates whose class rests only on the tie rule: walls 109, roofs 42, windows 12.
- **[Reg/Judg]** Heat loss scales with U × A × b_ztu. The wall file does not say whether a row is an exterior wall or a wall to an unheated stairwell (b_ztu ≤ 1) or to an adjacent building. Walls to common stairwells in flats are often single uninsulated brick, and may be the largest "wall" of an inner flat. That could push some flats into "uninsulated" on a wall that loses little heat. It cannot be checked in this file.
- **Matters:** little for the published figures.
- **Change:** none to the rule. Add one limit sentence ("wall rows may include walls to stairwells or neighbouring buildings; the file doesn't say which"). Ask ADENE for the boundary condition.

### F3. Roofs carry the same default-value problem as walls, unflagged

- **Where:** `pipeline/envelope.py:29–31`; `roof.standfirst`; `methods.md:77`.
- **[Reg]** Tabela 26 (p. 53) default roofs are all uninsulated (U 2.6–4.5). There is no ambiguous roof label, so an undocumented roof presumably goes to «Cobertura … sem isolamento térmico». "Uninsulated roof" is therefore also "not credited with insulation". [Judg]
- **Matters:** this does not change numbers. It is the reason to define walls the same way (§2.3), so walls and roofs mean the same thing.
- **Change:** one sentence in the method ("roofs and walls: as recorded in the certificate; undocumented insulation counts as none, as in the certificate's own calculation").

### F4. Roofs are missing from half of whole-building certificates, which is a data gap, not physics

- **Where:** `methods.md:77` ("mostly houses and top-floor flats"); `roof.standfirst` (`en.json`): "in a flat in the middle of a block, the roof isn't part of the home".
- **[Data]** A roof row is present for 52.8% of "Edifício" certificates and 21.2% of "Fração" certificates. The rate is stable over the whole ID range (51–55%). Every house has a roof or a ceiling to an unheated attic, and the Pavimentos file has only 2,915 "pavimento interior" rows, so the attic ceilings are not there either.
- **Matters:** the roof share is computed on a selected half of houses, and the selection is unknown. The flats explanation in the text is right; for houses it is incomplete.
- **Change:** state that about half of whole-building certificates have no roof row for reasons the file doesn't show, and ask ADENE. Do not imply that a missing roof means no roof.

### F5. Missing windows are mostly a vintage artefact, and also physically impossible

- **Where:** `methods.md:76` ("23% describe no windows, more often in old buildings"), `methods.md:155`; notebook imputation by parish × period (`q1_q2_insulation.py:160–184`).
- **[Data]** Windows are described in 42.6% of certificates with ID < 25 M (the first ~17% of the file, roughly issued 2016–17) and in 81–86% later. 169,723 of the 398,633 certificates without windows (43%) are in that early band. Within the later band, pre-1960 periods still have low window coverage (36–61%), so both age and vintage matter. Every dwelling has windows (a legal requirement for habitable rooms), so absence is always missing data. Single glazing is 51.2% among early certificates that do describe windows and 43.7% among later ones.
- **Matters:** the imputation by parish × period ignores vintage, and vintage is related both to missingness and to glazing (homes certified in 2016–17 are a different, older market cohort). The effect on the national figure is probably small (the existing check moved it by < 0.1 point), but the explanation in the text is incomplete.
- **Change:** add the ID band (as an issue-date proxy) to the imputation strata, and say "missing window rows are concentrated in certificates issued in 2016–17 and in pre-1960 homes; every home has windows, so these are gaps in the file".

### F6. Construction periods: the regulatory breaks are 1960, 1990/91 and 2006, not 1980/81

- **Where:** `notebooks/q1_q2_insulation.py:576–582` (archetypes ≤1960 masonry, 1961–80 concrete frame, **1981–2005 cavity wall**, post-2006); `methods.md:181–184`.
- **[Reg]** The regulation's own age bands are before 1960, 1960–1990 and after 1990 (Portaria 349-B/2013 Tabela I.04), plus the 2006 and 2013 regimes. The wall labels split at 1960.
- **[Data]** Insulated walls among explicit labels: 20.7% in 1981–90, then 33.3% (1991–95), 48.5% (1996–2000) and 74.2% (2001–05). Single glazing changes inside the "cavity wall" group too (methods notes 67% in 1991–95 against 15% in 2001–05).
- **[Judg]** 1981–90 belongs with 1961–80: pre-RCCTE, uninsulated, with double brick walls common from the 1970s. 1991–2005 is the first-regulation group. "Cavity wall" names a construction method, not a thermal state, and it spans the 1990 break. This is why the certificates "can't confirm" the archetype.
- **Change:** use regulatory archetypes: ≤1960 (pre-1960 masonry and early RC); 1961–1990 (pre-regulation RC frame and brick); 1991–2005 (RCCTE 1990); 2006–2013 (RCCTE 2006); 2014+ (REH/2021). The SCE bands allow every cut except "após 2006" (next finding). Cost: one dict in the notebook; Q2 step 6 figures change.

### F7. "após 2006" is an open-ended band that straddles three regimes and the census

- **Where:** `pipeline/census.py:33` (mapped to the census band 2001–2010).
- **[Data]** It holds 103,894 certificates, issued across the whole ID range: 2.6% of the earliest band and about 8–9% of every band after 2021. So it is an option offered throughout, not a legacy of one platform. Its wall profile (ambiguous 21%, insulated among explicit 92.5%) sits between "2006–10" and "2014–20". It includes buildings from 2006–2026.
- **Matters:** in the census re-weighting, every certificate in this band is assigned to 2001–2010, although part of it belongs to 2011–2021 or post-census. Small nationally, but it biases parishes with much recent building.
- **Change:** treat "após 2006" as its own band in all period tables (already done in some figures). In the census re-weighting, split it pro rata to the certificate shares of 2006–10, 2011–13, 2014–20 and "após 2021" in the same municipality, or drop it and report the share dropped.

### F8. Q3 (cold zones): the claim is about the *presence* of insulation, while the regulation differentiates zones by *level*

- **Where:** `methods.md:206–223`; `climate.standfirst`, `climate.point.1` (`en.json:240, 243`).
- **[Reg]** Zone-dependent requirements apply to *new and renovated* buildings: Umax and Uref by I1/I2/I3 (Portaria 349-B/2013 Tabelas I.01 and I.05; Portaria 138-I/2021 Tabela 1; Manual Tabela 96). They are stated as U levels (e.g. walls 0.50/0.40/0.35), so a colder zone needs *thicker* insulation, not insulation where a milder zone has none. Before 1991 there was no requirement at all.
- **[Data]** Recomputed within regulatory age groups (mainland, share of main walls):

  | Group | Zone | Ambiguous | Insulated | Uninsulated | Single glazing | Uninsulated roof |
  |---|---|---|---|---|---|---|
  | 1961–90 | I1 | 80.6% | 3.3% | 16.1% | 72.2% | 88.9% |
  | | I3 | 69.9% | 6.2% | 23.9% | 66.9% | 87.1% |
  | 1991–2005 | I1 | 72.4% | 16.3% | 11.3% | 35.5% | 79.6% |
  | | I3 | 67.5% | 19.2% | 13.3% | 33.0% | 79.2% |
  | 2006+ | I1 | 14.9% | 80.9% | 4.3% | 2.9% | 17.3% |
  | | I3 | 14.7% | 81.0% | 4.2% | 4.7% | 14.5% |

  The atlas's conclusion holds within each regulatory group: insulation is not *more often* present in the cold zones.
- **[Judg]** The finding is right, but the wording "not better insulated" claims more than the data can see. A binary label cannot detect thicker insulation in I3. For post-2006 stock, the regulation required more insulation in I3, and the binary indicator would show no difference even if it was complied with.
- **Change:** say "uninsulated walls are as common in the cold zones as in the mild zone; the certificates can't show how *much* insulation there is". Make the comparison within the pre-1991 and 1991–2005 groups, where the question is meaningful (adaptation by owners, not by regulation).

### F9. Q9: a third method break at July 2021 is missed, and it carries half the published trend

- **Where:** `notebooks/q8_q9_coverage_flow.py:269` (break threshold 5 × median monthly change), `:291–294` (segments 2014–15, 2016, 2017–); `methods.md:398–417`; `change.standfirst`, `change.point.2`; `facts_q8q9.json` (`q9_slope` −0.027, `q9_years_per_step` 37).
- **[Reg]** On 1 July 2021 the whole method changed (DL 101-D/2020, Portaria 138-I/2021, Manual SCE). Among the changes, the reference U-values were **loosened** back to the 2013 starting values (walls I1 0.40 → 0.50; Manual Tabela 96 against Portaria 349-B Tabela I.01 second column). A looser reference raises N_t and so *improves* classes, with no change in the homes.
- **[Reg] This also confirms the January 2016 break.** Portaria 349-B/2013 itself scheduled the reference tightening for 31 December 2015 (Tabela I.01, second column: walls 0.50 → 0.40, roofs 0.40 → 0.35, windows 2.9 → 2.8 in I1). That raises R_Nt and worsens classes, which matches the +0.645 jump. I could not check the content of Portaria 379-A/2015 or 319/2016 (not held), so the January 2017 partial reversal remains unexplained.
- **[Data]** Monthly mean class, existing homes: 5.80 (June 2021) → 5.65 (July 2021). The monthly change of −0.152 is under the notebook's threshold (0.19), so it was not flagged. June 2021 also shows a rush, with 15,445 certificates against about 10,000 in a normal month. Weighted least squares on the monthly means, 2017-01 to 2025-12:

  | Model | Slope (classes/year) | Step at 2021-07 |
  |---|---|---|
  | trend only | −0.0268 | — |
  | trend + step at 2021-07 | −0.0124 | −0.088 |
  | 2017-01 to 2021-06 only | −0.0256 | — |
  | 2021-07 to 2025-12 only | +0.0005 | — |

  ```python
  X = np.column_stack([np.ones_like(t), t, (m.index >= "2021-07")])
  np.linalg.lstsq(X*W[:,None], m["mean"].values*W)   # weights sqrt(n)
  ```

  Yearly means: 5.86 (2019), 5.84 (2020), 5.76 (2021), 5.75 (2022), 5.67 (2023), 5.77 (2024), 5.73 (2025).
- **Matters: high.** The headline "one class step in about 37 years" rests on a slope that the regime change accounts for about half of. Under the current rules (since July 2021) there is no improvement trend at all in the national monthly series. The município trend map spans the same break.
- **Change:**
  1. Add 2021-07 as a method break (`METHOD_BREAKS`).
  2. Report the trend separately for 2017-01–2021-06 and 2021-07 onwards, or fit one model with a step.
  3. Rewrite `change.standfirst` and `change.point.2` ("the rules changed in 2016, 2017 and July 2021; since July 2021 the average class has not improved").
  4. Re-run the município trends with a step term.

  Cost: a notebook change and new text. The ordinal model already "under review" would take the step term naturally.

### F10. The classes page pools two regimes and three reference levels

- **Where:** `scripts/class_mix.py:27` (`START = "2017-01"`); `classes.def.counts.v` (`en.json:498`: "the rules for calculating the class changed in 2016 and in 2017"); `facts_classes.json` (E+F 30.8%, A+…B- 12.5%, 1,276,047 certificates).
- **[Reg/Data]** As in F9, certificates issued from 2017-01 to 2021-06 and from 2021-07 on are rated against different references. On the monthly series the mean class is better after July 2021 (about 5.80 before, 5.65–5.79 after), while the E+F share stays about the same (29–33% in the months on either side). So the change moves the middle classes more than the tail. The pooled distribution is a mixture.
- **Matters:** modest for the E+F share. The page states only the 2016/2017 changes, which is incomplete.
- **Change:** start the classes page at **2021-07** (current rules; about 4.5 years, still more than 700k certificates), or show both periods. Fix the text to name July 2021.

### F11. What the energy class means: the site's glossary overstates it

- **Where:** `gloss.classe.d` (`en.json:455`): "based on the energy the home needs for heating, cooling and hot water"; `classes.why` (`en.json:494`): "The rating says how much energy the home needs…"; `home.whatis` (`en.json:315`).
- **[Reg]** The class comes from R_Nt = N_tc/N_t, the ratio of the home's *nominal primary* energy to that of a *reference version of the same home* (Manual §16–17, Eq. 162, Tabela 108). N_tc includes mechanical ventilation and is reduced by renewable self-consumption such as solar thermal and PV (§16.1). Needs are nominal: 18 °C, 24 hours, the whole season (§16.1.1, p. 143). Where there is no heating system, an electric resistance heater is assumed (Tabela 95).
- **Matters:** readers will take "class E" as "uses a lot of energy". It says "uses much more than this same home would if built to the reference", under full nominal heating. Comparing classes across climate zones is fair *in that relative sense*, which is a strength for the class map, but it is not energy use.
- **Change:** glossary text: "The grade compares the energy the home would need, heated and cooled to standard comfort, with what the same home would need if built to today's reference standard. It counts the heating, cooling and hot-water equipment and any solar panels. It is not the energy the household actually uses." Also add to `classes.why`: "Homes without heating are rated as if heated by electric heaters."

### F12. Q4 overheating: the orientation set and the measure are not those of the regulation

- **Where:** `pipeline/envelope.py:100` (`glass_sw = S + SO + O`, "the afternoon sun"); `notebooks/q3_q5_climate.py:244–278`; `methods.md:227–264`; `gloss.tipico.d`.
- **[Reg]** Despacho 15793-F/2013 Tabela 05 gives the solar energy received June–September (kWh/m², accumulated), by NUTS III and orientation. On the mainland: horizontal 785–865; E, SE, SW and W 475–515; **S 405–425**; N 220–225. The Manual carries the same seasonal approach for the cooling need N_vc (§16.1.2, EN ISO 13790).
- **[Judg]**
  - South glazing receives the *least* summer sun of the non-north façades (the high sun is cut by the façade angle, and overhangs shade it well).
  - East and south-east receive as much as west and south-west, and are left out.
  - Horizontal glazing (skylights, `Área horizontal`) receives the most, about 1.7 times W, and is left out.

  "Afternoon sun" is a fair argument for *peak* temperature, but it is not the regulation's measure of seasonal gains. The indicator also uses absolute m² of glass, not glass relative to floor area or volume (the file has no floor area), and no shading (the shading field is constant).
- **Matters:** moderate. Which parishes are flagged depends on the threshold (ρ 0.50–0.96 already reported). A physically weighted measure would move the flag toward houses with E/W glazing and skylights.
- **Change:** replace the S/SW/W sum with a **summer solar exposure** per certificate, Σ_k A_k × Isol_k(NUTS III), using Tabela 05 (the `Área orientada a …` and `Área horizontal` columns are already read; the NUTS III comes from the concelho). Keep "median within building type" as the threshold. If the afternoon emphasis is wanted, weight W and SW by 1.2 and say so. Cost: one lookup table (35 rows × 9 orientations) and a small change in `glazing_orientation`. Rename the flag "summer solar exposure + uninsulated roof", since the regulation's own overheating test (the 2021 comfort indicators, Portaria 138-I/2021 n.º 1.2 b–c) needs data the file lacks.

### F13. Q5 (one class hotter): physically reasonable as an exercise, with one wording risk

- **[Reg]** The summer zones are 2 °C bands of θ_ext,v (Tabela 8). Moving every home up one zone is a +2 °C shift for V1 and V2 homes and none for V3. The method already says it is not a forecast.
- **Change:** say "+2 °C" once, so readers know the size of the exercise.

### F14. Coverage and certificate counts: one unexplained gap

- **Where:** Q8; `facts_q8q9.json`.
- **[Data]** Residential CEs issued from February 2016 to January 2026, from the stats files (existing + completed new + completed renovated, Habitação): **1,475,893**. Valid certificates in the file: **1,711,592**. A file of valid certificates should not hold more than were issued in the 10-year window, unless the stats under-count (for example by leaving out updates under art. 23(3)), some certificates are counted per fraction in one source and per building in the other, or validity was extended.
- **Matters:** it does not change any share, but coverage ("28% of homes") is a count, and the Q9 "flow" and the Q8 "stock" should be reconcilable.
- **Change:** ask ADENE. Until then, add a line in the method noting the discrepancy.

### F15. Legal statements checked

- **[Reg]** These are correct:
  - "valid for 10 years (DL 101-D/2020 art. 23(1)(b))";
  - "detached single-family buildings ≤ 50 m² exempt (art. 18(2)(a) → art. 9(1))";
  - certification on construction, major renovation, sale and lease (art. 18(1)(a), (b), (e)).
- **Missing:** art. 18(1)(f)–(g). Certificates are also required for **financing programmes and tax benefits**. In 2020–2023 the Programa de Apoio a Edifícios Mais Sustentáveis subsidised windows, insulation and heat pumps, and required certificates [Judg, from practice; not checked locally]. This creates a renovation-linked flow of certificates, plausibly richer and owner-occupied.
- **Matters:** for Q6. Part of the "income shows in upgrades" result may be subsidy uptake (which needs liquidity and paperwork) rather than private renovation. It also strengthens the "upper bound" caveat.
- **Change:** one sentence in Q6 and Q8 limits.

### F16. Label–period contradictions indicate a few percent of mislabelled walls

- **[Data]** «… rebocadas (anteriores a 1960)» appears in 6.6% of 1961–70 wall rows and in 1–2% of post-2006 rows. «… rebocadas (posterior a 1960)» appears in 13–17% of 1919–1960 rows. Either the period or the label is wrong. These are a few percent, and they go both ways.
- **Change:** report the count in the method. Optionally treat contradictory rows as "uninsulated" (both labels are uninsulated defaults, so the classification does not change; the archetype tables would).

### F17. Floors are not analysed

- **[Data]** The Pavimentos file covers 232,076 certificates. Of its rows, 68% are «Pavimento sem isolamento térmico», mostly floors over garages, pilotis or the ground.
- **[Judg]** For ground-floor flats and houses over unheated garages this element matters as much as the roof does for top floors.
- **Change:** optional; the same pipeline handles it. At least name it in "what the atlas doesn't look at", together with ventilation and airtightness, which in old Portuguese homes are often as large a loss as any single element.

### F18. `gloss.elemento.d`: "These are where a home loses most heat"

- **[Judg]** For pre-1990 Portuguese dwellings, losses through ventilation and infiltration (R_ph often 0.8–1.2 h⁻¹ before window replacement) and through thermal bridges are of the same order as each envelope element.
- **Change:** "These are the main elements through which heat escapes in winter and enters in summer."

---

## 4. Suggested changes

| # | Change | What it fixes | Cost |
|---|---|---|---|
| S1 | Make the upper reading the wall indicator, defined as "not credited with insulation in the certificate"; show the default-label share and the explicit-uninsulated share as its two parts; drop the lower-reading map or demote it to the data file | Treats a default *uninsulated* U as "unknown"; a 21% floor nobody believes shown as an equal map | Text in pt/en, `dictionary.js`, `methods*.md`; remove one indicator from the site config; notebook unchanged |
| S2 | Publish the period-informed physical bracket (49–72%) and the co-element and Madeira evidence in the method | Gives readers the physically plausible range | One notebook cell and a paragraph |
| S3 | Rewrite every description of the ambiguous label (§2.3, point 4); Madeira "comparable with the upper reading" | Misstatement of the regulation | Text only |
| S4 | Add 2021-07 as a method break in Q9; report the trends before and after; rewrite the change page | Half of the published trend is a rule change; no trend since July 2021 | Notebook segment and text; município trends recomputed |
| S5 | Start the classes page at 2021-07 (or split it); name July 2021 in the text | Pools two reference levels | `class_mix.py` constant and text |
| S6 | Rewrite the energy-class glossary (relative to a reference home, nominal, primary, includes equipment and solar) | Readers take the class as energy use | Text |
| S7 | Regulatory archetypes (≤1960, 1961–90, 1991–2005, 2006–13, 2014+) in Q2 | The 1981–2005 "cavity wall" group spans the first regulation | One dict; figures change |
| S8 | Treat "após 2006" as its own band; split or drop it in the census re-weighting | Mis-assigns 104k certificates to 2001–2010 | Small notebook change |
| S9 | Q3 wording: "as often uninsulated", not "not better insulated"; comparisons within pre-1991 and 1991–2005 | Binary data can't see insulation level | Text and one table |
| S10 | Q4: summer solar exposure Σ A_k·Isol_k from Despacho 15793-F Tabela 05, including E, SE and horizontal | S is the *least* sunny non-north façade in summer; E and skylights are left out | Lookup table and a small change to `glazing_orientation`; re-run Q4/Q5/Q7 |
| S11 | Approximate U bands for windows (frame × glass) and walls | Metal-no-break double (31% of windows) treated as "good" | Lookup table from ITE 50 Annex III (to be obtained) |
| S12 | Add the ID band (issue-date proxy) to window imputation; say that missing windows and roofs are gaps in the file | Missing windows are vintage-driven; "no roof" is not physical for houses | Small notebook change and text |
| S13 | Name art. 18(1)(f)–(g) (financing, tax benefits) in the Q6/Q8 limits | Subsidy-linked certificates may drive the "income shows in upgrades" result | Text |
| S14 | Request from ADENE: issue date, regime, energy class and R_Nt, U per element, information source (project/LNEC/default), boundary condition, floor area, improvement measures; the 2013-era label → U mapping; reconciliation of 1.71 M valid with 1.48 M issued | Would settle the wall question, the class-by-parish map and coverage | An email; the data may come under a protocol |
| S15 | If S14 delivers U and class per certificate: replace the binary indicators with U-bands (≤ Uref of the zone; ≤ 0.9; > 0.9) and map R_Nt/class by parish | Moves the atlas from labels to physics | Moderate pipeline work |
| S16 | Name floors, ventilation and thermal bridges in "what the atlas doesn't look at"; optionally add floors | Completeness of the "weak element" story | Text, or the same pipeline as roofs |
| S17 | Soften `glass.why` and `gloss.elemento.d` (F1, F18) | Overstated physics | Text |

---

## 5. What holds up

- **[Reg + Data] Climate zones taken from each certificate** (`climate.fig.note`, `methods.md:223`). This is correct. The zone is fixed by the perito from NUTS III and altitude (Manual §5.3, Tabelas 7–8; Despacho 15793-F/2013 Tabelas 02–05), so the certificate's own zone is the right one. The "not applicable" treatment of parishes without V2/V3 or I2/I3 is consistent with zones being a property of place.
- **[Reg] The zone cap in the heat maps** (no parish can show more risk than its zone mix allows). This is physically right: a V1 home is not in the heat-risk population by definition.
- **[Reg] Validity, exemptions and certification triggers** are cited correctly (F15).
- **[Data] The main-element rule** (largest area, ties to the worse class). It is sound and almost never decides by tie (109 / 42 / 12 certificates).
- **[Data] Using only residential envelope rows that match the Detalhe IDs** (`envelope.py` docstring). It is confirmed: the residential Paredes file holds 1,817,362 IDs against 1,711,592 certificates.
- **[Data] The published national figures reproduce:** walls 20.5% / 75.2%, ambiguous main wall 54.5%, Madeira ambiguous 6.8%.
- **[Reg] Treating stone, adobe, taipa, dry stone, solid brick and pre-1960 rendered walls as uninsulated** is correct (Tabela 25, rows 1–2). So is treating every «sem isolamento» label as uninsulated.
- **[Reg] Treating «Cobertura inclinada com isolamento no desvão» (insulated attic floor) as insulated** is correct: the ceiling to the unheated attic carries the insulation.
- **[Judg] The Q3 conclusion** survives within regulatory age groups (F8 table); only the wording needs tightening.
- **[Reg + Data] The January 2016 Q9 break is a rule change.** The regulation confirms the mechanism (scheduled tightening of Uref on 31 Dec 2015, Portaria 349-B/2013 Tabela I.01). The methods text can drop "probable, not confirmed" for this one.
- **[Judg] Building-type thresholds for glazing (houses against flats)** are reasonable given that the file has no floor area.
- **[Judg] Q2's statement that walls are a weak test of age**, because the labels encode age, is correct, and it is now explained by the regulation: the labels are Tabela 25 rows split at 1960.

---

## 6. Sources

Local copies (`data/raw/regulation/`, downloaded by `scripts/download_data.sh`):

- Manual SCE, consolidated (Despacho 6476-H/2021 with Despacho 9216/2021, Despacho 12935-B/2023 and Declaração de Retificação 80/2024): `txt/manual_sce_consolidado.txt`. Source: https://www.sce.pt/wp-content/uploads/2024/02/Manual-SCE-05022023.pdf. Sections used: §3.2 and Tabela 3 (p. 21–24); §5.3 and Tabelas 7–8 (p. 31–32); §6.6 and Tabela 18 (p. 45); §7.1–7.1.3.1 and Tabelas 19, 23, 25, 26 (p. 46–54); §8.1.1 and Tabela 46 (p. 73–75); §16, §16.1.1, Eq. 140, Tabela 95, §16.2 and Tabelas 96–97 (p. 142–171); §17.1, Eq. 162 and Tabela 108 (p. 196).
- Despacho 6476-H/2021 as published in DR, 2.ª série, n.º 126, 1 Jul 2021, Tabela 25 (p. 330-(120)): `txt/despacho_6476-H_2021_dr.txt`. Source: https://www.aiccopn.pt/wp-content/uploads/2021/11/0006600316.pdf
- Decreto-Lei 101-D/2020, arts. 9, 18, 23 and 44–45: `txt/dl_101-D_2020.txt`. Source: https://content.voltimum.com/pt/14157/dl_101_d_2020_re_destaques_0.pdf
- Portaria 138-I/2021, Anexo, n.º 1.2 and Tabelas 1–4: `txt/portaria_138-I_2021.txt`. Source: https://content.voltimum.com/pt/14160/portaria_n.o_138_i_2021_re_destaques.pdf
- Portaria 349-B/2013, Tabelas I.01, I.04 and I.05: `txt/portaria_349-B_2013.txt`. Source: https://fenix.ciencias.ulisboa.pt/downloadFile/1126037345801445/Portaria%20349-B-2013.pdf
- Despacho 15793-E/2013 (simplification rules for existing buildings, §1–4): `txt/despacho_15793-E_2013.txt`.
- Despacho 15793-F/2013 (climate zoning, Tabelas 02–05): `txt/despacho_15793-F_2013.txt`.
- Despacho 15793-I/2013 and 15793-K/2013 (calculation method and thermal parameters; consulted for orientation only).
- The 2013 Despachos come from https://fenix.ciencias.ulisboa.pt/downloadFile/… (URLs in `scripts/download_data.sh`).
- ADENE open data: `data/raw/sce/caracteristicas/…/Pressupostos.xlsx` and the residential CSVs; `data/raw/sce/estatisticas/EstatisticasSCE_*.csv`.

Not held locally, cited from memory and marked [Judg] where used:

- Despacho 15793-J/2013 (2013 class bands);
- Portarias 379-A/2015 and 319/2016;
- LNEC ITE 50 (2006) Annex III (window U_w) and ITE 54;
- DL 40/90 (RCCTE 1990) and DL 80/2006 (RCCTE 2006);
- the Programa de Apoio a Edifícios Mais Sustentáveis.

Web searches, without a usable result for the 2013-era label → U mapping or the NT-SCE-01 tables:

- query «"Parede simples ou dupla rebocada" "posterior a 1960" coeficiente transmissão térmica defeito REH 2013 ADENE». Results included https://estudogeral.sib.uc.pt/bitstream/10316/90146/1/ (UC thesis) and https://recipp.ipp.pt/bitstreams/f87034d5-b0db-4742-95af-7cac56137d65/download; none reproduced the table.
- query «NT-SCE-01 método de cálculo simplificado edifícios existentes valores por defeito paredes "posterior a 1960"». Results included https://repositorio.lnec.pt/bitstream/123456789/1010719/2/rel%20185-2018%20dspace.pdf (LNEC report 185/2018) and https://fenix.ciencias.ulisboa.pt/downloadFile/1126037345801450/Despacho%20(extrato)%2015793-E-2013.pdf; none gave the wall tables.
