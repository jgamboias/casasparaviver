<script>
  // Table view of a parish map: every parish, sortable (A–Z by default), searchable by parish or município name.
  // Shows the adjusted estimate, the observed value and the count behind it; thin parishes are named, not blanked.
  import { t, int, value } from '#lib/i18n/index.js';
  import { loadGeo, loadValues } from './mapdata.js';
  let { lang, indicator, version } = $props();
  const uid = $props.id();
  let rows = $state(null);
  let sortKey = $state('name');
  let desc = $state(false);
  let q = $state('');
  const est = $derived(indicator.col?.endsWith('_eb'));

  $effect(() => {
    Promise.all([loadGeo(version), loadValues(indicator.code, version)]).then(([g, v]) => {
      rows = g.parishes.map((p) => {
        const [val, n, show, , , na, raw] = v.p[p.code];
        return { code: p.code, name: p.name, mun: p.mun, v: show ? val : null, raw: show ? raw : null, n, na: !!na };
      });
    });
  });

  const fold = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const sorted = $derived.by(() => {
    if (!rows) return [];
    const f = fold(q.trim());
    const k = sortKey;
    const dir = desc ? -1 : 1;
    return rows
      .filter((r) => !f || fold(r.name).includes(f) || fold(r.mun).includes(f))
      .sort((a, b) => {
        const x = a[k], y = b[k];
        if (x == null) return 1;
        if (y == null) return -1;
        return typeof x === 'string' ? dir * x.localeCompare(y, 'pt') : dir * (x - y);
      });
  });
  function sortBy(k) {
    if (sortKey === k) desc = !desc;
    else { sortKey = k; desc = k !== 'name' && k !== 'mun'; }
  }
  const aria = (k) => (sortKey === k ? (desc ? 'descending' : 'ascending') : 'none');
  const name = $derived(t(lang, `ind.${indicator.code}.name`));
  const cell = (r, x) => (r.na ? t(lang, 'fig.table.na') : r.v == null ? t(lang, 'fig.table.thin') : value(lang, indicator, x));
</script>

<div class="filter">
  <label for="{uid}-q">{t(lang, 'table.filter.label')}</label>
  <input id="{uid}-q" type="search" bind:value={q} autocomplete="off" />
</div>
<div class="scroll">
  {#if rows}
    <table>
      <thead>
        <tr>
          <th aria-sort={aria('name')}><button onclick={() => sortBy('name')}>{t(lang, 'fig.table.parish')}</button></th>
          <th aria-sort={aria('mun')}><button onclick={() => sortBy('mun')}>{t(lang, 'fig.table.mun')}</button></th>
          <th class="num" aria-sort={aria('v')}><button onclick={() => sortBy('v')}>{est ? t(lang, 'fig.table.estimated', { name }) : name}</button></th>
          {#if est}<th class="num" aria-sort={aria('raw')}><button onclick={() => sortBy('raw')}>{t(lang, 'fig.table.observed')}</button></th>{/if}
          <th class="num" aria-sort={aria('n')}><button onclick={() => sortBy('n')}>{t(lang, `ind.${indicator.code}.ncol`)}</button></th>
        </tr>
      </thead>
      <tbody>
        {#each sorted as r (r.code)}
          <tr>
            <td>{r.name}</td>
            <td>{r.mun}</td>
            <td class="num" class:muted={r.v == null}>{cell(r, r.v)}</td>
            {#if est}<td class="num">{r.raw == null ? '' : value(lang, indicator, r.raw)}</td>{/if}
            <td class="num">{int(lang, r.n)}</td>
          </tr>
        {/each}
      </tbody>
    </table>
    {#if !sorted.length}<p class="empty">{t(lang, 'table.filter.empty')}</p>{/if}
  {/if}
</div>

<style>
  .filter { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-2); margin-top: var(--space-3); font: 500 0.875rem var(--sans); }
  .filter label { color: var(--ink-2); }
  input { font: 400 0.9375rem var(--sans); color: var(--ink); background: var(--paper); border: 1px solid var(--ink-2); border-radius: var(--radius); padding: 0 10px; min-height: 36px; min-width: 16rem; }
  @media (pointer: coarse) { input { min-height: 44px; } }
  .scroll { max-height: 420px; overflow: auto; margin-top: var(--space-3); border: 1px solid var(--grid); }
  table { border-collapse: collapse; width: 100%; font: 400 0.8125rem/1.3 var(--sans); color: var(--ink); }
  th, td { padding: 6px 10px; text-align: left; border-bottom: 1px solid var(--grid); }
  thead th { position: sticky; top: 0; background: var(--paper); }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .muted { color: var(--ink-2); }
  th button { all: unset; cursor: pointer; font-weight: 600; }
  th button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
  th[aria-sort='descending'] button::after { content: ' ↓'; }
  th[aria-sort='ascending'] button::after { content: ' ↑'; }
  .empty { padding: var(--space-3); margin: 0; }
</style>
