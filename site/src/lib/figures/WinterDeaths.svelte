<script>
  // Excess winter deaths of people aged 65 or over: a short text, then the value for each winter and for each
  // NUTS III region with its interval (figures q7_ewm_winters.csv and q7_health_nuts3.csv).
  import { t, tr, pct } from '#lib/i18n/index.js';
  import Figure from '#lib/viz/Figure.svelte';
  import { href } from '#lib/routes.js';
  import Cols from '#lib/charts/Cols.svelte';
  import Dots from '#lib/charts/Dots.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  let { deaths, facts, lang, vars } = $props();
  const pc = (v) => pct(lang, v);
  const regions = $derived(deaths.regions.map((r) => ({ label: r.name, value: +r.ewm, lo: +r.ewm_lo, hi: +r.ewm_hi })).sort((a, b) => b.value - a.value));
  const regDomain = $derived([Math.min(0, ...regions.map((r) => r.lo)), Math.max(...regions.map((r) => r.hi))]);
  const src = $derived(t(lang, 'climate.deaths.src'));
</script>

<section class="col text">
  <h2>{t(lang, 'climate.deaths.h')}</h2>
  <p><Rich {lang} text={tr(lang, 'climate.deaths', vars)} /></p>
</section>
<Figure {lang} title={t(lang, 'climate.deaths.f1.title')} subtitle={t(lang, 'climate.deaths.f1.sub', vars)} ramp="people" wide={false}
        source={src} notes={[t(lang, 'climate.deaths.f1.note', vars)]} method={href('metodo', lang, '#people')}>
  <Cols {lang} rows={deaths.winters.map((r) => ({ label: r.winter, values: [+r.ewm] }))} series={[{ name: t(lang, 'climate.deaths.f1.series'), cls: 'p' }]}
        caption={t(lang, 'climate.deaths.f1.title')} max={Math.max(...deaths.winters.map((r) => +r.ewm)) * 1.1} />
</Figure>
<Figure {lang} title={t(lang, 'climate.deaths.f2.title')} subtitle={t(lang, 'climate.deaths.f2.sub', vars)} ramp="people" wide={false}
        source={src} notes={[t(lang, 'climate.deaths.f2.note', vars)]} method={href('metodo', lang, '#people')}>
  <Dots rows={regions} fmt={pc} ref={facts.q6q7.ewm_pt} refLabel={t(lang, 'climate.deaths.f2.ref')} domain={regDomain} caption={t(lang, 'climate.deaths.f2.title')} />
</Figure>

<style>
  .text h2 { margin: var(--space-7) 0 var(--space-3); font: 800 1.5rem/1.15 var(--sans); letter-spacing: -0.01em; }
  .text p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
</style>
