"""Robert's training plan v6, 14 Dec 2026 evening: v5 with Simon's two gym changes.
Simon (20:52): "i do smith shoulder press, thier is a shoulder press machine but i think it sucks so up to you smith would mean we can train it close together,a lateral raise machine is a yes cant do cable or dumbbell as it hurts him, the rest is fine,"
- Seated dumbbell press -> Smith shoulder press (Cybex Smith), same as Simon's, so they can train it together ("close together" read that way).
- Lateral raise (cable or dumbbells) -> Machine lateral raise: cable and dumbbell laterals hurt dad.
--- v5 notes follow ---
Robert's training plan v5, 14 Dec 2026 evening: v4 moved onto Heroez Gym's machines.
Simon (20:23): "we go to heros gym cartaton look up on Instagram we have a good range of machines what can replace some of the cable stuff or dumbbell stuff look in to it and see what you think and change what you need"
Heroez Gym, Carterton (instagram.com/heroezgym and heroezgym.co.uk/equipment, read 14 Dec 2026). Machines named in their own posts:
Atlantis unilateral lat pulldown (handles work together or one arm at a time), Atlantis vertical chest press, Atlantis converging incline bench press,
Prime hybrid pec fly / rear delt, Cybex Eagle row (chest pad, arms move on their own, diverging path), Cybex leg press, hack squat and squat press,
Prime seated leg curl and prone leg curl, 2 Cybex Smith machines, Hammer Strength H squat, Newtech hip thrust, Life Fitness cable stations.
Only machines named in their own posts are put in the plan. No confirmed lateral raise, preacher curl or shoulder press machine, so those stay as they were.
--- v4 notes follow ---
Robert's training plan v4, 14 Dec 2026 evening.
Simon (20:12): "depends on how you structured it and what you put in terms of exercises so i would make it more tnf like but not fully also look in to if the back training works in the sense of setup and how it is placed use tnf for this awell so we have the whole plan the way tnf would have it keep the frequency just look in to exercises and some sets"
Frequency kept from v3 (Simon 19:40): arms 3, back 2, shoulders 2, chest 1.5, legs 1.5; sessions 16-22 sets (22 pushing it).
TNF sources (YouTube transcripts read 14 Dec 2026):
- "How to Build a Perfect Back Day" (H5iWiITjSsk): back is all about elbow position; a 90 degree row (wide grip, elbows out) for upper back and traps; lats need the elbow tucked (stop when the elbow reaches the torso, past that the rear delts take over; elbows drift out as you tire); frontal plane pull (pulldown or assisted pull-up) for the lower lats, no need to chase the stretch at the top; if only one lat exercise, the frontal plane pull; pullovers fine but he gets more from the others; straps on everything; 3-4 back exercises a day, about 2 hard sets each, 6-8 sets a back workout (maybe 10); more sets if you leave reps in reserve.
- "Back on the Bro Split??? How to Bring up Lagging Body Parts" (cbCuIgPnc64): start the workout with your priorities; biceps: supination is what matters, a curl you like with the palm turned up (preacher, arm-behind); lateral raise locked in so only the arm moves; pushdown leaning forward, body still.
'Short head of triceps' read as the lateral and medial heads."""
import json

def ex(name, sets, reps, rest, notes=None):
    e = {"name": name, "sets": sets, "reps": reps, "rest": rest}
    if notes: e["notes"] = notes
    return e

