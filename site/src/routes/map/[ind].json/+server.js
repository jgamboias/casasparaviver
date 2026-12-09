// Compact per-indicator values for the interactive maps (instead of the 768 KB CSV).
import { json, error } from '@sveltejs/kit';
import { indicators, byCode } from '#lib/indicators.js';
import { mapValues } from '#lib/server/data.js';

export const prerender = true;
export const entries = () => indicators.map((i) => ({ ind: i.code }));

export function GET({ params }) {
  if (!byCode[params.ind]) error(404);
  return json(mapValues(params.ind));
}
