<script>
  // The method page: "the essentials" (from the messages, so its numbers stay generated), then methods.md (en) or
  // methods.pt.md (pt), rendered at build time. Decision tables are folded under "Alternatives considered".
  import { t } from '#lib/i18n/index.js';
  import { href } from '#lib/routes.js';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang, vars } = $props();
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

<article class="col prose">{@html data.html}</article>

<PrevNext {lang} id={data.route.id} />

<style>
  .essential { margin-top: var(--space-5); border: var(--rule); padding: var(--space-4) var(--space-5); line-height: 1.55; }
  .essential h2 { margin: 0 0 var(--space-3); font: 800 0.8125rem/1.3 var(--sans); letter-spacing: 0.06em; text-transform: uppercase; border: 0; padding: 0; }
  .essential ul { margin: 0; padding-left: 1.1em; display: grid; gap: var(--space-2); }
  .essential p { margin: var(--space-3) 0 0; font-size: 0.9375rem; }
  .prose { line-height: 1.55; }
  .prose :global(h1) { display: none; } /* the page header already carries the title */
  .prose :global(h2) { margin-top: var(--space-8); scroll-margin-top: var(--space-5); border-top: var(--rule); padding-top: var(--space-4); }
  .prose :global(h3) { margin-top: var(--space-6); font-size: 1.125rem; }
  .prose :global(ul), .prose :global(ol) { padding-left: 1.2em; }
  .prose :global(li) { margin-block: var(--space-1); }
  .prose :global(hr) { border: 0; border-top: 1px solid var(--grid); margin-block: var(--space-6); }
  .prose :global(.box) { background: var(--surface-tint); padding: var(--space-4) var(--space-5); font-size: 0.9375rem; }
  .prose :global(.table) { overflow-x: auto; margin-block: var(--space-4); }
  .prose :global(table) { border-collapse: collapse; font: 400 0.875rem/1.4 var(--sans); min-width: 32rem; }
  .prose :global(thead th) { border-bottom: 2px solid var(--ink); font-weight: 800; }
  .prose :global(th), .prose :global(td) { text-align: left; vertical-align: top; padding: 8px 10px; border-bottom: 1px solid var(--grid); }
  .prose :global(code) { font-size: 0.875em; }
  .prose :global(details.alt) { margin-block: var(--space-4); border: 2px solid var(--ink); padding: var(--space-2) var(--space-4); }
  .prose :global(details.alt summary) { cursor: pointer; font: 800 0.9375rem var(--sans); }
</style>
