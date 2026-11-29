// Indicators the site shows, read from the contract columns in parish_q1q2.csv.
// To move into the pipeline as indicators.json (tech-plan.md §3).
export const BREAKS = [0.2, 0.4, 0.6, 0.8]; // fixed bins, never computed in the browser

export const indicators = [
  { code: 'wall_uninsulated_low', n: 'n_wall', show: 'show_wall', ramp: 'winter', fact: 'wall_uninsulated_low' },
  { code: 'glass_single', n: 'n_glass', show: 'show_glass', ramp: 'winter', fact: 'glass_single', page: 'vidro-simples' },
  { code: 'roof_uninsulated', n: 'n_roof', show: 'show_roof', ramp: 'summer', fact: 'roof_uninsulated' },
  { code: 'any_weak_low', n: 'n_any', show: 'show_any', ramp: 'winter', fact: 'any_weak_low' }
];

export const byCode = Object.fromEntries(indicators.map((i) => [i.code, i]));

/** Bin index 0–4 for a share, or -1 when missing. */
export function bin(v) {
  if (v == null || Number.isNaN(v)) return -1;
  let b = 0;
  while (b < BREAKS.length && v >= BREAKS[b]) b++;
  return b;
}

// INE district codes (2013). 31 and 32 are the Madeira islands.
export const DISTRICTS = {
  '01': 'Aveiro', '02': 'Beja', '03': 'Braga', '04': 'Bragança', '05': 'Castelo Branco', '06': 'Coimbra',
  '07': 'Évora', '08': 'Faro', '09': 'Guarda', '10': 'Leiria', '11': 'Lisboa', '12': 'Portalegre',
  '13': 'Porto', '14': 'Santarém', '15': 'Setúbal', '16': 'Viana do Castelo', '17': 'Vila Real',
  '18': 'Viseu', '31': 'Madeira', '32': 'Madeira'
};
