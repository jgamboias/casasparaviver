<script>
  // One zoomable map, one indicator at a time, picked from a list. Used by Q1-B and the chapter pages.
  import Figure from '#lib/viz/Figure.svelte';
  import Choropleth from '#lib/viz/Choropleth.svelte';
  import Legend from '#lib/viz/Legend.svelte';
  import PlaceButtons from '#lib/viz/PlaceButtons.svelte';
  import ZoomButtons from '#lib/viz/ZoomButtons.svelte';
  import Readout from '#lib/viz/Readout.svelte';
  import ParishTable from '#lib/viz/ParishTable.svelte';
  import IndicatorSelect from '#lib/viz/IndicatorSelect.svelte';
  import { createMapLink } from '#lib/viz/link.svelte.js';
  import { csvUrl } from '#lib/viz/mapdata.js';
  import { t } from '#lib/i18n/index.js';
  import { page } from '$app/state';

  let { lang, version, facts, options, title, source, notes = [], vars = {} } = $props();
  const link = createMapLink();
  // svelte-ignore state_referenced_locally
  let code = $state(options[0].code);
  const ind = $derived(options.find((o) => o.code === code));
  const name = $derived(t(lang, `ind.${code}.long`));
</script>

<Figure {lang} {title} subtitle={t(lang, `ind.${code}.def`, vars)} ramp={ind.ramp} {source} {notes} download={csvUrl(version, ind.file)}>
  {#snippet controls()}
    <div class="ctl">
      {#if options.length > 1}<IndicatorSelect {lang} {options} bind:value={code} />{/if}
      <PlaceButtons {lang} {link} />
    </div>
  {/snippet}
  {#snippet legend()}<Legend {lang} indicator={ind} {link} minN={ind.col?.endsWith("_eb") ? facts.min_n_eb : facts.min_n} />{/snippet}
  {#snippet table()}<ParishTable {lang} indicators={options} {version} />{/snippet}
  <div class="layout">
    <div class="mapcell" style:max-width="calc(80svh * {600 / page.data.mapH})">
      <Choropleth {lang} indicator={ind} {version} {link} label={t(lang, 'map.label', { name })}
                  alt={t(lang, 'fig.map.alt', { name })} />
      <div class="zoom"><ZoomButtons {lang} {link} /></div>
    </div>
    <aside class="side"><Readout {lang} indicator={ind} {version} {link} /></aside>
  </div>
</Figure>

<style>
  .ctl { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: var(--space-3); }
  .layout { display: grid; gap: var(--space-5); }
  @container (min-width: 760px) { .layout { grid-template-columns: minmax(0, 1fr) 280px; } }
  .mapcell { position: relative; width: 100%; margin-inline: auto; }
  @media (max-width: 639px) { .mapcell { width: calc(100% + 2 * var(--gutter)); margin-inline: calc(-1 * var(--gutter)); } }
  .zoom { position: absolute; top: 8px; right: 8px; }
  .side { display: none; }
  :global(.js) .side { display: block; }
</style>
