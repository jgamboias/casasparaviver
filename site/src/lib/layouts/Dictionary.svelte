<script>
  // The public data dictionary (C45): one table per downloadable file, in plain words, titled with the name the
  // file downloads under (and its name on the server).
  import { t, tr } from '#lib/i18n/index.js';
  import { asset } from '$app/paths';
  import { DICTIONARY } from '#lib/dictionary.js';
  import { downloadName } from '#lib/viz/mapdata.js';
  import Rich from '#lib/ui/Rich.svelte';
  import Kicker from '#lib/ui/Kicker.svelte';
  let { lang, data } = $props();
</script>

<header class="col page-head">
  <Kicker {lang} text={t(lang, 'dict.kicker')} parent={data.route.parent} />
  <h1>{t(lang, 'dict.title')}</h1>
  <p class="standfirst">{t(lang, 'dict.standfirst')}</p>
</header>

<section class="wide">
  <h2>{t(lang, 'dict.glossary.h')}</h2>
  <ul class="gloss">
    {#each ['eb', 'lohi', 'cohort', 'mask'] as k (k)}<li><Rich {lang} text={tr(lang, `dict.gloss.${k}`)} /></li>{/each}
  </ul>
  {#each DICTIONARY as f (f.file)}
    <h2 id={f.file}>{f[lang]}</h2>
    <p class="file"><code>{downloadName(f.key, lang)}</code> <span>({t(lang, 'dict.server', { file: f.file })})</span></p>
    <p class="swipe">{t(lang, 'dict.swipe')}</p>
    <div class="scroll">
      <table>
        <colgroup><col class="c1" /><col class="c2" /><col class="c3" /></colgroup>
        <thead><tr><th>{t(lang, 'dict.col')}</th><th>{t(lang, 'dict.meaning')}</th><th>{t(lang, 'dict.unit')}</th></tr></thead>
        <tbody>
          {#each f.rows as [col, pt, en, unit] (col)}
            <tr><td><code>{col}</code></td><td>{lang === 'pt' ? pt : en}</td><td>{unit[lang]}</td></tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/each}
  <p class="tech"><a href={asset('data/README.md')}>{t(lang, 'dict.tech')}</a></p>
</section>

<style>
  h2 { margin-top: var(--space-7); margin-bottom: var(--space-3); border-top: var(--rule); padding-top: var(--space-4); }
  .gloss { padding-left: 1.1em; display: grid; gap: var(--space-2); line-height: 1.5; }
  .file { margin: 0 0 var(--space-2); overflow-wrap: anywhere; }
  .file span { color: var(--ink-2); font-size: 0.8125rem; }
  .swipe { display: none; margin: 0 0 var(--space-2); font-size: 0.8125rem; color: var(--ink-2); }
  @media (max-width: 639px) { .swipe { display: block; } }
  .scroll { overflow-x: auto; }
  table { border-collapse: collapse; font: 400 0.875rem/1.4 var(--sans); width: 100%; min-width: 30rem; }
  thead th { background: var(--ink); color: var(--paper); font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; font-size: 0.75rem; }
  th, td { text-align: left; vertical-align: top; padding: 6px 10px; border-bottom: 1px solid var(--grid); }
  table { table-layout: fixed; }
  .c1 { width: 30%; } .c2 { width: 50%; } .c3 { width: 20%; }
  td:first-child { overflow-wrap: anywhere; }
  .gloss, .file, .tech { max-width: var(--col); }
  .tech { margin-top: var(--space-7); }
</style>
