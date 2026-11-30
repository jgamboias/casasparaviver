<script>
  // A message with glossary terms: '[[zonas|zona V2]]' becomes a dotted term that opens its definition in place
  // (tap or click; without JavaScript it is a link to the glossary). Text from tr(); plain text passes through.
  // `**bold**` is also honoured (dictionary notes).
  import { t } from '#lib/i18n/index.js';
  import { href } from '#lib/routes.js';
  let { lang, text } = $props();
  const parts = $derived(
    text.split(/(\[\[[\w-]+\|[^\]]*\]\]|\*\*[^*]+\*\*)/).filter(Boolean).map((s) => {
      const m = s.match(/^\[\[([\w-]+)\|([^\]]*)\]\]$/);
      if (m) return { k: m[1], text: m[2] };
      const b = s.match(/^\*\*([^*]+)\*\*$/);
      return b ? { bold: b[1] } : { text: s };
    })
  );
  let open = $state(null);
  const uid = $props.id();
  function toggle(e, i) {
    e.preventDefault();
    open = open === i ? null : i;
  }
</script>

{#each parts as p, i (i)}{#if p.k}<a class="term" href={href('glossario', lang, `#${p.k}`)} aria-expanded={open === i}
     aria-controls="{uid}-{i}" onclick={(e) => toggle(e, i)}>{p.text}</a>{#if open === i}<span class="def" id="{uid}-{i}" role="note"><strong>{t(lang, `gloss.${p.k}.t`)}.</strong>
      {t(lang, `gloss.${p.k}.d`)} <a href={href('glossario', lang, `#${p.k}`)}>{t(lang, 'gloss.more')}</a>
      <button type="button" class="close" onclick={() => (open = null)} aria-label={t(lang, 'gloss.close')}>✕</button></span>{/if}{:else if p.bold}<strong>{p.bold}</strong>{:else}{p.text}{/if}{/each}

<style>
  .term {
    color: inherit; text-decoration: underline dotted; text-decoration-thickness: 1.5px; text-underline-offset: 0.2em;
    cursor: help;
  }
  .term[aria-expanded='true'] { background: var(--surface-tint); border-radius: 2px; }
  .def {
    display: block; position: relative; margin: var(--space-2) 0; padding: var(--space-3) var(--space-6) var(--space-3) var(--space-4);
    background: var(--surface-tint); border-left: 3px solid var(--section-accent, var(--ink)); border-radius: var(--radius);
    font: 400 0.875rem/1.5 var(--sans); color: var(--ink); text-align: left;
  }
  .def a { white-space: nowrap; }
  .close { position: absolute; top: 2px; right: 2px; width: 36px; height: 36px; background: none; border: 0; cursor: pointer; color: var(--ink-2); }
</style>
