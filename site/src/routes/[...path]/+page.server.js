// The one route behind every public page: resolves the URL through the route table.
import fs from 'node:fs';
import path from 'node:path';
import { error } from '@sveltejs/kit';
import { matchPath, allEntries } from '#lib/routes.js';
import { FILES } from '#lib/indicators.js';
import { data, thinCount } from '#lib/server/data.js';
import { markdown } from '#lib/server/markdown.js';

export const entries = allEntries;

// The method page is the repo's methods.md (English) and methods.pt.md (Portuguese), rendered at build time.
const METHOD = { en: '../methods.md', pt: '../methods.pt.md' };

export function load({ params }) {
  const m = matchPath(params.path);
  if (!m) error(404);
  const { facts } = data();
  const { page, lang } = m;
  const out = { lang, route: { id: page.id, kind: page.kind, chapter: page.chapter ?? null }, facts };
  if (page.kind === 'indicator') out.thin = thinCount(page.indicator);
  if (page.chapter === 'data')
    out.sizes = Object.fromEntries(Object.entries(FILES).map(([k, f]) => [k, fs.statSync(path.resolve('static/data', f)).size]));
  if (page.kind === 'method') out.html = markdown(fs.readFileSync(path.resolve(METHOD[lang]), 'utf8'));
  if (page.kind === 'dictionary') out.readme = 'data/README.md';
  return out;
}
