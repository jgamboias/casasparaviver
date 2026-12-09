// The one route behind every public page: resolves the URL through the route table.
import fs from 'node:fs';
import path from 'node:path';
import { error } from '@sveltejs/kit';
import { matchPath, allEntries } from '#lib/routes.js';
import { FILES, MUN_FILES } from '#lib/indicators.js';
import { csvParse } from 'd3-dsv';
import { data } from '#lib/server/data.js';
import { markdown } from '#lib/server/markdown.js';

export const entries = allEntries;

const figure = (f) => csvParse(fs.readFileSync(path.resolve('static/data/figures', f), 'utf8')).map((r) => ({ ...r }));

// The method page is the repo's methods.md (English) and methods.pt.md (Portuguese), rendered at build time.
const METHOD = { en: '../methods.md', pt: '../methods.pt.md' };

export function load({ params }) {
  const m = matchPath(params.path);
  if (!m) error(404);
  const { facts } = data();
  const { page, lang } = m;
  const out = {
    lang, facts,
    route: { id: page.id, kind: page.kind, chapter: page.chapter ?? null, soon: page.soon ?? false, prefix: page.prefix ?? null, options: page.options ?? null }
  };
  if (page.chapter === 'data')
    out.sizes = Object.fromEntries(
      Object.entries({ ...FILES, q9: MUN_FILES.q9, classes: MUN_FILES.classes, health: MUN_FILES.health }).map(([k, f]) => [k, fs.statSync(path.resolve('static/data', f)).size])
    );
  if (page.kind === 'method') out.html = markdown(fs.readFileSync(path.resolve(METHOD[lang]), 'utf8'));
  // Small charts read their published figure tables at build time.
  if (page.id === 'vidro-simples') out.chart = figure('q2_period.csv');
  // The homes page: weak elements by age group, houses (whole buildings) against flats (units under horizontal property)
  if (page.id === 'indicadores') {
    out.types = figure('q2_type_period.csv').filter((r) => r.indicator === 'any_weak_high');
    out.rented = figure('q6_rented_fifths.csv');                 // weak elements by fifth of homes, ranked on the rented share
    out.market = figure('q6_market.csv').filter((r) => r.rent_m2 !== '' && r.poor !== '');   // rents against E/F share
  }
  // The people chapter: winter and heat deaths by NUTS III region against homes with a weak element
  if (page.chapter === 'people') out.health = figure('q7_health_nuts3.csv');
  // Home: the energy-class mix of the last full year's certificates (existing homes), as label arrows.
  if (page.kind === 'home') {
    const row = figure('q9_national.csv').find((r) => +r.year === facts.q8q9.q9_last_full_year);
    out.classes = ['A+', 'A', 'B', 'B-', 'C', 'D', 'E', 'F'].map((c) => ({ c, v: +row[c] }));
    // the boxes' small graphics: shares by the regulation's age groups
    out.mini = {
      groups: figure('q2_archetype.csv').map((r) => ({
        glass: +r.glass_single, roof: +r.roof_uninsulated, wall_lo: +r.wall_uninsulated_low, wall: +r.wall_uninsulated_high, any: +r.any_weak_high }))
    };
  }
  return out;
}
