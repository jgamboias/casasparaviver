<script>
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  let { lang, route } = $props();
  const id = $derived(route?.id ?? 'home');
  const other = $derived(lang === 'pt' ? 'en' : 'pt');
  // Carry the query string over (explorer state is language-neutral codes: ?i= indicator, ?f= parish), read at click time.
  let search = $state('');
  $effect(() => { search = location.search; });
</script>

<span class="switch" role="group" aria-label={t(lang, 'nav.lang')}>
  {#each ['pt', 'en'] as l (l)}
    {#if l === lang}
      <b lang={l}>{l.toUpperCase()}</b>
    {:else}
      <a lang={l} hreflang={l} href={href(id, other) + search} aria-label={l === 'en' ? 'English' : 'Português'}
         onclick={(e) => (e.currentTarget.href = href(id, other) + location.search)}>{l.toUpperCase()}</a>
    {/if}
    {#if l === 'pt'}<span aria-hidden="true">·</span>{/if}
  {/each}
</span>

<style>
  /* the same gap on both sides of the dot, whichever language is current */
  .switch { display: inline-flex; align-items: center; gap: 6px; font: 500 0.8125rem var(--sans); white-space: nowrap; }
  b { font-weight: 700; padding: var(--space-2) 0; }
  a { display: inline-block; padding: var(--space-2) 0; }
</style>
