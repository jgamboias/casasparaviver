<script>
  // The selected parish (or, on município maps, its município), with the município and Portugal for comparison.
  // Every number says what it is: the value on the map, its likely range and why it may
  // differ from the parish's own certificates.
  import { t, int, value, num } from '#lib/i18n/index.js';
  import { DISTRICTS } from '#lib/indicators.js';
  import { loadGeo, loadValues } from './mapdata.js';
  import ClassChart from '#lib/charts/ClassChart.svelte';
  const CLASSES = ['A+', 'A', 'B', 'B-', 'C', 'D', 'E', 'F'];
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
    const [v, n, show, ciLo, ciHi, na, raw, homes] = vals.p[code];
    return { ...p, v, n, show, ciLo, ciHi, na, raw, homes, munShare: vals.mun?.[code.slice(0, 4)], pt: vals.pt, slope: vals.slope?.[code.slice(0, 4)], classDist: vals.dist?.[code.slice(0, 4)] };
  });
  const fmt = (x) => value(lang, indicator, x);
  const nTxt = (n) => int(lang, n);
  // Bar position on the indicator's own scale; open-ended scales run to twice the last break.
  const lo = $derived(indicator.bar?.[0] ?? indicator.domain?.[0] ?? 0);
  const hi = $derived(indicator.bar?.[1] ?? indicator.domain?.[1] ?? indicator.breaks[3] * (indicator.fmt === 'eur' ? 1.4 : 2));
  const x = (v) => Math.max(0, Math.min(100, ((v - lo) / (hi - lo)) * 100)); // % of the bar
  // The bar is the map's own five classes, laid on the indicator's scale.
  const segs = $derived.by(() => {
    const e = [lo, ...indicator.breaks, hi];
    return [0, 1, 2, 3, 4].map((b) => ({ b: indicator.reverse ? 4 - b : b, a: x(e[b]), z: x(Math.max(e[b], e[b + 1])) }));
  });
  const tick = (v) => value(lang, indicator, v, { short: true });
  // "+8 points above expected" for the age-compared maps
  const ppSentence = (v) => {
    const pts = Math.round(Math.abs(v) * 100);
    return pts === 0 ? t(lang, 'map.pp.zero') : t(lang, v > 0 ? 'map.pp.above' : 'map.pp.below', { n: int(lang, pts) });
  };
  // The map value is pulled toward the município (or zero) when certificates are few: say so when it shows (≥ 3 points).
  const shrunk = $derived(info?.raw != null && Math.abs(info.raw - info.v) >= 0.03);
  // homes lived in, rounded: to 10 below 1,000, to 100 above
  const approx = (h) => int(lang, h < 1000 ? Math.round(h / 10) * 10 : Math.round(h / 100) * 100);
  const signed = (v) => `${v > 0 ? '+' : ''}${num(lang, v, 1)}`;
</script>

