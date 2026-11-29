<script>
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  import LangSwitch from './LangSwitch.svelte';
  import ThemeToggle from './ThemeToggle.svelte';
  import AtlasMenu from './AtlasMenu.svelte';
  let { lang, route } = $props();
  let menu = $state();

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
    <a class="wordmark" href={href('home', lang)}>
      <span class="name">{t(lang, 'site.name')}</span>
      <span class="tag">{t(lang, 'site.tagline')}</span>
    </a>
    <nav aria-label={t(lang, 'nav.atlas')}>
      <details class="menu" bind:this={menu}>
        <summary>
          <span class="desk">{t(lang, 'nav.atlas')} ▾</span><span class="mob">{t(lang, 'nav.menu')}</span>
        </summary>
        <div class="panel"><AtlasMenu {lang} current={route?.id} /></div>
      </details>
    </nav>
    <div class="tools">
      <LangSwitch {lang} {route} />
      <ThemeToggle {lang} />
    </div>
  </div>
</header>

<style>
  .site-header { border-bottom: 1px solid var(--grid); }
  .bar { display: flex; align-items: center; gap: var(--space-4); min-height: 56px; }
  .wordmark { text-decoration: none; display: flex; flex-direction: column; line-height: 1.15; margin-right: auto; padding-block: var(--space-2); }
  .name { font: 600 1.125rem var(--serif); }
  .tag { font: 400 0.75rem var(--sans); color: var(--ink-2); }
  .tools { display: flex; align-items: center; gap: var(--space-2); }
  nav { order: 2; }
  .tools { order: 1; }
  @media (min-width: 640px) { nav { order: 0; } .tools { order: 2; } }
  .menu { position: relative; }
  summary { list-style: none; cursor: pointer; font: 500 0.9375rem var(--sans); padding: 10px var(--space-2); }
  summary::-webkit-details-marker { display: none; }
  .desk { display: none; }
  @media (min-width: 640px) { .desk { display: inline; } .mob { display: none; } }
  .panel {
    position: absolute; right: 0; top: 100%; z-index: 20; min-width: 280px;
    background: var(--paper); border: 1px solid var(--grid); border-radius: 8px;
    box-shadow: var(--shadow); padding: var(--space-3) var(--space-4);
  }
  @media (min-width: 640px) { .panel { left: 0; right: auto; } }
</style>
