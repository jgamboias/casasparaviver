// Rules the site relies on. Used by the build (server/data.js) and by tools/check-data.mjs.
import { indicators, FILES, MUN_FILES, factOf } from '../indicators.js';

export const FACT_FILES = { q3q5: 'facts_q3q5.json', q6q7: 'facts_q6q7.json', q8q9: 'facts_q8q9.json', classes: 'facts_classes.json' };

export function validate({ facts, manifest, topo, files, munFiles }) {
  const errors = [];
  const need = (cond, msg) => cond || errors.push(msg);

  need(manifest.built && manifest.sce_release, 'manifest.json: needs "built" and "sce_release"');
  // Every facts file comes from the same build (scripts/build_data.sh), so no notebook read a stale output.
  const builds = { 'facts.json': facts.build_id, ...Object.fromEntries(Object.entries(FACT_FILES).map(([k, f]) => [f, facts[k]?.build_id])) };
  for (const [f, b] of Object.entries(builds)) need(b, `${f}: needs "build_id"`);
  need(new Set(Object.values(builds)).size === 1, `facts files come from different builds: ${JSON.stringify(builds)}`);
  need(manifest.build_id && manifest.build_id !== 'mixed', 'manifest.json: notebooks from different builds (rerun scripts/build_data.sh)');

  const geoms = topo?.objects?.parishes?.geometries ?? [];
  need(geoms.length > 0, 'parishes.topo.json: no "parishes" object');
  const topoCodes = new Set(geoms.map((g) => g.properties?.code));
  const munCodes = new Set([...topoCodes].map((c) => c.slice(0, 4)));

  for (const [key, rows] of Object.entries(files)) {
    const f = FILES[key];
    const codes = new Set(rows.map((r) => r.code));
    need(rows.length === codes.size, `${f}: duplicate parish codes`);
    const missing = [...topoCodes].filter((c) => !codes.has(c));
    const extra = [...codes].filter((c) => !topoCodes.has(c));
    need(!missing.length, `${f}: ${missing.length} TopoJSON parishes missing (e.g. ${missing.slice(0, 3)})`);
    need(!extra.length, `${f}: ${extra.length} codes not in TopoJSON (e.g. ${extra.slice(0, 3)})`);
  }
  for (const [key, rows] of Object.entries(munFiles ?? {})) {
    const have = new Set(rows.map((r) => r.mun_code));
    const missing = [...munCodes].filter((c) => !have.has(c));
    need(!missing.length, `${MUN_FILES[key]}: ${missing.length} municípios missing (e.g. ${missing.slice(0, 3)})`);
  }

  const minN = facts.min_n;
  const minEb = facts.min_n_eb;
  need(Number.isInteger(minN) && Number.isInteger(minEb), 'facts.json: "min_n" and "min_n_eb" must be integers');
  for (const i of indicators) {
    if (i.level === 'mun') {
      const mcols = munFiles?.[i.file]?.columns ?? [];
      for (const c of [i.col ?? i.code, i.n, ...(i.slope ?? []), ...(i.dist ?? [])]) need(mcols.includes(c), `${MUN_FILES[i.file]}: missing column "${c}"`);
      need(i.fact == null || typeof factOf(facts, i.fact) === 'number', `facts: missing "${i.fact}"`);
      continue;
    }
    const rows = files[i.file];
    const f = FILES[i.file];
    if (!rows) { errors.push(`indicator "${i.code}": unknown file "${i.file}"`); continue; }
    const cols = rows.columns ?? Object.keys(rows[0] ?? {});
    const valCol = i.col ?? i.code;
    for (const c of [valCol, i.n, i.show, i.lo, i.hi, i.na].filter(Boolean)) need(cols.includes(c), `${f}: missing column "${c}"`);
    const mcols = munFiles?.[i.file]?.columns ?? [];
    need(mcols.includes(i.code), `${MUN_FILES[i.file]}: missing column "${i.code}"`);
    need(i.fact === null || typeof factOf(facts, i.fact) === 'number', `facts: missing "${i.fact}"`); // null: no national value (age residuals)
    need(i.breaks?.length === 4 && i.breaks.every((b, k) => k === 0 || b > i.breaks[k - 1]), `indicator "${i.code}": needs 4 increasing breaks`);
    const [lo, hi] = i.domain ?? [null, null];
    const floor = i.col?.endsWith('_eb') ? minEb : minN;
    let bad = 0;
    for (const r of rows) {
      const v = r[valCol] === '' ? null : +r[valCol];
      if (v != null && Number.isNaN(v)) bad++;
      if (v != null && ((lo != null && v < lo) || (hi != null && v > hi))) bad++;
      if (i.show && r[i.show] === 'True' && (!(+r[i.n] >= floor) || v == null)) bad++;
      // interval contains the estimate (checked where shown: for 1–2 certificates the posterior is so skewed that
      // its mean can sit above the 97.5% point, which is correct but never displayed)
      if (i.lo && v != null && r[i.show] === 'True' && !(+r[i.lo] <= v + 1e-4 && v <= +r[i.hi] + 1e-4)) bad++;
    }
    need(!bad, `${f}: ${bad} rows break the rules for "${i.code}" (value inside [${lo}, ${hi}]; show only when n ≥ ${floor} and a value exists; lo ≤ value ≤ hi where shown). Not-applicable parishes are masked by the loader`);
  }
  return errors;
}
