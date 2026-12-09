<script>
  import { t, tr, pct } from '#lib/i18n/index.js';
  import Rich from '#lib/ui/Rich.svelte';
  import Q1B from '#lib/figures/Q1B.svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import Cols from '#lib/charts/Cols.svelte';
  import Scatter from '#lib/charts/Scatter.svelte';
  let { data, lang, vars } = $props();
  // Houses or flats: the share of certificates with a weak element, by age group, for whole buildings and for units
  // under horizontal property (figures/q2_type_period.csv)
  const groups = $derived(t(lang, 'home.mini.groups').split('|'));
  const SERIES = [['house', 'k2'], ['flat_broad', 'k1']];
  const typeRows = $derived.by(() => {
    const rows = data.types ?? [];
    const arch = [...new Set(rows.map((r) => r.archetype))].sort();
    return arch.map((a, i) => ({ label: groups[i], values: SERIES.map(([s]) => +rows.find((r) => r.archetype === a && r.type === s).share) }));
  });
  const series = $derived(SERIES.map(([s, cls]) => ({ name: t(lang, `types.${s}`), cls })));
  // Renters or owners: weak elements by fifth of homes lived in, ranked on the parish's rented share (q6_rented_fifths.csv)
  const rentRows = $derived((data.rented ?? []).map((r) => ({
    label: `${pct(lang, +r.rented_min)}–${pct(lang, +r.rented_max)}`, values: [+r.glass_single, +r.any_weak_high] })));
  const rentSeries = $derived([{ name: t(lang, 'rented.chart.glass'), cls: 'k2' }, { name: t(lang, 'rented.chart.any'), cls: 'k1' }]);
  // Rents: one dot per município with a published rent (q6_market.csv); the largest cities named
  const NAMED = new Set(['1106', '1312', '1105', '3103', '0603']);
  const marketPts = $derived((data.market ?? []).map((r) => ({ x: +r.poor, y: +r.rent_m2, label: r.name, show: NAMED.has(r.mun_code) })));
  const eur = (v) => `${new Intl.NumberFormat(lang === 'en' ? 'en-GB' : 'pt-PT', { maximumFractionDigits: 1 }).format(v)} €`;
  const pc = (v) => pct(lang, v);
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'indicators.kicker')}</p>
  <h1>{t(lang, 'indicators.title')}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, 'indicators.standfirst', vars)} /></p>
</header>

<Q1B {lang} version={data.version ?? ''} facts={data.facts} {vars} />

{#if typeRows.length}
  <Figure {lang} title={t(lang, 'types.chart.title')} subtitle={t(lang, 'types.chart.sub', vars)} wide={false}
          source={t(lang, 'fig.source.sce', vars)} notes={[t(lang, 'types.chart.note', vars)]}>
    <Cols {lang} rows={typeRows} {series} caption={t(lang, 'types.chart.title')} />
  </Figure>
  <section class="col">
    <p class="headline"><Rich {lang} text={tr(lang, 'types.headline', vars)} /></p>
  </section>
{/if}

{#if rentRows.length}
  <Figure {lang} title={t(lang, 'rented.chart.title')} subtitle={t(lang, 'rented.chart.sub', vars)} wide={false}
          source={t(lang, 'rented.chart.source', vars)} notes={[t(lang, 'rented.chart.note', vars)]}>
    <Cols {lang} rows={rentRows} series={rentSeries} caption={t(lang, 'rented.chart.title')} />
  </Figure>
  <section class="col">
    <p class="headline"><Rich {lang} text={tr(lang, 'rented.headline', vars)} /></p>
  </section>
{/if}

{#if marketPts.length}
  <Figure {lang} title={t(lang, 'market.chart.title', vars)} subtitle={t(lang, 'market.chart.sub', vars)} wide={false}
          source={t(lang, 'market.chart.source', vars)} notes={[t(lang, 'market.chart.note', vars)]}>
    <Scatter points={marketPts} xFmt={pc} yFmt={eur} xAxis={t(lang, 'market.chart.x')} yAxis={t(lang, 'market.chart.y')}
             caption={t(lang, 'market.chart.title', vars)} />
  </Figure>
  <section class="col">
    <p class="headline"><Rich {lang} text={tr(lang, 'market.headline', vars)} /></p>
  </section>
{/if}

<style>
  .headline { margin: 0; font: 400 1.0625rem/1.6 var(--serif); }
  section.col + :global(figure) { margin-top: var(--space-8); }
</style>
