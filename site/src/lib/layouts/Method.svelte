<script>
  // The method page: "the essentials" (from the messages, so its numbers stay generated), then methods.md (en) or
  // methods.pt.md (pt), rendered at build time. Decision tables are folded under "Alternatives considered".
  import { t } from '#lib/i18n/index.js';
  import { href } from '#lib/routes.js';
  let { data, lang, vars } = $props();
  // "On this page": the method's sections, from the rendered headings (their ids are the anchors the figures link to)
  const toc = $derived([...(data.html ?? '').matchAll(/<h2 id="([^"]+)">(.*?)<\/h2>/g)].map(([, id, h]) => ({ id, label: h.replace(/<[^>]+>/g, '') })));
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'method.kicker')}</p>
  <h1>{t(lang, 'method.title')}</h1>
  <p class="standfirst">{t(lang, 'method.standfirst')}</p>
</header>

<aside class="col"><div class="essential">
  <h2>{t(lang, 'method.essential.h')}</h2>
  <ul>
    {#each [1, 2, 3, 4, 5] as i (i)}<li>{t(lang, `method.essential.${i}`, vars)}</li>{/each}
  </ul>
  <p><a href={href('glossario', lang)}>{t(lang, 'method.glossary')}</a></p>
</div></aside>

<!-- wide screens: the contents list stays beside the text, in the empty right-hand column -->
<div class="col mbody">
  <nav class="toc" aria-labelledby="toc-h">
    <h2 id="toc-h" class="label-h">{t(lang, 'nav.onpage')}</h2>
    <ol>{#each toc as s (s.id)}<li><a href="#{s.id}">{s.label}</a></li>{/each}</ol>
  </nav>
  <article class="prose">{@html data.html}</article>
</div>


<style>
  .essential { margin-block: var(--space-5) var(--space-6); border: var(--rule); padding: var(--space-4) var(--space-5); line-height: 1.55; }
  .essential h2 { margin: 0 0 var(--space-3); font: 800 0.8125rem/1.3 var(--sans); letter-spacing: 0.06em; text-transform: uppercase; border: 0; padding: 0; }
  .essential ul { margin: 0; padding-left: 1.1em; display: grid; gap: var(--space-2); }
  .essential p { margin: var(--space-3) 0 0; font-size: 0.9375rem; }
  .prose { line-height: 1.55; }
  .prose :global(h1) { display: none; } /* the page header already carries the title */
  .prose :global(h2) { margin-top: var(--space-8); scroll-margin-top: var(--space-5); border-top: var(--rule); padding-top: var(--space-4); }
  .prose :global(h3) { margin-top: var(--space-6); font-size: 1.125rem; }
  .prose :global(ul), .prose :global(ol) { padding-left: 1.2em; }
  .prose :global(li) { margin-block: var(--space-1); }
  .prose :global(hr) { border: 0; border-top: 1px solid var(--grid); margin-block: var(--space-6); margin-inline: 0; }
  .toc { margin-bottom: var(--space-6); }
  @media (min-width: 1200px) {
    .mbody { display: grid; grid-template-columns: minmax(0, var(--col)) minmax(14rem, 18rem); column-gap: var(--space-8); align-items: start; }
    .mbody > * { max-width: none; }
    .toc { grid-column: 2; grid-row: 1; position: sticky; top: var(--space-5); max-height: calc(100vh - 2 * var(--space-5)); overflow-y: auto; margin: var(--space-8) 0 0; }
    .prose { grid-column: 1; grid-row: 1; }
  }
  .toc ol { margin: 0; padding-left: 1.4em; display: grid; gap: var(--space-1); font: 600 0.9375rem/1.4 var(--sans); }
  .prose :global(.box) { background: var(--surface-tint); padding: var(--space-4) var(--space-5); font-size: 0.9375rem; }
  .prose :global(.table) { overflow-x: auto; margin-block: var(--space-4); }
  /* a table wider than the screen: a fade at the right edge shows that it scrolls sideways */
  .prose :global(.table) {
    background: linear-gradient(to right, var(--paper) 30%, transparent) left / 2rem 100% no-repeat local,
                linear-gradient(to left, var(--paper) 30%, transparent) right / 2rem 100% no-repeat local,
                linear-gradient(to right, rgb(0 0 0 / 0.14), transparent) left / 0.75rem 100% no-repeat scroll,
                linear-gradient(to left, rgb(0 0 0 / 0.14), transparent) right / 0.75rem 100% no-repeat scroll;
  }
  .prose :global(table) { border-collapse: collapse; font: 400 0.875rem/1.4 var(--sans); min-width: 32rem; }
  .prose :global(thead th) { border-bottom: 2px solid var(--ink); font-weight: 800; }
  .prose :global(th), .prose :global(td) { text-align: left; vertical-align: top; padding: 8px 10px; border-bottom: 1px solid var(--grid); }
  .prose :global(code) { font-size: 0.875em; }
  .prose :global(details.alt) { margin-block: var(--space-4); border: 2px solid var(--ink); padding: var(--space-2) var(--space-4); }
  .prose :global(details.alt summary) { cursor: pointer; font: 800 0.9375rem var(--sans); }
</style>
