// npm run check: the data contract still satisfies what the site relies on.
import fs from 'node:fs';
import { csvParse } from 'd3-dsv';
import { validate } from '../src/lib/data/contract.js';

const read = (f) => fs.readFileSync(new URL(`../static/data/${f}`, import.meta.url), 'utf8');
const errors = validate({
  facts: JSON.parse(read('facts.json')),
  manifest: JSON.parse(read('manifest.json')),
  topo: JSON.parse(read('parishes.topo.json')),
  rows: csvParse(read('parish_q1q2.csv'))
});
if (errors.length) {
  console.error('check:data failed:\n- ' + errors.join('\n- '));
  process.exit(1);
}
console.log('check:data ok');
