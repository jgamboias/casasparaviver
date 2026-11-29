// After the build: 404.html for GitHub Pages, and a check that every internal link resolves.
import fs from 'node:fs';
import path from 'node:path';

const out = path.resolve('build');
const base = process.env.BASE_PATH ?? '';
fs.copyFileSync(path.join(out, '404', 'index.html'), path.join(out, '404.html'));

// Every link is a full page load (data-sveltekit-reload), so the client never fetches the
// per-page __data.json files. They are removed so page data isn't published unencrypted.
const htmlFiles = [];
(function walk(d) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p);
    else if (e.name === '__data.json') fs.rmSync(p);
    else if (e.name.endsWith('.html')) htmlFiles.push(p);
  }
})(out);

const broken = [];
for (const f of htmlFiles) {
  const html = fs.readFileSync(f, 'utf8');
  for (const [, url] of html.matchAll(/(?:href|src)="([^"#?]+)[^"]*"/g)) {
    if (/^(https?:|mailto:|data:)/.test(url)) continue;
    if (!url.startsWith('/')) continue;
    if (base && !url.startsWith(base + '/')) { broken.push(`${path.relative(out, f)}: ${url} (missing base path)`); continue; }
    const rel = decodeURI(url.slice(base.length));
    const target = path.join(out, rel);
    const ok = fs.existsSync(target) && (fs.statSync(target).isFile() || fs.existsSync(path.join(target, 'index.html')));
    if (!ok) broken.push(`${path.relative(out, f)}: ${url}`);
  }
}
if (broken.length) {
  console.error('Broken internal links:\n  ' + [...new Set(broken)].join('\n  '));
  process.exit(1);
}
console.log(`postbuild: ${htmlFiles.length} pages, all internal links resolve`);
