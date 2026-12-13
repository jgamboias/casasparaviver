<script>
  // Zoomable parish map. SSR shows the static image; the SVG map
  // replaces it once the geometry and values have loaded.
  import { onMount } from 'svelte';
  import { select } from 'd3-selection';
  import { zoom as d3zoom, zoomIdentity } from 'd3-zoom';
  import 'd3-transition';
  import { page } from '$app/state';
  import { colour, DISTRICTS } from '#lib/indicators.js';
  import { t, int, value } from '#lib/i18n/index.js';
  import { loadGeo, loadValues, staticMap } from './mapdata.js';
  import { frame } from './geo.js';

  let {
    lang,
    indicator, // registry entry
    version,
    link, // createMapLink()
    mode = 'narrative', // 'narrative' | 'app'
    label, // accessible name of the figure
    alt, // text for the static image
    small = false, // small multiple: thinner borders, no labels
    circles = false // count view: one circle per parish, area ∝ value × n (people, not shares); parishes left blank
  } = $props();

  const uid = $props.id();
  let geo = $state(null);
  let vals = $state(null);
  let svg = $state();
  let wrap = $state();
  let tr = $state({ k: 1, x: 0, y: 0 });
  let settled = $state(1); // k at the end of the last zoom (labels, hatch)
  let hover = $state(null); // { code, x, y }
  let mouse = $state(false); // focused by pointer: no focus frame (keyboard focus keeps it)
  let hint = $state(null);
  let widthPx = $state(600);
  let zoomer, sel, hintTimer;
  let following = false;
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

  const byCode = $derived(geo ? new Map(geo.parishes.map((p) => [p.code, p])) : null);
  const munLevel = $derived(indicator.level === 'mun');
  const selectedPath = $derived(
    link.state.selected && geo && (munLevel ? geo.munOutline(link.state.selected.slice(0, 4)) : byCode?.get(link.state.selected)?.d)
  );
  const hoverPath = $derived(hover && byCode?.get(hover.code)?.d);
  const transform = $derived(`translate(${tr.x},${tr.y}) scale(${tr.k})`);
  const unit = $derived(geo ? widthPx / geo.W : 1); // screen px per viewBox unit
  const hatchSize = $derived(4 / unit / settled);
  const box = $derived(geo && geo.madeiraBox);
  const boxLabel = $derived(box ? place([box[0][0], box[0][1]]) : [0, 0]);
  const H = $derived(geo?.H ?? page.data.mapH ?? 836);
  const aspect = $derived(`600 / ${H}`);
  // Large maps stop at 80 % of the viewport height, so the whole country fits on screen.
  const maxWidth = $derived(small ? null : `calc(80svh * ${600 / H})`);

  // Count view: the largest parish gets a circle of radius RMAX (viewBox units at full view; circles keep their screen
  // size when zooming, so the legend stays true); areas proportional to the count.
  const RMAX = 9;
  const counts = $derived.by(() => {
    if (!circles || !geo || !vals) return [];
    const rows = geo.parishes.map((p) => { const [v, n, show] = vals.p[p.code]; return { code: p.code, c: p.c, k: show ? v * n : 0 }; })
      .filter((r) => r.k > 0);
    const top = Math.max(...rows.map((r) => r.k));
    return rows.map((r) => ({ ...r, r: RMAX * Math.sqrt(r.k / top) })).sort((a, b) => b.k - a.k); // small circles on top
  });

  function cls(code) {
    if (circles) return 'p base';
    const [v, , show, , , na] = vals.p[code];
    return show ? `p b${colour(indicator, v)}` : na ? 'p na' : 'p thin';
  }

  // Labels: five cities at national view, district capitals from k ≥ 2, every município from k ≥ 6 (proposal §3).
  const labels = $derived(!geo || small ? [] : settled >= 6 ? geo.municipalities : settled >= 2 ? geo.capitals : geo.cities);
  const place = (at) => [tr.x + tr.k * at[0], tr.y + tr.k * at[1]];

  // Scale bar from k ≥ 2.
  const scalebar = $derived.by(() => {
    if (!geo || tr.k < 2 || small) return null;
    const pxPerKm = (1000 / geo.metresPerUnit) * tr.k * unit;
    const km = [1, 2, 5, 10, 20, 50].filter((d) => d * pxPerKm <= 110).pop() ?? 1;
    return { km, px: km * pxPerKm };
  });

  function showHint(kind) {
    if (hint) return;
    hint = kind;
    clearTimeout(hintTimer);
    hintTimer = setTimeout(() => (hint = null), 1500);
  }

  function apply(t) {
    tr = { k: t.k, x: t.x, y: t.y };
  }

  const me = {
    follow(t) {
      if (!sel) return;
      following = true;
      sel.interrupt().call(zoomer.transform, t);
      following = false;
      settled = t.k;
    },
    zoomBy: (f) => zoomBy(f),
    flyTo: (name) => flyTo(name),
    zoomTo: (code) => zoomTo(code)
  };

  /** Frames a parish (or, on município maps, its município) and keeps it selected. */
  function zoomTo(code) {
    if (!sel || !svg) return;
    const nodes = munLevel ? svg.querySelectorAll(`[data-code^="${code.slice(0, 4)}"]`) : svg.querySelectorAll(`[data-code="${code}"]`);
    if (!nodes.length) return;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const n of nodes) {
      const b = n.getBBox();
      x0 = Math.min(x0, b.x); y0 = Math.min(y0, b.y); x1 = Math.max(x1, b.x + b.width); y1 = Math.max(y1, b.y + b.height);
    }
    const f = frame([[x0, y0], [x1, y1]], geo.H, 0.35);
    const k = Math.min(f.k, 12);
    const tgt = zoomIdentity.translate(geo.W / 2 - k * ((x0 + x1) / 2), geo.H / 2 - k * ((y0 + y1) / 2)).scale(k);
    sel.transition().duration(reduced() ? 0 : 600).call(zoomer.transform, tgt);
  }

  export function zoomBy(f) {
    sel.transition().duration(reduced() ? 0 : 350).call(zoomer.scaleBy, f);
  }
  export function flyTo(name) {
    const target = name === 'portugal' ? zoomIdentity : (() => {
      const f = frame(geo.places[name], geo.H);
      return zoomIdentity.translate(f.x, f.y).scale(f.k);
    })();
    sel.transition().duration(reduced() ? 0 : 600).call(zoomer.transform, target);
  }

  onMount(() => {
    let cancelled = false;
    loadGeo(version).then((g) => {
      if (!cancelled) geo = g;
    });
    const ro = new ResizeObserver(([e]) => (widthPx = e.contentRect.width || 600));
    ro.observe(wrap);
    const leave = link.join(me);
    return () => {
      cancelled = true;
      ro.disconnect();
      leave();
    };
  });

  // Values follow the indicator, so a switcher can change it without rebuilding the map.
  $effect(() => {
    const code = indicator.code;
    let live = true;
    loadValues(code, version).then((v) => {
      if (live) vals = v;
    });
    return () => (live = false);
  });

  // Wheel zoom: one mouse-wheel notch ≈ ×1.15. d3's default multiplies Ctrl+wheel by 10 (meant for
  // trackpad pinch), which made a Ctrl+wheel notch zoom ×4; here only pinch-sized deltas get a boost,
  // and every event is capped.
  function wheelDelta(e) {
    let d = -e.deltaY * (e.deltaMode === 1 ? 0.05 : e.deltaMode ? 1 : 0.002);
    if (e.ctrlKey && e.deltaMode === 0 && Math.abs(e.deltaY) < 25) d *= 5;
    return Math.max(-0.25, Math.min(0.25, d));
  }

  // Attach d3-zoom once the SVG exists.
  $effect(() => {
    if (!svg || !geo || zoomer) return;
    const { W, H } = geo;
    zoomer = d3zoom()
      .extent([[0, 0], [W, H]])
      .scaleExtent([1, 32])
      .wheelDelta(wheelDelta)
      .translateExtent([[-0.1 * W, -0.1 * H], [1.1 * W, 1.1 * H]])
      .filter((e) => {
        if (e.type === 'wheel') {
          if (mode === 'app' || e.ctrlKey || e.metaKey) return true;
          showHint('wheel');
          return false;
        }
        if (e.type === 'touchstart') return mode === 'app' || e.touches.length >= 2;
        return !e.ctrlKey && !e.button;
      })
      .on('zoom', (e) => {
        apply(e.transform);
        if (!following) link.broadcast(me, e.transform);
      })
      .on('end', (e) => {
        settled = e.transform.k;
        if (!following) link.broadcast(me, e.transform);
      });
    sel = select(svg).call(zoomer).on('dblclick.zoom', null);
    if (link.current) me.follow(link.current); // a linked map moved before this one loaded
  });

  function onpointermove(e) {
    if (e.pointerType === 'touch') return;
    const code = e.target?.dataset?.code;
    if (!code) return (hover = null);
    const r = wrap.getBoundingClientRect();
    hover = { code, x: e.clientX - r.left, y: e.clientY - r.top, w: r.width, h: r.height };
  }
  function onclick(e) {
    const code = e.target?.dataset?.code;
    if (!code) return;
    link.state.selected = link.state.selected === code ? null : code;
  }
  function onkeydown(e) {
    const step = 40;
    const k = { '+': 1.3, '=': 1.3, '-': 1 / 1.3, _: 1 / 1.3 }[e.key];
    if (k) zoomBy(k);
    else if (e.key === '0') flyTo('portugal');
    else if (e.key === 'Escape') link.state.selected = null;
    else if (e.key.startsWith('Arrow')) {
      const d = { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] }[e.key];
      sel.transition().duration(reduced() ? 0 : 150).call(zoomer.translateBy, d[0] / tr.k, d[1] / tr.k);
    } else return;
    e.preventDefault();
  }
  function ontouchmove(e) {
    if (mode === 'narrative' && e.touches.length === 1) showHint('touch');
  }

  function tip(code) {
    const p = byCode.get(code);
    const [v, n, show, lo, hi, na, raw] = vals.p[code];
    if (munLevel)
      return {
        name: p.mun, where: DISTRICTS[p.dist] ?? '', value: show ? value(lang, indicator, v) : null, ci: null, cmp: null,
        n: show ? t(lang, `ind.${indicator.code}.n`, { n: int(lang, n) }) : t(lang, `ind.${indicator.code}.thin`)
      };
    const mun = vals.mun?.[code.slice(0, 4)];
    const fmt = (x) => value(lang, indicator, x);
    return {
      name: p.name,
      where: `${p.mun} · ${DISTRICTS[p.dist] ?? ''}`,
      value: show ? fmt(v) : null,
      ci: show && lo != null ? t(lang, 'map.ci', { lo: fmt(lo), hi: fmt(hi) }) : null,
      n: na ? t(lang, `ind.${indicator.code}.na`)
        : show && raw != null ? t(lang, 'map.observed', { raw: fmt(raw), n: t(lang, `ind.${indicator.code}.n`, { n: int(lang, n) }) })
        : show || !indicator.show ? t(lang, `ind.${indicator.code}.n`, { n: int(lang, n) }) : t(lang, `ind.${indicator.code}.thin`, { n: int(lang, n) }),
      cmp: !show ? null
        : vals.pt == null ? (mun != null ? t(lang, 'map.mun.only', { mun: fmt(mun) }) : null)
        : mun != null ? t(lang, 'map.mun', { mun: fmt(mun), pt: fmt(vals.pt) }) : t(lang, 'map.pt', { pt: fmt(vals.pt) })
    };
  }
  const tipData = $derived(hover && vals && byCode ? tip(hover.code) : null);
