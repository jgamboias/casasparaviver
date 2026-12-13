<script>
  // Q1-B · The homes chapter map: the combined indicator first, as the page asks about badly insulated homes, then walls (both readings), roofs and the combined
  // indicator (both readings), one at a time; walls, glazing and roofs also switch to their "compared with age" view (Q2).
  import MapSwitch from './MapSwitch.svelte';
  import { inGroup } from '#lib/indicators.js';
  import { t } from '#lib/i18n/index.js';
  let { lang, version, facts, vars } = $props();
</script>

<MapSwitch {lang} {version} {facts} {vars} options={inGroup('homes')} initial="any_weak_high" source={t(lang, 'fig.source', vars)}
           notes={[t(lang, 'fig.note.azores')]} />
