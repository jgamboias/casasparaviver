<script>
  // Who made the atlas, how to correct it, licence, citation and sources (C34).
  import { t } from '#lib/i18n/index.js';
  import { href } from '#lib/routes.js';
  import { AUTHOR, EMAIL, URL, SOURCES } from '#lib/about.js';
  let { data, lang, vars } = $props();
  const year = $derived(data.facts.built.slice(0, 4));
  const cite = $derived(
    t(lang, 'about.cite', { author: AUTHOR, year, build_id: data.facts.build_id, url: URL, release: vars.release, built_date: vars.built_date })
  );
  let copied = $state(false);
  async function copy() {
    try { await navigator.clipboard.writeText(cite); copied = true; setTimeout(() => (copied = false), 2000); } catch {}
  }
</script>

<header class="col page-head">
  <p class="kicker">{t(lang, 'about.kicker')}</p>
  <h1>{t(lang, 'about.title')}</h1>
  <p class="standfirst">{t(lang, 'about.standfirst')}</p>
</header>

<section class="col">
  <h2>{t(lang, 'about.who.h')}</h2>
  <p>{t(lang, 'about.who', { author: AUTHOR })}</p>

  {#if EMAIL}
    <h2>{t(lang, 'about.contact.h')}</h2>
    <p>{t(lang, 'about.contact')} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  {/if}

  <h2 id="licence">{t(lang, 'about.licence.h')}</h2>
  <p>{t(lang, 'about.licence')}</p>

  <h2 id="privacy">{t(lang, 'about.privacy.h')}</h2>
  <p>{t(lang, 'about.privacy')}</p>

  <h2 id="cite">{t(lang, 'about.cite.h')}</h2>
  <blockquote class="cite"><p>{cite}</p></blockquote>
  <button type="button" class="copy" onclick={copy}>{copied ? t(lang, 'about.copied') : t(lang, 'about.copy')}</button>

  <h2>{t(lang, 'about.sources.h')}</h2>
  <ul class="sources">
    {#each SOURCES as [key, url] (key)}<li><a href={url}>{t(lang, key)}</a></li>{/each}
  </ul>
  <p><a href={href('metodo', lang)}>{t(lang, 'about.method')}</a></p>
</section>

<style>
  h2 { margin-top: var(--space-7); margin-bottom: var(--space-3); border-top: var(--rule); padding-top: var(--space-4); }
  .cite { margin: 0; padding: var(--space-3) var(--space-4); background: var(--surface-tint); border-left: 4px solid var(--ink); font-size: 0.9375rem; }
  .cite p { margin: 0; }
  .copy { display: none; margin-top: var(--space-2); font: 800 0.8125rem var(--sans); text-transform: uppercase; letter-spacing: 0.04em; padding: 0 14px; min-height: 36px; border: 2px solid var(--ink); background: transparent; color: var(--ink); cursor: pointer; }
  :global(.js) .copy { display: inline-block; }
  .sources { padding-left: 1.1em; display: grid; gap: var(--space-2); }
</style>
