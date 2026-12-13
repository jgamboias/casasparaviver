<script>
  // Grouped columns with the value written on top: one group per category, one column per series (HTML, so it
  // reflows on phones). rows [{ label, values: [share 0–1 per series] }]; series [{ name, cls }] in the same order.
  // `fmt` formats a value (default: a share); `max` is the value of a full-height column (default 1, a share).
  import { pct } from '#lib/i18n/index.js';
  let { lang, rows, series, caption, fmt = null, max = 1 } = $props();
  const f = (v) => (fmt ? fmt(v) : pct(lang, v));
</script>

<div class="cols">
  <table class="sr">
    <caption>{caption}</caption>
    <thead><tr><td></td>{#each series as s (s.name)}<th scope="col">{s.name}</th>{/each}</tr></thead>
    <tbody>
      {#each rows as r (r.label)}
        <tr><th scope="row">{r.label}</th>{#each r.values as v, i (i)}<td>{f(v)}</td>{/each}</tr>
      {/each}
    </tbody>
  </table>
  <ul class="key" aria-hidden="true">{#each series as s (s.name)}<li><i class={s.cls}></i>{s.name}</li>{/each}</ul>
  <div class="plot" aria-hidden="true">
    {#each rows as r (r.label)}
      <div class="group">
        <div class="bars">
          {#each r.values as v, i (i)}
            <div class="colbar"><span class="v">{f(v)}</span><span class="bar {series[i].cls}" style:height="{(v / max) * 100}%"></span></div>
          {/each}
        </div>
        <span class="lab">{r.label}</span>
      </div>
    {/each}
  </div>
</div>

<style>
  .cols { font: 500 0.8125rem/1.3 var(--sans); color: var(--ink-2); }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  .key { list-style: none; margin: 0 0 var(--space-4); padding: 0; display: flex; flex-wrap: wrap; gap: 4px var(--space-4); }
  .key li { display: inline-flex; align-items: center; gap: 6px; color: var(--ink); }
  .key i { display: inline-block; width: 12px; height: 12px; }
  .plot { display: flex; gap: var(--space-4); align-items: flex-start; }
  .group { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; }
  .bars { display: flex; gap: 3px; height: 180px; align-items: flex-end; border-bottom: 2px solid var(--ink); }
  .colbar { flex: 1 1 0; height: calc(100% - 1.2rem); display: flex; flex-direction: column; justify-content: flex-end; align-items: stretch; text-align: center; }
  .bar { display: block; min-height: 1px; }
  .v { color: var(--ink); font-weight: 800; font-variant-numeric: tabular-nums; margin-bottom: 3px; font-size: 0.75rem; }
  .lab { margin-top: var(--space-2); text-align: center; font-size: 0.75rem; line-height: 1.2; overflow-wrap: anywhere; }
  .k1 { background: var(--ramp-deficit-5); } .k2 { background: var(--ramp-deficit-3); }
  .p { background: var(--r5); } /* the figure's own ramp */
</style>
