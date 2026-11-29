import { asset } from '$app/paths';

const faces = [
  ['Inter', 400, 'Inter-Regular'],
  ['Inter', 500, 'Inter-Medium'],
  ['Inter', 600, 'Inter-SemiBold'],
  ['Source Serif 4', 600, 'SourceSerif4-Semibold']
];
export const preload = ['Inter-Regular', 'SourceSerif4-Semibold'].map((f) => asset(`fonts/${f}.woff2`));
export const fontFaceCss = faces
  .map(
    ([family, weight, file]) =>
      `@font-face{font-family:'${family}';font-weight:${weight};font-display:swap;src:url(${asset(`fonts/${file}.woff2`)}) format('woff2')}`
  )
  .join('');
