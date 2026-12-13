<script>
  // A scatter in screen pixels (text stays legible on phones): one dot per area, x and y on linear scales with a few
  // round ticks. points [{ x, y, label?, show? }]: `show` writes the label next to the dot; hovering (or focusing) a
  // dot writes its label and values next to it. xFmt, yFmt format the ticks
  // and the hover title; xAxis, yAxis name the axes. Optional: a point's `r` (radius in px, for dots sized by a count)
  // and `color` (CSS colour, for dots coloured by group), with `key` [{ name, color }] and `keyLabel` naming the groups;
  // `height` of the plot.
  import { scaleLinear } from 'd3-scale';
  // yTip: the y value in the hover label and the dot's title, with its unit (default yFmt)
  let { points, xFmt, yFmt, yTip = yFmt, xAxis, yAxis, caption, key = null, keyLabel = '', height = 320 } = $props();
  let w = $state(600);
  // left margin: room for the axis title plus the longest tick label (rents "12 €", prices "4 000 €")
  const h = $derived(height);
  const yTicks0 = $derived(scaleLinear().domain(ext('y')).nice().ticks(5));
  const m = $derived({ t: 14, r: 16, b: 44, l: 30 + 7 * Math.max(...yTicks0.map((v) => String(yFmt(v)).length)) });
  const ext = (k) => [Math.min(...points.map((p) => p[k])), Math.max(...points.map((p) => p[k]))];
  const X = $derived(scaleLinear().domain(ext('x')).nice().range([m.l, w - m.r]));
  const Y = $derived(scaleLinear().domain(ext('y')).nice().range([h - m.b, m.t]));
  const xt = $derived(X.ticks(w < 420 ? 4 : 6));
  const yt = $derived(Y.ticks(5));
  // labels of the named dots: beside their dot (left of it when the name would run past the right edge), pushed
  // apart vertically so none overlaps another, and kept inside the plot so none covers the axis labels
  const labs = $derived.by(() => {
    const out = points.filter((p) => p.show).map((p) => {
      const gap = (p.r ?? 3.5) + 4.5, end = X(p.x) + gap + 7 * p.label.length > w;
      return { label: p.label, x: X(p.x) + (end ? -gap : gap), end, y: Y(p.y) };
    }).sort((a, b) => a.y - b.y);
    for (let i = 1; i < out.length; i++) if (out[i].y - out[i - 1].y < 13) out[i].y = out[i - 1].y + 13;
    const bottom = h - m.b - 4;
    for (let i = out.length - 1; i >= 0; i--) {
      if (out[i].y > bottom) out[i].y = bottom;
      if (i < out.length - 1 && out[i + 1].y - out[i].y < 13) out[i].y = out[i + 1].y - 13;
    }
    return out;
  });
  const order = $derived(points.map((_, i) => i).sort((a, b) => (points[b].r ?? 0) - (points[a].r ?? 0)));
  let hover = $state(null);
  const tip = $derived(hover === null ? null : points[hover]);
  // the label goes left of the dot in the right part of the chart, so it stays inside
  const left = $derived(tip ? X(tip.x) > (m.l + w - m.r) / 2 : false);
</script>

<div class="scatter" bind:clientWidth={w}>
  {#if key}
    <ul class="key" aria-label={keyLabel}>{#each key as k (k.name)}<li><i style:background={k.color}></i>{k.name}</li>{/each}</ul>
  {/if}
  <svg width={w} height={h} role="img" aria-label={caption}>
    {#each yt as v (v)}
      <line x1={m.l} x2={w - m.r} y1={Y(v)} y2={Y(v)} class="grid" />
      <text x={m.l - 6} y={Y(v)} class="yt" dy="0.32em">{yFmt(v)}</text>
    {/each}
    {#each xt as v (v)}<text x={X(v)} y={h - m.b + 16} class="xt">{xFmt(v)}</text>{/each}
    <text x={(m.l + w - m.r) / 2} y={h - 6} class="axis">{xAxis}</text>
    <text x={12} y={(m.t + h - m.b) / 2} class="axis" transform="rotate(-90 12 {(m.t + h - m.b) / 2})">{yAxis}</text>
    <!-- large dots first, so small ones stay visible on top -->
    {#each order as i (i)}
      {@const p = points[i]}
      <circle cx={X(p.x)} cy={Y(p.y)} r={p.r ?? 3.5} class="pt" class:sized={p.r != null} class:on={p.show && !p.color} class:hot={hover === i}
              style:fill={p.color}><title>{p.label}: {xFmt(p.x)} · {yTip(p.y)}</title></circle>
    {/each}
    <!-- larger invisible targets, so a small dot is easy to hover -->
    {#each order as i (i)}
      {@const p = points[i]}
      <circle cx={X(p.x)} cy={Y(p.y)} r={Math.max(8, p.r ?? 0)} class="hit" role="presentation"
              onpointerenter={() => (hover = i)} onpointerleave={() => (hover = hover === i ? null : hover)} />
    {/each}
    {#each labs as l (l.label)}
      <text x={l.x} y={l.y} dy="0.32em" class="lab" text-anchor={l.end ? 'end' : 'start'}>{l.label}</text>
    {/each}
    {#if tip}
      <text x={X(tip.x) + (left ? -9 : 9)} y={Y(tip.y)} dy="0.32em" class="tip" text-anchor={left ? 'end' : 'start'}>
        <tspan class="tip-name">{tip.label}</tspan> <tspan>{xFmt(tip.x)} · {yTip(tip.y)}</tspan>
      </text>
    {/if}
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
  .pt.sized { fill-opacity: 0.6; stroke-width: 0.75; }
  .pt.sized.hot { fill-opacity: 1; stroke: var(--ink); stroke-width: 2; }
  .key { list-style: none; margin: 0 0 var(--space-3); padding: 0; display: flex; flex-wrap: wrap; gap: 4px var(--space-4); font: 500 0.8125rem/1.3 var(--sans); }
  .key li { display: inline-flex; align-items: center; gap: 6px; }
  .key i { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
  .lab { fill: var(--ink); font-weight: 700; paint-order: stroke; stroke: var(--paper); stroke-width: 3px; stroke-linejoin: round; }
  .pt.hot { fill: var(--ink); fill-opacity: 1; }
  .hit { fill: transparent; pointer-events: all; }
  .tip { fill: var(--ink); paint-order: stroke; stroke: var(--paper); stroke-width: 4px; stroke-linejoin: round; pointer-events: none; }
  .tip-name { font-weight: 800; }
</style>
