<script>
  // A framing chapter: heading, (climate: what the zones are), the chapter's map (one indicator at a time), a small
  // chart where the finding is a relationship or a trend, the computed findings, and (data) the downloads.
  // Every number in the text comes from the facts files (no hand-typed numbers).
  import { t, tr, date, pct } from '#lib/i18n/index.js';
  import { inGroup } from '#lib/indicators.js';
  import { csvUrl, downloadName, DOWNLOADS } from '#lib/viz/mapdata.js';
  import { href } from '#lib/routes.js';
  import { page } from '$app/state';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import Lines from '#lib/charts/Lines.svelte';
  import Scatter from '#lib/charts/Scatter.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  let { data, lang, vars } = $props();
  const c = $derived(data.route.chapter);
  const points = $derived(Array.from({ length: +t(lang, `${c}.points`) }, (_, i) => tr(lang, `${c}.point.${i + 1}`, vars)));
  const RAMP = { people: 'people', change: 'diverging' };
  const INITIAL = { climate: 'heat_risk' };
  const azores = $derived(t(lang, c === 'people' ? 'fig.note.azores.people' : 'fig.note.azores'));
  // Winter deaths of people aged 65 or more, by NUTS III region, against homes lived in with a weak element
  // (figures/q7_health_nuts3.csv); the extremes named
  const health = $derived.by(() => {
    const rows = (data.health ?? []).map((r) => ({ x: +r.weak_homes, y: +r.ewm, label: r.name }));
    if (!rows.length) return [];
    const ys = rows.map((r) => r.y), lo = Math.min(...ys), hi = Math.max(...ys);
    return rows.map((r) => ({ ...r, show: r.y === lo || r.y === hi }));
  });
  const pc = (v) => pct(lang, v);
  const size = (bytes) =>
    bytes >= 1e6
      ? `${(bytes / 1e6).toLocaleString(lang === 'en' ? 'en-GB' : 'pt-PT', { maximumFractionDigits: 1 })} MB`
      : `${Math.round(bytes / 1024).toLocaleString(lang === 'en' ? 'en-GB' : 'pt-PT')} KB`;

  // Small charts from the published figure tables
  const chart = $derived.by(() => {
    const rows = data.chart ?? [];
    if (c === 'people')
      return {
        x: rows.map((r) => r.decile),
        series: [
          { name: t(lang, 'people.chart.glass'), values: rows.map((r) => +r.glass_single), cls: 'a' },
          { name: t(lang, 'people.chart.upgraded'), values: rows.map((r) => +r.old_upgraded_glass), cls: 'b' }
        ],
        axis: t(lang, 'people.chart.axis'), dashBefore: 0
      };
    if (c === 'change') {
      // solid from the first full year under the current rules (July 2021); earlier years were rated under other rules
      const last = data.facts.q8q9.q9_last_full_year, start = data.facts.q8q9.q9_current_first_year;
      const r = rows.filter((x) => +x.year <= last);
      return {
        x: r.map((x) => x.year),
        series: [
          { name: t(lang, 'change.chart.good'), values: r.map((x) => +x['good A+–B-']), cls: 'good' },
          { name: t(lang, 'change.chart.poor'), values: r.map((x) => +x['poor E–F']), cls: 'poor' }
        ],
        axis: '', dashBefore: r.findIndex((x) => +x.year >= start)
      };
    }
    return null;
  });
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, `${c}.kicker`)}</p>
  <h1>{t(lang, `${c}.title`)}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, `${c}.standfirst`, vars)} /></p>
</header>

{#if c === 'climate'}
  <aside class="col"><div class="zones">
    <h2 class="label-h">{t(lang, 'climate.zones.h')}</h2>
    <p>{t(lang, 'climate.zones', vars)}</p>
  </div></aside>
{/if}

{#if chart && c === 'change'}
  <Figure {lang} title={t(lang, 'change.chart.title')} subtitle={t(lang, 'change.chart.sub')} ramp={RAMP[c]} wide={false}
          source={t(lang, 'fig.source.change', vars)} notes={[t(lang, 'change.chart.note', vars), t(lang, 'change.fig.note')]}>
    <Lines {lang} {...chart} />
  </Figure>
{/if}

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={inGroup(c)} initial={INITIAL[c] ?? null}
           source={t(lang, `fig.source.${c}`, vars)} notes={[t(lang, `${c}.fig.note`), azores]} />

{#if chart && c === 'people'}
  <Figure {lang} title={t(lang, 'people.chart.title')} subtitle={t(lang, 'people.chart.sub')} ramp={RAMP[c]} wide={false}
          source={t(lang, 'fig.source.peoplechart', vars)} notes={[t(lang, 'people.chart.note', vars), t(lang, 'people.fig.note')]}>
    <Lines {lang} {...chart} />
  </Figure>
{/if}

{#if health.length && c === 'people'}
  <Figure {lang} title={t(lang, 'health.chart.title')} subtitle={t(lang, 'health.chart.sub', vars)} ramp={RAMP[c]} wide={false}
          source={t(lang, 'health.chart.source', vars)} notes={[t(lang, 'health.chart.note', vars)]}>
    <Scatter points={health} xFmt={pc} yFmt={pc} xAxis={t(lang, 'health.chart.x')} yAxis={t(lang, 'health.chart.y')}
             caption={t(lang, 'health.chart.title')} />
  </Figure>
{/if}

<section class="col">
  <ul class="points">
    {#each points as p (p)}<li><Rich {lang} text={p} /></li>{/each}
  </ul>
  {#if c === 'data'}
    <h2 id="downloads">{t(lang, 'data.downloads')}</h2>
    <ul class="files">
      <li><a href={href('dicionario', lang)}>{t(lang, 'data.files')}</a></li>
      {#each Object.keys(DOWNLOADS) as k (k)}
        <li>
          <a href={csvUrl(data.version ?? '', k)} download={downloadName(k, lang)}>{downloadName(k, lang)}</a> · {t(lang, `data.file.${k}`)}
          <span class="meta">{t(lang, 'data.file.meta', { size: size(data.sizes?.[k] ?? 0), date: date(lang, page.data.manifest.built) })}</span>
        </li>
      {/each}
    </ul>
    <p class="excel">{t(lang, 'data.excel')}</p>
  {/if}
</section>


<style>
  .zones { background: var(--surface-tint); padding: var(--space-4) var(--space-5); font-size: 1rem; line-height: 1.55; }
  .zones h2 { margin-top: 0; }
  .zones p { margin: 0; }
  /* the findings: each a numbered row under a heavy rule */
  .points { list-style: none; margin: 0; padding: 0; counter-reset: pt; border-bottom: 2px solid var(--ink); }
  .points li { counter-increment: pt; position: relative; border-top: 2px solid var(--ink); padding: var(--space-3) 0 var(--space-3) 2.5rem; line-height: 1.5; }
  .points li::before { content: counter(pt); position: absolute; left: 0; top: var(--space-3); font: 900 1.25rem/1.3 var(--sans); }
  h2 { margin-top: var(--space-7); }
  #downloads { scroll-margin-top: var(--space-6); }
  .files { padding-left: 1.1em; display: grid; gap: var(--space-3); font: 400 0.9375rem/1.45 var(--sans); }
  .files a { font-weight: 800; }
  .files a { overflow-wrap: anywhere; }
  .meta { display: block; font-size: 0.8125rem; color: var(--ink-2); }
  .excel { font-size: 0.875rem; color: var(--ink-2); }
</style>
