// Builds the Word report. Run from the scratchpad folder where results.json, toc.json and node_modules live:
//   node D:/assignments/restaurent/report/tools/build.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType,
  BorderStyle, ShadingType, Footer, PageNumber, PageBreak, HeadingLevel, TabStopType,
} = require("docx");
const { REPORT, refs } = require("./content.js");

const FIG_DIR = path.join(__dirname, "..", "figures");
const OUT = process.env.OUT || path.join(__dirname, "..", "Taj_Saraye_Report.docx");
const FONT = "Arial";
const toc = fs.existsSync("toc.json") ? JSON.parse(fs.readFileSync("toc.json", "utf8")) : {};

let words = 0;
for (const b of REPORT) if (["h1", "h2", "p"].includes(b.t)) words += b.text.trim().split(/\s+/).length;
console.log("Body word count:", words);

const body = (text) =>
  new Paragraph({ spacing: { line: 360, after: 240 }, alignment: AlignmentType.LEFT, children: [new TextRun({ text, font: FONT, size: 24 })] });

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
}

const caption = (text) =>
  new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 120, line: 276 },
    children: [new TextRun({ text, font: FONT, size: 24, bold: true })] });

const border = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
const borders = { top: border, bottom: border, left: border, right: border };

function makeTable(b) {
  const total = b.cols.reduce((a, c) => a + c, 0);
  const cell = (text, w, head) =>
    new TableCell({
      width: { size: w, type: WidthType.DXA }, borders,
      shading: head ? { fill: "E8E8E8", type: ShadingType.CLEAR, color: "auto" } : undefined,
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      children: [new Paragraph({ spacing: { line: 252 }, children: [new TextRun({ text, font: FONT, size: 20, bold: !!head })] })],
    });
  return [
    caption(b.caption),
    new Table({
      width: { size: total, type: WidthType.DXA }, columnWidths: b.cols,
      rows: [
        new TableRow({ tableHeader: true, cantSplit: true, children: b.header.map((h, i) => cell(h, b.cols[i], true)) }),
        ...b.rows.map((r) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, b.cols[i], false)) })),
      ],
    }),
    new Paragraph({ spacing: { after: 240 }, children: [] }),
  ];
}

const children = [];
const centre = (text, size, bold = false, after = 240, before = 0) =>
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before, after }, children: [new TextRun({ text, font: FONT, size, bold })] });
children.push(centre("University College Birmingham", 28, false, 120, 1200));
children.push(centre("Web Engineering (2221)", 28, false, 120));
children.push(centre("Level 7 Individual Report", 24, false, 1200));
children.push(centre("Web Development through Web Engineering", 40, true, 240));
children.push(centre("Taj Saraye: a restaurant management system built with Flask", 28, false, 1200));
const field = (label, value) =>
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 }, children: [new TextRun({ text: label + " ", font: FONT, size: 24, bold: true }), new TextRun({ text: value, font: FONT, size: 24 })] });
children.push(field("Student name:", "______________________________"));
children.push(field("Student ID:", "______________________________"));
children.push(field("Live website:", "https://moazam.pythonanywhere.com"));
children.push(field("Word count:", `${words} (excluding title page, contents, tables, figures and references)`));
children.push(new Paragraph({ children: [new PageBreak()] }));

children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [new TextRun({ text: "Contents", font: FONT, size: 28, bold: true })] }));
const tocLine = (text, indent) =>
  new Paragraph({
    spacing: { after: 80, line: 276 }, indent: { left: indent ? 360 : 0 },
    tabStops: [{ type: TabStopType.RIGHT, position: 9070, leader: "dot" }],
    children: [new TextRun({ text, font: FONT, size: 24, bold: !indent }), new TextRun({ text: "\t" + (toc[text] || "0"), font: FONT, size: 24 })],
  });
for (const b of REPORT) {
  if (b.t === "h1") children.push(tocLine(b.text, false));
  if (b.t === "h2") children.push(tocLine(b.text, true));
}
children.push(tocLine("References", false));
children.push(new Paragraph({ children: [new PageBreak()] }));

for (const b of REPORT) {
  if (b.t === "h1")
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, children: [new TextRun({ text: b.text, font: FONT, size: 28, bold: true })] }));
  else if (b.t === "h2")
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, alignment: AlignmentType.LEFT, children: [new TextRun({ text: b.text, font: FONT, size: 24, bold: true })] }));
  else if (b.t === "p") children.push(body(b.text));
  else if (b.t === "fig") {
    const file = path.join(FIG_DIR, b.file);
    const s = pngSize(file);
    const h = Math.round((b.w * s.h) / s.w);
    children.push(caption(b.caption));
    children.push(new Paragraph({
      alignment: AlignmentType.CENTER, spacing: { after: 240 },
      children: [new ImageRun({ type: "png", data: fs.readFileSync(file), transformation: { width: b.w, height: h }, altText: { title: b.caption, description: b.caption, name: b.file } })],
    }));
  } else if (b.t === "table") children.push(...makeTable(b));
}

children.push(new Paragraph({ children: [new PageBreak()] }));
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, children: [new TextRun({ text: "References", font: FONT, size: 28, bold: true })] }));
for (const r of refs) {
  const parts = r.split("*");
  children.push(new Paragraph({
    spacing: { line: 240, after: 240 }, indent: { left: 567, hanging: 567 },
    children: parts.map((t, i) => new TextRun({ text: t, font: FONT, size: 24, italics: i % 2 === 1 })),
  }));
}

const doc = new Document({
  creator: "Student",
  title: "Web Development through Web Engineering",
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 360, after: 240, line: 360 }, keepNext: true, outlineLevel: 0, alignment: AlignmentType.CENTER } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 240, after: 120, line: 360 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  sections: [{
    properties: { titlePage: true, page: { size: { width: 11906, height: 16838 }, margin: { top: 1417, bottom: 1417, left: 1417, right: 1417 } } },
    footers: {
      default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 24 })] })] }),
      first: new Footer({ children: [new Paragraph({ children: [] })] }),
    },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(OUT, buf);
  console.log("written", OUT, buf.length);
});
