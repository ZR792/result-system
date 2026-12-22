// Builds docs/SRMS_Presentation.pptx (15 slides) from the content in docs/PRESENTATION.md.
//   cd tools/pptx && npm install && node build.js
// Screenshots come from shots.py, diagrams from tools/md2docx/diagrams.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const ROOT = path.resolve(__dirname, "..", "..");
const OUT = path.join(ROOT, "docs", "SRMS_Presentation.pptx");
const SHOT = (n) => path.join(__dirname, "shots", n + ".png");
const DIAGRAM = (n) => path.join(ROOT, "tools", "md2docx", "diagrams", n + ".png");

// Colours follow the app's own indigo design.
const THEME = {
  name: "SRMS",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1E1B4B", lt1: "FFFFFF", dk2: "5B6178", lt2: "EEF0FB",
    accent1: "4F46E5", accent2: "F59E0B", accent3: "10B981",
    accent4: "E11D48", accent5: "0EA5E9", accent6: "7C3AED",
    hlink: "4F46E5", folHlink: "7C3AED",
  },
};
const HEX = THEME.colors;
// Darker shades for text on light tints of amber, green and rose (readability).
const INK = { accent2: "B45309", accent3: "047857", accent4: "BE123C" };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "Student Result Management System";
pres.subject = "Software Verification and Validation";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const S = pres.shapes;

// ---------- icons ----------
async function icon(name, hex) {
  const svg = renderToStaticMarkup(React.createElement(fa[name], { color: "#" + hex, size: 256 }));
  const png = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

// ---------- helpers (fresh option objects every call) ----------
const shadow = () => ({ type: "outer", color: "1E1B4B", opacity: 0.12, blur: 8, offset: 2, angle: 90 });

function text(slide, t, o) {
  slide.addText(t, { isTextBox: true, margin: 0, fontSize: 14, color: C.text1, valign: "top", ...o });
}
function card(slide, x, y, w, h, o = {}) {
  slide.addShape(S.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12,
    fill: { color: o.fill || C.background1, transparency: o.transparency || 0 },
    line: o.noLine ? { type: "none" } : { color: "E3E6F3", width: 0.75 },
    shadow: o.flat ? undefined : shadow(), objectName: o.name,
  });
}
function iconCircle(slide, data, x, y, d, fill, transparency = 0) {
  slide.addShape(S.OVAL, { x, y, w: d, h: d, fill: { color: fill, transparency }, line: { type: "none" } });
  const p = d * 0.27;
  slide.addImage({ data, x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p });
}
function pill(slide, label, x, y, w, fill, fg, o = {}) {
  slide.addShape(S.ROUNDED_RECTANGLE, {
    x, y, w, h: o.h || 0.36, rectRadius: (o.h || 0.36) / 2,
    fill: { color: fill, transparency: o.transparency || 0 }, line: { type: "none" },
  });
  text(slide, label, { x, y, w, h: o.h || 0.36, align: "center", valign: "middle", fontSize: o.size || 12, bold: true, color: fg });
}
function presenter(slide, who) {
  pill(slide, who, 8.35, 0.42, 1.15, C.accent1, C.accent1, { transparency: 88, size: 11, h: 0.32 });
}
function screenshot(slide, file, x, y, w) {
  const h = w * 1350 / 2160;
  slide.addShape(S.RECTANGLE, { x, y, w, h, fill: { color: C.background1 }, line: { color: "D9DCEB", width: 0.75 }, shadow: shadow() });
  slide.addImage({ path: SHOT(file), x, y, w, h });
}

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "DARK",
  background: { color: HEX.dk1 },
  objects: [],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: HEX.lt1 },
  margin: [0.4, 0.5, 0.5, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.32, w: 7.6, h: 0.65, fontSize: 30, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "SRMS  ·  Software Verification and Validation", options: { x: 0.5, y: 5.2, w: 6, h: 0.25, fontSize: 9, color: C.text2, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.25, fontSize: 9, color: C.text2, align: "right" },
});

function content(section, title, who, notes) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (who) presenter(s, who);
  if (notes) s.addNotes(notes);
  return s;
}

// Writes the theme colours into the saved file (pptxgenjs cannot).
async function applyThemeColors(file) {
  const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const order = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
  const scheme = `<a:clrScheme name="${THEME.name}">` +
    order.map((k) => `<a:${k}><a:srgbClr val="${HEX[k]}"/></a:${k}>`).join("") + "</a:clrScheme>";
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/theme\/theme\d+\.xml$/.test(n))) {
    const xml = await zip.file(name).async("string");
    zip.file(name, xml.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, scheme));
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

