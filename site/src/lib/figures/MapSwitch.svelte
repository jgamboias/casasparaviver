<script>
  // One zoomable map, one indicator at a time, picked from a list; element maps also switch to their
  // "compared with age" view. Used on the home page, the homes page, the element pages and the chapters.
  // Above the map: find your parish. ?i=<code> picks the indicator and ?f=<parish> the parish, so a view can be shared.
  // On phones the selected parish's values open in a sheet at the bottom of the screen.
  import Figure from '#lib/viz/Figure.svelte';
  import Choropleth from '#lib/viz/Choropleth.svelte';
  import Legend from '#lib/viz/Legend.svelte';
  import PlaceButtons from '#lib/viz/PlaceButtons.svelte';
  import ZoomButtons from '#lib/viz/ZoomButtons.svelte';
  import Readout from '#lib/viz/Readout.svelte';
  import ParishTable from '#lib/viz/ParishTable.svelte';
  import IndicatorSelect from '#lib/viz/IndicatorSelect.svelte';
  import MapSearch from '#lib/viz/MapSearch.svelte';
  import Rich from '#lib/ui/Rich.svelte';
  import { createMapLink } from '#lib/viz/link.svelte.js';
  import { csvUrl, downloadName, loadValues } from '#lib/viz/mapdata.js';
  import { byCode } from '#lib/indicators.js';
  import { href } from '#lib/routes.js';
  import { t, tr, int } from '#lib/i18n/index.js';
  import { page } from '$app/state';

  let { lang, version, facts, options, initial = null, source, notes = [], vars = {} } = $props();
  const uid = $props.id();
  const link = createMapLink();
  // svelte-ignore state_referenced_locally
  let code = $state(initial ?? options[0].code);
  let view = $state('value');
  let open = $state(false);
  let wrap = $state();
  let ready = false;

  // ?i=<code> picks the indicator (a "compared with age" code opens that view); ?f=<parish> selects a parish.
  $effect(() => {
    const qs = new URLSearchParams(location.search);
    const want = qs.get('i');
    const hit = options.find((o) => o.code === want || o.resid === want);
    if (hit) { code = hit.code; view = hit.code === want ? 'value' : 'resid'; }
    const f = qs.get('f');
    if (f && /^\d{6}$/.test(f)) { link.state.selected = f; setTimeout(() => link.lead()?.zoomTo(f), 400); }
    ready = true;
  });
  // Keep ?f= in the address bar, so the link opens this parish.
  $effect(() => {
    const f = link.state.selected;
    if (!ready) return;
    const u = new URL(location.href);
    if (f) u.searchParams.set('f', f);
    else u.searchParams.delete('f');
    history.replaceState(history.state, '', u);
  });

  const base = $derived(options.find((o) => o.code === code));
  // Indicators with `count` also switch to a count view: a circle per parish, sized by the number of people.
  const views = $derived(base.resid ? ['value', 'resid'] : base.count ? ['value', 'count'] : null);
  const counting = $derived(view === 'count' && base.count);
  $effect(() => { if (!views?.includes(view)) view = 'value'; });
  const ind = $derived(view === 'resid' && base.resid ? byCode[base.resid] : base);
  const msg = $derived(counting ? `ind.${ind.code}.count` : `ind.${ind.code}`);
  const title = $derived(t(lang, `${msg}.title`, vars));
  const sub = $derived(tr(lang, `${msg}.sub`, vars));
  // Count view legend: three circle sizes, scaled like the map's (the largest parish has radius RMAX).
  let top = $state(null);
  $effect(() => {
    if (!counting) return;
    let live = true;
    loadValues(ind.code, version).then((v) => {
      if (live) top = Math.max(...Object.values(v.p).map(([x, n, show]) => (show ? x * n : 0)));
    });
    return () => (live = false);
  });
  let mapPx = $state(600);
  // radius on screen of a parish with k people (the map draws RMAX = 9 viewBox units for the largest, on a 600-unit width)
  const rPx = (k) => 9 * (mapPx / 600) * Math.sqrt(k / top);
  const legendSizes = $derived(top ? [1000, 5000, 10000].filter((k) => k <= top) : []);
  const legendH = $derived(legendSizes.length ? 2 * rPx(legendSizes.at(-1)) + 4 : 0);
  const name = $derived(t(lang, `ind.${ind.code}.long`));

  // Parishes hatched for too few certificates, counted for the current indicator (D7).
  let thin = $state(null);
  $effect(() => {
    const i = ind;
    let live = true;
    thin = null;
    if (i.show || i.level === 'mun')
      loadValues(i.code, version).then((v) => {
        if (live) thin = Object.values(v.p).filter(([, , show, , , na]) => !show && !na).length;
      });
    return () => (live = false);
  });
  const thinNote = $derived(
    thin == null || !thin || ind.level === 'mun' ? []
      : ind.code === 'coverage' ? [t(lang, 'fig.note.thin.coverage', { count: int(lang, thin) })]
      : [t(lang, 'fig.note.thin', { count: int(lang, thin), min_n: ind.col?.endsWith('_eb') ? facts.min_n_eb : facts.min_n })]
  );
  // visible: the note about this map's hatched parishes; folded under "Notes": the caveats every map shares
  const footNotes = $derived(thinNote);
  const moreNotes = $derived([
    ...(ind.adjusted ? [t(lang, ind.adjusted)] : []),
    ...(ind.interior ? [t(lang, 'fig.note.interior')] : []),
    ...(ind.certs ? [t(lang, 'fig.note.certs')] : []),
    ...notes,
    t(lang, 'fig.note.parishes')
  ]);

  // Choosing a parish (search box or table row): select it, frame it, and bring the map into view.
  function pick(c) {
    link.state.selected = c;
    link.lead()?.zoomTo(c);
    wrap?.querySelector('.mapcell')?.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
</script>

<div bind:this={wrap}>
<Figure {lang} {title} lede={ind.lede ? t(lang, ind.lede, vars) : null} ramp={ind.ramp} {source} notes={footNotes} more={moreNotes} bind:open
        download={csvUrl(version, ind.file)} downloadName={downloadName(ind.file, lang)}
        method={ind.method ? href('metodo', lang, `#${ind.method}`) : null}>
  {#snippet subtitle()}<Rich {lang} text={sub} />{/snippet}
  {#snippet controls()}
    <div class="ctl">
      <div class="search-top"><MapSearch {lang} {version} onpick={pick} mun={ind.level === 'mun'} /></div>
      <div class="pick">
        {#if options.length > 1}<IndicatorSelect {lang} {options} bind:value={code} />{/if}
        {#if views}
          <div class="views" role="group" aria-labelledby="{uid}-v">
            <span id="{uid}-v" class="vl">{t(lang, 'view.label')}</span>
            <span class="seg">
              {#each views as v (v)}
                <button type="button" class:on={view === v} aria-pressed={view === v} onclick={() => (view = v)}>{t(lang, `view.${v}`)}</button>
              {/each}
            </span>
          </div>
        {/if}
      </div>
      <PlaceButtons {lang} {link} />
    </div>
  {/snippet}
  {#snippet howto()}<p><Rich {lang} text={tr(lang, `ind.${ind.code}.def`, vars)} /></p>{/snippet}
  {#snippet table()}{#key ind.code}<ParishTable {lang} indicator={ind} {version} onpick={pick} />{/key}{/snippet}
  <p class="tapnote">{t(lang, 'map.readout.touch')}</p>
  <div class="layout">
    <div class="mapcell" bind:clientWidth={mapPx} style:max-width="calc(80svh * {600 / page.data.mapH})">
      <Choropleth {lang} indicator={ind} {version} {link} label={t(lang, 'map.label', { name })} circles={counting}
                  alt={t(lang, 'fig.map.alt', { title, sub: t(lang, `${msg}.sub`, vars) })} />
      <div class="zoom"><ZoomButtons {lang} {link} /></div>
    </div>
    <aside class="side" class:sheet={link.state.selected}><Readout {lang} indicator={ind} {version} {link} /></aside>
    <div class="legendcell">
      {#if counting}
        <div class="clegend">
          <p class="caption">{t(lang, `${msg}.legend`)}</p>
          <div class="crow">
            {#each legendSizes as k (k)}
              <span class="citem">
                <svg width={2 * rPx(k) + 2} height={legendH} aria-hidden="true"><circle cx={rPx(k) + 1} cy={legendH - rPx(k) - 1} r={rPx(k)} /></svg>
                {int(lang, k)}
              </span>
            {/each}
          </div>
        </div>
      {:else}
        <Legend {lang} {version} indicator={ind} {link} minN={ind.col?.endsWith('_eb') ? facts.min_n_eb : facts.min_n} />
      {/if}
    </div>
    <div class="search-side"><MapSearch {lang} {version} onpick={pick} mun={ind.level === 'mun'} /></div>
  </div>
</Figure>
</div>

<style>
  .clegend .caption { margin: 0 0 var(--space-2); font: 700 0.875rem/1.3 var(--sans); }
  .crow { display: flex; align-items: flex-end; gap: var(--space-4); font: 600 0.8125rem var(--sans); font-variant-numeric: tabular-nums; }
  .citem { display: inline-flex; flex-direction: column; align-items: center; gap: 4px; }
  .clegend circle { fill: color-mix(in oklab, var(--r5) 55%, transparent); stroke: var(--r5); stroke-width: 1px; }
  .ctl { display: flex; flex-direction: column; gap: var(--space-3); }
  .pick { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-3); min-width: 0; }
  .views { display: none; flex-wrap: wrap; align-items: center; gap: 6px var(--space-2); font: 600 0.875rem var(--sans); }
  :global(.js) .views { display: flex; }
  .vl { color: var(--ink-2); }
  .seg { display: inline-flex; border: 2px solid var(--ink); }
  .views button {
    font: 700 0.8125rem var(--sans); padding: 0 14px; min-height: 32px; cursor: pointer;
    background: var(--paper); border: 0; color: var(--ink);
  }
  .views button + button { border-left: 2px solid var(--ink); }
  @media (pointer: coarse) { .views button { min-height: 44px; } }
  .views .on { background: var(--ink); color: var(--paper); }
  /* Desktop: map on the left; readout, legend and the parish search in the right column.
     Narrower: the search sits with the controls above, the legend above the map, the readout as a sheet on phones. */
  .layout { display: grid; gap: var(--space-5); grid-template-areas: 'side' 'legend' 'map'; }
  .search-side { display: none; grid-area: search; align-self: start; }
  @media (min-width: 824px) {
    .layout { grid-template-columns: minmax(0, 1fr) 360px; grid-template-rows: auto auto 1fr; grid-template-areas: 'map side' 'map legend' 'map search'; column-gap: var(--space-6); }
    .search-top { display: none; }
    .search-side { display: block; }
  }
  .mapcell { grid-area: map; }
  .side { grid-area: side; }
  .legendcell { grid-area: legend; align-self: start; }
  .mapcell { position: relative; width: 100%; margin-inline: auto; }
  /* top-left: open sea in the map's frame, clear of the mainland */
  .zoom { position: absolute; top: 8px; left: 8px; }
  .side { display: none; }
  :global(.js) .side { display: block; }
  .tapnote { display: none; margin: 0 0 var(--space-2); font: 400 0.8125rem var(--sans); color: var(--ink-2); }
  /* Phones: an instruction above the map, zoom buttons in a row under it, and the readout as a bottom sheet. */
  @media (max-width: 759px) {
    :global(.js) .tapnote { display: block; }
    /* phones: the map takes the full width (taller), not a width capped by the screen height */
    .mapcell { max-width: none !important; }
    .zoom { position: static; display: flex; justify-content: flex-end; margin-top: var(--space-2); }
    .zoom :global(.zoom) { flex-direction: row; }
    :global(.js) .side { display: none; }
    :global(.js) .side.sheet {
      display: block; position: fixed; z-index: 20; left: 0; right: 0; bottom: 0; max-height: 50svh; overflow: auto;
      background: var(--paper); box-shadow: 0 -4px 16px rgb(0 0 0 / 0.18);
      padding: 0 0 env(safe-area-inset-bottom);
    }
  }
</style>
