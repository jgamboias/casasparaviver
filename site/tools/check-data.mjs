// npm run check: the data contract still satisfies what the site relies on.
import fs from 'node:fs';
import { csvParse } from 'd3-dsv';
import { validate, FACT_FILES } from '../src/lib/data/contract.js';
import { FILES, MUN_FILES } from '../src/lib/indicators.js';

const read = (f) => fs.readFileSync(new URL(`../static/data/${f}`, import.meta.url), 'utf8');
const facts = JSON.parse(read('facts.json'));
for (const [k, f] of Object.entries(FACT_FILES)) facts[k] = JSON.parse(read(f));
const csv = (m) => Object.fromEntries(Object.entries(m).map(([k, f]) => [k, csvParse(read(f))]));
const errors = validate({
  facts,
  manifest: JSON.parse(read('manifest.json')),
  topo: JSON.parse(read('parishes.topo.json')),
  files: csv(FILES),
  munFiles: csv(MUN_FILES)
});
// Render every message with the real facts: a correlation, slope, ratio or dissimilarity must never print as a %,
// and no placeholder may stay unfilled.
const { factVars, FACT_FORMATS } = await import('../src/lib/i18n/format.js');
for (const lang of ['pt', 'en']) {
  const vars = factVars(lang, facts);
  for (const [k, v] of Object.entries(vars)) {
    if (/(^|_)rho(_|$)|_slope|(^|_)ratio_|_D_|_D$/.test(k) && v.includes('%')) errors.push(`fact "${k}" renders as a percentage: ${v}`);
  }
  // a non-zero share must not print as "0%", nor a share below 1 as "100%"
  const flat = (o, p = '') => Object.entries(o).flatMap(([k, v]) => (v && typeof v === 'object' && !Array.isArray(v) ? flat(v, `${p}${k}_`) : [[p + k, v]]));
  for (const [k, v] of flat(facts)) {
    if (typeof v !== 'number' || !(k in vars)) continue;
    const s = vars[k].replace(/\s/g, '');
    if ((v !== 0 && /^-?0%$/.test(s)) || (v < 1 && /^100%$/.test(s))) errors.push(`fact "${k}" (${v}) renders as ${vars[k]}`);
  }
  const msgs = JSON.parse(fs.readFileSync(new URL(`../src/lib/i18n/${lang}.json`, import.meta.url), 'utf8'));
  for (const [key, text] of Object.entries(msgs)) {
    for (const [, name] of text.matchAll(/\{(\w+)\}/g)) {
      // filled by components: map values, figure titles, file sizes and dates, chart notes, and the About page
      // (author, year, url, build id, build date)
      const known = name in vars || ['n', 'name', 'lo', 'hi', 'mun', 'pt', 'min_n', 'count', 'release', 'built', 'raw',
        'title', 'sub', 'size', 'build_id', 'author', 'year', 'url', 'built_date', 'date', 'min', 'max', 'v', 'file', 'cold_rank_ord'].includes(name);
      if (!known) errors.push(`${lang}.json "${key}": placeholder {${name}} has no fact`);
    }
  }
}
// Every row of the shared sensitivity log comes from the same build as the manifest (no rows left from an older run).
const manifestBuild = JSON.parse(read('manifest.json')).build_id;
const sens = csvParse(read('figures/sensitivity.csv'));
const stale = sens.filter((r) => r.build_id !== manifestBuild);
if (stale.length) errors.push(`figures/sensitivity.csv: ${stale.length} rows not from build ${manifestBuild} (e.g. ${stale[0].notebook}, ${stale[0].build_id || 'no build_id'})`);
if (errors.length) {
  console.error('check:data failed:\n- ' + errors.join('\n- '));
  process.exit(1);
}
console.log('check:data ok');
