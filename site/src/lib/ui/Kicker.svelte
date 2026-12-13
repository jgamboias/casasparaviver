<script>
  // A page's kicker. On a sub-page (a route with `parent`) it is a breadcrumb: "As casas · Paredes", with the chapter
  // linked; a kicker without " · " links as a whole.
  import { t } from '#lib/i18n/index.js';
  import { href } from '#lib/routes.js';
  let { lang, text, parent = null } = $props();
  const parts = $derived(text.split(' · '));
</script>

{#if parent && parts.length > 1}
  <nav class="kicker crumbs" aria-label={t(lang, 'nav.crumbs')}><a href={href(parent, lang)}>{parts[0]}</a><span aria-hidden="true">·</span><span aria-current="page">{parts.slice(1).join(' · ')}</span></nav>
{:else if parent}
  <nav class="kicker crumbs" aria-label={t(lang, 'nav.crumbs')}><a href={href(parent, lang)}>{text}</a></nav>
{:else}
  <p class="kicker">{text}</p>
{/if}

<style>
  .crumbs { gap: 0.5em; }
  .crumbs a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
  .crumbs a:hover { text-decoration-thickness: 2px; }
</style>
