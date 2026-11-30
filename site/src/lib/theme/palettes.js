// The provisional identity's colour values (viz-plan.md). tokens.css carries the same values
// as CSS custom properties; this file feeds the static map images, which can't read page CSS.
export const light = {
  paper: '#f5f5f0', ink: '#1c1c1a', ink2: '#5f5f58', grid: '#e3e3dc', axis: '#c4c4bc',
  parish: '#ffffff', district: '#8f8f88', mun: '#b4b4ad', nodata: '#e2e2dc', hatch: '#b9b9b2',
  winter: ['#d8ebfb', '#a2bfda', '#7094ba', '#406b9b', '#10427b'],
  summer: ['#ffe7cc', '#eebc92', '#db9061', '#c66335', '#af2f09'],
  people: ['#f1e9f1', '#cab7cd', '#a288a9', '#765e87', '#4a3a5c'],
  diverging: ['#1f6b62', '#8fbdb4', '#e6e5df', '#bf9fcd', '#6f3f86'],
  neutral: ['#ebebe4', '#c8c8bf', '#9a9a91', '#6a6a62', '#383834']
};
export const dark = {
  paper: '#171816', ink: '#ecece6', ink2: '#a3a39b', grid: '#2c2d2a', axis: '#4a4b47',
  parish: '#171816', district: '#6c6d67', mun: '#4f504b', nodata: '#2a2b28', hatch: '#4d4e4a',
  winter: ['#163045', '#2d5471', '#457b9f', '#5ea4cf', '#7bcfff'],
  summer: ['#53230a', '#7f431b', '#ac672c', '#da8e3d', '#ffbb69'],
  people: ['#2b2230', '#4e4056', '#736180', '#9e83aa', '#c4abcf'],
  diverging: ['#6fc2b4', '#2f6a61', '#3a3b37', '#6a4f7c', '#c39ad6'],
  neutral: ['#262724', '#3e3f3b', '#62635d', '#93948d', '#d0d1c9']
};

function rules(c, ramp) {
  return [
    ...c[ramp].map((v, i) => `.b${i}{fill:${v}}`),
    `.t{fill:url(#h)}.na{fill:${c.paper}}.nap{fill:${c.paper}}.nd{fill:${c.nodata}}.hl{stroke:${c.hatch};stroke-width:1}`,
    `.parishes path{stroke:${c.parish};stroke-width:.3}`,
    `.dist{fill:none;stroke:${c.district};stroke-width:.7}`,
    `.frame{fill:none;stroke:${c.axis};stroke-width:.75}.frame.dash{stroke:${c.ink2};stroke-dasharray:4 3}`,
    `.lab{font:500 9px Inter,system-ui,sans-serif;fill:${c.ink2}}`
  ].join('');
}

// The static image is light only, like the site's default theme (dark is the reader's explicit choice).
export function svgThemeCss(ramp) {
  return rules(light, ramp);
}
