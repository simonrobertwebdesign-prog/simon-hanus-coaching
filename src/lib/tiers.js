// Three plans, three questionnaires (Simon, 30 Nov 2026: "we have 3 questionnaire each is different
// to each plan ... more info means better plan so people who wont the best plan should go for the one
// that gets all info"). A heavier plate asks more, so the plans can be built around more of your life.
//   1 = One-off: the essentials.
//   2 = Monthly: adds your day, your history and how you eat now.
//   3 = Premium: everything, including where you shop, your budget and your kitchen (for the shopping list).

export const LEVEL = { oneoff: 1, monthly: 2, premium: 3 };

// Every question, by the lowest plan that asks it. Follow-up questions that only appear after an
// answer (cut pace, tracked calories, kit, other shop...) are listed under FOLLOW_UPS instead.
export const Q_LEVEL = {
  // About you
  name: 1, age: 1, sex: 1, height: 1, weight: 1,
  // Your goal
  goal: 1, goal_weight: 1, body_now: 1,
  target: 2, event: 2, compete: 2, waist: 2, why_now: 2, coached_before: 2,
  holding_back: 3,
  // Training
  experience: 1, days: 1, train_days: 1, session: 1, where: 1, injuries: 1,
  consistent: 2, routine: 2, lifts: 2, style_pref: 2, priority: 2, likes_ex: 2, dislikes_ex: 2, cardio_likes: 2,
  // Your day
  work: 1, steps: 1, sleep: 1,
  other_activity: 2, stress: 2,
  train_time: 3, day_shape: 3,
  // Food
  weight_trend: 1, scales: 1, food_style: 1, supps_open: 1, diet: 1, allergies: 1, likes: 1, dislikes: 1, meals: 1, cooking: 1,
  dieting: 2, tracking: 2, normal_day: 2, eating_out: 2, alcohol: 2, supplements: 2,
  shops: 3, budget: 3, household: 3, prep: 3, kitchen: 3,
  // Health (always asked: safety first)
  h_heart: 1, h_chest: 1, h_dizzy: 1, h_bp: 1, h_joints: 1, h_meds: 1, h_pregnant: 1, h_ed: 1, peds: 1,
  // Last step
  anything_else: 1, found_us: 1,
};

// Follow-ups take the level of the question they hang off.
export const FOLLOW_UPS = {
  first_name: "name", last_name: "name", height_unit: "height", height_cm: "height", height_ft: "height", height_in: "height",
  weight_unit: "weight", weight_kg: "weight", weight_st: "weight", weight_lb: "weight",
  cut_pace: "goal", gym_name: "where", equipment: "where", dumbbell_max: "where",
  calories_now: "tracking", protein_now: "tracking", maintenance_known: "tracking",
  shops_other: "shops", shop_size: "shops", shop_where: "shops",
  health: "h_heart", health_details: "h_heart", peds_details: "peds",
};

const levelOf = (k) => Q_LEVEL[k] ?? Q_LEVEL[FOLLOW_UPS[k]] ?? 1;

// Does this plan's questionnaire ask question k?
export const asks = (plan, k) => levelOf(k) <= (LEVEL[plan] || 2);

export const questionCount = (plan) => Object.keys(Q_LEVEL).filter((k) => asks(plan, k)).length;

// Rough time to fill it in (Claude's estimate: about 13 seconds a question, rounded to whole minutes).
export const minutesFor = (plan) => Math.round((questionCount(plan) * 13) / 60);

// Only keep the answers this plan asks for (someone may have switched plan halfway through).
// Account, consent and tracking fields always stay.
const ALWAYS = new Set(["guardian_name", "guardian_email", "guardian_agree", "agree_terms", "agree_start", "agree_data", "agree_results", "came_from"]);
export function forPlan(answers, plan) {
  const out = {};
  for (const [k, v] of Object.entries(answers || {})) {
    if (ALWAYS.has(k) || k.startsWith("_") || !(k in Q_LEVEL || k in FOLLOW_UPS) || asks(plan, k)) out[k] = v;
  }
  return out;
}

// What each questionnaire covers, for the plan cards and the compare table.
export const ASKS = [
  { what: "Your body, goal and health check", level: 1 },
  { what: "Your training days, time and kit", level: 1 },
  { what: "What you eat, won't eat and can cook", level: 1 },
  { what: "Your training history and what you like", level: 2 },
  { what: "Sleep, stress, sport and how you eat now", level: 2 },
  { what: "Your shops, budget, kitchen and weekday", level: 3 },
];
