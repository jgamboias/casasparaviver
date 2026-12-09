// Browser-side loaders. Each file is fetched once and kept across page navigations.
import { asset, resolve } from '$app/paths';
import { prepare } from './geo.js';
import { FILES, MUN_FILES } from '#lib/indicators.js';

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
// The downloadable files: the parish files, and the município files of the trend map (q9) and the energy classes.
export const DOWNLOADS = { ...FILES, q9: MUN_FILES.q9, classes: MUN_FILES.classes, health: MUN_FILES.health };
export const csvUrl = (version, file = 'q1q2') => asset(`data/${DOWNLOADS[file]}`) + '?v=' + version;

// Readable names for downloads (the files keep their contract names on the server).
const DOWNLOAD = {
  q1q2: { pt: 'freguesias_isolamento_2026-02', en: 'parishes_insulation_2026-02' },
  q3q5: { pt: 'freguesias_clima_2026-02', en: 'parishes_climate_2026-02' },
  q6q7: { pt: 'freguesias_pessoas_2021', en: 'parishes_people_2021' },
  q8: { pt: 'freguesias_certificados-por-casa_2026-02', en: 'parishes_certificates-per-home_2026-02' },
  q9: { pt: 'municipios_tendencia-das-classes_2014-2025', en: 'municipalities_class-trend_2014-2025' },
  classes: { pt: 'municipios_classes-energeticas_2021-2026', en: 'municipalities_energy-classes_2021-2026' },
  health: { pt: 'municipios_obitos-inverno-calor_2021-2026', en: 'municipalities_winter-heat-deaths_2021-2026' }
};
export const downloadName = (file, lang) => `casas-para-viver_${DOWNLOAD[file][lang]}.csv`;
