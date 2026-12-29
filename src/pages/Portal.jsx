import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "../lib/api";
import { go } from "../lib/router";
import { isOwnAccount, planById, STRIPE_CUSTOMER_PORTAL } from "../config";
import { minutesFor } from "../lib/tiers";
import { FRIEND_OFF, GIFT_MONTHS, MAX_FRIENDS, REWARD_OFF, earnsGift, giftLink, monthsWithUs } from "../lib/gifts";
import { Brand, Choices, Empty, Field, Icon, Loading, Modal, Plate, useOnline, useToast } from "../components/ui";
import { LineChart, Bars } from "../components/Chart";
import { PhotoCompare } from "../components/PhotoCompare";
import { HowToButton, HowToFold } from "../components/HowTo";
import { adherence, bodySummary, checkinState, lastTimeFor, lifts, nextDay, strengthSeries, weeklySessions } from "../lib/insights";
import { bestSet, cx, fmtDate, fmtDay, kg, relDay, today, wt, isTimed, entryTimed, setText, setLong } from "../lib/util";
import { plain, planNotes, splitNotes, splitSafety, whyExercise, whyMeal, whySupplement } from "../lib/explain";

const NAV = [
  ["app", "Today", "today"],
  ["app-training", "Training", "training"],
  ["app-food", "Food", "food"],
  ["app-progress", "Progress", "progress"],
  ["app-photos", "Photos", "photos"],
  ["app-checkins", "Check-ins", "checkins"],
];

function useData() {
  const [d, setD] = useState(null);
  const load = useCallback(async () => {
    // Already offline? Say so straight away (the database library otherwise retries for a few seconds).
    if (navigator.onLine === false) { setD((old) => old || { failed: true }); return; }
    try {
      const [client, plans, workouts, body, photos, checkins, messages, answers, gift] = await Promise.all([
        api.myClient(), api.myPlans(), api.workouts(), api.bodyLogs(), api.photos(), api.checkins(), api.messages(),
        api.myAnswers().catch(() => null),
        api.myGift().catch(() => null),
      ]);
      // Under-18s don't use progress photos.
      const minor = answers?.age !== undefined && answers?.age !== "" && +answers.age < 18;
      setD({ client, plans, workouts, body, photos, checkins, messages, minor, gift });
    } catch {
      // No internet (or the server didn't answer): say so instead of loading forever.
      setD((old) => old || { failed: true });
    }
  }, []);
  useEffect(() => { load(); }, [load]);
  // Back online after a failed load? Try again by itself.
  useEffect(() => {
    if (!d?.failed) return;
    const again = () => { setD(null); load(); };
    window.addEventListener("online", again);
    return () => window.removeEventListener("online", again);
  }, [d, load]);
  return [d, load];
}

export function Portal({ route, session }) {
  const [d, reload] = useData();
  const [logDay, setLogDay] = useState(null);
  const name = (d?.client?.full_name || session.user.name || "").split(" ")[0];
  const nav = d?.minor ? NAV.filter(([r]) => r !== "app-photos") : NAV;

  const shell = (title, sub, body, actions) => (
    <div className="app">
      <aside className="side">
        <Brand light onClick={() => go("home")} />
        <nav aria-label="Client area">
          {nav.map(([r, label, icon]) => (
            <button key={r} aria-current={route === r ? "page" : undefined} onClick={() => go(r)}>
              <Icon name={icon} /> {label}
            </button>
          ))}
        </nav>
        {d?.client?.plan && (
          <div className="side-plan">
            <Plate plan={d.client.plan} size={34} />
            <div>
              <b>{planById(d.client.plan).name}</b>
              <small>{planById(d.client.plan).checkinDays === 7 ? "Check-in every week" : planById(d.client.plan).checkinDays ? "Check-in every 2 weeks" : "Your plans to keep"}</small>
            </div>
          </div>
        )}
        <div className="foot">
          {STRIPE_CUSTOMER_PORTAL && <a href={STRIPE_CUSTOMER_PORTAL} style={{ color: "#9fabb6" }}>Manage payments</a>}
          <button onClick={async () => { await api.signOut(); go("home"); }}>Log out</button>
        </div>
      </aside>
      <main className="main">
        <div className="mobile-top">
          <Brand onClick={() => go("home")} />
          <button className="textbtn" onClick={async () => { await api.signOut(); go("home"); }}>Log out</button>
        </div>
        <div className="main-head">
          <div>
            <h1>{title}</h1>
            {sub && <p>{sub}</p>}
          </div>
          {actions}
        </div>
        {body}
      </main>
      <nav className="tabbar" aria-label="Client area">
        {nav.map(([r, label, icon]) => (
          <button key={r} aria-current={route === r ? "page" : undefined} onClick={() => go(r)}>
            <Icon name={icon} />
            {label}
          </button>
        ))}
      </nav>
      {logDay && (
        <Logger
          day={logDay}
          who={d.client?.id || session.user.id}
          workouts={d.workouts}
          onClose={() => setLogDay(null)}
          onSaved={async () => { setLogDay(null); await reload(); }}
        />
      )}
    </div>
  );

  if (!d) return shell("Loading", null, <Loading />);

  if (d.failed)
    return shell("No connection", null, (
      <div className="panel">
        <Empty title="Your plans didn't load">
          <p>Check your internet, then try again. If you downloaded your plans as PDFs, they still work without internet.</p>
          <button className="btn" style={{ marginTop: 18 }} onClick={() => location.reload()}>Try again</button>
        </Empty>
      </div>
    ));

  if (!d.client)
    return shell(`Hi ${name}`, null, (
      <div className="panel">
        <Empty title="Let's get you started">
          <p>You haven't filled in the questionnaire yet. It takes {minutesFor("oneoff")} to {minutesFor("premium")} minutes, depending on your plan.</p>
          <button className="btn" style={{ marginTop: 18 }} onClick={() => go("start")}>Start the questionnaire</button>
        </Empty>
      </div>
    ));

  const training = d.plans.training;
  const food = d.plans.nutrition;
  const waiting = !training && !food; // nothing ready yet

  const pdfWho = { firstName: (d.client.full_name || "").split(" ")[0], planName: planById(d.client.plan).name };
  // A plan shows as soon as it's approved, even if the other one is still being made.
  if (route === "app-training") return shell("Training", training?.content?.title, !training ? (food ? <PlanSoon kind="training" /> : <Waiting d={d} />) : <TrainingView plan={training} workouts={d.workouts} onLog={setLogDay} reload={reload} who={d.client?.id || session.user.id} />, training && <DownloadPdf kind="training" plan={training} who={pdfWho} />);
  if (route === "app-food") return shell("Food", food?.content?.title, !food ? (training ? <PlanSoon kind="food" own={isOwnAccount(d.client)} /> : <Waiting d={d} />) : <FoodView plan={food} tier={d.client.plan} />, food && <DownloadPdf kind="food" plan={food} who={pdfWho} />);
  if (route === "app-progress") return shell("Progress", "Everything you log, as charts.", <ProgressView d={d} reload={reload} />);
  if (route === "app-photos")
    return d.minor
      ? shell("Photos", null, <div className="panel"><Empty title="No photos needed">We track your progress with your lifts, weigh-ins and check-ins instead.</Empty></div>)
      : shell("Photos", "Private: only you and your coach can see these.", <PhotosView d={d} reload={reload} />);
  if (route === "app-checkins") return shell("Check-ins", null, <CheckinsView d={d} reload={reload} />);
  return shell(`Hi ${name}`, fmtDate(today(), { weekday: "long", day: "numeric", month: "long" }), <TodayView d={d} onLog={setLogDay} reload={reload} waiting={!training} who={d.client?.id || session.user.id} />);
}

