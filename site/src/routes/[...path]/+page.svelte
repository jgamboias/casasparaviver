<script>
  import { t, factVars } from '#lib/i18n/index.js';
  import { pages, href, pathOf } from '#lib/routes.js';
  import { resolve } from '$app/paths';
  import Home from '#lib/layouts/Home.svelte';
  import Indicators from '#lib/layouts/Indicators.svelte';
  import Indicator from '#lib/layouts/Indicator.svelte';
  import Chapter from '#lib/layouts/Chapter.svelte';

  let { data } = $props();
  const lang = $derived(data.lang);
  const vars = $derived(factVars(lang, data.facts));
  const layouts = { home: Home, indicators: Indicators, indicator: Indicator, chapter: Chapter };
  const Layout = $derived(layouts[data.route.kind]);
  const prefix = $derived({ home: 'home', indicators: 'indicators', indicator: 'glass' }[data.route.kind] ?? data.route.chapter);
  const pageTitle = $derived(
    data.route.kind === 'home' ? t(lang, 'site.name') : `${t(lang, `${prefix}.title`)} · ${t(lang, 'site.name')}`
  );
</script>

<svelte:head>
  <title>{pageTitle}</title>
  <meta name="description" content={t(lang, `${prefix}.standfirst`, vars)} />
  {#each ['pt', 'en'] as l (l)}
    <link rel="alternate" hreflang={l === 'pt' ? 'pt-PT' : 'en'} href={href(data.route.id, l)} />
  {/each}
</svelte:head>

<Layout {data} {lang} {vars} />
