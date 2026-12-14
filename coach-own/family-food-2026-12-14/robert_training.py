"""Robert's training plan, 14 Dec 2026. Built from his answers and the Coaching Rules (section 2).
His answers: 47, male, 5+ years training, commercial gym, Mon/Tue/Thu/Fri/Sat, 90 min, evenings,
priority shoulders and back, no injuries, health check all no, goal lean bulk / maingain."""
import json

def ex(name, sets, reps, rest, notes=None):
    e = {"name": name, "sets": sets, "reps": reps, "rest": rest}
    if notes: e["notes"] = notes
    return e

BIG = "2-3 min"; MID = "2 min"; SMALL = "1-2 min"
days = [
    {"name": "Monday: Upper", "focus": "Shoulders, back, chest, arms", "exercises": [
        ex("Incline dumbbell press", 3, "8-10", BIG, "1 to 2 reps left, never to failure"),
        ex("Lat pulldown", 3, "8-12", MID),
        ex("Seated dumbbell press", 3, "8-10", BIG, "1 to 2 reps left"),
        ex("Chest-supported row", 3, "8-12", MID),
        ex("Lateral raise", 3, "12-15", SMALL, "Last set to failure"),
        ex("Rear delt fly", 2, "12-15", SMALL, "Last set to failure"),
        ex("Cable fly", 2, "12-15", SMALL),
        ex("EZ-bar curl", 2, "8-12", SMALL),
        ex("Triceps pushdown", 2, "10-12", SMALL, "Last set to failure"),
    ]},
    {"name": "Tuesday: Lower", "focus": "Quads, hamstrings, calves, abs, plus side delts", "exercises": [
        ex("Hack squat", 3, "6-10", BIG, "1 to 3 reps left, never to failure"),
        ex("Romanian deadlift", 3, "8-10", BIG, "1 to 3 reps left, never to failure"),
        ex("Leg extension", 3, "10-15", SMALL, "Last set to failure"),
        ex("Seated leg curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Standing calf raise", 3, "10-15", SMALL, "Pause 1 second at the bottom"),
        ex("Lateral raise", 3, "12-15", SMALL, "Extra shoulder sets: one of your 2 priority muscles"),
        ex("Cable crunch", 3, "10-15", SMALL),
    ]},
    {"name": "Thursday: Push", "focus": "Chest, shoulders, triceps", "exercises": [
        ex("Machine chest press", 3, "8-12", MID),
        ex("Seated dumbbell press", 3, "8-10", BIG, "1 to 2 reps left"),
        ex("Incline machine press", 3, "8-12", MID),
        ex("Lateral raise", 4, "12-20", SMALL, "Last set to failure"),
        ex("Cable fly", 2, "12-15", SMALL),
        ex("Overhead cable triceps extension", 3, "10-12", SMALL),
        ex("Triceps pushdown", 2, "12-15", SMALL, "Last set to failure"),
    ]},
    {"name": "Friday: Pull", "focus": "Back, rear delts, biceps", "exercises": [
        ex("Pull-up", 3, "6-10", BIG, "Use the assisted pull-up machine if you can't get 6"),
        ex("Seated cable row", 3, "8-12", MID),
        ex("Straight-arm cable pulldown", 3, "12-15", SMALL),
        ex("Face pull", 3, "12-15", SMALL),
        ex("Rear delt fly", 3, "12-15", SMALL, "Last set to failure"),
        ex("Lateral raise", 3, "12-15", SMALL),
        ex("Incline dumbbell curl", 3, "10-12", SMALL),
    ]},
    {"name": "Saturday: Legs", "focus": "Legs, glutes, abs, plus back", "exercises": [
        ex("Leg press", 3, "10-15", BIG, "1 to 2 reps left"),
        ex("Dumbbell split squat", 2, "8-12 each leg", MID),
        ex("Lying leg curl", 4, "10-12", SMALL, "Last set to failure"),
        ex("Leg extension", 2, "12-15", SMALL, "Last set to failure"),
        ex("Hip thrust", 3, "8-12", MID),
        ex("Chest-supported row", 3, "10-12", MID, "Extra back sets: one of your 2 priority muscles"),
        ex("Seated calf raise", 3, "12-15", SMALL),
        ex("Plank", 2, "30-60 sec hold", SMALL),
    ]},
]
content = {
    "title": "Upper, lower, push, pull, legs: 5 days",
    "summary": "Five gym days built round your week (Mon, Tue, Thu, Fri, Sat), about 90 minutes each. Every muscle twice a week, with extra sets for your shoulders and back. Joint-friendly picks: machines, cables and dumbbells, with the heavy lifts kept a few reps short of failure.",
    "schedule": "Mon upper, Tue lower, Thu push, Fri pull, Sat legs. Wed and Sun off.",
    "effort": "Most sets 0 to 2 reps from failure. Last set of machine, cable and small-muscle exercises to failure. Hack squat, Romanian deadlift and the presses: 1 to 3 reps left, never to failure.",
    "progression": "When you hit the top of the rep range on all sets, add the smallest weight jump next time. Same set-up and range of motion every time, so the numbers mean something.",
    "days": days,
    "notes": [
        "Weights are in kg.",
        "Warm up with 1 or 2 lighter sets on the first exercise of each day before your working sets.",
        "Rest: big lifts 2 to 3 minutes, others 1 to 2 minutes.",
        "Every 6 to 8 weeks, or if your lifts go down 2 sessions in a row, take an easier week: half the sets, 3 to 4 reps left.",
        "Lower each rep slowly (2 to 3 seconds) and use the full range, especially at the stretch.",
        "Any pain: swap the exercise and tell your coach. Don't push through it.",
    ],
}
# weekly hard sets per muscle (helpers count half), to check against the Coaching Rules
MUSCLE = {
    "Incline dumbbell press": {"chest": 1, "front delts": .5, "triceps": .5}, "Machine chest press": {"chest": 1, "triceps": .5},
    "Incline machine press": {"chest": 1, "front delts": .5, "triceps": .5}, "Cable fly": {"chest": 1},
    "Seated dumbbell press": {"front delts": 1, "side delts": .5, "triceps": .5},
    "Lat pulldown": {"back": 1, "biceps": .5}, "Pull-up": {"back": 1, "biceps": .5}, "Chest-supported row": {"back": 1, "rear delts": .5, "biceps": .5},
    "Seated cable row": {"back": 1, "biceps": .5}, "Straight-arm cable pulldown": {"back": 1}, "Face pull": {"rear delts": 1, "back": .5},
    "Lateral raise": {"side delts": 1}, "Rear delt fly": {"rear delts": 1},
    "EZ-bar curl": {"biceps": 1}, "Incline dumbbell curl": {"biceps": 1},
    "Triceps pushdown": {"triceps": 1}, "Overhead cable triceps extension": {"triceps": 1},
    "Hack squat": {"quads": 1, "glutes": .5}, "Leg press": {"quads": 1, "glutes": .5}, "Dumbbell split squat": {"quads": 1, "glutes": .5},
    "Leg extension": {"quads": 1}, "Romanian deadlift": {"hamstrings": 1, "glutes": .5, "back": .5}, "Seated leg curl": {"hamstrings": 1},
    "Lying leg curl": {"hamstrings": 1}, "Hip thrust": {"glutes": 1, "hamstrings": .5},
    "Standing calf raise": {"calves": 1}, "Seated calf raise": {"calves": 1}, "Cable crunch": {"abs": 1}, "Plank": {"abs": 1},
}
vol = {}
for d in days:
    for e in d["exercises"]:
        for m, w in MUSCLE[e["name"]].items():
            vol[m] = vol.get(m, 0) + w * e["sets"]
