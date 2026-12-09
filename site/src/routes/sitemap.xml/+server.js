// sitemap.xml: every finished page in both languages, each with its other-language alternate.
// "Coming soon" pages are left out until they have content.
import { pages, pathOf, LANGS } from '#lib/routes.js';
import { URL as SITE } from '#lib/about.js';

export const prerender = true;

const hreflang = (l) => (l === 'pt' ? 'pt-PT' : 'en');

export function GET() {
  const urls = pages
    .filter((p) => !p.soon)
    .flatMap((p) =>
      LANGS.map((lang) => {
        const alts = LANGS.map((l) => `    <xhtml:link rel="alternate" hreflang="${hreflang(l)}" href="${SITE + pathOf(p.id, l)}"/>`);
        alts.push(`    <xhtml:link rel="alternate" hreflang="x-default" href="${SITE + pathOf(p.id, 'pt')}"/>`);
        return `  <url>\n    <loc>${SITE + pathOf(p.id, lang)}</loc>\n${alts.join('\n')}\n  </url>`;
      })
    );
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
${urls.join('\n')}
</urlset>
`;
  return new Response(xml, { headers: { 'content-type': 'application/xml' } });
}
