// Turns raw logs into the numbers Simon (and Claude) look at.
import { addDays, bestSet, daysBetween, e1rm, entryTimed, today, weeklyRate, smooth, fmtDate } from "./util";
import { planById } from "../config";

export function strengthSeries(workouts, exercise) {
  const pts = [];
  for (const w of workouts) {
    const e = (w.entries || []).find((x) => x.exercise === exercise);
    const b = e && bestSet(e.sets);
    if (b) pts.push({ date: w.date, value: b.e1rm > 0 ? Math.round(b.e1rm * 10) / 10 : b.reps, set: b });
  }
  // Bodyweight lifts that later get weight added (pull-ups, dips): plot the kg added, so adding weight shows as progress.
  const bw = pts.filter((x) => x.set.weight === 0).length;
  if (bw && bw < pts.length) for (const x of pts) x.value = x.set.weight;
  return pts.sort((a, b) => (a.date < b.date ? -1 : 1));
}

export function lifts(workouts) {
  const count = {};
  for (const w of workouts) for (const e of w.entries || []) if (bestSet(e.sets)) count[e.exercise] = (count[e.exercise] || 0) + 1;
  return Object.entries(count)
    .sort((a, b) => b[1] - a[1])
    .map(([name]) => {
      const s = strengthSeries(workouts, name);
      const first = s[0], last = s[s.length - 1];
      const recent = s.slice(-3);
      const stalled = recent.length === 3 && recent[2].value <= recent[0].value;
      const timed = workouts.some((w) => (w.entries || []).some((e) => e.exercise === name && entryTimed(e)));
      return {
        name,
        timed,
        sessions: s.length,
        first,
        last,
        ...changeOf(first, last, timed),
        stalled,
      };
    });
}

// Change from the first logged best set to the latest. Weighted lifts compare estimated
// one-rep maxes; bodyweight lifts compare reps; going from bodyweight to added weight shows the kg added.
function changeOf(first, last, timed) {
  if (!first || !last) return { change: 0, changeText: "—" };
  if (timed) {
    const d = last.set.reps - first.set.reps;
    return { change: (d / first.set.reps) * 100, changeText: `${d > 0 ? "+" : ""}${d} s` };
  }
  const fw = first.set.weight, lw = last.set.weight;
  let change, changeText;
  if (fw > 0 && lw > 0) {
    change = ((last.value - first.value) / first.value) * 100;
    changeText = `${change > 0 ? "+" : ""}${change.toFixed(0)}%`;
  } else if (fw === 0 && lw === 0) {
    const d = last.set.reps - first.set.reps;
    change = (d / first.set.reps) * 100;
    changeText = `${d > 0 ? "+" : ""}${d} rep${Math.abs(d) === 1 ? "" : "s"}`;
  } else {
    change = lw > fw ? 100 : -100;
    changeText = lw > fw ? `+${lw} kg added` : "Back to bodyweight";
  }
  return { change, changeText };
}

export function weeklySessions(workouts, weeks = 8) {
  const out = [];
  const end = today();
  for (let i = weeks - 1; i >= 0; i--) {
    const to = addDays(end, -i * 7);
    const from = addDays(to, -6);
    const n = workouts.filter((w) => w.date >= from && w.date <= to).length;
    out.push({ label: fmtDate(from, { day: "numeric", month: "numeric" }), value: n, from, to });
  }
  return out;
}

// Sessions done vs planned. If the plan started inside the window, only count
// from the start date, so a new client isn't shown as behind on day one.
export function adherence(workouts, trainingPlan, days = 14, end = today(), start = null) {
  const perWeek = trainingPlan?.content?.days_per_week || trainingPlan?.days_per_week || 0;
  if (!perWeek) return null;
  let from = addDays(end, -days + 1);
  const fresh = !!(start && start > from);
  if (fresh) from = start;
  const counted = daysBetween(from, end) + 1;
  const done = workouts.filter((w) => w.date >= from && w.date <= end).length;
  const planned = fresh ? Math.floor((perWeek * counted) / 7) : Math.round((perWeek * counted) / 7);
  return { done, planned, fresh, missed: Math.max(0, planned - done), pct: planned ? Math.min(100, Math.round((done / planned) * 100)) : 100 };
}

export function bodySummary(body) {
  const pts = body.map((b) => ({ date: b.date, value: +b.weight_kg }));
  if (!pts.length) return null;
  const s = smooth(pts);
  return {
    first: pts[0],
    last: pts[pts.length - 1],
    avgNow: s[s.length - 1].avg,
    change: s[s.length - 1].avg - s[0].avg,
    rate: weeklyRate(pts),
    points: pts,
    smooth: s.map((p) => ({ date: p.date, value: Math.round(p.avg * 10) / 10 })),
  };
}