per_day = [sum(e["sets"] for e in d["exercises"]) for d in days]
shoulders = vol["side delts"] + vol["rear delts"] + vol["front delts"]
why = [
    {"point": "5 days: upper, lower, push, pull, legs", "why": "He trains Mon, Tue, Thu, Fri and Sat. Coaching Rules: 5 days → upper/lower plus push/pull/legs; every muscle at least twice a week.", "effect": "Every muscle gets hit twice a week round his days, with Wed and Sun off."},
    {"point": f"{min(per_day)}-{max(per_day)} sets a session", "why": "90-minute sessions fit about 22-24 sets (Coaching Rules, about 3 minutes a set with rest). 5+ years training = advanced: 12-20 sets per muscle a week.", "effect": "Chest " + f"{vol['chest']:g}, quads {vol['quads']:g}, hamstrings {vol['hamstrings']:g}, biceps {vol['biceps']:g}, triceps {vol['triceps']:g} sets a week (helpers count half)."},
    {"point": "Extra for shoulders and back", "why": "His 2 priority muscles. Coaching Rules: priority muscles up to about 20-25 sets a week; no more than 6-8 hard sets for one muscle in a session.", "effect": f"Back {vol['back']:g} sets a week, side delts {vol['side delts']:g}, rear delts {vol['rear delts']:g} (front delts {vol['front delts']:g}, mostly from presses). Extra lateral raises on lower day and rows on legs day."},
    {"point": "Joint-friendly choices", "why": "He's 47 (Claude's choice, not a set rule): hack squat and leg press instead of back squat, mostly machines, cables and dumbbells, heavy lifts 1-3 reps from failure.", "effect": "Same muscle work with less strain on knees, back and shoulders."},
    {"point": "Effort, progression and easier weeks", "why": "Coaching Rules: 0-2 reps left, last set of machines and small muscles to failure, double progression; high volume → a planned easier week every 6-8 weeks.", "effect": "He adds weight when he hits the top of the range on all sets."},
    {"point": "Steroid answer: Yes, now", "why": "Simon (14 Dec): \"the steroid thing does not matter that much i just want to know when i am coaching someone\".", "effect": "Plan built the normal way. No advice on steroids or PEDs."},
]
json.dump({"content": content, "why": why}, open("robert-training.json", "w"), ensure_ascii=False, indent=1)
print(per_day, {k: v for k, v in sorted(vol.items())})
