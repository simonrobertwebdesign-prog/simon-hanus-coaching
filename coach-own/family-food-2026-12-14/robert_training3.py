"""Robert's training plan v3, 14 Dec 2026 evening.
Simon (19:40): "the training plan does not make sense to tarin arms after each over use the info from TNF and what we have to redo this training arms 3 times legs 1.5 back 2 chest 1.5 shoulders 2 this gives a good amount of frequency as he wants to improve a lot of body parts but just not chest so we can slightly lower it but add on more on to arms as that is a focus point for him and back and shoulders just more concentration on them and legs are difficult to do 2 times so 1.5 gives more room foe recovery but allows more sets and so more growth but just because we add this more frequency does not mean necessarily mean more total sets that 16 to 22 range 22 is pushing it use TNF he knows more then me on this"
Read as: 16-22 sets per session (aim under 22). TNF: 2-10 direct sets per muscle a week near failure is enough; 12+ mostly adds fatigue; "Volume follows frequency".
'Short head of triceps' read as the lateral and medial heads."""
import json

def ex(name, sets, reps, rest, notes=None):
    e = {"name": name, "sets": sets, "reps": reps, "rest": rest}
    if notes: e["notes"] = notes
    return e

BIG = "2-3 min"; MID = "2 min"; SMALL = "1-2 min"
LAT = "Cable or dumbbells. Last set to failure, then a few half reps at the bottom"
PUSHDOWN = "Bar or V-bar, elbows pinned to your sides: this works the outer (short) heads most. Last set to failure"
days = [
    {"name": "Monday: Back, shoulders and chest", "focus": "Back and shoulders first, then chest", "exercises": [
        ex("Lat pulldown", 3, "8-12", MID, "Pull your elbows down to your sides"),
        ex("Chest-supported row", 3, "8-12", MID),
        ex("Lateral raise", 4, "12-20", SMALL, LAT),
        ex("Rear delt fly", 2, "12-15", SMALL, "Last set to failure"),
        ex("Incline dumbbell press", 3, "8-10", BIG, "1 to 2 reps left, never to failure"),
        ex("Cable fly", 2, "12-15", SMALL, "Slow stretch at the bottom"),
    ]},
    {"name": "Tuesday: Arms and half legs", "focus": "Biceps and triceps first, then a short leg session", "exercises": [
        ex("EZ-bar curl", 3, "8-12", SMALL, "Last set to failure"),
        ex("Triceps pushdown", 3, "10-15", SMALL, PUSHDOWN),
        ex("Leg press", 3, "10-15", BIG, "1 to 2 reps left"),
        ex("Seated leg curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Standing calf raise", 3, "10-15", SMALL, "Pause 1 second at the bottom"),
        ex("Cable crunch", 3, "10-15", SMALL),
    ]},
    {"name": "Thursday: Back and arms", "focus": "Back, then biceps and triceps", "exercises": [
        ex("Pull-up", 3, "6-10", BIG, "Use the assisted pull-up machine if you can't get 6"),
        ex("Seated cable row", 3, "8-12", MID),
        ex("Straight-arm cable pulldown", 2, "12-15", SMALL),
        ex("Incline dumbbell curl", 4, "10-12", SMALL, "Let your arms hang behind you so the biceps stretch. Last set to failure"),
        ex("Overhead cable triceps extension", 4, "10-12", SMALL, "Stretches the triceps; grows the outer heads too. Last set to failure"),
    ]},
    {"name": "Friday: Shoulders and chest", "focus": "Shoulders first, then a little chest", "exercises": [
        ex("Seated dumbbell press", 3, "8-10", BIG, "1 to 2 reps left"),
        ex("Lateral raise", 4, "12-20", SMALL, LAT),
        ex("Rear delt fly", 3, "12-15", SMALL, "Last set to failure"),
        ex("Face pull", 2, "12-15", SMALL),
        ex("Machine chest press", 2, "8-12", MID),
        ex("Plank", 2, "30-60 sec hold", SMALL),
    ]},
    {"name": "Saturday: Big leg day and arms", "focus": "Legs first, then biceps and triceps", "exercises": [
        ex("Hack squat", 3, "6-10", BIG, "1 to 3 reps left, never to failure. Rest until you're ready (3 to 4 minutes is fine)"),
        ex("Romanian deadlift", 3, "8-10", BIG, "1 to 3 reps left, never to failure"),
        ex("Leg extension", 2, "12-15", SMALL, "Last set to failure"),
        ex("Lying leg curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Seated calf raise", 2, "12-15", SMALL, "Pause 1 second at the bottom"),
        ex("Dumbbell curl", 3, "10-12", SMALL, "Last set to failure"),
        ex("Triceps pushdown", 3, "12-15", SMALL, "One arm at a time, palm up. Outer heads. Last set to failure"),
    ]},
]
content = {
    "title": "Arms, back and shoulders first: 5 days",
    "summary": "Five gym days built round your week (Mon, Tue, Thu, Fri, Sat). Arms 3 times a week with a rest day between, back and shoulders twice, chest one and a half times, and legs one and a half: a big leg day on Saturday and a short one on Tuesday. 16 to 19 hard sets a session, every set close to failure, so the work is focused, not long. Joint-friendly picks: machines, cables and dumbbells, with the heavy lifts kept a few reps short of failure.",
    "schedule": "Mon back, shoulders and chest. Tue arms and half legs. Thu back and arms. Fri shoulders and chest. Sat big leg day and arms. Wed and Sun off.",
    "effort": "Every working set 0 to 2 reps from failure: these are hard sets, not long ones. Last set of machine, cable and small-muscle exercises to failure. Hack squat, Romanian deadlift and the presses: 1 to 3 reps left, never to failure. Don't grind out ugly extra reps.",
    "progression": "When you hit the top of the rep range on all sets, add the smallest weight jump next time. Same set-up and range of motion every time, so the numbers mean something.",
    "days": days,
    "notes": [
        "Weights are in kg.",
        "Warm up with 1 or 2 lighter sets on the first exercise of each muscle before your working sets. Warm-ups don't count as sets.",
        "Rest until you're ready: about 2 to 3 minutes on big lifts (3 to 4 after hack squats is fine), 1 to 2 minutes on the rest. Not under about a minute.",
        "Take an easier week only when you need it: lifts down 2 sessions in a row, joints aching, or sleep falling apart. Half the sets, 3 to 4 reps left.",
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
vol, direct, freq, per_day, arm_days = {}, {}, {}, [], []
for d in days:
    day = {}
    for e in d["exercises"]:
        for m, w in MUSCLE[e["name"]].items():
            day[m] = day.get(m, 0) + w * e["sets"]
            if w == 1: direct[m] = direct.get(m, 0) + e["sets"]
    if any(MUSCLE[e["name"]].get("biceps") == 1 or MUSCLE[e["name"]].get("triceps") == 1 for e in d["exercises"]): arm_days.append(d["name"].split(":")[0])
    for m, v in day.items():
        vol[m] = vol.get(m, 0) + v
        if v >= 3: freq[m] = freq.get(m, 0) + 1
    per_day.append((d["name"].split(":")[0], sum(e["sets"] for e in d["exercises"]), max(day.items(), key=lambda kv: kv[1])))
    assert max(day.values()) <= 8, (d["name"], day)
total = [t for _, t, _ in per_day]
assert all(16 <= t <= 20 for t in total), total
assert arm_days == ["Tuesday", "Thursday", "Saturday"], arm_days
f = lambda m: f"{vol[m]:g}"
d = lambda m: f"{direct.get(m, 0):g}"
why = [
    {"point": "Arms 3 times, back 2, shoulders 2, chest 1.5, legs 1.5", "why": "Simon (14 Dec, 19:40): \"the training plan does not make sense to tarin arms after each over ... arms 3 times legs 1.5 back 2 chest 1.5 shoulders 2 ... just not chest so we can slightly lower it but add on more on to arms as that is a focus point for him and back and shoulders just more concentration on them\".",
     "effect": "Arms Tue, Thu and Sat, always with a day between. Back Mon and Thu. Shoulders Mon and Fri. Chest Mon, plus 2 sets Fri. Legs: big day Sat, half day Tue."},
    {"point": "16 to 19 sets a session", "why": "Simon: \"just because we add this more frequency does not mean necessarily mean more total sets that 16 to 22 range 22 is pushing it use TNF\". TNF: \"Volume follows frequency\"; 2-10 direct sets per muscle a week near failure is enough, 12+ mostly adds fatigue.",
     "effect": f"Sessions: {', '.join(str(t) for t in total)} sets. Fits his 90 minutes with full rests (TNF: rest until ready)."},
    {"point": "Direct sets a week (TNF counts direct sets only)", "why": "Focus muscles at the top of TNF's 2-10; back counts as two areas (lats and upper back), so it has a little more.",
     "effect": f"Biceps {d('biceps')}, triceps {d('triceps')}, side delts {d('side delts')}, rear delts {d('rear delts')} (with face pulls), back {d('back')} (lats 8, upper back 6), chest {d('chest')}, quads {d('quads')}, hamstrings {d('hamstrings')}, calves {d('calves')}, abs {d('abs')}."},
    {"point": "With helper sets at half (Coaching Rules)", "why": "Coaching Rules count helper sets as half; advanced 12-20, priority muscles up to about 20-25.",
     "effect": f"Back {f('back')}, biceps {f('biceps')}, triceps {f('triceps')}, side delts {f('side delts')}, rear delts {f('rear delts')}, chest {f('chest')}. Most for one muscle in one session: {max(v for _, _, (m, v) in per_day):g} (cap 6-8)."},
    {"point": "Short head of triceps", "why": "The two outer (short) heads only cross the elbow; pushdowns with elbows pinned work them hardest. Maeo 2023: overhead extensions grew them too, so Thursday is overhead.",
     "effect": "Pushdowns Tue and Sat (6 sets), overhead extension Thu (4 sets)."},
    {"point": "Legs 1.5 times", "why": "Simon: \"legs are difficult to do 2 times so 1.5 gives more room foe recovery but allows more sets\". Tuesday is 3 days after Saturday and 4 before the next one.",
     "effect": "Saturday 13 leg sets (hack squat, Romanian deadlift, leg extension, lying leg curl, calves), then arms. Tuesday 9 (leg press, seated leg curl, calves) after arms."},
    {"point": "Focus muscles first", "why": "TNF: the first sets of a session matter most.", "effect": "Back and shoulders open Mon, Thu and Fri; arms open Tue. Saturday starts with the heavy leg lifts, for safety, then arms."},
    {"point": "Joint-friendly choices", "why": "He's 47 (Claude's choice, not a set rule): hack squat and leg press, not back squat; mostly machines, cables and dumbbells (TNF likes stable machines); heavy lifts 1-3 reps from failure.", "effect": "Same muscle work with less strain on knees, back, elbows and shoulders."},
    {"point": "Steroid answer: Yes, now", "why": "Simon (14 Dec): \"the steroid thing does not matter that much i just want to know when i am coaching someone\".", "effect": "Plan built the normal way. No advice on steroids or PEDs."},
]
json.dump({"content": content, "why": why}, open("robert-training.json", "w"), ensure_ascii=False, indent=1)
print(per_day); print("direct", dict(sorted(direct.items()))); print("fractional", {k: v for k, v in sorted(vol.items())}); print("arm days", arm_days)
