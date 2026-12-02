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
  .figure { margin-block: var(--space-8); }
  .head { border-top: var(--rule); padding-top: var(--space-5); }
  .title { font: 800 1.5rem/1.1 var(--sans); letter-spacing: -0.02em; max-width: 52rem; }
  @media (min-width: 640px) { .title { font-size: 1.875rem; } }
  .subtitle { color: var(--ink-2); font: 400 0.9375rem/1.45 var(--sans); margin: var(--space-2) 0 0; max-width: var(--col); }
  .lede { margin: var(--space-4) 0 0; max-width: var(--col); font: 400 0.9375rem/1.5 var(--serif); padding: var(--space-3) var(--space-4); background: var(--surface-tint); }
  .controls { margin-top: var(--space-5); }
  .legend { margin-top: var(--space-4); }
  .howto { margin-top: var(--space-4); font: 400 0.875rem var(--sans); color: var(--ink-2); max-width: var(--col); }
  .howto summary { cursor: pointer; color: var(--ink); font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; font-size: 0.8125rem; width: max-content; }
  .howto-body { margin-top: var(--space-2); font: 400 0.9375rem/1.5 var(--serif); color: var(--ink); }
  .howto-body :global(p) { margin: 0 0 var(--space-2); }
  .plot { margin-top: var(--space-5); container-type: inline-size; }
  .foot { margin-top: var(--space-4); font: 400 0.75rem/1.5 var(--sans); color: var(--ink-2); max-width: 64rem; }
  .foot p { margin: 0 0 var(--space-1); }
  .links { display: flex; flex-wrap: wrap; gap: var(--space-2) var(--space-5); margin-top: var(--space-3) !important; font: 800 0.8125rem var(--sans); text-transform: uppercase; letter-spacing: 0.04em; color: var(--ink); }
  .links a { text-decoration: none; }
  .links a:hover { text-decoration: underline; }
  .links a[download]::before { content: '↓ '; }
  .data { flex-basis: 100%; order: 2; display: none; }
  :global(.js) .data { display: block; }
  .data[open] { order: 0; }
  .data summary { cursor: pointer; width: max-content; }
  .data > :global(:not(summary)) { text-transform: none; letter-spacing: normal; font-weight: 400; }
</style>
