// robots.txt: everything may be crawled; points to the sitemap.
import { URL as SITE } from '#lib/about.js';

export const prerender = true;

export function GET() {
  return new Response(`User-agent: *\nAllow: /\n\nSitemap: ${SITE}sitemap.xml\n`, { headers: { 'content-type': 'text/plain' } });
}
