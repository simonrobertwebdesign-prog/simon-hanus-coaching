"""Robert's training plan v2, 14 Dec 2026 evening.
Simon (18:27): "for dads plan can we make it so he more concentration on back shoulders and biceps and short head of triceps this can maybe be with training frequency or more sets on these and less on others also i would like him to have 1 big leg day on Saturday end of week and maybe some a half leg day on another day"
Built from the Coaching Rules (section 2) and the research notes (Volume, Frequency and Splits, Exercise Choice and Stretch).
'Short head of triceps' read as the lateral and medial heads (the heads that only cross the elbow)."""
import json

def ex(name, sets, reps, rest, notes=None):
    e = {"name": name, "sets": sets, "reps": reps, "rest": rest}
    if notes: e["notes"] = notes
    return e

BIG = "2-3 min"; MID = "2 min"; SMALL = "1-2 min"
LAT = "Cable or dumbbells. Last set to failure, then a few half reps at the bottom"
PUSHDOWN = "Bar or V-bar, elbows pinned to your sides: this works the outer (short) heads most. Last set to failure"
days = [
    {"name": "Monday: Back and arms", "focus": "Back, side and rear delts, biceps, triceps, a little chest", "exercises": [
        ex("Lat pulldown", 3, "8-12", MID, "Pull your elbows down to your sides"),
        ex("Chest-supported row", 3, "8-12", MID),
        ex("Lateral raise", 4, "12-20", SMALL, LAT),
        ex("Rear delt fly", 3, "12-15", SMALL, "Last set to failure"),
        ex("Incline dumbbell curl", 3, "10-12", SMALL, "Let your arms hang behind you so the biceps stretch"),
        ex("Triceps pushdown", 4, "10-15", SMALL, PUSHDOWN),
        ex("Incline dumbbell press", 3, "8-10", BIG, "1 to 2 reps left, never to failure"),
    ]},
    {"name": "Tuesday: Shoulders, arms and half legs", "focus": "Shoulders and arms first, then a short leg session", "exercises": [
        ex("Seated dumbbell press", 3, "8-10", BIG, "1 to 2 reps left"),
        ex("Lateral raise", 4, "12-20", SMALL, LAT),
        ex("EZ-bar curl", 4, "8-12", SMALL, "Last set to failure"),
        ex("Overhead cable triceps extension", 3, "10-12", SMALL, "Stretches the triceps. Grows the outer heads too"),
        ex("Leg press", 3, "10-15", BIG, "1 to 2 reps left"),
        ex("Seated leg curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Standing calf raise", 3, "10-15", SMALL, "Pause 1 second at the bottom"),
    ]},
    {"name": "Thursday: Back and shoulders", "focus": "Back, side and rear delts, arms, a little chest", "exercises": [
        ex("Pull-up", 3, "6-10", BIG, "Use the assisted pull-up machine if you can't get 6"),
        ex("Seated cable row", 3, "8-12", MID),
        ex("Lateral raise", 4, "12-20", SMALL, LAT),
        ex("Face pull", 3, "12-15", SMALL),
        ex("Dumbbell curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Triceps pushdown", 4, "10-15", SMALL, PUSHDOWN),
        ex("Machine chest press", 3, "8-12", MID),
    ]},
    {"name": "Friday: Back, shoulders and arms", "focus": "Back, side and rear delts, biceps, triceps, a little chest", "exercises": [
        ex("Chest-supported row", 3, "8-12", MID),
        ex("Straight-arm cable pulldown", 3, "12-15", SMALL),
        ex("Lateral raise", 4, "12-20", SMALL, LAT),
        ex("Rear delt fly", 3, "12-15", SMALL, "Last set to failure"),
        ex("Incline dumbbell curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Triceps pushdown", 3, "12-15", SMALL, "One arm at a time, palm up. Outer heads. Last set to failure"),
        ex("Cable fly", 2, "12-15", SMALL),
    ]},
    {"name": "Saturday: Big leg day", "focus": "Quads, hamstrings, glutes, calves, abs", "exercises": [
        ex("Hack squat", 3, "6-10", BIG, "1 to 3 reps left, never to failure"),
        ex("Romanian deadlift", 3, "8-10", BIG, "1 to 3 reps left, never to failure"),
        ex("Leg extension", 3, "12-15", SMALL, "Last set to failure"),
        ex("Lying leg curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Dumbbell split squat", 2, "8-12 each leg", MID),
        ex("Seated calf raise", 3, "12-15", SMALL, "Pause 1 second at the bottom"),
        ex("Cable crunch", 3, "10-15", SMALL),
        ex("Plank", 2, "30-60 sec hold", SMALL),
    ]},
]
content = {
    "title": "Back, shoulders and arms first: 5 days",
    "summary": "Five gym days built round your week (Mon, Tue, Thu, Fri, Sat), about 90 minutes each. Back, shoulders, biceps and triceps get the most work, 3 to 4 times a week, and always come first in the session. Chest gets just enough to keep it. One big leg day on Saturday and a half leg day on Tuesday. Joint-friendly picks: machines, cables and dumbbells, with the heavy lifts kept a few reps short of failure.",
    "schedule": "Mon back and arms, Tue shoulders, arms and half legs, Thu back and shoulders, Fri back, shoulders and arms, Sat big leg day. Wed and Sun off.",
    "effort": "Most sets 0 to 2 reps from failure. Last set of machine, cable and small-muscle exercises to failure. Hack squat, Romanian deadlift and the presses: 1 to 3 reps left, never to failure.",
    "progression": "When you hit the top of the rep range on all sets, add the smallest weight jump next time. Same set-up and range of motion every time, so the numbers mean something.",
    "days": days,
    "notes": [
        "Weights are in kg.",
        "Warm up with 1 or 2 lighter sets on the first exercise of each day before your working sets.",
        "Rest: big lifts 2 to 3 minutes, others 1 to 2 minutes.",
        "This is a lot of shoulder and arm work. Every 6 to 8 weeks, or if your lifts go down 2 sessions in a row, take an easier week: half the sets, 3 to 4 reps left.",
        "Lower each rep slowly (2 to 3 seconds) and use the full range, especially at the stretch.",
        "Any pain (elbows and shoulders especially): swap the exercise and tell your coach. Don't push through it.",
    ],
}
MUSCLE = {
    "Incline dumbbell press": {"chest": 1, "front delts": .5, "triceps": .5}, "Machine chest press": {"chest": 1, "front delts": .5, "triceps": .5},
    "Cable fly": {"chest": 1},
    "Seated dumbbell press": {"front delts": 1, "side delts": .5, "triceps": .5},
    "Lat pulldown": {"back": 1, "biceps": .5}, "Pull-up": {"back": 1, "biceps": .5}, "Chest-supported row": {"back": 1, "rear delts": .5, "biceps": .5},
    "Seated cable row": {"back": 1, "rear delts": .5, "biceps": .5}, "Straight-arm cable pulldown": {"back": 1}, "Face pull": {"rear delts": 1, "back": .5},
    "Lateral raise": {"side delts": 1}, "Rear delt fly": {"rear delts": 1},
    "EZ-bar curl": {"biceps": 1}, "Incline dumbbell curl": {"biceps": 1}, "Dumbbell curl": {"biceps": 1},
    "Triceps pushdown": {"triceps": 1}, "Overhead cable triceps extension": {"triceps": 1},
    "Hack squat": {"quads": 1, "glutes": .5}, "Leg press": {"quads": 1, "glutes": .5}, "Dumbbell split squat": {"quads": 1, "glutes": .5},
    "Leg extension": {"quads": 1}, "Romanian deadlift": {"hamstrings": 1, "glutes": .5, "back": .5}, "Seated leg curl": {"hamstrings": 1},
    "Lying leg curl": {"hamstrings": 1},
    "Standing calf raise": {"calves": 1}, "Seated calf raise": {"calves": 1}, "Cable crunch": {"abs": 1}, "Plank": {"abs": 1},
}
vol, freq, per_day = {}, {}, []
for d in days:
    day = {}
    for e in d["exercises"]:
        for m, w in MUSCLE[e["name"]].items():
            day[m] = day.get(m, 0) + w * e["sets"]
    for m, v in day.items():
        vol[m] = vol.get(m, 0) + v
        if v >= 3: freq[m] = freq.get(m, 0) + 1
    per_day.append((d["name"].split(":")[0], sum(e["sets"] for e in d["exercises"]), max(day.items(), key=lambda kv: kv[1])))
    assert max(day.values()) <= 8, (d["name"], day)
