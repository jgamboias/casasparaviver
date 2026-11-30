<script>
  // Table view of a parish map: every parish, sortable, thin parishes shown without a value.
  import { t, int, value } from '#lib/i18n/index.js';
  import { loadGeo, loadValues } from './mapdata.js';
  let { lang, indicators, version } = $props();
  let rows = $state(null);
  // svelte-ignore state_referenced_locally
  let sortKey = $state(indicators[0].code); // initial sort only
  let desc = $state(true);

  $effect(() => {
    Promise.all([loadGeo(version), ...indicators.map((i) => loadValues(i.code, version))]).then(([g, ...vs]) => {
      rows = g.parishes.map((p) => {
        const r = { code: p.code, name: p.name, mun: p.mun };
        indicators.forEach((ind, j) => {
          const [v, n, show] = vs[j].p[p.code];
          r[ind.code] = show ? v : null;
          r['n_' + ind.code] = n;
        });
        return r;
      });
    });
  });

  const sorted = $derived.by(() => {
    if (!rows) return [];
    const k = sortKey;
    const dir = desc ? -1 : 1;
    return [...rows].sort((a, b) => {
      const x = a[k], y = b[k];
      if (x == null) return 1;
      if (y == null) return -1;
      return typeof x === 'string' ? dir * x.localeCompare(y, 'pt') : dir * (x - y);
    });
  });
  function sortBy(k) {
    if (sortKey === k) desc = !desc;
    else { sortKey = k; desc = typeof rows[0][k] !== 'string'; }
  }
  const aria = (k) => (sortKey === k ? (desc ? 'descending' : 'ascending') : 'none');
</script>

<div class="scroll">
  {#if rows}
    <table>
      <thead>
        <tr>
          <th aria-sort={aria('name')}><button onclick={() => sortBy('name')}>{t(lang, 'fig.table.parish')}</button></th>
          <th aria-sort={aria('mun')}><button onclick={() => sortBy('mun')}>{t(lang, 'fig.table.mun')}</button></th>
          {#each indicators as i (i.code)}
            <th class="num" aria-sort={aria(i.code)}><button onclick={() => sortBy(i.code)}>{i.col?.endsWith('_eb') ? t(lang, 'fig.table.estimated', { name: t(lang, `ind.${i.code}.name`) }) : t(lang, `ind.${i.code}.name`)}</button></th>
          {/each}
          {#if indicators.length === 1}
            <th class="num" aria-sort={aria('n_' + indicators[0].code)}><button onclick={() => sortBy('n_' + indicators[0].code)}>{t(lang, `ind.${indicators[0].code}.ncol`)}</button></th>
          {/if}
        </tr>
      </thead>
      <tbody>
        {#each sorted as r (r.code)}
          <tr>
            <td>{r.name}</td>
            <td>{r.mun}</td>
            {#each indicators as i (i.code)}<td class="num">{value(lang, i, r[i.code])}</td>{/each}
            {#if indicators.length === 1}<td class="num">{int(lang, r['n_' + indicators[0].code])}</td>{/if}
          </tr>
        {/each}
      </tbody>
    </table>
  {/if}
</div>

<style>
  .scroll { max-height: 420px; overflow: auto; margin-top: var(--space-3); border: 1px solid var(--grid); }
  table { border-collapse: collapse; width: 100%; font: 400 0.8125rem/1.3 var(--sans); color: var(--ink); }
  th, td { padding: 6px 10px; text-align: left; border-bottom: 1px solid var(--grid); }
  thead th { position: sticky; top: 0; background: var(--paper); }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  th button { all: unset; cursor: pointer; font-weight: 600; }
  th button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
  th[aria-sort='descending'] button::after { content: ' ↓'; }
  th[aria-sort='ascending'] button::after { content: ' ↑'; }
</style>
