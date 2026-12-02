<script>
  // The wordmark: the label's four arrows (good → weak) inside a house, and the name in a black arrow, like the
  // label's pointer. `inverse` draws the house and name arrow in the band colours (white on black).
  let { name, inverse = false, small = false } = $props();
  const arrows = [
    ['var(--class-a)', 11, 14], ['var(--class-c)', 16, 21.5], ['var(--class-e)', 21, 29], ['var(--class-f)', 23, 36.5]
  ];
</script>

<span class="logo" class:inverse class:small>
  <svg class="mark" viewBox="0 0 36 46.5" aria-hidden="true">
    <path class="house" d="M0 14L18 0L36 14V46.5H0Z" />
    {#each arrows as [c, w, y] (c)}
      <path d="M5 {y}h{w}l3 3l-3 3H5z" fill={c} />
    {/each}
  </svg>
  <span class="name">{name}</span>
</span>

<style>
  .logo { display: inline-flex; align-items: center; gap: 8px; }
  .mark { width: 30px; height: 38.75px; flex: none; }
  .house { fill: var(--ink); }
  .inverse .house { fill: var(--band-ink); }
  .name {
    display: inline-flex; align-items: center; height: 34px; padding: 0 30px 0 12px; white-space: nowrap;
    font: 900 1.125rem/1 var(--sans); letter-spacing: -0.01em; text-transform: uppercase;
    background: var(--ink); color: var(--paper);
    clip-path: polygon(0 0, calc(100% - 16px) 0, 100% 50%, calc(100% - 16px) 100%, 0 100%);
  }
  .inverse .name { background: var(--band-ink); color: var(--band); }
  .small .mark { width: 26px; height: 33.6px; }
  .small .name { height: 30px; font-size: 1rem; padding: 0 26px 0 10px; }
</style>
