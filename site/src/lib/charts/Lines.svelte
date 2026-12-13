<script>
  // A small line chart in screen pixels (text stays legible on phones): x is a list of labels, each series a list
  // of shares 0–1. Points before `dashBefore` (an index) are drawn dashed. Each line is labelled at its end.
  import { pct } from '#lib/i18n/index.js';
  let { lang, x, series, dashBefore = 0, axis = '' } = $props(); // series: [{ name, values, cls }]
  let w = $state(600);
  const h = 260, m = { t: 12, r: 12, b: 40, l: 40 };
  const all = $derived(series.flatMap((s) => s.values));
  const top = $derived(Math.ceil((Math.max(...all) + 0.02) * 10) / 10);
  const ticks = $derived(Array.from({ length: Math.round(top / 0.1) + 1 }, (_, i) => i * 0.1).filter((v, i, a) => a.length <= 6 || i % 2 === 0));
  const X = (i) => m.l + (i * (w - m.l - m.r)) / (x.length - 1);
  const Y = (v) => m.t + (1 - v / top) * (h - m.t - m.b);
  const path = (vals, from, to) => vals.slice(from, to + 1).map((v, k) => `${k ? 'L' : 'M'}${X(from + k)},${Y(v)}`).join('');
  const every = $derived(w < 420 && x.length > 8 ? 2 : 1);
</script>

<div class="lines" bind:clientWidth={w}>
  <svg width={w} height={h} role="img" aria-label={series.map((s) => `${s.name}: ${s.values.map((v, i) => `${x[i]} ${pct(lang, v)}`).join(', ')}`).join('. ')}>
    {#each ticks as v (v)}
      <line x1={m.l} x2={w - m.r} y1={Y(v)} y2={Y(v)} class="grid" />
      <text x={m.l - 6} y={Y(v)} class="yt" dy="0.32em">{pct(lang, v)}</text>
    {/each}
    {#each x as l, i (i)}{#if i % every === 0 || i === x.length - 1}<text x={X(i)} y={h - m.b + 16} class="xt">{l}</text>{/if}{/each}
    {#if axis}<text x={(m.l + w - m.r) / 2} y={h - 4} class="axis">{axis}</text>{/if}
    {#each series as s (s.name)}
      {#if dashBefore > 0}<path d={path(s.values, 0, dashBefore)} class="ln {s.cls} dash" />{/if}
      <path d={path(s.values, dashBefore, s.values.length - 1)} class="ln {s.cls}" />
      {#each s.values as v, i (i)}<circle cx={X(i)} cy={Y(v)} r="2.5" class="pt {s.cls}" />{/each}
    {/each}
  </svg>
  <ul class="key">
    {#each series as s (s.name)}<li><i class="sw {s.cls}"></i>{s.name}</li>{/each}
  </ul>
</div>

<style>
  .lines { width: 100%; font: 500 0.75rem var(--sans); color: var(--ink-2); }
  svg { display: block; overflow: visible; }
  .grid { stroke: var(--grid); }
  .yt { text-anchor: end; fill: var(--ink-2); font-size: 11px; font-variant-numeric: tabular-nums; }
  .xt { text-anchor: middle; fill: var(--ink-2); font-size: 11px; font-variant-numeric: tabular-nums; }
  .axis { text-anchor: middle; fill: var(--ink-2); font-size: 11px; }
  .ln { fill: none; stroke-width: 2.5; }
  .ln.dash { stroke-dasharray: 4 4; stroke-width: 2; }
  .a { stroke: var(--r5); } .pt.a { fill: var(--r5); }
  .b { stroke: var(--r3); } .pt.b { fill: var(--r3); }
  .c { stroke: var(--ink-2); stroke-dasharray: 6 4; } .pt.c { fill: var(--ink-2); }
  /* energy classes: the label's own colours */
  .good { stroke: var(--class-a); } .pt.good { fill: var(--class-a); }
  .poor { stroke: var(--class-f); } .pt.poor { fill: var(--class-f); }
  .pt { stroke: none; }
  .key { list-style: none; padding: 0; margin: var(--space-2) 0 0; display: flex; flex-wrap: wrap; gap: 4px var(--space-4); font-size: 0.8125rem; font-weight: 700; color: var(--ink); }
  .key li { display: inline-flex; align-items: center; gap: 6px; }
  .sw { display: inline-block; width: 18px; height: 4px; }
  .sw.a { background: var(--r5); } .sw.b { background: var(--r3); }
  .sw.c { background: repeating-linear-gradient(90deg, var(--ink-2) 0 6px, transparent 6px 9px); }
  .sw.good { background: var(--class-a); } .sw.poor { background: var(--class-f); }
</style>
