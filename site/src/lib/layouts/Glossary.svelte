<script>
  // The glossary (E34): every term the pages mark with a dotted underline, in reading order, each with its anchor.
  import { t } from '#lib/i18n/index.js';
  import { GLOSSARY } from '#lib/glossary.js';
  let { data, lang } = $props();
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'gloss.kicker')}</p>
  <h1>{t(lang, 'gloss.title')}</h1>
  <p class="standfirst">{t(lang, 'gloss.standfirst')}</p>
</header>

<nav class="col terms" aria-labelledby="terms-h">
  <p><span id="terms-h" class="label-h">{t(lang, 'gloss.index')}</span>
    {#each GLOSSARY as k, i (k)}{#if i}<span aria-hidden="true">{' · '}</span>{/if}<a href="#{k}">{t(lang, `gloss.${k}.t`)}</a>{/each}
  </p>
</nav>

<section class="col">
  <dl>
    {#each GLOSSARY as k (k)}
      <dt id={k}>{t(lang, `gloss.${k}.t`)}</dt>
      <dd>{t(lang, `gloss.${k}.d`)}</dd>
    {/each}
  </dl>
</section>


<style>
  .terms { margin-bottom: var(--space-6); }
  .terms p { margin: 0; font: 600 0.9375rem/1.7 var(--sans); }
  .terms .label-h { display: inline; margin-right: var(--space-2); }
  dl { margin: 0; border-bottom: 2px solid var(--ink); }
  dt { font: 800 1.25rem/1.2 var(--sans); letter-spacing: -0.01em; border-top: 2px solid var(--ink); padding-top: var(--space-3); margin-top: var(--space-4); scroll-margin-top: var(--space-6); }
  dt:target { box-shadow: inset 6px 0 0 var(--ink); padding-left: var(--space-3); }
  dd { margin: var(--space-2) 0 var(--space-4); line-height: 1.55; }
</style>
