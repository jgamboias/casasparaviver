<script>
  import { t, pct, int } from '#lib/i18n/index.js';
  import { href, pages, prefixOf } from '#lib/routes.js';
  import { inGroup } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  const homes = inGroup('homes');
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  let { data, lang, vars } = $props();
  const f = $derived(data.facts);
  const tiles = $derived([
    [pct(lang, f.glass_single), t(lang, 'home.tile.glass', vars)],
    [pct(lang, f.roof_uninsulated), t(lang, 'home.tile.roof', vars)],
    [int(lang, f.certificates), t(lang, 'home.tile.certs', vars)]
  ]);
  // Every card links: to its own page, or to the homes page with that indicator selected.
  const cardHref = (i) => (i.page ? href(i.page, lang) : href('indicadores', lang) + `?i=${i.code}`);
</script>

<section class="col page-head">
  <h1 class="home-title">{t(lang, 'home.title')}</h1>
  <p class="standfirst">{t(lang, 'home.standfirst', vars)}</p>
</section>

<section class="wide">
  <ul class="tiles">
    {#each tiles as [n, label] (label)}
      <li><span class="n">{n}</span><span class="l">{label}</span></li>
    {/each}
  </ul>
  <p class="caveat">{t(lang, 'home.caveat')}</p>
</section>

<section class="col context">
  <p>{t(lang, 'home.context', vars)}</p>
  <p class="src">{t(lang, 'home.context.source')}</p>
</section>

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={homes} initial="any_weak_low"
           source={t(lang, 'fig.source')} notes={[t(lang, 'fig.note.azores')]} find />

<section class="wide toc">
  <h2>{t(lang, 'home.atlas')}</h2>
  <ol>
    {#each numbered as p (p.id)}
      <li>
        <a class="chapter" href={href(p.id, lang)}><span class="num">{p.num}</span>{t(lang, `${prefixOf(p)}.kicker`)}</a>
        {#if p.id === 'indicadores'}
          <ul class="ind-grid">
            {#each homes as i (i.code)}
              <li class="ramp-{i.ramp}">
                <a href={cardHref(i)}><span class="sw" aria-hidden="true"></span>{t(lang, `ind.${i.code}.long`)}</a>
              </li>
            {/each}
          </ul>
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
  .caveat { margin: var(--space-4) 0 0; font-size: 0.9375rem; color: var(--ink); max-width: var(--col); }
  .context { margin-top: var(--space-6); line-height: 1.5; }
  .context p { margin: 0; }
  .context .src { margin-top: var(--space-1); font-size: 0.75rem; color: var(--ink-2); }
  .toc { margin-top: var(--space-8); }
  .toc h2 { margin-bottom: var(--space-4); }
  ol { list-style: none; margin: 0; padding: 0; display: grid; gap: var(--space-4); }
  .chapter { font: 600 1.125rem var(--serif); text-decoration: none; display: inline-flex; gap: var(--space-3); }
  .chapter:hover { text-decoration: underline; }
  .num { color: var(--ink-2); font-variant-numeric: tabular-nums; }
  .ind-grid { list-style: none; padding: 0; margin: var(--space-4) 0 0; display: grid; gap: var(--space-3); grid-template-columns: repeat(2, minmax(0, 1fr)); }
  @media (min-width: 960px) { .ind-grid { grid-template-columns: repeat(5, minmax(0, 1fr)); } }
  .ind-grid a { border: 1px solid var(--grid); border-radius: var(--radius); padding: var(--space-3); font-size: 0.9375rem; display: flex; flex-direction: column; gap: var(--space-2); height: 100%; box-sizing: border-box; }
  .ind-grid a:hover { border-color: var(--ink-2); }
  .sw { width: 100%; height: 6px; border-radius: 2px; background: linear-gradient(90deg, var(--r1), var(--r2), var(--r3), var(--r4), var(--r5)); }
</style>
