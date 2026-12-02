<script>
  // The energy-class mix drawn as the label itself: one arrow per class in its colour, its length the share.
  import { pct, int } from '#lib/i18n/index.js';
  // caption: the table's name for screen readers; note: a visible line under the chart (e.g. the source)
  let { lang, rows, caption = '', note = '', compact = false } = $props(); // rows: [{ c: 'A+', v: 0.013, n?: 1234 }]; n: the count, shown after the share
  // a share under 1% keeps one decimal, so a class with certificates never reads 0%
  const share = (v) => pct(lang, v, v > 0 && v < 0.01 ? 1 : 0);
  const KEY = { 'A+': 'ap', A: 'a', B: 'b', 'B-': 'bm', C: 'c', D: 'd', E: 'e', F: 'f' };
  const max = $derived(Math.max(...rows.map((r) => r.v)));
</script>

<figure class="classes" class:compact>
  <table>
    <caption class="visually-hidden">{caption}</caption>
    <tbody>
      {#each rows as r (r.c)}
        <tr>
          <th scope="row" class="visually-hidden">{r.c}</th>
          <td>
            <span class="arrow" style:--w={r.v / max} style:background="var(--class-{KEY[r.c]})" style:color="var(--on-class-{KEY[r.c]})"
                  aria-hidden="true">{r.c}</span>
            <span class="v">{share(r.v)}{#if r.n != null}<span class="n">{' · '}{int(lang, r.n)}</span>{/if}</span>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
  {#if note}<figcaption>{note}</figcaption>{/if}
</figure>

<style>
  .classes { margin: 0; }
  table { width: 100%; border-collapse: collapse; }
  td { display: flex; align-items: center; gap: var(--space-2); padding: 2px 0; }
  .arrow {
    display: inline-flex; align-items: center; height: 28px; flex: none;
    width: calc(64px + var(--w) * (100% - 64px - var(--room, 3.5rem))); padding-left: 10px;
    font: 900 1rem/1 var(--sans);
    clip-path: polygon(0 0, calc(100% - 13px) 0, 100% 50%, calc(100% - 13px) 100%, 0 100%);
  }
  .v { font: 800 0.9375rem var(--sans); font-variant-numeric: tabular-nums; white-space: nowrap; }
  .n { font-weight: 500; color: var(--ink-2); }
  .classes:has(.n) { --room: 8.5rem; }
  .compact .arrow { height: 22px; min-width: 0; font-size: 0.8125rem; }
  .compact .v { font-size: 0.8125rem; }
  .compact { --room: 7.5rem; }
  figcaption { margin-top: var(--space-3); font: 400 0.8125rem/1.45 var(--sans); color: var(--ink-2); }
</style>
