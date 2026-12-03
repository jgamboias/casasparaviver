<script>
  // The homepage's small graphics, one per box (HTML/SVG, no axes): a compact view of each analysis.
  //   stack  one 100% bar of parts: parts [{ label, value, cls }], optional range { lo, hi, label } marked above it
  //   cols   columns 0–100%, value on top, label below: rows [{ label, value }]
  //   dots   one dot per area on a 0–100% strip, the national value marked: values [], mark, ends [lo label, hi label]
  //   grid   100 squares, `filled` of them dark (per 100 homes)
  //   lines  two series of shares over x labels: x [], series [{ name, values, cls }]
  import { pct } from '#lib/i18n/index.js';
  let { lang, kind, parts = [], range = null, rows = [], values = [], mark = null, filled = 0, x = [], series = [], max = null } = $props();
  const colMax = $derived(max ?? Math.max(...rows.map((r) => r.value)));
  const W = 240, H = 64;
  const lmax = $derived(Math.max(...series.flatMap((s) => s.values)) * 1.1);
  const px = (i) => 4 + (i * (W - 8)) / Math.max(x.length - 1, 1);
  const py = (v) => H - 4 - (v / lmax) * (H - 8);
  const path = (vs) => vs.map((v, i) => `${i ? 'L' : 'M'}${px(i).toFixed(1)},${py(v).toFixed(1)}`).join('');
</script>

<div class="mini" aria-hidden="true">
  {#if kind === 'stack'}
    {#if range}
      <div class="m-rlab">{range.label}: {pct(lang, range.lo)}–{pct(lang, range.hi)}</div>
      <div class="m-range" style:margin-left="{range.lo * 100}%" style:width="{(range.hi - range.lo) * 100}%"></div>
    {/if}
    <div class="m-stack">{#each parts as p (p.label)}<i class={p.cls} style:width="{p.value * 100}%"></i>{/each}</div>
    <ul class="m-key">{#each parts as p (p.label)}<li><i class={p.cls}></i>{p.label} <b>{pct(lang, p.value)}</b></li>{/each}</ul>
  {:else if kind === 'cols'}
    <div class="m-cols">
      {#each rows as r (r.label)}
        <div class="m-col">
          <span class="m-v">{pct(lang, r.value)}</span>
          <i style:height="{(r.value / colMax) * 52}px"></i>
          <span class="m-lab">{r.label}</span>
        </div>
      {/each}
    </div>
  {:else if kind === 'dots'}
    <div class="m-dots">
      {#each values as v, i (i)}<i style:left="{v * 100}%"></i>{/each}
      {#if mark != null}<b class="m-mark" style:left="{mark * 100}%"></b>{/if}
    </div>
    <div class="m-ends"><span>0%</span><span>100%</span></div>
  {:else if kind === 'grid'}
    <div class="m-grid">{#each Array(100) as _, i (i)}<i class:m-on={i < filled}></i>{/each}</div>
  {:else if kind === 'lines'}
    <svg viewBox="0 0 {W} {H}" preserveAspectRatio="none">
      {#each series as s (s.name)}<path d={path(s.values)} class={s.cls} />{/each}
    </svg>
    <div class="m-xs"><span>{x[0]}</span><span>{x[x.length - 1]}</span></div>
    <ul class="m-key">{#each series as s (s.name)}<li><i class={s.cls}></i>{s.name} <b>{pct(lang, s.values[0])} → {pct(lang, s.values[s.values.length - 1])}</b></li>{/each}</ul>
  {/if}
</div>

<style>
  .mini { font: 500 0.75rem/1.3 var(--sans); color: var(--ink-2); position: relative; }
  .k1, .m-key .k1 { background: var(--ramp-deficit-5); } .k2, .m-key .k2 { background: var(--ramp-deficit-3); } .k3, .m-key .k3 { background: var(--grid); }
  .m-stack { display: flex; height: 18px; } .m-stack i { display: block; }
  .m-rlab { font-weight: 800; color: var(--ink); white-space: nowrap; margin-bottom: 2px; }
  .m-range { height: 7px; border: 2px solid var(--ink); border-bottom: 0; margin-bottom: 2px; }
  .m-key { list-style: none; margin: var(--space-2) 0 0; padding: 0; display: grid; gap: 2px; }
  .m-key li { display: grid; grid-template-columns: 10px 1fr auto; align-items: center; gap: 6px; }
  .m-key i { display: inline-block; width: 10px; height: 10px; flex: none; }
  .m-key b { color: var(--ink); font-weight: 800; font-variant-numeric: tabular-nums; }
  .m-cols { display: flex; gap: 4px; align-items: flex-end; }
  .m-col { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; align-items: stretch; text-align: center; }
  .m-col i { display: block; min-height: 1px; background: var(--ramp-deficit-4); }
  .m-col .m-v { color: var(--ink); font-weight: 800; font-variant-numeric: tabular-nums; }
  .m-col .m-lab { margin-top: 3px; font-size: 0.625rem; line-height: 1.15; overflow-wrap: anywhere; hyphens: auto; }
  .m-dots { position: relative; height: 24px; border-bottom: 1px solid var(--axis); margin-top: 6px; }
  .m-dots i { position: absolute; bottom: 4px; width: 11px; height: 11px; margin-left: -5.5px; border-radius: 50%; background: var(--ramp-deficit-4); opacity: 0.55; }
  .m-dots .m-mark { position: absolute; bottom: -4px; top: -6px; border-left: 3px solid var(--ink); transform: translateX(-1.5px); }
  .m-ends, .m-xs { display: flex; justify-content: space-between; margin-top: 2px; font-variant-numeric: tabular-nums; }
  .m-grid { display: grid; grid-template-columns: repeat(20, 1fr); gap: 2px; }
  .m-grid i { display: block; aspect-ratio: 1; background: var(--grid); }
  .m-grid i.m-on { background: var(--ink); }
  svg { display: block; width: 100%; height: 64px; overflow: visible; }
  path { fill: none; stroke-width: 2.5; vector-effect: non-scaling-stroke; }
  path.good, .m-key i.good { stroke: var(--class-a); background: var(--class-a); }
  path.poor, .m-key i.poor { stroke: var(--class-f); background: var(--class-f); }
</style>
