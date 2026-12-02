<script>
  // The atlas in reading order: numbered sections (with the element pages under "As casas"), then downloads,
  // method, dictionary, glossary and about.
  import { href, pages, prefixOf } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  let { lang, current } = $props();
  const indPages = pages.filter((p) => p.kind === 'indicator');
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  const extra = [
    ['dados', 'nav.downloads', '#downloads'],
    ['metodo', 'method.kicker', ''],
    ['dicionario', 'nav.dictionary', ''],
    ['glossario', 'nav.glossary', ''],
    ['sobre', 'about.kicker', '']
  ];
  const cur = (id) => (current === id ? 'page' : undefined);
</script>

<ol class="atlas">
  {#each numbered as p (p.id)}
    <li>
      <a href={href(p.id, lang)} aria-current={cur(p.id)}><span class="num">{p.num}</span>{t(lang, `${prefixOf(p)}.kicker`)}</a>
      {#if p.id === 'indicadores'}
        <ol>
          {#each indPages as i (i.id)}
            <li><a href={href(i.id, lang)} aria-current={cur(i.id)}>{t(lang, `${prefixOf(i)}.kicker`).split(' · ').pop()}</a></li>
          {/each}
        </ol>
      {/if}
    </li>
  {/each}
</ol>
<ul class="extra">
  {#each extra as [id, key, hash] (key)}
    <li><a href={href(id, lang, hash)} aria-current={hash ? undefined : cur(id)}>{t(lang, key)}</a></li>
  {/each}
</ul>

<style>
  ol, ul { list-style: none; margin: 0; padding: 0; }
  ol ol { padding-left: 28px; }
  .extra { border-top: 1px solid var(--grid); margin-top: var(--space-2); padding-top: var(--space-1); }
  ol, ul { font: 500 0.9375rem/1.3 var(--sans); }
  a { display: flex; align-items: center; gap: var(--space-2); padding: 8px 0; text-decoration: none; }
  a:hover { text-decoration: underline; }
  a[aria-current] { font-weight: 800; box-shadow: inset 4px 0 0 var(--ink); padding-left: var(--space-3); }
  .num { font-variant-numeric: tabular-nums; font-weight: 800; width: 20px; }
</style>
