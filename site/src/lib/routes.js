// THE ROUTE TABLE. One row per page: its id, its Portuguese and English slugs.
// Every internal link is built from here; a slug is never typed in a component.
// Only pages that exist are listed (site-proposal.md §1: nothing that isn't ready).
import { resolve } from '$app/paths';

export const LANGS = ['pt', 'en'];

export const pages = [
  { id: 'home', kind: 'home', pt: '', en: '' },
  { id: 'indicadores', kind: 'indicators', num: 1, pt: 'indicadores', en: 'indicators' },
  {
    id: 'vidro-simples',
    kind: 'indicator',
    indicator: 'glass_single',
    pt: 'indicadores/vidro-simples',
    en: 'indicators/single-glazing'
  },
  { id: 'o-clima', kind: 'chapter', chapter: 'climate', num: 2, pt: 'o-clima', en: 'the-climate' },
  { id: 'as-pessoas', kind: 'chapter', chapter: 'people', num: 3, pt: 'as-pessoas', en: 'the-people' },
  { id: 'dados', kind: 'chapter', chapter: 'data', num: 4, pt: 'dados', en: 'data' },
  { id: 'metodo', kind: 'method', pt: 'metodo', en: 'method' },
  { id: 'dicionario', kind: 'dictionary', pt: 'dados/dicionario', en: 'data/dictionary' },
  { id: 'sobre', kind: 'about', pt: 'sobre', en: 'about' }
];

/** Message prefix of each page (its kicker, title and standfirst keys). */
export const prefixOf = (page) =>
  ({ home: 'home', indicators: 'indicators', indicator: 'glass', method: 'method', dictionary: 'dict', about: 'about' })[page.kind] ??
  page.chapter;

/** Reading order for the previous/next links at the foot of each page. */
export const ORDER = ['indicadores', 'vidro-simples', 'o-clima', 'as-pessoas', 'dados', 'metodo'];
export function neighbours(id) {
  const i = ORDER.indexOf(id);
  return i < 0 ? [null, null] : [ORDER[i - 1] ?? null, ORDER[i + 1] ?? null];
}

const byId = Object.fromEntries(pages.map((p) => [p.id, p]));

/** Path without base, with trailing slash: 'en/indicators/single-glazing/'. */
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
