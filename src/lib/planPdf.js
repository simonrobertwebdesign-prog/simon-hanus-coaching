// Downloadable PDF copies of a client's plans, so they work with no internet.
// Simon, 6 Dec 2026: "make it so the clients can download there food plan and training plan so they can use it offline".
// Loaded only when someone presses Download PDF (it's a big library).
import { jsPDF } from "jspdf";
import { autoTable } from "jspdf-autotable";
import regularUrl from "../assets/pdf/InstrumentSans-Regular.ttf?url";
import boldUrl from "../assets/pdf/InstrumentSans-Bold.ttf?url";
import headUrl from "../assets/pdf/Anybody-Heavy.ttf?url";
import { BODY_CHARS, HEAD_CHARS } from "./pdfGlyphs";
import { findExercise } from "./exercises";
import { plain, whyExercise, whyMeal, whySupplement } from "./explain";

const INK = [21, 32, 43];
const GRAPHITE = [86, 98, 110];
const MUTED = [110, 121, 132];
const RULE = [201, 209, 216];
const PAPER = [240, 243, 246];
const RED = [211, 38, 46];

const PAGE_W = 210;
const PAGE_H = 297;
const M = 16; // side margin
const W = PAGE_W - 2 * M;
const TOP = 20; // where text starts on pages after the first
const BOTTOM = PAGE_H - 20; // keep clear of the footer

// ---------- text the fonts can draw ----------
const SWAPS = [
  [/\s*↔\s*/g, ": swap for "], [/→/g, " to "], [/µg/g, "mcg"], [/µ/g, "mc"], [/≥\s*/g, "at least "], [/≤\s*/g, "up to "], [/≈\s*/g, "about "],
  [/(\d)(?=[½¼¾])/g, "$1 "], [/½/g, "1/2"], [/¼/g, "1/4"], [/¾/g, "3/4"], [/✓/g, ""], [/[   ]/g, " "], [/[‐‑]/g, "-"],
];
const bodySet = new Set(BODY_CHARS);
const headSet = new Set(HEAD_CHARS);
function clean(text, set = bodySet) {
  let s = String(text ?? "");
  for (const [re, to] of SWAPS) s = s.replace(re, to);
  let out = "";
  for (const ch of s) {
    if (ch === "\n" || set.has(ch)) out += ch;
    else {
      const plain = ch.normalize("NFKD").replace(/[̀-ͯ]/g, "");
      out += [...plain].every((c) => set.has(c)) ? plain : "";
    }
  }
  return out.replace(/ {2,}/g, " ");
}

// ---------- fonts (fetched once, then kept) ----------
let fontData = null;
function toBase64(buf) {
  const bytes = new Uint8Array(buf);
  let bin = "";
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}
async function addFonts(doc) {
  if (!fontData) {
    fontData = await Promise.all(
      [[regularUrl, "IS-Regular.ttf", "Body", "normal"], [boldUrl, "IS-Bold.ttf", "Body", "bold"], [headUrl, "Anybody-Heavy.ttf", "Head", "normal"]].map(
        async ([url, file, name, style]) => {
          const res = await fetch(url);
          if (!res.ok) throw new Error("font");
          return [file, name, style, toBase64(await res.arrayBuffer())];
        }
      )
    );
  }
  for (const [file, name, style, data] of fontData) {
    doc.addFileToVFS(file, data);
    doc.addFont(file, name, style);
  }
}

