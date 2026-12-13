// THE ROUTE TABLE. One row per page: its id, its Portuguese and English slugs.
// Every internal link is built from here; a slug is never typed in a component.
// Only pages that exist are listed (nothing that isn't ready); `soon` pages show only a coming-soon notice.
import { resolve } from '$app/paths';

export const LANGS = ['pt', 'en'];

export const pages = [
  { id: 'home', kind: 'home', pt: '', en: '' },
  { id: 'indicadores', kind: 'indicators', num: 1, pt: 'as-casas', en: 'the-homes' },
  // An element's own page: `prefix` is its message prefix, `options` the indicators its map offers; `parent` is the
  // chapter a sub-page belongs to (breadcrumb, highlighted chapter in the header).
  { id: 'paredes', kind: 'indicator', prefix: 'walls', options: ['wall_uninsulated_high'], parent: 'indicadores', pt: 'as-casas/paredes', en: 'the-homes/walls' },
  { id: 'vidro-simples', kind: 'indicator', prefix: 'glass', options: ['glass_single'], parent: 'indicadores', pt: 'as-casas/vidro-simples', en: 'the-homes/single-glazing' },
  { id: 'coberturas', kind: 'indicator', prefix: 'roof', options: ['roof_uninsulated'], parent: 'indicadores', pt: 'as-casas/coberturas', en: 'the-homes/roofs' },
  { id: 'classes', kind: 'indicator', prefix: 'classes', options: ['classes_poor'], parent: 'indicadores', pt: 'as-casas/classes-energeticas', en: 'the-homes/energy-classes' },
  { id: 'o-clima', kind: 'chapter', chapter: 'climate', soon: true, num: 2, pt: 'o-clima', en: 'the-climate' },
  { id: 'as-pessoas', kind: 'chapter', chapter: 'people', num: 3, pt: 'as-pessoas', en: 'the-people' },
  { id: 'rendimentos', kind: 'chapter', chapter: 'income', num: 4, pt: 'rendimentos', en: 'income' },
  { id: 'arrendamento', kind: 'chapter', chapter: 'rent', parent: 'rendimentos', pt: 'rendimentos/arrendamento', en: 'income/renting' },
  { id: 'a-mudanca', kind: 'chapter', chapter: 'change', soon: true, num: 5, pt: 'a-mudanca', en: 'the-change' },
  { id: 'dados', kind: 'chapter', chapter: 'data', num: 6, pt: 'dados', en: 'data' },
  { id: 'metodo', kind: 'method', pt: 'metodo', en: 'method' },
  { id: 'dicionario', kind: 'dictionary', parent: 'dados', pt: 'dados/dicionario', en: 'data/dictionary' },
  { id: 'glossario', kind: 'glossary', pt: 'glossario', en: 'glossary' },
  { id: 'sobre', kind: 'about', pt: 'sobre', en: 'about' }
];

/** Message prefix of each page (its kicker, title and standfirst keys). */
export const prefixOf = (page) =>
  page.prefix ??
  ({ home: 'home', indicators: 'indicators', method: 'method', dictionary: 'dict', glossary: 'gloss', about: 'about' })[page.kind] ??
  page.chapter;

const byId = Object.fromEntries(pages.map((p) => [p.id, p]));

/** Path without base, with trailing slash: 'en/the-homes/single-glazing/'. */
export function pathOf(id, lang) {
  const page = byId[id];
  if (!page) throw new Error(`Unknown page id "${id}"`);
  const slug = page[lang];
  const parts = [lang === 'en' ? 'en' : '', slug].filter(Boolean).join('/');
  return parts ? parts + '/' : '';
}

/** Full href with the base path applied. */
export function href(id, lang, hash = '') {
  return resolve('/' + pathOf(id, lang)) + hash;
}

export function langOfPath(pathname) {
  return /^\/?en(\/|$)/.test(pathname) ? 'en' : 'pt';
}

/** '[...path]' param → { page, lang } or null. */
export function matchPath(rest) {
  const clean = (rest ?? '').replace(/^\/|\/$/g, '');
  const lang = langOfPath(clean);
  const slug = lang === 'en' ? clean.replace(/^en\/?/, '') : clean;
  const page = pages.find((p) => p[lang] === slug);
  return page ? { page, lang } : null;
}

/** Prerender entries for the catch-all route: every page in both languages. */
export function allEntries() {
  return pages.flatMap((p) => LANGS.map((l) => ({ path: pathOf(p.id, l).replace(/\/$/, '') })));
}
