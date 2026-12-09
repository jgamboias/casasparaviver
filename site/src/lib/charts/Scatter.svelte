<script>
  // A scatter in screen pixels (text stays legible on phones): one dot per area, x and y on linear scales with a few
  // round ticks. points [{ x, y, label?, show? }]: `show` writes the label next to the dot. xFmt, yFmt format the ticks
  // and the hover title; xAxis, yAxis name the axes.
  import { scaleLinear } from 'd3-scale';
  let { points, xFmt, yFmt, xAxis, yAxis, caption } = $props();
  let w = $state(600);
  const h = 320, m = { t: 14, r: 16, b: 44, l: 56 };
  const ext = (k) => [Math.min(...points.map((p) => p[k])), Math.max(...points.map((p) => p[k]))];
  const X = $derived(scaleLinear().domain(ext('x')).nice().range([m.l, w - m.r]));
  const Y = $derived(scaleLinear().domain(ext('y')).nice().range([h - m.b, m.t]));
  const xt = $derived(X.ticks(w < 420 ? 4 : 6));
  const yt = $derived(Y.ticks(5));
</script>

<div class="scatter" bind:clientWidth={w}>
  <svg width={w} height={h} role="img" aria-label={caption}>
    {#each yt as v (v)}
      <line x1={m.l} x2={w - m.r} y1={Y(v)} y2={Y(v)} class="grid" />
      <text x={m.l - 6} y={Y(v)} class="yt" dy="0.32em">{yFmt(v)}</text>
    {/each}
    {#each xt as v (v)}<text x={X(v)} y={h - m.b + 16} class="xt">{xFmt(v)}</text>{/each}
    <text x={(m.l + w - m.r) / 2} y={h - 6} class="axis">{xAxis}</text>
    <text x={12} y={(m.t + h - m.b) / 2} class="axis" transform="rotate(-90 12 {(m.t + h - m.b) / 2})">{yAxis}</text>
    {#each points as p, i (i)}
      <circle cx={X(p.x)} cy={Y(p.y)} r="3.5" class="pt" class:on={p.show}><title>{p.label}: {xFmt(p.x)} · {yFmt(p.y)}</title></circle>
    {/each}
    {#each points.filter((p) => p.show) as p (p.label)}
      <text x={X(p.x) + 6} y={Y(p.y)} dy="0.32em" class="lab">{p.label}</text>
    {/each}
  </svg>
</div>

<style>
  .scatter { width: 100%; }
  svg { display: block; overflow: visible; font: 500 0.75rem var(--sans); }
  .grid { stroke: var(--grid); }
  .yt { fill: var(--ink-2); text-anchor: end; font-variant-numeric: tabular-nums; }
  .xt { fill: var(--ink-2); text-anchor: middle; font-variant-numeric: tabular-nums; }
  .axis { fill: var(--ink); text-anchor: middle; font-weight: 700; }
  .pt { fill: var(--ramp-people-4); fill-opacity: 0.55; stroke: var(--paper); stroke-width: 0.5; }
  .pt.on { fill: var(--ink); fill-opacity: 1; }
  .lab { fill: var(--ink); font-weight: 700; }
</style>
