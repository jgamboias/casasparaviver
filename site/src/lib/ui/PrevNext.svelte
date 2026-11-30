<script>
  // Previous / next page in reading order, at the foot of each page.
  import { href, neighbours, pages, prefixOf } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  let { lang, id } = $props();
  const pair = $derived(neighbours(id).map((n) => (n ? pages.find((p) => p.id === n) : null)));
  const label = (p) => (p.kind === 'indicator' ? t(lang, `${prefixOf(p)}.title`) : t(lang, `${prefixOf(p)}.kicker`));
</script>

{#if pair[0] || pair[1]}
  <nav class="wide prevnext" aria-label="{t(lang, 'nav.prev')} / {t(lang, 'nav.next')}">
    {#if pair[0]}<a class="prev" href={href(pair[0].id, lang)}><span>← {t(lang, 'nav.prev')}</span>{label(pair[0])}</a>{:else}<span></span>{/if}
    {#if pair[1]}<a class="next" href={href(pair[1].id, lang)}><span>{t(lang, 'nav.next')} →</span>{label(pair[1])}</a>{/if}
  </nav>
{/if}

<style>
  .prevnext { display: flex; justify-content: space-between; gap: var(--space-4); margin-top: var(--space-8); border-top: 1px solid var(--grid); padding-top: var(--space-4); }
  a { display: flex; flex-direction: column; gap: 2px; text-decoration: none; font: 600 1rem var(--serif); max-width: 48%; }
  a:hover { text-decoration: underline; }
  a span { font: 500 0.75rem var(--sans); color: var(--ink-2); text-transform: uppercase; letter-spacing: 0.06em; }
  .next { text-align: right; margin-left: auto; }
</style>
