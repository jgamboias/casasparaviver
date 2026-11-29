<script>
  import { BREAKS } from '#lib/indicators.js';
  import { t, pct } from '#lib/i18n/index.js';
  let { lang, ramp = 'winter', link = null, minN = 30 } = $props();
  const uid = $props.id();
  const SW = 38, PADL = 2, PADR = 18;
  const edges = [0, ...BREAKS, 1];
  const set = (b) => link && (link.state.bin = b);
</script>

<div class="legend">
  <svg class="ramp-{ramp}" width={5 * SW + PADL + PADR} height="28" role="img"
       aria-label={edges.slice(0, -1).map((e, i) => `${pct(lang, e)}–${pct(lang, edges[i + 1])}`).join(', ')}>
    {#each [0, 1, 2, 3, 4] as b (b)}
      <rect x={PADL + b * SW} y="0" width={SW - 2} height="10" class="b{b}"
            role="presentation" onpointerenter={() => set(b)} onpointerleave={() => set(null)} />
    {/each}
    {#each edges as e, i (i)}
      <text x={PADL + i * SW - (i === 5 ? 2 : 0)} y="24" text-anchor={i === 0 ? 'start' : 'middle'}>{pct(lang, e)}</text>
    {/each}
  </svg>
  <span class="thin">
    <svg width="20" height="10" aria-hidden="true">
      <defs>
        <pattern id="{uid}-h" patternUnits="userSpaceOnUse" width="4" height="4" patternTransform="rotate(45)">
          <rect width="4" height="4" fill="var(--nodata)" /><line x1="0" y1="0" x2="0" y2="4" stroke="var(--hatch)" />
        </pattern>
      </defs>
      <rect width="20" height="10" fill="url(#{uid}-h)" />
    </svg>
    {t(lang, 'map.legend.thin', { min_n: minN })}
  </span>
</div>

<style>
  .legend { display: flex; flex-wrap: wrap; align-items: flex-start; gap: var(--space-2) var(--space-5); font: 400 0.8125rem/1.2 var(--sans); color: var(--ink-2); }
  svg { overflow: visible; display: block; }
  text { font-size: 11px; fill: var(--ink-2); font-variant-numeric: tabular-nums; }
  .thin { display: inline-flex; align-items: center; gap: 6px; }
</style>
