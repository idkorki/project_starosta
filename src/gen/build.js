const fs = require('fs');
const D = require('docx');
const { Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, BorderStyle, AlignmentType,
  HeadingLevel, PageBreak, Footer, PageNumber, TableOfContents, PageOrientation, LevelFormat, VerticalAlign, SectionType } = D;
const ROOT = process.argv[2], OUT = process.argv[3], PAGES = process.argv[4] || '??';
const lines = fs.readFileSync(ROOT + '/content.txt', 'utf8').split('\n');
const FONT = 'Times New Roman';
const BODY = { line: 360, before: 0, after: 0 };
const W_PORT = 11906 - 1701 - 850, W_LAND = 16838 - 1701 - 850;
let tableN = 0, figN = 0, srcN = 0, listingN = 0;
// pre-count
for (const l of lines) { if (l.startsWith('TABLE:')) tableN++; if (l.startsWith('FIG:') || l.startsWith('FIGB:')) figN++; if (l.startsWith('SRC:')) srcN++; }
const totals = { TABLES: tableN, FIGS: figN, SRCS: srcN, APPS: 2, PAGES };
tableN = figN = srcN = 0;
const subst = s => s.replace(/\{(\w+)\}/g, (m, k) => totals[k] ?? m);
const run = (t, o = {}) => new TextRun({ text: t, font: FONT, size: o.size || 28, bold: o.bold, italics: o.italics });
const para = (t, o = {}) => new Paragraph({
  alignment: o.align ?? AlignmentType.JUSTIFIED, spacing: o.spacing || BODY,
  indent: o.indent ?? { firstLine: 709 }, keepNext: o.keepNext, keepLines: o.keepLines,
  children: Array.isArray(t) ? t : [run(t, o)], numbering: o.numbering, pageBreakBefore: o.pbb });
