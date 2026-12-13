<script>
  import { t, tr } from '#lib/i18n/index.js';
  import Rich from '#lib/ui/Rich.svelte';
  import Q1B from '#lib/figures/Q1B.svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import Cols from '#lib/charts/Cols.svelte';
  import IndicatorSelect from '#lib/viz/IndicatorSelect.svelte';
  import { inGroup } from '#lib/indicators.js';
  import { href, pages, prefixOf } from '#lib/routes.js';
  let { data, lang, vars } = $props();
  // Houses or flats: the share of certificates with a weak element, by age group, for whole buildings and for units
  // under horizontal property (figures/q2_type_period.csv). The element is picked from the same list as the map above.
  const options = inGroup('homes');
  let pick = $state('any_weak_high');
  const groups = $derived(t(lang, 'home.mini.groups').split('|'));
  const SERIES = [['house', 'k2'], ['flat_broad', 'k1']];
  const typeRows = $derived.by(() => {
    const rows = (data.types ?? []).filter((r) => r.indicator === pick);
    const arch = [...new Set(rows.map((r) => r.archetype))].sort();
    return arch.map((a, i) => ({ label: groups[i], values: SERIES.map(([s]) => +rows.find((r) => r.archetype === a && r.type === s).share) }));
  });
  const series = $derived(SERIES.map(([s, cls]) => ({ name: t(lang, `types.${s}`), cls })));
  // the chapter's element pages, each with its own question, right under the lead
  const elements = pages.filter((p) => p.parent === 'indicadores');
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'indicators.kicker')}</p>
  <h1>{t(lang, 'indicators.title')}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, 'indicators.standfirst', vars)} /></p>
</header>

<nav class="col elements" aria-labelledby="el-h">
  <h2 id="el-h" class="label-h">{t(lang, 'indicators.elements')}</h2>
  <ul>
    {#each elements as e (e.id)}
      <li><a href={href(e.id, lang)}>{t(lang, `${prefixOf(e)}.kicker`).split(' · ').pop()}</a><span>{t(lang, `${prefixOf(e)}.title`)}</span></li>
    {/each}
  </ul>
</nav>

<Q1B {lang} version={data.version ?? ''} facts={data.facts} {vars} />

{#if typeRows.length}
  <Figure {lang} title={t(lang, `types.chart.title.${pick}`)} subtitle={`${t(lang, `types.chart.sub.${pick}`)} ${t(lang, 'types.chart.sub.types')}`} wide={false}
          source={t(lang, 'fig.source.sce', vars)} notes={[t(lang, 'types.chart.note', vars)]} method={href('metodo', lang, '#q2')}>
    {#snippet controls()}<IndicatorSelect {lang} {options} bind:value={pick} />{/snippet}
    <Cols {lang} rows={typeRows} {series} caption={t(lang, `types.chart.title.${pick}`)} />
  </Figure>
{/if}


<style>
  .elements { margin-top: var(--space-6); }
  .elements ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 0; border-top: 2px solid var(--ink); }
  @media (min-width: 640px) { .elements ul { grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: var(--space-5); } }
  .elements li { display: flex; flex-direction: column; gap: 2px; padding: var(--space-3) 0; border-bottom: 1px solid var(--grid); }
  .elements a { font: 800 1.0625rem/1.25 var(--sans); }
  .elements span { font: 400 0.9375rem/1.4 var(--serif); color: var(--ink-2); }
</style>
