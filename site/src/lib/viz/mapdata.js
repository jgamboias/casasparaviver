// Browser-side loaders. Each file is fetched once and kept across page navigations.
import { asset, resolve } from '$app/paths';
import { prepare } from './geo.js';
import { FILES } from '#lib/indicators.js';

let topo;
const values = new Map();

export function loadGeo(version) {
  topo ??= fetch(asset('data/parishes.topo.json') + '?v=' + version)
    .then((r) => r.json())
    .then(prepare);
  return topo;
}

export function loadValues(code, version) {
  if (!values.has(code)) {
    values.set(code, fetch(resolve(`/map/${code}.json`) + '?v=' + version).then((r) => r.json()));
  }
  return values.get(code);
}

export const staticMap = (code, version) => resolve(`/map/${code}.svg`) + '?v=' + version;
export const csvUrl = (version, file = 'q1q2') => asset(`data/${FILES[file]}`) + '?v=' + version;
