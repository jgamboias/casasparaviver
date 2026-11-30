<script>
  // The method page: methods.md (en) or methods.pt.md (pt), rendered at build time.
  import { t } from '#lib/i18n/index.js';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang } = $props();
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'method.kicker')}</p>
  <h1>{t(lang, 'method.title')}</h1>
  <p class="standfirst">{t(lang, 'method.standfirst')}</p>
</header>

<article class="col prose">{@html data.html}</article>

<PrevNext {lang} id={data.route.id} />

<style>
  .prose { line-height: 1.55; }
  .prose :global(h1) { display: none; } /* the page header already carries the title */
  .prose :global(h2) { margin-top: var(--space-8); scroll-margin-top: var(--space-5); }
  .prose :global(h3) { margin-top: var(--space-6); font-size: 1.0625rem; }
  .prose :global(ul), .prose :global(ol) { padding-left: 1.2em; }
  .prose :global(li) { margin-block: var(--space-1); }
  .prose :global(hr) { border: 0; border-top: 1px solid var(--grid); margin-block: var(--space-6); }
  .prose :global(.box) { background: var(--surface-tint); border-radius: var(--radius); padding: var(--space-4) var(--space-5); font-size: 0.9375rem; }
  .prose :global(.table) { overflow-x: auto; margin-block: var(--space-4); }
  .prose :global(table) { border-collapse: collapse; font-size: 0.875rem; min-width: 32rem; }
  .prose :global(th), .prose :global(td) { text-align: left; vertical-align: top; padding: 8px 10px; border-bottom: 1px solid var(--grid); }
  .prose :global(code) { font-size: 0.875em; }
</style>
