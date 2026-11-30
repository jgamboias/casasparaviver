<script>
  // The selected parish, with município and Portugal for comparison (site-proposal.md §2.3).
  import { t, int, value } from '#lib/i18n/index.js';
  import { DISTRICTS } from '#lib/indicators.js';
  import { loadGeo, loadValues } from './mapdata.js';
  let { lang, indicator, version, link } = $props();
  let geo = $state(null), vals = $state(null);
  $effect(() => {
    Promise.all([loadGeo(version), loadValues(indicator.code, version)]).then(([g, v]) => {
      geo = g;
      vals = v;
    });
  });
  const info = $derived.by(() => {
    const code = link.state.selected;
    if (!code || !geo || !vals) return null;
    const p = geo.parishes.find((x) => x.code === code);
    const [v, n, show, ciLo, ciHi, na, raw] = vals.p[code];
    return { ...p, v, n, show, ciLo, ciHi, na, raw, munShare: vals.mun?.[code.slice(0, 4)], pt: vals.pt };
  });
  const fmt = (x) => value(lang, indicator, x);
  // Bar position on the indicator's own scale; open-ended scales run to twice the last break.
  const lo = $derived(indicator.domain?.[0] ?? 0);
  const hi = $derived(indicator.domain?.[1] ?? indicator.breaks[3] * (indicator.fmt === 'eur' ? 1.4 : 2));
  const x = (v) => Math.max(0, Math.min(200, ((v - lo) / (hi - lo)) * 200));
</script>

<div class="readout" aria-live="polite">
  {#if info}
    <div class="head">
      <div>
        <div class="label">{t(lang, 'map.selected')}</div>
        <div class="name">{info.name}</div>
        <div class="where">{info.mun} · {DISTRICTS[info.dist] ?? ''}</div>
      </div>
      <button type="button" onclick={() => (link.state.selected = null)} aria-label={t(lang, 'map.clear')}>✕</button>
    </div>
    {#if info.show}
      {#if info.raw != null}<div class="label est">{t(lang, 'map.estimated')}</div>{/if}
      <div class="value">{fmt(info.v)}</div>
      {#if info.ciLo != null}<div class="ci">{t(lang, 'map.ci', { lo: fmt(info.ciLo), hi: fmt(info.ciHi) })}</div>{/if}
      <svg class="bar" viewBox="0 0 200 18" preserveAspectRatio="none" aria-hidden="true">
        <rect x="0" y="6" width="200" height="6" class="track" />
        {#if info.ciLo != null}<rect x={x(info.ciLo)} y="4" width={Math.max(1, x(info.ciHi) - x(info.ciLo))} height="10" class="ci-band" />{/if}
        <rect x="0" y="6" width={x(info.v)} height="6" class="fill" />
        {#if info.munShare != null}<line x1={x(info.munShare)} x2={x(info.munShare)} y1="1" y2="17" class="tick" />{/if}
        <line x1={x(info.pt)} x2={x(info.pt)} y1="1" y2="17" class="tick pt" />
      </svg>
      <div class="cmp">
        {info.munShare != null ? t(lang, 'map.mun', { mun: fmt(info.munShare), pt: fmt(info.pt) }) : t(lang, 'map.pt', { pt: fmt(info.pt) })}
      </div>
      <div class="n">
        {info.raw != null
          ? t(lang, 'map.observed', { raw: fmt(info.raw), n: t(lang, `ind.${indicator.code}.n`, { n: int(lang, info.n) }) })
          : t(lang, `ind.${indicator.code}.n`, { n: int(lang, info.n) })}
      </div>
    {:else if info.na}
      <div class="n">{t(lang, `ind.${indicator.code}.na`)}</div>
    {:else}
      <div class="n">{t(lang, `ind.${indicator.code}.thin`, { n: int(lang, info.n) })}</div>
    {/if}
  {:else}
    <p class="empty">{t(lang, 'map.readout.empty')}</p>
  {/if}
</div>

<style>
  .readout { font: 400 0.875rem/1.4 var(--sans); color: var(--ink-2); }
  .head { display: flex; justify-content: space-between; gap: var(--space-2); }
  .label { font: 600 0.6875rem var(--sans); letter-spacing: 0.06em; text-transform: uppercase; }
  .name { font: 600 1.0625rem/1.25 var(--serif); color: var(--ink); margin-top: 2px; }
  button { background: none; border: 0; cursor: pointer; width: 44px; height: 44px; margin: -10px -12px 0 0; font-size: 1rem; }
  .value { font: 700 1.5rem var(--sans); color: var(--ink); margin-top: var(--space-3); font-variant-numeric: tabular-nums; }
  .bar { display: block; width: 100%; height: 18px; margin: 4px 0; }
  .track { fill: var(--grid); }
  .fill { fill: var(--r4); }
  .ci-band { fill: var(--r2); opacity: 0.7; }
  .ci { font-size: 0.8125rem; font-variant-numeric: tabular-nums; }
  .est { margin-top: var(--space-3); }
  .tick { stroke: var(--ink-2); stroke-width: 1.5; vector-effect: non-scaling-stroke; }
  .tick.pt { stroke: var(--ink); stroke-dasharray: 2 2; }
  .cmp { font-variant-numeric: tabular-nums; }
  .empty { margin: 0; }
</style>
