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
  // The colour class the national value falls in (marked next to its arrow), when the scale has one
  const ptBin = $derived(vals?.pt == null || cats ? null : colour(indicator, vals.pt));
  const sel = $derived(link?.state.bin ?? null);
</script>

<div class="legend">
  <div class="scale">
    <p class="caption">{t(lang, `ind.${indicator.code}.legend`)}</p>
    {#if cats}
      <div class="arrows" role="group" aria-label={t(lang, `ind.${indicator.code}.legend`)}>
        {#each cats as c, i (c.v)}
          {@const b = colour(indicator, c.v)}
          <button type="button" class="arrow b{b}" style:--i={i + 1} aria-pressed={pressed(b)} onclick={() => toggle(b)}>{t(lang, c.key)}</button>
        {/each}
      </div>
    {:else}
      <div class="arrows" role="group" aria-label={t(lang, `ind.${indicator.code}.legend`)}>
        {#each [0, 1, 2, 3, 4] as b (b)}
          <div class="row">
            <button type="button" class="arrow b{cls(b)}" style:--i={b} aria-pressed={pressed(cls(b))} onclick={() => toggle(cls(b))}>{range(b)}</button>
            {#if ptBin === cls(b)}<span class="pt">◂ {t(lang, 'map.legend.pt')} {value(lang, indicator, vals.pt)}</span>{/if}
          </div>
        {/each}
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
      <svg width="48" height="18" aria-hidden="true">
        <defs>
          <pattern id="{uid}-h" patternUnits="userSpaceOnUse" width="4" height="4" patternTransform="rotate(45)">
            <rect width="4" height="4" fill="var(--nodata)" /><line x1="0" y1="0" x2="0" y2="4" stroke="var(--hatch)" />
          </pattern>
        </defs>
        <rect x=".5" y=".5" width="47" height="17" fill="url(#{uid}-h)" stroke="var(--axis)" />
      </svg>
      {indicator.thinLegend ? t(lang, indicator.thinLegend) : t(lang, 'map.legend.thin', { min_n: minN })}
    </span>
  {/if}
  {#if indicator.na}
    <span class="key">
      <svg width="48" height="18" aria-hidden="true"><rect x=".5" y=".5" width="47" height="17" fill="var(--paper)" stroke="var(--axis)" /></svg>
      {t(lang, `ind.${indicator.code}.na_legend`)}
    </span>
  {/if}
</div>

<style>
  .legend { display: flex; flex-direction: column; gap: var(--space-2); font: 500 0.8125rem/1.2 var(--sans); color: var(--ink-2); }
  .caption { margin: 0 0 var(--space-2); color: var(--ink); font: 800 0.8125rem/1.3 var(--sans); letter-spacing: 0.05em; text-transform: uppercase; }
  .arrows { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
  .row { display: flex; align-items: center; gap: var(--space-2); }
  /* A label arrow per class: longer for each class, the range written inside. */
  .arrow {
    all: unset; box-sizing: border-box; cursor: pointer; display: inline-flex; align-items: center;
    min-width: calc(76px + var(--i) * 22px); min-height: 26px; padding: 2px calc(var(--arrow) + 8px) 2px 8px;
    font: 800 0.8125rem/1.1 var(--sans); font-variant-numeric: tabular-nums; white-space: nowrap;
    clip-path: polygon(0 0, calc(100% - var(--arrow)) 0, 100% 50%, calc(100% - var(--arrow)) 100%, 0 100%);
  }
  @media (pointer: coarse) { .arrow { min-height: 36px; } }
  .arrow.b0 { background: var(--r1); color: var(--t1); } .arrow.b1 { background: var(--r2); color: var(--t2); }
  .arrow.b2 { background: var(--r3); color: var(--t3); } .arrow.b3 { background: var(--r4); color: var(--t4); }
  .arrow.b4 { background: var(--r5); color: var(--t5); }
  .arrow[aria-pressed='true'] { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px; }
  .arrows:has([aria-pressed='true']) .arrow:not([aria-pressed='true']) { opacity: 0.35; }
  .arrow:focus-visible { outline: 3px solid var(--ink); outline-offset: 2px; clip-path: none; }
  .pt { font: 800 0.8125rem/1.2 var(--sans); color: var(--ink); font-variant-numeric: tabular-nums; }
  .arrow { flex: none; }
  .help { margin: var(--space-2) 0 0; font-size: 0.75rem; font-weight: 400; display: none; }
  :global(.js) .help { display: block; }
  .key { display: inline-flex; align-items: center; gap: var(--space-2); }
  svg { overflow: visible; display: block; flex: none; }
</style>
