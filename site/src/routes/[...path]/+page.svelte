<script>
  import { t, factVars } from '#lib/i18n/index.js';
  import { href, pathOf, prefixOf } from '#lib/routes.js';
  import { URL as SITE } from '#lib/about.js';
  import Home from '#lib/layouts/Home.svelte';
  import Indicators from '#lib/layouts/Indicators.svelte';
  import Indicator from '#lib/layouts/Indicator.svelte';
  import Chapter from '#lib/layouts/Chapter.svelte';
  import Method from '#lib/layouts/Method.svelte';
  import Dictionary from '#lib/layouts/Dictionary.svelte';
  import About from '#lib/layouts/About.svelte';

  let { data } = $props();
  const lang = $derived(data.lang);
  const vars = $derived(factVars(lang, data.facts));
  const layouts = { home: Home, indicators: Indicators, indicator: Indicator, chapter: Chapter, method: Method, dictionary: Dictionary, about: About };
  const Layout = $derived(layouts[data.route.kind]);
  const prefix = $derived(prefixOf(data.route));
  const pageTitle = $derived(
    data.route.kind === 'home' ? `${t(lang, 'site.name')} · ${t(lang, 'home.title')}` : `${t(lang, `${prefix}.title`)} · ${t(lang, 'site.name')}`
  );
  const description = $derived(t(lang, `${prefix}.standfirst`, vars));
</script>

<svelte:head>
  <title>{pageTitle}</title>
  <meta name="description" content={description} />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content={t(lang, 'site.name')} />
  <meta property="og:title" content={pageTitle} />
  <meta property="og:description" content={description} />
  <meta property="og:url" content={SITE + pathOf(data.route.id, lang)} />
  <meta property="og:image" content={`${SITE}social/${lang}.png`} />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="628" />
  <meta property="og:locale" content={lang === 'pt' ? 'pt_PT' : 'en_GB'} />
  <meta name="twitter:card" content="summary_large_image" />
  {#each ['pt', 'en'] as l (l)}
    <link rel="alternate" hreflang={l === 'pt' ? 'pt-PT' : 'en'} href={href(data.route.id, l)} />
  {/each}
</svelte:head>

<Layout {data} {lang} {vars} />
