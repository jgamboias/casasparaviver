// Indicators the site shows, read from the parish files of the data contract.
// To move into the pipeline as indicators.json.
//   file    parish CSV in static/data (FILES below); `col` is the value column when it isn't `code`
//           (shares estimated from certificates are mapped as their shrunk value, `<code>_eb`)
//   lo, hi  95% interval columns, when the value has one
//   n       denominator column (certificates, residents, households or dwellings)
//   show    display-flag column, or null when every parish with a value is shown
//   na      column marking parishes where the indicator doesn't apply (drawn blank, not hatched)
//   mun     município value: column `code` of MUN_FILES[file], computed from all the município's certificates
//   fact    national value in the merged facts ('q3q5.heat_risk' reads facts_q3q5.json)
//   fmt     'pct' share · 'pp' change in percentage points · 'eur' euros · 'per100' certificates per 100 homes ·
//           'class' a category from `categories` ({ v, key }: value, message key)
//   level   'mun' when the value is the município's (each parish drawn with its município's value); `col` its column
//   dist    município maps: count columns of a distribution shown in the readout (energy classes A+ to F)
//   breaks  four fixed class breaks, never computed in the browser
//   domain  [low, high] valid range (checked by the contract) and, unless `ends`/`bar` say otherwise, the legend ends
//           and readout bar; null = open-ended
export const BREAKS = [0.2, 0.4, 0.6, 0.8];

export const FILES = {
  q1q2: 'parish_q1q2.csv',
  q3q5: 'parish_q3q5.csv',
  q6q7: 'parish_q6q7.csv',
  q8: 'parish_q8.csv'
};
export const MUN_FILES = {
  q1q2: 'municipio_q1q2.csv',
  q3q5: 'municipio_q3q5.csv',
  q6q7: 'municipio_q6q7.csv',
  q8: 'municipio_q8.csv',
  q9: 'municipio_q9.csv',
  classes: 'municipio_classes.csv',
  health: 'municipio_health.csv'
};

const share = { fmt: 'pct', breaks: BREAKS, domain: [0, 1] };
// Certificate shares: mapped as the shrunk value with its 95% interval, shown from 15 certificates.
const eb = (code) => ({ col: `${code}_eb`, lo: `${code}_lo`, hi: `${code}_hi`, show: `show_${code}_eb`, adjusted: 'map.adjusted' });
// "Compared with age" (Q2): shrunk residual in percentage points, on a diverging ramp, no national value.
const resid = (base) => ({
  code: `${base}_resid`, group: 'resid', base, file: 'q1q2', n: `n_${base}_resid`, col: `${base}_resid_eb`, lo: `${base}_resid_lo`,
  hi: `${base}_resid_hi`, show: `show_${base}_resid_eb`, ramp: 'diverging', fact: null, fmt: 'pp', breaks: [-0.15, -0.05, 0.05, 0.15],
  domain: [-1, 1], ends: [null, null], bar: [-0.3, 0.3], adjusted: 'map.adjusted.resid', method: 'q2', certs: true
});
//   homes    parish column with the number of homes lived in that have the problem (shown in the readout)
//   page     the indicator's own page (route id)          resid   its "compared with age" view
//   method   anchor on the method page                    certs   counted in certificates (shows fig.note.certs)
//   lede     note shown under the map title (message key)  reverse darker = lower value
//   what     the readout writes ind.<code>.what under the value (what the percentage is of)
//   interior its title compares the inland districts (shows fig.note.interior)   unit  message after the readout value
//   count    the map also has a count view: a circle per parish sized by value × n (ind.<code>.count.* messages)

