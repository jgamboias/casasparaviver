<script>
  // The homepage's small graphics, one per box (HTML/SVG, no axes): a compact view of each analysis.
  //   cols   columns 0–100%, value on top, label below: rows [{ label, value, lo? }]; with lo, the column's lower part
  //          (0–lo) is dark and the rest light; key [{ label, cls }] names the two parts; a row with `quiet` shows neither value nor
  //          label (many narrow columns: only the ends are written); `ends` [left, right] labels the two ends of the
  //          axis under the columns instead of each column
  //   pie    one share of a whole: value, labels [the share's label, the rest's label]
  //   hbars  horizontal bars, label left, value right: rows [{ label, value, lo?, strong? }]; with lo, a range lo–value
  //   years  one 100% column per year, split in three: rows [{ year, good, poor, old? }]; key [good, middle, poor labels];
  //          marker: the label of the dashed line before the first year that is not `old`
  import { pct } from '#lib/i18n/index.js';
  let { lang, kind, rows = [], key = [], value = 0, labels = [], max = null, marker = null, ends = null } = $props();
  const top = $derived(max ?? Math.max(...rows.map((r) => r.value)));
  const range = (r) => (r.lo != null ? `${pct(lang, r.lo)}–${pct(lang, r.value)}` : pct(lang, r.value));
  // pie: the share as a slice from 12 o'clock, clockwise
  const R = 40;
  const slice = $derived.by(() => {
    const a = 2 * Math.PI * value, x = R * Math.sin(a), y = -R * Math.cos(a);
    return `M0,0 L0,${-R} A${R},${R} 0 ${value > 0.5 ? 1 : 0} 1 ${x.toFixed(2)},${y.toFixed(2)} Z`;
  });
  const breakAt = $derived(rows.findIndex((r, i) => i > 0 && rows[i - 1].old && !r.old));
</script>

