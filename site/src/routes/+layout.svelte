<script>
  import '#lib/theme/tokens.css';
  import '#lib/theme/base.css';
  import { page } from '$app/state';
  import { fontFaceCss, preload } from '#lib/theme/fonts.js';
  import Header from '#lib/ui/Header.svelte';
  import Footer from '#lib/ui/Footer.svelte';
  import { t } from '#lib/i18n/index.js';

  let { children, data } = $props();
  const lang = $derived(page.data.lang ?? 'pt');
  const route = $derived(page.data.route ?? null);
  // Prerendered pages get <html lang> from hooks.server.js; this keeps it right after client navigation.
  $effect(() => { document.documentElement.lang = lang === 'en' ? 'en' : 'pt-PT'; });
</script>

<svelte:head>
  {#each preload as href (href)}
    <link rel="preload" as="font" type="font/woff2" crossorigin="" {href} />
  {/each}
  {@html `<style>${fontFaceCss}</style>`}
</svelte:head>

<a class="skip visually-hidden" href="#main">{t(lang, 'nav.skip')}</a>
<Header {lang} {route} />
<main id="main">
  {@render children()}
</main>
<Footer {lang} {route} manifest={data.manifest} />

<style>
  .skip:focus { position: static !important; width: auto; height: auto; clip: auto; padding: var(--space-2); }
  main { min-height: 60vh; }
</style>
