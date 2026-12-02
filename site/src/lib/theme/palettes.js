// The identity's colour values («Etiqueta»). tokens.css carries the same values
// as CSS custom properties; this file feeds the static map images, which can't read page CSS.
export const light = {
  paper: '#ffffff', ink: '#111111', ink2: '#5c5c5c', grid: '#dcdad4', axis: '#b8b6b0',
  parish: '#ffffff', district: '#111111', mun: '#8f8d88', nodata: '#ededea', hatch: '#a9a7a2',
  deficit: ['#fff4cc', '#fbd46a', '#f29b37', '#db5a26', '#9f1d20'],
  coverage: ['#d2232a', '#e76a23', '#f4d02e', '#7db843', '#2e9a47'],
  people: ['#f1e9f1', '#cab7cd', '#a288a9', '#765e87', '#4a3a5c'],
  diverging: ['#1f6b62', '#8fbdb4', '#e6e5df', '#bf9fcd', '#6f3f86'],
  neutral: ['#ebebe4', '#c8c8bf', '#9a9a91', '#6a6a62', '#383834']
};
export const dark = {
  paper: '#121212', ink: '#f2f2ef', ink2: '#a8a8a3', grid: '#34342f', axis: '#55554f',
  parish: '#121212', district: '#f2f2ef', mun: '#6c6c66', nodata: '#262624', hatch: '#5a5a55',
  deficit: ['#fff4cc', '#fbd46a', '#f29b37', '#db5a26', '#9f1d20'],
  coverage: ['#d2232a', '#e76a23', '#f4d02e', '#7db843', '#2e9a47'],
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
    `.lab{font:600 9px 'Schibsted Grotesk',system-ui,sans-serif;fill:${c.ink2}}`
  ].join('');
}

// The static image is light only, like the site's default theme (dark is the reader's explicit choice).
export function svgThemeCss(ramp) {
  return rules(light, ramp);
}
