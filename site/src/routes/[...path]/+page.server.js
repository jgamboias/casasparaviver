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
    route: { id: page.id, kind: page.kind, chapter: page.chapter ?? null, prefix: page.prefix ?? null, options: page.options ?? null }
  };
  if (page.chapter === 'data')
    out.sizes = Object.fromEntries(
      Object.entries({ ...FILES, q9: MUN_FILES.q9, classes: MUN_FILES.classes }).map(([k, f]) => [k, fs.statSync(path.resolve('static/data', f)).size])
    );
  if (page.kind === 'method') out.html = markdown(fs.readFileSync(path.resolve(METHOD[lang]), 'utf8'));
  // Small charts read their published figure tables at build time.
  if (page.id === 'vidro-simples') out.chart = figure('q2_period.csv');
  if (page.chapter === 'people') out.chart = figure('q6_income_deciles.csv');
  if (page.chapter === 'change') out.chart = figure('q9_national.csv');
  // Home: the energy-class mix of the last full year's certificates (existing homes), as label arrows.
  if (page.kind === 'home') {
    const row = figure('q9_national.csv').find((r) => +r.year === facts.q8q9.q9_last_full_year);
    out.classes = ['A+', 'A', 'B', 'B-', 'C', 'D', 'E', 'F'].map((c) => ({ c, v: +row[c] }));
    // the boxes' small graphics: shares by the regulation's age groups, winter zones (age-standardised), income tenths, the yearly class mix
    out.mini = {
      groups: figure('q2_archetype.csv').map((r) => ({
        glass: +r.glass_single, roof: +r.roof_uninsulated, wall_lo: +r.wall_uninsulated_low, wall: +r.wall_uninsulated_high, any: +r.any_weak_high })),
      zones: ['I1', 'I2', 'I3'].map((z) => ({ zone: z, value: +figure('q3_winter_zone.csv').find((r) => r.zone === `${z} (age-standardised)`).wall_uninsulated_high })),
      deciles: figure('q6_income_deciles.csv').map((r) => +r.old_upgraded_glass),
      years: figure('q9_national.csv')
        .filter((r) => +r.year >= facts.q8q9.q9_segment_start && +r.year <= facts.q8q9.q9_last_full_year)
        .map((r) => ({ year: r.year, good: +r['good A+–B-'], poor: +r['poor E–F'], old: +r.year < facts.q8q9.q9_current_first_year }))
    };
  }
  return out;
}