export function lastLogged(workouts) {
  return workouts.reduce((a, w) => (!a || w.date > a ? w.date : a), null);
}

export function checkinState(client) {
  if (!client?.next_checkin) return null;
  const d = daysBetween(today(), client.next_checkin);
  return { date: client.next_checkin, days: d, due: d <= 0, overdue: d < 0 };
}

// What the client needs next (for the next workout suggestion).
const WEEKDAYS = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"];
const weekdayOf = (name) => WEEKDAYS.indexOf(String(name || "").trim().slice(0, 3).toLowerCase());

// Next session to do. If every day is named after a weekday ("Monday: Lower A"),
// go by the calendar: today's session if it isn't logged yet, else the next one.
// Otherwise go round the days in order after the last one logged.
export function nextDay(trainingPlan, workouts, now = today()) {
  const days = trainingPlan?.content?.days || [];
  if (!days.length) return null;
  const last = workouts[0];
  if (days.every((d) => weekdayOf(d.name) >= 0)) {
    const dow = new Date(now + "T12:00:00").getDay();
    for (let k = 0; k < 7; k++) {
      const want = (dow + k) % 7;
      const d = days.find((x) => weekdayOf(x.name) === want);
      if (!d) continue;
      if (k === 0 && last?.date === now && last.day_name === d.name) continue;
      return { ...d, when: k === 0 ? "Today" : k === 1 ? "Tomorrow" : d.name.split(/[:\s]/)[0] };
    }
  }
  const i = last ? days.findIndex((d) => d.name === last.day_name) : -1;
  return days[(i + 1) % days.length];
}

export function lastTimeFor(workouts, exercise) {
  for (const w of workouts) {
    const e = (w.entries || []).find((x) => x.exercise === exercise);
    if (e && e.sets?.some((s) => s.done)) return { date: w.date, sets: e.sets.filter((s) => s.done) };
  }
  return null;
}

// One row per client for the coach's sheet.
export function sheetRow(client, extra = {}) {
  const ck = checkinState(client);
  const plan = planById(client.plan);
  let todo = null;
  if (client.status === "new") todo = "Not paid yet";
  else if (client.status === "paid" && !client.payment_confirmed) todo = "Check payment";
  else if (client.status === "paid") todo = extra.hasDrafts ? "Approve plans" : "Plans to make";
  else if (ck?.due) todo = "Check-in due";
  return { ...client, planName: plan.name, checkin: ck, todo };
}

// The summary Claude uses to write a check-in, and Simon reads in the report.
export function checkinSummary(b) {
  const training = b.plans.find((p) => p.kind === "training" && p.status === "live");
  const sinceLast = b.checkins.find((k) => k.status === "sent")?.sent_at?.slice(0, 10) || b.client.start_date || addDays(today(), -14);
  const period = Math.max(7, daysBetween(sinceLast, today()));
  const recent = b.workouts.filter((w) => w.date >= sinceLast);
  return {
    period_days: period,
    since: sinceLast,
    adherence: adherence(b.workouts, training, period, today(), b.client.start_date),
    sessions_logged: recent.length,
    body: bodySummary(b.body),
    lifts: lifts(b.workouts).slice(0, 8).map((l) => ({
      name: l.name,
      best_now: l.last && (l.timed ? `${l.last.set.reps} s hold` : `${l.last.set.weight > 0 ? l.last.set.weight + " kg" : "bodyweight"} × ${l.last.set.reps}`),
      best_start: l.first && (l.timed ? `${l.first.set.reps} s hold` : `${l.first.set.weight > 0 ? l.first.set.weight + " kg" : "bodyweight"} × ${l.first.set.reps}`),
      change_pct: Math.round(l.change * 10) / 10,
      stalled: l.stalled,
    })),
    latest_form: b.checkins.find((k) => k.status !== "sent")?.form || null,
    photos: b.photos.map((p) => ({ date: p.date, angle: p.angle })),
  };
}

export { e1rm };

