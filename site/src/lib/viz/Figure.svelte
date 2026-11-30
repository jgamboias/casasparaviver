<script>
  // The figure frame shared by every figure (site-proposal.md §4). `subtitle` is text or a snippet; `lede` is a note
  // that belongs right under the title (e.g. why walls have two readings).
  import { t } from '#lib/i18n/index.js';
  let {
    lang, title, subtitle, lede = null, source, notes = [], download, downloadName, method, controls, legend, howto, table, children,
    wide = true, ramp, open = $bindable(false)
  } = $props();
</script>

<figure class="figure {wide ? 'wide' : 'col'} {ramp ? `ramp-${ramp}` : ''}">
  <figcaption class="head">
    <h2 class="title">{title}</h2>
    {#if subtitle}<p class="subtitle">{#if typeof subtitle === 'function'}{@render subtitle()}{:else}{subtitle}{/if}</p>{/if}
    {#if lede}<p class="lede">{lede}</p>{/if}
  </figcaption>
  {#if controls}<div class="controls">{@render controls()}</div>{/if}
  {#if legend}<div class="legend">{@render legend()}</div>{/if}
  {#if howto}
    <details class="howto">
      <summary>{t(lang, 'fig.howto')}</summary>
      <div class="howto-body">{@render howto()}</div>
    </details>
  {/if}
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
      {#if download}<a href={download} download={downloadName ?? ''}>{t(lang, 'fig.download')}</a>{/if}
      {#if method}<a href={method}>{t(lang, 'fig.method')}</a>{/if}
    </p>
  </div>
</figure>

<style>
  .figure { margin-block: var(--space-7); }
  .title { font-size: 1.125rem; line-height: 1.25; max-width: var(--col); }
  @media (min-width: 640px) { .title { font-size: 1.25rem; } }
  .subtitle { color: var(--ink-2); font-size: 0.9375rem; line-height: 1.45; margin: var(--space-2) 0 0; max-width: var(--col); }
  .lede { margin: var(--space-3) 0 0; max-width: var(--col); font-size: 0.875rem; line-height: 1.5; padding: var(--space-2) var(--space-3); background: var(--surface-tint); border-radius: var(--radius); }
  .controls, .legend { margin-top: var(--space-4); }
  .howto { margin-top: var(--space-3); font-size: 0.875rem; color: var(--ink-2); max-width: var(--col); }
  .howto summary { cursor: pointer; color: var(--ink); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.18em; width: max-content; }
  .howto-body { margin-top: var(--space-2); line-height: 1.5; }
  .howto-body :global(p) { margin: 0 0 var(--space-2); }
  .plot { margin-top: var(--space-4); container-type: inline-size; }
  .foot { margin-top: var(--space-3); padding-bottom: var(--space-3); border-bottom: 1px solid var(--grid); font-size: 0.75rem; line-height: 1.45; color: var(--ink-2); }
  .foot p { margin: 0 0 var(--space-1); }
  .links { display: flex; flex-wrap: wrap; gap: var(--space-4); margin-top: var(--space-2) !important; font-size: 0.8125rem; color: var(--ink); }
  .data { flex-basis: 100%; order: 2; display: none; }
  :global(.js) .data { display: block; }
  .data[open] { order: 0; }
  .data summary { cursor: pointer; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.18em; width: max-content; }
</style>
