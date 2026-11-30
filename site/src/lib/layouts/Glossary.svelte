<script>
  // The glossary (E34): every term the pages mark with a dotted underline, in reading order, each with its anchor.
  import { t } from '#lib/i18n/index.js';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  import { GLOSSARY } from '#lib/glossary.js';
  let { data, lang } = $props();
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'gloss.kicker')}</p>
  <h1>{t(lang, 'gloss.title')}</h1>
  <p class="standfirst">{t(lang, 'gloss.standfirst')}</p>
</header>

<section class="col">
  <dl>
    {#each GLOSSARY as k (k)}
      <dt id={k}>{t(lang, `gloss.${k}.t`)}</dt>
      <dd>{t(lang, `gloss.${k}.d`)}</dd>
    {/each}
  </dl>
</section>

<PrevNext {lang} id={data.route.id} />

<style>
  dl { margin: 0; }
  dt { font: 600 1.0625rem var(--serif); margin-top: var(--space-5); scroll-margin-top: var(--space-6); }
  dt:target { box-shadow: inset 3px 0 0 var(--ink); padding-left: var(--space-2); }
  dd { margin: var(--space-1) 0 0; line-height: 1.55; }
</style>
