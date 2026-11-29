import { langOfPath } from '#lib/routes.js';
import { resolve as resolvePath } from '$app/paths';

/** Sets <html lang> for each prerendered page. */
export async function handle({ event, resolve }) {
  const base = resolvePath('/').slice(0, -1);
  const lang = langOfPath(event.url.pathname.slice(base.length));
  return resolve(event, {
    transformPageChunk: ({ html }) => html.replace('%lang%', lang === 'en' ? 'en' : 'pt-PT')
  });
}