BIG = "2-3 min"; MID = "2 min"; SMALL = "1-2 min"
LAT = "On the lateral raise machine: shoulders in line with the pivot, pads just above your elbows, chest against the pad so only your arms move. Last set to failure, then a few half reps at the bottom. If it hurts, stop and tell your coach"
PUSHDOWN = "Bar or V-bar, lean forward a little, elbows pinned to your sides and body still: this works the outer (short) heads most. Last set to failure"
LATPULL = "On the Atlantis pulldown (the one with two separate handles), both arms together. Frontal plane: hands a bit wider than your shoulders, pull your elbows straight down to your sides (lower lats). No need to chase a big stretch at the top. Straps"
ONEARM = "On the Atlantis pulldown, one arm at a time: hold the support handle with your free hand so your body stays still. Pull your elbow straight down to your side (lower lats). Do all reps on your weaker arm first, then match them on the other. Weight is per arm. Straps"
LATROW = "On the Cybex Eagle row, seat up so the handles line up with the bottom of your chest, chest on the pad. For the lats: neutral grip, elbows tucked tight to your sides, stop when your elbows reach your body. Don't let them drift out as you tire. Straps"
ROW90 = "On the Cybex Eagle row, seat down low, chest on the pad, so your elbows travel out at 90 degrees to your body (upper back and traps). Straps"
REARDELT = "On the Prime pec fly / rear delt machine, facing the pad. Last set to failure"
PECFLY = "On the Prime pec fly / rear delt machine, back to the pad. Slow stretch at the back"
days = [
    {"name": "Monday: Back, shoulders and chest", "focus": "Lats first, then upper back, shoulders, then chest", "exercises": [
        ex("Lat pulldown", 3, "8-12", MID, LATPULL),
        ex("Machine row", 2, "8-12", MID, LATROW),
        ex("Chest-supported row", 2, "8-12", MID, ROW90),
        ex("Machine lateral raise", 4, "12-20", SMALL, LAT),
        ex("Rear delt fly", 2, "12-15", SMALL, REARDELT),
        ex("Incline machine press", 3, "8-10", BIG, "On the Atlantis converging incline press. 1 to 2 reps left, never to failure"),
        ex("Machine fly", 2, "12-15", SMALL, PECFLY),
    ]},
    {"name": "Tuesday: Arms and half legs", "focus": "Biceps and triceps first, then a short leg session", "exercises": [
        ex("EZ-bar curl", 3, "8-12", SMALL, "Palms turned up. Last set to failure"),
        ex("Triceps pushdown", 3, "10-15", SMALL, PUSHDOWN),
        ex("Leg press", 3, "10-15", BIG, "On the Cybex leg press. 1 to 2 reps left"),
        ex("Seated leg curl", 3, "10-12", SMALL, "On the Prime seated leg curl. Last set to failure"),
        ex("Standing calf raise", 2, "10-15", SMALL, "Pause 1 second at the bottom"),
        ex("Cable crunch", 2, "10-15", SMALL),
    ]},
    {"name": "Thursday: Back and arms", "focus": "Upper back first, then lats, then biceps and triceps", "exercises": [
        ex("Chest-supported row", 3, "8-12", MID, ROW90),
        ex("One-arm lat pulldown", 3, "8-12", MID, ONEARM),
        ex("Machine row", 2, "8-12", MID, LATROW),
        ex("Incline dumbbell curl", 4, "10-12", SMALL, "Arms hang behind you, palms turned up. Last set to failure"),
        ex("Overhead cable triceps extension", 4, "10-12", SMALL, "Stretches the triceps; grows the outer heads too. Last set to failure"),
    ]},
    {"name": "Friday: Shoulders and chest", "focus": "Shoulders first, then a little chest", "exercises": [
        ex("Smith shoulder press", 3, "8-10", BIG, "On the Cybex Smith machine: bench upright under the bar, safety stops set just below your chin, lower the bar to about chin height. 1 to 2 reps left"),
        ex("Machine lateral raise", 4, "12-20", SMALL, LAT),
        ex("Rear delt fly", 3, "12-15", SMALL, REARDELT),
        ex("Face pull", 2, "12-15", SMALL),
        ex("Machine chest press", 2, "8-12", MID, "On the Atlantis vertical chest press"),
        ex("Plank", 2, "30-60 sec hold", SMALL),
    ]},
    {"name": "Saturday: Arms, then big leg day", "focus": "Biceps and triceps first, then legs", "exercises": [
        ex("Dumbbell curl", 3, "10-12", SMALL, "Turn your palm up hard as you curl. Last set to failure"),
        ex("Triceps pushdown", 3, "12-15", SMALL, PUSHDOWN),
        ex("Hack squat", 3, "6-10", BIG, "On the Cybex hack squat. 1 to 3 reps left, never to failure. Rest until you're ready (3 to 4 minutes is fine)"),
        ex("Romanian deadlift", 3, "8-10", BIG, "1 to 3 reps left, never to failure. Straps"),
        ex("Leg extension", 2, "12-15", SMALL, "Last set to failure"),
        ex("Lying leg curl", 2, "10-12", SMALL, "On the Prime prone leg curl. Last set to failure"),
        ex("Seated calf raise", 2, "12-15", SMALL, "Pause 1 second at the bottom"),
    ]},
]
content = {
    "title": "Arms, back and shoulders first: 5 days",
    "summary": "Five gym days built round your week (Mon, Tue, Thu, Fri, Sat). Arms 3 times a week with a rest day between, back and shoulders twice, chest one and a half times, and legs one and a half: a big leg day on Saturday and a short one on Tuesday. 16 to 18 hard sets a session, every set close to failure, so the work is focused, not long. Built for Heroez Gym: mostly its machines (Atlantis, Cybex, Prime) and the Smith machine, cables for the triceps, dumbbells for some curls, with the heavy lifts kept a few reps short of failure.",
    "schedule": "Mon back, shoulders and chest. Tue arms and half legs. Thu back and arms. Fri shoulders and chest. Sat arms, then big leg day. Wed and Sun off.",
    "effort": "Every working set 0 to 2 reps from failure: these are hard sets, not long ones. Last set of machine, cable and small-muscle exercises to failure. Hack squat, Romanian deadlift and the presses: 1 to 3 reps left, never to failure. Don't grind out ugly extra reps.",
    "progression": "When you hit the top of the rep range on all sets, add the smallest weight jump next time. Same set-up and range of motion every time, so the numbers mean something.",
    "days": days,
    "notes": [
        "Weights are in kg.",
        "Use straps on the rows, pulldowns and Romanian deadlifts, so your grip isn't what stops the set.",
        "The machines named in the notes are the ones at Heroez Gym. Use the same machine every week so your numbers can be compared. If one is busy, do the next exercise and come back to it.",
        "Each back exercise has its own set-up (elbow angle and grip). Keep it the same every time so your numbers can be compared.",
        "Warm up with 1 or 2 lighter sets on the first exercise of each muscle before your working sets. Warm-ups don't count as sets.",
        "Rest until you're ready: about 2 to 3 minutes on big lifts (3 to 4 after hack squats is fine), 1 to 2 minutes on the rest. Not under about a minute.",
        "Take an easier week only when you need it: lifts down 2 sessions in a row, joints aching, or sleep falling apart. Half the sets, 3 to 4 reps left.",
        "Lower each rep slowly (2 to 3 seconds) and use the full range, especially at the stretch.",
        "Any pain (elbows and shoulders especially): swap the exercise and tell your coach. Don't push through it.",
    ],
}
MUSCLE = {
    "Incline dumbbell press": {"chest": 1, "front delts": .5, "triceps": .5}, "Machine chest press": {"chest": 1, "front delts": .5, "triceps": .5},
    "Cable fly": {"chest": 1}, "Machine fly": {"chest": 1}, "Incline machine press": {"chest": 1, "front delts": .5, "triceps": .5},
    "Seated dumbbell press": {"front delts": 1, "side delts": .5, "triceps": .5},
    "Lat pulldown": {"back": 1, "biceps": .5}, "Pull-up": {"back": 1, "biceps": .5}, "Chest-supported row": {"back": 1, "rear delts": .5, "biceps": .5},
    "Seated cable row": {"back": 1, "rear delts": .5, "biceps": .5}, "Machine row": {"back": 1, "rear delts": .5, "biceps": .5}, "One-arm lat pulldown": {"back": 1, "biceps": .5}, "Straight-arm cable pulldown": {"back": 1}, "Face pull": {"rear delts": 1, "back": .5},
    "Lateral raise": {"side delts": 1}, "Machine lateral raise": {"side delts": 1}, "Smith shoulder press": {"front delts": 1, "side delts": .5, "triceps": .5}, "Rear delt fly": {"rear delts": 1},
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
assert max(v for _, _, (m, v) in per_day) <= 8
f = lambda m: f"{vol[m]:g}"
d = lambda m: f"{direct.get(m, 0):g}"
why = [
    {"point": "Back set up the TNF way: by elbow position", "why": "Simon (14 Dec, 20:12): \"look in to if the back training works in the sense of setup and how it is placed use tnf\". TNF (How to Build a Perfect Back Day): back is all about elbow position. Lats: elbows tucked and stop at the body (further back hands it to the rear delts), plus a frontal plane pull for the lower lats. Upper back and traps: a 90 degree row with a wide grip. 3 to 4 back exercises a day, 6 to 8 sets.",
     "effect": "Each back day has a frontal plane pull (Mon pulldown, Thu one-arm pulldown), an elbows-tucked lat row and a 90 degree row. Monday leads with lats, Thursday with upper back. Straight-arm pulldown dropped (TNF gets more from the others). 7 and 8 back sets."},
    {"point": "Same set-up every time for each exercise", "why": "The site tracks progress by exercise name, and TNF: progress only counts with the same form.", "effect": "Both rows are on the Cybex Eagle row: the chest-supported row is always seat low with elbows out at 90 degrees; the machine row is always seat up with elbows tucked. The pulldown is always both arms; the one-arm pulldown is always one arm."},
    {"point": "Kept the frequency", "why": "Simon (19:40): arms 3, back 2, shoulders 2, chest 1.5, legs 1.5; (20:12) \"keep the frequency\".", "effect": "Arms Tue, Thu, Sat (a day between each); back Mon and Thu; shoulders Mon and Fri; chest Mon plus 2 sets Fri; legs Sat big, Tue half."},
    {"point": "Priorities first, every day", "why": "TNF (How to Bring up Lagging Body Parts): start the workout with your priorities; a bigger muscle doesn't have to go first.", "effect": "Saturday now starts with arms, then legs. Back or arms open every other day."},
    {"point": "2 to 4 hard sets per exercise", "why": "TNF does 2 sets taken to failure; more if you leave reps in reserve. Dad leaves 0 to 2 (1 to 3 on heavy lifts), so most get 2 or 3; laterals and Thursday's arms get 4 as focus areas.",
     "effect": f"Sessions: {', '.join(str(t) for t in total)} sets. Direct sets a week: biceps {d('biceps')}, triceps {d('triceps')}, side delts {d('side delts')}, rear delts {d('rear delts')}, back {d('back')} (lats 10, upper back 5), chest {d('chest')}, quads {d('quads')}, hamstrings {d('hamstrings')}, calves {d('calves')}, abs {d('abs')}."},
    {"point": "Biceps: palms turned up", "why": "TNF: supination is what matters for the biceps; pick curls you like, one with the arm behind you is a good extra.", "effect": "EZ-bar curl Tue, incline curl (arm behind) Thu, dumbbell curl turning the palm up Sat."},
    {"point": "Short head of triceps", "why": "Pushdowns with elbows pinned work the two outer (short) heads hardest; TNF: lean forward a little and keep still. Maeo 2023: overhead extensions grew the outer heads too.", "effect": "Pushdowns Tue and Sat, overhead extension Thu."},
    {"point": "Lateral raises on the machine", "why": "Simon (14 Dec, 20:52): \"a lateral raise machine is a yes cant do cable or dumbbell as it hurts him\". TNF: lock your body in so only the arm moves; the machine does that.", "effect": "Machine lateral raise Mon and Fri, 4 sets each. No cable or dumbbell laterals."},
    {"point": "Smith shoulder press", "why": "Simon (14 Dec, 20:52): \"i do smith shoulder press, thier is a shoulder press machine but i think it sucks so up to you smith would mean we can train it close together\". The Smith is stable like a machine (TNF), with safety stops.", "effect": "Smith shoulder press on Friday instead of the seated dumbbell press. Same as Simon's, so they can train it together."},
    {"point": "Joint-friendly choices", "why": "He's 47 (Claude's choice, not a set rule): hack squat and leg press, not back squat; mostly machines (TNF likes stable machines); heavy lifts 1-3 reps from failure.", "effect": "Same muscle work with less strain on knees, back, elbows and shoulders."},
    {"point": "Moved onto Heroez Gym's machines", "why": "Simon (14 Dec, 20:23): \"we go to heros gym cartaton look up on Instagram we have a good range of machines what can replace some of the cable stuff or dumbbell stuff look in to it and see what you think and change what you need\". TNF likes stable machines: the body stays still so the target muscle does the work and sets can go close to failure safely. Only machines named in Heroez's own Instagram posts, or by Simon, are used.",
     "effect": "Pulldown and Thursday's pull-up onto the Atlantis pulldown (both arms Mon, one arm Thu). Both rows onto the Cybex Eagle row (chest pad; seat height sets the elbow angle). Incline dumbbell press to the Atlantis converging incline press; cable fly to the Prime pec fly; rear delt fly on the same Prime machine; chest press on the Atlantis vertical press. Legs named: Cybex leg press and hack squat, Prime leg curls. Kept: cable pushdowns and overhead extensions, dumbbell curls and incline curls (no preacher machine confirmed). 20:52: lateral raises onto the lateral raise machine and the shoulder press onto the Smith (see those points above). Same days, sets and frequency as v4."},
    {"point": "Steroid answer: Yes, now", "why": "Simon (14 Dec): \"the steroid thing does not matter that much i just want to know when i am coaching someone\".", "effect": "Plan built the normal way. No advice on steroids or PEDs."},
]
import re
LIB = json.load(open("/home/claude/simon-hanus-coaching/src/data/exercises.json"))
k = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
NAMES = {k(n) for e in LIB for n in [e["name"], *e["aliases"]]}
missing = [e["name"] for d in days for e in d["exercises"] if k(e["name"]) not in NAMES]
assert missing == ["Cable crunch", "Cable crunch"] or not [m for m in missing if m != "Cable crunch"], missing
json.dump({"content": content, "why": why}, open("robert-training.json", "w"), ensure_ascii=False, indent=1)
print(per_day); print("direct", dict(sorted(direct.items()))); print("fractional", {k: v for k, v in sorted(vol.items())}); print("arm days", arm_days)
