<script>
  // The selected parish (or, on município maps, its município), with the município and Portugal for comparison
  // (site-proposal.md §2.3). Every number says what it is: the value on the map, its likely range and why it may
  // differ from the parish's own certificates.
  import { t, int, value, num } from '#lib/i18n/index.js';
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
  const munLevel = $derived(indicator.level === 'mun');
  const info = $derived.by(() => {
    const code = link.state.selected;
    if (!code || !geo || !vals || !vals.p[code]) return null;
    const p = geo.parishes.find((x) => x.code === code);
    const [v, n, show, ciLo, ciHi, na, raw] = vals.p[code];
    return { ...p, v, n, show, ciLo, ciHi, na, raw, munShare: vals.mun?.[code.slice(0, 4)], pt: vals.pt, slope: vals.slope?.[code.slice(0, 4)] };
  });
  const fmt = (x) => value(lang, indicator, x);
  const nTxt = (n) => int(lang, n);
  const madeira = $derived(indicator.madeira && info && (info.dist === '31' || info.dist === '32'));
  // Bar position on the indicator's own scale; open-ended scales run to twice the last break.
  const lo = $derived(indicator.bar?.[0] ?? indicator.domain?.[0] ?? 0);
  const hi = $derived(indicator.bar?.[1] ?? indicator.domain?.[1] ?? indicator.breaks[3] * (indicator.fmt === 'eur' ? 1.4 : 2));
  const x = (v) => Math.max(0, Math.min(200, ((v - lo) / (hi - lo)) * 200));
  const zero = $derived(lo < 0 ? x(0) : 0); // diverging scales fill from zero
  const tick = (v) => value(lang, indicator, v, { short: true });
  // "+8 points above expected" for the age-compared maps
  const ppSentence = (v) => {
    const pts = Math.round(Math.abs(v) * 100);
    return pts === 0 ? t(lang, 'map.pp.zero') : t(lang, v > 0 ? 'map.pp.above' : 'map.pp.below', { n: int(lang, pts) });
  };
  // The map value is pulled toward the município (or zero) when certificates are few: say so when it shows (≥ 3 points).
  const shrunk = $derived(info?.raw != null && Math.abs(info.raw - info.v) >= 0.03);
  const signed = (v) => `${v > 0 ? '+' : ''}${num(lang, v, 1)}`;
</script>

