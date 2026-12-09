<script>
  import { t, factVars, date } from '#lib/i18n/index.js';
  import { page } from '$app/state';
  import { pathOf, prefixOf } from '#lib/routes.js';
  import { URL as SITE } from '#lib/about.js';
  import Home from '#lib/layouts/Home.svelte';
  import Indicators from '#lib/layouts/Indicators.svelte';
  import Indicator from '#lib/layouts/Indicator.svelte';
  import Chapter from '#lib/layouts/Chapter.svelte';
  import Method from '#lib/layouts/Method.svelte';
  import Dictionary from '#lib/layouts/Dictionary.svelte';
  import About from '#lib/layouts/About.svelte';
  import Glossary from '#lib/layouts/Glossary.svelte';
  import Soon from '#lib/layouts/Soon.svelte';

  let { data } = $props();
  const lang = $derived(data.lang);
  // Message variables: every fact, plus the certificate release and the build date as readers see them.
  const manifest = $derived(page.data.manifest);
  const vars = $derived({
    ...factVars(lang, data.facts),
    release: date(lang, manifest.sce_release, { day: false }),
    built_date: date(lang, manifest.built)
  });
  const layouts = {
    home: Home, indicators: Indicators, indicator: Indicator, chapter: Chapter, method: Method, dictionary: Dictionary, about: About,
    glossary: Glossary
  };
  const Layout = $derived(data.route.soon ? Soon : layouts[data.route.kind]);
  const prefix = $derived(prefixOf(data.route));
  const pageTitle = $derived(`${t(lang, `${prefix}.title`)} · ${t(lang, 'site.name')}`);
  const description = $derived(data.route.soon ? t(lang, 'soon.text') : t(lang, `${prefix}.standfirst`, vars));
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
  <link rel="canonical" href={SITE + pathOf(data.route.id, lang)} />
  {#each ['pt', 'en'] as l (l)}
    <link rel="alternate" hreflang={l === 'pt' ? 'pt-PT' : 'en'} href={SITE + pathOf(data.route.id, l)} />
  {/each}
  <link rel="alternate" hreflang="x-default" href={SITE + pathOf(data.route.id, 'pt')} />
</svelte:head>

<Layout {data} {lang} {vars} />
