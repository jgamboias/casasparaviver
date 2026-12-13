// Number formatting shared by the site and tools/check-data.mjs (no message imports, so Node can load it directly).
export const LOCALE = { pt: 'pt-PT', en: 'en-GB' };

const cache = new Map();
export function fmt(lang, opts) {
  const k = lang + JSON.stringify(opts);
  if (!cache.has(k)) cache.set(k, new Intl.NumberFormat(LOCALE[lang], opts));
  return cache.get(k);
}
export const pct = (lang, v, digits = 0) =>
  v == null ? '–' : fmt(lang, { style: 'percent', maximumFractionDigits: digits }).format(v);
export const int = (lang, v) => fmt(lang, { maximumFractionDigits: 0 }).format(v);
export const num = (lang, v, digits = 2) =>
  fmt(lang, { maximumFractionDigits: digits, minimumFractionDigits: digits }).format(v);


/** How each fact is formatted in text, by what it means, not by its size. Flattened fact names (q3q5_heat_risk);
 *  first match wins. Anything unmatched: integers as integers, other values within ±1 as whole percentages, the rest
 *  with one decimal (shares near 0% or 100% get one decimal). `tools/check-data.mjs` renders every message and fails if a correlation, slope, ratio or
 *  dissimilarity comes out as a percentage. */
export const FACT_FORMATS = [
  [/_year$|_segment_start$/, (lang, v) => String(v)],                      // calendar years, never grouped (2025, not 2,025)
  [/_rank$|_countries$|_years_per_step$|_decile$/, (lang, v) => String(v)], // small counts and ranks
  [/(^|_)rho(_|$)/, (lang, v) => num(lang, v, 2)],                         // correlations
  [/_D_|_D$/, (lang, v) => num(lang, v, 2)],                                 // dissimilarity index
  [/_slope|_step_/, (lang, v) => num(lang, v, 3)],                           // class points per year; steps in class points
  [/(^|_)ratio_/, (lang, v) => num(lang, v, 2)],                             // representation ratios
  [/_pp_per_/, (lang, v) => num(lang, v, 1)],                                // points per +10% income
  [/_pp_|_pp$/, (lang, v) => int(lang, v)],                                  // already in percentage points
  [/_m2_/, (lang, v) => num(lang, v, 1)],                                    // areas
  [/_mn$/, (lang, v) => num(lang, v, 2)],                                    // counts of homes in millions (2,29 milhões)
  [/in_worst|zone_share_/, (lang, v) => pct(lang, v, 1)],                     // shares compared side by side / small shares
  // a total given with its parts in the same sentence: one decimal, so the parts add up (20,5% + 54,7% = 75,2%)
  [/^(wall_uninsulated_low|wall_uninsulated_high|wall_default|classes_poor|classes_good)$/, (lang, v) => pct(lang, v, 1)]
];

// A share within 5 points of 0 or 1 gets one decimal, so 0.9983 doesn't print as "100%" nor 0.004 as "0%".
const nearEdge = (v) => (Math.abs(v) > 0 && Math.abs(v) < 0.05) || (Math.abs(v) > 0.95 && Math.abs(v) < 1);

/** Formats every number in the merged facts for use as message variables. Nested files are flattened with
 *  an underscore: facts.q3q5.heat_risk → {q3q5_heat_risk}. */
export function factVars(lang, facts, prefix = '') {
  const out = {};
  for (const [k, v] of Object.entries(facts)) {
    const key = prefix + k;
    if (v && typeof v === 'object' && !Array.isArray(v)) Object.assign(out, factVars(lang, v, `${key}_`));
    if (typeof v === 'string' && /^\d{4}-\d{2}$/.test(v)) {                // a month, e.g. a break in a series: "jan. 2016"
      const d = new Date(v + '-15');
      const part = (o) => new Intl.DateTimeFormat(LOCALE[lang], o).format(d);
      out[key] = `${part({ month: 'short' })} ${part({ year: 'numeric' })}`;
      continue;
    }
    if (typeof v !== 'number') continue;
    const rule = FACT_FORMATS.find(([re]) => re.test(key));
    out[key] = rule ? rule[1](lang, v) : Number.isInteger(v) ? int(lang, v) : Math.abs(v) <= 1 ? pct(lang, v, nearEdge(v) ? 1 : 0) : num(lang, v, 1);
  }
  return out;
}
