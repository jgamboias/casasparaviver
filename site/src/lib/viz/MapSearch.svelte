<script>
  // "Find your parish": type part of a parish or município name (accents optional), pick one of the matches,
  // and the map selects it. For município-level maps the matches are municípios.
  import { t } from '#lib/i18n/index.js';
  import { loadGeo } from './mapdata.js';
  let { lang, version, onpick, mun = false } = $props();
  const uid = $props.id();
  let q = $state('');
  let list = $state(null);
  let active = $state(-1);
  $effect(() => {
    loadGeo(version).then((g) => {
      if (mun) {
        const seen = new Map();
        for (const p of g.parishes) if (!seen.has(p.code.slice(0, 4))) seen.set(p.code.slice(0, 4), { code: p.code, name: p.mun, mun: '' });
        list = [...seen.values()];
      } else list = g.parishes.map((p) => ({ code: p.code, name: p.name, mun: p.mun }));
    });
  });
  const fold = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const hits = $derived.by(() => {
    const f = fold(q.trim());
    if (!list || f.length < 2) return [];
    const starts = [], has = [];
    for (const r of list) {
      const n = fold(r.name), m = fold(r.mun);
      if (n.startsWith(f) || n.includes(' ' + f)) starts.push(r);
      else if (n.includes(f) || m.includes(f)) has.push(r);
    }
    return [...starts, ...has].slice(0, 8);
  });
  function pick(r) {
    onpick(r.code);
    q = '';
    active = -1;
  }
  function onkeydown(e) {
    if (!hits.length) return;
    if (e.key === 'ArrowDown') { active = (active + 1) % hits.length; e.preventDefault(); }
    else if (e.key === 'ArrowUp') { active = (active - 1 + hits.length) % hits.length; e.preventDefault(); }
    else if (e.key === 'Enter') { pick(hits[Math.max(0, active)]); e.preventDefault(); }
    else if (e.key === 'Escape') q = '';
  }
</script>

<div class="search">
  <label for="{uid}-q">{t(lang, mun ? 'map.search.label.mun' : 'map.search.label')}</label>
  <input id="{uid}-q" type="search" bind:value={q} {onkeydown} autocomplete="off" placeholder={t(lang, mun ? 'map.search.placeholder.mun' : 'map.search.placeholder')}
         role="combobox" aria-expanded={hits.length > 0} aria-controls="{uid}-l" aria-autocomplete="list"
         aria-activedescendant={active >= 0 ? `${uid}-o${active}` : undefined} />
  {#if q.trim().length >= 2}
    <ul id="{uid}-l" role="listbox">
      {#each hits as r, i (r.code)}
        <li id="{uid}-o{i}" role="option" aria-selected={i === active}>
          <button type="button" tabindex="-1" onclick={() => pick(r)}>{r.name}{#if r.mun}<span>{' · '}{r.mun}</span>{/if}</button>
        </li>
      {:else}
        <li class="none">{t(lang, 'map.search.none')}</li>
      {/each}
    </ul>
  {/if}
</div>

<style>
  .search { display: none; position: relative; font: 500 0.875rem var(--sans); max-width: 26rem; }
  :global(.js) .search { display: block; }
  label { display: block; color: var(--ink); margin-bottom: 6px; font: 800 0.8125rem var(--sans); letter-spacing: 0.05em; text-transform: uppercase; }
  input {
    box-sizing: border-box; width: 100%; font: 500 1rem var(--sans); color: var(--ink); background: var(--paper);
    border: 3px solid var(--ink); border-radius: 0; padding: 0 14px; min-height: 48px;
  }
  input::placeholder { color: var(--ink-2); }
  @media (pointer: coarse) { input { min-height: 44px; } }
  ul {
    position: absolute; z-index: 6; left: 0; right: 0; margin: 2px 0 0; padding: 4px 0; list-style: none;
    background: var(--paper); border: 3px solid var(--ink); border-top-width: 0; box-shadow: var(--shadow);
  }
  button { all: unset; box-sizing: border-box; display: block; width: 100%; padding: 8px 10px; cursor: pointer; font-weight: 500; }
  [aria-selected='true'] button, button:hover { background: var(--surface-tint); }
  button span { color: var(--ink-2); font-weight: 400; }
  .none { padding: 8px 10px; color: var(--ink-2); font-weight: 400; }
</style>
