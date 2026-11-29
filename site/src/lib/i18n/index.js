import pt from './pt.json';
import en from './en.json';

const messages = { pt, en };
export const LOCALE = { pt: 'pt-PT', en: 'en-GB' };

/** t('pt', 'fig.q1a.title', { n: 3 }) — missing keys fail loudly (check:i18n catches them first). */
export function t(lang, key, vars = {}) {
  const s = messages[lang]?.[key];
  if (s == null) throw new Error(`Missing message "${key}" (${lang})`);
  return s.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? String(vars[k]) : `{${k}}`));
}

const cache = new Map();
function fmt(lang, opts) {
  const k = lang + JSON.stringify(opts);
  if (!cache.has(k)) cache.set(k, new Intl.NumberFormat(LOCALE[lang], opts));
  return cache.get(k);
}
export const pct = (lang, v, digits = 0) =>
  v == null ? '–' : fmt(lang, { style: 'percent', maximumFractionDigits: digits }).format(v);
export const int = (lang, v) => fmt(lang, { maximumFractionDigits: 0 }).format(v);
export const num = (lang, v, digits = 2) =>
  fmt(lang, { maximumFractionDigits: digits, minimumFractionDigits: digits }).format(v);

// pt-PT's CLDR short date patterns are numeric ("02/2026"), so dates are assembled from parts:
// "fev. 2026" / "Feb 2026" and "28 nov. 2026" / "28 Nov 2026".
export function date(lang, iso, { day = true } = {}) {
  const d = new Date(iso);
  const part = (o) => new Intl.DateTimeFormat(LOCALE[lang], o).format(d);
  const my = `${part({ month: 'short' })} ${part({ year: 'numeric' })}`;
  return day ? `${part({ day: 'numeric' })} ${my}` : my;
}

/** Formats every share/count in facts.json for use as message variables. */
export function factVars(lang, facts) {
  const out = {};
  for (const [k, v] of Object.entries(facts)) {
    if (typeof v !== 'number') continue;
    out[k] = v <= 1 && !Number.isInteger(v) ? pct(lang, v) : int(lang, v);
  }
  return out;
}
