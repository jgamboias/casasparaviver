// Map geometry shared by the interactive maps (browser) and the static images (build).
// Input: the contract's pre-projected EPSG:3763 TopoJSON. The file keeps true coordinates;
// Madeira is moved into a framed box off the Algarve here, at display time.
import { feature, mesh, merge } from 'topojson-client';
import { geoIdentity, geoPath } from 'd3-geo';

export const W = 600; // viewBox width; height follows the extent
const PAD = 6;
const MADEIRA_X = -500000; // every point west of this is Madeira
const MAINLAND_BOTTOM = -300349; // Algarve coast
const BOX_RIGHT = -140000; // Madeira box sits off Cabo de São Vicente
const BOX_PAD = 7000; // metres between islands and frame

const isMadeira = (code) => code.startsWith('31') || code.startsWith('32');

export const CITIES = { '1106': 'Lisboa', '1312': 'Porto', '0603': 'Coimbra', '0805': 'Faro', '3103': 'Funchal' };
export const CAPITALS = {
  '0105': 'Aveiro', '0205': 'Beja', '0303': 'Braga', '0402': 'Bragança', '0502': 'Castelo Branco',
  '0603': 'Coimbra', '0705': 'Évora', '0805': 'Faro', '0907': 'Guarda', '1009': 'Leiria', '1106': 'Lisboa',
  '1214': 'Portalegre', '1312': 'Porto', '1416': 'Santarém', '1512': 'Setúbal', '1609': 'Viana do Castelo',
  '1714': 'Vila Real', '1823': 'Viseu', '3103': 'Funchal'
};
const PORTO_AREA = ['1312', '1317', '1308', '1306'];

function mapCoords(geom, fn) {
  const ring = (r) => r.map(fn);
  if (geom.type === 'Polygon') return { ...geom, coordinates: geom.coordinates.map(ring) };
  if (geom.type === 'MultiPolygon') return { ...geom, coordinates: geom.coordinates.map((p) => p.map(ring)) };
  if (geom.type === 'MultiLineString') return { ...geom, coordinates: geom.coordinates.map(ring) };
  return geom;
}

function bbox(geoms) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  const visit = (c) => {
    if (typeof c[0] === 'number') {
      if (c[0] < x0) x0 = c[0];
      if (c[0] > x1) x1 = c[0];
      if (c[1] < y0) y0 = c[1];
      if (c[1] > y1) y1 = c[1];
    } else c.forEach(visit);
  };
  geoms.forEach((g) => visit(g.coordinates));
  return [x0, y0, x1, y1];
}

/** Drops the Selvagens (uninhabited, far south) from Madeira multipolygons. */
function dropSelvagens(features) {
  const mad = features.filter((f) => isMadeira(f.properties.code));
  const top = bbox(mad.map((f) => f.geometry))[3];
  const cutoff = top - 150000;
  for (const f of mad) {
    if (f.geometry.type !== 'MultiPolygon') continue;
    const keep = f.geometry.coordinates.filter((poly) => Math.max(...poly[0].map((p) => p[1])) > cutoff);
    f.geometry = keep.length === 1 ? { type: 'Polygon', coordinates: keep[0] } : { ...f.geometry, coordinates: keep };
  }
}

const cache = new WeakMap();

export function prepare(topo) {
  if (cache.has(topo)) return cache.get(topo);
  const obj = topo.objects.parishes;
  const features = feature(topo, obj).features;
  dropSelvagens(features);

  // Madeira offset: box right edge at BOX_RIGHT, bottom aligned with the Algarve.
  const [mx0, my0, mx1] = bbox(features.filter((f) => isMadeira(f.properties.code)).map((f) => f.geometry));
  const dx = BOX_RIGHT - BOX_PAD - mx1;
  const dy = MAINLAND_BOTTOM + BOX_PAD - my0;
  const shift = (p) => (p[0] < MADEIRA_X ? [p[0] + dx, p[1] + dy] : p);
  for (const f of features) if (isMadeira(f.properties.code)) f.geometry = mapCoords(f.geometry, shift);

  const district = mapCoords(mesh(topo, obj, (a, b) => a.properties.dist !== b.properties.dist), shift);
  const mun = mapCoords(
    mesh(topo, obj, (a, b) => a.properties.code.slice(0, 4) !== b.properties.code.slice(0, 4)),
    shift
  );

  const box = bbox(features.filter((f) => isMadeira(f.properties.code)).map((f) => f.geometry));
  const boxM = [box[0] - BOX_PAD, box[1] - BOX_PAD, box[2] + BOX_PAD, box[3] + BOX_PAD];

  const all = bbox(features.map((f) => f.geometry));
  const ext = [Math.min(all[0], boxM[0]), Math.min(all[1], boxM[1]), all[2], all[3]];
  const H = Math.round((W * (ext[3] - ext[1])) / (ext[2] - ext[0]));
  const outline = {
    type: 'Polygon',
    coordinates: [[[ext[0], ext[1]], [ext[2], ext[1]], [ext[2], ext[3]], [ext[0], ext[3]], [ext[0], ext[1]]]]
  };
  const projection = geoIdentity().reflectY(true).fitExtent([[PAD, PAD], [W - PAD, H - PAD]], outline);
  const path = geoPath(projection).digits(1);
  const px = (x0, y0, x1, y1) => {
    const [a, b] = projection([x0, y1]);
    const [c, d] = projection([x1, y0]);
    return [[a, b], [c, d]];
  };

  const parishes = features.map((f) => ({
    code: f.properties.code,
    name: f.properties.name,
    mun: f.properties.mun,
    dist: f.properties.dist,
    d: path(f.geometry),
    c: path.centroid(f.geometry) // centre, for proportional circles
  }));

  const munBounds = (codes) => {
    const b = bbox(features.filter((f) => codes.includes(f.properties.code.slice(0, 4))).map((f) => f.geometry));
    return px(...b);
  };
  const center = ([[a, b], [c, d]]) => [(a + c) / 2, (b + d) / 2];

  const result = {
    W,
    H,
    parishes,
    districtMesh: path(district),
    munMesh: path(mun),
    madeiraBox: px(...boxM),
    metresPerUnit: 1 / projection.scale(),
    places: {
      portugal: null,
      lisboa: munBounds(['1106']),
      porto: munBounds(PORTO_AREA),
      madeira: px(...boxM)
    },
    cities: Object.entries(CITIES).map(([c, name]) => ({ name, at: center(munBounds([c])) })),
    capitals: Object.entries(CAPITALS).map(([c, name]) => ({ name, at: center(munBounds([c])) })),
    // every município, for labels when zoomed in
    municipalities: [...new Map(parishes.map((p) => [p.code.slice(0, 4), p.mun]))].map(([c, name]) => ({ name, at: center(munBounds([c])) })),
    /** A município's outline (drawn when a município-level map selects it). */
    munOutline(c4) {
      outlines[c4] ??= path(mapCoords(merge(topo, obj.geometries.filter((g) => g.properties.code.startsWith(c4))), shift));
      return outlines[c4];
    }
  };
  const outlines = {};
  cache.set(topo, result);
  return result;
}

/** d3-zoom transform parameters that frame a bounds box. */
export function frame([[x0, y0], [x1, y1]], H, fill = 0.85) {
  const k = Math.max(1, Math.min(32, fill / Math.max((x1 - x0) / W, (y1 - y0) / H)));
  return { k, x: W / 2 - k * ((x0 + x1) / 2), y: H / 2 - k * ((y0 + y1) / 2) };
}
