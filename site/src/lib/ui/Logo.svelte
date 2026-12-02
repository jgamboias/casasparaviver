<script>
  // The wordmark: four stacked label arrows (good → weak) and the name in a black arrow, like the label's pointer.
  // `inverse` draws the name arrow in the band colours (white on black).
  let { name, inverse = false, small = false } = $props();
  const arrows = [
    ['var(--class-a)', 14], ['var(--class-c)', 19], ['var(--class-e)', 24], ['var(--class-f)', 29]
  ];
</script>

<span class="logo" class:inverse class:small>
  <svg class="mark" viewBox="0 0 32 30" aria-hidden="true">
    {#each arrows as [c, w], i (c)}
      <path d="M0 {i * 7.5}h{w - 3}l3 3l-3 3H0z" fill={c} />
    {/each}
  </svg>
  <span class="name">{name}</span>
</span>

<style>
  .logo { display: inline-flex; align-items: center; gap: 8px; }
  .mark { width: 32px; height: 30px; flex: none; }
  .name {
    display: inline-flex; align-items: center; height: 34px; padding: 0 30px 0 12px; white-space: nowrap;
    font: 900 1.125rem/1 var(--sans); letter-spacing: -0.01em; text-transform: uppercase;
    background: var(--ink); color: var(--paper);
    clip-path: polygon(0 0, calc(100% - 16px) 0, 100% 50%, calc(100% - 16px) 100%, 0 100%);
  }
  .inverse .name { background: var(--band-ink); color: var(--band); }
  .small .mark { width: 26px; height: 24px; }
  .small .name { height: 30px; font-size: 1rem; padding: 0 26px 0 10px; }
</style>
