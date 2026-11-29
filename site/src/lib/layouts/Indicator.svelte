<script>
  import { t } from '#lib/i18n/index.js';
  import Q1A from '#lib/figures/Q1A.svelte';
  let { data, lang, vars } = $props();
  const rows = ['counts', 'denominator', 'coverage', 'min', 'source'];
</script>

<header class="col page-head" style="--section-accent: var(--ramp-winter-4)">
  <p class="kicker">{t(lang, 'glass.kicker')}</p>
  <h1>{t(lang, 'glass.title')}</h1>
  <p class="standfirst">{t(lang, 'glass.standfirst', vars)}</p>
</header>

<Q1A {lang} version={data.version ?? ''} facts={data.facts} {vars} thin={data.thin} />

<section class="col">
  <div class="definition">
    <p class="kicker">{t(lang, 'glass.def.kicker')}</p>
    <dl>
      {#each rows as r (r)}
        <dt>{t(lang, `glass.def.${r}`)}</dt>
        <dd>{t(lang, `glass.def.${r}.v`, vars)}</dd>
      {/each}
    </dl>
  </div>
</section>

<style>
  .definition { background: var(--surface-tint); padding: var(--space-5); border-radius: var(--radius); font-size: 0.9375rem; }
  .definition .kicker { color: var(--ink-2); }
  dl { margin: 0; display: grid; grid-template-columns: max-content 1fr; gap: var(--space-2) var(--space-4); }
  dt { font-weight: 600; }
  dd { margin: 0; }
  @media (max-width: 480px) { dl { grid-template-columns: 1fr; gap: 0; } dd { margin-bottom: var(--space-2); } }
</style>
