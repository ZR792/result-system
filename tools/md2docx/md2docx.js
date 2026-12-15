// Converts the project's Markdown documents into Word files.
//
//   cd tools/md2docx && npm install && node md2docx.js            (all documents)
//   node md2docx.js ../../docs/SRS.md                              (one document)
//
// Handles what docs/*.md use: a cover block (everything before the first ---), headings,
// paragraphs with **bold**, *italic*, `code` and links, bullet and numbered lists, tables,
// code blocks, block quotes, --- page breaks and Mermaid diagrams (replaced by the PNGs
// in diagrams/, made by diagrams.py + render.py). The "Table of Contents" section becomes
// a real Word table of contents (update.ps1 fills in the page numbers).
"use strict";
const fs = require("fs");
const path = require("path");
const {
  AlignmentType, BorderStyle, Document, ExternalHyperlink, Footer, Header, HeadingLevel, ImageRun,
  LevelFormat, PageBreak, PageNumber, Packer, Paragraph, ShadingType, Table, TableCell,
  TableOfContents, TableRow, TextRun, VerticalAlign, WidthType,
} = require("docx");

const ROOT = path.resolve(__dirname, "..", "..");
const DEFAULT_FILES = ["docs/SRS.md", "docs/TESTING_PROFILE.md"].map((f) => path.join(ROOT, f));

// Mermaid blocks are matched to pre-rendered images by a phrase in the block.
const DIAGRAMS = [
  { match: "stateDiagram", file: "br07-states.png", svgWidth: 890, svgHeight: 215, maxWidth: 600 },
  { match: "total is a number", file: "cfg-get-grade.png", svgWidth: 620, svgHeight: 560, maxWidth: 430 },
  { match: "total_hours = 0", file: "cfg-calculate-gpa.png", svgWidth: 560, svgHeight: 545, maxWidth: 400 },
];

const FONT = "Calibri";
const MONO = "Consolas";
const BRAND = "1F3B64";
const MUTED = "5B6475";
const PAGE_W = 11906; // A4 in DXA
const MARGIN = 1440; // 1 inch
const CONTENT_W = PAGE_W - 2 * MARGIN; // 9026
const BORDER = { style: BorderStyle.SINGLE, size: 4, color: "C9CED8" };

// ------------------------------------------------------------------ inline Markdown
function unescape(s) {
  return s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&").replace(/\\\|/g, "|");
}

function inline(text, base = {}) {
  const runs = [];
  const re = /(`[^`]+`)|(\*\*[^*]+?\*\*)|(\*[^*\s][^*]*?\*)|(\[[^\]]+\]\([^)]+\))|(<br\s*\/?>)/g;
  let last = 0;
  let m;
  const plain = (s) => { if (s) runs.push(new TextRun({ text: unescape(s), ...base })); };
  while ((m = re.exec(text)) !== null) {
    plain(text.slice(last, m.index));
    const tok = m[0];
    if (m[1]) {
      runs.push(new TextRun({ text: unescape(tok.slice(1, -1)), ...base, font: MONO, size: base.size ? base.size - 1 : 20 }));
    } else if (m[2]) {
      runs.push(...inline(tok.slice(2, -2), { ...base, bold: true }));
    } else if (m[3]) {
      runs.push(...inline(tok.slice(1, -1), { ...base, italics: true }));
    } else if (m[4]) {
      const [, label, url] = tok.match(/\[([^\]]+)\]\(([^)]+)\)/);
      if (/^https?:/.test(url)) {
        runs.push(new ExternalHyperlink({ link: url, children: [new TextRun({ text: unescape(label), ...base, style: "Hyperlink" })] }));
      } else {
        runs.push(...inline(label, base)); // internal anchors and relative files: keep the text
      }
    } else if (m[5]) {
      runs.push(new TextRun({ text: "", break: 1, ...base }));
    }
    last = re.lastIndex;
  }
  plain(text.slice(last));
  return runs;
}

// ------------------------------------------------------------------ tables
function splitRow(line) {
  const cells = line.trim().replace(/^\|/, "").replace(/\|$/, "").split(/(?<!\\)\|/);
  return cells.map((c) => c.trim());
}

function columnWidths(rows, n) {
  const weight = new Array(n).fill(0);
  for (const r of rows) {
    r.forEach((c, i) => {
      const longest = Math.max(...c.replace(/\*\*|`/g, "").split(/<br\s*\/?>/).map((p) => p.length));
      weight[i] = Math.max(weight[i], Math.min(longest, 60));
    });
  }
  const w = weight.map((x) => Math.max(x, 4) ** 0.85);
  const sum = w.reduce((a, b) => a + b, 0);
  const widths = w.map((x) => Math.max(700, Math.round((x / sum) * CONTENT_W)));
  const over = widths.reduce((a, b) => a + b, 0) - CONTENT_W;
  widths[widths.indexOf(Math.max(...widths))] -= over; // make them sum exactly
  return widths;
}

