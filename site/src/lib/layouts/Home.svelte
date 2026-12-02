<script>
  import { t, tr, pct, int } from '#lib/i18n/index.js';
  import { href, pages, prefixOf } from '#lib/routes.js';
  import { inGroup } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import ClassChart from '#lib/charts/ClassChart.svelte';
  import Pointer from '#lib/charts/Pointer.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  const homes = inGroup('homes');
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  const elements = pages.filter((p) => p.kind === 'indicator');
  let { data, lang, vars } = $props();
  const f = $derived(data.facts);
  // the key numbers: shares get the label's pointer on the 0–100 strip
  const tiles = $derived([
    { n: pct(lang, f.glass_single), share: f.glass_single, label: t(lang, 'home.tile.glass', vars) },
    { n: pct(lang, f.roof_uninsulated), share: f.roof_uninsulated, label: t(lang, 'home.tile.roof', vars) },
    { n: int(lang, f.certificates), share: null, label: t(lang, 'home.tile.certs', vars) }
  ]);
</script>

<section class="wide page-head hero">
  <p class="kicker">{t(lang, 'site.tagline')}</p>
  <h1 class="home-title">{t(lang, 'home.title')}</h1>
  <div class="intro">
    <p class="standfirst"><Rich {lang} text={tr(lang, 'home.standfirst', vars)} /></p>
    <aside class="context">
      <span class="big">{vars.q6q7_eurostat_cold_pt}</span>
      <div>
        <p>{t(lang, 'home.context', vars)}</p>
        <p class="src">{t(lang, 'home.context.source')}</p>
      </div>
    </aside>
  </div>
</section>

<section class="wide">
  <ul class="tiles">
    {#each tiles as tile (tile.label)}
      <li>
        <span class="n">{tile.n}</span>
        {#if tile.share != null}<Pointer value={tile.share} />{/if}
        <span class="l">{tile.label}</span>
      </li>
    {/each}
  </ul>
</section>

<section class="wide whatis">
  <div class="text">
    <h2 class="label-h">{t(lang, 'home.whatis.h')}</h2>
    <p><Rich {lang} text={tr(lang, 'home.whatis', vars)} /></p>
  </div>
  {#if data.classes}
    <div class="chart">
      <ClassChart {lang} rows={data.classes} caption="{t(lang, 'home.classes', vars)}. {t(lang, 'home.classes.source')}" />
    </div>
  {/if}
</section>

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={homes} initial="any_weak_low"
           source={t(lang, 'fig.source', vars)} notes={[t(lang, 'fig.note.azores')]} />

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
  .home-title { font-size: 2.75rem; }
  @media (min-width: 640px) { .home-title { font-size: 4rem; } }
  @media (min-width: 960px) { .home-title { font-size: 5.375rem; } }
  .intro { display: grid; gap: var(--space-6); margin-top: var(--space-5); }
  @media (min-width: 960px) { .intro { grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: var(--space-8); align-items: start; } }
  .intro .standfirst { margin: 0; }
  .context { border-top: var(--rule); padding-top: var(--space-4); display: grid; grid-template-columns: auto 1fr; gap: var(--space-4); font: 400 1rem/1.5 var(--serif); }
  .context p { margin: 0; }
  .big { font: 900 4.5rem/0.85 var(--sans); letter-spacing: -0.05em; }
  @media (max-width: 480px) { .context { grid-template-columns: 1fr; } }
  .src { margin-top: var(--space-2) !important; font: 400 0.75rem/1.45 var(--sans); color: var(--ink-2); }

  .tiles { list-style: none; margin: var(--space-4) 0 0; padding: 0; display: grid; border: var(--rule); }
  @media (min-width: 760px) { .tiles { grid-template-columns: repeat(3, 1fr); } }
  .tiles li { padding: var(--space-5); display: flex; flex-direction: column; gap: var(--space-3); }
  .tiles li + li { border-top: var(--rule); }
  @media (min-width: 760px) { .tiles li + li { border-top: 0; border-left: var(--rule); } }
  .n { font: 900 3.5rem/0.9 var(--sans); letter-spacing: -0.045em; font-variant-numeric: tabular-nums; }
  .l { color: var(--ink-2); font: 400 0.9375rem/1.45 var(--sans); }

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
  .chapter .num { font: 900 4rem/1 var(--sans); letter-spacing: -0.04em; }
  .chapter .name { font: 800 1.5rem/1.1 var(--sans); letter-spacing: -0.01em; }
  .chapter:hover .name { text-decoration: underline; text-decoration-thickness: 2px; }
  .q { margin: var(--space-2) 0 0; color: var(--band-ink-2); font: 400 1rem/1.45 var(--serif); }
  .sub { margin: var(--space-3) 0 0; font: 800 0.8125rem/1.6 var(--sans); text-transform: uppercase; letter-spacing: 0.03em; overflow-wrap: anywhere; }
  .sub a { color: var(--band-ink); }
</style>
