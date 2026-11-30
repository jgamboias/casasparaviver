<script>
  import { t, tr } from '#lib/i18n/index.js';
  import Rich from '#lib/ui/Rich.svelte';
  import Q1B from '#lib/figures/Q1B.svelte';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang, vars } = $props();
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'indicators.kicker')}</p>
  <h1>{t(lang, 'indicators.title')}</h1>
  <p class="standfirst"><Rich {lang} text={tr(lang, 'indicators.standfirst', vars)} /></p>
</header>

<Q1B {lang} version={data.version ?? ''} facts={data.facts} {vars} />

<PrevNext {lang} id={data.route.id} />
