<script>
  // A framing chapter: heading, the chapter's map (one indicator at a time), the computed findings.
  // Every number in the text comes from the facts files (no hand-typed numbers).
  import { t } from '#lib/i18n/index.js';
  import { inGroup, FILES } from '#lib/indicators.js';
  import { csvUrl, downloadName } from '#lib/viz/mapdata.js';
  import { href } from '#lib/routes.js';
  import MapSwitch from '#lib/figures/MapSwitch.svelte';
  import PrevNext from '#lib/ui/PrevNext.svelte';
  let { data, lang, vars } = $props();
  const c = $derived(data.route.chapter);
  const points = $derived(Array.from({ length: +t(lang, `${c}.points`) }, (_, i) => t(lang, `${c}.point.${i + 1}`, vars)));
  const ACCENT = { climate: 'var(--ramp-summer-4)', people: 'var(--ramp-people-4)', data: 'var(--ink)' };
  const INITIAL = { climate: 'heat_risk' };
  const azores = $derived(t(lang, c === 'people' ? 'fig.note.azores.people' : 'fig.note.azores'));
  const kb = (bytes) => `${Math.round(bytes / 1024).toLocaleString(lang === 'en' ? 'en-GB' : 'pt-PT')} KB`;
</script>

<header class="col page-head" style="--section-accent: {ACCENT[c]}">
  <p class="kicker">{t(lang, `${c}.kicker`)}</p>
  <h1>{t(lang, `${c}.title`)}</h1>
  <p class="standfirst">{t(lang, `${c}.standfirst`, vars)}</p>
</header>

<MapSwitch {lang} version={data.version ?? ''} facts={data.facts} {vars} options={inGroup(c)} initial={INITIAL[c] ?? null}
           source={t(lang, `fig.source.${c}`)} notes={[t(lang, `${c}.fig.note`), azores]} />

<section class="col">
  <ul class="points">
    {#each points as p (p)}<li>{p}</li>{/each}
  </ul>
  {#if c === 'data'}
    <h2>{t(lang, 'data.downloads')}</h2>
    <ul class="files">
      <li><a href={href('dicionario', lang)}>{t(lang, 'data.files')}</a></li>
      {#each Object.keys(FILES) as k (k)}
        <li>
          <a href={csvUrl(data.version ?? '', k)} download={downloadName(k, lang)}>{downloadName(k, lang)}</a> · {t(lang, `data.file.${k}`)}
          <span class="meta">{t(lang, 'data.file.meta', { size: kb(data.sizes?.[k] ?? 0), build_id: data.facts.build_id })}</span>
        </li>
      {/each}
    </ul>
    <p class="excel">{t(lang, 'data.excel')}</p>
  {/if}
</section>

<PrevNext {lang} id={data.route.id} />

<style>
  .points { margin: 0; padding-left: 1.1em; display: grid; gap: var(--space-3); line-height: 1.5; }
  h2 { margin-top: var(--space-7); }
  .files { padding-left: 1.1em; display: grid; gap: var(--space-3); font-size: 0.9375rem; }
  .files a { overflow-wrap: anywhere; }
  .meta { display: block; font-size: 0.8125rem; color: var(--ink-2); }
  .excel { font-size: 0.875rem; color: var(--ink-2); }
</style>
