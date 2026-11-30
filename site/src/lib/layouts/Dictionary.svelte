<script>
  // The public data dictionary (C45): one table per downloadable file, in plain words.
  import { t } from '#lib/i18n/index.js';
  import { asset } from '$app/paths';
  import { DICTIONARY } from '#lib/dictionary.js';
  let { lang } = $props();
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'dict.kicker')}</p>
  <h1>{t(lang, 'dict.title')}</h1>
  <p class="standfirst">{t(lang, 'dict.standfirst')}</p>
</header>

<section class="col">
  {#each DICTIONARY as f (f.file)}
    <h2 id={f.file}>{f[lang]}</h2>
    <p class="file"><code>{f.file}</code></p>
    <div class="scroll">
      <table>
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
  h2 { margin-top: var(--space-7); }
  .file { margin: 0 0 var(--space-3); color: var(--ink-2); }
  .scroll { overflow-x: auto; }
  table { border-collapse: collapse; font-size: 0.875rem; width: 100%; min-width: 30rem; }
  th, td { text-align: left; vertical-align: top; padding: 6px 10px; border-bottom: 1px solid var(--grid); }
  td:first-child { white-space: nowrap; }
  .tech { margin-top: var(--space-7); }
</style>