<div class="readout">
  {#if info}
    <div class="head">
      <div class="label">{t(lang, munLevel ? 'fig.table.municipality' : 'map.selected')}</div>
      <button type="button" onclick={() => (link.state.selected = null)} aria-label={t(lang, 'map.clear')}>✕</button>
    </div>
    <div class="body">
    <div aria-live="polite">
      <div class="name">{munLevel ? info.mun : info.name}</div>
      <div class="where">{munLevel ? DISTRICTS[info.dist] ?? '' : `${info.mun} · ${DISTRICTS[info.dist] ?? ''}`}</div>
    </div>
    {#if info.show && munLevel}
      <div class="value" aria-live="polite">{fmt(info.v)}</div>
      {#if indicator.what}<div class="what">{t(lang, `ind.${indicator.code}.what`)}</div>{/if}
      {#if info.slope}<div class="n">{t(lang, 'map.trend.slope', { v: signed(info.slope[0]), lo: signed(info.slope[1]), hi: signed(info.slope[2]) })}</div>{/if}
      {#if info.pt != null}<div class="n">{t(lang, 'map.pt', { pt: fmt(info.pt) })}</div>{/if}
      <div class="n">{t(lang, `ind.${indicator.code}.n`, { n: nTxt(info.n) })}</div>
      {#if info.classDist}
        {@const total = info.classDist.reduce((a, b) => a + b, 0)}
        <div class="dist">
          <div class="label">{t(lang, `ind.${indicator.code}.dist`)}</div>
          <ClassChart {lang} compact rows={CLASSES.map((c, i) => ({ c, v: info.classDist[i] / total, n: info.classDist[i] }))}
                      caption={t(lang, `ind.${indicator.code}.dist`)} />
        </div>
      {/if}
    {:else if info.show}
      <div aria-live="polite">
        {#if info.raw != null}<div class="label est">{t(lang, 'map.estimated')}</div>{/if}
        <div class="value">{fmt(info.v)}{#if indicator.unit}<span class="unit">{' '}{t(lang, indicator.unit)}</span>{/if}</div>
        {#if indicator.fmt === 'pp'}<div class="pp">{ppSentence(info.v)}</div>{/if}
        {#if info.homes != null}<div class="homes">{t(lang, `ind.${indicator.code}.homes`, { n: approx(info.homes) })}</div>{/if}
      </div>
      {#if info.ciLo != null}
        <div class="ci">{t(lang, 'map.ci', { lo: fmt(info.ciLo), hi: fmt(info.ciHi) })}</div>
        <div class="help">
          {t(lang, 'map.ci.note', { n: nTxt(info.n) })}
          {#if indicator.fmt === 'pp' && info.ciLo < 0 && info.ciHi > 0} {t(lang, 'map.ci.zero')}{/if}
        </div>
      {/if}
      <div class="bar" aria-hidden="true">
        <div class="flag" class:flip={x(info.v) > 62} style:left="{x(info.v)}%"><span>{fmt(info.v)}</span></div>
        <div class="strip">
          {#each segs as g (g.b)}<i class="seg b{g.b}" style:left="{g.a}%" style:width="{g.z - g.a}%"></i>{/each}
          {#if info.ciLo != null}<i class="ci-box" style:left="{x(info.ciLo)}%" style:width="{Math.max(0.5, x(info.ciHi) - x(info.ciLo))}%"></i>{/if}
          {#if info.munShare != null}<i class="tick" style:left="{x(info.munShare)}%"></i>{/if}
          <i class="needle" style:left="{x(info.v)}%"></i>
        </div>
        <div class="ends"><span>{tick(lo)}</span><span>{tick(hi)}{lo >= 0 && indicator.domain?.[1] == null ? '+' : ''}</span></div>
        {#if info.pt != null}<div class="flag pt" class:flip={x(info.pt) > 62} style:left="{x(info.pt)}%"><span>{t(lang, 'map.tick.pt')}</span></div>{/if}
      </div>
      <div class="key" aria-hidden="true">
        <span><i class="k needle"></i>{t(lang, 'map.bar.value')}</span>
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
    {:else if info.na}
      <div class="n">{t(lang, `ind.${indicator.code}.na`)}</div>
    {:else}
      <div class="n">{t(lang, `ind.${indicator.code}.thin`, { n: nTxt(info.n) })}</div>
    {/if}
    </div>
  {:else}
    <p class="empty"><span class="mouse">{t(lang, munLevel ? 'map.readout.empty.mun' : 'map.readout.empty')}</span><span class="touch">{t(lang, 'map.readout.touch')}</span></p>
  {/if}
</div>

<style>
  .readout { font: 400 0.875rem/1.4 var(--sans); color: var(--ink-2); }
  .readout:has(.head) { border: var(--rule); background: var(--paper); }
  .head {
    display: flex; justify-content: space-between; align-items: center; gap: var(--space-2);
    background: var(--ink); color: var(--paper); padding: 0 0 0 var(--space-4); min-height: 40px;
  }
  .label { font: 800 0.75rem var(--sans); letter-spacing: 0.06em; text-transform: uppercase; }
  .head .label { color: var(--paper); }
  .body { padding: var(--space-4); }
  .name { font: 850 1.5rem/1.05 var(--sans); letter-spacing: -0.02em; color: var(--ink); text-wrap: balance; }
  .where { margin-top: 4px; }
  button { background: none; border: 0; cursor: pointer; width: 44px; height: 40px; font: 800 1rem var(--sans); color: var(--paper); }
  .what { font: 700 0.9375rem/1.35 var(--sans); color: var(--ink); margin-top: var(--space-1); }
  .value { font: 900 var(--fs-figure)/1 var(--sans); letter-spacing: -0.04em; color: var(--ink); margin-top: var(--space-3); font-variant-numeric: tabular-nums; }
  .unit { font: 500 0.875rem var(--sans); letter-spacing: 0; color: var(--ink-2); }
  .pp, .homes { color: var(--ink); margin-top: 4px; }
  /* the bar: the map's classes, a black needle and flag for the value, a grey flag below for Portugal */
  .bar { position: relative; margin: var(--space-6) 0 0; padding-bottom: 30px; }
  .strip { position: relative; height: 14px; }
  .seg { position: absolute; top: 0; bottom: 0; }
  .seg.b0 { background: var(--r1); } .seg.b1 { background: var(--r2); } .seg.b2 { background: var(--r3); }
  .seg.b3 { background: var(--r4); } .seg.b4 { background: var(--r5); }
  .ci-box { position: absolute; top: -4px; bottom: -4px; border: 2px dashed var(--ink); }
  .tick { position: absolute; top: -3px; bottom: -3px; width: 0; border-left: 2px solid var(--ink-2); transform: translateX(-1px); }
  .needle { position: absolute; top: -10px; bottom: -3px; width: 0; border-left: 3px solid var(--ink); transform: translateX(-1.5px); }
  .flag { position: absolute; transform: translateX(-1.5px); }
  .bar > .flag:first-child { bottom: auto; top: -32px; }
  .flag span {
    display: inline-block; white-space: nowrap; padding: 3px 18px 3px 7px;
    font: 850 0.8125rem/1.2 var(--sans); font-variant-numeric: tabular-nums; background: var(--ink); color: var(--paper);
    clip-path: polygon(0 0, calc(100% - 9px) 0, 100% 50%, calc(100% - 9px) 100%, 0 100%);
  }
  .flag.pt { top: 34px; bottom: auto; }
  .flag.pt::before { content: ''; position: absolute; left: 0; bottom: 100%; height: 20px; border-left: 2px solid var(--ink-2); }
  .flag.pt span { background: var(--ink-2); color: var(--paper); font-weight: 700; }
  /* flags near the right end point left instead */
  .flag.flip { transform: translateX(calc(-100% + 1.5px)); }
  .flag.flip span { padding: 3px 7px 3px 18px; clip-path: polygon(9px 0, 100% 0, 100% 100%, 9px 100%, 0 50%); }
  .flag.pt.flip::before { left: auto; right: 0; }
  .ends { display: flex; justify-content: space-between; margin-top: 4px; font: 500 0.6875rem var(--sans); font-variant-numeric: tabular-nums; }
  .ci { font-size: 0.8125rem; color: var(--ink); font-variant-numeric: tabular-nums; margin-top: var(--space-2); }
  .help { font-size: 0.75rem; }
  .est { margin-top: var(--space-4); color: var(--ink-2); }
  .key { display: flex; flex-wrap: wrap; gap: 2px var(--space-3); font-size: 0.75rem; margin: var(--space-2) 0 var(--space-3); }
  .key span { display: inline-flex; align-items: center; gap: 5px; }
  .sw.band { display: inline-block; width: 14px; height: 10px; border: 2px dashed var(--ink); }
  .k { display: inline-block; width: 0; height: 12px; border-left: 2px solid var(--ink-2); }
  .k.needle { border-left: 3px solid var(--ink); }
  .k.pt { border-left: 2px solid var(--ink-2); height: 8px; }
  .dist { margin-top: var(--space-4); border-top: 1px solid var(--grid); padding-top: var(--space-3); }
  .dist .label { margin-bottom: var(--space-2); color: var(--ink); }
  .cmp { font-variant-numeric: tabular-nums; color: var(--ink); border-top: 1px solid var(--grid); padding-top: var(--space-2); }
  .n { margin-top: var(--space-1); }
  .note { margin-top: var(--space-2); }
  .empty { margin: 0; padding: var(--space-4); border: 2px dashed var(--axis); font-weight: 500; }
  .touch { display: none; }
  @media (pointer: coarse) { .mouse { display: none; } .touch { display: inline; } }
</style>
