<script>
  // Copied to build/404.html, which GitHub Pages serves for any unknown URL (one file, both languages).
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
</script>

<svelte:head><title>404 · Casas para viver</title></svelte:head>

<section class="col page-head">
  <h1>{t('pt', '404.title')}</h1>
  <p class="standfirst"><a href={href('home', 'pt')}>{t('pt', '404.home')}</a></p>
  <p class="standfirst" lang="en">{t('en', '404.title')} · <a href={href('home', 'en')}>{t('en', '404.home')}</a></p>
</section>
