<script>
  // Five classes with the indicator's own breaks and units; the hatch key only when parishes can be hidden.
  // Each colour is a button: tap, click or Enter highlights those parishes on the map (again to clear).
  import { t, value } from '#lib/i18n/index.js';
  let { lang, indicator, link = null, minN = 30 } = $props();
  const uid = $props.id();
  const ends = $derived(indicator.ends ?? indicator.domain ?? [null, null]);
  const edges = $derived([ends[0] ?? null, ...indicator.breaks, ends[1] ?? null]);
  const lab = (e) => (e == null ? '' : value(lang, indicator, e, { short: true }));
  const unit = $derived(indicator.fmt === 'pp' ? t(lang, 'unit.pp') : indicator.fmt === 'eur' ? '€' : '');
  const range = (i) =>
    (edges[i] == null ? `< ${lab(edges[1])}` : edges[i + 1] == null ? `≥ ${lab(edges[i])}` : `${lab(edges[i])}–${lab(edges[i + 1])}`) +
    (unit ? ` ${unit}` : '');
  // colour class shown for value bin b (income runs darker = lower)
  const cls = (b) => (indicator.reverse ? 4 - b : b);
  const pressed = (b) => link?.state.bin === cls(b);
  const toggle = (b) => link && (link.state.bin = pressed(b) ? null : cls(b));
</script>

<div class="legend">
  <div class="scale">
    <p class="caption">{t(lang, `ind.${indicator.code}.legend`)}</p>
    <div class="bins" role="group" aria-label={t(lang, `ind.${indicator.code}.legend`)}>
      {#each [0, 1, 2, 3, 4] as b (b)}
        <button type="button" class="bin b{cls(b)}" aria-pressed={pressed(b)} aria-label={range(b)} title={range(b)}
                onclick={() => toggle(b)}></button>
      {/each}
    </div>
    <div class="ticks" aria-hidden="true">
      {#each edges as e, i (i)}<span style:--i={i} class:first={i === 0}>{lab(e)}</span>{/each}
      {#if unit}<span class="unit" style:--i={5}>{unit}</span>{/if}
    </div>
    {#if link}<p class="help">{t(lang, 'map.legend.help')}</p>{/if}
  </div>
  {#if indicator.show}
    <span class="key">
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
    <span class="key">
      <svg width="20" height="10" aria-hidden="true">
        <defs>
          <pattern id="{uid}-d" patternUnits="userSpaceOnUse" width="4" height="4">
            <rect width="4" height="4" fill="var(--paper)" /><circle cx="2" cy="2" r="0.7" fill="var(--hatch)" />
          </pattern>
        </defs>
        <rect width="20" height="10" fill="url(#{uid}-d)" stroke="var(--axis)" />
      </svg>
      {t(lang, `ind.${indicator.code}.na_legend`)}
    </span>
  {/if}
</div>

<style>
  .legend { display: flex; flex-wrap: wrap; align-items: flex-end; gap: var(--space-2) var(--space-5); font: 400 0.8125rem/1.2 var(--sans); color: var(--ink-2); }
  .caption { margin: 0 0 6px; color: var(--ink); font-weight: 500; }
  .scale { --w: 38px; }
  @media (pointer: coarse) { .scale { --w: 46px; } }
  .bins { display: flex; gap: 2px; }
  .bin { width: calc(var(--w) - 2px); height: 12px; padding: 0; border: 0; border-radius: 1px; cursor: pointer; }
  @media (pointer: coarse) { .bin { height: 24px; } }
  .bin[aria-pressed='true'] { outline: 2px solid var(--ink); outline-offset: 1px; }
  .bin:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
  .ticks { position: relative; height: 14px; margin-top: 3px; width: calc(5 * var(--w)); font-size: 11px; font-variant-numeric: tabular-nums; }
  .ticks span { position: absolute; left: calc(var(--i) * var(--w) - 1px); transform: translateX(-50%); white-space: nowrap; }
  .ticks .first { transform: none; left: 0; }
  .ticks .unit { transform: none; left: calc(5 * var(--w) + 14px); }
  .help { margin: 4px 0 0; font-size: 0.75rem; display: none; }
  :global(.js) .help { display: block; }
  .key { display: inline-flex; align-items: center; gap: 6px; }
  svg { overflow: visible; display: block; }
</style>
