<script>
  import { href } from '#lib/routes.js';
  import { t, date } from '#lib/i18n/index.js';
  import LangSwitch from './LangSwitch.svelte';
  import ThemeToggle from './ThemeToggle.svelte';
  import AtlasMenu from './AtlasMenu.svelte';
  let { lang, route, manifest } = $props();
  const release = $derived(date(lang, manifest.sce_release, { day: false }));
  const built = $derived(date(lang, manifest.built));
</script>

<footer class="site-footer">
  <div class="wide grid">
    <div>
      <a class="name" href={href('home', lang)}>{t(lang, 'site.name')}</a>
      <p class="data">{t(lang, 'footer.data', { release, built })}</p>
      <p class="data">
        <a href={href('dados', lang, '#downloads')}>{t(lang, 'footer.datalink')}</a> ·
        <a href={href('sobre', lang)}>{t(lang, 'about.kicker')}</a> ·
        <a href={href('sobre', lang, '#cite')}>{t(lang, 'about.cite.h')}</a> ·
        <a href={href('sobre', lang, '#licence')}>{t(lang, 'about.licence.h')}</a>
      </p>
      <p class="data">{t(lang, 'footer.licence')}</p>
      <div class="tools"><LangSwitch {lang} {route} /><ThemeToggle {lang} /></div>
    </div>
    <nav aria-label={t(lang, 'nav.atlas')}><AtlasMenu {lang} current={route?.id} /></nav>
  </div>
</footer>

<style>
  .site-footer { border-top: 1px solid var(--grid); margin-top: var(--space-9); padding-block: var(--space-6) var(--space-7); font-size: 0.875rem; }
  .grid { display: grid; gap: var(--space-5); }
  @media (min-width: 640px) { .grid { grid-template-columns: 1fr 1fr; } }
  .name { font: 600 1rem var(--serif); text-decoration: none; }
  .data { color: var(--ink-2); margin: var(--space-2) 0; }
  .tools { display: flex; align-items: center; gap: var(--space-2); }
</style>