</script>

<div class="map ramp-{indicator.ramp}" class:munlvl={munLevel} class:small class:app={mode === 'app'} bind:this={wrap}
     style:aspect-ratio={aspect} style:max-width={maxWidth}>
  {#if !geo || !vals}
    <img src={staticMap(indicator.code, version)} {alt} width="600" height={page.data.mapH} />
  {:else}
    <!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
    <svg bind:this={svg} viewBox="0 0 {geo.W} {geo.H}" role="application" aria-roledescription="map" aria-label={label}
         tabindex="0" class:mouse onpointerdown={() => (mouse = true)} onkeydown={(e) => { mouse = false; onkeydown(e); }} {ontouchmove}
         class="zk{settled >= 8 ? 4 : settled >= 4 ? 3 : settled >= 2 ? 2 : 1}"
         data-bin={link.state.bin ?? undefined}>
      <defs>
        <pattern id="{uid}-h" patternUnits="userSpaceOnUse" width={hatchSize} height={hatchSize}
                 patternTransform="rotate(45)">
          <rect width={hatchSize} height={hatchSize} class="nd" />
          <line x1="0" y1="0" x2="0" y2={hatchSize} class="hl" stroke-width={hatchSize / 4} />
        </pattern>
      </defs>
      <g {transform}>
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
        <g class="parishes" style:--hatch-fill="url(#{uid}-h)" {onpointermove} onpointerleave={() => (hover = null)} {onclick}>
          {#each geo.parishes as p (p.code)}
            <path d={p.d} class={cls(p.code)} data-code={p.code} />
          {/each}
        </g>
        {#if circles}
          <g class="circles" aria-hidden="true">
            {#each counts as k (k.code)}<circle cx={k.c[0]} cy={k.c[1]} r={k.r / settled} />{/each}
          </g>
        {/if}
        <path class="mun" d={geo.munMesh} />
        <path class="dist" d={geo.districtMesh} />
        <rect class="frame" x={box[0][0]} y={box[0][1]} width={box[1][0] - box[0][0]} height={box[1][1] - box[0][1]} />
        {#if hoverPath}<path class="hover" d={hoverPath} />{/if}
        {#if selectedPath}<path class="selected" d={selectedPath} />{/if}
      </g>
      {#if !small}
        <g class="labels" aria-hidden="true" style:font-size="{11 / unit}px" style:stroke-width="{3 / unit}px">
          <text x={boxLabel[0] + 4 / unit} y={boxLabel[1] + 12 / unit} class="box-label">{t(lang, 'map.madeira')}</text>
          {#each labels as l (l.name)}
            {@const [x, y] = place(l.at)}
            <text {x} {y} text-anchor="middle">{l.name}</text>
          {/each}
        </g>
      {/if}
    </svg>

    {#if settled >= 4 && !small}<div class="znote" aria-hidden="true">{t(lang, 'map.zoom.note')}</div>{/if}

    {#if scalebar}
      <div class="scalebar" aria-hidden="true">
        <span style:width="{scalebar.px}px"></span>{t(lang, 'map.km', { n: scalebar.km })}
      </div>
    {/if}

    <!-- no hover label over the selected parish: the side panel already shows it -->
    {#if tipData && hover.code !== link?.state.selected}
      <div class="tooltip" role="presentation"
           style:left="{hover.x > hover.w - 260 ? hover.x - 252 : hover.x + 12}px"
           style:top="{hover.y > hover.h - 140 ? hover.y - 120 : hover.y + 12}px">
        <div class="t-name">{tipData.name}</div>
        <div class="t-where">{tipData.where}</div>
        {#if tipData.value}<div class="t-value">{tipData.value}</div>{/if}
        {#if tipData.ci}<div class="t-ci">{tipData.ci}</div>{/if}
        <div class="t-n">{tipData.n}</div>
        {#if tipData.cmp}<div class="t-cmp">{tipData.cmp}</div>{/if}
      </div>
    {/if}

    {#if hint}
      <div class="hint" aria-live="polite">{t(lang, hint === 'wheel' ? 'map.hint.wheel' : 'map.hint.touch')}</div>
    {/if}
  {/if}
</div>

<style>
  .map { position: relative; width: 100%; margin-inline: auto; user-select: none; -webkit-user-select: none; }
  img, svg { display: block; width: 100%; height: 100%; }
  svg { touch-action: pan-y; cursor: grab; overflow: hidden; }
  .app svg { touch-action: none; }
  svg:active { cursor: grabbing; }
  svg:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
  svg.mouse:focus-visible { outline: none; }

  .parishes :global(path) {
    stroke: var(--parish-border); stroke-width: 0.4px; vector-effect: non-scaling-stroke;
    transition: opacity 150ms, fill 300ms;
  }
  .parishes :global(path.thin) { fill: var(--hatch-fill); }
  .parishes :global(path.na) { fill: var(--paper); }
  .parishes :global(path.base) { fill: var(--surface-tint); }
  .circles circle { fill: color-mix(in oklab, var(--r5) 55%, transparent); stroke: var(--r5); stroke-width: 0.6px; vector-effect: non-scaling-stroke; pointer-events: none; }
  .nd { fill: var(--nodata); }
  .hl { stroke: var(--hatch); }
  @media (max-width: 640px) { .parishes :global(path) { stroke-width: 0.25px; } }
  .small .parishes :global(path) { stroke-width: 0.15px; }
  .zk3 .parishes :global(path) { stroke-width: 0.6px; }
  .zk4 .parishes :global(path) { stroke-width: 0.75px; }

  .mun { fill: none; stroke: var(--mun-border); stroke-width: 0.5px; vector-effect: non-scaling-stroke; display: none; pointer-events: none; }
  .zk2 .mun, .zk3 .mun, .zk4 .mun { display: inline; }
  /* a map by município: each parish takes its município's colour and an outline of the same colour (no seams), so only
     the município borders show */
  .munlvl .parishes :global(path.b0) { stroke: var(--r1); } .munlvl .parishes :global(path.b1) { stroke: var(--r2); }
  .munlvl .parishes :global(path.b2) { stroke: var(--r3); } .munlvl .parishes :global(path.b3) { stroke: var(--r4); }
  .munlvl .parishes :global(path.b4) { stroke: var(--r5); }
  .munlvl .parishes :global(path.thin), .munlvl .parishes :global(path.na) { stroke: none; }
  .munlvl .mun { display: inline; }
  .dist { fill: none; stroke: var(--district-border); stroke-width: 0.7px; vector-effect: non-scaling-stroke; pointer-events: none; }
  .small .dist { stroke-width: 0.5px; }
  .frame { fill: none; stroke: var(--axis); stroke-width: 0.75px; vector-effect: non-scaling-stroke; pointer-events: none; }
  .hover { fill: none; stroke: var(--ink); stroke-width: 1px; vector-effect: non-scaling-stroke; pointer-events: none; }
  .selected { fill: none; stroke: var(--ink); stroke-width: 2px; vector-effect: non-scaling-stroke; pointer-events: none; }

  svg[data-bin] .parishes :global(path) { opacity: 0.25; }
  svg[data-bin='0'] .parishes :global(path.b0),
  svg[data-bin='1'] .parishes :global(path.b1),
  svg[data-bin='2'] .parishes :global(path.b2),
  svg[data-bin='3'] .parishes :global(path.b3),
  svg[data-bin='4'] .parishes :global(path.b4) { opacity: 1; }

  .labels text {
    font-family: var(--sans); font-weight: 700; fill: var(--ink); pointer-events: none;
    paint-order: stroke; stroke: var(--paper); stroke-linejoin: round;
  }
  .labels .box-label { fill: var(--ink-2); stroke: none; }

  .znote { position: absolute; right: 8px; bottom: 8px; max-width: 50%; text-align: right; font: 400 0.6875rem/1.3 var(--sans); color: var(--ink-2); pointer-events: none; }
  .scalebar { position: absolute; left: 8px; bottom: 8px; font: 400 0.75rem var(--sans); color: var(--ink-2); display: flex; align-items: flex-end; gap: 6px; pointer-events: none; }
  .scalebar span { height: 5px; border: 1px solid var(--ink-2); border-top: 0; }

  .tooltip {
    position: absolute; z-index: 5; max-width: 240px; pointer-events: none;
    background: var(--paper); border: 2px solid var(--ink); padding: 10px 12px;
    box-shadow: var(--shadow); font: 400 0.8125rem/1.35 var(--sans); color: var(--ink-2);
  }
  .t-name { color: var(--ink); font-weight: 800; }
  .t-value { color: var(--ink); font-weight: 850; font-size: 1.25rem; margin-top: 4px; font-variant-numeric: tabular-nums; }
  .t-cmp { margin-top: 4px; font-variant-numeric: tabular-nums; }

  .hint {
    position: absolute; inset: 50% auto auto 50%; transform: translate(-50%, -50%);
    background: color-mix(in oklab, var(--ink) 85%, transparent); color: var(--paper);
    padding: 8px 14px; border-radius: var(--radius); font: 500 0.875rem var(--sans); pointer-events: none;
  }
</style>
