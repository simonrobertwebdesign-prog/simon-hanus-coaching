"""What works in each exercise, for the version 2 pictures (make_anatomy.py).

work / work2 / help: muscles on the moving side-view figure. work = red (main), work2 = darker red (works, less),
help = amber. Side-view names: pec, front_delt, back_delt, triceps, biceps, brachiorad, lat, trap, erector, abs,
oblique, quad, ham, calf, glute.
maps: muscle maps on the card, [(view, (top, bottom) of the 200-tall map to show, {group: role})]. Groups are in
front_map.GROUPS. Two maps sit side by side (front and back), for moves where both sides of the body work.
legend: up to three lines (colour, text, bold).
Captions follow the rep. a = pose a (the start), b = pose b, lift = the hard part, lower = the 2 to 3 seconds back.
A line ending in 2 (lower2) sits above the main caption at the same time.
Checked against the how-to text in src/data/exercises.json and the Coaching Rules (2 to 3 seconds lowering).
"""

UF = (2, 118)      # upper body
LOW = (92, 202)    # hips to feet
CORE = (28, 128)   # chest to thighs
MID = (60, 160)    # lower back to knees
FULL = (0, 204)

W, W2, H = "work", "work2", "help"

LEGS_SQUAT_MAPS = [("front", LOW, {"quads": W, "adductors": H}), ("back", LOW, {"glutes": W, "hamstrings": H})]
LEGS_SQUAT_LEGEND = [(W, "Front of thighs", True), (W, "Glutes", True), (H, "Inner + back thighs", False)]
CHEST_MAPS = [("front", UF, {"chest": W, "front_delt": H, "triceps": H})]
CHEST_LEGEND = [(W, "Chest", True), (H, "Front shoulders", False), (H, "Triceps", False)]
UPPER_CHEST_MAPS = [("front", UF, {"upper_chest": W, "lower_chest": W2, "front_delt": H, "triceps": H})]
UPPER_CHEST_LEGEND = [(W, "Upper chest", True), (H, "Front shoulders", False), (H, "Triceps", False)]
SHOULDER_MAPS = [("front", UF, {"front_delt": W, "side_delt": W2, "triceps": H, "traps": H})]
SHOULDER_LEGEND = [(W, "Front shoulders", True), (W2, "Side shoulders", False), (H, "Triceps, traps", False)]
LAT_MAPS = [("back", UF, {"lats": W, "upper_back": H, "rear_delt": H})]
ROW_MAPS = [("back", UF, {"upper_back": W, "lats": W, "rear_delt": H})]
CURL_MAPS = [("front", UF, {"biceps": W, "forearms": H})]

