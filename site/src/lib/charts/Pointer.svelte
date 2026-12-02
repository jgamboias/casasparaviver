<script>
  // A share on the 0–100 deficit strip, marked by a black needle and flag (the label's pointer).
  let { value, text = '' } = $props(); // value 0–1; text: the formatted value for the flag (none: needle only)
  const ticks = [0, 20, 40, 60, 80, 100];
</script>

<div class="pointer ramp-deficit" aria-hidden="true">
  {#if text}<div class="flag" class:flip={value > 0.62} style:left="{value * 100}%"><span>{text}</span></div>{/if}
  <div class="strip">{#each [0, 1, 2, 3, 4] as b (b)}<i class="b{b}"></i>{/each}<i class="needle" style:left="{value * 100}%"></i></div>
  <div class="ticks">{#each ticks as v (v)}<span style:left="{v}%">{v}</span>{/each}</div>
</div>

<style>
  .pointer { position: relative; padding-top: 14px; margin-right: 8px; }
  .pointer:has(.flag) { padding-top: 32px; }
  .strip { position: relative; display: flex; height: 12px; }
  .strip .b0 { background: var(--r1); } .strip .b1 { background: var(--r2); } .strip .b2 { background: var(--r3); }
  .strip .b3 { background: var(--r4); } .strip .b4 { background: var(--r5); }
  .strip i:not(.needle) { flex: 1; }
  .needle { position: absolute; top: -10px; bottom: -3px; width: 0; border-left: 3px solid var(--ink); transform: translateX(-1.5px); }
  .flag { position: absolute; top: 0; transform: translateX(-1.5px); }
  .flag span {
    display: inline-block; white-space: nowrap; padding: 3px 18px 3px 7px; background: var(--ink); color: var(--paper);
    font: 850 0.875rem/1.2 var(--sans); font-variant-numeric: tabular-nums;
    clip-path: polygon(0 0, calc(100% - 9px) 0, 100% 50%, calc(100% - 9px) 100%, 0 100%);
  }
  .flag.flip { transform: translateX(calc(-100% + 1.5px)); }
  .flag.flip span { padding: 3px 7px 3px 18px; clip-path: polygon(9px 0, 100% 0, 100% 100%, 9px 100%, 0 50%); }
  .ticks { position: relative; height: 16px; margin-top: 4px; font: 500 0.6875rem var(--sans); color: var(--ink-2); font-variant-numeric: tabular-nums; }
  .ticks span { position: absolute; transform: translateX(-50%); }
  .ticks span:first-child { transform: none; }
</style>
