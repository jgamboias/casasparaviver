<script>
  // One zoomable map, one indicator at a time, picked from a list; element maps also switch to their
  // "compared with age" view. Used on the home page, the homes page and the chapter pages.
  import { tick } from 'svelte';
  import Figure from '#lib/viz/Figure.svelte';
  import Choropleth from '#lib/viz/Choropleth.svelte';
  import Legend from '#lib/viz/Legend.svelte';
  import PlaceButtons from '#lib/viz/PlaceButtons.svelte';
  import ZoomButtons from '#lib/viz/ZoomButtons.svelte';
  import Readout from '#lib/viz/Readout.svelte';
  import ParishTable from '#lib/viz/ParishTable.svelte';
  import IndicatorSelect from '#lib/viz/IndicatorSelect.svelte';
  import { createMapLink } from '#lib/viz/link.svelte.js';
  import { csvUrl, downloadName } from '#lib/viz/mapdata.js';
  import { byCode } from '#lib/indicators.js';
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  import { page } from '$app/state';

  let { lang, version, facts, options, initial = null, source, notes = [], vars = {}, find = false } = $props();
  const uid = $props.id();
  const link = createMapLink();
  // svelte-ignore state_referenced_locally
  let code = $state(initial ?? options[0].code);
  let view = $state('value');
  let open = $state(false);
  let wrap = $state();

  // ?i=<code> picks the indicator (links from the home page cards); a "compared with age" code opens that view.
  $effect(() => {
    const want = new URLSearchParams(location.search).get('i');
    const hit = options.find((o) => o.code === want || o.resid === want);
    if (hit) { code = hit.code; view = hit.code === want ? 'value' : 'resid'; }
  });

  const base = $derived(options.find((o) => o.code === code));
  const ind = $derived(view === 'resid' && base.resid ? byCode[base.resid] : base);
  const title = $derived(t(lang, `ind.${ind.code}.title`, vars));
  const sub = $derived(t(lang, `ind.${ind.code}.sub`, vars));
  const name = $derived(t(lang, `ind.${ind.code}.long`));
  const footNotes = $derived([
    ...(ind.adjusted ? [t(lang, ind.adjusted)] : []),
    ...(ind.notes ?? []).map((k) => t(lang, k, vars)),
    ...(ind.madeira ? [t(lang, 'map.note.madeira_frame')] : []),
    ...(ind.certs ? [t(lang, 'fig.note.certs')] : []),
    ...notes
  ]);

  async function findParish() {
    open = true;
    await tick();
    wrap?.querySelector('input[type="search"]')?.focus();
  }
</script>

<div bind:this={wrap}>
<Figure {lang} {title} subtitle={sub} ramp={ind.ramp} {source} notes={footNotes} bind:open
        download={csvUrl(version, ind.file)} downloadName={downloadName(ind.file, lang)}
        method={ind.method ? href('metodo', lang, `#${ind.method}`) : null}>
  {#snippet controls()}
    <div class="ctl">
      <div class="pick">
        {#if options.length > 1}<IndicatorSelect {lang} {options} bind:value={code} />{/if}
        {#if base.resid}
          <div class="views" role="group" aria-labelledby="{uid}-v">
            <span id="{uid}-v" class="vl">{t(lang, 'view.label')}</span>
            {#each ['value', 'resid'] as v (v)}
              <button type="button" class:on={view === v} aria-pressed={view === v} onclick={() => (view = v)}>{t(lang, `view.${v}`)}</button>
            {/each}
          </div>
        {/if}
      </div>
      <PlaceButtons {lang} {link} />
    </div>
  {/snippet}
  {#snippet legend()}<Legend {lang} indicator={ind} {link} minN={ind.col?.endsWith('_eb') ? facts.min_n_eb : facts.min_n} />{/snippet}
  {#snippet howto()}<p>{t(lang, `ind.${ind.code}.def`, vars)}</p>{/snippet}
  {#snippet table()}{#key ind.code}<ParishTable {lang} indicator={ind} {version} />{/key}{/snippet}
  <div class="layout">
    <div class="mapcell" style:max-width="calc(80svh * {600 / page.data.mapH})">
      <Choropleth {lang} indicator={ind} {version} {link} label={t(lang, 'map.label', { name })}
                  alt={t(lang, 'fig.map.alt', { title, sub })} />
      <div class="zoom"><ZoomButtons {lang} {link} /></div>
    </div>
    <aside class="side"><Readout {lang} indicator={ind} {version} {link} /></aside>
  </div>
  {#if find}<p class="find"><button type="button" class="linkish" onclick={findParish}>{t(lang, 'home.find')}</button></p>{/if}
</Figure>
</div>

<style>
  .ctl { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: var(--space-3); }
  .pick { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-3); }
  .views { display: none; align-items: center; gap: 6px; font: 500 0.875rem var(--sans); }
  :global(.js) .views { display: flex; }
  .vl { color: var(--ink-2); }
  .views button {
    font: 500 0.8125rem var(--sans); padding: 0 12px; min-height: 32px; border-radius: var(--radius); cursor: pointer;
    background: transparent; border: 1px solid var(--ink-2); color: var(--ink);
  }
  @media (pointer: coarse) { .views button { min-height: 44px; } }
  .views .on { background: var(--ink); color: var(--paper); border-color: var(--ink); }
  .layout { display: grid; gap: var(--space-5); }
  @container (min-width: 760px) { .layout { grid-template-columns: minmax(0, 1fr) 280px; } }
  .mapcell { position: relative; width: 100%; margin-inline: auto; }
  @media (max-width: 639px) { .mapcell { width: calc(100% + 2 * var(--gutter)); margin-inline: calc(-1 * var(--gutter)); } }
  .zoom { position: absolute; top: 8px; right: 8px; }
  .side { display: none; }
  :global(.js) .side { display: block; }
  .find { display: none; margin: var(--space-4) 0 0; }
  :global(.js) .find { display: block; }
  .linkish { all: unset; cursor: pointer; font: 500 0.9375rem var(--sans); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.18em; }
  .linkish:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
</style>