MUSCLES = {
    # ---------- legs ----------
    "back-squat": {
        "work": ["quad", "glute"], "help": ["ham", "erector"], "maps": LEGS_SQUAT_MAPS, "legend": LEGS_SQUAT_LEGEND,
        "a": "Stand tall, bar on your upper back", "lower": "Sit down for 2 to 3 seconds",
        "lower2": "Knees go the same way as your toes", "b": "As low as your back stays flat",
        "lift": "Drive up through your whole foot",
    },
    "goblet-squat": {
        "work": ["quad", "glute"], "help": ["ham", "abs"], "maps": LEGS_SQUAT_MAPS, "legend": LEGS_SQUAT_LEGEND,
        "a": "Dumbbell held against your chest", "lower": "Sit down for 2 to 3 seconds",
        "lower2": "Chest up, elbows inside your knees", "b": "Sit deep, chest still up",
        "lift": "Stand up through your whole foot",
    },
    "hack-squat": {
        "work": ["quad"], "help": ["glute"],
        "maps": [("front", LOW, {"quads": W, "adductors": H}), ("back", LOW, {"glutes": H})],
        "legend": [(W, "Front of thighs", True), (H, "Glutes, inner thigh", False)],
        "a": "Back flat, shoulders under the pads", "lower": "Lower for 2 to 3 seconds",
        "lower2": "As deep as you can control", "b": "Hips stay on the pad",
        "lift": "Push, stop before your knees lock",
    },
    "leg-press": {
        "work": ["quad", "glute"], "help": [],
        "maps": [("front", LOW, {"quads": W, "adductors": H}), ("back", LOW, {"glutes": W, "hamstrings": H})],
        "legend": [(W, "Front of thighs", True), (W, "Glutes", True), (H, "Inner + back thighs", False)],
        "a": "Back and hips flat on the pad", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Knees come towards your chest", "b": "Stop before your lower back lifts",
        "lift": "Press up, don't lock your knees",
    },
    "leg-extension": {
        "work": ["quad"], "maps": [("front", LOW, {"quads": W})], "legend": [(W, "Front of thighs", True)],
        "a": "Knees in line with the pivot", "lift": "Straighten your legs",
        "b": "Squeeze the front of your thighs", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Hips stay down on the seat",
    },
    "lying-leg-curl": {
        "work": ["ham"], "help": ["calf"], "maps": [("back", LOW, {"hamstrings": W, "calves": H})],
        "legend": [(W, "Back of thighs", True), (H, "Calves", False)],
        "a": "Knees just off the end of the pad", "lift": "Curl your heels towards your bum",
        "b": "Squeeze for a moment", "lower": "Lower for 2 to 3 seconds", "lower2": "Hips pressed into the pad",
    },
    "seated-leg-curl": {
        "work": ["ham"], "help": ["calf"], "maps": [("back", LOW, {"hamstrings": W, "calves": H})],
        "legend": [(W, "Back of thighs", True), (H, "Calves", False)],
        "a": "Knees in line with the pivot", "lift": "Pull your heels down and back",
        "b": "Squeeze for a moment", "lower": "Let them up for 2 to 3 seconds", "lower2": "Top pad snug on your thighs",
    },
    "walking-lunge": {
        "work": ["quad", "glute"], "help": ["ham"], "maps": LEGS_SQUAT_MAPS, "legend": LEGS_SQUAT_LEGEND,
        "a": "Long step, weight on the front foot", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Back knee nearly touches the floor", "b": "Front heel stays down",
        "lift": "Push through your front foot",
    },
    "dumbbell-split-squat": {
        "work": ["quad", "glute"], "help": ["ham"], "maps": LEGS_SQUAT_MAPS, "legend": LEGS_SQUAT_LEGEND,
        "a": "Long stride, back heel up", "lower": "Lower straight down, 2 to 3 seconds",
        "lower2": "Back knee nearly touches the floor", "b": "Front heel stays down",
        "lift": "Push up through your front foot",
    },
    "romanian-deadlift": {
        "work": ["ham", "glute"], "help": ["erector"],
        "maps": [("back", MID, {"hamstrings": W, "glutes": W, "lower_back": H})],
        "legend": [(W, "Back of thighs", True), (W, "Glutes", True), (H, "Lower back", False)],
        "a": "Stand tall, knees slightly bent", "lower": "Hips back for 2 to 3 seconds",
        "lower2": "Bar slides down your legs, back flat", "b": "Stop at a strong stretch",
        "lift": "Squeeze your glutes to stand up",
    },
    "trap-bar-deadlift": {
        "work": ["quad", "glute"], "help": ["ham", "erector"],
        "maps": [("front", FULL, {"quads": W, "adductors": H}), ("back", FULL, {"glutes": W, "hamstrings": H, "lower_back": H})],
        "legend": [(W, "Thighs, glutes", True), (H, "Back of thighs", False), (H, "Lower back", False)],
        "a": "Hips down, chest up, back flat", "lift": "Push the floor away, stand tall",
        "b": "Stand tall, don't lean back", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Hips back, then bend your knees",
    },
    "hip-thrust": {
        "work": ["glute"], "help": ["ham", "quad"], "maps": [("back", LOW, {"glutes": W, "hamstrings": H})],
        "legend": [(W, "Glutes", True), (H, "Back of thighs", False)],
        "a": "Upper back on bench, bar on hips", "lift": "Push through your heels",
        "b": "Flat shoulders to knees, squeeze", "lower": "Lower for 2 to 3 seconds", "lower2": "Chin tucked, ribs down",
    },
    "standing-calf-raise": {
        "work": ["calf"], "maps": [("back", LOW, {"calves": W})], "legend": [(W, "Calves", True)],
        "a": "Heels below the step: stretch", "lift": "Rise up as high as you can",
        "b": "Hold the top for a second", "lower": "Lower for 2 to 3 seconds", "lower2": "Pause in the stretch, no bounce",
    },
    "seated-calf-raise": {
        "work": ["calf"], "maps": [("back", LOW, {"soleus": W, "gastroc": W2})],
        "legend": [(W, "Lower calves", True)],
        "a": "Pad snug just above your knees", "lift": "Push up onto your toes",
        "b": "Hold the top for a second", "lower": "Lower for 2 to 3 seconds", "lower2": "Into a deep stretch, no bounce",
    },
    # ---------- chest ----------
    "bench-press": {
        "work": ["pec"], "help": ["front_delt", "triceps"], "maps": CHEST_MAPS, "legend": CHEST_LEGEND,
        "a": "Bar over your shoulders", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Elbows about 45° from your body", "b": "Touch your lower chest lightly",
        "lift": "Press back up to straight arms",
    },
    "dumbbell-bench-press": {
        "work": ["pec"], "help": ["front_delt", "triceps"], "maps": CHEST_MAPS, "legend": CHEST_LEGEND,
        "a": "Dumbbells over your chest", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Feel the stretch across your chest", "b": "Dumbbells beside your chest",
        "lift": "Press up until your arms are straight",
    },
    "incline-dumbbell-press": {
        "work": ["pec"], "help": ["front_delt", "triceps"], "maps": UPPER_CHEST_MAPS, "legend": UPPER_CHEST_LEGEND,
        "angle": 30,
        "a": "Arms straight over your shoulders", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Feel the stretch across your chest", "b": "Dumbbells beside your upper chest",
        "lift": "Press up and squeeze your chest",
    },
    "incline-machine-press": {
        "work": ["pec"], "help": ["front_delt", "triceps"], "maps": UPPER_CHEST_MAPS, "legend": UPPER_CHEST_LEGEND,
        "a": "Arms nearly straight", "lower": "Let it back for 2 to 3 seconds",
        "lower2": "Shoulder blades pinned to the pad", "b": "Stretch across your chest",
        "lift": "Press up and away",
    },
    "machine-chest-press": {
        "work": ["pec"], "help": ["front_delt", "triceps"], "maps": CHEST_MAPS, "legend": CHEST_LEGEND,
        "a": "Arms nearly straight", "lower": "Let it back for 2 to 3 seconds",
        "lower2": "Back flat on the pad", "b": "Stretch across your chest", "lift": "Press the handles forward",
    },
    "cable-fly": {
        "view": "front", "figure": {"chest": W, "front_delt": H}, "held": "handle", "pulleys": (-54, -6),
        "delt_follow": 0.25,
        "work": [], "legend": [(W, "Chest", True), (H, "Front shoulders", False)],
        "a": "Arms wide, elbows slightly bent", "lift": "Hug down and together",
        "b": "Squeeze your chest", "lower": "Open for 2 to 3 seconds", "lower2": "Same small bend in your elbows",
    },
    # ---------- back ----------
    "lat-pulldown": {
        "work": ["lat"], "help": ["biceps", "trap"], "maps": LAT_MAPS,
        "legend": [(W, "Lats (back)", True), (H, "Upper back", False), (H, "Biceps", False)],
        "a": "Arms straight, feel the stretch", "lift": "Elbows down to your back pockets",
        "b": "Bar to your upper chest", "lower": "Let it rise for 2 to 3 seconds",
    },
    "pull-up": {
        "work": ["lat"], "help": ["biceps", "trap"], "maps": LAT_MAPS,
        "legend": [(W, "Lats (back)", True), (H, "Upper back", False), (H, "Biceps", False)],
        "a": "Full hang, arms straight", "lift": "Pull up, leading with your elbows",
        "b": "Chin over the bar", "lower": "Lower for 2 to 3 seconds",
    },
    "seated-cable-row": {
        "work": ["lat", "trap"], "help": ["biceps", "back_delt"], "maps": ROW_MAPS,
        "legend": [(W, "Middle back, lats", True), (H, "Rear shoulders", False), (H, "Biceps", False)],
        "a": "Arms straight, chest up", "lift": "Pull to your stomach, elbows in",
        "b": "Squeeze your shoulder blades", "lower": "Arms forward for 2 to 3 seconds",
    },
    "chest-supported-row": {
        "work": ["lat", "trap"], "help": ["back_delt", "biceps"], "maps": ROW_MAPS,
        "legend": [(W, "Middle back, lats", True), (H, "Rear shoulders", False), (H, "Biceps", False)],
        "a": "Chest on the pad, arms hanging", "lift": "Pull your elbows back and up",
        "b": "Squeeze your shoulder blades", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Chest stays on the pad",
    },
    "straight-arm-pulldown": {
        "work": ["lat"], "help": ["triceps"], "maps": [("back", UF, {"lats": W, "triceps": H})],
        "legend": [(W, "Lats (back)", True), (H, "Back of the arms", False)],
        "a": "Arms up in front, elbows soft", "lift": "Sweep down to your thighs",
        "b": "Squeeze your back", "lower": "Let it rise for 2 to 3 seconds", "lower2": "The bend in your elbows never changes",
    },
    "face-pull": {
        "work": ["back_delt", "trap"], "maps": [("back", UF, {"rear_delt": W, "upper_back": W, "traps": H})],
        "legend": [(W, "Rear shoulders", True), (W, "Upper back", True)],
        "a": "Arms straight at face height", "lift": "Pull to your face, elbows high",
        "b": "Squeeze your shoulder blades", "lower": "Arms out for 2 to 3 seconds",
    },
    # ---------- shoulders ----------
    "overhead-press": {
        "work": ["front_delt"], "help": ["triceps", "trap", "back_delt"], "maps": SHOULDER_MAPS, "legend": SHOULDER_LEGEND,
        "a": "Bar on your collarbones", "lift": "Press straight up",
        "b": "Arms straight, head through", "lower": "Lower for 2 to 3 seconds",
        "lower2": "Glutes squeezed, no leaning back",
    },
    "seated-dumbbell-press": {
        "work": ["front_delt"], "help": ["triceps", "trap", "back_delt"], "maps": SHOULDER_MAPS, "legend": SHOULDER_LEGEND,
        "a": "Dumbbells at shoulder height", "lift": "Press up to straight arms",
        "b": "Arms straight overhead", "lower": "Lower for 2 to 3 seconds", "lower2": "Back stays against the pad",
    },
    "lateral-raise": {
        "view": "front", "figure": {"side_delt": W, "front_delt": H, "traps": H}, "held": "dumbbell", "delt_follow": 0.3,
        "work": [], "legend": [(W, "Side shoulders", True), (H, "Front shoulders", False), (H, "Upper traps", False)],
        "a": "Dumbbells by your sides", "lift": "Raise out to shoulder height",
        "b": "Lead with your elbows, no shrug", "lower": "Lower for 2 to 3 seconds",
    },
    "rear-delt-fly": {
        "view": "back", "figure": {"rear_delt": W, "upper_back": H}, "held": "handle", "pulleys": (-40, 46), "angle_a": -36,
        "cross": True, "cables_behind": True, "delt_follow": 0.25,
        "work": [], "legend": [(W, "Rear shoulders", True), (H, "Upper back", False)],
        "a": "Arms crossed in front", "lift": "Pull out and back, elbows soft",
        "b": "Arms in line with your body", "lower": "Cross back for 2 to 3 seconds",
    },
    # ---------- arms ----------
    "dumbbell-curl": {
        "work": ["biceps"], "help": ["brachiorad"], "maps": CURL_MAPS,
        "legend": [(W, "Biceps", True), (H, "Forearms", False)],
        "a": "Arms straight, elbows at your sides", "lift": "Curl up, elbows stay put",
        "b": "Squeeze at the top", "lower": "Lower for 2 to 3 seconds",
    },
    "ez-bar-curl": {
        "work": ["biceps"], "help": ["brachiorad"], "maps": CURL_MAPS,
        "legend": [(W, "Biceps", True), (H, "Forearms", False)],
        "a": "Hands on the angled grips", "lift": "Curl up, don't lean back",
        "b": "Squeeze at the top", "lower": "Lower for 2 to 3 seconds", "lower2": "All the way to straight arms",
    },
    "incline-dumbbell-curl": {
        "work": ["biceps"], "help": ["brachiorad"], "maps": CURL_MAPS,
        "legend": [(W, "Biceps", True), (H, "Forearms", False)],
        "a": "Arms hanging behind your body", "lift": "Curl up, upper arms still",
        "b": "Squeeze at the top", "lower": "Lower for 2 to 3 seconds", "lower2": "Into the full stretch",
    },
    "triceps-pushdown": {
        "work": ["triceps"], "maps": [("back", UF, {"triceps": W})], "legend": [(W, "Triceps", True)],
        "a": "Elbows pinned to your sides", "lift": "Push down to straight arms",
        "b": "Squeeze the backs of your arms", "lower": "Let it rise for 2 to 3 seconds",
    },
    "overhead-cable-triceps-extension": {
        "work": ["triceps"], "maps": [("back", UF, {"triceps": W})], "legend": [(W, "Triceps", True)],
        "a": "Hands behind your head: stretch", "lift": "Straighten forward and up",
        "b": "Squeeze the backs of your arms", "lower": "Back for 2 to 3 seconds", "lower2": "Upper arms stay still",
    },
    "cable-crunch": {
        "work": ["abs"], "help": ["oblique"], "maps": [("front", CORE, {"abs": W, "obliques": H})],
        "legend": [(W, "Stomach (abs)", True), (H, "Sides (obliques)", False)],
        "a": "Rope by the sides of your head", "lift": "Curl your ribs to your hips",
        "b": "Squeeze your stomach hard", "lower": "Up for 2 to 3 seconds", "lower2": "Hips stay still",
    },
    "plank": {
        "work": ["abs"], "help": ["oblique", "glute"], "maps": [("front", CORE, {"abs": W, "obliques": H})],
        "legend": [(W, "Stomach (abs)", True), (H, "Sides, glutes", False)],
        "hold": "Straight line from head to heels", "hold2": "Glutes squeezed, stomach braced",
    },
}