async function main() {
  const I = {};
  const want = {
    cap: ["FaGraduationCap", HEX.lt1], capA: ["FaGraduationCap", HEX.accent1],
    calc: ["FaCalculator", HEX.accent1], lock: ["FaLock", HEX.accent1], user: ["FaUserLock", HEX.accent1],
    check: ["FaClipboardCheck", HEX.accent1],
    admin: ["FaUserShield", HEX.lt1], teacher: ["FaChalkboardUser", HEX.lt1], student: ["FaUserGraduate", HEX.lt1],
    moon: ["FaCircleHalfStroke", HEX.accent1], bolt: ["FaBolt", HEX.accent2],
    python: ["FaPython", HEX.accent1], flask: ["FaFlask", HEX.accent1], db: ["FaDatabase", HEX.accent1],
    bootstrap: ["FaBootstrap", HEX.accent1], vial: ["FaVial", HEX.accent1], git: ["FaGitAlt", HEX.accent1],
    globe: ["FaGlobe", HEX.lt1], server: ["FaServer", HEX.lt1], dbW: ["FaDatabase", HEX.lt1],
    bulb: ["FaLightbulb", HEX.accent2],
    verify: ["FaListCheck", HEX.lt1], validate: ["FaUsers", HEX.lt1],
    unit: ["FaCube", HEX.accent1], integ: ["FaLayerGroup", HEX.accent1], shield: ["FaShieldHalved", HEX.accent1],
    review: ["FaFileLines", HEX.accent1], doc: ["FaFileLines", HEX.accent1],
    partition: ["FaTableCellsLarge", HEX.lt1], ruler: ["FaRulerHorizontal", HEX.lt1],
    ok: ["FaCircleCheck", HEX.accent3], no: ["FaCircleXmark", HEX.accent4],
    sitemap: ["FaSitemap", HEX.accent1], route: ["FaRoute", HEX.accent1], bug: ["FaBug", HEX.accent2],
    bugR: ["FaBug", HEX.accent4], sort: ["FaArrowDownWideShort", HEX.accent2], code: ["FaCode", HEX.accent1],
    docR: ["FaFileCircleExclamation", HEX.accent6],
    login: ["FaRightToBracket", HEX.accent1], deny: ["FaBan", HEX.accent4], eye: ["FaEye", HEX.accent1],
    save: ["FaFloppyDisk", HEX.accent3],
    flag: ["FaFlagCheckered", HEX.lt1], learn: ["FaBrain", HEX.lt1], play: ["FaPlay", HEX.dk1],
    terminal: ["FaTerminal", HEX.accent1], link: ["FaLink", HEX.accent1],
  };
  for (const [k, [n, hex]] of Object.entries(want)) I[k] = await icon(n, hex);

  // ===== 1. Title =====
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
  iconCircle(s, I.cap, 0.6, 0.7, 0.7, C.accent1);
  text(s, "SOFTWARE VERIFICATION AND VALIDATION", { x: 0.6, y: 1.65, w: 5, h: 0.3, fontSize: 12, bold: true, color: C.accent2, charSpacing: 1 });
  text(s, "Student Result Management System", { x: 0.6, y: 2.0, w: 5.0, h: 1.3, fontSize: 38, bold: true, color: C.background1, fontFace: THEME.headFontFace });
  text(s, "BS Software Engineering\nSindh Madressatul Islam University", { x: 0.6, y: 3.35, w: 5, h: 0.6, fontSize: 14, color: "C7C9F5" });
  text(s, [
    { text: "Group members:  ", options: { bold: true } }, { text: "______   ______   ______", options: { breakLine: true } },
    { text: "Submitted to:  ", options: { bold: true } }, { text: "______" },
  ], { x: 0.6, y: 4.2, w: 5, h: 0.6, fontSize: 13, color: C.background1, paraSpaceAfter: 4 });
  s.addImage({ path: SHOT("login"), x: 5.85, y: 1.45, w: 3.75, h: 3.75 * 1350 / 2160, shadow: shadow() });
  s.addNotes("Introduce the group. In one sentence: we built a result management system and then verified and validated it against its requirements.");

  // ===== 2. Table of contents =====
  s = content("Opening", "Table of Contents", null, "Say who presents each part.");
  const toc = [
    ["Member 1", "The project", ["Introduction", "Users and features", "Grading rules", "Tech stack"]],
    ["Member 2", "How we tested it", ["Verification and validation", "Black-box testing", "Decision tables and states", "White-box testing"]],
    ["Member 3", "Results", ["Test results", "Security and performance", "Defects found", "Conclusion and demo"]],
  ];
  toc.forEach(([who, topic, items], i) => {
    const x = 0.5 + i * 3.1;
    card(s, x, 1.25, 2.85, 3.7);
    pill(s, who, x + 0.25, 1.48, 1.15, C.accent1, C.background1, { size: 11, h: 0.3 });
    text(s, topic, { x: x + 0.25, y: 1.9, w: 2.4, h: 0.4, fontSize: 18, bold: true });
    items.forEach((it, j) => {
      const n = String(i * 4 + j + 1).padStart(2, "0");
      text(s, [{ text: n + "   ", options: { bold: true, color: C.accent1 } }, { text: it }],
        { x: x + 0.25, y: 2.5 + j * 0.58, w: 2.45, h: 0.5, fontSize: 14, valign: "middle" });
    });
  });

  // ===== 3. Introduction and objectives =====
  pres.addSection({ title: "Member 1: The project" });
  s = content("Member 1: The project", "Introduction and Objectives", "Member 1",
    "The project has two parts: building the system, and testing it properly. Every result has an exact correct answer, which makes the system well suited to the testing techniques of this course.");
  text(s, "What is SRMS?", { x: 0.5, y: 1.2, w: 4.4, h: 0.35, fontSize: 18, bold: true });
  text(s, "A web application for managing student results. Teachers enter marks, the system calculates grades, GPA and CGPA, the admin publishes results, and students view them.",
    { x: 0.5, y: 1.6, w: 4.3, h: 1.1, fontSize: 14, color: C.text2 });
  screenshot(s, "admin", 0.5, 2.8, 3.55);
  text(s, "Objectives", { x: 5.2, y: 1.2, w: 4.3, h: 0.35, fontSize: 18, bold: true });
  [[I.calc, "Calculate results automatically and correctly"],
   [I.user, "Give each user access only to their own pages and data"],
   [I.lock, "Lock results once they are submitted and published"],
   [I.check, "Verify and validate the system against its requirements"]].forEach(([ic, t], i) => {
    const y = 1.7 + i * 0.82;
    iconCircle(s, ic, 5.2, y, 0.56, C.accent1, 88);
    text(s, t, { x: 5.95, y, w: 3.55, h: 0.56, fontSize: 14, valign: "middle" });
  });

  // ===== 4. Users and features =====
  s = content("Member 1: The project", "Users and Features", "Member 1",
    "Three types of users, each with their own dashboard. Show the screenshots or the live app later in the demo.");
  [[I.admin, "Admin", C.accent1, ["Manage students, teachers and courses", "Enroll students in courses", "Review and publish results"]],
   [I.teacher, "Teacher", C.accent3, ["Enter marks for own courses", "See total and grade while typing", "Save or submit results"]],
   [I.student, "Student", C.accent2, ["View own results", "See GPA, CGPA and status", "Print transcript"]]].forEach(([ic, name, col, items], i) => {
    const x = 0.5 + i * 3.1;
    card(s, x, 1.2, 2.85, 2.6);
    iconCircle(s, ic, x + 0.25, 1.45, 0.62, col);
    text(s, name, { x: x + 1.0, y: 1.45, w: 1.7, h: 0.62, fontSize: 20, bold: true, valign: "middle" });
    text(s, items.map((t, j) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: j < items.length - 1 } })),
      { x: x + 0.25, y: 2.25, w: 2.45, h: 1.8, fontSize: 14, color: C.text2, paraSpaceAfter: 6 });
  });
  [[I.moon, "Light and dark theme"], [I.bolt, "Demo mode: switch between users with one click"]].forEach(([ic, t], i) => {
    const x = i === 0 ? 0.5 : 3.6, w = i === 0 ? 2.85 : 5.9;
    card(s, x, 4.1, w, 0.6, { fill: C.background2, noLine: true, flat: true });
    s.addImage({ data: ic, x: x + 0.22, y: 4.25, w: 0.3, h: 0.3 });
    text(s, t, { x: x + 0.65, y: 4.1, w: w - 0.8, h: 0.6, fontSize: 14, valign: "middle" });
  });

  // ===== 5. Grading rules =====
  s = content("Member 1: The project", "Grading Rules", "Member 1",
    "These rules are where most of the testing effort went, because each one has an exact expected result.");
  const comps = [["Quiz", "10"], ["Assignment", "10"], ["Midterm", "30"], ["Final", "50"]];
  comps.forEach(([n, v], i) => {
    const x = 0.5 + i * 1.6;
    card(s, x, 1.2, 1.4, 0.95, { fill: C.background2, noLine: true, flat: true });
    text(s, v, { x, y: 1.25, w: 1.4, h: 0.5, fontSize: 26, bold: true, color: C.accent1, align: "center", valign: "middle" });
    text(s, n, { x, y: 1.75, w: 1.4, h: 0.3, fontSize: 12, color: C.text2, align: "center" });
    if (i < 3) text(s, "+", { x: x + 1.4, y: 1.2, w: 0.2, h: 0.95, fontSize: 18, bold: true, color: C.text2, align: "center", valign: "middle" });
  });
  text(s, "=", { x: 6.9, y: 1.2, w: 0.4, h: 0.95, fontSize: 24, bold: true, color: C.text2, align: "center", valign: "middle" });
  card(s, 7.35, 1.2, 2.15, 0.95, { fill: C.accent1, noLine: true });
  text(s, "100", { x: 7.35, y: 1.25, w: 2.15, h: 0.5, fontSize: 26, bold: true, color: C.background1, align: "center", valign: "middle" });
  text(s, "Total marks", { x: 7.35, y: 1.75, w: 2.15, h: 0.3, fontSize: 12, color: C.background1, align: "center" });

  text(s, "Grade", { x: 0.5, y: 2.35, w: 3, h: 0.3, fontSize: 14, bold: true });
  const bands = [["F  ·  below 50", 50, C.accent4], ["D to A-  ·  50 to 84", 35, C.accent2], ["A  ·  85 to 100", 16, C.accent3]];
  let bx = 0.5;
  bands.forEach(([t, n, col]) => {
    const w = 9.0 * n / 101;
    s.addShape(S.RECTANGLE, { x: bx, y: 2.7, w, h: 0.45, fill: { color: col }, line: { color: C.background1, width: 1.5 } });
    text(s, t, { x: bx, y: 2.7, w, h: 0.45, fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle" });
    bx += w;
  });
  text(s, "11 grades: A, A-, B+, B, B-, C+, C, C-, D+, D, F.   GPA and CGPA: grade points weighted by credit hours.",
    { x: 0.5, y: 3.22, w: 9, h: 0.3, fontSize: 12, color: C.text2 });

  text(s, "Academic status", { x: 0.5, y: 3.7, w: 4, h: 0.3, fontSize: 14, bold: true });
  [["Good Standing", C.accent3, 1.55, INK.accent3], ["Warning", C.accent2, 1.1, INK.accent2], ["Probation", C.accent4, 1.2, INK.accent4]].reduce((x, [t, col, w, ink]) => {
    pill(s, t, x, 4.12, w, col, ink, { transparency: 85, size: 13, h: 0.4 });
    return x + w + 0.15;
  }, 0.5);
  text(s, "Warning: failed a course.  Probation: CGPA below 2.00.", { x: 0.5, y: 4.6, w: 4.4, h: 0.3, fontSize: 12, color: C.text2 });
  text(s, "Result flow", { x: 5.3, y: 3.7, w: 4, h: 0.3, fontSize: 14, bold: true });
  ["Draft", "Submitted", "Published"].forEach((t, i) => {
    const x = 5.3 + i * 1.45;
    card(s, x, 4.1, 1.15, 0.45, { fill: i === 2 ? C.accent1 : C.background2, noLine: true, flat: true });
    text(s, t, { x, y: 4.1, w: 1.15, h: 0.45, fontSize: 13, bold: true, align: "center", valign: "middle", color: i === 2 ? C.background1 : C.text1 });
    if (i < 2) s.addShape(S.RIGHT_ARROW, { x: x + 1.18, y: 4.23, w: 0.24, h: 0.2, fill: { color: C.text2 }, line: { type: "none" } });
  });

  // ===== 6. Tech stack =====
  s = content("Member 1: The project", "Tech Stack", "Member 1",
    "Keeping the grading rules separate from the web pages made them easy to test on their own. Hand over to Member 2.");
  [[I.python, "Python", "Language"], [I.flask, "Flask", "Web framework"], [I.db, "SQLite", "Database"],
   [I.bootstrap, "Bootstrap", "User interface"], [I.vial, "PyTest", "Testing"], [I.git, "Git + GitHub", "Version control"]].forEach(([ic, n, r], i) => {
    const x = 0.5 + (i % 3) * 1.75, y = 1.2 + Math.floor(i / 3) * 1.4;
    card(s, x, y, 1.6, 1.25);
    s.addImage({ data: ic, x: x + 0.6, y: y + 0.16, w: 0.4, h: 0.4 });
    text(s, n, { x, y: y + 0.6, w: 1.6, h: 0.3, fontSize: 14, bold: true, align: "center" });
    text(s, r, { x, y: y + 0.9, w: 1.6, h: 0.25, fontSize: 11, color: C.text2, align: "center" });
  });
  [[I.globe, "Browser", "Pages for each user", C.accent5], [I.server, "Flask application", "Pages + grading rules", C.accent1], [I.dbW, "SQLite database", "Users, courses, marks", C.accent6]].forEach(([ic, n, d, col], i) => {
    const y = 1.2 + i * 0.95;
    card(s, 6.1, y, 3.4, 0.7, { fill: col, noLine: true });
    s.addImage({ data: ic, x: 6.3, y: y + 0.18, w: 0.34, h: 0.34 });
    text(s, n, { x: 6.85, y: y + 0.08, w: 2.6, h: 0.3, fontSize: 14, bold: true, color: C.background1 });
    text(s, d, { x: 6.85, y: y + 0.38, w: 2.6, h: 0.25, fontSize: 11, color: C.background1 });
    if (i < 2) s.addShape(S.DOWN_ARROW, { x: 7.67, y: y + 0.72, w: 0.26, h: 0.22, fill: { color: C.text2 }, line: { type: "none" } });
  });
  card(s, 0.5, 4.2, 9.0, 0.7, { fill: C.accent2, transparency: 85, noLine: true, flat: true });
  s.addImage({ data: I.bulb, x: 0.72, y: 4.38, w: 0.34, h: 0.34 });
  text(s, "The grading rules are kept separate from the web pages, so they can be tested on their own.", { x: 1.25, y: 4.2, w: 8.1, h: 0.7, fontSize: 14, valign: "middle" });

  // ===== 7. Verification and validation =====
  pres.addSection({ title: "Member 2: How we tested it" });
  s = content("Member 2: How we tested it", "Verification and Validation Approach", "Member 2",
    "The requirements specification (SRS) was the basis for every test: each test is linked to a requirement.");
  [[I.verify, "Verification", "Are we building the product right?", "Checked against the requirements", C.accent1],
   [I.validate, "Validation", "Are we building the right product?", "Checked against what users need", C.accent3]].forEach(([ic, n, q, d, col], i) => {
    const x = 0.5 + i * 4.6;
    card(s, x, 1.2, 4.4, 1.5);
    iconCircle(s, ic, x + 0.25, 1.42, 0.6, col);
    text(s, n, { x: x + 1.05, y: 1.42, w: 3.2, h: 0.35, fontSize: 20, bold: true });
    text(s, q, { x: x + 1.05, y: 1.8, w: 3.2, h: 0.35, fontSize: 14, italic: true, color: col });
    text(s, d, { x: x + 1.05, y: 2.17, w: 3.2, h: 0.35, fontSize: 14, color: C.text2 });
  });
  pill(s, "The requirements specification (SRS) was the basis for all testing", 0.5, 2.92, 9.0, C.accent1, C.accent1, { transparency: 88, size: 14, h: 0.42 });
  text(s, "Testing levels", { x: 0.5, y: 3.55, w: 4, h: 0.3, fontSize: 14, bold: true });
  [[I.unit, "Unit", "The grading rules"], [I.integ, "Integration and system", "Pages, database, user flows"],
   [I.shield, "Security", "Only own pages and data"], [I.review, "Review", "Documents vs. the system"]].forEach(([ic, n, d], i) => {
    const x = 0.5 + i * 2.3;
    card(s, x, 3.9, 2.15, 1.05);
    s.addImage({ data: ic, x: x + 0.18, y: 4.05, w: 0.32, h: 0.32 });
    text(s, n, { x: x + 0.6, y: 4.0, w: 1.5, h: 0.5, fontSize: 13, bold: true, valign: "middle" });
    text(s, d, { x: x + 0.18, y: 4.52, w: 1.9, h: 0.35, fontSize: 11, color: C.text2 });
  });

  // ===== 8. Black-box testing =====
  s = content("Member 2: How we tested it", "Black-Box Testing", "Member 2",
    "Most errors happen at boundaries, so every grade limit was tested on both sides.");
  card(s, 0.5, 1.2, 4.4, 3.75);
  iconCircle(s, I.partition, 0.75, 1.42, 0.55, C.accent1);
  text(s, "Equivalence partitioning", { x: 1.45, y: 1.42, w: 3.3, h: 0.55, fontSize: 18, bold: true, valign: "middle" });
  text(s, "Divide inputs into valid and invalid groups and test one value from each.", { x: 0.75, y: 2.1, w: 3.95, h: 0.65, fontSize: 14, color: C.text2 });
  text(s, "Example: midterm mark", { x: 0.75, y: 2.9, w: 3.9, h: 0.3, fontSize: 14, bold: true });
  s.addImage({ data: I.ok, x: 0.75, y: 3.34, w: 0.26, h: 0.26 });
  pill(s, "0 to 30", 1.12, 3.29, 1.1, C.accent3, INK.accent3, { transparency: 85, size: 13 });
  s.addImage({ data: I.no, x: 0.75, y: 3.84, w: 0.26, h: 0.26 });
  [["negative", 1.05], ["above 30", 1.05], ["text", 0.6], ["empty", 0.75]].reduce((x, [t, w]) => {
    pill(s, t, x, 3.79, w, C.accent4, INK.accent4, { transparency: 87, size: 12 });
    return x + w + 0.08;
  }, 1.12);
  text(s, "Valid group accepted; each invalid group rejected with a clear message.", { x: 0.75, y: 4.3, w: 3.95, h: 0.5, fontSize: 12, color: C.text2 });

  card(s, 5.1, 1.2, 4.4, 3.75);
  iconCircle(s, I.ruler, 5.35, 1.42, 0.55, C.accent1);
  text(s, "Boundary value analysis", { x: 6.05, y: 1.42, w: 3.3, h: 0.55, fontSize: 18, bold: true, valign: "middle" });
  text(s, "Test exactly at the limits and just outside them.", { x: 5.35, y: 2.1, w: 3.95, h: 0.4, fontSize: 14, color: C.text2 });
  const L = 5.4, LW = 3.85, at = (v) => L + LW * v / 100;
  text(s, [{ text: "49 → F", options: { breakLine: true } }, { text: "50 → D" }], { x: at(50) - 0.6, y: 2.62, w: 1.2, h: 0.5, fontSize: 12, bold: true, align: "center" });
  text(s, [{ text: "84 → A-", options: { breakLine: true } }, { text: "85 → A" }], { x: at(85) - 0.6, y: 2.62, w: 1.2, h: 0.5, fontSize: 12, bold: true, align: "center" });
  [[0, 50, C.accent4], [50, 85, C.accent2], [85, 100, C.accent3]].forEach(([a, b, col]) =>
    s.addShape(S.RECTANGLE, { x: at(a), y: 3.27, w: at(b) - at(a), h: 0.16, fill: { color: col }, line: { type: "none" } }));
  [50, 85].forEach((v) => s.addShape(S.LINE, { x: at(v), y: 3.15, w: 0, h: 0.4, line: { color: C.text1, width: 1.5 } }));
  [[0, "0"], [50, "50"], [85, "85"], [100, "100"]].forEach(([v, t]) =>
    text(s, t, { x: at(v) - 0.3, y: 3.52, w: 0.6, h: 0.25, fontSize: 11, color: C.text2, align: "center" }));
  text(s, "Example: midterm", { x: 5.35, y: 3.95, w: 1.6, h: 0.36, fontSize: 14, bold: true, valign: "middle" });
  pill(s, "30 accepted", 6.95, 3.95, 1.15, C.accent3, INK.accent3, { transparency: 85, size: 12 });
  pill(s, "31 rejected", 8.18, 3.95, 1.1, C.accent4, INK.accent4, { transparency: 87, size: 12 });

  // ===== 9. Decision tables and state transitions =====
  s = content("Member 2: How we tested it", "Decision Tables and State Transitions", "Member 2",
    "Each row of the decision table and each step of the result flow has its own test.");
  text(s, "Decision table: academic status", { x: 0.5, y: 1.2, w: 4.6, h: 0.35, fontSize: 16, bold: true });
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.accent1 } } });
  const st = (t, col) => ({ text: t, options: { bold: true, color: col } });
  s.addTable([
    [hdr("CGPA 2.00 or more?"), hdr("Failed a course?"), hdr("Status")],
    ["Yes", "No", st("Good Standing", INK.accent3)],
    ["Yes", "Yes", st("Warning", INK.accent2)],
    ["No", "Any", st("Probation", INK.accent4)],
  ], { x: 0.5, y: 1.65, w: 4.6, colW: [1.7, 1.45, 1.45], rowH: 0.5, fontSize: 14, color: C.text1, valign: "middle",
    border: { type: "solid", color: "E3E6F3", pt: 1 }, margin: 0.08 });
  text(s, "Every row tested, including the exact limit (CGPA 2.00 and 1.99).", { x: 0.5, y: 4.0, w: 4.5, h: 0.6, fontSize: 12, color: C.text2 });

  text(s, "State transition: result flow", { x: 5.4, y: 1.2, w: 4.1, h: 0.35, fontSize: 16, bold: true });
  card(s, 5.4, 1.65, 4.1, 1.2, { flat: true });
  s.addImage({ path: DIAGRAM("br07-states"), x: 5.5, y: 1.77, w: 3.9, h: 3.9 * 215 / 890 });
  [[I.ok, "Draft → Submitted → Published works"], [I.no, "Cannot edit once submitted"], [I.no, "Cannot publish before submitting"]].forEach(([ic, t], i) => {
    const y = 3.1 + i * 0.48;
    s.addImage({ data: ic, x: 5.45, y: y + 0.05, w: 0.26, h: 0.26 });
    text(s, t, { x: 5.85, y, w: 3.6, h: 0.36, fontSize: 14, valign: "middle" });
  });

  // ===== 10. White-box testing =====
  s = content("Member 2: How we tested it", "White-Box Testing", "Member 2",
    "Cyclomatic complexity = number of decisions + 1. It tells us how many independent paths need a test. Hand over to Member 3.");
  text(s, "We looked inside the code and drew control flow graphs of the grading functions.", { x: 0.5, y: 1.2, w: 4.6, h: 0.65, fontSize: 14, color: C.text2 });
  text(s, "Cyclomatic complexity (decisions + 1)", { x: 0.5, y: 1.95, w: 4.6, h: 0.3, fontSize: 14, bold: true });
  [["5", "Grade calculation"], ["4", "GPA calculation"]].forEach(([v, n], i) => {
    const x = 0.5 + i * 2.35;
    card(s, x, 2.35, 2.2, 1.1, { fill: C.background2, noLine: true, flat: true });
    text(s, v, { x, y: 2.38, w: 2.2, h: 0.65, fontSize: 40, bold: true, color: C.accent1, align: "center", valign: "middle" });
    text(s, n, { x, y: 3.02, w: 2.2, h: 0.3, fontSize: 12, color: C.text2, align: "center" });
  });
  s.addImage({ data: I.ok, x: 0.5, y: 3.68, w: 0.28, h: 0.28 });
  text(s, "Every possible path was tested", { x: 0.9, y: 3.62, w: 4, h: 0.4, fontSize: 14, valign: "middle" });
  card(s, 0.5, 4.2, 4.55, 0.75, { fill: C.accent2, transparency: 85, noLine: true, flat: true });
  s.addImage({ data: I.bug, x: 0.7, y: 4.4, w: 0.34, h: 0.34 });
  text(s, [{ text: "Found: ", options: { bold: true } }, { text: "one line of code that can never run (unreachable code)" }],
    { x: 1.2, y: 4.2, w: 3.75, h: 0.75, fontSize: 14, valign: "middle" });
  card(s, 5.4, 1.2, 4.1, 3.75, { flat: true });
  const gh = 3.55, gw = gh * 620 / 560;
  s.addImage({ path: DIAGRAM("cfg-get-grade"), x: 5.4 + (4.1 - gw) / 2, y: 1.3, w: gw, h: gh });

  // ===== 11. Test results =====
  pres.addSection({ title: "Member 3: Results" });
  s = content("Member 3: Results", "Test Results", "Member 3",
    "Run pytest live in the demo to show this. The traceability matrix in the testing profile links every requirement to its tests.");
  text(s, "167", { x: 0.5, y: 1.1, w: 4.5, h: 1.0, fontSize: 66, bold: true, color: C.accent1 });
  text(s, "automated tests, all passed", { x: 0.5, y: 2.1, w: 4.5, h: 0.4, fontSize: 18, bold: true });
  [["100%", "pass rate"], ["110", "test cases"], ["10", "manual tests"]].forEach(([v, n], i) => {
    const x = 0.5 + i * 1.5;
    card(s, x, 2.7, 1.38, 0.95, { fill: C.background2, noLine: true, flat: true });
    text(s, v, { x, y: 2.74, w: 1.38, h: 0.5, fontSize: 22, bold: true, color: C.accent1, align: "center", valign: "middle" });
    text(s, n, { x, y: 3.24, w: 1.38, h: 0.3, fontSize: 11, color: C.text2, align: "center" });
  });
  s.addImage({ data: I.link, x: 0.5, y: 3.98, w: 0.3, h: 0.3 });
  text(s, "Every requirement has at least one passing test. A traceability matrix links each requirement to its tests.",
    { x: 0.95, y: 3.88, w: 4.1, h: 0.9, fontSize: 14, color: C.text2 });
  s.addShape(S.ROUNDED_RECTANGLE, { x: 5.4, y: 1.2, w: 4.1, h: 3.1, rectRadius: 0.12, fill: { color: C.text1 }, line: { type: "none" }, shadow: shadow() });
  [C.accent4, C.accent2, C.accent3].forEach((col, i) => s.addShape(S.OVAL, { x: 5.62 + i * 0.22, y: 1.38, w: 0.13, h: 0.13, fill: { color: col }, line: { type: "none" } }));
  text(s, [
    { text: "$ pytest", options: { color: "C7C9F5", breakLine: true } },
    { text: "....................  [ 43%]", options: { color: "9CA3C9", breakLine: true } },
    { text: "....................  [ 86%]", options: { color: "9CA3C9", breakLine: true } },
    { text: "........              [100%]", options: { color: "9CA3C9", breakLine: true } },
    { text: " ", options: { breakLine: true } },
    { text: "167 passed", options: { color: "34D399", bold: true } },
  ], { x: 5.7, y: 1.75, w: 3.6, h: 2.3, fontFace: "Courier New", fontSize: 14, paraSpaceAfter: 3 });
  text(s, "Three test files: grading rules, web application, demo mode", { x: 5.4, y: 4.45, w: 4.1, h: 0.4, fontSize: 12, color: C.text2, align: "center" });

  // ===== 12. Security and performance =====
  s = content("Member 3: Results", "Security and Performance", "Member 3",
    "Security tests try things a user must not be able to do. Performance: every page answered in well under the 2-second target; most in under 0.1 seconds.");
  text(s, "Security", { x: 0.5, y: 1.2, w: 4.3, h: 0.35, fontSize: 18, bold: true });
  [[I.login, "Pages need login"], [I.deny, "Wrong user type gets \u201cAccess denied\u201d"], [I.eye, "Teachers see only their own courses; students only their own results"]].forEach(([ic, t], i) => {
    const y = 1.7 + i * 0.7;
    iconCircle(s, ic, 0.5, y, 0.5, C.accent1, 90);
    text(s, t, { x: 1.15, y: y - 0.05, w: 3.7, h: 0.6, fontSize: 14, valign: "middle" });
  });
  card(s, 0.5, 4.0, 4.35, 0.95, { fill: C.accent3, transparency: 88, noLine: true, flat: true });
  s.addImage({ data: I.save, x: 0.7, y: 4.3, w: 0.34, h: 0.34 });
  text(s, [{ text: "Data safety", options: { bold: true, breakLine: true } }, { text: "If any mark is invalid, nothing is saved." }],
    { x: 1.2, y: 4.0, w: 3.55, h: 0.95, fontSize: 14, valign: "middle" });
  s.addChart(pres.charts.BAR, [{ name: "Median response (ms)",
    labels: ["Student dashboard", "Transcript", "Admin dashboard", "Students list", "Marks entry", "Offering detail", "Teacher courses"],
    values: [22.3, 22.7, 25.0, 36.6, 48.1, 53.1, 61.7] }], {
    x: 5.1, y: 1.15, w: 4.4, h: 3.2, barDir: "bar", chartColors: [HEX.accent1],
    showTitle: true, title: "Page response time (ms)", titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", dataLabelFontSize: 11, dataLabelColor: HEX.dk2, dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 11, catAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valAxisMaxVal: 80, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, barGapWidthPct: 60,
  });
  pill(s, "Target: under 2,000 ms  ·  every page passed", 5.3, 4.5, 4.0, C.accent3, INK.accent3, { transparency: 85, size: 13, h: 0.42 });

  // ===== 13. Defects found =====
  s = content("Member 3: Results", "Defects Found", "Member 3",
    "Even with all tests passing, testing from different angles still found problems. Passing tests do not prove a system has no bugs.");
  s.addChart(pres.charts.DOUGHNUT, [{ name: "Defects", labels: ["Code", "Requirements document", "Tests"], values: [6, 5, 1] }], {
    x: 0.4, y: 1.1, w: 3.6, h: 2.75, holeSize: 58, chartColors: [HEX.accent4, HEX.accent6, HEX.accent2],
    showValue: true, showPercent: false, dataLabelColor: "FFFFFF", dataLabelFontSize: 12, dataLabelFontFace: "+mn-lt",
    showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: HEX.dk2, legendFontFace: "+mn-lt", showTitle: false,
  });
  [["12", "found", C.accent1], ["7", "fixed", C.accent3]].forEach(([v, n, col], i) => {
    const x = 0.5 + i * 1.8;
    card(s, x, 4.0, 1.65, 0.95, { fill: C.background2, noLine: true, flat: true });
    text(s, v, { x, y: 4.03, w: 1.65, h: 0.55, fontSize: 28, bold: true, color: col, align: "center", valign: "middle" });
    text(s, n, { x, y: 4.58, w: 1.65, h: 0.3, fontSize: 12, color: C.text2, align: "center" });
  });
  text(s, "Examples", { x: 4.4, y: 1.2, w: 5, h: 0.35, fontSize: 18, bold: true });
  [[I.bugR, "Missing protection against cross-site request forgery", "Security weakness"],
   [I.sort, "Semesters shown in the wrong order on one page", "Display"],
   [I.code, "A line of code that can never run", "Found by white-box testing"],
   [I.docR, "Gaps in the requirements document", "Found by review"]].forEach(([ic, t, tag], i) => {
    const y = 1.7 + i * 0.72;
    card(s, 4.4, y, 5.1, 0.62, { flat: true });
    s.addImage({ data: ic, x: 4.58, y: y + 0.16, w: 0.3, h: 0.3 });
    text(s, t, { x: 5.05, y: y + 0.05, w: 4.35, h: 0.3, fontSize: 14, bold: true });
    text(s, tag, { x: 5.05, y: y + 0.34, w: 4.35, h: 0.22, fontSize: 11, color: C.text2 });
  });
  text(s, "The rest are recorded with suggested fixes.", { x: 4.4, y: 4.6, w: 5.1, h: 0.3, fontSize: 12, color: C.text2 });

  // ===== 14. Conclusion and demo =====
  s = content("Member 3: Results", "Conclusion and Demo", "Member 3",
    "Start the app beforehand (python app.py, open http://127.0.0.1:5000) and use the demo panel to switch users:\n" +
    "1. Teacher: enter an invalid mark (31) and see it rejected; complete the marks and submit.\n" +
    "2. Admin: publish the results.\n3. Student: see the grade, GPA and status.\n" +
    "4. As a student, open an admin page and see \"Access denied\".\n5. Run pytest and show all tests passing.");
  const cols = [
    [I.flag, "Conclusion", C.accent1, ["A working result system for three types of users", "Tested with black-box, white-box, security and review techniques", "All requirements met; open defects documented"]],
    [I.learn, "What we learned", C.accent3, ["Planning for testing early makes testing easier", "Different techniques find different problems", "Passing tests do not prove there are no bugs"]],
  ];
  cols.forEach(([ic, n, col, items], i) => {
    const x = 0.5 + i * 3.1;
    card(s, x, 1.2, 2.85, 3.75);
    iconCircle(s, ic, x + 0.25, 1.42, 0.55, col);
    text(s, n, { x: x + 0.95, y: 1.42, w: 1.8, h: 0.55, fontSize: 18, bold: true, valign: "middle" });
    text(s, items.map((t, j) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: j < items.length - 1 } })),
      { x: x + 0.25, y: 2.2, w: 2.45, h: 2.6, fontSize: 14, color: C.text2, paraSpaceAfter: 8 });
  });
  s.addShape(S.ROUNDED_RECTANGLE, { x: 6.7, y: 1.2, w: 2.8, h: 3.75, rectRadius: 0.12, fill: { color: C.text1 }, line: { type: "none" }, shadow: shadow() });
  iconCircle(s, I.play, 6.95, 1.42, 0.55, C.accent2);
  text(s, "Live demo", { x: 7.65, y: 1.42, w: 1.7, h: 0.55, fontSize: 18, bold: true, color: C.background1, valign: "middle" });
  ["Teacher enters marks", "Admin publishes", "Student views results", "Access denied check", "Run the tests"].forEach((t, i) => {
    const y = 2.25 + i * 0.5;
    text(s, String(i + 1), { x: 6.95, y, w: 0.32, h: 0.32, fontSize: 12, bold: true, color: C.text1, align: "center", valign: "middle", fill: { color: C.accent2 } });
    text(s, t, { x: 7.42, y: y - 0.04, w: 1.95, h: 0.4, fontSize: 14, color: C.background1, valign: "middle" });
  });

  // ===== 15. Thank you =====
  pres.addSection({ title: "Closing" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Closing" });
  iconCircle(s, I.cap, 4.55, 1.05, 0.9, C.accent1);
  text(s, "Thank You", { x: 1, y: 2.1, w: 8, h: 1.0, fontSize: 54, bold: true, color: C.background1, align: "center", valign: "middle" });
  text(s, "Questions?", { x: 1, y: 3.1, w: 8, h: 0.6, fontSize: 28, color: C.accent2, align: "center", valign: "middle" });
  text(s, "______   ·   ______   ·   ______", { x: 1, y: 4.2, w: 8, h: 0.4, fontSize: 14, color: "C7C9F5", align: "center" });
  s.addNotes("Thank the audience and invite questions.");

  await pres.writeFile({ fileName: OUT });
  await applyThemeColors(OUT);
  console.log("wrote", path.relative(ROOT, OUT));
}

main().catch((e) => { console.error(e); process.exit(1); });
