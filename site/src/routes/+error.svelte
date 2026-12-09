<script>
  import { page } from '$app/state';
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  import AtlasMenu from '#lib/ui/AtlasMenu.svelte';
  const lang = $derived(page.url.pathname.includes('/en/') ? 'en' : 'pt');
</script>

<section class="col page-head">
  <h1>{page.status === 404 ? t(lang, '404.title') : page.status}</h1>
  <p class="standfirst">{t(lang, '404.lead')}</p>
  <nav aria-label={t(lang, 'nav.atlas')}><AtlasMenu {lang} current={null} /></nav>
  <p><a href={href('home', lang)}>{t(lang, '404.home')}</a></p>
</section>