<div class="mini" aria-hidden="true">
  {#if kind === 'cols'}
    <div class="m-cols">
      {#each rows as r (r.label)}
        <div class="m-col" title="{r.label}: {range(r)}">
          <span class="m-v">{r.quiet ? '\u00a0' : pct(lang, r.value)}</span>
          <span class="m-bar" style:height="{(r.value / top) * 56}px">
            {#if r.lo != null}<i class="k2" style:flex-grow={r.value - r.lo}></i><i class="k1" style:flex-grow={r.lo}></i>
            {:else}<i class="k1" style:flex-grow="1"></i>{/if}
          </span>
          {#if !ends}<span class="m-lab">{r.quiet ? '\u00a0' : r.label}</span>{/if}
        </div>
      {/each}
    </div>
    {#if ends}<p class="m-ends"><span>{ends[0]}</span><span>{ends[1]}</span></p>{/if}
    {#if key.length}<ul class="m-key">{#each key as k (k.label)}<li><i class={k.cls}></i>{k.label}</li>{/each}</ul>{/if}
  {:else if kind === 'pie'}
    <div class="m-pie">
      <svg viewBox="-42 -42 84 84"><circle r={R} class="rest" /><path d={slice} class="on" /></svg>
      <ul class="m-key">
        <li><i class="k1"></i>{labels[0]} <b>{pct(lang, value)}</b></li>
        <li><i class="k3"></i>{labels[1]} <b>{pct(lang, 1 - value)}</b></li>
      </ul>
    </div>
  {:else if kind === 'hbars'}
    <div class="m-hbars">
      {#each rows as r (r.label)}
        <span class="m-hl" class:m-strong={r.strong}>{r.label}</span>
        <span class="m-track" title="{r.label}: {range(r)}">
          {#if r.lo != null}<i class="k1" style:width="{(r.lo / top) * 100}%"></i><i class="k2" style:width="{((r.value - r.lo) / top) * 100}%"></i>
          {:else}<i class={r.strong ? 'k1' : 'k2'} style:width="{(r.value / top) * 100}%"></i>{/if}
        </span>
        <b class="m-hv">{range(r)}</b>
      {/each}
    </div>
  {:else if kind === 'years'}
    <div class="m-years">
      {#each rows as r, i (r.year)}
        {#if i === breakAt}<span class="m-break" title={marker}></span>{/if}
        <div class="m-year" title="{r.year}: {key[0]} {pct(lang, r.good)} · {key[2]} {pct(lang, r.poor)}">
          <span class="m-bar"><i class="good" style:flex-grow={r.good}></i><i class="k3" style:flex-grow={1 - r.good - r.poor}></i><i class="poor" style:flex-grow={r.poor}></i></span>
          <span class="m-lab">{i === 0 || i === rows.length - 1 || i === breakAt ? r.year : '\u00a0'}</span>
        </div>
      {/each}
    </div>
    {#if marker}<p class="m-note"><span class="m-dash"></span>{marker}</p>{/if}
    <ul class="m-key">
      <li><i class="good"></i>{key[0]} <b>{pct(lang, rows[0].good)} → {pct(lang, rows[rows.length - 1].good)}</b></li>
      <li><i class="k3"></i>{key[1]}</li>
      <li><i class="poor"></i>{key[2]} <b>{pct(lang, rows[0].poor)} → {pct(lang, rows[rows.length - 1].poor)}</b></li>
    </ul>
  {/if}
</div>

<style>
  .mini { font: 500 0.75rem/1.3 var(--sans); color: var(--ink-2); position: relative; }
  .k1 { background: var(--ramp-deficit-5); } .k2 { background: var(--ramp-deficit-3); } .k3 { background: var(--grid); }
  .good { background: var(--class-a); } .poor { background: var(--class-f); }
  i { display: block; }
  .m-key { list-style: none; margin: var(--space-2) 0 0; padding: 0; display: grid; gap: 2px; }
  .m-key li { display: grid; grid-template-columns: 10px 1fr auto; align-items: center; gap: 6px; }
  .m-key i { width: 10px; height: 10px; }
  .m-key b, .m-hv, .m-v { color: var(--ink); font-weight: 800; font-variant-numeric: tabular-nums; }

  .m-cols, .m-years { display: flex; gap: 4px; align-items: flex-end; }
  .m-col, .m-year { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; align-items: stretch; text-align: center; }
  .m-bar { display: flex; flex-direction: column; gap: 2px; min-height: 1px; }
  .m-bar i { min-height: 0; flex-basis: 0; }
  .m-lab { margin-top: 3px; font-size: 0.625rem; line-height: 1.15; overflow-wrap: anywhere; hyphens: auto; }

  .m-ends { margin: 3px 0 0; display: flex; justify-content: space-between; gap: var(--space-2); font-size: 0.625rem; line-height: 1.15; }
  .m-ends span:last-child { text-align: right; }
  .m-pie { display: grid; grid-template-columns: 84px 1fr; gap: var(--space-3); align-items: center; }
  .m-pie svg { width: 84px; height: 84px; display: block; }
  .m-pie .rest { fill: var(--grid); } .m-pie .on { fill: var(--ramp-deficit-5); stroke: var(--paper); stroke-width: 2; }
  .m-pie .m-key { margin: 0; }

  .m-hbars { display: grid; grid-template-columns: auto 1fr auto; gap: 6px 8px; align-items: center; }
  .m-hl { white-space: nowrap; }
  .m-hl.m-strong { color: var(--ink); font-weight: 800; }
  .m-track { display: flex; gap: 2px; height: 14px; }
  .m-hv { text-align: right; white-space: nowrap; }

  .m-years { height: 72px; }
  .m-year .m-bar { height: 56px; }
  .m-break { align-self: stretch; margin-bottom: 15px; border-left: 2px dashed var(--ink); }
  .m-note { margin: var(--space-2) 0 0; display: flex; align-items: center; gap: 6px; }
  .m-dash { display: inline-block; height: 12px; border-left: 2px dashed var(--ink); }
</style>
