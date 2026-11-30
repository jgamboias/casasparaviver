<script>
  import { t, tr, pct, int } from '#lib/i18n/index.js';
  import { href, pages, prefixOf } from '#lib/routes.js';
  import { inGroup } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  const homes = inGroup('homes');
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  const elements = pages.filter((p) => p.kind === 'indicator');
  let { data, lang, vars } = $props();
  const f = $derived(data.facts);
  const tiles = $derived([
    [pct(lang, f.glass_single), t(lang, 'home.tile.glass', vars)],
    [pct(lang, f.roof_uninsulated), t(lang, 'home.tile.roof', vars)],
    [int(lang, f.certificates), t(lang, 'home.tile.certs', vars)]
  ]);
</script>

<section class="col page-head">
  <h1 class="home-title">{t(lang, 'home.title')}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, 'home.standfirst', vars)} /></p>
</section>

<section class="wide">
  <ul class="tiles">
    {#each tiles as [n, label] (label)}
      <li><span class="n">{n}</span><span class="l">{label}</span></li>
    {/each}
  </ul>
</section>

<section class="col whatis">
  <h2>{t(lang, 'home.whatis.h')}</h2>
  <p><Rich {lang} text={tr(lang, 'home.whatis', vars)} /></p>
</section>

<section class="col context">
  <p>{t(lang, 'home.context', vars)}</p>
  <p class="src">{t(lang, 'home.context.source')}</p>
</section>

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={homes} initial="any_weak_low"
           source={t(lang, 'fig.source', vars)} notes={[t(lang, 'fig.note.azores')]} />

<section class="wide toc">
  <h2>{t(lang, 'home.atlas')}</h2>
  <ol>
    {#each numbered as p (p.id)}
      <li class="card">
        <a class="chapter" href={href(p.id, lang)}><span class="num">{p.num}</span>{t(lang, `${prefixOf(p)}.kicker`)}</a>
        <p class="q">{t(lang, `${prefixOf(p)}.card`)}</p>
        {#if p.id === 'indicadores'}
          <p class="sub">
            {#each elements as e, i (e.id)}{#if i} · {/if}<a href={href(e.id, lang)}>{t(lang, `${prefixOf(e)}.kicker`).split(' · ').pop()}</a>{/each}
          </p>
        {/if}
      </li>
    {/each}
  </ol>
</section>

<style>
  .page-head h1 { border-top: 0; padding-top: 0; }
  .home-title { font-size: 1.875rem; line-height: 1.1; }
  @media (min-width: 640px) { .home-title { font-size: 2.5rem; } }
  .tiles { list-style: none; margin: var(--space-5) 0 0; padding: 0; display: grid; gap: var(--space-4); }
  @media (min-width: 640px) { .tiles { grid-template-columns: repeat(3, 1fr); } }
  .tiles li { border-top: 1px solid var(--grid); padding-top: var(--space-3); display: flex; flex-direction: column; gap: var(--space-1); }
  .n { font: 600 2.5rem/1 var(--serif); font-variant-numeric: tabular-nums; }
  .l { color: var(--ink-2); font-size: 0.9375rem; line-height: 1.4; }
  .whatis { margin-top: var(--space-6); background: var(--surface-tint); border-radius: var(--radius); padding: var(--space-4) var(--space-5); line-height: 1.55; }
  .whatis h2 { margin: 0 0 var(--space-2); font-size: 1.125rem; border: 0; padding: 0; }
  .whatis p { margin: 0; }
  .context { margin-top: var(--space-6); line-height: 1.5; }
  .context p { margin: 0; }
  .context .src { margin-top: var(--space-1); font-size: 0.75rem; color: var(--ink-2); }
  .toc { margin-top: var(--space-8); }
  .toc h2 { margin-bottom: var(--space-4); }
  ol { list-style: none; margin: 0; padding: 0; display: grid; gap: var(--space-4); }
  @media (min-width: 640px) { ol { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  .card { border: 1px solid var(--grid); border-radius: var(--radius); padding: var(--space-4); }
  .chapter { font: 600 1.125rem var(--serif); text-decoration: none; display: inline-flex; gap: var(--space-3); }
  .chapter:hover { text-decoration: underline; }
  .chapter::after { content: ' →'; color: var(--ink-2); }
  .num { color: var(--ink-2); font-variant-numeric: tabular-nums; }
  .q { margin: var(--space-2) 0 0; color: var(--ink-2); line-height: 1.45; }
  .sub { margin: var(--space-2) 0 0; font-size: 0.9375rem; }
</style>
