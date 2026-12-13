<script>
  // A page whose analysis is not published yet: its kicker and title, a coming-soon notice, what it will cover, and
  // links to what already exists.
  import { t } from '#lib/i18n/index.js';
  import { href, prefixOf } from '#lib/routes.js';
  import Rich from '#lib/ui/Rich.svelte';
  let { data, lang, vars } = $props();
  const p = $derived(prefixOf(data.route));
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, `${p}.kicker`)}</p>
  <h1>{t(lang, `${p}.title`)}</h1>
</header>

<section class="col"><div class="soon">
  <h2 class="label-h">{t(lang, 'soon.h')}</h2>
  <p>{t(lang, 'soon.text')}</p>
  <p class="what"><Rich {lang} text={t(lang, `${p}.soon`, vars)} /></p>
  <p class="links"><a href={href('as-pessoas', lang)}>{t(lang, 'people.kicker')}</a> · <a href={href('dados', lang, '#downloads')}>{t(lang, 'nav.downloads')}</a></p>
</div></section>


<style>
  .soon { border-top: var(--rule); padding-top: var(--space-4); }
  .soon p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
  .soon p + p { margin-top: var(--space-3); }
  .links { font: 800 0.9375rem var(--sans); }
</style>