// Saves the plan as a PDF so it works with no internet (Simon, 6 Dec 2026).
function DownloadPdf({ kind, plan, who }) {
  const toast = useToast();
  const online = useOnline();
  const [busy, setBusy] = useState(false);
  async function run() {
    setBusy(true);
    try {
      const { downloadPlanPdf } = await import("../lib/planPdf");
      await downloadPlanPdf(kind, plan, who);
      toast("PDF downloaded. It works without internet.");
    } catch {
      toast(navigator.onLine ? "The PDF didn't download. Try again." : "You're offline. Connect to the internet to download your plan.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="pdf-dl">
      <button className="btn ghost sm" onClick={run} disabled={busy || !online}>
        <Icon name="download" /> {busy ? "Making your PDF…" : "Download PDF"}
      </button>
      <small>{online ? "Keep a copy that works offline" : "Needs internet to download"}</small>
    </div>
  );
}

function PlanSoon({ kind, own }) {
  if (own && kind === "food")
    return (
      <div className="panel">
        <Empty title="No food plan for now">
          <p>Your coach has set you up with training only for now. If a food plan is added, it will show here.</p>
        </Empty>
      </div>
    );
  return (
    <div className="panel">
      <Empty title={kind === "food" ? "Your food plan is on its way" : "Your training plan is on its way"}>
        <p>{kind === "food" ? "Your training plan is ready now. Your food plan will show here once your coach has finished it." : "Your food plan is ready now. Your training plan will show here once your coach has finished it."}</p>
      </Empty>
    </div>
  );
}

function Waiting({ d }) {
  const c = d.client;
  const own = isOwnAccount(c); // family accounts: no payment step, no 48-hour promise
  const steps = [
    ["Answers received", true],
    ...(own ? [] : [["Payment", c.status !== "new"]]),
    ["Your coach builds your plans", false],
    ["Plans in your area", false],
  ];
  if (c.status === "new" && !own)
    return (
      <div className="panel">
        <Empty title="One step left">
          <p>Your answers are saved. Pay for your {planById(c.plan).name.toLowerCase()} and your coach starts on your plans.</p>
          <button className="btn" style={{ marginTop: 18 }} onClick={() => go("start")}>Go to payment</button>
        </Empty>
      </div>
    );
  return (
    <div className="panel">
      <h2 data-h="3">Your plans are being built</h2>
      <p className="muted" style={{ marginTop: 6 }}>{own ? "Your coach is reading your answers. Your plans will show up here when they're ready." : "Your coach is reading your answers. Your training and food plans will be here within 48 hours of paying."}</p>
      <ol className="track">
        {steps.map(([st, done], i) => (
          <li key={st} className={done ? "done" : steps.findIndex(([, d]) => !d) === i ? "now" : ""}>
            {done ? "✓ " : ""}
            {st}
          </li>
        ))}
      </ol>
      <p className="small muted" style={{ marginTop: 18 }}>While you wait: add a weigh-in on the Progress page{d.minor ? "." : " and your first photos."}</p>
    </div>
  );
}

function TodayView({ d, onLog, reload, waiting, who }) {
  const ck = checkinState(d.client);
  const nd = nextDay(d.plans.training, d.workouts);
  const b = bodySummary(d.body);
  const adh = adherence(d.workouts, d.plans.training, 14, today(), d.client.start_date);
  const lastMsg = d.checkins.find((k) => k.status === "sent");
  return (
    <div className="stack" style={{ "--gap": "16px" }}>
      {waiting ? (
        <Waiting d={d} />
      ) : (
        <div className="panel" style={{ borderColor: "var(--ink)", borderWidth: 2 }}>
          <div className="panel-head">
            <div>
              <div className="small muted">{nd?.when === "Today" ? "Today's workout" : nd?.when ? `Next workout: ${nd.when}` : "Next workout"}</div>
              <h2 data-h="3" style={{ fontSize: "1.6rem" }}>{nd?.name}</h2>
              <div className="muted">{nd?.focus}, {nd?.exercises.length} exercises</div>
            </div>
            <button className="btn" onClick={() => onLog(nd)}>{hasDraft(who, nd.name) ? "Carry on workout" : "Start workout"}</button>
          </div>
          <div className="small muted">
            {nd?.exercises.map((e) => e.name).join(", ")}
          </div>
        </div>
      )}
      <div className="stats">
        <div className="stat"><span>Next check-in</span><b>{ck ? relDay(ck.date) : "—"}</b><small>{ck ? fmtDate(ck.date) : isOwnAccount(d.client) ? "None for now" : planById(d.client.plan).checkinDays ? "Starts with your plans" : "Not on your plan"}</small></div>
        <div className="stat"><span>{adh?.fresh ? "Since you started" : "Last 2 weeks"}</span><b>{adh ? (adh.planned ? `${adh.done}/${adh.planned}` : adh.done) : d.workouts.length}</b><small>sessions done</small></div>
        <div className="stat"><span>Bodyweight</span><b>{b ? kg(b.last.value) : "—"}</b><small>{b?.rate != null ? `${b.rate > 0 ? "+" : ""}${b.rate.toFixed(2)} kg a week` : "Add your first weigh-in"}</small></div>
      </div>
      <QuickWeigh reload={reload} />
      {lastMsg && (
        <div className="panel">
          <div className="panel-head"><h2 data-h="3">Latest from your coach</h2><span className="small muted">{fmtDate(lastMsg.sent_at?.slice(0, 10))}</span></div>
          <p className="quote">{lastMsg.message}</p>
          <button className="link" style={{ marginTop: 12 }} onClick={() => go("app-checkins")}>All check-ins</button>
        </div>
      )}
      {!waiting && !isOwnAccount(d.client) && <GiftCard client={d.client} gift={d.gift} />}
    </div>
  );
}

// After 3 months on Monthly or Premium, a code to give one friend (Simon, 2 Dec 2026).
function GiftCard({ client, gift }) {
  const toast = useToast();
  if (!earnsGift(client) || client.status !== "active") return null;
  const months = monthsWithUs(client);
  const uses = gift?.uses || [];
  const waiting = uses.filter((u) => !u.reward_given_at).length;
  const copy = async (text, what) => {
    try {
      await navigator.clipboard.writeText(text);
      toast(`${what} copied`);
    } catch {
      toast("Couldn't copy. Press and hold the code to copy it instead.");
    }
  };
  return (
    <div className="panel gift">
      <div className="panel-head">
        <h2 data-h="3">Bring a friend</h2>
        <span className="small muted">{gift ? `${uses.length} of ${MAX_FRIENDS} friends joined` : `${Math.min(months, GIFT_MONTHS)} of ${GIFT_MONTHS} months`}</span>
      </div>
      {gift ? (
        <>
          {uses.length >= MAX_FRIENDS ? (
            <p>All {MAX_FRIENDS} friends have joined with your code {gift.code}. Thank you for bringing them.</p>
          ) : (
            <>
              <p>Give this code to up to {MAX_FRIENDS} friends who are new here. They get {FRIEND_OFF}% off their first payment, on any plan. For each one who joins, you get {REWARD_OFF}% off your next month, up to {MAX_FRIENDS * REWARD_OFF}%.</p>
              <div className="gift-code">
                <b>{gift.code}</b>
                <button className="btn sm" onClick={() => copy(giftLink(gift.code), "Link")}>Copy link</button>
                <button className="btn sm ghost" onClick={() => copy(gift.code, "Code")}>Copy code</button>
              </div>
            </>
          )}
          <div className="gift-bar" aria-hidden="true">{Array.from({ length: MAX_FRIENDS }, (_, i) => <i key={i} className={i < uses.length ? "on" : ""} />)}</div>
          {waiting > 0 && <p className="notice green" style={{ marginTop: 10 }}>{waiting} friend{waiting === 1 ? "" : "s"} joined with your code. Your coach is adding {Math.min(waiting * REWARD_OFF, MAX_FRIENDS * REWARD_OFF)}% off your next payment.</p>}
          {uses.length < MAX_FRIENDS && <p className="small muted">The link puts the code on their payment page for them. If they type it in themselves, that works too.</p>}
        </>
      ) : months >= GIFT_MONTHS ? (
        <p>You've been with us {GIFT_MONTHS} months. Your coach is getting your friend code ready: it will show here soon.</p>
      ) : (
        <>
          <div className="gift-bar" aria-hidden="true">{Array.from({ length: GIFT_MONTHS }, (_, i) => <i key={i} className={i < months ? "on" : ""} />)}</div>
          <p className="small muted">Stay {GIFT_MONTHS} months and you get a code for up to {MAX_FRIENDS} friends: {FRIEND_OFF}% off their first payment, and {REWARD_OFF}% off your next month for each one who joins.</p>
        </>
      )}
    </div>
  );
}

function QuickWeigh({ reload }) {
  const [w, setW] = useState("");
  const toast = useToast();
  return (
    <form
      className="panel row"
      onSubmit={async (e) => {
        e.preventDefault();
        if (!+w) return;
        await api.addBodyLog({ date: today(), weight_kg: +w });
        setW("");
        toast("Weigh-in saved");
        reload();
      }}
    >
      <label className="field" style={{ flex: 1, minWidth: 180 }}>
        <span>Today's weigh-in (kg)</span>
        <input className="input" type="number" step="0.1" inputMode="decimal" value={w} onChange={(e) => setW(e.target.value)} placeholder="e.g. 74.6" />
      </label>
      <button className="btn ink" style={{ alignSelf: "flex-end" }}>Save weigh-in</button>
    </form>
  );
}

// Short notes and safety lines show as they are; longer set-up tips fold away so the plan stays easy to read.
function Cue({ text, label = "Set-up tips" }) {
  const t = plain(text);
  if (!t) return null;
  if (t.length <= 70) return <span className="note">{t}</span>;
  const { safety, rest } = splitSafety(t);
  return (
    <>
      {safety && <span className="note">{safety}</span>}
      {rest && <details className="cue"><summary>{label}</summary><span className="note">{rest}</span></details>}
    </>
  );
}

function GoodToKnow({ items }) {
  const { safety, rest } = splitNotes(items);
  return (
    <>
      {safety.length > 0 && <><h3 className="stay-safe">Stay safe</h3><ul className="small">{safety.map((n) => <li key={n}>{n}</li>)}</ul></>}
      {rest.length > 0 && <details className="cue"><summary>Good to know</summary><ul className="small">{rest.map((n) => <li key={n}>{n}</li>)}</ul></details>}
    </>
  );
}

function TrainingView({ plan, workouts, onLog, who }) {
  const c = plan.content;
  // Open on the session that's up next, not always the first one.
  const [i, setI] = useState(() => Math.max(0, c.days.findIndex((d) => d.name === nextDay(plan, workouts || [])?.name)));
  const day = c.days[i];
  return (
    <div className="stack" style={{ "--gap": "16px" }}>
      <div className="panel">
        <div className="small muted">When</div>
        <b>{plain(c.schedule) || c.title}</b>
      </div>
      <div className="days" role="group" aria-label="Training days">
        {c.days.map((d, k) => (
          <button key={d.name} aria-pressed={k === i} onClick={() => setI(k)}>
            <b>{d.name}</b>
            <small>{d.focus}</small>
          </button>
        ))}
      </div>
      <div className="panel">
        <div className="panel-head">
          <h2 data-h="3">{day.name}</h2>
          <button className="btn" onClick={() => onLog(day)}>{hasDraft(who, day.name) ? "Carry on this workout" : "Start this workout"}</button>
        </div>
        <table className="ex-table">
          <thead><tr><th>Exercise</th><th>Sets</th><th>Reps</th><th>Rest</th></tr></thead>
          <tbody>
            {day.exercises.map((e) => {
              const last = lastTimeFor(workouts, e.name);
              return (
                <tr key={e.name}>
                  <td>
                    <span className="ex-name">{e.name} <HowToButton name={e.name} /></span>
                    {whyExercise(e.name) && <span className="why-line">{whyExercise(e.name)}</span>}
                    <Cue text={e.notes} />
                    {last && <span className="note">Last: {last.sets.map((s) => setText(s, isTimed(e.reps))).join(", ")}</span>}
                  </td>
                  <td>{e.sets}</td><td>{e.reps}</td><td>{e.rest}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <GoodToKnow items={planNotes(c)} />
      </div>
      <History workouts={workouts} />
    </div>
  );
}

function History({ workouts }) {
  const [open, setOpen] = useState(null);
  if (!workouts.length) return null;
  return (
    <div className="panel">
      <div className="panel-head"><h2 data-h="3">Logged workouts</h2><span className="small muted">{workouts.length} in total</span></div>
      <div className="hist">
        {workouts.slice(0, 12).map((w) => {
          const top = (w.entries || []).map((e) => ({ e, b: bestSet(e.sets) })).filter((x) => x.b).slice(0, 2);
          return (
            <button key={w.id} className="hist-row" style={{ textAlign: "left", cursor: "pointer" }} onClick={() => setOpen(w)}>
              <span className="muted small">{fmtDay(w.date)}</span>
              <span><b>{w.day_name}</b><span className="small muted">{top.map((x) => `${x.e.exercise} ${setText(x.b, entryTimed(x.e))}`).join(", ")}</span></span>
              <span className="chip">{((n) => `${n} set${n === 1 ? "" : "s"}`)((w.entries || []).reduce((n, e) => n + e.sets.filter((s) => s.done).length, 0))}</span>
            </button>
          );
        })}
      </div>
      {open && (
        <Modal onClose={() => setOpen(null)} label="Workout">
          <h2 data-h="3">{open.day_name}</h2>
          <p className="muted">{fmtDay(open.date)}</p>
          {(open.entries || []).map((e) => (
            <div key={e.exercise} style={{ marginTop: 14 }}>
              <b>{e.exercise}</b>
              <div className="small muted">{e.sets.filter((s) => s.done).map((s) => setLong(s, entryTimed(e))).join(", ") || "Not done"}</div>
            </div>
          ))}
          {open.notes && <p className="quote" style={{ marginTop: 16 }}>{open.notes}</p>}
          <button className="btn ink" style={{ marginTop: 22 }} onClick={() => setOpen(null)}>Close</button>
        </Modal>
      )}
    </div>
  );
}

// A half-done workout is kept on this phone until it's finished, so nothing typed is lost if the
// pop-up closes (a tap outside it, the phone's back button, or opening How to on the Training page).
// Opening How to mid-workout must not lose the reps typed so far.
const DRAFT_HOURS = 18;
const draftKey = (who, dayName) => `shc-workout-${who || "me"}-${dayName}`;
function readDraft(who, day) {
  try {
    const x = JSON.parse(localStorage.getItem(draftKey(who, day.name)) || "null");
    if (!x || Date.now() - x.at > DRAFT_HOURS * 3600000) return null;
    const names = day.exercises.map((e) => e.name).join("|");
    return x.names === names ? x : null; // plan changed since: start fresh
  } catch {
    return null;
  }
}
function hasDraft(who, dayName) {
  try {
    const x = JSON.parse(localStorage.getItem(draftKey(who, dayName)) || "null");
    return !!x && Date.now() - x.at < DRAFT_HOURS * 3600000;
  } catch {
    return false;
  }
}
function dropDraft(who, dayName) {
  try { localStorage.removeItem(draftKey(who, dayName)); } catch { /* storage off */ }
}

function freshEntries(day, workouts) {
  return day.exercises.map((e) => {
    const last = lastTimeFor(workouts, e.name);
    const timed = isTimed(e.reps);
    return {
      exercise: e.name,
      target: `${e.sets} × ${e.reps}`,
      timed,
      last,
      sets: Array.from({ length: e.sets }, (_, k) => ({ weight: timed ? "" : last?.sets[k]?.weight ?? last?.sets[0]?.weight ?? "", reps: "", done: false })),
    };
  });
}

function Logger({ day, who, workouts, onClose, onSaved }) {
  const toast = useToast();
  const [kept] = useState(() => readDraft(who, day));
  const [date, setDate] = useState(() => kept?.date || today());
  const [notes, setNotes] = useState(() => kept?.notes || "");
  const [entries, setEntries] = useState(() => kept?.entries || freshEntries(day, workouts));
  const [restored, setRestored] = useState(!!kept);
  const typed = entries.some((e) => e.sets.some((s) => s.reps !== "" || s.done)) || notes.trim() !== "";
  useEffect(() => {
    if (!typed) return;
    try {
      localStorage.setItem(draftKey(who, day.name), JSON.stringify({ at: Date.now(), names: day.exercises.map((e) => e.name).join("|"), date, notes, entries }));
    } catch { /* storage off: nothing kept, as before */ }
  }, [entries, notes, date, typed, who, day]);
  const startFresh = () => {
    dropDraft(who, day.name);
    setEntries(freshEntries(day, workouts));
    setNotes("");
    setDate(today());
    setRestored(false);
  };

  const upd = (i, k, field, v) =>
    setEntries((es) => es.map((e, a) => (a !== i ? e : { ...e, sets: e.sets.map((s, b) => (b !== k ? s : { ...s, [field]: v })) })));
  const addSet = (i) => setEntries((es) => es.map((e, a) => (a !== i ? e : { ...e, sets: [...e.sets, { ...e.sets[e.sets.length - 1], reps: "", done: false }] })));
  const doneCount = entries.reduce((n, e) => n + e.sets.filter((s) => s.done).length, 0);

  const [saving, setSaving] = useState(false);
  const [saveErr, setSaveErr] = useState("");
  async function finish() {
    setSaving(true);
    setSaveErr("");
    try {
      await saveIt();
      dropDraft(who, day.name);
      toast("Workout saved");
      onSaved();
    } catch {
      // Keep everything they typed: the window stays open so they can press Finish again.
      setSaveErr(navigator.onLine ? "That didn't save. Press Finish again." : "No internet, so it didn't save. Keep this open and press Finish when you're back online.");
    } finally {
      setSaving(false);
    }
  }
  async function saveIt() {
    await api.saveWorkout({
      date,
      day_name: day.name,
      notes,
      entries: entries.map((e) => ({
        exercise: e.exercise,
        target: e.target,
        ...(e.timed ? { timed: true } : {}),
        sets: e.sets.map((s) => ({ weight: e.timed ? 0 : +s.weight || 0, reps: +s.reps || 0, done: !!s.done && +s.reps > 0 })),
      })),
    });
  }

  return (
    <Modal onClose={onClose} label={`Log ${day.name}`} backdropCloses={false}>
      <div className="row between">
        <div>
          <h2 data-h="3" style={{ fontSize: "1.6rem" }}>{day.name}</h2>
          <span className="muted small">Fill in each set, then tick it.</span>
        </div>
        <input className="input" type="date" value={date} max={today()} onChange={(e) => setDate(e.target.value)} style={{ width: "auto" }} aria-label="Date" />
      </div>
      {restored && (
        <div className="kept-note" role="status">
          <span>Carrying on where you left off. Your sets were kept.</span>
          <button type="button" className="textbtn small" onClick={startFresh}>Start fresh</button>
        </div>
      )}
      <div style={{ marginTop: 18 }}>
        {entries.map((e, i) => (
          <div className="logger-ex" key={e.exercise}>
            <div className="row between">
              <h3 data-h="4">{e.exercise}</h3>
              <span className="chip">{e.target}</span>
            </div>
            {e.last && <div className="last">Last time ({fmtDate(e.last.date)}): {e.last.sets.map((s) => setText(s, e.timed)).join(", ")}</div>}
            <HowToFold name={e.exercise} />
            <div className={`sets${e.timed ? " timed" : ""}`}>
              <div className="set-head">{e.timed ? <><span>Set</span><span>Seconds</span><span>Done</span></> : <><span>Set</span><span>kg</span><span>Reps</span><span>Done</span></>}</div>
              {e.sets.map((s, k) => (
                <div className="set" key={k}>
                  <span className="n">{k + 1}</span>
                  {!e.timed && <input className="input" type="number" inputMode="decimal" step="0.5" value={s.weight} onChange={(ev) => upd(i, k, "weight", ev.target.value)} aria-label={`${e.exercise} set ${k + 1} weight`} />}
                  <input className="input" type="number" inputMode="numeric" value={s.reps} onChange={(ev) => upd(i, k, "reps", ev.target.value)} aria-label={e.timed ? `${e.exercise} set ${k + 1} seconds` : `${e.exercise} set ${k + 1} reps`} />
                  <button type="button" className="done" aria-pressed={s.done} aria-label={`Set ${k + 1} done`} onClick={() => upd(i, k, "done", !s.done)}>✓</button>
                </div>
              ))}
            </div>
            <button className="textbtn small" onClick={() => addSet(i)}>+ Add a set</button>
          </div>
        ))}
      </div>
      <Field label="Notes for your coach (optional)">
        <textarea className="textarea" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="How did it feel? Any pain?" />
      </Field>
      <div style={{ marginTop: 20, position: "sticky", bottom: -26, background: "var(--surface)", padding: "14px 0" }}>
        {saveErr && <div className="err-text" role="alert" style={{ marginBottom: 10 }}>{saveErr}</div>}
        {typed && <p className="small muted" style={{ marginBottom: 8 }}>Your sets are kept on this phone until you finish.</p>}
        <div className="row between">
          <button className="textbtn" onClick={onClose}>Close</button>
          <button className="btn" onClick={finish} disabled={!doneCount || saving}>{saving ? "Saving…" : `Finish workout (${doneCount} ${doneCount === 1 ? "set" : "sets"})`}</button>
        </div>
      </div>
    </Modal>
  );
}

// Meals that share a "group" (e.g. 5 dinners to pick from) show as one block with a choice of which to see.
// Simon, 9 Dec 2026: "make 5 of the dinner meals".
function mealBlocks(meals = []) {
  const out = [];
  for (const m of meals) {
    const last = out[out.length - 1];
    if (m.group && last?.options && last.group === m.group) last.options.push(m);
    else if (m.group) out.push({ group: m.group, options: [m] });
    else out.push({ meal: m });
  }
  return out;
}

function MealChoice({ group, options }) {
  const [pick, setPick] = useState(0);
  const m = options[pick] || options[0];
  return (
    <div className="meal">
      <b>{group}<span className="small muted" style={{ display: "block", fontWeight: 400 }}>{options.length} choices, any night</span></b>
      <div className="stack" style={{ "--gap": "10px" }}>
        <div className="choices" role="group" aria-label={group}>
          {options.map((o, i) => (
            <button key={o.name} type="button" className="choice" aria-pressed={i === pick} onClick={() => setPick(i)}>{o.label || o.name}</button>
          ))}
        </div>
        <div aria-live="polite">
          <p style={{ fontWeight: 700, margin: "0 0 4px" }}>{m.name}</p>
          <p className="why-line" style={{ margin: "0 0 8px" }}>{whyMeal(m)}</p>
          <ul>{m.items.map((it, k) => <li key={k}><span>{it.food}</span><span>{it.amount}</span></li>)}</ul>
          {m.note && <p className="small muted" style={{ marginTop: 10 }}>{m.note}</p>}
        </div>
      </div>
    </div>
  );
}

function FoodView({ plan, tier }) {
  const c = plan.content;
  return (
    <div className="stack" style={{ "--gap": "16px" }}>
      <div className="panel">
        <div className="panel-head">
          <div><div className="small muted">Every day</div><h2 data-h="3" style={{ fontSize: "2rem" }}>{c.calories?.toLocaleString()} kcal</h2></div>
        </div>
        <div className="macros">
          <div className="macro"><span>Protein</span><b>{c.protein_g} g</b><i style={{ "--c": "var(--red)" }} /></div>
          <div className="macro"><span>Carbs</span><b>{c.carbs_g} g</b><i style={{ "--c": "var(--blue)" }} /></div>
          <div className="macro"><span>Fat</span><b>{c.fat_g} g</b><i style={{ "--c": "var(--yellow)" }} /></div>
          {c.water_l != null && <div className="macro"><span>Water</span><b>{c.water_l} L</b><i style={{ "--c": "var(--rule)" }} /></div>}
        </div>
      </div>
      <div className="panel">
        <h2 data-h="3">Your meals</h2>
        {mealBlocks(c.meals).map((b) => (b.options ? <MealChoice key={b.group} group={b.group} options={b.options} /> : (
          <div className="meal" key={b.meal.name}>
            <div><b>{b.meal.name}</b><p className="why-line" style={{ margin: "4px 0 0" }}>{whyMeal(b.meal)}</p></div>
            <ul>{b.meal.items.map((it, k) => <li key={k}><span>{it.food}</span><span>{it.amount}</span></li>)}</ul>
          </div>
        )))}
      </div>
      {c.supplements?.length > 0 && (
        <div className="panel">
          <div className="panel-head"><h2 data-h="3">Supplements</h2><span className="small muted">Separate from your meals</span></div>
          <table className="ex-table">
            <thead><tr><th>What</th><th>How much</th><th>When</th></tr></thead>
            <tbody>
              {c.supplements.map((s, i) => (
                <tr key={i}>
                  <td>{s.name}{whySupplement(s) && <span className="why-line">{whySupplement(s)}</span>}<Cue text={s.why} label="More" /></td>
                  <td style={{ fontWeight: 400 }}>{s.dose}</td>
                  <td style={{ fontWeight: 400 }}>{s.when}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {c.shopping?.length > 0 ? <ShoppingList plan={plan} /> : !planById(tier).shoppingList && (
        <p className="small muted upsell">Want a weekly shopping list for your supermarket, with amounts and prices? It comes with Premium coaching. Message your coach to move up.</p>
      )}
      <div className="cols">
        {c.swaps?.length > 0 && <div className="panel"><h2 data-h="3">Easy swaps</h2><ul>{c.swaps.map((s) => <li key={s}>{s}</li>)}</ul></div>}
      </div>
      {c.notes?.length > 0 && <div className="panel"><GoodToKnow items={c.notes} /></div>}
    </div>
  );
}

function ProgressView({ d, reload }) {
  const b = bodySummary(d.body);
  const list = useMemo(() => lifts(d.workouts), [d.workouts]);
  const [ex, setEx] = useState(null);
  const pick = ex || list[0]?.name;
  const series = pick ? strengthSeries(d.workouts, pick) : [];
  const weeks = weeklySessions(d.workouts, 8);
  const perWeek = d.plans.training?.content?.days_per_week;
  return (
    <div className="stack" style={{ "--gap": "16px" }}>
      <div className="stats">
        <div className="stat"><span>Workouts logged</span><b>{d.workouts.length}</b></div>
        <div className="stat"><span>Weight change</span><b className={b?.change > 0 ? "up" : ""}>{b ? `${b.change > 0 ? "+" : ""}${b.change.toFixed(1)} kg` : "—"}</b><small>{b ? `since ${fmtDate(b.first.date)}` : ""}</small></div>
        <div className="stat"><span>Per week</span><b>{b?.rate != null ? `${b.rate > 0 ? "+" : ""}${b.rate.toFixed(2)}` : "—"}</b><small>kg, recent trend</small></div>
        <div className="stat"><span>Lifts going up</span><b>{list.filter((l) => l.change > 0).length}/{list.length || 0}</b></div>
      </div>
      <QuickWeigh reload={reload} />
      <div className="panel">
        <div className="panel-head">
          <h2 data-h="3">Bodyweight</h2>
          <div className="legend"><span><i style={{ background: "var(--muted)" }} />Weigh-ins</span><span><i style={{ background: "var(--red)" }} />7-day trend</span></div>
        </div>
        {b ? <LineChart series={[{ name: "Weigh-ins", colour: "var(--muted)", points: b.points, faint: true, width: 1.5 }, { name: "Trend", colour: "var(--red)", points: b.smooth }]} showDots={false} /> : <Empty title="No weigh-ins yet">Weigh yourself most mornings and add it above.</Empty>}
      </div>
      <div className="panel">
        <div className="panel-head">
          <h2 data-h="3">Strength</h2>
          {list.length > 0 && (
            <select className="select" style={{ width: "auto" }} value={pick} onChange={(e) => setEx(e.target.value)} aria-label="Exercise">
              {list.map((l) => <option key={l.name}>{l.name}</option>)}
            </select>
          )}
        </div>
        {series.length ? (
          <>
            <LineChart series={[{ name: pick, colour: "var(--blue)", points: series }]} />
            <p className="small muted" style={{ marginTop: 8 }}>{list.find((l) => l.name === pick)?.timed ? "Each point is your longest hold that day, in seconds." : series.length && series.every((x) => x.set.weight === 0) ? "Each point is your most reps in one set that day." : series.some((x) => x.set.weight === 0) ? "Each point is the weight you added that day (0 = bodyweight)." : "Each point is your best set that day, turned into an estimated one-rep max so different weights and reps can be compared."}</p>
          </>
        ) : (
          <Empty title="Nothing logged yet">Log a workout and your strength chart starts here.</Empty>
        )}
      </div>
      {list.length > 0 && (
        <div className="panel">
          <h2 data-h="3" style={{ marginBottom: 12 }}>All lifts</h2>
          <table className="ex-table">
            <thead><tr><th>Exercise</th><th>First</th><th>Now</th><th>Change</th></tr></thead>
            <tbody>
              {list.map((l) => (
                <tr key={l.name}>
                  <td>{l.name}</td>
                  <td>{setText(l.first.set, l.timed)}</td>
                  <td>{setText(l.last.set, l.timed)}</td>
                  <td className={l.change > 0 ? "up" : l.change < 0 ? "down" : ""}>{l.changeText}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <div className="panel">
        <div className="panel-head"><h2 data-h="3">Sessions a week</h2></div>
        <Bars data={weeks} target={perWeek} />
      </div>
    </div>
  );
}

function PhotosView({ d, reload }) {
  const toast = useToast();
  const [angle, setAngle] = useState("Front");
  const [date, setDate] = useState(today());
  const [busy, setBusy] = useState(false);
  const shown = d.photos.filter((p) => p.angle === angle.toLowerCase());
  const [pair, setPair] = useState([]);
  const before = shown.find((p) => p.id === pair[0]) || shown[0];
  const after = shown.find((p) => p.id === pair[1]) || shown[shown.length - 1];
  const pickPhoto = (id) => setPair((p) => (p.length >= 2 ? [id] : [...p, id]));

  return (
    <div className="stack" style={{ "--gap": "16px" }}>
      <div className="panel">
        <div className="panel-head"><h2 data-h="3">Add photos</h2><span className="small muted">Same spot, same light, every 2 weeks</span></div>
        <div className="row" style={{ alignItems: "flex-end" }}>
          <Field label="Angle"><Choices options={["Front", "Side", "Back"]} value={angle} onChange={setAngle} label="Angle" /></Field>
          <Field label="Date"><input className="input" type="date" value={date} max={today()} onChange={(e) => setDate(e.target.value)} /></Field>
          <label className="btn ink" style={{ cursor: "pointer" }}>
            {busy ? "Uploading…" : "Choose photo"}
            <input
              type="file"
              accept="image/*"
              hidden
              onChange={async (e) => {
                const f = e.target.files?.[0];
                if (!f) return;
                setBusy(true);
                try {
                  await api.uploadPhoto(f, angle.toLowerCase(), date);
                  toast("Photo added");
                  await reload();
                } catch (err) {
                  toast(err.message);
                } finally {
                  setBusy(false);
                  e.target.value = "";
                }
              }}
            />
          </label>
        </div>
      </div>
      <div className="panel">
        <div className="panel-head">
          <h2 data-h="3">Then vs now</h2>
          <Choices options={["Front", "Side", "Back"]} value={angle} onChange={(v) => { setAngle(v); setPair([]); }} label="Show angle" />
        </div>
        {shown.length >= 2 ? (
          <div className="cols" style={{ alignItems: "start" }}>
            <PhotoCompare before={before} after={after} />
            <div className="stack">
              <p className="muted small">Tap two photos to compare them. The first one you tap is the "before".</p>
              <div className="thumbs">
                {shown.map((p) => (
                  <button key={p.id} className="thumb" aria-pressed={p.id === before?.id || p.id === after?.id} onClick={() => pickPhoto(p.id)}>
                    <img src={p.url} alt={`${angle} photo ${fmtDate(p.date)}`} />
                    <span>{fmtDate(p.date)}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <Empty title={shown.length ? "One more to go" : "No photos yet"}>Add at least two {angle.toLowerCase()} photos on different days to compare them.</Empty>
        )}
      </div>
    </div>
  );
}

function CheckinsView({ d, reload }) {
  const toast = useToast();
  const plan = planById(d.client.plan);
  const ck = checkinState(d.client);
  const latestW = d.body[d.body.length - 1]?.weight_kg || "";
  const open = d.checkins.find((k) => k.status !== "sent");
  const [f, setF] = useState(open?.form || { weight: latestW, sleep: "", energy: "", hunger: "", stress: "", adherence: "", wins: "", struggles: "", questions: "" });
  const set = (k) => (v) => setF((x) => ({ ...x, [k]: v?.target ? v.target.value : v }));
  const [msg, setMsg] = useState("");
  const sent = d.checkins.filter((k) => k.status === "sent");

  return (
    <div className="stack" style={{ "--gap": "16px" }}>
      {isOwnAccount(d.client) && d.client.status !== "active" ? (
        <div className="panel">
          <Empty title="No check-ins for now">
            <p>Your coach has set you up with training only for now. Log your workouts and they'll see how you're getting on.</p>
          </Empty>
        </div>
      ) : !plan.checkinDays ? (
        <>
          <div className="notice">The one-off plan doesn't include check-ins. Move to monthly coaching any time to get a check-in every 2 weeks.</div>
          <SelfAdjust />
        </>
      ) : (
        <div className="panel">
          <div className="panel-head">
            <div>
              <h2 data-h="3">{ck ? (ck.due ? "Your check-in is due" : `Next check-in: ${relDay(ck.date).toLowerCase()}`) : "Check-ins start with your plans"}</h2>
              {ck && <div className="small muted">{fmtDate(ck.date, { weekday: "long", day: "numeric", month: "long" })}</div>}
            </div>
            {open?.form && <span className="chip green">Sent to your coach</span>}
          </div>
          {!ck ? (
            <p className="muted">Your first check-in opens {plan.checkinDays === 7 ? "a week" : "2 weeks"} after your plans arrive. Until then, log your sessions and weigh in most mornings: that's what the check-in looks at. Questions before then? Send your coach a message below.</p>
          ) : (
          <form
            className="stack"
            style={{ "--gap": "18px" }}
            onSubmit={async (e) => {
              e.preventDefault();
              await api.submitCheckinForm({ ...f, weight: +f.weight || null, adherence: +f.adherence || null });
              toast("Check-in sent to your coach");
              reload();
            }}
          >
            <div className="two">
              <Field label="Weight this morning (kg)"><input className="input" type="number" step="0.1" value={f.weight} onChange={set("weight")} /></Field>
              <Field label="Average sleep (hours)"><input className="input" type="number" step="0.5" value={f.sleep} onChange={set("sleep")} /></Field>
            </div>
            <Field label="Energy"><Choices options={["1", "2", "3", "4", "5"]} value={String(f.energy)} onChange={set("energy")} label="Energy, 1 low to 5 high" /></Field>
            <Field label="Hunger"><Choices options={["1", "2", "3", "4", "5"]} value={String(f.hunger)} onChange={set("hunger")} label="Hunger, 1 low to 5 high" /></Field>
            <Field label="How closely did you follow the food plan?"><Choices options={["50", "60", "70", "80", "90", "100"]} value={String(f.adherence)} onChange={set("adherence")} label="Food plan percentage" /></Field>
            <Field label="Wins"><textarea className="textarea" value={f.wins} onChange={set("wins")} placeholder="PRs, good days, things that felt easier" /></Field>
            <Field label="Struggles"><textarea className="textarea" value={f.struggles} onChange={set("struggles")} /></Field>
            <Field label="Questions for your coach"><textarea className="textarea" value={f.questions} onChange={set("questions")} /></Field>
            <div><button className="btn">{open?.form ? "Update my check-in" : "Send check-in"}</button></div>
          </form>
          )}
        </div>
      )}

      {(plan.checkinDays || sent.length > 0) && <div className="panel">
        <h2 data-h="3" style={{ marginBottom: 12 }}>From your coach</h2>
        {sent.length === 0 ? (
          <p className="muted">Your check-in replies will appear here.</p>
        ) : (
          <div className="stack">
            {sent.map((k) => (
              <article key={k.id} style={{ paddingBottom: 16, borderBottom: "1px solid var(--rule-soft)" }}>
                <div className="small muted">{fmtDate(k.sent_at?.slice(0, 10), { day: "numeric", month: "long" })}</div>
                <p style={{ marginTop: 6 }}>{k.message}</p>
                {k.changes?.length > 0 && (
                  <div style={{ marginTop: 10 }}>
                    <b className="small">What changed</b>
                    <ul className="changes small">{k.changes.map((c) => <li key={c}>{c}</li>)}</ul>
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </div>}

      <div className="panel">
        <h2 data-h="3" style={{ marginBottom: 12 }}>Messages</h2>
        <div className="stack" style={{ "--gap": "8px" }}>
          {d.messages.map((m) => (
            <div key={m.id} style={{ justifySelf: m.from === "client" ? "end" : "start", maxWidth: "80%", background: m.from === "client" ? "var(--ink)" : "var(--paper-2)", color: m.from === "client" ? "var(--paper)" : "var(--ink)", padding: "10px 14px", borderRadius: 14, marginLeft: m.from === "client" ? "auto" : 0, width: "fit-content" }}>
              {m.body}
            </div>
          ))}
        </div>
        <form
          className="row"
          style={{ marginTop: 14 }}
          onSubmit={async (e) => {
            e.preventDefault();
            if (!msg.trim()) return;
            await api.sendMessage(msg.trim());
            setMsg("");
            reload();
          }}
        >
          <input className="input" style={{ flex: 1 }} value={msg} onChange={(e) => setMsg(e.target.value)} placeholder="Message your coach" aria-label="Message your coach" />
          <button className="btn ink">Send</button>
        </form>
      </div>
    </div>
  );
}

// One-off clients have no check-ins, so they get the same rules the coach uses, written simply (Coaching Rules, section 4).
const ADJUST = [
  ["Your weight", [
    "Weigh in most mornings, after the toilet and before food. Look at the weekly average, not single days.",
    "Ignore the jump in the first week of a new plan. It's water and food, not fat.",
  ]],
  ["Losing fat", [
    "Losing less than 0.25% of your weight a week for 2 weeks, and sticking to the plan? Eat 100–200 kcal less (from carbs or fat), or walk about 2,000 more steps a day.",
    "Losing more than 1% a week? Eat 100–200 kcal more.",
    "Dieting for 8–12 weeks, or hunger, mood or training falling apart? Have 1–2 weeks at maintenance.",
  ]],
  ["Building muscle", [
    "Not gaining for 2–3 weeks? Eat 100–200 kcal more.",
    "Gaining more than about 0.5% of your weight a week? Eat 100–200 kcal less.",
  ]],
  ["Your lifts", [
    "Hit the top of the rep range on every set? Add the smallest weight jump next time.",
    "Stuck for 2–3 weeks while sleeping and eating well? Check you're ending sets 0–2 reps from failure (1–3 on heavy barbell lifts), then change the rep range or swap the exercise.",
    "Lifts dropping 2 sessions in a row, joints aching, sleeping badly? Take an easy week: half the sets, 3–4 reps from failure.",
    "Pain, not just effort? Swap the exercise. If it lasts, see a GP or physio.",
  ]],
  ["Sticking to it", [
    "Doing less than about 4 in 5 sessions or food days? Make the plan easier to fit your life before you change the numbers.",
  ]],
];

function SelfAdjust() {
  return (
    <div className="panel">
      <div className="panel-head"><h2 data-h="3">Adjust it yourself</h2><span className="small muted">The rules your coach uses</span></div>
      <div className="stack" style={{ "--gap": "16px" }}>
        {ADJUST.map(([title, items]) => (
          <div key={title}>
            <b>{title}</b>
            <ul className="adjust-list">{items.map((x) => <li key={x}>{x}</li>)}</ul>
          </div>
        ))}
      </div>
    </div>
  );
}

// Shopping list for the shops they told us about. Ticks stay on this phone only.
function ShoppingList({ plan }) {
  const items = plan.content.shopping || [];
  const key = `shc-shop-${plan.id || "plan"}`;
  const [ticked, setTicked] = useState(() => {
    try { return JSON.parse(localStorage.getItem(key) || "[]"); } catch { return []; }
  });
  const save = (next) => {
    setTicked(next);
    try { localStorage.setItem(key, JSON.stringify(next)); } catch { /* storage off: ticks just aren't kept */ }
  };
  const shops = [...new Set(items.map((x) => x.shop || "Any shop"))];
  const money = (s) => parseFloat(String(s || "").replace(/[^0-9.]/g, "")) || 0;
  const total = items.reduce((n, x) => n + money(x.price), 0);
  return (
    <div className="panel">
      <div className="panel-head">
        <h2 data-h="3">{plan.content.shopping_title || "Shopping list"}</h2>
        <span className="small muted">{total > 0 ? `About £${total.toFixed(2)} for this list` : "For a week"}</span>
      </div>
      {plan.content.shopping_note && <p className="small muted" style={{ marginTop: -6, marginBottom: 14 }}>{plan.content.shopping_note}</p>}
      <div className="stack" style={{ "--gap": "16px" }}>
        {shops.map((shop) => (
          <div key={shop} className="shop-group">
            <b>{shop}</b>
            <ul className="shop-list">
              {items.map((x, i) => (x.shop || "Any shop") !== shop ? null : (
                <li key={i} className={ticked.includes(i) ? "done" : ""}>
                  <label>
                    <input type="checkbox" checked={ticked.includes(i)} onChange={() => save(ticked.includes(i) ? ticked.filter((n) => n !== i) : [...ticked, i])} />
                    <span className="shop-item">{x.item}{x.note && <small className="muted"> {x.note}</small>}</span>
                    <span className="shop-amount">{x.amount}</span>
                    {x.price && <span className="shop-price">{x.price}</span>}
                  </label>
                </li>
              ))}
            </ul>
          </div>
        ))}
        <div className="row between">
          <span className="small muted">Prices are a guide and change. Out of stock? Use the easy swaps below.</span>
          {ticked.length > 0 && <button className="textbtn small" onClick={() => save([])}>Clear ticks</button>}
        </div>
      </div>
    </div>
  );
}
