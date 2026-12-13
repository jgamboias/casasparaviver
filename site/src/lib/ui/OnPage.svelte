<script>
  // "On this page": the page's sections as in-page links, under the lead of a long page. items [{ id, label, href? }]:
  // an item with href is a sub-page (shown last, with an arrow), not an anchor
  import { t } from '#lib/i18n/index.js';
  let { lang, items } = $props();
</script>

<nav class="col onpage" aria-labelledby="onpage-h">
  <p><span id="onpage-h" class="label-h">{t(lang, 'nav.onpage')}</span>
    {#each items as it, i (it.id)}{#if i}<span aria-hidden="true">{' · '}</span>{/if}<a href={it.href ?? `#${it.id}`} class:sub={it.href}>{it.label}{#if it.href}{' →'}{/if}</a>{/each}
  </p>
</nav>

<style>
  .onpage { margin-top: var(--space-5); }
  .onpage p { margin: 0; font: 600 0.9375rem/1.7 var(--sans); }
  .onpage .label-h { display: inline; margin-right: var(--space-2); }
  .onpage .sub { font-weight: 800; }
</style>