function table(rows, { cover = false } = {}) {
  const n = Math.max(...rows.map((r) => r.length));
  rows = rows.map((r) => r.concat(new Array(n - r.length).fill("")));
  const header = rows[0].every((c) => c === "") ? null : rows[0];
  const body = header ? rows.slice(1) : rows.slice(1);
  const widths = cover ? [2600, CONTENT_W - 2600] : columnWidths(rows, n);
  const size = n >= 7 ? 16 : n >= 5 ? 18 : 20; // half-points
  const mk = (cells, isHeader) =>
    new TableRow({
      tableHeader: isHeader,
      cantSplit: !isHeader && cells.join("").length < 400,
      children: cells.map((c, i) =>
        new TableCell({
          width: { size: widths[i], type: WidthType.DXA },
          verticalAlign: VerticalAlign.TOP,
          margins: { top: 60, bottom: 60, left: 100, right: 100 },
          shading: isHeader ? { type: ShadingType.CLEAR, fill: "E8ECF4", color: "auto" } : undefined,
          borders: cover ? { top: BORDER, bottom: BORDER, left: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" } }
            : { top: BORDER, bottom: BORDER, left: BORDER, right: BORDER },
          children: [new Paragraph({ spacing: { before: 0, after: 0 }, children: inline(c, { size, bold: isHeader || undefined }) })],
        })),
    });
  const out = [];
  if (header) out.push(mk(header, true));
  body.forEach((r) => out.push(mk(r, false)));
  return new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths, rows: out });
}

