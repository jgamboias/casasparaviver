// The provisional identity's colour values (viz-plan.md). tokens.css carries the same values
// as CSS custom properties; this file feeds the static map images, which can't read page CSS.
export const light = {
  paper: '#f5f5f0', ink: '#1c1c1a', ink2: '#5f5f58', grid: '#e3e3dc', axis: '#c4c4bc',
  parish: '#ffffff', district: '#8f8f88', mun: '#b4b4ad', nodata: '#e2e2dc', hatch: '#b9b9b2',
  winter: ['#d8ebfb', '#a2bfda', '#7094ba', '#406b9b', '#10427b'],
  summer: ['#ffe7cc', '#eebc92', '#db9061', '#c66335', '#af2f09'],
  people: ['#f1e9f1', '#d6c2d9', '#b096b8', '#7f6690', '#4a3a5c']
};
export const dark = {
  paper: '#171816', ink: '#ecece6', ink2: '#a3a39b', grid: '#2c2d2a', axis: '#4a4b47',
  parish: '#171816', district: '#6c6d67', mun: '#4f504b', nodata: '#2a2b28', hatch: '#4d4e4a',
  winter: ['#163045', '#2d5471', '#457b9f', '#5ea4cf', '#7bcfff'],
  summer: ['#53230a', '#7f431b', '#ac672c', '#da8e3d', '#ffbb69'],
  people: ['#2b2230', '#47394f', '#6a5877', '#9479a0', '#c4abcf']
};

function rules(c, ramp) {
  return [
    ...c[ramp].map((v, i) => `.b${i}{fill:${v}}`),
    `.t{fill:url(#h)}.na{fill:${c.paper}}.nd{fill:${c.nodata}}.hl{stroke:${c.hatch};stroke-width:1}`,
    `.parishes path{stroke:${c.parish};stroke-width:.3}`,
    `.dist{fill:none;stroke:${c.district};stroke-width:.7}`,
    `.frame{fill:none;stroke:${c.axis};stroke-width:.75}`,
    `.lab{font:500 9px Inter,system-ui,sans-serif;fill:${c.ink2}}`
  ].join('');
}

export function svgThemeCss(ramp) {
  return rules(light, ramp) + `@media (prefers-color-scheme:dark){${rules(dark, ramp)}}`;
}
