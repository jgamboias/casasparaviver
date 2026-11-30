<script>
  // Horizontal bars with the value written at the end: one row per category (HTML, so it reflows on phones).
  import { pct } from '#lib/i18n/index.js';
  let { lang, rows } = $props(); // [{ label, value }] shares 0–1
  const max = $derived(Math.max(...rows.map((r) => r.value)));
</script>

<table class="bars">
  <tbody>
    {#each rows as r (r.label)}
      <tr>
        <th scope="row">{r.label}</th>
        <td><span class="bar" style:width="{(r.value / max) * 100}%"></span><span class="v">{pct(lang, r.value)}</span></td>
      </tr>
    {/each}
  </tbody>
</table>

<style>
  .bars { width: 100%; border-collapse: collapse; font: 400 0.8125rem/1.2 var(--sans); color: var(--ink); }
  th { text-align: right; font-weight: 400; color: var(--ink-2); white-space: nowrap; padding: 3px var(--space-3) 3px 0; width: 1%; font-variant-numeric: tabular-nums; }
  td { padding: 3px 0; display: flex; align-items: center; gap: 6px; }
  .bar { display: inline-block; height: 14px; background: var(--r4); border-radius: 0 2px 2px 0; min-width: 1px; max-width: calc(100% - 3.5em); }
  .v { font-variant-numeric: tabular-nums; }
</style>
