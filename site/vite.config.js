import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

// SvelteKit 3 takes its config here (svelte.config.js is no longer read).
// BASE_PATH=/casasparaviver rehearses the GitHub Pages sub-path.
export default defineConfig({
  plugins: [
    sveltekit({
      adapter: adapter({ pages: 'build', assets: 'build', strict: true }),
      paths: { base: process.env.BASE_PATH ?? '', relative: false },
      prerender: { entries: ['*', '/sitemap.xml', '/robots.txt'], handleHttpError: 'fail', handleMissingId: 'fail' }
    })
  ]
});
