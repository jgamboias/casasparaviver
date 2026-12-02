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
  dl { margin: 0; border-bottom: 2px solid var(--ink); }
  dt { font: 800 1.25rem/1.2 var(--sans); letter-spacing: -0.01em; border-top: 2px solid var(--ink); padding-top: var(--space-3); margin-top: var(--space-4); scroll-margin-top: var(--space-6); }
  dt:target { box-shadow: inset 6px 0 0 var(--ink); padding-left: var(--space-3); }
  dd { margin: var(--space-2) 0 var(--space-4); line-height: 1.55; }
</style>
