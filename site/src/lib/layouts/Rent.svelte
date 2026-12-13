<script>
  // The renting sub-page of "Os rendimentos": weak elements in parishes with more rented homes, then rents against
  // the share of E and F certificates by município, and the page's limits. Every number comes from the facts files
  // and figure tables.
  import { t, tr, pct } from '#lib/i18n/index.js';
  import Figure from '#lib/viz/Figure.svelte';
  import { href } from '#lib/routes.js';
  import Cols from '#lib/charts/Cols.svelte';
  import Scatter from '#lib/charts/Scatter.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  import Kicker from '#lib/ui/Kicker.svelte';
  import OnPage from '#lib/ui/OnPage.svelte';
  let { data, lang, vars } = $props();
  const R = $derived(data.rent);
  const pc = (v) => pct(lang, v);
  // weak elements by fifth of homes lived in, ranked on the parish's rented share (q6_rented_fifths.csv)
  const rentRows = $derived(R.rented.map((r) => ({
    label: `${pct(lang, +r.rented_min)}–${pct(lang, +r.rented_max)}`, values: [+r.glass_single, +r.any_weak_high] })));
  const rentSeries = $derived([{ name: t(lang, 'rented.chart.glass'), cls: 'k2' }, { name: t(lang, 'rented.chart.any'), cls: 'k1' }]);
  // one dot per município with a published rent, or sale price, per m² (q6_market.csv); the largest cities named
  const NAMED = new Set(['1106', '1312', '1105', '3103', '0603']);
  let measure = $state('rent'); // 'rent' | 'price'
  const col = $derived(measure === 'rent' ? 'rent_m2' : 'price_m2');
  const marketPts = $derived(R.market.filter((r) => r[col] !== '').map((r) => ({ x: +r.poor, y: +r[col], label: r.name, show: NAMED.has(r.mun_code) })));
  const mk = (k) => (measure === 'rent' ? `market.chart.${k}` : `market.chart.${k}.price`);
  const eur = (v) => `${new Intl.NumberFormat(lang === 'en' ? 'en-GB' : 'pt-PT', { maximumFractionDigits: 1, useGrouping: 'always' }).format(v)} €`;
  const S = [['rented', 1], ['rents', 2], ['limits', 3]];
  const onpage = $derived(S.map(([id, i]) => ({ id, label: t(lang, `rent.s${i}.h`) })));
  const method = $derived(href('metodo', lang, '#rented'));
</script>

<header class="col page-head">
  <Kicker {lang} text={t(lang, 'rent.kicker')} parent={data.route.parent} />
  <h1>{t(lang, 'rent.title')}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, 'rent.standfirst', vars)} /></p>
</header>

<OnPage {lang} items={onpage} />

{#snippet section(id, i, text)}
  <section class="col text">
    <h2 {id}>{t(lang, `rent.s${i}.h`)}</h2>
    <p><Rich {lang} text={tr(lang, text, vars)} /></p>
  </section>
{/snippet}

{@render section('rented', 1, 'rented.headline')}
<Figure {lang} id="fig-rented" title={t(lang, 'rented.chart.title')} subtitle={t(lang, 'rented.chart.sub', vars)} wide={false}
        source={t(lang, 'rented.chart.source', vars)} notes={[t(lang, 'rented.chart.note', vars)]} {method}>
  <Cols {lang} rows={rentRows} series={rentSeries} caption={t(lang, 'rented.chart.title')} />
</Figure>

{@render section('rents', 2, 'market.headline')}
<Figure {lang} id="fig-rents" title={t(lang, mk('title'), vars)} subtitle={t(lang, mk('sub'), vars)} wide={false}
        source={t(lang, 'market.chart.source', vars)} notes={[t(lang, mk('note'), vars)]} {method}>
  {#snippet controls()}
    <div class="views" role="group" aria-labelledby="mk-v">
      <span id="mk-v" class="vl">{t(lang, 'market.view.label')}</span>
      <span class="seg">
        {#each ['rent', 'price'] as v (v)}
          <button type="button" class:on={measure === v} aria-pressed={measure === v} onclick={() => (measure = v)}>{t(lang, `market.view.${v}`)}</button>
        {/each}
      </span>
    </div>
  {/snippet}
  {#key measure}
    <Scatter points={marketPts} xFmt={pc} yFmt={eur} yTip={(v) => `${eur(v)}/m²`} xAxis={t(lang, 'market.chart.x')} yAxis={t(lang, mk('y'))}
             caption={t(lang, mk('title'), vars)} />
  {/key}
</Figure>

{@render section('limits', 3, 'rent.s3')}

<style>
  .text h2 { margin: var(--space-7) 0 var(--space-3); font: 800 1.5rem/1.15 var(--sans); letter-spacing: -0.01em; scroll-margin-top: var(--space-5); }
  .text p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
  .views { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2) var(--space-3); }
  .vl { font: 700 0.8125rem var(--sans); }
  .seg { display: inline-flex; border: 2px solid var(--ink); }
  .seg button { font: 700 0.8125rem var(--sans); padding: 0 14px; min-height: 32px; cursor: pointer; background: var(--paper); border: 0; color: var(--ink); }
  .seg button + button { border-left: 2px solid var(--ink); }
  .seg button.on { background: var(--ink); color: var(--paper); }
  @media (pointer: coarse) { .seg button { min-height: 44px; } }
</style>
