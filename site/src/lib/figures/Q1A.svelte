<script>
  // Q1-A · Single glazing by parish: the zoomable national map with its readout.
  import Figure from '#lib/viz/Figure.svelte';
  import Choropleth from '#lib/viz/Choropleth.svelte';
  import Legend from '#lib/viz/Legend.svelte';
  import PlaceButtons from '#lib/viz/PlaceButtons.svelte';
  import ZoomButtons from '#lib/viz/ZoomButtons.svelte';
  import Readout from '#lib/viz/Readout.svelte';
  import ParishTable from '#lib/viz/ParishTable.svelte';
  import { createMapLink } from '#lib/viz/link.svelte.js';
  import { csvUrl } from '#lib/viz/mapdata.js';
  import { byCode } from '#lib/indicators.js';
  import { t } from '#lib/i18n/index.js';
  import { page } from '$app/state';

  let { lang, version, facts, vars, thin } = $props();
  const ind = byCode.glass_single;
  const link = createMapLink();
  const title = $derived(t(lang, 'fig.q1a.title'));
</script>

<Figure {lang} {title} subtitle={t(lang, 'fig.q1a.subtitle')} ramp={ind.ramp}
        source={t(lang, 'fig.source')}
        notes={[t(lang, 'fig.note.thin', { count: thin, min_n: facts.min_n_eb }), t(lang, 'fig.note.azores')]}
        download={csvUrl(version)}>
  {#snippet legend()}<Legend {lang} indicator={ind} {link} minN={ind.col?.endsWith("_eb") ? facts.min_n_eb : facts.min_n} />{/snippet}
  {#snippet controls()}<PlaceButtons {lang} {link} />{/snippet}
  {#snippet table()}<ParishTable {lang} indicators={[ind]} {version} />{/snippet}
  <div class="layout">
    <div class="mapcell" style:max-width="calc(80svh * {600 / page.data.mapH})">
      <Choropleth {lang} indicator={ind} {version} {link} label={t(lang, 'map.label', { name: title })}
                  alt={t(lang, 'fig.q1a.alt', vars)} />
      <div class="zoom"><ZoomButtons {lang} {link} /></div>
    </div>
    <aside class="side"><Readout {lang} indicator={ind} {version} {link} /></aside>
  </div>
</Figure>

<style>
  .layout { display: grid; gap: var(--space-5); }
  @container (min-width: 760px) { .layout { grid-template-columns: minmax(0, 1fr) 280px; } }
  .mapcell { position: relative; width: 100%; margin-inline: auto; }
  @media (max-width: 639px) { .mapcell { width: calc(100% + 2 * var(--gutter)); margin-inline: calc(-1 * var(--gutter)); } }
  .zoom { position: absolute; top: 8px; right: 8px; }
  .side { display: none; }
  :global(.js) .side { display: block; }
</style>
