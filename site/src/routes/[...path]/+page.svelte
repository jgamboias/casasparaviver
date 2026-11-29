<script>
  import { t, factVars } from '#lib/i18n/index.js';
  import { pages, href, pathOf } from '#lib/routes.js';
  import { resolve } from '$app/paths';
  import Home from '#lib/layouts/Home.svelte';
  import Indicators from '#lib/layouts/Indicators.svelte';
  import Indicator from '#lib/layouts/Indicator.svelte';

  let { data } = $props();
  const lang = $derived(data.lang);
  const vars = $derived(factVars(lang, data.facts));
  const layouts = { home: Home, indicators: Indicators, indicator: Indicator };
  const Layout = $derived(layouts[data.route.kind]);
  const titleKey = { home: 'home.title', indicators: 'indicators.title', indicator: 'glass.title' };
  const pageTitle = $derived(
    data.route.kind === 'home' ? t(lang, 'site.name') : `${t(lang, titleKey[data.route.kind])} · ${t(lang, 'site.name')}`
  );
</script>

<svelte:head>
  <title>{pageTitle}</title>
  <meta name="description" content={t(lang, data.route.kind === 'indicator' ? 'glass.standfirst' : data.route.kind === 'home' ? 'home.standfirst' : 'indicators.standfirst', vars)} />
  {#each ['pt', 'en'] as l (l)}
    <link rel="alternate" hreflang={l === 'pt' ? 'pt-PT' : 'en'} href={href(data.route.id, l)} />
  {/each}
</svelte:head>

<Layout {data} {lang} {vars} />
