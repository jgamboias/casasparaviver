import { data } from '#lib/server/data.js';
import { prepare } from '#lib/viz/geo.js';

export function load() {
  const { manifest, version, topo } = data();
  return {
    manifest: { built: manifest.built, sce_release: manifest.sce_release },
    version,
    mapH: prepare(topo).H // lets the static map image reserve its exact aspect ratio
  };
}
