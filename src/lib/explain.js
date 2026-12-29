// One simple line per exercise, meal and supplement, shown to clients under each item. No sources and no coach notes.
// Exercises are matched by library slug, then by words in the name, so new names still get a line.
import { findExercise } from "./exercises";

const BY_SLUG = {
  "back-squat": "Builds your thighs and glutes, and lets you lift heavy.",
  "goblet-squat": "Builds your thighs and glutes, and the weight in front helps you stay upright.",
  "hack-squat": "Builds the front of your thighs, with the machine keeping you steady.",
  "leg-press": "Works your thighs and glutes hard without tiring your back.",
  "leg-extension": "Works just the front of your thighs, so nothing else gives up first.",
  "lying-leg-curl": "Builds the back of your thighs.",
  "seated-leg-curl": "Builds the back of your thighs while they're stretched.",
  "walking-lunge": "Builds your thighs and glutes one leg at a time.",
  "dumbbell-split-squat": "Builds your thighs and glutes one leg at a time, so both sides keep up.",
  "romanian-deadlift": "Builds the back of your thighs and your glutes with a big stretch.",
  "trap-bar-deadlift": "Builds your legs and back together with a comfortable grip.",
  "hip-thrust": "Builds your glutes directly.",
  "standing-calf-raise": "Builds your calves with your legs straight, where they work hardest.",
  "seated-calf-raise": "Builds the lower part of your calves.",
  "bench-press": "Builds your chest, shoulders and triceps together.",
  "dumbbell-bench-press": "Builds your chest, with each arm doing its own share.",
  "incline-dumbbell-press": "Builds your upper chest.",
  "incline-machine-press": "Builds your upper chest, with the machine keeping you steady.",
  "machine-chest-press": "Builds your whole chest, with the machine keeping you steady.",
  "cable-fly": "Works just your chest, with a good stretch.",
  "lat-pulldown": "Builds the wide muscles of your back.",
  "pull-up": "Builds your back and biceps using your own weight.",
  "seated-cable-row": "Builds the wide and middle parts of your back.",
  "chest-supported-row": "Builds your upper back, with the pad taking the strain off your lower back.",
  "straight-arm-pulldown": "Works the wide muscles of your back without tiring your arms.",
  "face-pull": "Builds the back of your shoulders and your upper back.",
  "overhead-press": "Builds your shoulders and triceps.",
  "seated-dumbbell-press": "Builds your shoulders and triceps while your back is supported.",
  "lateral-raise": "Builds the side of your shoulders, which makes you look wider.",
  "rear-delt-fly": "Builds the back of your shoulders, which presses miss.",
  "dumbbell-curl": "Builds your biceps.",
  "ez-bar-curl": "Builds your biceps with a grip that's easy on your wrists.",
  "incline-dumbbell-curl": "Builds your biceps with your arms behind you, for a bigger stretch.",
  "triceps-pushdown": "Builds the back of your arms.",
  "overhead-cable-triceps-extension": "Builds the long part of your triceps with a big stretch.",
  "cable-crunch": "Builds your abs, with weight you can add to over time.",
  "plank": "Trains your middle to stay tight and hold you steady.",
};

// Checked in order: put the narrower words first.
const BY_WORD = [
  [/jd?m press/i, "Builds the outer part of your triceps, which gives your arms size."],
  [/adductor/i, "Builds your inner thighs."],
  [/abductor/i, "Builds the side of your glutes."],
  [/\babs?\b|crunch|leg raise|sit.?up/i, "Builds your abs."],
  [/single.?leg calf/i, "Builds your calves one leg at a time, so both sides keep up."],
  [/calf|calves/i, "Builds your calves."],
  [/upright row/i, "Builds the side of your shoulders and your upper back."],
  [/rear delt|back shoulder|back lateral|reverse (fly|pec)/i, "Builds the back of your shoulders, which presses miss."],
  [/single.?arm.*lateral/i, "Builds the side of your shoulders one arm at a time, so both sides keep up."],
  [/lateral|side raise/i, "Builds the side of your shoulders, which makes you look wider."],
  [/shoulder press|overhead press/i, "Builds your shoulders and triceps."],
  [/hamstring|leg curl/i, "Builds the back of your thighs."],
  [/romanian|\brdl\b|stiff.?leg/i, "Builds the back of your thighs and your glutes with a big stretch."],
  [/deadlift/i, "Builds your legs and back together."],
  [/hammer curl/i, "Builds your biceps and forearms."],
  [/curl/i, "Builds your biceps."],
  [/tricep|push.?down|skull/i, "Builds the back of your arms."],
  [/dips?\b/i, "Builds your chest and triceps using your own weight."],
  [/push.?up|press.?up/i, "Builds your chest, shoulders and triceps using your own weight."],
  [/incline/i, "Builds your upper chest."],
  [/fl(y|ies|yes)\b|pec/i, "Works just your chest, with a good stretch."],
  [/pullover/i, "Works the wide muscles of your back without tiring your arms."],
  [/pull.?down|pull.?up|chin/i, "Builds the wide muscles of your back."],
  [/row/i, "Builds your back."],
  [/chest|bench|flat press/i, "Builds your chest, shoulders and triceps together."],
  [/squat|lunge|leg press|step.?up/i, "Builds your thighs and glutes."],
  [/leg extension|quad/i, "Works just the front of your thighs."],
  [/glute|hip/i, "Builds your glutes."],
];

