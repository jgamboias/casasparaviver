// npm run check: both languages have the same message keys, none empty, and every page
// in the route table has a unique slug in each language.
import fs from 'node:fs';

const load = (l) => JSON.parse(fs.readFileSync(new URL(`../src/lib/i18n/${l}.json`, import.meta.url), 'utf8'));
const pt = load('pt'), en = load('en');
const errors = [];
for (const k of Object.keys(pt)) if (!(k in en)) errors.push(`en.json: missing "${k}"`);
for (const k of Object.keys(en)) if (!(k in pt)) errors.push(`pt.json: missing "${k}"`);
for (const [l, m] of [['pt', pt], ['en', en]]) for (const [k, v] of Object.entries(m)) if (!String(v).trim()) errors.push(`${l}.json: "${k}" is empty`);

// Every t(lang, 'key') literal used in the source exists.
const used = new Set();
(function walk(d) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = new URL(e.name + (e.isDirectory() ? '/' : ''), d);
    if (e.isDirectory()) walk(p);
    else if (/\.(svelte|js)$/.test(e.name)) {
      for (const [, k] of fs.readFileSync(p, 'utf8').matchAll(/\btr?\([^,]+,\s*'([\w.-]+)'/g)) used.add(k);
    }
  }
})(new URL('../src/', import.meta.url));
for (const k of used) if (!(k in pt)) errors.push(`used in code but not in messages: "${k}"`);

// Route table: slugs present and unique per language.
const src = fs.readFileSync(new URL('../src/lib/routes.js', import.meta.url), 'utf8');
const rows = [...src.matchAll(/\{[^{}]*\bid: '([^']+)'[^{}]*\}/g)].map((m) => m[0]);
for (const l of ['pt', 'en']) {
  const slugs = rows.map((r) => r.match(new RegExp(`\\b${l}: '([^']*)'`))?.[1]);
  slugs.forEach((s, i) => s === undefined && errors.push(`routes.js: row ${i} has no ${l} slug`));
  const dup = slugs.filter((s, i) => s !== undefined && slugs.indexOf(s) !== i);
  if (dup.length) errors.push(`routes.js: duplicate ${l} slugs: ${dup}`);
}

if (errors.length) {
  console.error('check:i18n failed:\n- ' + errors.join('\n- '));
  process.exit(1);
}
console.log(`check:i18n ok (${Object.keys(pt).length} keys, ${rows.length} pages)`);
