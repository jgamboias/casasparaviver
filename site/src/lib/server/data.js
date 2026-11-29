// Build-time loader for the data contract in static/data/. Read once, validated once.
import fs from 'node:fs';
import path from 'node:path';
import { csvParse } from 'd3-dsv';
import { indicators } from '#lib/indicators.js';
import { validate } from '#lib/data/contract.js';

const DIR = path.resolve('static/data');
const read = (f) => fs.readFileSync(path.join(DIR, f), 'utf8');

let cached;

export function data() {
  if (cached) return cached;
  const facts = JSON.parse(read('facts.json'));
  const manifest = JSON.parse(read('manifest.json'));
  const topo = JSON.parse(read('parishes.topo.json'));
  const rows = csvParse(read('parish_q1q2.csv'));
  const errors = validate({ facts, manifest, topo, rows });
  if (errors.length) throw new Error('Data contract check failed:\n- ' + errors.join('\n- '));

  const num = (s) => (s === '' || s == null ? null : +s);
  const bool = (s) => s === 'True';
  const parishes = rows.map((r) => {
    const p = { code: r.code, name: r.name, mun: r.mun_code };
    for (const i of indicators) {
      p[i.code] = num(r[i.code]);
      p[i.n] = num(r[i.n]);
      p[i.show] = bool(r[i.show]);
    }
    return p;
  });
  cached = { facts, manifest, topo, parishes, version: manifest.built.replace(/\D/g, '') };
  return cached;
}

/** Map values for one indicator: parish → [value|null, n, show], plus município and national shares. */
export function mapValues(code) {
  const { parishes, facts } = data();
  const ind = indicators.find((i) => i.code === code);
  const p = {};
  const mun = {};
  for (const r of parishes) {
    const v = r[ind.code];
    const n = r[ind.n] ?? 0;
    p[r.code] = [r[ind.show] ? v : null, n, r[ind.show] ? 1 : 0];
    if (v != null && n > 0) {
      const m = (mun[r.mun] ??= [0, 0]);
      m[0] += v * n; // shares are certificate shares, so this sums counts
      m[1] += n;
    }
  }
  const munShare = Object.fromEntries(Object.entries(mun).map(([k, [a, b]]) => [k, +(a / b).toFixed(4)]));
  return { p, mun: munShare, pt: facts[ind.fact] };
}

export function thinCount(code) {
  const ind = indicators.find((i) => i.code === code);
  return data().parishes.filter((r) => !r[ind.show]).length;
}