function pngSize(f) { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
function image(file, wcm, maxhcm) {
  const [pw, ph] = pngSize(file);
  let w = wcm, h = wcm * ph / pw;
  if (maxhcm && h > maxhcm) { h = maxhcm; w = h * pw / ph; }
  const px = c => Math.round(c / 2.54 * 96);
  return new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
    children: [new ImageRun({ type: 'png', data: fs.readFileSync(file), transformation: { width: px(w), height: px(h) },
      altText: { title: 'Рисунок', description: 'Рисунок', name: 'fig' } })] });
}
const bd = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const nob = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
function table(rows, widths, fs, tw) {
  const tot = widths.reduce((a, b) => a + b, 0);
  const cw = widths.map(w => Math.floor(w / tot * tw));
  cw[cw.length - 1] = tw - cw.slice(0, -1).reduce((a, b) => a + b, 0);
  return new Table({ width: { size: tw, type: WidthType.DXA }, columnWidths: cw,
    rows: rows.map((r, i) => new TableRow({ tableHeader: i === 0, cantSplit: true,
      children: r.map((c, j) => new TableCell({ width: { size: cw[j], type: WidthType.DXA },
        borders: { top: bd, bottom: bd, left: bd, right: bd },
        margins: { top: 30, bottom: 30, left: 80, right: 80 }, verticalAlign: VerticalAlign.TOP,
        children: [new Paragraph({ alignment: i === 0 ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { line: 240, before: 0, after: 0 }, indent: { firstLine: 0 },
          children: [run(c, { size: 20, bold: i === 0 || j === 0 })] })] })) })) });
}
const ABULL = 'dash';
const sections = []; let cur = [], land = false;
const pushSection = () => { sections.push({ children: cur, land }); cur = []; };
for (let i = 0; i < lines.length; i++) {
  let l = lines[i];
  if (!l.trim()) continue;
  if (l === 'PB') { cur.push(new Paragraph({ children: [new PageBreak()] })); continue; }
  if (l === 'LAND') { pushSection(); land = true; continue; }
  if (l.startsWith('H0: ')) { cur.push(para(l.slice(4), { indent: { firstLine: 0 }, align: AlignmentType.CENTER, bold: true, spacing: { line: 360, after: 240 } })); continue; }
  if (l.startsWith('NOTEC: ')) { cur.push(para(l.slice(7), { indent: { firstLine: 0 }, align: AlignmentType.CENTER, italics: true })); continue; }
  if (l.startsWith('NOTEL: ')) { cur.push(para(l.slice(7), { indent: { firstLine: 0 }, align: AlignmentType.LEFT, italics: true })); continue; }
  if (l.startsWith('C: ')) { cur.push(para(l.slice(3), { indent: { firstLine: 0 }, align: AlignmentType.CENTER })); continue; }
  if (l.startsWith('L: ')) { cur.push(para(l.slice(3), { indent: { firstLine: 0 }, align: AlignmentType.LEFT })); continue; }
  if (l === 'GAP') { cur.push(new Paragraph({ spacing: { line: 360 }, children: [] })); continue; }
  if (l.startsWith('STUB: ')) { cur.push(para(l.slice(6), { indent: { firstLine: 0 }, align: AlignmentType.LEFT })); continue; }
  if (l.startsWith('STUB2: ')) { cur.push(para(l.slice(7), { indent: { firstLine: 0 }, align: AlignmentType.LEFT, italics: true, size: 24 })); continue; }
  if (l.startsWith('PLAIN: ')) { cur.push(para(l.slice(7), { indent: { firstLine: 0 }, align: AlignmentType.LEFT })); continue; }
  if (l.startsWith('CENTER: ')) { cur.push(para(l.slice(8), { indent: { firstLine: 0 }, align: AlignmentType.CENTER, bold: true, spacing: { line: 360, after: 120 } })); continue; }
  if (l === 'TOC') {
    cur.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [run('СОДЕРЖАНИЕ', { bold: true, size: 32 })] }));
    cur.push(new TableOfContents('Содержание', { hyperlink: true, headingStyleRange: '1-3' })); continue;
  }
  if (l.startsWith('#u ')) { cur.push(new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, children: [run(l.slice(3), { bold: true, size: 32 })] })); continue; }
  if (l.startsWith('### ')) { cur.push(new Paragraph({ heading: HeadingLevel.HEADING_3, indent: { firstLine: 709 }, children: [run(l.slice(4), { bold: true })] })); continue; }
  if (l.startsWith('## ')) { cur.push(new Paragraph({ heading: HeadingLevel.HEADING_2, indent: { firstLine: 709 }, children: [run(l.slice(3), { bold: true })] })); continue; }
  if (l.startsWith('# ')) { cur.push(new Paragraph({ heading: HeadingLevel.HEADING_1, indent: { firstLine: 709 }, children: [run(l.slice(2), { bold: true, size: 32 })] })); continue; }
  if (l.startsWith('- ')) { cur.push(para(subst(l.slice(2)), { indent: { left: 1069, hanging: 360 }, numbering: { reference: ABULL, level: 0 } })); continue; }
  if (l.startsWith('ABBR: ')) {
    const rows = [];
    while (i < lines.length && lines[i].startsWith('ABBR: ')) { const [a, b] = lines[i].slice(6).split(' | '); rows.push([a, '—', b]); i++; }
    i--;
    const cw = [2300, 500, W_PORT - 2800];
    cur.push(new Table({ width: { size: W_PORT, type: WidthType.DXA }, columnWidths: cw,
      borders: { top: nob, bottom: nob, left: nob, right: nob, insideHorizontal: nob, insideVertical: nob },
      rows: rows.map(r => new TableRow({ children: r.map((c, j) => new TableCell({ width: { size: cw[j], type: WidthType.DXA },
        borders: { top: nob, bottom: nob, left: nob, right: nob }, margins: { left: 40, right: 40 },
        children: [new Paragraph({ spacing: { line: 300 }, alignment: j === 1 ? AlignmentType.CENTER : AlignmentType.LEFT, children: [run(c)] })] })) })) }));
    continue;
  }
  if (l.startsWith('TABLE: ')) {
    tableN++;
    const cap = l.slice(7); let widths = null, fsz = 12; const rows = [];
    i++;
    for (; i < lines.length && lines[i].trim(); i++) {
      const t = lines[i];
      if (t.startsWith('W: ')) widths = t.slice(3).split(',').map(Number);
      else if (t.startsWith('FS: ')) fsz = +t.slice(4);
      else if (t.startsWith('|')) rows.push(t.slice(1, t.lastIndexOf('|')).split(' | ').map(s => s.trim()));
    }
    const nc = rows[0].length; widths = widths || Array(nc).fill(1);
    cur.push(para(`Таблица ${tableN} – ${cap}`, { indent: { firstLine: 0 }, align: AlignmentType.LEFT, keepNext: true, spacing: { line: 360, before: 120 }, size: 24, italics: true }));
    cur.push(table(rows, widths, fsz, land ? W_LAND : W_PORT));
    cur.push(new Paragraph({ spacing: { line: 240 }, children: [] }));
    continue;
  }
  if (l.startsWith('FIG: ') || l.startsWith('FIGB: ')) {
    const isB = l.startsWith('FIGB: ');
    const parts = l.slice(isB ? 6 : 5).split('|');
    let file, num, cap, w;
    if (isB) [file, num, cap, w] = parts; else { figN++; [file, cap, w] = parts; num = String(figN); }
    if (isB) figN++;
    cur.push(image(`${ROOT}/img/${file}`, +w, land ? 14.8 : 16));
    cur.push(para(`Рисунок ${num} – ${cap}`, { indent: { firstLine: 0 }, align: AlignmentType.CENTER, spacing: { line: 360, after: 160 }, size: 24, italics: true }));
    continue;
  }
  if (l.startsWith('CODEFILE: ')) {
    const [f, cap] = l.slice(10).split('|'); listingN++;
    const code = fs.readFileSync(ROOT + '/' + f, 'utf8').replace(/\s+$/, '').split('\n');
    cur.push(para(`Листинг А.${listingN} – ${cap}`, { indent: { firstLine: 0 }, align: AlignmentType.LEFT, keepNext: true, size: 24, italics: true }));
    cur.push(new Table({ width: { size: W_PORT, type: WidthType.DXA }, columnWidths: [W_PORT],
      rows: [new TableRow({ children: [new TableCell({ width: { size: W_PORT, type: WidthType.DXA },
        borders: { top: bd, bottom: bd, left: bd, right: bd }, margins: { left: 100, right: 60, top: 60, bottom: 60 },
        children: code.map(c => new Paragraph({ spacing: { line: 240, before: 0, after: 0 }, indent: { firstLine: 0 },
          children: [new TextRun({ text: c.replace(/ /g, '\u00A0') || ' ', font: 'Courier New', size: 20 })] })) })] })] }));
    continue;
  }
  if (l.startsWith('SRC: ')) { srcN++; cur.push(para(`${srcN}. ${l.slice(5)}`, {})); continue; }
  if (l.startsWith('* ')) { cur.push(para(l, { size: 24, indent: { firstLine: 709 } })); continue; }
  cur.push(para(subst(l)));
}
pushSection();
const footer = () => new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 24 })] })] });
const doc = new Document({
  creator: 'Student', title: 'Отчёт по учебной практике',
  styles: {
    default: { document: { run: { font: FONT, size: 28 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 32, bold: true, color: '000000' }, paragraph: { spacing: { before: 0, after: 240, line: 360 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true, color: '000000' }, paragraph: { spacing: { before: 240, after: 120, line: 360 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true, color: '000000' }, paragraph: { spacing: { before: 120, after: 120, line: 360 }, keepNext: true, outlineLevel: 2 } },
    ] },
  numbering: { config: [{ reference: ABULL, levels: [{ level: 0, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1069, hanging: 360 } } } }] }] },
  features: { updateFields: true },
  sections: sections.map((s, k) => ({
    properties: { titlePage: false, type: k === 0 ? undefined : SectionType.NEXT_PAGE,
      page: { pageNumbers: k === 0 ? { start: +(process.env.START || 1) } : undefined, size: { width: 11906, height: 16838, orientation: s.land ? PageOrientation.LANDSCAPE : PageOrientation.PORTRAIT },
        margin: s.land ? { top: 1701, bottom: 850, left: 1134, right: 1134 } : { top: 1134, bottom: 1134, left: 1701, right: 850 } } },
    footers: { default: footer(), first: new Footer({ children: [new Paragraph({ children: [] })] }) },
    children: s.children })),
});
Packer.toBuffer(doc).then(b => fs.writeFileSync(OUT, b));
