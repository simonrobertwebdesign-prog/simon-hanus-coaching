"""Start (a) and finish (b) poses for every exercise picture. make_pictures.py draws them.

Side view, facing right, centimetres, y up from the floor (ankle on the floor = y 4).
    hip    [x, y]               where the hip joint is
    trunk  degrees              0 = upright, + = leaning forward, -90 = lying on the back (head left)
    head   degrees              extra tilt of the head
    foot   point                ankle; knee is worked out. knee: +1 knee forward (default), -1 the other way
    toes   degrees              0 = flat, + = heel up, - = toes up
    hand   point                hand; elbow is worked out. elbow: -1 elbow down/back (default), +1 the other way
    foot2 / hand2 (+ knee2, toes2, elbow2)   far leg and arm, if they differ from the near ones
    "@name": point              extra moving point for kit, e.g. a machine pad
A point is [x, y], or [joint, dx, dy] next to a joint (hip, shoulder, head, knee, hand ...),
or ["arc", cx, cy, r, degrees] for something swinging round a pivot (the elbow on a curl).
lower: "ab" if going from a to b lowers the weight (squat), "ba" if the way back does (curl).
view "front" (lateral raise, flies) mirrors one arm and leg to both sides.
Kit: plate, dumbbell, handle, bar, roller (circles at "at"), cable (from a hand to a pulley),
link (a frame bar), rect (bench or pad, "at" is its bottom-left corner, "rot" turns it).
"""
import math


def _dir(deg):
    return (math.cos(math.radians(deg)), math.sin(math.radians(deg)))


def bench(x0, x1, top=45, thick=8):
    return [{"t": "rect", "at": [x0, top - thick], "w": x1 - x0, "h": thick},
            {"t": "link", "from": [x0 + 8, 0], "to": [x0 + 8, top - thick]},
            {"t": "link", "from": [x1 - 8, 0], "to": [x1 - 8, top - thick]}]


def seat(hip, x0=-14, w=46, post=True):
    """Seat cushion under a seated hip, with a post down to the floor."""
    top = hip[1] - 7
    out = [{"t": "rect", "at": [hip[0] + x0, top - 8], "w": w, "h": 8}]
    if post:
        out.append({"t": "link", "from": [hip[0] + x0 + w / 2, 0], "to": [hip[0] + x0 + w / 2, top - 8]})
    return out


def back_pad(hip, trunk, length=62, start=-6, thick=7, follow=False):
    """Pad along the back of the torso. follow=True makes it slide with the hip (hack squat)."""
    ang = 90 - trunk
    d, b = _dir(ang), _dir(ang + 90)
    dx, dy = 10.5 * b[0] + start * d[0], 10.5 * b[1] + start * d[1]
    at = ["hip", dx, dy] if follow else [hip[0] + dx, hip[1] + dy]
    return {"t": "rect", "at": at, "w": length, "h": thick, "rot": ang}


def chest_pad(hip, trunk, length=60, start=-6, thick=7):
    """Pad along the front of the torso (chest-supported row)."""
    ang = 90 - trunk
    d, f = _dir(ang), _dir(ang - 90)
    gap = 10.5 + thick
    return {"t": "rect", "at": [hip[0] + gap * f[0] + start * d[0], hip[1] + gap * f[1] + start * d[1]],
            "w": length, "h": thick, "rot": ang}


def post(x, top):
    return {"t": "link", "from": [x, 0], "to": [x, top]}


STAND = 91.5  # hip height standing tall
HANG = ["shoulder", 2, -57]  # arms hanging straight down

