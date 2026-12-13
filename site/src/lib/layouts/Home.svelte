<script>
  import { t, tr } from '#lib/i18n/index.js';
  import { href, pages, prefixOf } from '#lib/routes.js';
  import ClassChart from '#lib/charts/ClassChart.svelte';
  import Mini from '#lib/charts/Mini.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  import { SOURCES } from '#lib/about.js';
  const url = (k) => SOURCES.find(([key]) => key === k)[1];
  const EUROSTAT = url('about.source.eurostat'), SCE = url('about.source.sce');
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  const elements = pages.filter((p) => p.kind === 'indicator');
  let { data, lang, vars } = $props();
  const f = $derived(data.facts);
  const m = $derived(data.mini);
  const groupLabels = $derived(t(lang, 'home.mini.groups').split('|'));
  const byGroup = (k, lo) => m.groups.map((g, i) => ({ label: groupLabels[i], value: g[k], ...(lo ? { lo: g[lo] } : {}) }));
  // The boxes on the homes and on income: each names its subject, asks its question over a small graphic and links to the page that expands it.
  const boxes = $derived([
    { id: 'indicadores', key: 'any', mini: { kind: 'cols', rows: byGroup('any'), max: 1 } },
    { id: 'paredes', key: 'walls', mini: { kind: 'cols', rows: byGroup('wall', 'wall_lo'), max: 1, key: [
        { label: t(lang, 'home.mini.wall_low'), cls: 'k1' }, { label: t(lang, 'home.mini.wall_default'), cls: 'k2' }] } },
    { id: 'vidro-simples', key: 'glass', mini: { kind: 'cols', rows: byGroup('glass'), max: 1 } },
    { id: 'coberturas', key: 'roof', mini: { kind: 'cols', rows: byGroup('roof'), max: 1 } },
    { id: 'rendimentos', key: 'income', mini: { kind: 'cols', max: 1, ends: [t(lang, 'home.mini.poorest'), t(lang, 'home.mini.richest')],
        rows: m.tenths.map((v, i) => ({ label: String(i + 1), value: v, quiet: i > 0 && i < m.tenths.length - 1 })) } },
    { id: 'dados', key: 'certs', mini: { kind: 'pie', value: f.q8q9.coverage, labels: [t(lang, 'home.mini.with_cert'), t(lang, 'home.mini.without_cert')] } }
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
      <p class="src">{t(lang, 'home.source')}: <a href={EUROSTAT} target="_blank" rel="noopener">{t(lang, 'home.context.source')}</a></p>
      <a class="more" href={href('as-pessoas', lang, '#warm')} aria-label="{t(lang, 'home.more')}: {t(lang, 'people.warm.h')}">{t(lang, 'home.more')}</a>
    </aside>
  </div>
</section>

{#snippet box(b)}
  <li>
    <h3 class="box-h"><a href={href(b.id, lang)}>{t(lang, `home.box.${b.key}.h`)}</a></h3>
    <p class="plot-h">{tr(lang, `home.box.${b.key}.q`, vars)}</p>
    <Mini {lang} {...b.mini} />
    <p class="l"><Rich {lang} text={tr(lang, `home.box.${b.key}`, vars)} /></p>
    <a class="more" href={href(b.id, lang)} aria-label="{t(lang, 'home.more')}: {t(lang, `home.box.${b.key}.h`)}">{t(lang, 'home.more')}</a>
  </li>
{/snippet}

<section class="wide">
  <h2 class="visually-hidden">{t(lang, 'home.tiles.h')}</h2>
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
      <p class="plot-h">{tr(lang, 'home.box.classes.q', vars)}</p>
      <ClassChart {lang} rows={data.classes} caption={t(lang, 'home.classes', vars)} />
      <p class="src">{t(lang, 'home.classes', vars)}. {t(lang, 'home.source')}: <a href={SCE} target="_blank" rel="noopener">{t(lang, 'home.classes.source')}</a></p>
      <p class="l"><Rich {lang} text={tr(lang, 'home.box.classes', vars)} /></p>
      <a class="more" href={href('classes', lang)} aria-label="{t(lang, 'home.more')}: {t(lang, 'home.box.classes.h')}">{t(lang, 'home.more')}</a>
    </div>
  {/if}
</section>

<nav class="toc" aria-label={t(lang, 'nav.index')}>
  <div class="wide">
    <ol>
      {#each numbered as p (p.id)}
        <li>
          {#if p.soon}
            <span class="chapter soon"><span class="num">{p.num}</span><span class="name">{t(lang, `${prefixOf(p)}.kicker`)}</span><span class="badge">{t(lang, 'nav.soon')}</span></span>
          {:else}
            <a class="chapter" href={href(p.id, lang)}><span class="num">{p.num}</span><span class="name">{t(lang, `${prefixOf(p)}.kicker`)}</span></a>
          {/if}
          <p class="q">{t(lang, `${prefixOf(p)}.card`)}</p>
          {#if p.id === 'rendimentos'}
            <p class="sub"><a href={href('arrendamento', lang)}>{t(lang, 'nav.rent')}</a></p>
          {/if}
          {#if p.id === 'indicadores'}
            <p class="sub">
              {#each elements as e, i (e.id)}{#if i}{' · '}{/if}<a href={href(e.id, lang)}>{t(lang, `${prefixOf(e)}.kicker`).split(' · ').pop()}</a>{/each}
            </p>
          {/if}
        </li>
      {/each}
    </ol>
  </div>
</nav>

<style>
  .hero { padding-top: var(--space-7); }
  .intro { display: grid; gap: var(--space-6); margin-top: var(--space-5); }
  @media (min-width: 960px) { .intro { grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: var(--space-8); align-items: start; } }
  .intro .standfirst { margin: 0; }
  .context { border-top: var(--rule); padding-top: var(--space-4); font: 400 1rem/1.5 var(--serif); }
  .context p { margin: 0; }
  .ctx-h { margin: 0 0 var(--space-3); font: 800 1.25rem/1.2 var(--sans); letter-spacing: -0.01em; }
  .src { margin: 0; font: 400 0.75rem/1.45 var(--sans); color: var(--ink-2); }
  .context .src { margin-top: var(--space-2); }
  .context .more { display: inline-block; margin-top: var(--space-3); }
  .src a { color: inherit; }

  .tiles { list-style: none; margin: var(--space-4) 0 0; padding: 0; display: grid; gap: 0; border-top: var(--rule);
           grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); }
  /* six boxes: two rows of three on wide screens, so none is left alone on a row */
  @media (min-width: 960px) { .tiles { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
  /* each box spans five shared rows (title, question, graphic, text, link), so these line up across the boxes of a row */
  .tiles li { padding: var(--space-4) var(--space-4) var(--space-5); display: grid; grid-row: span 5; grid-template-rows: subgrid;
              row-gap: var(--space-3); align-content: start; border-bottom: 1px solid var(--grid); }
  .box-h { margin: 0; font: 800 1.25rem/1.15 var(--sans); letter-spacing: -0.01em; }
  .box-h a { color: var(--ink); text-decoration: none; }
  .box-h a:hover { text-decoration: underline; text-decoration-thickness: 2px; }
  .plot-h { margin: 0; font: 700 0.875rem/1.35 var(--sans); color: var(--ink); }
  .l { margin: 0; color: var(--ink-2); font: 400 0.9375rem/1.45 var(--sans); }
  .tiles .more { margin-top: 0; align-self: end; justify-self: start; }
  .l :global(strong) { color: var(--ink); font-weight: 800; }
  .more { margin-top: auto; font: 800 0.8125rem/1.2 var(--sans); color: var(--ink); }
  .chart { display: flex; flex-direction: column; gap: var(--space-3); }

  .whatis { display: grid; gap: var(--space-6); margin-top: var(--space-8); }
  @media (min-width: 960px) { .whatis { grid-template-columns: minmax(0, 6fr) minmax(0, 5fr); gap: var(--space-8); } }
  .whatis .text { border-top: var(--rule); padding-top: var(--space-4); }
  .whatis .text p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
  .chart { border-top: var(--rule); padding-top: var(--space-4); }

  .toc { background: var(--band); color: var(--band-ink); margin-top: var(--space-9); padding-block: var(--space-7); }
  ol { list-style: none; margin: 0; padding: 0; display: grid; }
  @media (min-width: 640px) { ol { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  @media (min-width: 1100px) { ol { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
  .chapter.soon { color: var(--band-ink-2); }
  .badge { font: 800 0.75rem/1.2 var(--sans); text-transform: uppercase; letter-spacing: 0.04em; }
  /* the index band runs straight into the footer band, with a rule between them instead of a white strip */
  :global(body:has(.toc) .site-footer) { margin-top: 0; border-top: 1px solid var(--band-rule); }
  li { border-left: 1px solid var(--band-rule); padding: var(--space-4) var(--space-5) var(--space-5); }
  .chapter { display: flex; flex-direction: column; gap: var(--space-3); text-decoration: none; color: var(--band-ink); }
  .chapter .num { font: 900 var(--fs-figure)/1 var(--sans); letter-spacing: -0.04em; }
  .chapter .name { font: 800 1.5rem/1.1 var(--sans); letter-spacing: -0.01em; }
  .chapter:hover .name { text-decoration: underline; text-decoration-thickness: 2px; }
  .q { margin: var(--space-2) 0 0; color: var(--band-ink-2); font: 400 1rem/1.45 var(--serif); }
  .sub { margin: var(--space-3) 0 0; font: 800 0.8125rem/1.6 var(--sans); text-transform: uppercase; letter-spacing: 0.03em; overflow-wrap: anywhere; }
  .sub a { color: var(--band-ink); }
</style>
