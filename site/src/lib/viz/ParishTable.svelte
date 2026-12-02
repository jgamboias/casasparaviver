<script>
  // Table view of a map: every parish (or município, on município maps), sortable (A–Z by default), searchable by
  // parish or município name. Shows the value on the map, its likely range, the parish's own value and the count
  // behind it; thin parishes are named, not blanked. A row's name shows that parish on the map.
  import { t, int, value } from '#lib/i18n/index.js';
  import { loadGeo, loadValues } from './mapdata.js';
  let { lang, indicator, version, onpick = null } = $props();
  const uid = $props.id();
  let rows = $state(null);
  let sortKey = $state('name');
  let desc = $state(false);
  let q = $state('');
  const munLevel = $derived(indicator.level === 'mun');
  const est = $derived(indicator.col?.endsWith('_eb'));
  const ci = $derived(!!indicator.lo);

  $effect(() => {
    Promise.all([loadGeo(version), loadValues(indicator.code, version)]).then(([g, v]) => {
      const seen = new Set();
      rows = g.parishes
        .filter((p) => !munLevel || (!seen.has(p.code.slice(0, 4)) && seen.add(p.code.slice(0, 4))))
        .map((p) => {
          const [val, n, show, lo, hi, na, raw] = v.p[p.code];
          return {
            code: p.code, name: munLevel ? p.mun : p.name, mun: p.mun, v: show ? val : null, lo, hi, raw, n, na: !!na, show: !!show
          };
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
  const cell = (r) => (r.na ? t(lang, 'fig.table.na') : r.v == null ? t(lang, 'fig.table.thin') : value(lang, indicator, r.v));
  const fmt = (x) => value(lang, indicator, x);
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
          <th aria-sort={aria('name')}><button onclick={() => sortBy('name')}>{t(lang, munLevel ? 'fig.table.municipality' : 'fig.table.parish')}</button></th>
          {#if !munLevel}<th aria-sort={aria('mun')}><button onclick={() => sortBy('mun')}>{t(lang, 'fig.table.mun')}</button></th>{/if}
          <th class="num" aria-sort={aria('v')}><button onclick={() => sortBy('v')}>{est ? t(lang, 'fig.table.estimated', { name }) : name}</button></th>
          {#if ci}<th class="num">{t(lang, 'fig.table.ci')}</th>{/if}
          {#if est}<th class="num" aria-sort={aria('raw')}><button onclick={() => sortBy('raw')}>{t(lang, 'fig.table.observed')}</button></th>{/if}
          <th class="num" aria-sort={aria('n')}><button onclick={() => sortBy('n')}>{t(lang, `ind.${indicator.code}.ncol`)}</button></th>
        </tr>
      </thead>
      <tbody>
        {#each sorted as r (r.code)}
          <tr>
            <td>
              {#if onpick}<button class="pick" onclick={() => onpick(r.code)} aria-label={t(lang, 'fig.table.show', { name: r.name })}>{r.name}</button>{:else}{r.name}{/if}
            </td>
            {#if !munLevel}<td>{r.mun}</td>{/if}
            <td class="num" class:muted={r.v == null}>{cell(r)}</td>
            {#if ci}<td class="num">{r.show && r.lo != null ? `${fmt(r.lo)} – ${fmt(r.hi)}` : ''}</td>{/if}
            {#if est}<td class="num" class:muted={!r.show}>{r.raw == null || r.na ? '' : fmt(r.raw)}</td>{/if}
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
  input { font: 400 0.9375rem var(--sans); color: var(--ink); background: var(--paper); border: 2px solid var(--ink); padding: 0 10px; min-height: 36px; width: 100%; max-width: 20rem; box-sizing: border-box; }
  @media (pointer: coarse) { input { min-height: 44px; } }
  .scroll { max-height: 420px; overflow: auto; margin-top: var(--space-3); border: 2px solid var(--ink); }
  table { border-collapse: collapse; width: 100%; font: 400 0.8125rem/1.3 var(--sans); color: var(--ink); }
  th, td { padding: 6px 10px; text-align: left; border-bottom: 1px solid var(--grid); }
  thead th { position: sticky; top: 0; background: var(--ink); color: var(--paper); text-transform: uppercase; letter-spacing: 0.04em; font-size: 0.75rem; }
  .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .muted { color: var(--ink-2); }
  th button { all: unset; cursor: pointer; font-weight: 800; }
  th button:focus-visible, .pick:focus-visible { outline: 3px solid currentColor; outline-offset: 2px; }
  th[aria-sort='descending'] button::after { content: ' ↓'; }
  th[aria-sort='ascending'] button::after { content: ' ↑'; }
  .pick { all: unset; cursor: pointer; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.18em; }
  .empty { padding: var(--space-3); margin: 0; }
</style>
