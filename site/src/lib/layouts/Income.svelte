<script>
  // The income chapter: income by parish (the map), then homes, residents and renovation of old homes by income tenth,
  // and the page's limits; renters and rents are on the renting sub-page. Each section is a short text followed by its figure. Every number comes from
  // the facts files and figure tables.
  import { t, tr, pct } from '#lib/i18n/index.js';
  import { inGroup } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import { href } from '#lib/routes.js';
  import Lines from '#lib/charts/Lines.svelte';
  import Scatter from '#lib/charts/Scatter.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  import OnPage from '#lib/ui/OnPage.svelte';
  let { data, lang, vars } = $props();
  const I = $derived(data.income);
  const tenths = $derived(I.tenths.map((r) => r.decile));
  const col = (k) => I.tenths.map((r) => +r[k]);
  const axis = $derived(t(lang, 'income.tenth.axis'));
  const ser = (k, cls) => ({ name: t(lang, `income.f.${k}`), values: col(k), cls });
  // the page's sections: id (stable across languages), heading and text keys
  const S = [['map', 1], ['homes', 2], ['groups', 3], ['renovation', 4]];
  const onpage = $derived([...S.map(([id, i]) => ({ id, label: t(lang, `income.s${i}.h`) })),
                           { id: 'classes', label: t(lang, 'income.classes.h') }, { id: 'limits', label: t(lang, 'income.s7.h') },
                           { id: 'rent', label: t(lang, 'nav.rent'), href: href('arrendamento', lang) }]);
  // income against the share of E/F certificates, one dot per município: area by certificates, colour by NUTS II
  // region; named: the four highest incomes and the three highest E/F shares
  // (an array, not an object: keys such as '11' and '15' would be reordered as numbers)
  const REGIONS = [['11', '#257de0'], ['19', '#00b894'], ['1D', '#9b6dd6'], ['1A', 'var(--ink)'], ['1B', '#8a8a8a'], ['1C', '#f47230'], ['15', '#d2232a'], ['30', '#c6a000']];
  const REGION = Object.fromEntries(REGIONS);
  const classPts = $derived.by(() => {
    const rows = I.classes;
    const maxN = Math.max(...rows.map((r) => r.n));
    const top = (k, dir, n) => [...rows].sort((a, b) => dir * (b[k] - a[k])).slice(0, n).map((r) => r.code);
    const named = new Set([...top('income', 1, 4), ...top('poor', 1, 3)]);
    return rows.map((r) => ({ x: r.income, y: r.poor, label: r.name, show: named.has(r.code), r: 2 + 14 * Math.sqrt(r.n / maxN), color: REGION[r.region] }));
  });
  const classKey = $derived(REGIONS.map(([k, color]) => ({ name: t(lang, `region.${k}`), color })));
  const eur = (v) => `${new Intl.NumberFormat(lang === 'en' ? 'en-GB' : 'pt-PT', { maximumFractionDigits: 0, useGrouping: 'always' }).format(v)} €`;
  const src = $derived({ census: t(lang, 'income.src.census'), tenths: t(lang, 'income.src.tenths', vars) });

</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'income.kicker')}</p>
  <h1>{t(lang, 'income.title')}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, 'income.standfirst', vars)} /></p>
</header>

<OnPage {lang} items={onpage} />

{#snippet section(id, h, text)}
  <section class="col text">
    <h2 {id}>{t(lang, h)}</h2>
    {#if text}<p><Rich {lang} text={tr(lang, text, vars)} /></p>{/if}
  </section>
{/snippet}

{@render section('map', 'income.s1.h', 'income.s1')}
<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={inGroup('income')}
           source={t(lang, 'fig.source.income', vars)} notes={[t(lang, 'income.fig.note'), t(lang, 'fig.note.azores.people')]} />

{@render section('homes', 'income.s2.h', 'income.s2')}
<Figure {lang} id="fig-homes" title={t(lang, 'income.f2.title')} subtitle={t(lang, 'income.f2.sub', vars)} ramp="people" wide={false}
        source={src.tenths} notes={[t(lang, 'income.f2.note', vars), t(lang, 'income.fig.note')]} method={href('metodo', lang, '#people')}>
  <Lines {lang} x={tenths} {axis} series={[ser('homes_glass_single', 'a'), ser('glass_single', 'b')]} />
</Figure>

{@render section('groups', 'income.s3.h', 'income.s3')}
<Figure {lang} id="fig-groups" title={t(lang, 'income.f4.title')} subtitle={t(lang, 'income.f4.sub', vars)} ramp="people" wide={false}
        source={src.census} notes={[t(lang, 'income.fig.note')]} method={href('metodo', lang, '#people')}>
  <Lines {lang} x={tenths} {axis} series={[ser('over65_share', 'a'), ser('rented_share', 'b'), ser('overcrowded_share', 'c')]} />
</Figure>

{@render section('renovation', 'income.s4.h', 'income.s4')}
<Figure {lang} id="fig-renovation" title={t(lang, 'income.f3.title')} subtitle={t(lang, 'income.f3.sub', vars)} ramp="people" wide={false}
        source={src.tenths} notes={[t(lang, 'income.f3.note', vars), t(lang, 'income.fig.note')]} method={href('metodo', lang, '#people')}>
  <Lines {lang} x={tenths} {axis} series={[ser('old_upgraded_glass', 'a'), ser('old_upgraded_roof', 'b')]} />
</Figure>

{@render section('classes', 'income.classes.h', null)}
<Figure {lang} id="fig-classes" title={t(lang, 'income.classes.title')} subtitle={t(lang, 'income.classes.sub', vars)} wide={false}
        source={t(lang, 'income.classes.source', vars)} notes={[t(lang, 'income.classes.note')]}>
  <Scatter points={classPts} xFmt={eur} yFmt={(v) => pct(lang, v)} xAxis={t(lang, 'income.classes.x')} yAxis={t(lang, 'income.classes.y')}
           key={classKey} keyLabel={t(lang, 'income.classes.key')} height={380} caption={t(lang, 'income.classes.title')} />
</Figure>

<section class="col text">
  <p class="see"><Rich {lang} text={tr(lang, 'income.rent', vars)} /> <a href={href('arrendamento', lang)}>{t(lang, 'rent.kicker').split(' · ').pop()} →</a></p>
</section>

{@render section('limits', 'income.s7.h', 'income.s7')}

<style>
  .text h2 { margin: var(--space-7) 0 var(--space-3); font: 800 1.5rem/1.15 var(--sans); letter-spacing: -0.01em; }
  .text p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
  .text h2 { scroll-margin-top: var(--space-5); }
  .see { margin-top: var(--space-7) !important; padding: var(--space-4) var(--space-5); background: var(--surface-tint); }
  .see a { font-weight: 800; }
</style>
