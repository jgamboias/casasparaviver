<script>
  import { t } from '#lib/i18n/index.js';
  import Q1B from '#lib/figures/Q1B.svelte';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang, vars } = $props();
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'indicators.kicker')}</p>
  <h1>{t(lang, 'indicators.title')}</h1>
  <p class="standfirst">{t(lang, 'indicators.standfirst', vars)}</p>
</header>

<Q1B {lang} version={data.version ?? ''} facts={data.facts} {vars} />

<PrevNext {lang} id={data.route.id} />
