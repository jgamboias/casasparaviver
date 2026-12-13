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
    route: { id: page.id, kind: page.kind, chapter: page.chapter ?? null, parent: page.parent ?? null, soon: page.soon ?? false, prefix: page.prefix ?? null, options: page.options ?? null }
  };
  if (page.chapter === 'data')
    out.sizes = Object.fromEntries(
      Object.entries({ ...FILES, q9: MUN_FILES.q9, classes: MUN_FILES.classes, health: MUN_FILES.health }).map(([k, f]) => [k, fs.statSync(path.resolve('static/data', f)).size])
    );
  // {built} in the method text: the atlas version date, from the manifest, so it never goes stale ("10 de dezembro de 2026")
  if (page.kind === 'method') {
    const built = new Intl.DateTimeFormat(lang === 'pt' ? 'pt-PT' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' })
      .format(new Date(data().manifest.built));
    out.html = markdown(fs.readFileSync(path.resolve(METHOD[lang]), 'utf8').replaceAll('{built}', built));
  }
  // Small charts read their published figure tables at build time.
  if (page.id === 'vidro-simples') out.chart = figure('q2_period.csv');
  // The homes page: weak elements by age group, houses (whole buildings) against flats (units under horizontal property)
  if (page.id === 'indicadores') {
    out.types = figure('q2_type_period.csv');
  }
  // The people chapter: who lives in the worst fifth of parishes; people unable to keep the home warm (Portugal, EU27)
  if (page.chapter === 'people') out.people = { rep: figure('q7_representation.csv'), cold: figure('q7_eurostat_cold.csv') };
  // The income chapter: income tenths
  // and, by município, income (2021) against the share of certificates in E or F (the classes exist by município only)
  if (page.chapter === 'income') {
    const { mun } = data();
    const classes = [...mun.classes.values()].flatMap((r) => {
      const q = mun.q6q7.get(r.mun_code);
      return q && q.income_2021 !== '' ? [{ code: r.mun_code, name: r.name, income: +q.income_2021, poor: +r.poor, n: +r.certificates, region: q.nuts3.slice(0, 2) }] : [];
    });
    out.income = { tenths: figure('q6_tenths_people.csv'), classes };
  }
  // The renting sub-page: weak elements by fifth of homes ranked on the rented share, and rents against the E/F share
  if (page.chapter === 'rent')
    out.rent = {
      rented: figure('q6_rented_fifths.csv'),
      market: figure('q6_market.csv').filter((r) => r.poor !== '')   // rents and sale prices; each view keeps its own rows
    };
  // The climate chapter: excess winter deaths, by winter and by NUTS III region
  if (page.chapter === 'climate')
    out.deaths = { winters: figure('q7_ewm_winters.csv'), regions: figure('q7_health_nuts3.csv') };
  // Home: the energy-class mix of certificates for existing homes since the current rules (July 2021), the same
  // period as the energy-classes page (facts_classes.json), as label arrows.
  if (page.kind === 'home') {
    const C = facts.classes;
    out.classes = [['A+', 'Ap'], ['A', 'A'], ['B', 'B'], ['B-', 'Bm'], ['C', 'C'], ['D', 'D'], ['E', 'E'], ['F', 'F']]
      .map(([c, k]) => ({ c, v: C[`n_${k}`] / C.certificates }));
    // the boxes' small graphics: shares by the regulation's age groups
    out.mini = {
      // double or triple glazing in pre-1961 certificates, by tenth of residents ranked on parish income
      tenths: figure('q6_tenths_people.csv').map((r) => +r.old_upgraded_glass),
      groups: figure('q2_archetype.csv').map((r) => ({
        glass: +r.glass_single, roof: +r.roof_uninsulated, wall_lo: +r.wall_uninsulated_low, wall: +r.wall_uninsulated_high, any: +r.any_weak_high }))
    };
  }
  return out;
}