export const indicators = [
  // As casas (Q1)
  { code: 'glass_single', group: 'homes', file: 'q1q2', n: 'n_glass', ...eb('glass_single'), ramp: 'deficit', fact: 'glass_single', page: 'vidro-simples', homes: 'homes_glass_single',
    resid: 'glass_single_resid', method: 'q1', certs: true, ...share },
  { code: 'wall_uninsulated_high', group: 'homes', file: 'q1q2', n: 'n_wall', ...eb('wall_uninsulated_high'), ramp: 'deficit', fact: 'wall_uninsulated_high',
    page: 'paredes', homes: 'homes_wall_uninsulated_high', resid: 'wall_uninsulated_high_resid', lede: 'map.note.walls', method: 'q1', certs: true, ...share },
  { code: 'roof_uninsulated', group: 'homes', file: 'q1q2', n: 'n_roof', ...eb('roof_uninsulated'), ramp: 'deficit', fact: 'roof_uninsulated',
    page: 'coberturas', homes: 'homes_roof_uninsulated', resid: 'roof_uninsulated_resid', method: 'q1', certs: true, ...share },
  { code: 'any_weak_high', group: 'homes', file: 'q1q2', n: 'n_any', ...eb('any_weak_high'), ramp: 'deficit', fact: 'any_weak_high', homes: 'homes_any_weak_high',
    lede: 'map.note.any_weak', method: 'q1', certs: true, ...share },
  // Face à idade (Q2): views of the three element maps, reached through their "resid" switch
  resid('wall_uninsulated_high'),
  resid('glass_single'),
  resid('roof_uninsulated'),
  // O clima (Q3–Q5)
  { code: 'i23_wall_high', group: 'climate', file: 'q3q5', n: 'n_i23', ...eb('i23_wall_high'), na: 'na_i23', ramp: 'deficit',
    fact: 'q3q5.i23_wall_uninsulated_high', method: null, certs: true, ...share },
  { code: 'heat_risk', group: 'climate', file: 'q3q5', n: 'n_heat_risk', ...eb('heat_risk'), adjusted: 'map.adjusted.heat', na: 'na_heat_risk',
    ramp: 'deficit', fact: 'q3q5.heat_risk', method: null, certs: true,
    // no parish reaches 60%: breaks of 10 points use all five colours
    fmt: 'pct', breaks: [0.1, 0.2, 0.3, 0.4], domain: [0, 1], ends: [0, null], bar: [0, 0.6] },
  { code: 'heat_v2_exposed', group: 'climate', file: 'q3q5', n: 'n_heat_risk', ...eb('heat_v2_exposed'), adjusted: 'map.adjusted.heat',
    show: 'show_heat_risk_eb', na: 'na_heat_v2', ramp: 'deficit', method: null, certs: true,
    fact: 'q3q5.heat_v2_exposed_share', fmt: 'pct', breaks: [0.05, 0.1, 0.2, 0.3], domain: [0, null] },
  // Os rendimentos and As pessoas (Q6–Q7)
  { code: 'income_2021', group: 'income', file: 'q6q7', n: 'residents', show: null, ramp: 'people', reverse: true, fact: 'q6q7.income_pt_2021',
    method: 'people', fmt: 'eur', unit: 'ind.income_2021.unit', breaks: [9000, 10500, 12000, 14000], domain: [null, null] },
  { code: 'over65_share', group: 'people', file: 'q6q7', n: 'residents', show: null, ramp: 'people', fact: 'q6q7.over65_share',
    interior: true, count: true, method: 'people', fmt: 'pct', breaks: [0.2, 0.25, 0.3, 0.4], domain: [0, 1] },
  { code: 'overcrowded_share', group: 'people', file: 'q6q7', n: 'households', show: null, ramp: 'people', fact: 'q6q7.overcrowded_share',
    method: 'people', fmt: 'pct', breaks: [0.05, 0.08, 0.11, 0.15], domain: [0, 1] },
  // Winter deaths: each município drawn with its NUTS III region's value (INE publishes deaths by month only down to
  // NUTS III). Not in a map switch: the climate page shows the regions as a chart with their intervals instead.
  { code: 'ewm', group: 'health', level: 'mun', file: 'health', col: 'ewm', n: 'deaths_65_winter', show: null, ramp: 'people', fact: 'q6q7.ewm_pt',
    method: 'people', fmt: 'pct', breaks: [0.18, 0.21, 0.24, 0.26], domain: [-1, null], ends: [0.1, 0.3], bar: [0, 0.4] },
  // A mudança (Q9): the município's trend class, each parish drawn with its município's colour
  { code: 'trend', group: 'change', level: 'mun', file: 'q9', n: 'n_trend', thinLegend: 'ind.trend.thin_legend', ramp: 'diverging', fact: null,
    method: null, fmt: 'class', breaks: [-0.5, -0.25, 0.25, 0.5], domain: [-1, 1], slope: ['slope_decade', 'slope_decade_lo', 'slope_decade_hi'],
    categories: [{ v: -1, key: 'ind.trend.cat.better' }, { v: 0, key: 'ind.trend.cat.flat' }, { v: 1, key: 'ind.trend.cat.worse' }] },
  // As casas · Classes energéticas: the class of the certificates for existing homes since 2017, by município
  // (the monthly statistics give the class but not the parish). `dist`: the count columns per class, A+ to F.
  { code: 'classes_poor', group: 'classes', level: 'mun', file: 'classes', col: 'poor', n: 'certificates', show: null, ramp: 'deficit',
    fact: 'classes.poor', fmt: 'pct', breaks: BREAKS, domain: [0, 1], method: 'classes', what: true,
    dist: ['cls_Ap', 'cls_A', 'cls_B', 'cls_Bm', 'cls_C', 'cls_D', 'cls_E', 'cls_F'] },
  // O que os dados veem (Q3)
  { code: 'coverage', group: 'data', file: 'q8', n: 'dwellings', show: 'show_coverage', thinLegend: 'ind.coverage.thin_legend', ramp: 'coverage',
    fact: 'q8q9.coverage', interior: true, method: 'q3', fmt: 'per100', breaks: [0.1, 0.2, 0.3, 0.4], domain: [0, null] }
];

export const byCode = Object.fromEntries(indicators.map((i) => [i.code, i]));
export const inGroup = (g) => indicators.filter((i) => i.group === g);

/** Bin index 0–4 for a value, or -1 when missing. */
export function bin(v, breaks = BREAKS) {
  if (v == null || Number.isNaN(v)) return -1;
  let b = 0;
  while (b < breaks.length && v >= breaks[b]) b++;
  return b;
}

/** Colour class 0–4 for a value: the bin, flipped for indicators where darker means lower (income). */
export const colour = (ind, v) => {
  const b = bin(v, ind.breaks);
  return b < 0 || !ind.reverse ? b : 4 - b;
};

/** A national value from the merged facts: 'glass_single' or 'q3q5.heat_risk'. */
export const factOf = (facts, path) => (path == null ? null : path.split('.').reduce((o, k) => o?.[k], facts));

// INE district codes (2013). 31 and 32 are the Madeira islands.
export const DISTRICTS = {
  '01': 'Aveiro', '02': 'Beja', '03': 'Braga', '04': 'Bragança', '05': 'Castelo Branco', '06': 'Coimbra',
  '07': 'Évora', '08': 'Faro', '09': 'Guarda', '10': 'Leiria', '11': 'Lisboa', '12': 'Portalegre',
  '13': 'Porto', '14': 'Santarém', '15': 'Setúbal', '16': 'Viana do Castelo', '17': 'Vila Real',
  '18': 'Viseu', '31': 'Madeira', '32': 'Madeira'
};
