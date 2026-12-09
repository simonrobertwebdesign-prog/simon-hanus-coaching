import { useEffect, useMemo, useState } from "react";
import { PLANS, planById, adFromUrl } from "../config";
import { api } from "../lib/api";
import { go } from "../lib/router";
import { store, cx } from "../lib/util";
import { asks, forPlan, questionCount, minutesFor } from "../lib/tiers";
import { forgetCode, savedCode } from "../lib/gifts";
import { Brand, Choices, Field, Plate, Seg } from "../components/ui";

const HEALTH = [
  ["heart", "Has a doctor ever said you have a heart condition, or that you should only exercise under medical supervision?"],
  ["chest", "Do you get chest pain when you're active, or have you had chest pain in the last month at rest?"],
  ["dizzy", "Do you ever lose your balance from dizziness, or have you ever fainted?"],
  ["bp", "Do you have high blood pressure, diabetes or another long-term condition?"],
  ["joints", "Do you have a bone, joint or back problem that exercise could make worse?"],
  ["meds", "Are you taking any prescribed medicine?"],
  ["pregnant", "Are you pregnant, or have you given birth in the last 6 months?"],
  ["ed", "Have you ever been diagnosed with, or had treatment for, an eating disorder?"],
];

const STEPS = ["Plan", "About you", "Your goal", "Training", "Your day", "Food", "Health", "Agree", "Account", "Pay"];

export const SHOPS = ["Tesco", "Sainsbury's", "Asda", "Morrisons", "Aldi", "Lidl", "Co-op", "Waitrose", "M&S Food", "Iceland", "Ocado", "Local shop or market", "Other"];

export const GOALS = [
  "Cut: lose fat",
  "Bulk: build muscle",
  "Lean bulk / maingain: build slowly, little fat",
  "Recomp: lose fat and build muscle",
  "Get stronger",
  "Get fitter and healthier",
  "Not sure: my coach decides",
];

const blank = {
  first_name: "", last_name: "", age: "", sex: "", height_unit: "cm", height_cm: "", height_ft: "", height_in: "",
  weight_unit: "kg", weight_kg: "", weight_st: "", weight_lb: "",
  goal: "", cut_pace: "", target: "", event: "", compete: "", goal_weight: "", body_now: "", waist: "", why_now: "", holding_back: "", coached_before: "",
  experience: "", consistent: "", days: "", train_days: [], session: "", where: "", gym_name: "", equipment: [], dumbbell_max: "", routine: "", lifts: "", style_pref: "", priority: [], likes_ex: "", dislikes_ex: "", injuries: "", cardio_likes: [],
  work: "", steps: "", other_activity: "", sleep: "", stress: "", train_time: "",
  weight_trend: "", dieting: "", calories_now: "", protein_now: "", maintenance_known: "", scales: [], normal_day: "", eating_out: "", food_style: "", supps_open: "", shops: [], shops_other: "", shop_size: "", shop_where: "", found_us: "", came_from: "", anything_else: "",
  day_shape: "", household: "", prep: "", kitchen: [],
  diet: "", allergies: "", likes: "", dislikes: "", meals: "", cooking: "", budget: "", alcohol: "", tracking: "", supplements: "",
  health: {}, health_details: "", peds: "", peds_details: "",
  guardian_name: "", guardian_email: "", guardian_agree: false,
  agree_terms: false, agree_start: false, agree_data: false, agree_results: false,
};