// ---------- page helpers ----------
function writer(doc) {
  let y = TOP;
  const w = {
    get y() { return y; },
    set y(v) { y = v; },
    room(h) { if (y + h > BOTTOM) { doc.addPage(); y = TOP; } },
    // Start a block on a new page if only a sliver of it would fit here.
    // Also when only a small tail (a row or two) would spill onto the next page.
    keep(h) {
      const over = y + h - BOTTOM;
      if (over > 0 && (BOTTOM - y < Math.min(h, 70) || (over < 28 && h <= BOTTOM - TOP))) { doc.addPage(); y = TOP; }
    },
    text(str, { size = 10, style = "normal", font = "Body", color = INK, gap = 1.5, indent = 0, lead = 1.38 } = {}) {
      const t = clean(str, font === "Head" ? headSet : bodySet);
      if (!t) return;
      doc.setFont(font, style).setFontSize(size).setTextColor(...color);
      const lh = (size * 0.3528) * lead;
      for (const line of doc.splitTextToSize(t, W - indent)) {
        w.room(lh);
        doc.text(line, M + indent, y + size * 0.3528);
        y += lh;
      }
      y += gap;
    },
    heading(str, sub) {
      w.room(sub ? 26 : 20);
      y += 4;
      w.text(str, { font: "Head", size: 15, gap: sub ? 0.5 : 2.5, lead: 1.15 });
      if (sub) w.text(sub, { size: 9.5, color: GRAPHITE, gap: 2.5 });
    },
    bullets(items) {
      for (const it of items || []) {
        const before = y;
        w.text(it, { size: 9.5, indent: 5, gap: 1.2 });
        doc.setFillColor(...RED).circle(M + 1.4, before + 2, 0.7, "F");
      }
      y += 1.5;
    },
    table(opts) {
      const headStyles = { font: "Body", fontStyle: "bold", fillColor: INK, textColor: 255, fontSize: 8.5, lineColor: INK, ...(opts.headStyles || {}) };
      autoTable(doc, {
        startY: y,
        theme: "grid",
        margin: { left: M, right: M, top: TOP, bottom: PAGE_H - BOTTOM },
        rowPageBreak: "avoid",
        styles: { font: "Body", fontStyle: "normal", fontSize: 9.5, textColor: INK, lineColor: RULE, lineWidth: 0.2, cellPadding: 2.2, valign: "middle", overflow: "linebreak" },
        ...opts,
        headStyles,
        body: (opts.body || []).map((row) => row.map((c) => (c && typeof c === "object" ? { ...c, content: clean(c.content) } : clean(c)))),
        head: opts.head?.map((row) => row.map((c) => (c && typeof c === "object" ? { ...c, content: clean(c.content) } : clean(c)))),
      });
      y = doc.lastAutoTable.finalY + 6;
    },
  };
  return w;
}

function header(doc, w, { kind, title, who, dateText }) {
  // brand: a red plate and the name, like the site's logo
  doc.setFillColor(...RED).circle(M + 4.5, 16, 4.5, "F");
  doc.setFillColor(255, 255, 255).circle(M + 4.5, 16, 1.4, "F");
  doc.setFont("Head", "normal").setFontSize(12).setTextColor(...INK).text("Simon Hanus", M + 12, 15.6);
  doc.setFont("Body", "normal").setFontSize(8).setTextColor(...GRAPHITE).text("Coaching", M + 12, 19.6);
  doc.setFontSize(8).text(clean(`Saved ${dateText}`), PAGE_W - M, 15.6, { align: "right" });

  w.y = 30;
  w.text(kind, { font: "Head", size: 28, gap: 1, lead: 1.1 });
  if (title) w.text(title, { size: 12.5, style: "bold", gap: 1 });
  if (who) w.text(who, { size: 10, color: GRAPHITE, gap: 2 });
  w.text("This copy works without internet. If your coach changes your plan, download it again from the website.", { size: 8.5, color: MUTED, gap: 3 });
  doc.setDrawColor(...RED).setLineWidth(0.8).line(M, w.y, PAGE_W - M, w.y);
  w.y += 6;
}

