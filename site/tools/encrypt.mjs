// Password-protects every page of the build with StatiCrypt (client-side encryption).
// The password comes from STATICRYPT_PASSWORD (a GitHub secret in CI). Without it this
// script fails, so an unprotected build is never deployed by mistake.
// Only the HTML is encrypted; JS, data files and map images stay readable by URL.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';

if (!process.env.STATICRYPT_PASSWORD) {
  console.error('encrypt: STATICRYPT_PASSWORD is not set; refusing to continue.');
  process.exit(1);
}
execFileSync(
  'npx',
  [
    // Output root is the input's parent folder, so "-d ." rewrites build/ in place.
    'staticrypt', 'build', '-r', '-d', '.', '--short', '--remember', '30',
    '--template-title', 'Casas para viver',
    '--template-instructions', 'Site em preparação. Introduza a palavra-passe. · Site in preparation. Enter the password.',
    '--template-placeholder', 'Palavra-passe · Password',
    '--template-button', 'Entrar · Enter',
    '--template-remember', 'Lembrar durante 30 dias · Remember for 30 days',
    '--template-error', 'Palavra-passe errada · Wrong password',
    '--template-color-primary', '#1c1c1a',
    '--template-color-secondary', '#f5f5f0'
  ],
  { stdio: 'inherit' }
);
const n = fs.readFileSync('build/index.html', 'utf8').includes('staticrypt') ? 'ok' : 'FAILED';
if (n !== 'ok') { console.error('encrypt: build/index.html is not encrypted'); process.exit(1); }
console.log('encrypt: pages encrypted');
