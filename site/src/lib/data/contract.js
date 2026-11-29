// Rules the site relies on. Used by the build (server/data.js) and by tools/check-data.mjs.
import { indicators } from '../indicators.js';

export function validate({ facts, manifest, topo, rows }) {
  const errors = [];
  const need = (cond, msg) => cond || errors.push(msg);

  need(manifest.built && manifest.sce_release, 'manifest.json: needs "built" and "sce_release"');
  const geoms = topo?.objects?.parishes?.geometries ?? [];
  need(geoms.length > 0, 'parishes.topo.json: no "parishes" object');

  const topoCodes = new Set(geoms.map((g) => g.properties?.code));
  const csvCodes = new Set(rows.map((r) => r.code));
  need(rows.length === csvCodes.size, 'parish_q1q2.csv: duplicate parish codes');
  const missing = [...topoCodes].filter((c) => !csvCodes.has(c));
  const extra = [...csvCodes].filter((c) => !topoCodes.has(c));
  need(!missing.length, `parish_q1q2.csv: ${missing.length} TopoJSON parishes missing (e.g. ${missing.slice(0, 3)})`);
  need(!extra.length, `parish_q1q2.csv: ${extra.length} codes not in TopoJSON (e.g. ${extra.slice(0, 3)})`);

  const minN = facts.min_n;
  need(Number.isInteger(minN), 'facts.json: "min_n" must be an integer');
  const cols = rows.columns ?? Object.keys(rows[0] ?? {});
  for (const i of indicators) {
    for (const c of [i.code, i.n, i.show]) need(cols.includes(c), `parish_q1q2.csv: missing column "${c}"`);
    need(typeof facts[i.fact] === 'number', `facts.json: missing "${i.fact}"`);
    let bad = 0;
    for (const r of rows) {
      const v = r[i.code] === '' ? null : +r[i.code];
      if (v != null && !(v >= 0 && v <= 1)) bad++;
      if (r[i.show] === 'True' && !(+r[i.n] >= minN)) bad++;
      if (r[i.show] === 'True' && v == null) bad++;
    }
    need(!bad, `parish_q1q2.csv: ${bad} rows break the rules for "${i.code}" (share in 0–1; show only when n ≥ ${minN} and a value exists)`);
  }
  return errors;
}
