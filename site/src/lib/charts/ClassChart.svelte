<script>
  // The energy-class mix drawn as the label itself: one arrow per class in its colour, its length the share.
  import { pct } from '#lib/i18n/index.js';
  let { lang, rows, caption = '' } = $props(); // rows: [{ c: 'A+', v: 0.013 }]
  const KEY = { 'A+': 'ap', A: 'a', B: 'b', 'B-': 'bm', C: 'c', D: 'd', E: 'e', F: 'f' };
  const max = $derived(Math.max(...rows.map((r) => r.v)));
</script>

<figure class="classes">
  <table>
    <caption class="visually-hidden">{caption}</caption>
    <tbody>
      {#each rows as r (r.c)}
        <tr>
          <th scope="row" class="visually-hidden">{r.c}</th>
          <td>
            <span class="arrow" style:--w={r.v / max} style:background="var(--class-{KEY[r.c]})" style:color="var(--on-class-{KEY[r.c]})"
                  aria-hidden="true">{r.c}</span>
            <span class="v">{pct(lang, r.v)}</span>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
  {#if caption}<figcaption>{caption}</figcaption>{/if}
</figure>

<style>
  .classes { margin: 0; }
  table { width: 100%; border-collapse: collapse; }
  td { display: flex; align-items: center; gap: var(--space-2); padding: 2px 0; }
  .arrow {
    display: inline-flex; align-items: center; height: 28px; flex: none;
    width: calc(64px + var(--w) * (100% - 64px - 3.5rem)); padding-left: 10px;
    font: 900 1rem/1 var(--sans);
    clip-path: polygon(0 0, calc(100% - 13px) 0, 100% 50%, calc(100% - 13px) 100%, 0 100%);
  }
  .v { font: 800 0.9375rem var(--sans); font-variant-numeric: tabular-nums; }
  figcaption { margin-top: var(--space-3); font: 400 0.8125rem/1.45 var(--sans); color: var(--ink-2); }
</style>
