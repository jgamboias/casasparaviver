// Static map image per indicator: shown while the interactive map loads and when JS is off.
// Keeps the Lisboa and Porto insets (site-proposal.md §3), placed in the sea west of the coast.
import { error } from '@sveltejs/kit';
import { indicators, byCode, colour } from '#lib/indicators.js';
import { data, mapValues } from '#lib/server/data.js';
import { prepare, W } from '#lib/viz/geo.js';
import { svgThemeCss } from '#lib/theme/palettes.js';

export const prerender = true;
export const entries = () => indicators.map((i) => ({ ind: i.code }));

export function GET({ params }) {
  const ind = byCode[params.ind];
  if (!ind) error(404);
  const g = prepare(data().topo);
  const { p } = mapValues(ind.code);
  const { H } = g;

  const paths = g.parishes
    .map(({ code, d }) => {
      const [v, , show, , , na] = p[code];
      return show ? `<path class="b${colour(ind, v)}" d="${d}"/>` : na ? `<path class="nap" d="${d}"/>` : `<path class="t" d="${d}"/>`;
    })
    .join('');

  // Insets: square boxes in the sea, left of the coast, north of the Madeira box.
  const size = 100;
  const insets = [
    { name: 'Porto', b: g.places.porto, x: 6, y: 8 },
    { name: 'Lisboa', b: g.places.lisboa, x: 6, y: 8 + size + 30 }
  ];
  const insetSvg = insets
    .map(({ name, b, x, y }) => {
      const [[x0, y0], [x1, y1]] = b;
      const s = Math.max(x1 - x0, y1 - y0) * 1.1;
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      return `<text class="lab" x="${x}" y="${y + 9}">${name}</text>` +
        `<svg x="${x}" y="${y + 14}" width="${size}" height="${size}" viewBox="${cx - s / 2} ${cy - s / 2} ${s} ${s}"><use href="#m"/></svg>` +
        `<rect class="frame" x="${x}" y="${y + 14}" width="${size}" height="${size}"/>`;
    })
    .join('');
  const [[bx0, by0], [bx1, by1]] = g.madeiraBox;

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">
<style>${svgThemeCss(ind.ramp)}</style>
<defs><pattern id="h" patternUnits="userSpaceOnUse" width="4" height="4" patternTransform="rotate(45)"><rect width="4" height="4" class="nd"/><line x1="0" y1="0" x2="0" y2="4" class="hl"/></pattern><pattern id="d" patternUnits="userSpaceOnUse" width="4" height="4"><rect width="4" height="4" class="na"/><circle cx="2" cy="2" r=".7" class="dot"/></pattern>
<g id="m"><g class="parishes">${paths}</g><path class="dist" d="${g.districtMesh}"/></g></defs>
<use href="#m"/>
<rect class="frame${ind.madeira ? ' dash' : ''}" x="${bx0}" y="${by0}" width="${bx1 - bx0}" height="${by1 - by0}"/>
<text class="lab" x="${bx0 + 4}" y="${by0 + 11}">Madeira</text>
${insetSvg}
</svg>`;
  return new Response(svg, { headers: { 'content-type': 'image/svg+xml' } });
}
