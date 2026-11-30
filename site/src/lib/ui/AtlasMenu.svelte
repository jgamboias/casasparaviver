<script>
  // The atlas in reading order: numbered sections (with the indicator pages under "As casas"), then method and about.
  import { href, pages, prefixOf } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  import { indicators } from '#lib/indicators.js';
  let { lang, current } = $props();
  const indPages = indicators.filter((i) => i.page);
  const numbered = pages.filter((p) => p.num).sort((a, b) => a.num - b.num);
  const extra = ['metodo', 'sobre'].map((id) => pages.find((p) => p.id === id));
  const cur = (id) => (current === id ? 'page' : undefined);
</script>

<ol class="atlas">
  {#each numbered as p (p.id)}
    <li>
      <a href={href(p.id, lang)} aria-current={cur(p.id)}><span class="num">{p.num}</span>{t(lang, `${prefixOf(p)}.kicker`)}</a>
      {#if p.id === 'indicadores'}
        <ol>
          {#each indPages as i (i.code)}
            <li>
              <a href={href(i.page, lang)} aria-current={cur(i.page)}>
                <span class="sw ramp-{i.ramp}" aria-hidden="true"></span>{t(lang, `ind.${i.code}.long`)}
              </a>
            </li>
          {/each}
        </ol>
      {/if}
    </li>
  {/each}
</ol>
<ul class="extra">
  {#each extra as p (p.id)}
    <li><a href={href(p.id, lang)} aria-current={cur(p.id)}>{t(lang, `${prefixOf(p)}.kicker`)}</a></li>
  {/each}
</ul>

<style>
  ol, ul { list-style: none; margin: 0; padding: 0; }
  ol ol { padding-left: 28px; }
  .extra { border-top: 1px solid var(--grid); margin-top: var(--space-2); padding-top: var(--space-1); }
  a { display: flex; align-items: center; gap: var(--space-2); padding: 10px 0; text-decoration: none; }
  a:hover { text-decoration: underline; }
  a[aria-current] { font-weight: 600; box-shadow: inset 3px 0 0 var(--section-accent); padding-left: var(--space-2); }
  .num { font-variant-numeric: tabular-nums; color: var(--ink-2); width: 20px; }
  .sw { width: 12px; height: 12px; border-radius: 2px; background: var(--r4); }
</style>
