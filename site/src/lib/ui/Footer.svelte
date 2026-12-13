<script>
  import { href } from '#lib/routes.js';
  import { t, date } from '#lib/i18n/index.js';
  import LangSwitch from './LangSwitch.svelte';
  import ThemeToggle from './ThemeToggle.svelte';
  import AtlasMenu from './AtlasMenu.svelte';
  import Logo from './Logo.svelte';
  import { EMAIL } from '#lib/about.js';
  import { page } from '$app/state';
  let { lang, route, manifest } = $props();
  const release = $derived(date(lang, manifest.sce_release, { day: false }));
  const built = $derived(date(lang, manifest.built));
  // the two ADENE sources: the certificates file (release month) and the monthly statistics of the energy classes (last month)
  const classesTo = $derived(page.data.facts?.classes?.to ? date(lang, `${page.data.facts.classes.to}-15`, { day: false }) : '');
</script>

<footer class="site-footer">
  <div class="wide grid">
    <div class="about">
      <a class="home" href={href('home', lang)}><Logo name={t(lang, 'site.name')} inverse small /></a>
      <p class="data">{t(lang, 'site.tagline')}</p>
      <p class="data">{t(lang, 'footer.data', { release, built, classes_to: classesTo })}</p>
      <p class="data links">
        <a href={href('dados', lang, '#downloads')}>{t(lang, 'footer.datalink')}</a> ·
        <a href={href('sobre', lang)}>{t(lang, 'about.kicker')}</a> ·
        <a href={href('sobre', lang, '#cite')}>{t(lang, 'about.cite.h')}</a> ·
        <a href={href('sobre', lang, '#licence')}>{t(lang, 'about.licence.h')}</a>{#if EMAIL} ·
        <a href="mailto:{EMAIL}">{EMAIL}</a>{/if}
      </p>
      <p class="data">{t(lang, 'footer.licence')}</p>
      <div class="tools"><LangSwitch {lang} {route} /><ThemeToggle {lang} /></div>
    </div>
    <nav aria-label={t(lang, 'nav.index')} class:short={route?.id === 'home'}><AtlasMenu {lang} current={route?.id} chapters={route?.id !== 'home'} /></nav>
  </div>
</footer>

<style>
  .site-footer {
    background: var(--band); color: var(--band-ink); margin-top: var(--space-9); padding-block: var(--space-7) var(--space-8);
    font: 400 0.875rem/1.6 var(--sans);
    --ink: var(--band-ink); --ink-2: var(--band-ink-2); --grid: var(--band-rule); --paper: var(--band);
  }
  .grid { display: grid; gap: var(--space-6); }
  @media (min-width: 760px) { .grid { grid-template-columns: 5fr 7fr; } }
  .home { display: inline-flex; text-decoration: none; margin-bottom: var(--space-3); }
  .data { color: var(--band-ink-2); margin: var(--space-1) 0; }
  .links a { color: var(--band-ink); }
  .tools { display: flex; align-items: center; gap: var(--space-3); margin-top: var(--space-3); color: var(--band-ink); }
  nav :global(.atlas), nav :global(.extra) { font-weight: 500; }
  @media (min-width: 640px) {
    nav { display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-5); align-items: start; }
    nav :global(.extra) { border-top: 0 !important; margin-top: 0 !important; padding-top: 0 !important; }
    /* homepage: only the five links are left, so their column sits at the right edge */
    nav.short { display: block; justify-self: end; }
  }
</style>
