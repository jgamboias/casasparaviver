<script>
  // An element's own page (walls, single glazing, roofs): why it matters, the map, its definition; on the glass
  // page also the age chart. Texts use the page's prefix (walls.*, glass.*, roof.*).
  import { t, tr, pct } from '#lib/i18n/index.js';
  import { byCode } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import Bars from '#lib/charts/Bars.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang, vars } = $props();
  const rows = ['counts', 'denominator', 'coverage', 'min', 'source'];
  const P = $derived(data.route.prefix);
  const options = $derived(data.route.options.map((c) => byCode[c]));
  // label of a definition row: shared, except the coverage row which names the element
  const rowLabel = (r) => (r === 'coverage' ? t(lang, `${P}.def.coverage`) : t(lang, `def.${r}`));
  // the age chart (glass page): single glazing by construction period
  const period = (p) => (lang === 'en' ? p.replace('após', 'after') : p);
  const bars = $derived((data.chart ?? []).map((r) => ({ label: period(r.period), value: +r.glass_single, cov: +r.glass_coverage })));
  const cov = $derived(bars.length ? { min: pct(lang, Math.min(...bars.map((b) => b.cov))), max: pct(lang, Math.max(...bars.map((b) => b.cov))) } : null);
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, `${P}.kicker`)}</p>
  <h1>{t(lang, `${P}.title`)}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, `${P}.standfirst`, vars)} /></p>
</header>

<section class="col why ruled">
  <h2>{t(lang, 'why.h')}</h2>
  <p>{t(lang, `${P}.why`)}</p>
</section>

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} {options} source={t(lang, 'fig.source', vars)}
           notes={[t(lang, 'fig.note.azores')]} />

{#if bars.length}
  <Figure {lang} title={t(lang, 'glass.chart.title')} subtitle={t(lang, 'glass.chart.sub')} ramp="deficit" wide={false}
          source={t(lang, 'fig.source.sce', vars)} notes={[t(lang, 'glass.chart.note', cov)]}>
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

<PrevNext {lang} id={data.route.id} />

<style>
  .why h2 { margin-bottom: var(--space-3); }
  .definition { margin-top: var(--space-7); max-width: 52rem; }
  dl { margin: 0; display: grid; grid-template-columns: minmax(9rem, 14rem) 1fr; border-bottom: 2px solid var(--ink); }
  dt, dd { border-top: 2px solid var(--ink); padding: var(--space-3) 0; }
  dt { font: 800 0.8125rem/1.35 var(--sans); text-transform: uppercase; letter-spacing: 0.04em; padding-right: var(--space-5); }
  dd { margin: 0; font-size: 1rem; line-height: 1.5; }
  @media (max-width: 560px) { dl { grid-template-columns: 1fr; } dd { border-top: 0; padding-top: 0; } }
</style>
