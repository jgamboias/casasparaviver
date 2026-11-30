import pt from './pt.json';
import en from './en.json';

const messages = { pt, en };
import { LOCALE, fmt, pct, int, num } from './format.js';
export { LOCALE, pct, int, num, factVars, FACT_FORMATS } from './format.js';

/** t('pt', 'ind.glass_single.title', vars) — missing keys fail loudly (check:i18n catches them first). */
export function t(lang, key, vars = {}) {
  const s = messages[lang]?.[key];
  if (s == null) throw new Error(`Missing message "${key}" (${lang})`);
  return s.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? String(vars[k]) : `{${k}}`));
}

// pt-PT's CLDR short date patterns are numeric ("02/2026"), so dates are assembled from parts:
// "fev. 2026" / "Feb 2026" and "28 nov. 2026" / "28 Nov 2026".
export function date(lang, iso, { day = true } = {}) {
  const d = new Date(iso);
  const part = (o) => new Intl.DateTimeFormat(LOCALE[lang], o).format(d);
  const my = `${part({ month: 'short' })} ${part({ year: 'numeric' })}`;
  return day ? `${part({ day: 'numeric' })} ${my}` : my;
}

/** A value in an indicator's own format: 44 %, +12 p.p., 10 580 €. `short` drops units (legend ticks). */
export function value(lang, ind, v, { short = false } = {}) {
  if (v == null) return '–';
  if (ind.fmt === 'pct') return pct(lang, v);
  if (ind.fmt === 'pp') {
    const n = int(lang, Math.round(v * 100));
    return short ? n : `${v > 0 ? '+' : ''}${n} ${t(lang, 'unit.pp')}`;
  }
  if (ind.fmt === 'eur') return short ? int(lang, v) : fmt(lang, { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(v);
  return num(lang, v);
}

