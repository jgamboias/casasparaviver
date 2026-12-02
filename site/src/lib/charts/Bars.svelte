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
  .bars { width: 100%; border-collapse: collapse; font: 400 0.875rem/1.2 var(--sans); color: var(--ink); }
  tr + tr { border-top: 1px solid var(--grid); }
  th { text-align: left; font-weight: 800; color: var(--ink); white-space: nowrap; padding: 5px var(--space-4) 5px 0; width: 1%; font-variant-numeric: tabular-nums; }
  td { padding: 5px 0; display: flex; align-items: center; gap: 6px; }
  .bar { display: inline-block; height: 20px; background: var(--r5); min-width: 1px; max-width: calc(100% - 3.5em); }
  .v { font-weight: 800; font-variant-numeric: tabular-nums; }
</style>
