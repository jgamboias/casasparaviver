<script>
  import { href } from '#lib/routes.js';
  import { t } from '#lib/i18n/index.js';
  import { indicators } from '#lib/indicators.js';
  let { lang, current } = $props();
  const indPages = indicators.filter((i) => i.page);
</script>

<ol class="atlas">
  <li>
    <a href={href('indicadores', lang)} aria-current={current === 'indicadores' ? 'page' : undefined}>
      <span class="num">5</span>{t(lang, 'indicators.kicker')}
    </a>
    <ol>
      {#each indPages as i (i.code)}
        <li>
          <a href={href(i.page, lang)} aria-current={current === i.page ? 'page' : undefined}>
            <span class="sw ramp-{i.ramp}" aria-hidden="true"></span>{t(lang, `ind.${i.code}.long`)}
          </a>
        </li>
      {/each}
    </ol>
  </li>
</ol>

<style>
  ol { list-style: none; margin: 0; padding: 0; }
  ol ol { padding-left: 28px; }
  a { display: flex; align-items: center; gap: var(--space-2); padding: 10px 0; text-decoration: none; }
  a:hover { text-decoration: underline; }
  a[aria-current] { font-weight: 600; box-shadow: inset 3px 0 0 var(--section-accent); padding-left: var(--space-2); }
  .num { font-variant-numeric: tabular-nums; color: var(--ink-2); width: 20px; }
  .sw { width: 12px; height: 12px; border-radius: 2px; background: var(--r4); }
</style>
