<script>
  // An element's own page (walls, single glazing, roofs): why it matters, the map, its definition; on the glass
  // page also the age chart. Texts use the page's prefix (walls.*, glass.*, roof.*).
  import { t, tr, pct } from '#lib/i18n/index.js';
  import { byCode } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import { href, pages, prefixOf } from '#lib/routes.js';
  import Bars from '#lib/charts/Bars.svelte';
  import ClassChart from '#lib/charts/ClassChart.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  import Kicker from '#lib/ui/Kicker.svelte';
  let { data, lang, vars } = $props();
  const rows = ['counts', 'denominator', 'coverage', 'min', 'source'];
  const P = $derived(data.route.prefix);
  // the other element pages of the same chapter, listed at the end of the page
  const others = $derived(pages.filter((p) => p.parent === data.route.parent && p.kind === 'indicator' && p.id !== data.route.id));
  const options = $derived(data.route.options.map((c) => byCode[c]));
  // label of a definition row: shared, except the coverage row which names the element
  // (the classes page is by município, so its 'few data' row has its own label)
  const own = (r) => r === 'coverage' || (r === 'min' && P === 'classes');
  const rowLabel = (r) => (own(r) ? t(lang, `${P}.def.${r}`) : t(lang, `def.${r}`));
  // the age chart (glass page): single glazing by construction period
  const period = (p) => (lang === 'en' ? p.replace('após', 'after') : p);
  const bars = $derived((data.chart ?? []).map((r) => ({ label: period(r.period), value: +r.glass_single, cov: +r.glass_coverage })));
  // the energy-classes page: Portugal's certificates by class (facts_classes.json)
  const CLASSES = [['A+', 'Ap'], ['A', 'A'], ['B', 'B'], ['B-', 'Bm'], ['C', 'C'], ['D', 'D'], ['E', 'E'], ['F', 'F']];
  const classRows = $derived(P === 'classes'
    ? CLASSES.map(([c, k]) => ({ c, n: data.facts.classes[`n_${k}`], v: data.facts.classes[`n_${k}`] / data.facts.classes.certificates }))
    : null);
  const source = $derived(t(lang, P === 'classes' ? 'fig.source.classes' : 'fig.source', vars));
  const cov = $derived(bars.length ? { min: pct(lang, Math.min(...bars.map((b) => b.cov))), max: pct(lang, Math.max(...bars.map((b) => b.cov))) } : null);
</script>

<header class="col page-head">
  <Kicker {lang} text={t(lang, `${P}.kicker`)} parent={data.route.parent} />
  <h1>{t(lang, `${P}.title`)}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, `${P}.standfirst`, vars)} /></p>
</header>

<section class="col why ruled">
  <h2>{t(lang, 'why.h')}</h2>
  <p>{t(lang, `${P}.why`)}</p>
</section>

{#if classRows}
  <Figure {lang} title={t(lang, 'classes.chart.title')} subtitle={t(lang, 'classes.chart.sub', vars)} wide={false} {source} method={href('metodo', lang, '#classes')}>
    <ClassChart {lang} rows={classRows} caption={t(lang, 'classes.chart.title')} />
  </Figure>
{/if}

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} {options} {source}
           notes={[t(lang, 'fig.note.azores')]} />

{#if bars.length}
  <Figure {lang} title={t(lang, 'glass.chart.title')} subtitle={t(lang, 'glass.chart.sub')} ramp="deficit" wide={false}
          source={t(lang, 'fig.source.sce', vars)} notes={[t(lang, 'glass.chart.note', cov)]} method={href('metodo', lang, '#q2')}>
    <Bars {lang} rows={bars} />
  </Figure>
{/if}

<section class="col">
  <div class="definition">
    <h2 class="kicker">{t(lang, 'def.kicker')}</h2>
    <dl>
      {#each rows as r (r)}
        <dt>{rowLabel(r)}</dt>
        <dd><Rich {lang} text={tr(lang, `${P}.def.${r}.v`, vars)} /></dd>
      {/each}
    </dl>
  </div>
</section>

<nav class="col others" aria-labelledby="others-h">
  <h2 id="others-h" class="label-h">{t(lang, 'nav.others')}</h2>
  <p>
    {#each others as o, i (o.id)}{#if i}<span aria-hidden="true">{' · '}</span>{/if}<a href={href(o.id, lang)}>{t(lang, `${prefixOf(o)}.kicker`).split(' · ').pop()}</a>{/each}
    <span aria-hidden="true">{' · '}</span><a href={href(data.route.parent, lang)}>{t(lang, 'indicators.kicker')}</a>
  </p>
</nav>


<style>
  .why h2 { margin-bottom: var(--space-3); }
  .others { margin-top: var(--space-7); }
  .others p { margin: 0; font: 800 1rem/1.6 var(--sans); }
  .definition { margin-top: var(--space-7); max-width: 52rem; }
  dl { margin: 0; display: grid; grid-template-columns: minmax(9rem, 14rem) 1fr; border-bottom: 2px solid var(--ink); }
  dt, dd { border-top: 2px solid var(--ink); padding: var(--space-3) 0; }
  dt { font: 800 0.8125rem/1.35 var(--sans); text-transform: uppercase; letter-spacing: 0.04em; padding-right: var(--space-5); }
  dd { margin: 0; font-size: 1rem; line-height: 1.5; }
  @media (max-width: 560px) { dl { grid-template-columns: 1fr; } dd { border-top: 0; padding-top: 0; } }
</style>
