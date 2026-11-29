<script>
  // Q1-B · Small multiples: walls, glazing, roofs and the combined indicator, sharing one zoom.
  import Figure from '#lib/viz/Figure.svelte';
  import Choropleth from '#lib/viz/Choropleth.svelte';
  import Legend from '#lib/viz/Legend.svelte';
  import PlaceButtons from '#lib/viz/PlaceButtons.svelte';
  import ZoomButtons from '#lib/viz/ZoomButtons.svelte';
  import ParishTable from '#lib/viz/ParishTable.svelte';
  import { createMapLink } from '#lib/viz/link.svelte.js';
  import { csvUrl } from '#lib/viz/mapdata.js';
  import { indicators } from '#lib/indicators.js';
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';

  let { lang, version, facts, vars } = $props();
  const link = createMapLink();
  // One scale for direct comparison: every panel uses the winter ramp, as in the notebook preview.
  const panels = indicators.map((i) => ({ ...i, ramp: 'winter' }));
</script>

<Figure {lang} title={t(lang, 'fig.q1b.title')} subtitle={t(lang, 'fig.q1b.subtitle')} ramp="winter"
        source={t(lang, 'fig.source')} notes={[t(lang, 'fig.note.azores')]} download={csvUrl(version)}>
  {#snippet legend()}<Legend {lang} ramp="winter" {link} minN={facts.min_n} />{/snippet}
  {#snippet controls()}
    <div class="ctl"><PlaceButtons {lang} {link} /><ZoomButtons {lang} {link} /></div>
  {/snippet}
  {#snippet table()}<ParishTable {lang} indicators={panels} {version} />{/snippet}
  <p class="visually-hidden">{t(lang, 'fig.q1b.alt')}</p>
  <div class="grid">
    {#each panels as p (p.code)}
      <div class="panel">
        <h3>
          {#if p.page}<a href={href(p.page, lang)}>{t(lang, `ind.${p.code}.name`)}</a>{:else}{t(lang, `ind.${p.code}.name`)}{/if}
        </h3>
        <Choropleth {lang} indicator={p} {version} {link} small
                    label={t(lang, 'map.label', { name: t(lang, `ind.${p.code}.long`) })}
                    alt={t(lang, `ind.${p.code}.long`)} />
      </div>
    {/each}
  </div>
</Figure>

<style>
  .ctl { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: var(--space-3); }
  .ctl :global(.zoom) { flex-direction: row; }
  .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--space-4); }
  @media (min-width: 960px) { .grid { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
  h3 { font: 500 0.875rem var(--sans); margin: 0 0 var(--space-2); }
</style>