export function Start({ route, session }) {
  const saved = store("shc-q");
  const fromRoute = route.startsWith("start-") ? route.slice(6) : null;
  const [plan, setPlan] = useState(fromRoute || saved?.plan || ""); // no plan picked for them
  const [a, setA] = useState(() => {
    const s = { ...blank, ...(saved?.answers || {}) };
    // answers saved before the tracking question changed (23 Nov)
    s.tracking = { "A bit": "I have before", "Yes, regularly": "Yes, right now" }[s.tracking] || s.tracking;
    // goals and budgets saved before 25 Nov
    s.goal = { "Build muscle": "Bulk: build muscle", "Lose fat": "Cut: lose fat", "Build muscle and lose fat": "Recomp: lose fat and build muscle" }[s.goal] || s.goal;
    s.budget = { Tight: "Under £40", Normal: "£40–£60", Flexible: "£90+" }[s.budget] || s.budget;
    // which advert they came from, if the link says (kept with the answers, shown to the coach)
    if (!s.came_from) s.came_from = adFromUrl();
    return s;
  });
  // Coming in from a plan button starts at "About you", unless this plan is already part-done
  // (a refresh, or coming back later): then carry on from the saved step.
  const [step, setStep] = useState(fromRoute ? (saved?.plan === fromRoute && saved?.step > 1 ? saved.step : 1) : saved?.step ?? 0);
  // Going from #start to #start-premium (back button, or a typed link) keeps this page open, so follow the new plan.
  useEffect(() => {
    if (!fromRoute || !PLANS.some((x) => x.id === fromRoute)) return;
    setPlan(fromRoute);
    setStep((n) => (n === 0 ? 1 : n));
  }, [fromRoute]);
  const [errors, setErrors] = useState({});
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState(null);
  const [account, setAccount] = useState({ email: "", password: "" });

  useEffect(() => {
    store("shc-q", { plan, answers: a, step });
  }, [plan, a, step]);

  const set = (k) => (v) => {
    setA((x) => ({ ...x, [k]: v?.target ? (v.target.type === "checkbox" ? v.target.checked : v.target.value) : v }));
    setErrors((e) => (e[k] ? { ...e, [k]: undefined } : e)); // the message goes as soon as they fix it
  };
  const p = planById(plan);
  const minor = a.age !== "" && +a.age < 18;
  const flags = useMemo(() => {
    const f = HEALTH.filter(([k]) => a.health[k] === "Yes").map(([, q]) => q);
    if (a.injuries?.trim()) f.push("Injury: " + a.injuries.trim());
    return f;
  }, [a]);
  // Only a "Yes" in the health check needs more detail; injuries are already described on the training step.
  const healthYes = HEALTH.some(([k]) => a.health[k] === "Yes");

  // Each plan has its own questionnaire: a heavier plate asks more (see lib/tiers.js).
  const has = (k) => asks(plan, k);

  // Logged in already? Skip the account step.
  const loggedIn = !!session?.user && session.user.role !== "coach";

  function validate(s) {
    const e = {};
    const need = (k, msg = "Please answer this") => {
      if (!asks(plan, k)) return; // not on this plan's questionnaire
      const v = a[k];
      if (v === "" || v == null || (Array.isArray(v) && !v.length)) e[k] = msg;
    };
    if (s === 0 && !plan) e.plan = "Pick a plan to continue";
    if (s === 1) {
      need("first_name"); need("last_name"); need("age"); need("sex");
      if (a.age && !(Number.isInteger(+a.age) && +a.age > 0 && +a.age <= 100)) e.age = "Please enter your age in years.";
      else if (a.age && +a.age < 14) e.age = "Coaching is for people aged 14 and over.";
      if (a.height_unit === "cm") need("height_cm"); else need("height_ft");
      if (a.weight_unit === "kg") need("weight_kg"); else need("weight_st");
    }
    if (s === 2) { need("goal"); need("why_now"); }
    if (s === 3) { need("experience"); need("days"); need("session"); need("where"); }
    if (s === 4) { need("work"); need("sleep"); }
    if (s === 5) {
      need("weight_trend", "Please pick one"); need("dieting", "Please pick one"); need("tracking", "Please pick one");
      need("diet"); need("cooking"); need("meals"); need("food_style", "Please pick one");
      if (has("shops") && !a.shops?.length) e.shops = "Pick at least one";
      const num = (k, lo, hi, msg) => { if (asks(plan, k) && a[k] !== "" && !(+a[k] >= lo && +a[k] <= hi)) e[k] = msg; };
      num("calories_now", 800, 8000, "Enter calories a day, e.g. 2400");
      num("maintenance_known", 1000, 8000, "Enter calories a day, e.g. 2600");
      num("protein_now", 10, 500, "Enter grams a day, e.g. 140");
    }
    if (s === 6) HEALTH.forEach(([k]) => { if (!a.health[k]) e["h_" + k] = "Please answer yes or no"; });
    if (s === 6 && healthYes && !a.health_details.trim()) e.health_details = "Tell us a little more so your coach can plan around it";
    if (s === 6) need("peds", "Please pick one");
    if (s === 7) {
      if (minor) {
        need("guardian_name");
        if (!/^\S+@\S+\.\S+$/.test(a.guardian_email)) e.guardian_email = "Enter a valid email address";
        if (!a.guardian_agree) e.guardian_agree = "Required";
      }
      if (!a.agree_terms) e.agree_terms = "Required";
      if (!a.agree_start) e.agree_start = "Required";
      if (!a.agree_data) e.agree_data = "Required";
    }
    setErrors(e);
    if (Object.keys(e).length) {
      setTimeout(() => document.querySelector(".err-text")?.scrollIntoView({ behavior: "smooth", block: "center" }), 30);
    }
    return !Object.keys(e).length;
  }

  function metric() {
    const height_cm = a.height_unit === "cm" ? +a.height_cm : Math.round((+a.height_ft * 12 + +(a.height_in || 0)) * 2.54);
    const weight_kg = a.weight_unit === "kg" ? +a.weight_kg : Math.round((+a.weight_st * 14 + +(a.weight_lb || 0)) * 0.4536 * 10) / 10;
    return { height_cm, weight_kg };
  }

  async function saveAnswers() {
    const { height_cm, weight_kg } = metric();
    const extra = [];
    if (minor) extra.push(`Under 18 (age ${a.age}). Parent/guardian ${a.guardian_name.trim()} (${a.guardian_email.trim()}) agreed.`);
    if (a.peds === "Yes, now") extra.push("Using steroids or other PEDs now" + (a.peds_details.trim() ? ": " + a.peds_details.trim() : ""));
    const clean = minor ? { ...a, agree_results: false } : { ...a, guardian_name: "", guardian_email: "", guardian_agree: false };
    // A friend's code that came through a link is kept with the answers, so the coach can see whose it was.
    const answers = { ...forPlan(clean, plan), height_cm, weight_kg, gift_code: savedCode() || undefined, _flags: [...flags, ...extra], submitted_at: new Date().toISOString() };
    await api.startClient({ plan, full_name: `${a.first_name} ${a.last_name}`.trim(), answers });
  }

  async function next() {
    if (!validate(step)) return;
    if (step === 7 && loggedIn) {
      setBusy(true);
      try {
        await saveAnswers();
        setStep(9);
      } catch (err) {
        setNote({ kind: "red", text: err.message });
      } finally {
        setBusy(false);
      }
      return;
    }
    setStep((s) => Math.min(s + 1, STEPS.length - 1));
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  const back = () => setStep((s) => (s === 9 && loggedIn ? 7 : Math.max(0, s - 1)));

  async function createAccount(e) {
    e.preventDefault();
    const er = {};
    if (!/^\S+@\S+\.\S+$/.test(account.email)) er.email = "Enter a valid email address";
    if (account.password.length < 8) er.password = "Use at least 8 characters";
    setErrors(er);
    if (Object.keys(er).length) return;
    setBusy(true);
    setNote(null);
    try {
      const r = await api.signUp({ email: account.email.trim().toLowerCase(), password: account.password, name: `${a.first_name} ${a.last_name}`.trim() });
      if (r.needsConfirm) {
        setNote({ kind: "amber", text: "Check your email (and your spam folder) and press the link to confirm your account. Open it on this same phone or computer: your answers are saved here, and you'll come straight back to pay." });
        return;
      }
      await saveAnswers();
      setStep(9);
    } catch (err) {
      setNote({ kind: "red", text: err.message });
    } finally {
      setBusy(false);
    }
  }

  // Someone who already has an account and saved answers (for example they confirmed their email
  // on another phone, or pressed "Go to payment" in their area) shouldn't fill everything in again:
  // not paid yet = straight to the payment step for their plan; already paid = their area, so nobody pays twice.
  useEffect(() => {
    if (!loggedIn) return;
    let off = false;
    api.myClient().then((c) => {
      if (off || !c) return;
      if (c.status === "new") { setPlan(c.plan); setStep(9); }
      else go("app");
    }).catch(() => {});
    return () => { off = true; };
  }, [loggedIn]);

  // After confirming email, the person lands back here logged in.
  useEffect(() => {
    if (step === 8 && loggedIn) {
      (async () => {
        try {
          const existing = await api.myClient();
          if (!existing) await saveAnswers();
          setStep(9);
        } catch (err) {
          setNote({ kind: "red", text: err.message });
        }
      })();
    }
  }, [step, loggedIn]);

  const code = savedCode();
  async function pay() {
    const user = session?.user;
    if (p.paymentLink && !api.demo) {
      const url = new URL(p.paymentLink);
      url.searchParams.set("client_reference_id", user.id);
      url.searchParams.set("prefilled_email", user.email);
      if (code) url.searchParams.set("prefilled_promo_code", code); // Stripe applies it if it's valid
      location.href = url.toString();
      return;
    }
    setBusy(true);
    await api.reportPayment("demo-" + Date.now());
    store("shc-q", null);
    setBusy(false);
    go("paid");
  }

  const E = (k) => errors[k];
  const ruler = Math.round(((step + 1) / STEPS.length) * 100);

  return (
    <div style={{ minHeight: "100vh" }}>
      <header className="nav scrolled">
        <div className="wrap nav-in">
          <Brand onClick={() => go("home")} />
          <span className="push" style={{ marginLeft: "auto" }} />
          <span className="small muted hide-sm">Your answers are saved as you go</span>
        </div>
      </header>
      <main className="wrap wizard">
        <aside className="wizard-side">
          {plan ? (
            <div className="row" style={{ gap: 12 }}>
              <Plate plan={plan} size={44} />
              <div>
                <b>{p.name}</b>
                <div className="small muted">£{p.price} {p.period === "once" ? "one payment" : "a month"}</div>
              </div>
            </div>
          ) : (
            <div><b>Pick your plate</b><div className="small muted">Three plans to choose from</div></div>
          )}
          <div className="progress-bar" style={{ marginTop: 18 }} aria-hidden="true"><i style={{ width: ruler + "%" }} /></div>
          <ol>
            {STEPS.map((s, i) => (
              <li key={s} className={cx(i < step && "done", i === step && "now")}>
                <i>{i < step ? "✓" : i + 1}</i>
                {s}
              </li>
            ))}
          </ol>
        </aside>

        <section className="wizard-main" aria-labelledby="step-title">
          <div className="small muted">Step {step + 1} of {STEPS.length}</div>

          {step === 0 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Pick your plan</h1>
              <p className="intro">All three include a training plan and a food plan built for you. The heavier the plate, the more we ask, so the more your plans fit your life. Not sure? Pick the closest one: you can message your coach to change it later.</p>
              <div className="wizard-body">
                {PLANS.map((x) => (
                  <button
                    key={x.id}
                    type="button"
                    onClick={() => { setPlan(x.id); setErrors((e) => ({ ...e, plan: undefined })); }}
                    className="choice plan-pick"
                    aria-pressed={plan === x.id}
                  >
                    <Plate plan={x.id} size={48} />
                    <span className="pp-text">
                      <b className="pp-name">{x.name}</b>
                      <span className="pp-blurb">{x.blurb}</span>
                      <span className="pp-depth">{questionCount(x.id)} questions, about {minutesFor(x.id)} minutes</span>
                    </span>
                    <b className="pp-price">£{x.price}{x.period === "month" ? "/mo" : ""}</b>
                  </button>
                ))}
                {E("plan") && <div className="err-text" role="alert">{E("plan")}</div>}
              </div>
            </>
          )}

          {step === 1 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>About you</h1>
              <p className="intro">The basics, so your calories and training start in the right place.</p>
              <div className="wizard-body">
                <div className="two">
                  <Field label="First name" error={E("first_name")}><input className={cx("input", E("first_name") && "err")} value={a.first_name} onChange={set("first_name")} autoComplete="given-name" /></Field>
                  <Field label="Last name" error={E("last_name")}><input className={cx("input", E("last_name") && "err")} value={a.last_name} onChange={set("last_name")} autoComplete="family-name" /></Field>
                </div>
                <div className="two">
                  <Field label="Age" error={E("age")}><input className={cx("input", E("age") && "err")} type="number" inputMode="numeric" min="0" value={a.age} onChange={set("age")} /></Field>
                  <Field label="Sex" hint="Used for calorie maths." error={E("sex")}><Choices options={["Male", "Female"]} value={a.sex} onChange={set("sex")} label="Sex" /></Field>
                </div>
                <Field label="Height" error={E("height_cm") || E("height_ft")}>
                  <div className="unit">
                    {a.height_unit === "cm" ? (
                      <input className="input" type="number" inputMode="decimal" placeholder="cm" aria-label="Height in cm" value={a.height_cm} onChange={set("height_cm")} />
                    ) : (
                      <div className="two">
                        <input className="input" type="number" inputMode="numeric" placeholder="feet" aria-label="Height, feet" value={a.height_ft} onChange={set("height_ft")} />
                        <input className="input" type="number" inputMode="numeric" placeholder="inches" aria-label="Height, inches" value={a.height_in} onChange={set("height_in")} />
                      </div>
                    )}
                    <Seg options={["cm", "ft"]} value={a.height_unit} onChange={set("height_unit")} />
                  </div>
                </Field>
                <Field label="Weight" error={E("weight_kg") || E("weight_st")}>
                  <div className="unit">
                    {a.weight_unit === "kg" ? (
                      <input className="input" type="number" inputMode="decimal" placeholder="kg" aria-label="Weight in kg" value={a.weight_kg} onChange={set("weight_kg")} />
                    ) : (
                      <div className="two">
                        <input className="input" type="number" inputMode="numeric" placeholder="stone" aria-label="Weight, stone" value={a.weight_st} onChange={set("weight_st")} />
                        <input className="input" type="number" inputMode="numeric" placeholder="pounds" aria-label="Weight, pounds" value={a.weight_lb} onChange={set("weight_lb")} />
                      </div>
                    )}
                    <Seg options={["kg", "st"]} value={a.weight_unit} onChange={set("weight_unit")} />
                  </div>
                </Field>
              </div>
            </>
          )}

          {step === 2 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Your goal</h1>
              <p className="intro">Be honest. The more your coach knows, the better the plan.</p>
              <div className="wizard-body">
                <Field label="Main goal" error={E("goal")}>
                  <Choices options={GOALS} value={a.goal} onChange={set("goal")} label="Main goal" />
                </Field>
                {a.goal === "Cut: lose fat" && (
                  <Field optional label="How fast do you want to lose it?" hint="Faster means more hunger. Very lean people are kept on the slower pace to protect muscle.">
                    <Choices options={["Steady: about 0.5–0.7% of my weight a week", "Faster: up to 1% a week", "Not sure: coach decides"]} value={a.cut_pace} onChange={set("cut_pace")} label="Cut pace" />
                  </Field>
                )}
                {a.goal === "Not sure: my coach decides" && (
                  <p className="small muted">No problem. Your coach picks the best start from your answers and tells you why.</p>
                )}
                {has("target") && (
                  <Field optional label="Anything specific?" hint="E.g. lose 6 kg, bench 100 kg, bigger arms.">
                    <input className="input" value={a.target} onChange={set("target")} />
                  </Field>
                )}
                {has("event") && <div className="two">
                  {has("event") && (
                    <Field optional label="Got a date to aim for?" hint="E.g. holiday on 12 June.">
                      <input className="input" value={a.event} onChange={set("event")} />
                    </Field>
                  )}
                  {has("compete") && (
                    <Field optional label="Want to compete one day?">
                      <Choices options={["No", "Maybe one day", "Yes, I've got a show or meet booked"]} value={a.compete} onChange={set("compete")} label="Compete" />
                    </Field>
                  )}
                </div>}
                <div className="two">
                  <Field optional label="Goal weight, if you have one" hint={a.weight_unit === "st" ? "E.g. 11 st 10 lb." : "E.g. 75 kg."}>
                    <input className="input" value={a.goal_weight} onChange={set("goal_weight")} />
                  </Field>
                  {has("waist") && (
                    <Field optional label="Waist, if you know it" hint="Around your belly button, e.g. 84 cm or 33 in. A tape measure tells you more than the scales.">
                      <input className="input" value={a.waist} onChange={set("waist")} />
                    </Field>
                  )}
                </div>
                <Field optional label="Which sounds most like you now?" hint="Helps set how fast to gain or lose.">
                  <Choices options={["Lean", "In between", "Carrying extra fat", "Not sure"]} value={a.body_now} onChange={set("body_now")} label="Body now" />
                </Field>
                {has("why_now") && (
                  <Field label="Why now?" error={E("why_now")}>
                    <textarea className={cx("textarea", E("why_now") && "err")} value={a.why_now} onChange={set("why_now")} />
                  </Field>
                )}
                {has("holding_back") && (
                  <Field optional label="What's held you back before?">
                    <textarea className="textarea" value={a.holding_back} onChange={set("holding_back")} />
                  </Field>
                )}
                {has("coached_before") && (
                  <Field optional label="Have you had a coach before?">
                    <Choices options={["No", "Yes, it went well", "Yes, it didn't work out"]} value={a.coached_before} onChange={set("coached_before")} label="Coached before" />
                  </Field>
                )}
              </div>
            </>
          )}

          {step === 3 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Your training</h1>
              <p className="intro">So the plan fits your level, your week and your kit.</p>
              <div className="wizard-body">
                <h2 className="q-sub">Your training now</h2>
                <Field label="How long have you been training properly?" error={E("experience")}>
                  <Choices options={["Not yet", "Under 6 months", "6 months – 2 years", "2–5 years", "5+ years"]} value={a.experience} onChange={set("experience")} label="Experience" />
                </Field>
                {has("consistent") && a.experience && a.experience !== "Not yet" && (
                  <Field optional label="Have you trained regularly for the last 3 months?">
                    <Choices options={["Yes", "On and off", "No, I'm coming back after a break"]} value={a.consistent} onChange={set("consistent")} label="Training lately" />
                  </Field>
                )}
                {has("routine") && (
                  <Field optional label="What does your training look like now?" hint="Rough is fine: days, split, favourite lifts.">
                    <textarea className="textarea" value={a.routine} onChange={set("routine")} />
                  </Field>
                )}
                {has("lifts") && (
                  <Field optional label="Best lifts, if you know them" hint="E.g. bench 80 kg × 5, squat 100 kg × 5.">
                    <input className="input" value={a.lifts} onChange={set("lifts")} />
                  </Field>
                )}

                <h2 className="q-sub">When and where</h2>
                <Field label="Days a week you can train" error={E("days")}>
                  <Choices options={["2", "3", "4", "5", "6"]} value={a.days} onChange={set("days")} label="Days a week" />
                </Field>
                <Field optional label="Which days usually work?" hint="Your week gets laid out around these. Leave blank if it changes.">
                  <Choices multi options={["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]} value={a.train_days} onChange={set("train_days")} label="Training days" />
                </Field>
                <Field label="Time per session" error={E("session")}>
                  <Choices options={["30 min", "45 min", "60 min", "75 min", "90 min"]} value={a.session} onChange={set("session")} label="Session length" />
                </Field>
                <Field label="Where do you train?" error={E("where")}>
                  <Choices options={["Commercial gym", "Home gym", "Home with dumbbells", "Bodyweight only"]} value={a.where} onChange={set("where")} label="Where" />
                </Field>
                {a.where === "Commercial gym" && (
                  <Field optional label="Which gym?" hint="E.g. PureGym Oxford Central. Helps match your plan to the machines there. Leave blank if you'd rather not say.">
                    <input className="input" value={a.gym_name} onChange={set("gym_name")} />
                  </Field>
                )}
                {a.where && a.where !== "Commercial gym" && (
                  <>
                    <Field optional label="What kit do you have?">
                      <Choices multi options={["Barbell and plates", "Squat rack", "Bench", "Dumbbells", "Adjustable dumbbells", "Pull-up bar", "Dip bars", "Cables", "Leg press or other machines", "Bands", "Kettlebells"]} value={a.equipment} onChange={set("equipment")} label="Equipment" />
                    </Field>
                    <Field optional label="Heaviest dumbbells or most weight you have" hint="E.g. dumbbells up to 30 kg, 100 kg of plates.">
                      <input className="input" value={a.dumbbell_max} onChange={set("dumbbell_max")} />
                    </Field>
                  </>
                )}

                {has("style_pref") && <h2 className="q-sub">What you like</h2>}
                {has("style_pref") && (
                  <Field optional label="How do you like to train?">
                    <Choices options={["Heavier weights, fewer reps", "Lighter weights, more reps", "A mix", "Not sure: coach decides"]} value={a.style_pref} onChange={set("style_pref")} label="Training style" />
                  </Field>
                )}
                {has("priority") && (
                  <Field optional label="Muscles you most want to grow" hint="Pick up to 2, or leave blank for an all-round plan.">
                    <Choices multi options={["Chest", "Back", "Shoulders", "Arms", "Legs", "Glutes"]} value={a.priority} onChange={(v) => set("priority")(v.slice(-2))} label="Priority muscles" />
                  </Field>
                )}
                {has("likes_ex") && <div className="two">
                  {has("likes_ex") && (
                    <Field optional label="Exercises you love" hint="These stay in your plan where they fit."><input className="input" value={a.likes_ex} onChange={set("likes_ex")} /></Field>
                  )}
                  {has("dislikes_ex") && (
                    <Field optional label="Exercises you won't do or can't do" hint="These stay out."><input className="input" value={a.dislikes_ex} onChange={set("dislikes_ex")} /></Field>
                  )}
                </div>}
                {has("cardio_likes") && (
                  <Field optional label="Cardio you'd happily do" hint="Pick any. Leave blank if none.">
                    <Choices multi options={["Walking", "Running", "Cycling", "Rowing", "Stairs or stepper", "Swimming", "Classes or sport"]} value={a.cardio_likes} onChange={set("cardio_likes")} label="Cardio" />
                  </Field>
                )}
                <Field optional label="Any injuries or pain?" hint="Leave blank if none.">
                  <input className="input" value={a.injuries} onChange={set("injuries")} />
                </Field>
              </div>
            </>
          )}

          {step === 4 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Your day</h1>
              <p className="intro">How active you are outside the gym changes how much you need to eat.</p>
              <div className="wizard-body">
                <Field label="Your job or day" error={E("work")}>
                  <Choices options={["Mostly sitting", "On my feet a lot", "Physical / manual", "Student", "Shift work"]} value={a.work} onChange={set("work")} label="Job" />
                </Field>
                <Field optional label="Steps a day (roughly)">
                  <Choices options={["Under 5,000", "5,000–8,000", "8,000–12,000", "12,000+", "No idea"]} value={a.steps} onChange={set("steps")} label="Steps" />
                </Field>
                {has("other_activity") && (
                  <Field optional label="Other sport or cardio in a normal week" hint="E.g. football twice a week, 3 runs. Leave blank if none.">
                    <input className="input" value={a.other_activity} onChange={set("other_activity")} />
                  </Field>
                )}
                <Field label="Sleep a night" error={E("sleep")}>
                  <Choices options={["Under 6 h", "6–7 h", "7–8 h", "8+ h"]} value={a.sleep} onChange={set("sleep")} label="Sleep" />
                </Field>
                {has("stress") && (
                  <Field optional label="Stress at the moment">
                    <Choices options={["Low", "Medium", "High"]} value={a.stress} onChange={set("stress")} label="Stress" />
                  </Field>
                )}
                {has("train_time") && (
                  <Field optional label="When do you usually train?">
                    <Choices options={["Morning", "Lunchtime", "After work", "Evening", "It changes"]} value={a.train_time} onChange={set("train_time")} label="Training time" />
                  </Field>
                )}
                {has("day_shape") && (
                  <Field optional label="Walk us through a normal weekday" hint="Rough times are fine, e.g. up at 7, work 9 to 5, gym at 6, bed at 11. Your meals get timed around it.">
                    <textarea className="textarea" value={a.day_shape} onChange={set("day_shape")} />
                  </Field>
                )}
              </div>
            </>
          )}

          {step === 5 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Food</h1>
              <p className="intro">{has("shops") ? "Where you're starting from, the food you like, and where you shop, so your shopping list fits your supermarket and your budget." : "Where you're starting from, then the food you like and can make."}</p>
              <div className="wizard-body">
                <h2 className="q-sub">Where you're starting</h2>
                <Field label="Your weight over the last month" error={E("weight_trend")}>
                  <Choices options={["Going down", "About the same", "Going up", "Not sure"]} value={a.weight_trend} onChange={set("weight_trend")} label="Weight trend" />
                </Field>
                {has("dieting") && (
                  <Field label="Are you dieting at the moment?" error={E("dieting")}>
                    <Choices options={["No", "Yes, under 2 months", "Yes, 2–6 months", "Yes, over 6 months"]} value={a.dieting} onChange={set("dieting")} label="Dieting now" />
                  </Field>
                )}
                {has("tracking") && (
                  <Field label="Do you track calories?" error={E("tracking")}>
                    <Choices options={["Never", "I have before", "Yes, right now"]} value={a.tracking} onChange={set("tracking")} label="Tracking" />
                  </Field>
                )}
                {has("tracking") && a.tracking && a.tracking !== "Never" && (
                  <div className="panel stack" style={{ "--gap": "14px" }}>
                    <span className="small muted">Rough numbers are fine. If you know them, your plan can start from what you really eat instead of a guess.</span>
                    <div className="two">
                      <Field optional label="Calories a day right now" error={E("calories_now")}>
                        <input className={cx("input", E("calories_now") && "err")} type="number" inputMode="numeric" placeholder="kcal" value={a.calories_now} onChange={set("calories_now")} />
                      </Field>
                      <Field optional label="Protein a day right now" error={E("protein_now")}>
                        <input className={cx("input", E("protein_now") && "err")} type="number" inputMode="numeric" placeholder="grams" value={a.protein_now} onChange={set("protein_now")} />
                      </Field>
                    </div>
                    <Field optional label="Your maintenance calories, if you know them" hint="Only if you've worked it out from tracking food and weighing yourself." error={E("maintenance_known")}>
                      <input className={cx("input", E("maintenance_known") && "err")} type="number" inputMode="numeric" placeholder="kcal" value={a.maintenance_known} onChange={set("maintenance_known")} />
                    </Field>
                  </div>
                )}
                <Field optional label="What do you have at home?" hint="Bathroom scales are for your morning weigh-ins. Kitchen scales help but aren't a must.">
                  <Choices multi options={["Bathroom scales", "Kitchen scales"]} value={a.scales} onChange={set("scales")} label="Scales" />
                </Field>
                {has("eating_out") && (
                  <Field optional label="Takeaways or eating out in a normal week">
                    <Choices options={["Rarely", "1–2 times", "3–5 times", "Most days"]} value={a.eating_out} onChange={set("eating_out")} label="Eating out" />
                  </Field>
                )}

                <h2 className="q-sub">Your food plan</h2>
                <Field label="How do you want your food?" error={E("food_style")}>
                  <Choices options={["All natural, whole foods only", "Mostly whole foods, plus protein powder", "A mix: shakes and bars are fine", "Not sure: coach decides"]} value={a.food_style} onChange={set("food_style")} label="Food style" />
                </Field>
                <Field optional label="Supplements in your plan?" hint="Any supplement listed goes in its own table, with how much and when, within safe limits.">
                  <Choices options={["None, food only", "Just protein powder", "Open to proven ones, like creatine", "Not sure: coach decides"]} value={a.supps_open} onChange={set("supps_open")} label="Supplements in plan" />
                </Field>
                {has("shops") && (
                  <Field label="Where do you buy your food?" hint="Pick any. Your food plan only uses things these shops sell, with a shopping list for each." error={E("shops")}>
                    <Choices multi options={SHOPS} value={a.shops} onChange={set("shops")} label="Shops" />
                  </Field>
                )}
                {has("shops") && a.shops?.includes("Other") && (
                  <Field optional label="Which other shop?">
                    <input className="input" value={a.shops_other} onChange={set("shops_other")} />
                  </Field>
                )}
                {has("shops") && a.shops?.length > 0 && (
                  <>
                    <Field optional label="What kind of store, mostly?" hint="Small stores carry less, so the plan sticks to what they stock.">
                      <Choices options={["A big supermarket", "A small local one (Express, Local, Metro)", "Online delivery", "A mix"]} value={a.shop_size} onChange={set("shop_size")} label="Store size" />
                    </Field>
                    <Field optional label="Which store or town?" hint="E.g. Tesco Extra, Witney. Helps check what's on the shelves there. Leave blank if you'd rather not say.">
                      <input className="input" value={a.shop_where} onChange={set("shop_where")} />
                    </Field>
                  </>
                )}
                <Field label="How do you eat?" error={E("diet")}>
                  <Choices options={["Anything", "Vegetarian", "Vegan", "Pescatarian", "Halal", "Kosher", "Other"]} value={a.diet} onChange={set("diet")} label="Diet" />
                </Field>
                <Field optional label="Allergies or intolerances" hint="Leave blank if none.">
                  <input className="input" value={a.allergies} onChange={set("allergies")} />
                </Field>
                <div className="two">
                  <Field optional label="Foods you love"><textarea className="textarea" value={a.likes} onChange={set("likes")} /></Field>
                  <Field optional label="Foods you won't eat"><textarea className="textarea" value={a.dislikes} onChange={set("dislikes")} /></Field>
                </div>
                {has("normal_day") && (
                  <Field optional label="What does a normal day of eating look like?" hint="Rough is fine, e.g. cereal, a meal deal, chicken and pasta, crisps in the evening.">
                    <textarea className="textarea" value={a.normal_day} onChange={set("normal_day")} />
                  </Field>
                )}
                <Field label="Meals a day you'd like" error={E("meals")}>
                  <Choices options={["2", "3", "4", "5"]} value={a.meals} onChange={set("meals")} label="Meals" />
                </Field>
                <Field label="Cooking" error={E("cooking")}>
                  <Choices options={["I love cooking", "Basic meals", "As little as possible"]} value={a.cooking} onChange={set("cooking")} label="Cooking" />
                </Field>
                {has("budget") && (
                  <Field optional label="Food budget a week, roughly">
                    <Choices options={["Under £40", "£40–£60", "£60–£90", "£90+", "Not sure"]} value={a.budget} onChange={set("budget")} label="Budget" />
                  </Field>
                )}
                {has("household") && (
                  <>
                    <Field optional label="Who do you shop and cook for?" hint="So the amounts on your shopping list are right.">
                      <Choices options={["Just me", "Me and a partner", "A family", "A shared kitchen (flat or student house)"]} value={a.household} onChange={set("household")} label="Household" />
                    </Field>
                    <Field optional label="How do you like to cook?">
                      <Choices options={["Fresh for each meal", "Batch cook 2–3 times a week", "Quick, grab-and-go food"]} value={a.prep} onChange={set("prep")} label="Cooking style" />
                    </Field>
                    <Field optional label="What's in your kitchen?" hint="Pick any. Your meals only use what you have.">
                      <Choices multi options={["Oven", "Hob", "Microwave", "Air fryer", "Slow cooker", "Blender", "A fridge or microwave at work"]} value={a.kitchen} onChange={set("kitchen")} label="Kitchen" />
                    </Field>
                  </>
                )}
                {has("alcohol") && (
                  <Field optional label="Alcohol in a normal week">
                    <Choices options={["None", "1–5 drinks", "6–14 drinks", "15+"]} value={a.alcohol} onChange={set("alcohol")} label="Alcohol" />
                  </Field>
                )}
                {has("supplements") && (
                  <Field optional label="Supplements you take now" hint="E.g. whey, creatine. Leave blank if none.">
                    <input className="input" value={a.supplements} onChange={set("supplements")} />
                  </Field>
                )}
              </div>
            </>
          )}

          {step === 6 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Health check</h1>
              <p className="intro">Standard questions before starting any training plan. A yes doesn't stop you joining: your coach reads it personally, and may ask you to check with your GP first.</p>
              <div className="wizard-body" style={{ gap: 0 }}>
                {HEALTH.map(([k, q]) => (
                  <div className="yn" key={k}>
                    <div>
                      {q}
                      {E("h_" + k) && <div className="err-text">{E("h_" + k)}</div>}
                    </div>
                    <Choices options={["No", "Yes"]} value={a.health[k]} onChange={(v) => setA((x) => ({ ...x, health: { ...x.health, [k]: v } }))} label={q} />
                  </div>
                ))}
                <div className="yn">
                  <div>
                    Have you ever used steroids or other performance-enhancing drugs (PEDs)?
                    {E("peds") && <div className="err-text">{E("peds")}</div>}
                  </div>
                  <Choices options={["Never", "In the past", "Yes, now"]} value={a.peds} onChange={set("peds")} label="Steroids or other PEDs" />
                </div>
                {(a.peds === "In the past" || a.peds === "Yes, now") && (
                  <div style={{ marginTop: 14 }}>
                    <Field optional label="What, and when?" hint="Kept private between you and your coach.">
                      <input className="input" value={a.peds_details} onChange={set("peds_details")} />
                    </Field>
                  </div>
                )}
                {healthYes && (
                  <div style={{ marginTop: 22 }} className="stack">
                    <Field label="Tell us more" error={E("health_details")} hint="What it is, and anything your doctor has said.">
                      <textarea className={cx("textarea", E("health_details") && "err")} value={a.health_details} onChange={set("health_details")} />
                    </Field>
                    <div className="notice amber">
                      <b>Your coach will look at this before your plan is made.</b> If you answered yes to the eating disorder question, your food plan won't be built around calorie targets, and your coach will talk to you first.
                    </div>
                  </div>
                )}
              </div>
            </>
          )}

          {step === 7 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Before you pay</h1>
              <p className="intro">{minor ? "Because you're under 18, a parent or guardian needs to agree too." : "A couple of quick ticks so we can coach you properly."}</p>
              <div className="wizard-body" style={{ gap: 4 }}>
                {minor && (
                  <div className="panel stack" style={{ marginBottom: 12 }}>
                    <b>Parent or guardian</b>
                    <Field label="Their full name" error={E("guardian_name")}>
                      <input className={cx("input", E("guardian_name") && "err")} autoComplete="off" value={a.guardian_name} onChange={set("guardian_name")} />
                    </Field>
                    <Field label="Their email" hint="Your coach may contact them about your coaching." error={E("guardian_email")}>
                      <input className={cx("input", E("guardian_email") && "err")} type="email" autoComplete="off" value={a.guardian_email} onChange={set("guardian_email")} />
                    </Field>
                    <label className="check">
                      <input type="checkbox" checked={a.guardian_agree} onChange={set("guardian_agree")} />
                      <span>I'm their parent or guardian. I've read the answers, the terms and the health disclaimer, and I agree to them being coached.{E("guardian_agree") && <span className="err-text"> Required</span>}</span>
                    </label>
                  </div>
                )}
                <label className="check">
                  <input type="checkbox" checked={a.agree_terms} onChange={set("agree_terms")} />
                  <span>
                    I agree to the <a href="#terms">terms</a> and I've read the <a href="#health">health disclaimer</a>.
                    {E("agree_terms") && <span className="err-text"> Required</span>}
                  </span>
                </label>
                <label className="check">
                  <input type="checkbox" checked={a.agree_start} onChange={set("agree_start")} />
                  <span>
                    Please start my coaching straight away. I understand that once my plans are in my client area, I can't cancel that payment for a refund{p.checkinDays ? " (I can still cancel future months)" : ""}.
                    {E("agree_start") && <span className="err-text"> Required</span>}
                  </span>
                </label>
                <label className="check">
                  <input type="checkbox" checked={a.agree_data} onChange={set("agree_data")} />
                  <span>
                    I'm happy for Simon Hanus Coaching to keep my answers, health information{minor ? " and logs" : ", logs and progress photos"} to coach me. I can ask for them to be deleted at any time (<a href="#privacy">privacy policy</a>).
                    {E("agree_data") && <span className="err-text"> Required</span>}
                  </span>
                </label>
                {!minor && (
                  <label className="check">
                    <input type="checkbox" checked={a.agree_results} onChange={set("agree_results")} />
                    <span>Optional: my coach can share my progress (without my name or face) as a result on the website.</span>
                  </label>
                )}
                <div className="stack" style={{ "--gap": "18px", marginTop: 18 }}>
                  <Field optional label="Anything else your coach should know?" hint="Holidays coming up, questions, anything at all.">
                    <textarea className="textarea" value={a.anything_else} onChange={set("anything_else")} />
                  </Field>
                  <Field optional label="How did you find us?">
                    <Choices options={["Instagram", "TikTok", "YouTube", "Google", "A friend", "Other"]} value={a.found_us} onChange={set("found_us")} label="Found us" />
                  </Field>
                </div>
              </div>
            </>
          )}

          {step === 8 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Make your account</h1>
              <p className="intro">This is where your plans, logs and check-ins will live.</p>
              <form className="wizard-body" onSubmit={createAccount} noValidate>
                <Field label="Email" error={E("email")}>
                  <input className={cx("input", E("email") && "err")} type="email" autoComplete="email" value={account.email} onChange={(e) => setAccount({ ...account, email: e.target.value })} />
                </Field>
                <Field label="Password" hint="At least 8 characters." error={E("password")}>
                  <input className={cx("input", E("password") && "err")} type="password" autoComplete="new-password" value={account.password} onChange={(e) => setAccount({ ...account, password: e.target.value })} />
                </Field>
                {note && <div className={"notice " + note.kind}>{note.text}</div>}
                <div className="row">
                  <button className="btn" disabled={busy}>{busy ? "Creating…" : "Create account"}</button>
                  <span className="small muted">Already have one? <button type="button" className="link" onClick={() => go("login")}>Log in</button></span>
                </div>
              </form>
            </>
          )}

          {step === 9 && (
            <>
              <h1 id="step-title" style={{ marginTop: 8 }}>Pay and you're in</h1>
              <p className="intro">Payments are taken securely by Stripe. Your plans will be in your client area within 48 hours.</p>
              <div className="wizard-body">
                <div className="panel summary-row">
                  <Plate plan={plan} size={52} />
                  <div>
                    <b style={{ fontSize: "1.15rem" }}>{p.name}</b>
                    <div className="small muted">{p.checkinDays ? `Check-in every ${p.checkinDays === 7 ? "week" : "2 weeks"}. Cancel any time.` : "One payment. Yours to keep."}</div>
                  </div>
                  <b style={{ fontSize: "1.5rem" }}>£{p.price}{p.period === "month" ? "/mo" : ""}</b>
                </div>
                {healthYes && <div className="notice amber">You told us about something in the health check. Your coach will read it before building your plan.</div>}
                {(api.demo || !p.paymentLink) && (
                  <div className="notice">
                    <b>Test mode.</b> Real payments aren't switched on yet, so this button pretends you've paid.
                  </div>
                )}
                {code ? (
                  <div className="notice">Your code <b>{code}</b> goes onto the payment page, which shows the price after the discount.</div>
                ) : (
                  <p className="small muted">Got a discount code? Add it on the payment page.</p>
                )}
                {note && <div className={"notice " + note.kind}>{note.text}</div>}
                <button className="btn block" onClick={pay} disabled={busy}>
                  {code ? "Go to payment" : p.period === "month" ? `Pay £${p.price} and start` : `Pay £${p.price}`}
                </button>
              </div>
            </>
          )}

          {step < 8 && (
            <div className="wizard-foot">
              {step > 0 ? <button className="textbtn" onClick={back}>Back</button> : <button className="textbtn" onClick={() => go("home")}>Cancel</button>}
              <button className="btn" onClick={next} disabled={busy}>
                {step === 7 ? (loggedIn ? "Save and continue to payment" : "Continue") : "Continue"}
              </button>
            </div>
          )}
          {step >= 8 && (
            <div className="wizard-foot">
              <button className="textbtn" onClick={back}>Back</button>
              <span />
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export function Paid({ session }) {
  useEffect(() => {
    const sid = new URLSearchParams(location.search).get("session_id");
    if (sid && session) api.reportPayment(sid).catch(() => {});
    store("shc-q", null);
    forgetCode();
  }, [session]);
  return (
    <main className="wrap auth" style={{ maxWidth: 620 }}>
      <Brand onClick={() => go("home")} />
      <div className="stack" style={{ marginTop: 40, "--gap": "18px" }}>
        <h1 style={{ fontSize: "clamp(2.2rem, 5vw, 3.4rem)" }}>You're in.</h1>
        <p className="lead">Thanks for paying. Your coach is now reading your answers and building your training and food plans.</p>
        <div className="notice green">
          <b>What happens next:</b> your plans appear in your client area within 48 hours. Until then, have a look around and add your first weigh-in.
        </div>
        <div className="row">
          <button className="btn" onClick={() => go("app")}>Go to my area</button>
        </div>
      </div>
    </main>
  );
}
