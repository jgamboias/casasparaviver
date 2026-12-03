<script>
  import { t, tr } from '#lib/i18n/index.js';
  import { href, pages, prefixOf } from '#lib/routes.js';
  import ClassChart from '#lib/charts/ClassChart.svelte';
  import Mini from '#lib/charts/Mini.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  const elements = pages.filter((p) => p.kind === 'indicator');
  let { data, lang, vars } = $props();
  const f = $derived(data.facts);
  const m = $derived(data.mini);
  const groupLabels = $derived(t(lang, 'home.mini.groups').split('|'));
  const byGroup = (k) => m.groups.map((g, i) => ({ label: groupLabels[i], value: g[k] }));
  // The five boxes on the homes: each names its subject, shows a small graphic and links to the page that expands it.
  const boxes = $derived([
    { id: 'paredes', key: 'walls', mini: { kind: 'stack', parts: [
        { label: t(lang, 'home.mini.wall_low'), value: f.wall_uninsulated_low, cls: 'k1' },
        { label: t(lang, 'home.mini.wall_default'), value: f.wall_default, cls: 'k2' },
        { label: t(lang, 'home.mini.wall_ins'), value: 1 - f.wall_uninsulated_high, cls: 'k3' }],
      range: { lo: f.wall_physical_lo, hi: f.wall_physical_hi, label: t(lang, 'home.mini.wall_range') } } },
    { id: 'vidro-simples', key: 'glass', mini: { kind: 'cols', rows: byGroup('glass'), max: 1 } },
    { id: 'coberturas', key: 'roof', mini: { kind: 'cols', rows: byGroup('roof'), max: 1 } },
    { id: 'indicadores', key: 'any', mini: { kind: 'dots', values: m.districts, mark: f.any_weak_high } },
    { id: 'dados', key: 'certs', mini: { kind: 'grid', filled: Math.round(f.q8q9.coverage * 100) } }
  ]);
  // One summary per further analysis, each with a link to its page.
  const sums = $derived([
    { id: 'o-clima', key: 'cold', mini: { kind: 'cols', max: 1, rows: [
        { label: t(lang, 'home.mini.i1'), value: f.q3q5.i1_std_high }, { label: t(lang, 'home.mini.i23'), value: f.q3q5.i23_std_high }] } },
    { id: 'o-clima', key: 'heat', mini: { kind: 'stack', parts: [
        { label: t(lang, 'home.mini.v3'), value: f.q3q5.heat_risk_strict, cls: 'k1' },
        { label: t(lang, 'home.mini.v2'), value: f.q3q5.heat_risk - f.q3q5.heat_risk_strict, cls: 'k2' },
        { label: t(lang, 'home.mini.norisk'), value: 1 - f.q3q5.heat_risk, cls: 'k3' }] } },
    { id: 'as-pessoas', key: 'people', mini: { kind: 'cols', max: 1, rows: m.deciles.map((v, i) => ({ label: String(i + 1), value: v })) } },
    { id: 'a-mudanca', key: 'change', mini: { kind: 'lines', x: m.years.map((r) => r.year), series: [
        { name: t(lang, 'change.chart.good'), values: m.years.map((r) => r.good), cls: 'good' },
        { name: t(lang, 'change.chart.poor'), values: m.years.map((r) => r.poor), cls: 'poor' }] } }
  ]);
</script>

<section class="wide page-head hero">
  <p class="kicker">{t(lang, 'site.tagline')}</p>
  <h1 class="home-title">{t(lang, 'home.title')}</h1>
  <div class="intro">
    <p class="standfirst"><Rich {lang} text={tr(lang, 'home.standfirst', vars)} /></p>
    <aside class="context">
      <h2 class="ctx-h">{t(lang, 'home.context.h')}</h2>
      <p><Rich {lang} text={tr(lang, 'home.context', vars)} /></p>
      <p class="src">{t(lang, 'home.context.source')}</p>
    </aside>
  </div>
</section>