POSES = {
    # ---------- legs ----------
    "back-squat": {
        "lower": "ab",
        "a": {"hip": [0, STAND], "trunk": 5, "foot": [2, 4], "hand": ["shoulder", -6, 4], "elbow": 1},
        "b": {"hip": [-19, 43], "trunk": 42},
        "kit": [{"t": "plate", "at": ["hand", 1, 0]}],
    },
    "goblet-squat": {
        "lower": "ab",
        "a": {"hip": [0, STAND], "trunk": 3, "foot": [2, 4], "hand": ["shoulder", 9, -2]},
        "b": {"hip": [-15, 37], "trunk": 25},
        "kit": [{"t": "dumbbell", "at": ["hand", 3, -2], "r": 10}],
    },
    "hack-squat": {
        "lower": "ab",
        "a": {"hip": [-20, 76], "trunk": -40, "foot": [35, 10], "toes": -15, "hand": ["shoulder", 5, 5]},
        "b": {"hip": [8.6, 41.4]},
        "kit": [back_pad(None, -40, length=66, start=-8, follow=True),
                {"t": "link", "from": [24, 2], "to": [58, 11], "w": 5},
                {"t": "link", "from": [1.3, 15.8], "to": [-75.5, 107.9], "w": 5},
                post(1.3, 15.8), post(-75.5, 107.9)],
    },
    "leg-press": {
        "lower": "ab",
        "a": {"hip": [0, 45], "trunk": -55, "foot": [58, 103], "toes": -135, "hand": ["hip", 8, 2]},
        "b": {"foot": [33.3, 78.3]},
        "kit": [back_pad((0, 45), -55, length=60, start=-4),
                {"t": "rect", "at": [-14, 29], "w": 32, "h": 8, "rot": 12},
                {"t": "rect", "at": ["ankle", -13.4, 17.6], "w": 36, "h": 6, "rot": -45},
                {"t": "link", "from": [30, 32], "to": [100, 102], "w": 5},
                post(30, 32), post(100, 102)],
    },
    "leg-extension": {
        "lower": "ba",
        "a": {"hip": [0, 55], "trunk": -10, "foot": ["arc", 44, 55, 44, -90], "toes": 0,
              "hand": ["hip", 10, 2], "@roller": ["arc", 44, 55, 39, -76.7]},
        "b": {"foot": ["arc", 44, 55, 44, -6], "toes": -84, "@roller": ["arc", 44, 55, 39, 7.3]},
        "kit": [*seat((0, 55), x0=-12, w=56), back_pad((0, 55), -10, length=55, start=-4),
                {"t": "link", "from": [44, 55], "to": "roller"}, {"t": "roller", "at": "roller", "front": True}],
    },
    "lying-leg-curl": {
        "lower": "ba",
        "a": {"hip": [0, 60], "trunk": -90, "foot": ["arc", 44, 60, 44, 8], "knee": -1, "toes": 82,
              "hand": ["shoulder", -14, -16], "elbow": 1, "@roller": ["arc", 44, 60, 39, 21.3]},
        "b": {"foot": ["arc", 44, 60, 44, 105], "toes": -15, "@roller": ["arc", 44, 60, 39, 118.3]},
        "kit": [*bench(-80, 45, top=49.5), {"t": "link", "from": [44, 60], "to": "roller"},
                {"t": "roller", "at": "roller", "front": True}, {"t": "handle", "at": "hand"}],
    },
    "seated-leg-curl": {
        "lower": "ba",
        "a": {"hip": [0, 55], "trunk": -15, "foot": ["arc", 44, 55, 44, -8], "toes": -82,
              "hand": ["hip", 10, 4], "@roller": ["arc", 44, 55, 39, -21.3]},
        "b": {"foot": ["arc", 44, 55, 44, -112], "toes": 22, "@roller": ["arc", 44, 55, 39, -125.3]},
        "kit": [*seat((0, 55), x0=-12, w=56), back_pad((0, 55), -15, length=55, start=-4),
                {"t": "link", "from": [44, 55], "to": "roller"}, {"t": "roller", "at": "roller", "front": True},
                {"t": "roller", "at": [36, 67], "front": True}],
    },
    "walking-lunge": {
        "lower": "ab",
        "a": {"hip": [-2, 80], "trunk": 3, "foot": [42, 4], "foot2": [-45, 16], "toes2": 50, "hand": HANG},
        "b": {"hip": [-4, 49], "trunk": 5},
        "kit": [{"t": "dumbbell", "at": ["hand", 0, -3]}],
    },
    "romanian-deadlift": {
        "lower": "ab",
        "a": {"hip": [0, STAND], "trunk": 0, "foot": [2, 4], "hand": ["shoulder", 3, -57]},
        "b": {"hip": [-38, 82], "trunk": 70, "hand": ["shoulder", 0, -57]},
        "kit": [{"t": "plate", "at": "hand"}],
    },
    "trap-bar-deadlift": {
        "lower": "ba",
        "a": {"hip": [-30, 43.7], "trunk": 40, "foot": [2, 4], "hand": HANG},
        "b": {"hip": [0, STAND], "trunk": 0},
        "kit": [{"t": "plate", "at": ["hand", 0, -3]}],
    },
    "hip-thrust": {
        "lower": "ba",
        "a": {"hip": [-4, 19.3], "trunk": -55, "foot": [49, 4], "hand": ["hip", 0, 14]},
        "b": {"hip": [5, 48], "trunk": -90},
        "kit": [*bench(-100, -40, top=37.5), {"t": "plate", "at": ["hip", 2, 15]}],
    },
    "standing-calf-raise": {
        "lower": "ba",
        "a": {"hip": [1, 96.5], "foot": [1, 9.2], "toes": -20, "hand": HANG, "hand2": [36, 118]},
        "b": {"hip": [3.1, 112.2], "foot": [3.1, 24.75], "toes": 35},
        "kit": [{"t": "rect", "at": [8, 0], "w": 34, "h": 12}, post(40, 125),
                {"t": "dumbbell", "at": ["hand", 0, -3]}],
    },
    "seated-calf-raise": {
        "lower": "ba",
        "a": {"hip": [0, 50], "trunk": 5, "foot": [44, 9.2], "toes": -20, "hand": ["knee", -6, 17]},
        "b": {"foot": [45.3, 23.5], "toes": 30},
        "kit": [{"t": "rect", "at": [50, 0], "w": 26, "h": 12}, *seat((0, 50), x0=-15, w=48),
                {"t": "rect", "at": ["knee", -16, 7], "w": 24, "h": 7, "front": True}],
    },
    # ---------- chest ----------
    "bench-press": {
        "lower": "ab",
        "a": {"hip": [0, 55.5], "trunk": -90, "foot": [38, 4], "hand": ["shoulder", 3, 57]},
        "b": {"hand": ["shoulder", 12, 18]},
        "kit": [*bench(-85, 15), {"t": "plate", "at": "hand"}],
    },
    "dumbbell-bench-press": {
        "lower": "ab",
        "a": {"hip": [0, 55.5], "trunk": -90, "foot": [38, 4], "hand": ["shoulder", 2, 57]},
        "b": {"hand": ["shoulder", 6, 14]},
        "kit": [*bench(-85, 15), {"t": "dumbbell", "at": "hand"}],
    },
    "incline-dumbbell-press": {
        "lower": "ab",
        "a": {"hip": [0, 55], "trunk": -55, "foot": [42, 4], "hand": ["shoulder", 0, 57]},
        "b": {"hand": ["shoulder", 13, 8]},
        "kit": [back_pad((0, 55), -55, length=66), *seat((0, 55), x0=-10, w=34), post(-40, 62),
                {"t": "dumbbell", "at": "hand"}],
    },
    "incline-machine-press": {
        "lower": "ab",
        "a": {"hip": [0, 55], "trunk": -45, "foot": [42, 4], "hand": ["shoulder", 42, 38]},
        "b": {"hand": ["shoulder", 13, 9]},
        "kit": [back_pad((0, 55), -45, length=66), *seat((0, 55), x0=-10, w=34), post(-38, 70),
                {"t": "link", "from": [-19.5, 83.5], "to": [22.5, 125.5]},
                {"t": "link", "from": "hand", "to": ["hand", 8.5, -8.5], "w": 3},
                {"t": "handle", "at": "hand"}],
    },
    "machine-chest-press": {
        "lower": "ab",
        "a": {"hip": [0, 52], "trunk": -5, "foot": [40, 4], "hand": ["shoulder", 56, -12]},
        "b": {"hand": ["shoulder", 12, -12]},
        "kit": [*seat((0, 52), x0=-12), back_pad((0, 52), -5), post(-18, 60),
                {"t": "link", "from": [6, 79.8], "to": [55, 79.8]},
                {"t": "link", "from": "hand", "to": ["hand", 0, -10], "w": 3},
                {"t": "handle", "at": "hand"}],
    },
    "cable-fly": {
        "view": "front", "lower": "ba",
        "a": {"hip": [0, STAND], "foot": [14, 4], "hand": [72, 138], "elbow": 1},
        "b": {"hand": [10, 102]},
        "kit": [{"t": "cable", "from": "ha1", "to": [100, 205]}, {"t": "cable", "from": "ha-1", "to": [-100, 205]},
                {"t": "handle", "at": "ha1"}, {"t": "handle", "at": "ha-1"}, post(108, 215), post(-108, 215)],
    },
    # ---------- back ----------
    "lat-pulldown": {
        "lower": "ba",
        "a": {"hip": [0, 52], "trunk": -8, "foot": [44, 6], "hand": ["shoulder", 8, 56]},
        "b": {"trunk": -18, "hand": ["shoulder", 10, 2]},
        "kit": [*seat((0, 52), x0=-15, w=50), {"t": "roller", "at": [38, 64], "front": True},
                {"t": "cable", "from": "hand", "to": [0, 188]}, {"t": "handle", "at": "hand"}, post(-40, 195)],
    },
    "pull-up": {
        "lower": "ba", "floor": False,
        "a": {"hip": [3, 118], "trunk": -3, "foot": ["hip", -22, -72], "toes": 45, "hand": [5, 225]},
        "b": {"hip": [-4, 163], "trunk": -5},
        "kit": [{"t": "link", "from": [-45, 205], "to": [-45, 245], "w": 5}, {"t": "link", "from": [-45, 225], "to": [5, 225]},
                {"t": "bar", "at": [5, 225], "r": 4, "front": True}],
    },
    "seated-cable-row": {
        "lower": "ba",
        "a": {"hip": [0, 30], "trunk": 25, "foot": [75, 30], "toes": -70, "hand": [68, 62]},
        "b": {"trunk": -8, "hand": [12, 55]},
        "kit": [*bench(-45, 30, top=23), {"t": "rect", "at": [81, 12], "w": 6, "h": 42},
                {"t": "cable", "from": "hand", "to": [93, 30]}, {"t": "handle", "at": "hand"}],
    },
    "chest-supported-row": {
        "lower": "ba",
        "a": {"hip": [0, 75], "trunk": 50, "foot": [-5, 4], "hand": ["shoulder", 0, -57]},
        "b": {"hand": ["shoulder", -14, -22]},
        "kit": [chest_pad((0, 75), 50, length=72, start=-16, thick=10), post(16, 52), {"t": "dumbbell", "at": "hand"}],
    },
    "straight-arm-pulldown": {
        "lower": "ba",
        "a": {"hip": [-5, 89], "trunk": 20, "foot": [5, 4], "hand": ["arc", 12.1, 136, 57, 68]},
        "b": {"hand": ["arc", 12.1, 136, 57, -72]},
        "kit": [{"t": "cable", "from": "hand", "to": [70, 212]}, {"t": "handle", "at": "hand"}, post(77, 220)],
    },
    "face-pull": {
        "lower": "ba",
        "a": {"hip": [0, STAND], "trunk": -5, "foot": [2, 4], "hand": ["shoulder", 55, 10], "elbow": 1},
        "b": {"hand": ["shoulder", 8, 17]},
        "kit": [{"t": "cable", "from": "hand", "to": [95, 156]}, {"t": "handle", "at": "hand"}, post(101, 210)],
    },
    # ---------- shoulders ----------
    "overhead-press": {
        "lower": "ba",
        "a": {"hip": [0, STAND], "trunk": -4, "foot": [2, 4], "hand": ["shoulder", 12, 2]},
        "b": {"trunk": 0, "hand": ["shoulder", 1, 57]},
        "kit": [{"t": "plate", "at": "hand"}],
    },
    "seated-dumbbell-press": {
        "lower": "ba",
        "a": {"hip": [0, 52], "trunk": -8, "foot": [40, 4], "hand": ["shoulder", 4, 10]},
        "b": {"hand": ["shoulder", 2, 57]},
        "kit": [*seat((0, 52), x0=-14, w=40), back_pad((0, 52), -8, start=-4), {"t": "dumbbell", "at": "hand"}],
    },
    "lateral-raise": {
        "view": "front", "lower": "ba",
        "a": {"hip": [0, STAND], "foot": [14, 4], "hand": [26, 84], "elbow": 1},
        "b": {"hand": [74, 133]},
        "kit": [{"t": "dumbbell", "at": "ha1"}, {"t": "dumbbell", "at": "ha-1"}],
    },
    "rear-delt-fly": {
        "view": "front", "lower": "ba",
        "a": {"hip": [0, STAND], "foot": [14, 4], "hand": [-4, 126], "elbow": 1},
        "b": {"hand": [76, 136]},
        "kit": [{"t": "cable", "from": "ha1", "to": [-100, 140]}, {"t": "cable", "from": "ha-1", "to": [100, 140]},
                {"t": "handle", "at": "ha1"}, {"t": "handle", "at": "ha-1"}, post(108, 215), post(-108, 215)],
    },
    # ---------- arms ----------
    "dumbbell-curl": {
        "lower": "ba",
        "a": {"hip": [0, STAND], "foot": [2, 4], "hand": ["arc", 0, 112.5, 30, -85]},
        "b": {"hand": ["arc", 0, 112.5, 30, 70]},
        "kit": [{"t": "dumbbell", "at": "hand"}],
    },
    "ez-bar-curl": {
        "lower": "ba",
        "a": {"hip": [0, STAND], "foot": [2, 4], "hand": ["arc", 0, 112.5, 30, -85]},
        "b": {"hand": ["arc", 0, 112.5, 30, 70]},
        "kit": [{"t": "plate", "at": "hand", "r": 19}],
    },
    "incline-dumbbell-curl": {
        "lower": "ba",
        "a": {"hip": [0, 55], "trunk": -40, "foot": [42, 4], "hand": ["arc", -32.1, 64.3, 30, -88]},
        "b": {"hand": ["arc", -32.1, 64.3, 30, 60]},
        "kit": [back_pad((0, 55), -40, length=66), *seat((0, 55), x0=-10, w=34), post(-45, 55),
                {"t": "dumbbell", "at": "hand"}],
    },
    "triceps-pushdown": {
        "lower": "ba",
        "a": {"hip": [0, STAND], "trunk": 12, "foot": [4, 4], "hand": ["arc", 12.9, 111.5, 30, 15]},
        "b": {"hand": ["arc", 12.9, 111.5, 30, -80]},
        "kit": [{"t": "cable", "from": "hand", "to": [48, 200]}, {"t": "handle", "at": "hand"}, post(55, 210)],
    },
    "overhead-cable-triceps-extension": {
        "lower": "ba",
        "a": {"hip": [0, 84], "trunk": 25, "foot": [35, 4], "foot2": [-30, 12], "toes2": 35,
              "hand": ["arc", 31, 156.55, 30, 205]},
        "b": {"hand": ["arc", 31, 156.55, 30, 80]},
        "kit": [{"t": "cable", "from": "hand", "to": [-60, 110]}, {"t": "handle", "at": "hand"}, post(-66, 200)],
    },
    # ---------- core ----------
    "cable-crunch": {
        "lower": "ba",
        "a": {"hip": [0, 49], "trunk": 20, "foot": [-44, 6], "toes": 180, "hand": ["head", 0, 0]},
        "b": {"hip": [-6, 47], "trunk": 100},
        "kit": [{"t": "cable", "from": "hand", "to": [60, 205]}, post(67, 215)],
    },
    "plank": {
        "hold": True,
        "a": {"hip": [-44.6, 28.9], "trunk": 83.4, "head": 8, "foot": [-130, 19], "toes": 75, "hand": [35, 5]},
    },
}

POSES["dumbbell-split-squat"] = POSES["walking-lunge"]