function footers(doc) {
  const n = doc.getNumberOfPages();
  const site = new URL(import.meta.env.BASE_URL, location.href).href.replace(/^https?:\/\//, "").replace(/\/$/, "");
  for (let i = 1; i <= n; i++) {
    doc.setPage(i);
    doc.setDrawColor(...RULE).setLineWidth(0.2).line(M, PAGE_H - 13, PAGE_W - M, PAGE_H - 13);
    doc.setFont("Body", "normal").setFontSize(7.5).setTextColor(...MUTED);
    doc.text(clean(`Simon Hanus Coaching   ${site}`), M, PAGE_H - 8.5);
    doc.text(`Page ${i} of ${n}`, PAGE_W - M, PAGE_H - 8.5, { align: "right" });
  }
}

// ---------- training ----------
function training(doc, w, c) {
  const facts = [["When", c.schedule], ["How hard", c.effort], ["Getting stronger", c.progression]].filter(([, v]) => v).map(([k, v]) => [k, plain(v)]);
  if (facts.length)
    w.table({
      body: facts,
      theme: "plain",
      styles: { font: "Body", fontSize: 9.5, cellPadding: { top: 1.6, bottom: 1.6, left: 0, right: 3 }, valign: "top", textColor: INK },
      columnStyles: { 0: { cellWidth: 34, fontStyle: "bold", textColor: GRAPHITE } },
    });

  w.text("Write what you lift in the week boxes, for example 60×10, 60×9, and seconds for holds like the plank, for example 40 s. Log it on the website too when you're back online, so your coach can see it.", { size: 9, color: GRAPHITE, gap: 2 });

  const weeks = ["Week 1", "Week 2", "Week 3", "Week 4"];
  for (const day of c.days || []) {
    const body = [];
    for (const e of day.exercises || []) {
      const note = [whyExercise(e.name), plain(e.notes)].filter(Boolean).join(" ");
      const hasNote = !!note;
      const box = { content: "", rowSpan: hasNote ? 2 : 1, styles: { minCellHeight: 9.5 } };
      body.push([{ content: e.name, styles: { fontStyle: "bold" } }, String(e.sets ?? ""), String(e.reps ?? ""), String(e.rest ?? ""), ...weeks.map(() => ({ ...box }))]);
      if (hasNote) body.push([{ content: note, colSpan: 4, styles: { fontSize: 8.3, textColor: GRAPHITE, cellPadding: { top: 0.6, bottom: 2.2, left: 2.2, right: 2.2 } } }]);
    }
    const notes = (day.exercises || []).filter((e) => whyExercise(e.name) || e.notes).length;
    w.keep(16 + 8 + (day.exercises || []).length * 9.5 + notes * 5.5);
    w.heading(day.name, day.focus);
    w.table({
      head: [["Exercise", "Sets", "Reps", "Rest", ...weeks]],
      body,
      columnStyles: { 0: { cellWidth: 56 }, 1: { cellWidth: 11, halign: "center" }, 2: { cellWidth: 18, halign: "center" }, 3: { cellWidth: 17, halign: "center" } },
      headStyles: { halign: "left" },
      didParseCell: (d) => { if (d.section === "head" && d.column.index > 0) d.cell.styles.halign = "center"; },
    });
  }

  if (c.notes?.length) {
    w.heading("Good to know");
    w.bullets(c.notes.map(plain));
  }

  // How to do each exercise (the moving pictures stay on the website)
  const seen = new Set();
  const rows = [];
  const missing = [];
  for (const day of c.days || [])
    for (const e of day.exercises || []) {
      const ex = findExercise(e.name);
      const k = ex ? ex.slug : e.name;
      if (seen.has(k)) continue;
      seen.add(k);
      if (!ex) { missing.push(e.name); continue; }
      const how = [
        ...(ex.muscles ? ["Works: " + ex.muscles] : []),
        ...(ex.setup?.length ? ["Set up: " + ex.setup.join(" ")] : []),
        ...ex.steps.map((s, i) => `${i + 1}. ${s}`),
        ...(ex.tips?.[0] ? ["Tip: " + ex.tips[0]] : []),
      ].join("\n");
      rows.push([{ content: e.name, styles: { fontStyle: "bold" } }, how]);
    }
  if (rows.length) {
    doc.addPage();
    w.y = TOP;
    w.heading("How to do each exercise", "Short steps for every exercise in your plan. The moving pictures are on the website.");
    w.table({
      body: rows,
      styles: { font: "Body", fontSize: 8.8, valign: "top", cellPadding: 2.4, textColor: INK, lineColor: RULE, lineWidth: 0.2 },
      columnStyles: { 0: { cellWidth: 46 } },
    });
    if (missing.length) w.text(`Not in the library yet: ${missing.join(", ")}. Ask your coach if you're not sure how to do these.`, { size: 8.5, color: GRAPHITE });
  }
}

// ---------- food ----------
function food(doc, w, c) {
  const boxes = [
    ["Calories", c.calories ? `${Number(c.calories).toLocaleString("en-GB")} kcal` : ""],
    ["Protein", c.protein_g != null ? `${c.protein_g} g` : ""],
    ["Carbs", c.carbs_g != null ? `${c.carbs_g} g` : ""],
    ["Fat", c.fat_g != null ? `${c.fat_g} g` : ""],
    ["Water", c.water_l != null ? `${c.water_l} L` : ""],
  ].filter(([, v]) => v);
  if (boxes.length) {
    w.text("Every day", { size: 9, color: GRAPHITE, gap: 1.5 });
    const gap = 3;
    const bw = (W - gap * (boxes.length - 1)) / boxes.length;
    boxes.forEach(([label, value], i) => {
      const x = M + i * (bw + gap);
      doc.setFillColor(...PAPER).roundedRect(x, w.y, bw, 17, 2, 2, "F");
      if (i === 0) doc.setFillColor(...RED).rect(x, w.y + 2, 0.9, 13, "F");
      doc.setFont("Body", "normal").setFontSize(8).setTextColor(...GRAPHITE).text(label, x + 3.5, w.y + 6);
      doc.setFont("Head", "normal").setFontSize(i === 0 ? 13 : 12.5).setTextColor(...INK).text(clean(value, headSet), x + 3.5, w.y + 13);
    });
    w.y += 22;
  }
  if (c.meals?.length) {
    w.keep(16 + 9 * 6);
    w.heading("Your meals");
    c.meals.forEach((m, i) => {
      if (i > 0) w.keep(9 + 8.5 * (m.items || []).length + (m.note ? 18 : 0));
      if (m.group && m.group !== c.meals[i - 1]?.group) w.text(`${m.group}: the same food for the whole family, any night.`, { size: 9.5, color: GRAPHITE, gap: 2 });
      w.table({
        head: [[{ content: m.name, colSpan: 2 }]],
        headStyles: { fillColor: PAPER, textColor: INK, lineColor: RULE, fontSize: 9.5 },
        body: [
          [{ content: whyMeal(m), colSpan: 2, styles: { fontSize: 8.6, textColor: GRAPHITE } }],
          ...(m.items || []).map((it) => [it.food, it.amount]),
          ...(m.note ? [[{ content: m.note, colSpan: 2, styles: { fontSize: 8.3, textColor: GRAPHITE } }]] : []),
        ],
        columnStyles: { 1: { cellWidth: 52 } },
      });
      w.y -= 3;
    });
    w.y += 3;
  }

  if (c.supplements?.length) {
    w.keep(24 + 10 * c.supplements.length);
    w.heading("Supplements", "Separate from your meals.");
    w.table({
      head: [["What", "How much", "When"]],
      body: c.supplements.flatMap((s) => [
        [{ content: s.name, styles: { fontStyle: "bold" } }, s.dose || "", s.when || ""],
        ...(whySupplement(s) || s.why ? [[{ content: [whySupplement(s), plain(s.why)].filter(Boolean).join(" "), colSpan: 3, styles: { fontSize: 8.3, textColor: GRAPHITE, cellPadding: { top: 0.6, bottom: 2.2, left: 2.2, right: 2.2 } } }]] : []),
      ]),
      columnStyles: { 0: { cellWidth: 82 } },
    });
  }

  if (c.shopping?.length) {
    const money = (s) => parseFloat(String(s || "").replace(/[^0-9.]/g, "")) || 0;
    const total = c.shopping.reduce((n, x) => n + money(x.price), 0);
    const shops = [...new Set(c.shopping.map((x) => x.shop || "Any shop"))];
    w.keep(16 + 9 * Math.min(c.shopping.length + shops.length, 8));
    // A plan can carry its own heading and note (a shared household list).
    w.heading(c.shopping_title || "Shopping list", [c.shopping_note, total > 0 ? `About £${total.toFixed(2)} for this list. Prices are a guide and change.` : "For a week."].filter(Boolean).join(" "));
    shops.forEach((shop, i) => {
    const items = c.shopping.filter((x) => (x.shop || "Any shop") === shop);
    if (i > 0) w.keep(9 + 8.5 * Math.min(items.length, 6));
    w.table({
      head: [[{ content: shop, colSpan: 4 }]],
      headStyles: { fillColor: PAPER, textColor: INK, lineColor: RULE, fontSize: 9.5 },
      body: items.map((x) => ["", x.note ? `${x.item} ${x.note}` : x.item, x.amount || "", x.price || ""]),
      columnStyles: { 0: { cellWidth: 8 }, 2: { cellWidth: 38 }, 3: { cellWidth: 20, halign: "right" } },
      didDrawCell: (d) => {
        if (d.section !== "body" || d.column.index !== 0 || d.cell.colSpan > 1) return;
        const s = 3.2;
        doc.setDrawColor(...GRAPHITE).setLineWidth(0.3).rect(d.cell.x + (d.cell.width - s) / 2, d.cell.y + (d.cell.height - s) / 2, s, s);
      },
    });
    });
  }

  if (c.swaps?.length) { w.heading("Easy swaps"); w.bullets(c.swaps); }
  if (c.notes?.length) { w.heading("Good to know"); w.bullets(c.notes.map(plain)); }
}

// ---------- the one thing the site calls ----------
export async function planPdf(kind, plan, { firstName, planName } = {}) {
  const doc = new jsPDF({ unit: "mm", format: "a4", compress: true });
  await addFonts(doc);
  const now = new Date();
  const dateText = now.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  const label = kind === "training" ? "Training plan" : "Food plan";
  doc.setProperties({ title: `${label}, Simon Hanus Coaching`, author: "Simon Hanus Coaching", creator: "Simon Hanus Coaching" });
  const w = writer(doc);
  const who = [firstName && `Made for ${firstName}`, planName].filter(Boolean).join(", ");
  header(doc, w, { kind: label, title: plan.content?.title, who: who && `${who}.`, dateText });
  if (kind === "training") training(doc, w, plan.content || {});
  else food(doc, w, plan.content || {});
  footers(doc);
  const file = `${label} ${now.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" })}.pdf`;
  return { doc, file };
}

export async function downloadPlanPdf(kind, plan, who) {
  const { doc, file } = await planPdf(kind, plan, who);
  // Inside the clickable preview on claude.ai, files go through the viewer's own save. The live site saves normally.
  const host = typeof window !== "undefined" && typeof window.claude?.use === "function" ? await window.claude.use("downloads") : null;
  if (host) await host.save({ filename: file, data: doc.output("blob") });
  else doc.save(file);
  return file;
}