{#snippet box(b)}
  <li>
    <h3 class="box-h"><a href={href(b.id, lang)}>{t(lang, `home.box.${b.key}.h`)}</a></h3>
    <Mini {lang} {...b.mini} />
    <p class="l"><Rich {lang} text={tr(lang, `home.box.${b.key}`, vars)} /></p>
    <a class="more" href={href(b.id, lang)}>{t(lang, 'home.more')}</a>
  </li>
{/snippet}

<section class="wide">
  <ul class="tiles">
    {#each boxes as b (b.key)}{@render box(b)}{/each}
  </ul>
</section>

<section class="wide whatis">
  <div class="text">
    <h2 class="label-h">{t(lang, 'home.whatis.h')}</h2>
    <p><Rich {lang} text={tr(lang, 'home.whatis', vars)} /></p>
  </div>
  {#if data.classes}
    <div class="chart">
      <h3 class="box-h"><a href={href('classes', lang)}>{t(lang, 'home.box.classes.h')}</a></h3>
      <ClassChart {lang} rows={data.classes} caption={t(lang, 'home.classes', vars)}
                  note="{t(lang, 'home.classes', vars)}. {t(lang, 'home.classes.source')}" />
      <p class="l"><Rich {lang} text={tr(lang, 'home.box.classes', vars)} /></p>
      <a class="more" href={href('classes', lang)}>{t(lang, 'home.more')}</a>
    </div>
  {/if}
</section>

<section class="wide sums">
  <ul class="tiles">
    {#each sums as b (b.key)}{@render box(b)}{/each}
  </ul>
</section>

<section class="toc">
  <div class="wide">
    <h2 class="label-h">{t(lang, 'home.atlas')}</h2>
    <ol>
      {#each numbered as p (p.id)}
        <li>
          <a class="chapter" href={href(p.id, lang)}><span class="num">{p.num}</span><span class="name">{t(lang, `${prefixOf(p)}.kicker`)}</span></a>
          <p class="q">{t(lang, `${prefixOf(p)}.card`)}</p>
          {#if p.id === 'indicadores'}
            <p class="sub">
              {#each elements as e, i (e.id)}{#if i}{' · '}{/if}<a href={href(e.id, lang)}>{t(lang, `${prefixOf(e)}.kicker`).split(' · ').pop()}</a>{/each}
            </p>
          {/if}
        </li>
      {/each}
    </ol>
  </div>
</section>

<style>
  .hero { padding-top: var(--space-7); }
  .intro { display: grid; gap: var(--space-6); margin-top: var(--space-5); }
  @media (min-width: 960px) { .intro { grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: var(--space-8); align-items: start; } }
  .intro .standfirst { margin: 0; }
  .context { border-top: var(--rule); padding-top: var(--space-4); font: 400 1rem/1.5 var(--serif); }
  .context p { margin: 0; }
  .ctx-h { margin: 0 0 var(--space-3); font: 800 1.25rem/1.2 var(--sans); letter-spacing: -0.01em; }
  .src { margin-top: var(--space-2) !important; font: 400 0.75rem/1.45 var(--sans); color: var(--ink-2); }

  .tiles { list-style: none; margin: var(--space-4) 0 0; padding: 0; display: grid; gap: 0; border-top: var(--rule);
           grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); }
  .tiles li { padding: var(--space-4) var(--space-4) var(--space-5); display: flex; flex-direction: column; gap: var(--space-3);
              border-bottom: 1px solid var(--grid); }
  .box-h { margin: 0; font: 800 1.25rem/1.15 var(--sans); letter-spacing: -0.01em; }
  .box-h a { color: var(--ink); text-decoration: none; }
  .box-h a:hover { text-decoration: underline; text-decoration-thickness: 2px; }
  .l { margin: 0; color: var(--ink-2); font: 400 0.9375rem/1.45 var(--sans); }
  .l :global(strong) { color: var(--ink); font-weight: 800; }
  .more { margin-top: auto; font: 800 0.8125rem/1.2 var(--sans); color: var(--ink); }
  .sums { margin-top: var(--space-7); }
  .chart { display: flex; flex-direction: column; gap: var(--space-3); }

  .whatis { display: grid; gap: var(--space-6); margin-top: var(--space-8); }
  @media (min-width: 960px) { .whatis { grid-template-columns: minmax(0, 6fr) minmax(0, 5fr); gap: var(--space-8); } }
  .whatis .text { border-top: var(--rule); padding-top: var(--space-4); }
  .whatis .text p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
  .chart { border-top: var(--rule); padding-top: var(--space-4); }

  .toc { background: var(--band); color: var(--band-ink); margin-top: var(--space-9); padding-block: var(--space-7); }
  .toc .label-h { margin-bottom: var(--space-5); }
  ol { list-style: none; margin: 0; padding: 0; display: grid; }
  @media (min-width: 640px) { ol { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  @media (min-width: 1100px) { ol { grid-template-columns: repeat(5, minmax(0, 1fr)); } }
  li { border-left: 1px solid var(--band-rule); padding: var(--space-4) var(--space-5) var(--space-5); }
  .chapter { display: flex; flex-direction: column; gap: var(--space-3); text-decoration: none; color: var(--band-ink); }
  .chapter .num { font: 900 var(--fs-figure)/1 var(--sans); letter-spacing: -0.04em; }
  .chapter .name { font: 800 1.5rem/1.1 var(--sans); letter-spacing: -0.01em; }
  .chapter:hover .name { text-decoration: underline; text-decoration-thickness: 2px; }
  .q { margin: var(--space-2) 0 0; color: var(--band-ink-2); font: 400 1rem/1.45 var(--serif); }
  .sub { margin: var(--space-3) 0 0; font: 800 0.8125rem/1.6 var(--sans); text-transform: uppercase; letter-spacing: 0.03em; overflow-wrap: anywhere; }
  .sub a { color: var(--band-ink); }
</style>
