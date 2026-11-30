<script>
  // An indicator's own page (today: single glazing): the map, its definition and why it matters.
  import { t } from '#lib/i18n/index.js';
  import { byCode } from '#lib/indicators.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang, vars } = $props();
  const rows = ['counts', 'denominator', 'coverage', 'min', 'source'];
  const ind = byCode.glass_single;
</script>

<header class="col page-head" style="--section-accent: var(--ramp-winter-4)">
  <p class="kicker">{t(lang, 'glass.kicker')}</p>
  <h1>{t(lang, 'glass.title')}</h1>
  <p class="standfirst">{t(lang, 'glass.standfirst', vars)}</p>
</header>

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={[ind]} source={t(lang, 'fig.source')}
           notes={[t(lang, 'fig.note.thin', { count: data.thin, min_n: data.facts.min_n_eb }), t(lang, 'fig.note.azores')]} />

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
  <h2>{t(lang, 'glass.why.h')}</h2>
  <p>{t(lang, 'glass.why')}</p>
</section>

<PrevNext {lang} id={data.route.id} />

<style>
  .definition { background: var(--surface-tint); padding: var(--space-5); border-radius: var(--radius); font-size: 0.9375rem; }
  .definition .kicker { color: var(--ink-2); }
  dl { margin: 0; display: grid; grid-template-columns: max-content 1fr; gap: var(--space-2) var(--space-4); }
  dt { font-weight: 600; }
  dd { margin: 0; }
  h2 { margin-top: var(--space-7); }
  @media (max-width: 480px) { dl { grid-template-columns: 1fr; gap: 0; } dd { margin-bottom: var(--space-2); } }
</style>
