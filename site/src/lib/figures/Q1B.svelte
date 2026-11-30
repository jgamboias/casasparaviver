<script>
  // Q1-B · Walls, glazing, roofs or the combined indicator, one at a time, picked from a list.
  import MapSwitch from './MapSwitch.svelte';
  import { inGroup } from '#lib/indicators.js';
  import { t } from '#lib/i18n/index.js';
  let { lang, version, facts } = $props();
</script>

<MapSwitch {lang} {version} {facts} options={inGroup('homes')} title={t(lang, 'fig.q1b.title')}
           source={t(lang, 'fig.source')} notes={[t(lang, 'fig.note.azores')]} />
