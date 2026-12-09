// Build-time loader for the data contract in static/data/. Read once, validated once.
import fs from 'node:fs';
import path from 'node:path';
import { csvParse } from 'd3-dsv';
import { indicators, byCode, FILES, MUN_FILES, factOf } from '#lib/indicators.js';
import { validate, FACT_FILES } from '#lib/data/contract.js';

const DIR = path.resolve('static/data');
const read = (f) => fs.readFileSync(path.join(DIR, f), 'utf8');

let cached;

/** facts.json at the top level, each facts_<x>.json under its key: facts.q3q5.heat_risk. */
export function readFacts(readFile = read) {
  const facts = JSON.parse(readFile('facts.json'));
  for (const [k, f] of Object.entries(FACT_FILES)) facts[k] = JSON.parse(readFile(f));
  return facts;
}

export function data() {
  if (cached) return cached;
  const facts = readFacts();
  const manifest = JSON.parse(read('manifest.json'));
  const topo = JSON.parse(read('parishes.topo.json'));
  const files = Object.fromEntries(Object.entries(FILES).map(([k, f]) => [k, csvParse(read(f))]));
  const munFiles = Object.fromEntries(Object.entries(MUN_FILES).map(([k, f]) => [k, csvParse(read(f))]));
  const errors = validate({ facts, manifest, topo, files, munFiles });
  if (errors.length) throw new Error('Data contract check failed:\n- ' + errors.join('\n- '));

  const num = (s) => (s === '' || s == null ? null : +s);
  const byFile = Object.fromEntries(Object.entries(files).map(([k, rows]) => [k, new Map(rows.map((r) => [r.code, r]))]));
  const parishes = files.q1q2.map((r) => {
    const p = { code: r.code, name: r.name, mun: r.mun_code };
    for (const i of indicators) {
      if (i.level === 'mun') continue; // read from the município file in mapValues
      const row = byFile[i.file].get(r.code);
      p[i.code] = num(row[i.col ?? i.code]);
      p['n_' + i.code] = num(row[i.n]) ?? 0;
      p['show_' + i.code] = i.show ? row[i.show] === 'True' : p[i.code] != null;
      p['na_' + i.code] = i.na ? row[i.na] === 'True' : false;
      p['lo_' + i.code] = i.lo ? num(row[i.lo]) : null;
      p['hi_' + i.code] = i.hi ? num(row[i.hi]) : null;
      p['raw_' + i.code] = i.col ? num(row[i.code]) : null; // the observed share, when the map shows an estimate
      p['homes_' + i.code] = i.homes ? num(row[i.homes]) : null; // homes lived in with the problem (census 2021)
    }
    return p;
  });
  const mun = Object.fromEntries(Object.entries(munFiles).map(([k, rows]) => [k, new Map(rows.map((r) => [r.mun_code, r]))]));
  cached = { facts, manifest, topo, parishes, mun, version: manifest.built.replace(/\D/g, '') };
  return cached;
}

/** Map values for one indicator: parish → [value|null, n, show, lo, hi, na, observed, homes], plus município and national values.
 *  The município value comes from the notebooks (all the município's certificates, matched to a parish or not). */
export function mapValues(code) {
  const { parishes, facts, mun } = data();
  const ind = byCode[code];
  const p = {};
  if (ind.level === 'mun') {
    // Each parish carries its município's value; `s` holds the município's slope and interval (class steps per decade).
    // `slope`: the município's slope and interval (class steps per decade); `dist`: its counts per class.
    const s = {}, dist = {};
    const num = (x) => (x === '' || x == null ? null : +(+x).toFixed(4));
    for (const r of parishes) {
      const m = r.code.slice(0, 4);
      const row = mun[ind.file].get(m);
      const v = num(row?.[ind.col ?? ind.code]);
      p[r.code] = [v, num(row?.[ind.n]) ?? 0, v == null ? 0 : 1, null, null, 0, null];
      if (v != null && ind.slope) s[m] = ind.slope.map((c) => num(row[c]));
      if (v != null && ind.dist) dist[m] = ind.dist.map((c) => +row[c]);
    }
    return { p, mun: {}, pt: factOf(facts, ind.fact), ...(ind.slope ? { slope: s } : {}), ...(ind.dist ? { dist } : {}) };
  }
  for (const r of parishes) {
    const show = r['show_' + code] && !r['na_' + code];
    p[r.code] = [show ? r[code] : null, r['n_' + code], show ? 1 : 0, show ? r['lo_' + code] : null, show ? r['hi_' + code] : null,
      r['na_' + code] ? 1 : 0, r['na_' + code] ? null : r['raw_' + code], show ? r['homes_' + code] : null]; // observed share kept for thin parishes (table)
  }
  const munValue = {};
  for (const [k, row] of mun[ind.file]) if (row[code] !== '' && row[code] != null) munValue[k] = +(+row[code]).toFixed(4);
  return { p, mun: munValue, pt: factOf(facts, ind.fact) };
}

/** Parishes hidden for too few observations (not those where the indicator doesn't apply). */
export function thinCount(code) {
  const { p } = mapValues(code);
  return Object.values(p).filter(([, , show, , , na]) => !show && !na).length;
}
