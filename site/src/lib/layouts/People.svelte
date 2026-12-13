<script>
  // The people chapter: where older people and overcrowded households live (the map), whether they live in the
  // parishes with the weakest homes more than other residents, and the page's limits. Each section is a short text
  // (people.s<i>) followed by its figure; then people unable to keep their home warm (Eurostat, Portugal and EU27). Every number comes from the facts files and figure tables.
  import { t, tr, num } from '#lib/i18n/index.js';
  import { inGroup } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import { href } from '#lib/routes.js';
  import Dots from '#lib/charts/Dots.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  import OnPage from '#lib/ui/OnPage.svelte';
  import Lines from '#lib/charts/Lines.svelte';
  let { data, lang, vars } = $props();
  const P = $derived(data.people);
  const ratio = (v) => num(lang, v, 2);

  // The worst fifth of parishes for each indicator, ratio of the group's share to the residents' share
  const REP = ['glass_single', 'any_weak_high', 'i23_wall_high', 'heat_risk'];
  const repRows = (k) => REP.map((i) => P.rep.find((r) => r.indicator === i)).map((r) => ({
    label: t(lang, `ind.${r.indicator}.name`), value: +r[`ratio ${k}`], lo: +r[`ratio ${k} low`], hi: +r[`ratio ${k} high`]
  }));
  const repDomain = $derived.by(() => {
    const all = [...repRows('over 65'), ...repRows('overcrowded')];
    return [Math.min(0.8, ...all.map((r) => r.lo)), Math.max(1.3, ...all.map((r) => r.hi))];
  });
  const S = (i) => tr(lang, `people.s${i}`, vars);
  // the page's sections: id (stable across languages) and number of its heading and text keys
  const IDS = { 1: 'map', 2: 'weakest', 3: 'limits' };
  const onpage = $derived([{ id: 'warm', label: t(lang, 'people.warm.h') },
                           ...Object.entries(IDS).map(([i, id]) => ({ id, label: t(lang, `people.s${i}.h`) }))]);
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'people.kicker')}</p>
  <h1>{t(lang, 'people.title')}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, 'people.standfirst', vars)} /></p>
</header>

<OnPage {lang} items={onpage} />

{#snippet section(i)}
  <section class="col text">
    <h2 id={IDS[i]}>{t(lang, `people.s${i}.h`)}</h2>
    <p><Rich {lang} text={S(i)} /></p>
  </section>
{/snippet}

<!-- national context first: the survey has no values by region or parish, the rest of the page compares parishes -->
<section class="col text">
  <h2 id="warm">{t(lang, 'people.warm.h')}</h2>
  <p><Rich {lang} text={tr(lang, 'people.warm', vars)} /></p>
</section>
<Figure {lang} id="fig-cold" title={t(lang, 'cold.chart.title')} subtitle={t(lang, 'cold.chart.sub')} ramp="people" wide={false}
        source={t(lang, 'cold.chart.source')} notes={[t(lang, 'cold.chart.note')]} method={href('metodo', lang, '#people')}>
  <Lines {lang} x={P.cold.map((r) => r.year)}
         series={[{ name: t(lang, 'cold.chart.pt'), values: P.cold.map((r) => +r.PT), cls: 'a' }, { name: t(lang, 'cold.chart.eu'), values: P.cold.map((r) => +r.EU27), cls: 'b' }]} />
</Figure>

{@render section(1)}
<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={inGroup('people')}
           source={t(lang, 'fig.source.people', vars)} notes={[t(lang, 'people.fig.note'), t(lang, 'fig.note.azores.people')]} />

{@render section(2)}
<Figure {lang} id="fig-weakest" title={t(lang, 'people.f5.title')} subtitle={t(lang, 'people.f5.sub', vars)} ramp="people" wide={false}
        source={t(lang, 'people.src', vars)} notes={[t(lang, 'people.f5.climate'), t(lang, 'people.f5.note'), t(lang, 'people.fig.note')]} method={href('metodo', lang, '#people')}>
  <h3 class="sub-h">{t(lang, 'people.f5.over65')}</h3>
  <Dots rows={repRows('over 65')} fmt={ratio} ref={1} refLabel={t(lang, 'people.f5.ref')} domain={repDomain} caption={t(lang, 'people.f5.over65')} />
  <h3 class="sub-h">{t(lang, 'people.f5.overcrowded')}</h3>
  <Dots rows={repRows('overcrowded')} fmt={ratio} ref={1} refLabel={t(lang, 'people.f5.ref')} domain={repDomain} caption={t(lang, 'people.f5.overcrowded')} />
</Figure>

{@render section(3)}

<style>
  .text h2 { margin: var(--space-7) 0 var(--space-3); font: 800 1.5rem/1.15 var(--sans); letter-spacing: -0.01em; scroll-margin-top: var(--space-5); }
  .text p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
  .sub-h { margin: var(--space-5) 0 var(--space-2); font: 800 0.9375rem/1.3 var(--sans); }
  .sub-h:first-child { margin-top: 0; }
</style>
