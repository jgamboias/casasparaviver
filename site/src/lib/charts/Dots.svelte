<script>
  // Dots with their 95% intervals, one row per category (label left, value right), on a shared horizontal scale in
  // screen pixels, with an optional reference line (e.g. 1 for a ratio, the national value for regions).
  //   the value column gives each value with its interval
//   rows [{ label, value, lo, hi, strong? }] · fmt formats a value · ref, refLabel the reference line · domain [lo, hi]
  let { rows, fmt, ref = null, refLabel = '', domain = null, caption = '' } = $props();
  let w = $state(600);
  const narrow = $derived(w < 480);
  const row = $derived(narrow ? 34 : 26), m = { t: 22, b: 8 };
  // the value column shows the value and its interval: "1,20 (1,05–1,36)"
  const labW = $derived(narrow ? 116 : 200), valW = $derived(narrow ? 92 : 118);
  // on narrow screens a long label goes on two lines, split at the space nearest its middle
  const lines = (s) => {
    if (!narrow || s.length <= 17) return [s];
    const sp = [...s.matchAll(/ /g)].map((m) => m.index);
    if (!sp.length) return [s];
    const at = sp.reduce((a, b) => (Math.abs(b - s.length / 2) < Math.abs(a - s.length / 2) ? b : a));
    return [s.slice(0, at), s.slice(at + 1)];
  };
  const lo = $derived(domain?.[0] ?? Math.min(...rows.map((r) => r.lo), ref ?? Infinity));
  const hi = $derived(domain?.[1] ?? Math.max(...rows.map((r) => r.hi), ref ?? -Infinity));
  const X = (v) => labW + ((v - lo) / (hi - lo || 1)) * (w - labW - valW - 8);
  const h = $derived(m.t + rows.length * row + m.b);
</script>

<div class="dots" bind:clientWidth={w}>
  <table class="sr">
    {#if caption}<caption>{caption}</caption>{/if}
    <tbody>{#each rows as r (r.label)}<tr><th scope="row">{r.label}</th><td>{fmt(r.value)} ({fmt(r.lo)}–{fmt(r.hi)})</td></tr>{/each}</tbody>
  </table>
  <svg width={w} height={h} aria-hidden="true">
    {#if ref != null}
      <line x1={X(ref)} x2={X(ref)} y1={m.t - 6} y2={h - m.b} class="ref" />
      <text x={X(ref)} y={m.t - 10} class="reft">{refLabel} {fmt(ref)}</text>
    {/if}
    {#each rows as r, i (r.label)}
      {@const y = m.t + i * row + row / 2}
      <line x1={labW} x2={w - valW - 8} y1={y} y2={y} class="grid" />
      {@const ls = lines(r.label)}
      <text x={labW - 8} {y} class="lab" class:strong={r.strong} dy="0.32em">
        {#each ls as l, j (j)}<tspan x={labW - 8} dy={j === 0 ? `${0.32 - (ls.length - 1) * 0.55}em` : '1.1em'}>{l}</tspan>{/each}
      </text>
      <line x1={X(r.lo)} x2={X(r.hi)} y1={y} y2={y} class="ci" />
      <circle cx={X(r.value)} cy={y} r="5" class="pt" class:strong={r.strong} />
      <text x={w} {y} class="v" dy="0.32em">{fmt(r.value)} <tspan class="vi">({fmt(r.lo)}–{fmt(r.hi)})</tspan></text>
    {/each}
  </svg>
</div>

<style>
  .dots { width: 100%; font: 500 0.75rem var(--sans); }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  svg { display: block; overflow: visible; }
  .grid { stroke: var(--grid); }
  .ref { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 4 3; }
  .reft { text-anchor: middle; fill: var(--ink); font-size: 11px; font-weight: 700; font-variant-numeric: tabular-nums; }
  .lab { text-anchor: end; fill: var(--ink-2); font-size: 12px; }
  .lab.strong { fill: var(--ink); font-weight: 800; }
  .ci { stroke: var(--r3); stroke-width: 3; }
  .pt { fill: var(--r5); }
  .pt.strong { fill: var(--ink); }
  .vi { font-weight: 500; fill: var(--ink-2); }
  @container (max-width: 480px) { .vi { font-size: 10px; } }
  .v { text-anchor: end; fill: var(--ink); font-size: 12px; font-weight: 800; font-variant-numeric: tabular-nums; }
</style>
