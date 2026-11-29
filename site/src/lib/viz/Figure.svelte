<script>
  // The figure frame shared by every figure (site-proposal.md §4).
  import { t } from '#lib/i18n/index.js';
  let { lang, title, subtitle, source, notes = [], download, controls, legend, table, children, wide = true, ramp } = $props();
  let open = $state(false);
</script>

<figure class="figure {wide ? 'wide' : 'col'} {ramp ? `ramp-${ramp}` : ''}">
  <figcaption class="head">
    <h2 class="title">{title}</h2>
    {#if subtitle}<p class="subtitle">{subtitle}</p>{/if}
  </figcaption>
  {#if controls}<div class="controls">{@render controls()}</div>{/if}
  {#if legend}<div class="legend">{@render legend()}</div>{/if}
  <div class="plot">{@render children()}</div>
  <div class="foot">
    <p class="source">{source}</p>
    {#each notes as n (n)}<p class="note">{n}</p>{/each}
    <p class="links">
      {#if table}
        <details class="data" bind:open>
          <summary>{t(lang, 'fig.data')}</summary>
          {#if open}{@render table()}{/if}
        </details>
      {/if}
      {#if download}<a href={download} download>{t(lang, 'fig.download')}</a>{/if}
    </p>
  </div>
</figure>

<style>
  .figure { margin-block: var(--space-7); }
  .title { font-size: 1.125rem; line-height: 1.25; max-width: var(--col); }
  @media (min-width: 640px) { .title { font-size: 1.25rem; } }
  .subtitle { color: var(--ink-2); font-size: 0.9375rem; line-height: 1.45; margin: var(--space-2) 0 0; max-width: var(--col); }
  .controls, .legend { margin-top: var(--space-4); }
  .plot { margin-top: var(--space-4); container-type: inline-size; }
  .foot { margin-top: var(--space-3); padding-bottom: var(--space-3); border-bottom: 1px solid var(--grid); font-size: 0.75rem; line-height: 1.45; color: var(--ink-2); }
  .foot p { margin: 0 0 var(--space-1); }
  .links { display: flex; flex-wrap: wrap; gap: var(--space-4); margin-top: var(--space-2) !important; font-size: 0.8125rem; color: var(--ink); }
  .data { flex-basis: 100%; order: 2; display: none; }
  :global(.js) .data { display: block; }
  .data[open] { order: 0; }
  summary { cursor: pointer; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.18em; width: max-content; }
</style>
