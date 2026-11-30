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
  .pick { display: none; align-items: center; gap: var(--space-2); font: 500 0.875rem var(--sans); }
  :global(.js) .pick { display: flex; }
  label { color: var(--ink-2); }
  select {
    font: 500 0.9375rem var(--sans); color: var(--ink); background: var(--paper);
    border: 1px solid var(--ink-2); border-radius: var(--radius); padding: 0 32px 0 10px; min-height: 36px; cursor: pointer;
  }
  @media (pointer: coarse) { select { min-height: 44px; } }
</style>
