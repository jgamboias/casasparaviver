<script>
  // A page whose analysis is not published yet: its kicker and title, and a coming-soon notice.
  import { t } from '#lib/i18n/index.js';
  import { prefixOf } from '#lib/routes.js';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang } = $props();
  const p = $derived(prefixOf(data.route));
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, `${p}.kicker`)}</p>
  <h1>{t(lang, `${p}.title`)}</h1>
</header>

<section class="col soon">
  <h2 class="label-h">{t(lang, 'soon.h')}</h2>
  <p>{t(lang, 'soon.text')}</p>
</section>

<PrevNext {lang} id={data.route.id} />

<style>
  .soon { border-top: var(--rule); padding-top: var(--space-4); }
  .soon p { margin: 0; font-size: 1.0625rem; line-height: 1.6; }
</style>
