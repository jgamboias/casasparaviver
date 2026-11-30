<script>
  // Five classes with the indicator's own breaks and units (or its categories), a mark where Portugal sits, and the
  // keys for hatched and not-applicable parishes. Each colour is a button: tap, click or Enter highlights those
  // parishes on the map (again to clear), and the legend says how many there are.
  import { t, int, value } from '#lib/i18n/index.js';
  import { colour } from '#lib/indicators.js';
  import { loadValues } from './mapdata.js';
  let { lang, indicator, link = null, minN = 30, version = '' } = $props();
  const uid = $props.id();
  const cats = $derived(indicator.categories ?? null);
  const ends = $derived(indicator.ends ?? indicator.domain ?? [null, null]);
  const edges = $derived([ends[0] ?? null, ...indicator.breaks, ends[1] ?? null]);
  const lab = (e) => (e == null ? '' : value(lang, indicator, e, { short: true }));
  const unit = $derived(indicator.fmt === 'pp' ? t(lang, 'unit.pp') : indicator.fmt === 'eur' ? '€' : '');
  const range = (i) =>
    (edges[i] == null ? `< ${lab(edges[1])}` : edges[i + 1] == null ? `≥ ${lab(edges[i])}` : `${lab(edges[i])}–${lab(edges[i + 1])}`) +
    (unit ? ` ${unit}` : '');
  // colour class shown for value bin b (income runs darker = lower)
  const cls = (b) => (indicator.reverse ? 4 - b : b);
  const pressed = (b) => link?.state.bin === b;
  const toggle = (b) => link && (link.state.bin = pressed(b) ? null : b);

  // Parishes per colour class, for the highlight feedback.
  let vals = $state(null);
  $effect(() => {
    let live = true;
    loadValues(indicator.code, version).then((v) => live && (vals = v));
    return () => (live = false);
  });
  const counts = $derived.by(() => {
    const c = [0, 0, 0, 0, 0];
    if (vals) for (const [v, , show] of Object.values(vals.p)) if (show) c[colour(indicator, v)]++;
    return c;
  });
  // Portugal's place on the bar (share of the five-class width), when the scale has a national value
  const ptAt = $derived.by(() => {
    const v = vals?.pt;
    if (v == null || cats) return null;
    let b = 0;
    while (b < 4 && v >= indicator.breaks[b]) b++;
    const a = edges[b] ?? (b === 0 ? indicator.breaks[0] - (indicator.breaks[1] - indicator.breaks[0]) : null);
    const z = edges[b + 1] ?? indicator.breaks[3] + (indicator.breaks[3] - indicator.breaks[2]);
    const f = a == null ? 0.5 : Math.max(0, Math.min(1, (v - a) / (z - a)));
    const pos = indicator.reverse ? 4 - b + (1 - f) : b + f;
    return pos / 5;
  });
  const sel = $derived(link?.state.bin ?? null);
</script>

<div class="legend">
  <div class="scale" class:wide={indicator.fmt === 'eur'}>
    <p class="caption">{t(lang, `ind.${indicator.code}.legend`)}</p>
    {#if cats}
      <div class="cats" role="group" aria-label={t(lang, `ind.${indicator.code}.legend`)}>
        {#each cats as c (c.v)}
          {@const b = colour(indicator, c.v)}
          <button type="button" class="cat" aria-pressed={pressed(b)} onclick={() => toggle(b)}>
            <i class="bin b{b}"></i>{t(lang, c.key)}
          </button>
        {/each}
      </div>
    {:else}
      {#if ptAt != null}
        <div class="pt" style:left="calc({ptAt} * 5 * var(--w))" aria-hidden="true">{t(lang, 'map.legend.pt')} {value(lang, indicator, vals.pt)}</div>
      {/if}
      <div class="bins" role="group" aria-label={t(lang, `ind.${indicator.code}.legend`)}>
        {#each [0, 1, 2, 3, 4] as b (b)}
          <button type="button" class="bin b{cls(b)}" aria-pressed={pressed(cls(b))} aria-label={range(b)} title={range(b)}
                  onclick={() => toggle(cls(b))}></button>
        {/each}
      </div>
      <div class="ticks" aria-hidden="true">
        {#each edges as e, i (i)}<span style:--i={i} class:first={i === 0}>{lab(e)}</span>{/each}
        {#if unit}<span class="unit" style:--i={5}>{unit}</span>{/if}
      </div>
    {/if}
    {#if link}
      <p class="help" aria-live="polite">
        {#if sel != null}{counts[sel] ? t(lang, 'map.legend.count', { n: int(lang, counts[sel]) }) : t(lang, 'map.legend.none')}{:else}{t(lang, 'map.legend.help')}{/if}
      </p>
    {/if}
  </div>
  {#if indicator.show !== null && (indicator.show || indicator.level === 'mun')}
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
      <svg width="20" height="10" aria-hidden="true"><rect width="20" height="10" fill="var(--paper)" stroke="var(--axis)" /></svg>
      {t(lang, `ind.${indicator.code}.na_legend`)}
    </span>
  {/if}
</div>

<style>
  .legend { display: flex; flex-wrap: wrap; align-items: flex-end; gap: var(--space-2) var(--space-5); font: 400 0.8125rem/1.2 var(--sans); color: var(--ink-2); }
  .caption { margin: 0 0 6px; color: var(--ink); font-weight: 500; }
  .scale { --w: 38px; position: relative; max-width: 100%; }
  @media (pointer: coarse) { .scale { --w: 46px; } }
  @media (max-width: 380px) { .scale { --w: 40px; } }
  .scale.wide { --w: 54px; }  /* euro ticks ("10 500") need more room */
  .bins { display: flex; gap: 2px; }
  .bin { width: calc(var(--w) - 2px); height: 12px; padding: 0; border: 0; border-radius: 1px; cursor: pointer; }
  .bin.b0 { background: var(--r1); } .bin.b1 { background: var(--r2); } .bin.b2 { background: var(--r3); }
  .bin.b3 { background: var(--r4); } .bin.b4 { background: var(--r5); }
  @media (pointer: coarse) { .bin { height: 24px; } }
  .bin[aria-pressed='true'] { outline: 2px solid var(--ink); outline-offset: 1px; }
  .bin:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
  .pt { position: relative; width: max-content; transform: translateX(-50%); font-size: 11px; color: var(--ink); margin-bottom: 2px; white-space: nowrap; }
  .pt::after { content: ''; position: absolute; left: 50%; top: 100%; height: 6px; border-left: 1.5px dashed var(--ink); }
  .ticks { position: relative; height: 14px; margin-top: 3px; width: calc(5 * var(--w)); font-size: 11px; font-variant-numeric: tabular-nums; }
  .ticks span { position: absolute; left: calc(var(--i) * var(--w) - 1px); transform: translateX(-50%); white-space: nowrap; }
  .ticks .first { transform: none; left: 0; }
  .ticks .unit { transform: none; left: calc(5 * var(--w) + 14px); }
  .cats { display: flex; flex-wrap: wrap; gap: 6px var(--space-3); }
  .cat { all: unset; display: inline-flex; align-items: center; gap: 6px; cursor: pointer; color: var(--ink); min-height: 32px; }
  .cat .bin { display: inline-block; width: 22px; height: 12px; }
  .cat[aria-pressed='true'] .bin { outline: 2px solid var(--ink); outline-offset: 1px; }
  .cat:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
  .help { margin: 4px 0 0; font-size: 0.75rem; display: none; }
  :global(.js) .help { display: block; }
  .key { display: inline-flex; align-items: center; gap: 6px; }
  svg { overflow: visible; display: block; }
</style>
