<script>
  // Five classes with the indicator's own breaks and units; the hatch key only when parishes can be hidden.
  import { t, value } from '#lib/i18n/index.js';
  let { lang, indicator, link = null, minN = 30 } = $props();
  const uid = $props.id();
  const SW = 38, PADL = 2, PADR = 18;
  const edges = $derived([indicator.domain?.[0] ?? null, ...indicator.breaks, indicator.domain?.[1] ?? null]);
  const lab = (e) => (e == null ? '' : value(lang, indicator, e, { short: true }));
  const unit = $derived(indicator.fmt === 'pp' ? t(lang, 'unit.pp') : indicator.fmt === 'eur' ? '€' : '');
  const aria = $derived(
    [0, 1, 2, 3, 4]
      .map((i) => (edges[i] == null ? `< ${lab(edges[1])}` : edges[i + 1] == null ? `≥ ${lab(edges[i])}` : `${lab(edges[i])}–${lab(edges[i + 1])}`))
      .join(', ') + (unit ? ` ${unit}` : '')
  );
  const set = (b) => link && (link.state.bin = b);
</script>

<div class="legend">
  <svg class="ramp-{indicator.ramp}" width={5 * SW + PADL + PADR + (unit ? 28 : 0)} height="28" role="img" aria-label={aria}>
    {#each [0, 1, 2, 3, 4] as b (b)}
      <rect x={PADL + b * SW} y="0" width={SW - 2} height="10" class="b{b}"
            role="presentation" onpointerenter={() => set(b)} onpointerleave={() => set(null)} />
    {/each}
    {#each edges as e, i (i)}
      <text x={PADL + i * SW - (i === 5 ? 2 : 0)} y="24" text-anchor={i === 0 ? 'start' : 'middle'}>{lab(e)}</text>
    {/each}
    {#if unit}<text x={PADL + 5 * SW + 14} y="24" text-anchor="start">{unit}</text>{/if}
  </svg>
  {#if indicator.show}
    <span class="thin">
      <svg width="20" height="10" aria-hidden="true">
        <defs>
          <pattern id="{uid}-h" patternUnits="userSpaceOnUse" width="4" height="4" patternTransform="rotate(45)">
            <rect width="4" height="4" fill="var(--nodata)" /><line x1="0" y1="0" x2="0" y2="4" stroke="var(--hatch)" />
          </pattern>
        </defs>
        <rect width="20" height="10" fill="url(#{uid}-h)" />
      </svg>
      {indicator.thinLegend ? t(lang, indicator.thinLegend) : t(lang, 'map.legend.thin', { min_n: minN })}
    </span>
  {/if}
  {#if indicator.na}
    <span class="thin"><svg width="20" height="10" aria-hidden="true"><rect width="20" height="10" fill="var(--paper)" stroke="var(--axis)" /></svg>
      {t(lang, `ind.${indicator.code}.na_legend`)}</span>
  {/if}
</div>

<style>
  .legend { display: flex; flex-wrap: wrap; align-items: flex-start; gap: var(--space-2) var(--space-5); font: 400 0.8125rem/1.2 var(--sans); color: var(--ink-2); }
  svg { overflow: visible; display: block; }
  text { font-size: 11px; fill: var(--ink-2); font-variant-numeric: tabular-nums; }
  .thin { display: inline-flex; align-items: center; gap: 6px; }
</style>
