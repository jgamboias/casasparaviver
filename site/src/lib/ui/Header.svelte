<script>
  // Wordmark, the chapters in a row (unfinished ones marked "coming soon", not linked) (wide screens) or in a menu (narrow ones), then glossary, method,
  // language and theme. A heavy rule closes the bar.
  import { href, pages, prefixOf } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  import LangSwitch from './LangSwitch.svelte';
  import ThemeToggle from './ThemeToggle.svelte';
  import AtlasMenu from './AtlasMenu.svelte';
  import Logo from './Logo.svelte';
  let { lang, route } = $props();
  let menu = $state();
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  // the chapter a page belongs to (element pages sit under "As casas", the dictionary under "Dados")
  const section = $derived(route?.parent ?? route?.id);
  const cur = (id) => (route?.id === id ? 'page' : section === id ? 'true' : undefined);

  function onkeydown(e) {
    if (e.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary')?.focus(); }
  }
  function onclick(e) {
    if (menu?.open && !menu.contains(e.target)) menu.open = false;
  }
</script>

<svelte:window {onkeydown} {onclick} />

<header class="site-header">
  <div class="bar wide">
    <a class="home" href={href('home', lang)} aria-label="{t(lang, 'site.name')} · {t(lang, 'nav.home')}">
      <Logo name={t(lang, 'site.name')} />
    </a>
    <nav class="chapters" aria-label={t(lang, 'nav.atlas')}>
      <ul>
        {#each numbered as p (p.id)}
          <li>{#if p.soon}<span class="soon">{t(lang, `${prefixOf(p)}.kicker`)} <small>{t(lang, 'nav.soon')}</small></span>{:else}<a href={href(p.id, lang)} aria-current={cur(p.id)}>{t(lang, `${prefixOf(p)}.kicker`)}</a>{/if}</li>
        {/each}
      </ul>
    </nav>
    <div class="tools">
      <a class="util" href={href('glossario', lang)} aria-current={route?.id === 'glossario' ? 'page' : undefined}>{t(lang, 'nav.glossary')}</a>
      <a class="util" href={href('metodo', lang)} aria-current={route?.id === 'metodo' ? 'page' : undefined}>{t(lang, 'method.kicker')}</a>
      <LangSwitch {lang} {route} />
      <ThemeToggle {lang} />
    </div>
    <details class="menu" bind:this={menu}>
      <summary>{t(lang, 'nav.menu')}</summary>
      <div class="panel"><AtlasMenu {lang} current={route?.id} /></div>
    </details>
  </div>
</header>

<style>
  .site-header { padding-top: var(--space-3); }
  .bar {
    display: flex; align-items: center; gap: var(--space-3) var(--space-5); min-height: 64px; padding-bottom: var(--space-3);
    position: relative;
  }
  .bar::after {
    content: ''; position: absolute; left: var(--gutter); right: var(--gutter); bottom: 0; border-bottom: var(--rule);
  }
  .home { text-decoration: none; margin-right: auto; display: inline-flex; }
  .chapters { display: none; }
  .chapters ul { list-style: none; margin: 0; padding: 0; display: flex; }
  .chapters li + li { border-left: 1px solid var(--grid); }
  .chapters a {
    display: block; padding: 6px 10px; text-decoration: none; white-space: nowrap;
    font: 700 0.875rem/1.2 var(--sans); text-transform: uppercase; letter-spacing: 0.02em;
  }
  .chapters .soon {
    display: block; padding: 0 10px; white-space: nowrap; color: var(--ink-2);
    font: 700 0.875rem/1.2 var(--sans); text-transform: uppercase; letter-spacing: 0.02em;
  }
  /* "coming soon" sits under the name, so the row stays as wide as before */
  .chapters .soon small { display: block; margin-top: 1px; font: 600 0.625rem/1 var(--sans); text-transform: none; letter-spacing: 0; }
  .chapters a:hover { text-decoration: underline; text-decoration-thickness: 2px; }
  .chapters a[aria-current] { background: var(--ink); color: var(--paper); }
  .tools { display: flex; align-items: center; gap: var(--space-3); font: 600 0.875rem var(--sans); }
  .util { display: none; text-decoration: none; padding: var(--space-2) 0; }
  .util:hover { text-decoration: underline; }
  .util[aria-current] { text-decoration: underline; text-decoration-thickness: 2px; }
  .tools :global(.theme .lab) { display: none; }
  @media (max-width: 639px) { .tools :global(.theme) { display: none !important; } } /* phones: the theme switch is in the footer */
  .menu { position: relative; }
  summary {
    list-style: none; cursor: pointer; padding: 6px 12px; min-height: 36px; display: flex; align-items: center;
    font: 700 0.875rem var(--sans); text-transform: uppercase; letter-spacing: 0.02em;
    background: var(--ink); color: var(--paper);
  }
  summary::-webkit-details-marker { display: none; }
  .panel {
    position: absolute; right: 0; top: calc(100% + 6px); z-index: 30; min-width: 280px;
    background: var(--paper); border: var(--rule); box-shadow: var(--shadow); padding: var(--space-3) var(--space-4);
  }
  @media (min-width: 640px) { .util { display: inline; } }
  /* the full chapter row needs about 1330 px; below that the chapters are in the menu */
  @media (min-width: 1400px) {
    .chapters { display: block; }
    .menu { display: none; }
  }
  @media (max-width: 420px) {
    .bar { gap: var(--space-2); }
    .home :global(.mark) { width: 24px; height: 31px; }
    .home :global(.name) { font-size: 0.875rem; height: 30px; padding: 0 22px 0 8px; }
    summary { padding: 6px 10px; }
  }
</style>