pushdowns = sum(e["sets"] for d in days for e in d["exercises"] if e["name"] == "Triceps pushdown")
f = lambda m: f"{vol[m]:g}"
why = [
    {"point": "Back, shoulders and arms get the most", "why": "Simon (14 Dec, 18:27): \"more concentration on back shoulders and biceps and short head of triceps this can maybe be with training frequency or more sets on these and less on others\".",
     "effect": f"Sets a week (helper sets count half): back {f('back')}, side delts {f('side delts')}, rear delts {f('rear delts')}, biceps {f('biceps')}, triceps {f('triceps')}. Coaching Rules: priority muscles up to about 20-25."},
    {"point": "Trained 3 to 4 times a week, first in the session", "why": "Coaching Rules: no more than 6-8 hard sets for one muscle in a session, so big weekly numbers need more days. Frequency mostly helps by spreading sets (Schoenfeld 2019, Pelland 2024).",
     "effect": f"Back 3 days, side delts 4, biceps and triceps 4, rear delts 3. Most in one session for one muscle: {max(v for _, _, (m, v) in per_day):g} sets."},
    {"point": "Short head of triceps", "why": "The triceps has a long head and two short ones (lateral and medial) that only cross the elbow. Pushdowns with elbows by your sides work those hardest. Maeo 2023: overhead extensions grew the outer heads too (and more), so one overhead day stays.",
     "effect": f"Pushdowns 3 days ({pushdowns} sets), overhead extension 1 day (3 sets)."},
    {"point": "Less on the rest", "why": "Same request. Coaching Rules: advanced 12-20 a week; studies show about 6 sets a week keeps muscle, so chest and legs drop to keep-and-slowly-grow levels.",
     "effect": f"Chest {f('chest')}, quads {f('quads')}, hamstrings {f('hamstrings')}, calves {f('calves')}, abs {f('abs')}. Glutes {f('glutes')} as helpers on squats, Romanian deadlifts and split squats."},
    {"point": "1 big leg day Saturday, half leg day Tuesday", "why": "Simon: \"1 big leg day on Saturday end of week and maybe some a half leg day on another day\". Tuesday is 3 days after Saturday and 4 days before the next one.",
     "effect": "Saturday 22 sets: hack squat, Romanian deadlift, leg extension, lying leg curl, split squat, calves and abs. Tuesday 9 leg sets (leg press, leg curl, calves) after the upper work. Legs twice a week."},
    {"point": f"{min(s for _, s, _ in per_day)}-{max(s for _, s, _ in per_day)} sets a session", "why": "90-minute sessions fit about 22-24 sets (Coaching Rules).", "effect": "Every day fits his 90 minutes."},
    {"point": "Joint-friendly choices", "why": "He's 47 (Claude's choice, not a set rule): hack squat and leg press, not back squat; mostly machines, cables and dumbbells; heavy lifts 1-3 reps from failure.", "effect": "Same muscle work with less strain on knees, back, elbows and shoulders."},
    {"point": "Steroid answer: Yes, now", "why": "Simon (14 Dec): \"the steroid thing does not matter that much i just want to know when i am coaching someone\".", "effect": "Plan built the normal way. No advice on steroids or PEDs."},
]
json.dump({"content": content, "why": why}, open("robert-training.json", "w"), ensure_ascii=False, indent=1)
print(per_day); print({k: v for k, v in sorted(vol.items())}); print("freq", freq)
