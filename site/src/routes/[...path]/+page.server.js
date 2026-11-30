// The one route behind every public page: resolves the URL through the route table.
import { error } from '@sveltejs/kit';
import { matchPath, allEntries } from '#lib/routes.js';
import { data, thinCount } from '#lib/server/data.js';

export const entries = allEntries;

export function load({ params }) {
  const m = matchPath(params.path);
  if (!m) error(404);
  const { facts } = data();
  const { page, lang } = m;
  const out = { lang, route: { id: page.id, kind: page.kind, chapter: page.chapter ?? null }, facts };
  if (page.kind === 'indicator') out.thin = thinCount(page.indicator);
  return out;
}
