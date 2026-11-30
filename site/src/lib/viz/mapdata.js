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

// Readable names for downloads (the files keep their contract names on the server).
const DOWNLOAD = {
  q1q2: { pt: 'freguesias_isolamento_2026-02', en: 'parishes_insulation_2026-02' },
  q3q5: { pt: 'freguesias_clima_2026-02', en: 'parishes_climate_2026-02' },
  q6q7: { pt: 'freguesias_pessoas_2021', en: 'parishes_people_2021' },
  q8: { pt: 'freguesias_cobertura_2026-02', en: 'parishes_coverage_2026-02' }
};
export const downloadName = (file, lang) => `casas-para-viver_${DOWNLOAD[file][lang]}.csv`;
