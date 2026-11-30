<script>
  // Light or dark. Light is the default (whatever the system says); the choice is remembered on this device.
  // Every click changes the look; the visible label names the theme the button switches to.
  import { t } from '#lib/i18n/index.js';
  let { lang } = $props();
  let mode = $state('light');
  const next = $derived(mode === 'dark' ? 'light' : 'dark');

  $effect(() => {
    mode = document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
  });

  function toggle() {
    mode = next;
    document.documentElement.dataset.theme = mode;
    try { localStorage.setItem('theme', mode); } catch {}
  }
</script>

<button class="theme" type="button" onclick={toggle} aria-label="{t(lang, `theme.${mode}`)}. {t(lang, `theme.next.${next}`)}" title={t(lang, `theme.next.${next}`)}>
  <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
    <circle cx="10" cy="10" r="7.5" fill="none" stroke="currentColor" stroke-width="1.5" />
    <path d="M10 2.5a7.5 7.5 0 0 1 0 15z" fill="currentColor" />
  </svg>
  <span class="lab" aria-hidden="true">{t(lang, `theme.short.${next}`)}</span>
</button>

<style>
  .theme { display: none; align-items: center; gap: 6px; background: none; border: 0; padding: var(--space-2); cursor: pointer; line-height: 0; color: var(--ink); font: 500 0.8125rem var(--sans); }
  :global(.js) .theme { display: inline-flex; }
  .lab { line-height: 1; display: none; }
  @media (min-width: 640px) { .lab { display: inline; } }
</style>
