<script>
  // A framing chapter: heading, the chapter's map (one indicator at a time), the computed findings.
  // Every number in the text comes from the facts files (no hand-typed numbers).
  import { t } from '#lib/i18n/index.js';
  import { inGroup, FILES } from '#lib/indicators.js';
  import { csvUrl } from '#lib/viz/mapdata.js';
  import { asset } from '$app/paths';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  let { data, lang, vars } = $props();
  const c = $derived(data.route.chapter);
  const points = $derived(Array.from({ length: +t(lang, `${c}.points`) }, (_, i) => t(lang, `${c}.point.${i + 1}`, vars)));
  const ACCENT = { climate: 'var(--ramp-summer-4)', people: 'var(--ramp-people-4)', data: 'var(--ink)' };
</script>

<header class="col page-head" style="--section-accent: {ACCENT[c]}">
  <p class="kicker">{t(lang, `${c}.kicker`)}</p>
  <h1>{t(lang, `${c}.title`)}</h1>
  <p class="standfirst">{t(lang, `${c}.standfirst`, vars)}</p>
</header>

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} options={inGroup(c)}
           title={t(lang, `${c}.fig.title`, vars)} source={t(lang, `fig.source.${c}`)}
           notes={[t(lang, `${c}.fig.note`), t(lang, 'fig.note.azores')]} {vars} />

<section class="col">
  <ul class="points">
    {#each points as p (p)}<li>{p}</li>{/each}
  </ul>
  {#if c === 'data'}
    <h2>{t(lang, 'data.downloads')}</h2>
    <ul class="files">
      <li><a href={asset('data/README.md')}>README.md</a> · {t(lang, 'data.files')}</li>
      {#each Object.entries(FILES) as [k, f] (k)}
        <li><a href={csvUrl(data.version ?? '', k)} download>{f}</a> · {t(lang, `data.file.${k}`)}</li>
      {/each}
    </ul>
  {/if}
</section>

<style>
  .points { margin: 0; padding-left: 1.1em; display: grid; gap: var(--space-3); line-height: 1.5; }
  h2 { margin-top: var(--space-7); }
  .files { padding-left: 1.1em; display: grid; gap: var(--space-2); font-size: 0.9375rem; }
</style>
