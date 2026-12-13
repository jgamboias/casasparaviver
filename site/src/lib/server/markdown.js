// A small Markdown renderer for the method page (build time only). It covers what methods.md uses:
// headings (with ids; `{#id}` sets one), paragraphs, nested lists, tables, block quotes, rules, **bold**, *italic*, `code`, [links](url),
// and `::: details Summary` … `:::` blocks.
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function inline(s) {
  return esc(s)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?=[^*\w]|$)/g, '$1<em>$2</em>')
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2">$1</a>');
}

/** Heading id: "Q3. …" or "P3. …" → "q3"; other headings → a slug of their words. */
export function slug(text) {
  const q = text.match(/^[QP](\d)\b/i);
  if (q) return `q${q[1]}`;
  return text.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

function list(lines) {
  // lines: [{ indent, text }] of one list; nested by indent
  let html = '<ul>';
  let i = 0;
  const base = lines[0].indent;
  while (i < lines.length) {
    const item = lines[i];
    let body = inline(item.text);
    const kids = [];
    i++;
    while (i < lines.length && lines[i].indent > base) kids.push(lines[i++]);
    if (kids.length) body += list(kids);
    for (const para of item.paras ?? []) body += `<p>${inline(para)}</p>`;
    html += `<li>${body}</li>`;
  }
  return html + '</ul>';
}

export function markdown(src) {
  const lines = src.replace(/\r/g, '').split('\n');
  const out = [];
  let i = 0;
  while (i < lines.length) {
    const l = lines[i];
    if (!l.trim()) { i++; continue; }
    let m;
    if ((m = l.match(/^(#{1,4})\s+(.*)$/))) {
      // an explicit id, "## Heading {#id}", keeps the same anchor in both languages
      const n = m[1].length, own = m[2].match(/^(.*?)\s*\{#([\w-]+)\}\s*$/);
      const text = own ? own[1] : m[2];
      out.push(`<h${n} id="${own ? own[2] : slug(text)}">${inline(text)}</h${n}>`);
      i++;
    } else if ((m = l.match(/^:::\s*details\s+(.*)$/))) {
      // ::: details Summary … ::: → a collapsed block (the method's decision tables)
      const block = [];
      i++;
      while (i < lines.length && !/^:::\s*$/.test(lines[i])) block.push(lines[i++]);
      i++;
      out.push(`<details class="alt"><summary>${inline(m[1])}</summary>${markdown(block.join('\n'))}</details>`);
    } else if (/^---+\s*$/.test(l)) {
      out.push('<hr />');
      i++;
    } else if (l.startsWith('>')) {
      const block = [];
      while (i < lines.length && lines[i].startsWith('>')) block.push(lines[i++].replace(/^>\s?/, ''));
      out.push(`<aside class="box">${markdown(block.join('\n'))}</aside>`);
    } else if (l.startsWith('|')) {
      const rows = [];
      while (i < lines.length && lines[i].startsWith('|')) rows.push(lines[i++]);
      const cells = (r) => r.replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
      const head = cells(rows[0]);
      const body = rows.slice(2).map(cells);
      out.push(
        '<div class="table"><table><thead><tr>' + head.map((c) => `<th>${inline(c)}</th>`).join('') + '</tr></thead><tbody>' +
          body.map((r) => '<tr>' + r.map((c) => `<td>${inline(c)}</td>`).join('') + '</tr>').join('') +
          '</tbody></table></div>'
      );
    } else if (/^\s*([-*]|\d+\.)\s/.test(l)) {
      const ordered = /^\s*\d+\.\s/.test(l);
      const items = [];
      let gap = false;
      while (i < lines.length && (/^\s*([-*]|\d+\.)\s/.test(lines[i]) || (/^\s{2,}\S/.test(lines[i]) && items.length))) {
        const x = lines[i];
        const mm = x.match(/^(\s*)([-*]|\d+\.)\s+(.*)$/);
        if (mm) items.push({ indent: mm[1].length, text: mm[3] });
        else if (gap) {
          // a paragraph after a blank line belongs to the nearest item indented less than it
          const ind = x.match(/^\s*/)[0].length;
          const owner = [...items].reverse().find((it) => it.indent < ind) ?? items[items.length - 1];
          (owner.paras ??= []).push(x.trim());
        } else {
          const last = items[items.length - 1];
          if (last.paras?.length) last.paras[last.paras.length - 1] += ' ' + x.trim();
          else last.text += ' ' + x.trim(); // continuation line
        }
        i++;
        gap = false;
        while (i < lines.length && !lines[i].trim() && /^\s{2,}\S/.test(lines[i + 1] ?? '')) { i++; gap = true; } // blank line inside an item
      }
      let html = list(items);
      if (ordered) html = html.replace(/^<ul>/, '<ol>').replace(/<\/ul>$/, '</ol>');
      out.push(html);
    } else {
      const para = [];
      while (i < lines.length && lines[i].trim() && !/^(#|\||>|---|\s*([-*]|\d+\.)\s)/.test(lines[i])) para.push(lines[i++].trim());
      out.push(`<p>${inline(para.join(' '))}</p>`);
    }
  }
  return out.join('\n');
}
