<script>
  import { t } from '#lib/i18n/index.js';
  let { lang, link } = $props();
  const btn = [
    ['map.zoomin', () => link.lead()?.zoomBy(1.3), 'M5 10h10M10 5v10'],
    ['map.zoomout', () => link.lead()?.zoomBy(1 / 1.3), 'M5 10h10'],
    ['map.reset', () => link.lead()?.flyTo('portugal'), 'M4 10l6-5 6 5M6 9v6h8V9']
  ];
</script>

<div class="zoom">
  {#each btn as [key, fn, d] (key)}
    <button type="button" onclick={fn} aria-label={t(lang, key)} title={t(lang, key)}>
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path {d} /></svg>
    </button>
  {/each}
</div>

<style>
  .zoom { display: none; flex-direction: column; gap: 4px; }
  :global(.js) .zoom { display: flex; }
  button {
    width: 44px; height: 44px; display: grid; place-items: center; cursor: pointer;
    background: color-mix(in oklab, var(--paper) 90%, transparent); border: 1px solid var(--axis); border-radius: var(--radius);
  }
  @media (pointer: fine) { button { width: 32px; height: 32px; } }
  path { fill: none; stroke: var(--ink); stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
</style>