// Starting calories from the questionnaire (Coaching Rules section 3).
// Formula: bodyweight (kg) × 31–40 by activity (the higher of job and steps).
// If they track food and their weight has held steady, what they eat now is the better number.
const JOB_LEVEL = { "Mostly sitting": 0, Student: 0, "On my feet a lot": 1, "Physical / manual": 2 };
const STEP_LEVEL = { "Under 5,000": 0, "5,000–8,000": 1, "8,000–12,000": 1, "12,000+": 2 };
const MULT = [[31, 33], [34, 36], [37, 40]];
export function startingCalories(a) {
  if (!a || !a.weight_kg) return null;
  const levels = [JOB_LEVEL[a.work], STEP_LEVEL[a.steps]].filter((x) => x !== undefined);
  const level = levels.length ? Math.max(...levels) : 1;
  const [lo, hi] = MULT[level];
  const r10 = (x) => Math.round(x / 10) * 10;
  const formula = [r10(a.weight_kg * lo), r10(a.weight_kg * hi)];
  const tracked = +a.maintenance_known || (a.weight_trend === "About the same" && +a.calories_now) || null;
  // Tracking within about 15% of the formula: start from tracking. Far off: start between the two (Coaching Rules, section 3).
  const mid = (formula[0] + formula[1]) / 2;
  const farOff = !!tracked && Math.abs(tracked - mid) / mid > 0.15;
  const base = tracked ? (farOff ? (tracked + mid) / 2 : tracked) : mid;
  const suggest = suggestCalories(a, base);
  if (suggest && farOff) suggest.why += "; their tracking is far from the formula, so this starts between the two";
  return {
    formula,
    suggest,
    multiplier: `× ${lo}–${hi}`,
    tracked,
    trackedFrom: +a.maintenance_known ? "their own maintenance number" : tracked ? "what they eat now, weight steady" : null,
    ...protein(a),
  };
}

// "76 kg", "76", "11 st 10", "11st 10lb" → kg
export function parseWeight(s) {
  const t = String(s || "").toLowerCase();
  const st = t.match(/(\d+(?:\.\d+)?)\s*st(?:one)?s?\s*(?:(\d+(?:\.\d+)?)\s*(?:lb|lbs|pounds)?)?/);
  if (st) return Math.round((+st[1] * 14 + +(st[2] || 0)) * 0.4536 * 10) / 10;
  const kg = t.match(/(\d+(?:\.\d+)?)/);
  return kg && +kg[1] >= 30 && +kg[1] <= 250 ? +kg[1] : null;
}

// Protein 1.6–2.2 g per kg; with lots of fat to lose, from goal weight (Coaching Rules, section 3).
function protein(a) {
  const goal = a.body_now === "Carrying extra fat" ? parseWeight(a.goal_weight) : null;
  const base = goal && goal < a.weight_kg ? goal : a.weight_kg;
  return { protein: [Math.round(base * 1.6), Math.round(base * 2.2)], proteinFrom: base === a.weight_kg ? "bodyweight" : `goal weight, ${base} kg` };
}

// A first suggestion for calories from the goal (Coaching Rules, section 3). Simon decides.
function suggestCalories(a, base) {
  const r50 = (x) => Math.round(x / 50) * 50;
  const pct = (lo, hi) => [r50(base * (1 + lo)), r50(base * (1 + hi))];
  const g = String(a.goal || "");
  const lean = a.body_now === "Lean";
  if (g.startsWith("Cut") || g === "Lose fat") {
    if (lean) return { range: [r50(base - 400), r50(base - 250)], why: "cut, slow because they're lean (0.25–0.5% a week)" };
    if (String(a.cut_pace).startsWith("Faster")) return { range: [r50(base - 750), r50(base - 500)], why: "cut, faster (up to 1% a week)" };
    return { range: [r50(base - 500), r50(base - 300)], why: "cut, steady (0.5–0.7% a week)" };
  }
  const newish = ["Not yet", "Under 6 months"].includes(a.experience) || a.body_now === "Carrying extra fat" || a.body_now === "Not sure";
  if (g.startsWith("Bulk") || g === "Build muscle")
    return newish ? { range: pct(0, 0.05), why: "bulk, but new or unsure of body fat: maintenance to +5%" } : { range: pct(0.05, 0.1), why: "bulk: 5–10% over maintenance" };
  if (g.startsWith("Lean bulk")) return { range: pct(0, 0.05), why: "lean bulk / maingain: maintenance to +5%" };
  if (g.startsWith("Recomp") || g === "Build muscle and lose fat") return { range: pct(-0.1, 0), why: "recomp: maintenance to 10% under" };
  if (g === "Get stronger") return { range: pct(0, 0.05), why: "strength: maintenance to +5%" };
  if (g === "Get fitter and healthier") return { range: pct(-0.05, 0), why: "fitness: about maintenance" };
  return null; // "coach decides"
}