// ------------------------------------------------------------------ block parser
function convert(mdPath) {
  const lines = fs.readFileSync(mdPath, "utf8").replace(/\r\n/g, "\n").split("\n");
  const children = [];
  let listInstance = 0;
  let inCover = true;
  let docTitle = "";
  let skippingToc = false;
  let lastWasBreak = false;

  const push = (el) => { children.push(el); lastWasBreak = false; };
  const pageBreak = () => {
    if (!lastWasBreak && children.length) { children.push(new Paragraph({ children: [new PageBreak()] })); lastWasBreak = true; }
  };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const t = line.trim();

    if (skippingToc) { // drop the Markdown TOC list; Word builds its own
      if (/^#{1,6} /.test(t) || t === "---") skippingToc = false; else continue;
    }
    if (t === "") continue;

    if (t === "---") { inCover = false; pageBreak(); continue; }

    // fenced code / mermaid
    if (t.startsWith("```")) {
      const lang = t.slice(3).trim();
      const code = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith("```")) code.push(lines[i++]);
      const src = code.join("\n");
      if (lang === "mermaid") {
        const d = DIAGRAMS.find((x) => src.includes(x.match));
        if (!d) throw new Error("No image for Mermaid block in " + mdPath + ":\n" + src.slice(0, 120));
        const w = Math.min(d.maxWidth, d.svgWidth);
        const h = Math.round((d.svgHeight * w) / d.svgWidth);
        push(new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { before: 120, after: 120 },
          children: [new ImageRun({ type: "png", data: fs.readFileSync(path.join(__dirname, "diagrams", d.file)),
            transformation: { width: w, height: h }, altText: { title: d.file, description: "Diagram", name: d.file } })],
        }));
      } else {
        code.forEach((c, k) => push(new Paragraph({
          shading: { type: ShadingType.CLEAR, fill: "F3F5F9", color: "auto" },
          spacing: { before: k === 0 ? 80 : 0, after: k === code.length - 1 ? 120 : 0, line: 240 },
          indent: { left: 120, right: 120 },
          children: [new TextRun({ text: c.length ? c : " ", font: MONO, size: 17 })],
        })));
      }
      continue;
    }

    // tables
    if (t.startsWith("|")) {
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        const row = lines[i].trim();
        if (!/^\|[\s:|-]+\|$/.test(row)) rows.push(splitRow(row));
        i++;
      }
      i--;
      push(table(rows, { cover: inCover }));
      push(new Paragraph({ spacing: { before: 0, after: 60 }, children: [] }));
      continue;
    }

    // headings
    const h = t.match(/^(#{1,6}) (.*)$/);
    if (h) {
      const level = h[1].length;
      const text = h[2];
      if (inCover) {
        if (level === 1) docTitle = text;
        push(new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { before: level === 1 ? 1800 : 120, after: 240 },
          children: [new TextRun({ text, font: FONT, bold: true, size: level === 1 ? 52 : 34, color: BRAND })],
        }));
        continue;
      }
      if (/^table of contents$/i.test(text)) {
        push(new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: "Table of Contents", font: FONT, bold: true, size: 32, color: BRAND })] }));
        push(new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-3" }));
        skippingToc = true;
        continue;
      }
      const map = { 2: HeadingLevel.HEADING_1, 3: HeadingLevel.HEADING_2, 4: HeadingLevel.HEADING_3, 5: HeadingLevel.HEADING_4 };
      push(new Paragraph({ heading: map[Math.min(Math.max(level, 2), 5)], children: inline(text) }));
      continue;
    }

    // block quote (placeholders such as "[ Insert ... ]")
    if (t.startsWith(">")) {
      push(new Paragraph({
        alignment: inCover ? AlignmentType.CENTER : AlignmentType.LEFT,
        spacing: { before: 120, after: 120 },
        border: inCover ? undefined : { left: { style: BorderStyle.SINGLE, size: 18, color: "A5B4FC", space: 8 } },
        indent: inCover ? undefined : { left: 200 },
        children: inline(t.replace(/^>\s?/, ""), { color: MUTED, italics: true }),
      }));
      continue;
    }

    // lists
    const li = line.match(/^(\s*)([-*]|\d+\.)\s+(.*)$/);
    if (li) {
      const ordered = /\d+\./.test(li[2]);
      listInstance++;
      const instance = listInstance;
      while (i < lines.length) {
        const m = lines[i].match(/^(\s*)([-*]|\d+\.)\s+(.*)$/);
        if (!m) break;
        const level = Math.min(Math.floor(m[1].length / 2), 3);
        const isOrdered = /\d+\./.test(m[2]);
        push(new Paragraph({
          numbering: { reference: isOrdered ? "numbers" : "bullets", level, instance: isOrdered && level === 0 ? instance : undefined },
          spacing: { before: 0, after: 60 },
          children: inline(m[3]),
        }));
        i++;
      }
      i--;
      void ordered;
      continue;
    }

    // paragraph: join soft-wrapped lines
    let para = t;
    while (i + 1 < lines.length) {
      const nx = lines[i + 1].trim();
      if (!nx || /^(#|\||>|```|---|[-*] |\d+\. )/.test(nx)) break;
      para += (para.endsWith("<br>") ? "" : " ") + nx;
      i++;
    }
    push(new Paragraph({
      alignment: inCover ? AlignmentType.CENTER : AlignmentType.LEFT,
      spacing: { before: 0, after: inCover ? 60 : 140 },
      children: inline(para, inCover ? { size: 26 } : {}),
    }));
  }

  const subtitle = (docTitle || path.basename(mdPath, ".md")) + " · Student Result Management System";
  const doc = new Document({
    creator: "SRMS project team",
    title: docTitle || path.basename(mdPath, ".md"),
    styles: {
      default: { document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { line: 276 } } } },
      paragraphStyles: [
        { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 32, bold: true, color: BRAND },
          paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, keepLines: true, outlineLevel: 0 } },
        { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 26, bold: true, color: BRAND },
          paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
        { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 23, bold: true, color: "2D3A52" },
          paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, keepLines: true, outlineLevel: 2 } },
        { id: "Heading4", name: "Heading 4", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 22, bold: true, italics: true, color: "2D3A52" },
          paragraph: { spacing: { before: 180, after: 80 }, keepNext: true, keepLines: true, outlineLevel: 3 } },
      ],
    },
    numbering: {
      config: [
        { reference: "bullets", levels: [0, 1, 2, 3].map((l) => ({ level: l, format: LevelFormat.BULLET, text: ["•", "◦", "▪", "•"][l],
          alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360 + l * 360, hanging: 260 } } } })) },
        { reference: "numbers", levels: [0, 1, 2, 3].map((l) => ({ level: l, format: l % 2 ? LevelFormat.LOWER_LETTER : LevelFormat.DECIMAL,
          text: `%${l + 1}.`, alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360 + l * 360, hanging: 300 } } } })) },
      ],
    },
    sections: [{
      properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, right: MARGIN, bottom: MARGIN, left: MARGIN } },
        titlePage: true },
      headers: {
        default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
          border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "C9CED8", space: 4 } },
          children: [new TextRun({ text: subtitle, size: 16, color: MUTED })] })] }),
        first: new Header({ children: [new Paragraph({ children: [] })] }),
      },
      footers: {
        default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
          new TextRun({ text: "Page ", size: 16, color: MUTED }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: MUTED }),
          new TextRun({ text: " of ", size: 16, color: MUTED }), new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 16, color: MUTED })] })] }),
        first: new Footer({ children: [new Paragraph({ children: [] })] }),
      },
      children,
    }],
  });
  return Packer.toBuffer(doc);
}

(async () => {
  const files = process.argv.slice(2).length ? process.argv.slice(2).map((f) => path.resolve(f)) : DEFAULT_FILES;
  for (const f of files) {
    const out = f.replace(/\.md$/i, ".docx");
    fs.writeFileSync(out, await convert(f));
    console.log("wrote", path.relative(ROOT, out));
  }
})().catch((e) => { console.error(e); process.exit(1); });
