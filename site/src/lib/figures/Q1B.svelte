<script>
  // Q1-B · Walls (both readings), glazing, roofs or the combined indicator, one at a time, picked from a list;
  // walls, glazing and roofs also switch to their "compared with age" view (Q2).
  import MapSwitch from './MapSwitch.svelte';
  import { inGroup } from '#lib/indicators.js';
  import { t } from '#lib/i18n/index.js';
  let { lang, version, facts, vars } = $props();
</script>

<MapSwitch {lang} {version} {facts} {vars} options={inGroup('homes')} source={t(lang, 'fig.source')}
           notes={[t(lang, 'fig.note.azores')]} />
