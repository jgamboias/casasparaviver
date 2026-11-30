<script>
  import { t } from '#lib/i18n/index.js';
  let { lang } = $props();
  const order = ['system', 'light', 'dark'];
  let mode = $state('system');
  const nextMode = $derived(order[(order.indexOf(mode) + 1) % order.length]);

  $effect(() => {
    try { mode = localStorage.getItem('theme') ?? 'system'; } catch { mode = 'system'; }
  });

  function next() {
    mode = order[(order.indexOf(mode) + 1) % order.length];
    const root = document.documentElement;
    if (mode === 'system') delete root.dataset.theme;
    else root.dataset.theme = mode;
    try {
      if (mode === 'system') localStorage.removeItem('theme');
      else localStorage.setItem('theme', mode);
    } catch {}
  }
</script>

<button class="theme" type="button" onclick={next} aria-label="{t(lang, `theme.${mode}`)}. {t(lang, `theme.next.${nextMode}`)}" title={t(lang, `theme.next.${nextMode}`)}>
  <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
    <circle cx="10" cy="10" r="7.5" fill="none" stroke="currentColor" stroke-width="1.5" />
    {#if mode === 'system'}<path d="M10 2.5a7.5 7.5 0 0 1 0 15z" fill="currentColor" />{/if}
    {#if mode === 'dark'}<circle cx="10" cy="10" r="5" fill="currentColor" />{/if}
  </svg>
</button>

<style>
  .theme { display: none; background: none; border: 0; padding: var(--space-2); cursor: pointer; line-height: 0; }
  :global(.js) .theme { display: inline-block; }
</style>
