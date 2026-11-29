<script>
  import { t } from '#lib/i18n/index.js';
  let { lang, link } = $props();
  let active = $state('portugal');
  const places = ['portugal', 'lisboa', 'porto', 'madeira'];
  function go(p) {
    active = p;
    link.lead()?.flyTo(p);
  }
</script>

<div class="places" role="group" aria-label={t(lang, 'map.places')}>
  {#each places as p (p)}
    <button type="button" class:on={active === p} aria-pressed={active === p} onclick={() => go(p)}>
      {t(lang, `map.place.${p}`)}
    </button>
  {/each}
</div>

<style>
  .places { display: none; flex-wrap: wrap; gap: 6px; }
  :global(.js) .places { display: flex; }
  button {
    font: 500 0.8125rem var(--sans); padding: 0 12px; min-height: 32px; border-radius: 999px; cursor: pointer;
    background: transparent; border: 1px solid var(--ink-2); color: var(--ink);
  }
  @media (pointer: coarse) { button { min-height: 44px; } }
  .on { background: var(--ink); color: var(--paper); border-color: var(--ink); }
</style>