export function whyExercise(name) {
  const ex = findExercise(name);
  return (ex && BY_SLUG[ex.slug]) || BY_WORD.find(([re]) => re.test(String(name || "")))?.[1] || null;
}

const MEALS = [
  [/before (training|the gym)|pre.?workout/i, "Gives you energy for a hard session."],
  [/after (training|the gym)|post.?workout/i, "Helps you recover from training."],
  [/breakfast/i, "Starts your day with protein and energy."],
  [/lunch/i, "Protein to build muscle, and energy for the rest of the day."],
  [/dinner|\btea\b/i, "A big part of your day's protein, with carbs to refuel."],
  [/evening|supper|before bed/i, "Tops up your food before bed."],
  [/snack/i, "Helps you hit your numbers between meals."],
];
export const whyMeal = (m) => MEALS.find(([re]) => re.test(`${m?.name || ""} ${m?.group || ""}`))?.[1] || "Helps you hit your numbers for the day.";

const SUPPS = [
  [/creatine/i, "Helps you get stronger and build muscle."],
  [/multi/i, "Covers small gaps in your vitamins."],
  [/vitamin d/i, "Keeps your bones and muscles healthy."],
  [/vitamin b|b complex|b12/i, "Helps your body turn food into energy."],
  [/vitamin c/i, "Supports your immune system."],
  [/omega|fish oil/i, "Healthy fats your body can't make itself."],
  [/magnesium/i, "Helps your muscles work normally and helps with tiredness."],
  [/zinc/i, "Supports your immune system."],
  [/caffeine|pre.?workout/i, "Gives you more energy for training."],
  [/protein|whey|casein/i, "An easy way to hit your protein."],
];
export const whySupplement = (s) => SUPPS.find(([re]) => re.test(String(s?.name || "")))?.[1] || null;

// Clients never see where a rule came from: "(TNF)", "TNF's", "the Coaching Rules" and so on are taken out of plan text.
export function plain(text) {
  return String(text ?? "")
    .replace(/\s*\((?:[^()]*\b(?:TNF|Coaching Rules)\b[^()]*)\)/g, "")
    .replace(/,?\s*(?:all|from|follow(?:s|ing)?|as per|per)\s+(?:the\s+)?(?:TNF|Coaching Rules)(?:'s)?\b/gi, "")
    .replace(/,?\s*(?:TNF|(?:the )?Coaching Rules)(?:'s)?(?:\s+range)?\b/g, "")
    .replace(/\s+([.,;:])/g, "$1").replace(/\s{2,}/g, " ").trim();
}

// Safety lines (pain, medicines, allergies, daily limits, safety stops) always stay in plain view. The rest can fold away.
const SAFETY = /\b(pain|hurts?|aches?|aching|safety|back would round|GP|pharmacist|medicines?|blood thinners|allerg\w*|gluten|dairy|coeliac|limit|at the top of|top of the UK|or less a day|a day or less|safe dose|stays under|don't eat less|steaming hot|on top)\b/i;
const sentences = (t) => plain(t).split(/(?<=[.!?])\s+(?=[A-Z0-9])/).filter(Boolean);
export function splitSafety(text) {
  const all = sentences(text);
  return { safety: all.filter((s) => SAFETY.test(s)).join(" "), rest: all.filter((s) => !SAFETY.test(s)).join(" ") };
}
// Whole notes, not single sentences, so each one still makes sense by itself.
export function splitNotes(items) {
  const list = (items || []).filter(Boolean).map(plain).filter(Boolean);
  return { safety: list.filter((s) => SAFETY.test(s)), rest: list.filter((s) => !SAFETY.test(s)) };
}
export const planNotes = (c) => [c.effort && `How hard: ${c.effort}`, c.progression && `Getting stronger: ${c.progression}`, ...(c.notes || [])];
