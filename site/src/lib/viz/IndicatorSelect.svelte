<script>
  // Picks which indicator a map shows. Hidden without JavaScript (the static map shows the first one).
  import { t } from '#lib/i18n/index.js';
  let { lang, options, value = $bindable() } = $props();
  const id = $props.id();
</script>

<div class="pick">
  <label for={id}>{t(lang, 'map.indicator')}</label>
  <select {id} bind:value>
    {#each options as o (o.code)}
      <option value={o.code}>{t(lang, `ind.${o.code}.long`)}</option>
    {/each}
  </select>
</div>

<style>
  .pick { display: none; flex-wrap: wrap; align-items: center; gap: 4px var(--space-2); font: 500 0.875rem var(--sans); min-width: 0; max-width: 100%; }
  :global(.js) .pick { display: flex; }
  label { color: var(--ink-2); }
  select {
    font: 500 0.9375rem var(--sans); color: var(--ink); background: var(--paper);
    border: 1px solid var(--ink-2); border-radius: var(--radius); padding: 0 32px 0 10px; min-height: 36px; cursor: pointer;
    min-width: 0; max-width: 100%; text-overflow: ellipsis;
  }
  /* narrow screens: label above, the list as wide as the screen allows (never wider) */
  @media (max-width: 639px) { .pick { flex-direction: column; align-items: stretch; width: 100%; } select { width: 100%; } }
  @media (pointer: coarse) { select { min-height: 44px; } }
</style>
