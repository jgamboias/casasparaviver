<script>
  import { t, pct, int } from '#lib/i18n/index.js';
  import { href } from '#lib/routes.js';
  import { inGroup } from '#lib/indicators.js';
  import { pages } from '#lib/routes.js';
  const indicators = inGroup('homes');
  const chapters = pages.filter((p) => p.kind === 'chapter' && p.num);
  let { data, lang, vars } = $props();
  const f = $derived(data.facts);
  const tiles = $derived([
    [pct(lang, f.glass_single), t(lang, 'home.tile.glass')],
    [pct(lang, f.roof_uninsulated), t(lang, 'home.tile.roof')],
    [int(lang, f.certificates), t(lang, 'home.tile.certs')]
  ]);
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
</section>

<section class="wide toc">
  <h2>{t(lang, 'home.atlas')}</h2>
  <ol>
    {#each chapters as c (c.id)}
      <li><a class="chapter" href={href(c.id, lang)}><span class="num">{c.num}</span>{t(lang, `${c.chapter}.kicker`)}</a></li>
    {/each}
    <li>
      <a class="chapter" href={href('indicadores', lang)}><span class="num">5</span>{t(lang, 'indicators.kicker')}</a>
      <ul class="ind-grid">
        {#each indicators as i (i.code)}
          <li class="ramp-{i.ramp}">
            <span class="sw" aria-hidden="true"></span>
            {#if i.page}<a href={href(i.page, lang)}>{t(lang, `ind.${i.code}.long`)}</a>{:else}<span>{t(lang, `ind.${i.code}.long`)}</span>{/if}
          </li>
        {/each}
      </ul>
    </li>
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
  .toc { margin-top: var(--space-8); }
  .toc h2 { margin-bottom: var(--space-4); }
  ol { list-style: none; margin: 0; padding: 0; display: grid; gap: var(--space-4); }
  .chapter { font: 600 1.125rem var(--serif); text-decoration: none; display: inline-flex; gap: var(--space-3); }
  .chapter:hover { text-decoration: underline; }
  .num { color: var(--ink-2); font-variant-numeric: tabular-nums; }
  .ind-grid { list-style: none; padding: 0; margin: var(--space-4) 0 0; display: grid; gap: var(--space-3); grid-template-columns: repeat(2, minmax(0, 1fr)); }
  @media (min-width: 960px) { .ind-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
  .ind-grid li { border: 1px solid var(--grid); border-radius: var(--radius); padding: var(--space-3); font-size: 0.9375rem; display: flex; flex-direction: column; gap: var(--space-2); }
  .ind-grid span:not(.sw) { color: var(--ink-2); }
  .sw { width: 100%; height: 6px; border-radius: 2px; background: linear-gradient(90deg, var(--r1), var(--r2), var(--r3), var(--r4), var(--r5)); }
</style>
