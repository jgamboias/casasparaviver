<script>
  // Copied to build/404.html, which GitHub Pages serves for any unknown URL (one file, both languages).
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  import AtlasMenu from '#lib/ui/AtlasMenu.svelte';
</script>

<svelte:head><title>404 · Casas para viver</title></svelte:head>

<section class="col page-head">
  <h1>{t('pt', '404.title')}</h1>
  <p class="standfirst">{t('pt', '404.lead')}</p>
  <nav aria-label={t('pt', 'nav.atlas')}><AtlasMenu lang="pt" current={null} /></nav>
  <p><a href={href('home', 'pt')}>{t('pt', '404.home')}</a></p>
  <div lang="en" class="en">
    <h2>{t('en', '404.title')}</h2>
    <p>{t('en', '404.lead')}</p>
    <nav aria-label={t('en', 'nav.atlas')}><AtlasMenu lang="en" current={null} /></nav>
    <p><a href={href('home', 'en')}>{t('en', '404.home')}</a></p>
  </div>
</section>

<style>
  .en { margin-top: var(--space-7); border-top: 1px solid var(--grid); padding-top: var(--space-5); }
</style>