<div class="readout">
  {#if info}
    <div class="head">
      <div aria-live="polite">
        <div class="label">{t(lang, munLevel ? 'fig.table.municipality' : 'map.selected')}</div>
        <div class="name">{munLevel ? info.mun : info.name}</div>
        <div class="where">{munLevel ? DISTRICTS[info.dist] ?? '' : `${info.mun} · ${DISTRICTS[info.dist] ?? ''}`}</div>
      </div>
      <button type="button" onclick={() => (link.state.selected = null)} aria-label={t(lang, 'map.clear')}>✕</button>
    </div>
    {#if info.show && munLevel}
      <div class="value" aria-live="polite">{fmt(info.v)}</div>
      {#if info.slope}<div class="n">{t(lang, 'map.trend.slope', { v: signed(info.slope[0]), lo: signed(info.slope[1]), hi: signed(info.slope[2]) })}</div>{/if}
      <div class="n">{t(lang, `ind.${indicator.code}.n`, { n: nTxt(info.n) })}</div>
    {:else if info.show}
      <div aria-live="polite">
        {#if info.raw != null}<div class="label est">{t(lang, 'map.estimated')}</div>{/if}
        <div class="value">{fmt(info.v)}{#if indicator.unit}<span class="unit"> {t(lang, indicator.unit)}</span>{/if}</div>
        {#if indicator.fmt === 'pp'}<div class="pp">{ppSentence(info.v)}</div>{/if}
      </div>
      {#if info.ciLo != null}
        <div class="ci">{t(lang, 'map.ci', { lo: fmt(info.ciLo), hi: fmt(info.ciHi) })}</div>
        <div class="help">
          {t(lang, 'map.ci.note', { n: nTxt(info.n) })}
          {#if indicator.fmt === 'pp' && info.ciLo < 0 && info.ciHi > 0} {t(lang, 'map.ci.zero')}{/if}
        </div>
      {/if}
      <svg class="bar" viewBox="0 0 200 18" preserveAspectRatio="none" aria-hidden="true">
        <rect x="0" y="6" width="200" height="6" class="track" />
        {#if info.ciLo != null}<rect x={x(info.ciLo)} y="4" width={Math.max(1, x(info.ciHi) - x(info.ciLo))} height="10" class="ci-band" />{/if}
        <rect x={Math.min(zero, x(info.v))} y="6" width={Math.abs(x(info.v) - zero)} height="6" class="fill" />
        {#if info.munShare != null}<line x1={x(info.munShare)} x2={x(info.munShare)} y1="1" y2="17" class="tick" />{/if}
        {#if info.pt != null}<line x1={x(info.pt)} x2={x(info.pt)} y1="1" y2="17" class="tick pt" />{/if}
      </svg>
      <div class="ends" aria-hidden="true"><span>{tick(lo)}</span><span>{tick(hi)}{lo >= 0 && indicator.domain?.[1] == null ? '+' : ''}</span></div>
      <div class="key" aria-hidden="true">
        <span><i class="sw fill"></i>{t(lang, 'map.bar.value')}</span>
        {#if info.ciLo != null}<span><i class="sw band"></i>{t(lang, 'map.bar.ci')}</span>{/if}
        {#if info.munShare != null}<span><i class="k"></i>{t(lang, 'map.tick.mun')}</span>{/if}
        {#if info.pt != null}<span><i class="k pt"></i>{t(lang, 'map.tick.pt')}</span>{/if}
      </div>
      <div class="cmp">
        {#if info.pt == null}
          {#if info.munShare != null}{t(lang, 'map.mun.only', { mun: fmt(info.munShare) })}{/if}
        {:else}
          {info.munShare != null ? t(lang, 'map.mun', { mun: fmt(info.munShare), pt: fmt(info.pt) }) : t(lang, 'map.pt', { pt: fmt(info.pt) })}
        {/if}
      </div>
      <div class="n">
        {info.raw != null
          ? t(lang, 'map.observed', { raw: fmt(info.raw), n: t(lang, `ind.${indicator.code}.n`, { n: nTxt(info.n) }) })
          : t(lang, `ind.${indicator.code}.n`, { n: nTxt(info.n) })}
      </div>
      {#if shrunk}
        <div class="n note">
          {indicator.fmt === 'pp' ? t(lang, 'map.shrunk.resid', { n: nTxt(info.n) })
            : t(lang, 'map.shrunk', { n: nTxt(info.n), mun: info.munShare != null ? fmt(info.munShare) : '–' })}
        </div>
      {/if}
      {#if madeira}<div class="n note">{t(lang, 'map.note.madeira_walls')}</div>{/if}
    {:else if info.na}
      <div class="n">{t(lang, `ind.${indicator.code}.na`)}</div>
    {:else}
      <div class="n">{t(lang, `ind.${indicator.code}.thin`, { n: nTxt(info.n) })}</div>
    {/if}
  {:else}
    <p class="empty"><span class="mouse">{t(lang, 'map.readout.empty')}</span><span class="touch">{t(lang, 'map.readout.touch')}</span></p>
  {/if}
</div>

<style>
  .readout { font: 400 0.875rem/1.4 var(--sans); color: var(--ink-2); }
  .head { display: flex; justify-content: space-between; gap: var(--space-2); }
  .label { font: 600 0.6875rem var(--sans); letter-spacing: 0.06em; text-transform: uppercase; }
  .name { font: 600 1.0625rem/1.25 var(--serif); color: var(--ink); margin-top: 2px; }
  button { background: none; border: 0; cursor: pointer; width: 44px; height: 44px; margin: -10px -12px 0 0; font-size: 1rem; color: var(--ink); }
  .value { font: 700 1.5rem var(--sans); color: var(--ink); margin-top: var(--space-1); font-variant-numeric: tabular-nums; }
  .unit { font: 400 0.875rem var(--sans); color: var(--ink-2); }
  .pp { color: var(--ink); }
  .bar { display: block; width: 100%; height: 18px; margin: 6px 0 0; }
  .track { fill: var(--grid); }
  .fill { fill: var(--r4); }
  .ci-band { fill: var(--r2); opacity: 0.7; }
  .ci { font-size: 0.8125rem; color: var(--ink); font-variant-numeric: tabular-nums; margin-top: 2px; }
  .help { font-size: 0.75rem; }
  .est { margin-top: var(--space-3); }
  .tick { stroke: var(--ink-2); stroke-width: 1.5; vector-effect: non-scaling-stroke; }
  .tick.pt { stroke: var(--ink); stroke-dasharray: 2 2; }
  .ends { display: flex; justify-content: space-between; font-size: 0.6875rem; font-variant-numeric: tabular-nums; }
  .key { display: flex; flex-wrap: wrap; gap: 2px var(--space-3); font-size: 0.75rem; margin: 2px 0 4px; }
  .key span { display: inline-flex; align-items: center; gap: 4px; }
  .sw { display: inline-block; width: 12px; height: 6px; }
  .sw.fill { background: var(--r4); }
  .sw.band { background: var(--r2); opacity: 0.7; height: 10px; }
  .k { display: inline-block; width: 0; height: 12px; border-left: 1.5px solid var(--ink-2); }
  .k.pt { border-left: 1.5px dashed var(--ink); }
  .cmp { font-variant-numeric: tabular-nums; }
  .note { margin-top: var(--space-2); }
  .empty { margin: 0; }
  .touch { display: none; }
  @media (pointer: coarse) { .mouse { display: none; } .touch { display: inline; } }
</style>
