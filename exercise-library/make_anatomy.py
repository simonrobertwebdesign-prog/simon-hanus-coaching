"""Exercise pictures, version 2: a muscled figure that shows which muscles work.

    python3 exercise-library/make_anatomy.py incline-dumbbell-press

Simon (7 Dec 2026): "the how to videos or gifs are not in the best shape ... a plain white character cant show
this it needs to how visibly how and what should be working and how it should look".
Like Muscle & Motion and StrengthLog: the main muscle is red and glows as it works, helping muscles are amber,
everything else is a dark slate figure with muscle shapes, so you can see what moves and what should be working.
The muscles stretch and shorten with the joints. Captions follow the rep (lower 2 to 3 seconds, then push).

Uses the same poses as make_pictures.py (poses.py). Writes public/exercises/v2/<slug>.svg and <slug>-still.svg.
Plain Python 3, nothing to install.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from poses import POSES  # noqa: E402
import make_pictures as mp  # noqa: E402
import front_map as fm  # noqa: E402

add, sub, mul, unit, length, rot, lerp, ease = mp.add, mp.sub, mp.mul, mp.unit, mp.length, mp.rot, mp.lerp, mp.ease

# ---------- look ----------
BG = "#16161b"
BODY = "#7a5455"        # muscle, near side (textbook muscle colour)
BODY_HI = "#a07a78"     # light edge
BODY_LINE = "#1a1214"   # muscle borders and fibres
FAR_BODY = "#4a3536"    # far arm and leg
TENDON = "#d6c8b0"
TENDON_LINE = "#b7a98f"
FIBRE = "#2a1517"
WORK = "#ff3045"        # main muscle
WORK_HI = "#ff8a95"
WORK_SOFT = "#9c3440"  # works, but less than the red part
HELP = "#f4a52a"        # helping muscles
HELP_HI = "#ffd08a"
SHORTS = "#101116"
SHORTS_EDGE = "#2b2d35"
SHOE = "#0d0e12"
SOLE = "#d7d9de"
STEEL = "#c3c7cf"
STEEL_DARK = "#7c818c"
PLATE = "#26272e"
PLATE_EDGE = "#4a4c56"
PAD = "#25262d"
PAD_HI = "#3a3c46"
FRAME = "#8d929c"
TEXT = "#ecebef"
MUTED = "#9a9aa6"

# What works in each exercise (only the example for now). Names match the muscle shapes below.
MUSCLES = {
    "incline-dumbbell-press": {
        "work": ["pec"], "help": ["front_delt", "triceps"],
        "map": {"upper_chest": "work", "lower_chest": "work2", "front_delt": "help", "triceps": "help"}, "map_crop": (2, 118),
        "angle": 30,
        "legend": [("work", "Upper chest", True), ("help", "Front shoulders", False), ("help", "Triceps", False)],
        "down": "Lower for 2 to 3 seconds", "down2": "Feel the stretch across your chest",
        "bottom": "Dumbbells beside your upper chest", "up": "Press up and squeeze your chest",
        "top": "Arms straight over your shoulders",
    },
}

# Seconds, as in make_pictures.py (Coaching Rules: 2 to 3 seconds down).
LOWER, LIFT, HOLD_A, HOLD_B = 2.5, 1.2, 0.5, 0.6
STEPS_DOWN, STEPS_UP = 10, 6


def f1(v):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s



# soft shading per shape (light from the top left)
SHADE_STOPS = {"#7a5455": ("#946a6a", "#5d3f40"), "#835b5b": ("#9d7271", "#634444"), "#4a3536": ("#57403f", "#382829"),
               "#d6c8b0": ("#e6dac6", "#b9a98d"),
               "#ff3045": ("#ff6b79", "#d81f34"), "#f4a52a": ("#ffc163", "#d4870f"), "#9c3440": ("#b8404e", "#7e2934")}
SHADE = {k: f"url(#sh{i})" for i, k in enumerate(SHADE_STOPS)}


def shade_defs():
    return "".join(f'<linearGradient id="sh{i}" x1="0.2" y1="0" x2="0.8" y2="1"><stop offset="0" stop-color="{a}"/>'
                   f'<stop offset="1" stop-color="{b}"/></linearGradient>' for i, (a, b) in enumerate(SHADE_STOPS.values()))

# ---------- shape helpers (world units, y up; flipped when written) ----------
def smooth(points, closed=True):
    """Catmull-Rom through the points, as an SVG path (y flipped)."""
    p = [(x, -y) for x, y in points]
    n = len(p)
    if n < 3:
        return "M" + " L".join(f"{f1(x)} {f1(y)}" for x, y in p)
    out = [f"M{f1(p[0][0])} {f1(p[0][1])}"]
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = p[(i - 1) % n] if closed or i > 0 else p[0]
        p1, p2 = p[i], p[(i + 1) % n]
        p3 = p[(i + 2) % n] if closed or i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f"C{f1(c1[0])} {f1(c1[1])} {f1(c2[0])} {f1(c2[1])} {f1(p2[0])} {f1(p2[1])}")
    return "".join(out) + ("Z" if closed else "")


def polyline(points):
    return "M" + " L".join(f"{f1(x)} {f1(-y)}" for x, y in points)


class Frame:
    """Turns local coordinates of a body part into world points."""

    def __init__(self, origin, along, side):
        self.o, self.u, self.n = origin, along, side

    def at(self, a, s):
        return add(self.o, add(mul(self.u, a), mul(self.n, s)))


def limb_frame(a, b, front_hint):
    u = unit(sub(b, a))
    n = (-u[1], u[0])
    if n[0] * front_hint[0] + n[1] * front_hint[1] < 0:
        n = (-n[0], -n[1])
    return Frame(a, u, n), length(sub(b, a))


def bend_side(a, b, c, fallback):
    """Unit normal of a->b on the side the next bone (b->c) folds towards (the 'inside' of the joint)."""
    u = unit(sub(b, a))
    n = (-u[1], u[0])
    v = unit(sub(c, b))
    k = u[0] * v[1] - u[1] * v[0]
    if abs(k) < 0.04:
        return fallback
    return n if k > 0 else (-n[0], -n[1])


def spindle(fr, L, t0, t1, side, base, bulge, peak=0.5, steps=7):
    """A muscle belly along a bone: from t0 to t1 (fractions), on one side, sitting at `base` from the bone line
    and bulging out to `bulge`. Returns world points (closed)."""
    outer, inner = [], []
    for i in range(steps + 1):
        t = t0 + (t1 - t0) * i / steps
        x = (t - t0) / (t1 - t0)
        w = math.sin(math.pi * min(1, max(0, x ** (math.log(0.5) / math.log(peak)) if peak != 0.5 else x)))
        outer.append(fr.at(t * L, side * (base + (bulge - base) * w)))
        inner.append(fr.at(t * L, side * (base - 0.6 + 0.4 * w)))
    return outer + inner[::-1]


def fibres(fr, L, t0, t1, side, base, bulge, count=3, peak=0.5):
    """Thin lines inside a spindle, following its length (muscle fibre look)."""
    lines = []
    for k in range(1, count + 1):
        q = k / (count + 1)
        pts = []
        for i in range(9):
            t = t0 + (t1 - t0) * (0.08 + 0.84 * i / 8)
            x = (t - t0) / (t1 - t0)
            w = math.sin(math.pi * min(1, max(0, x ** (math.log(0.5) / math.log(peak)) if peak != 0.5 else x)))
            pts.append(fr.at(t * L, side * (base + (bulge - base) * w * q)))
        lines.append(polyline(pts))
    return lines


# ---------- the body ----------
TORSO_FRONT = [(-3, 8.0), (7, 10.6), (17, 11.0), (27, 11.4), (34, 12.6), (40, 13.6), (46, 12.6), (50.5, 9.0), (54, 4.6)]
TORSO_BACK = [(55.5, -3.4), (51.5, -9.6), (44, -12.6), (35, -12.2), (27, -10.2), (19, -8.6), (11, -10.8), (4, -14.2), (-4, -12.4)]


def body_shapes(j, near=True):
    """Every shape of the figure for one pose: list of (layer, name, kind, d, role).
    kind: 'fill' (closed shape) or 'line' (fibre/detail stroke). role: 'base', 'work', 'help', 'shorts', ..."""
    out = []
    hip, sh, hd = j["hip"], j["shoulder"], j["head"]
    d = unit(sub(sh, hip))
    fwd = (d[1], -d[0])  # front of the body
    T = Frame(hip, d, fwd)

    def tor(pts):
        return [T.at(a, s) for a, s in pts]

    # far leg and far arm first (darker)
    if "knee2" in j:
        out += leg(j, "2", fwd, far=True)
    if "elbow2" in j:
        out += arm(j, "2", fwd, far=True)

    # torso
    out.append(("torso", "torso", "fill", smooth(tor(TORSO_FRONT + TORSO_BACK)), "base"))
    # back: lats and erectors
    lat = tor([(26, -10.0), (34, -11.9), (43, -12.2), (47, -8.5), (42, -4.0), (33, -4.6)])
    out.append(("torso", "lat", "fill", smooth(lat), "base_hi"))
    out.append(("torso", "erector", "fill", smooth(tor([(8, -9.6), (18, -8.2), (27, -9.6), (24, -6.8), (13, -6.6)])), "base_hi"))
    # abs, obliques, serratus
    abs_ = tor([(1, 9.4), (10, 10.2), (20, 10.6), (31, 11.2), (32, 7.6), (21, 7.2), (11, 6.8), (2, 6.4)])
    out.append(("torso", "abs", "fill", smooth(abs_), "base_hi"))
    for a in (12.5, 19.5, 26.5):
        out.append(("torso", "abs_line", "line", polyline(tor([(a, 7.2), (a + 0.4, 10.8)])), "tendon_line"))
    obl = tor([(3, 5.6), (13, 6.0), (24, 6.6), (31, 6.8), (30, 0.5), (20, -2.5), (9, -3.0)])
    out.append(("torso", "oblique", "fill", smooth(obl), "base"))
    for a in (8, 11, 14, 17, 20, 23, 26):
        out.append(("torso", "obl_line", "line", polyline(tor([(a, 5.4), (a + 5, 0.4)])), "fibre"))
    for k, a in enumerate((31.5, 34.5, 37.5)):
        out.append(("torso", f"serratus{k}", "fill", smooth(tor([(a, 7.2), (a + 2.4, 8.4), (a + 2.0, 3.2 - k * 0.6), (a - 0.4, 3.6 - k * 0.6)])), "base_hi"))

    # upper arm points (near arm), needed for the chest and shoulder muscles
    el, ha = j["elbow"], j["hand"]
    front_arm = bend_side(sh, el, ha, fwd)
    A, LA = limb_frame(sh, el, front_arm)

    # trapezius and neck
    out.append(("torso", "trap", "fill", smooth(tor([(47, -10.5), (53, -6.4), (56.5, -2.6), (52.5, 0.2), (47.5, -4.0)])), "base_hi"))
    hfr, _ = limb_frame(sh, hd, fwd)
    neck = [T.at(52.5, 4.2), hfr.at(15.5, 3.6), hfr.at(15.5, -3.8), T.at(54, -4.6)]
    out.append(("head", "neck", "fill", smooth(neck), "base"))
    out.append(("head", "scm", "line", polyline([T.at(51.8, 3.6), hfr.at(14.8, -1.2)]), "detail"))
    # head: skull with a simple face profile
    H = Frame(hd, unit(sub(hd, sh)), fwd)
    r = mp.HEAD_R
    head = [H.at(r * 0.95, 0), H.at(r * 0.7, r * 0.75), H.at(r * 0.05, r * 1.02), H.at(-r * 0.3, r * 1.12),
            H.at(-r * 0.62, r * 0.92), H.at(-r * 0.95, r * 0.55), H.at(-r * 1.05, -r * 0.05), H.at(-r * 0.7, -r * 0.8),
            H.at(0, -r * 1.0), H.at(r * 0.7, -r * 0.75)]
    out.append(("head", "head", "fill", smooth(head), "base"))
    out.append(("head", "ear", "fill", smooth([H.at(-0.2 * r, -0.05 * r), H.at(0.15 * r, -0.15 * r), H.at(0.05 * r, -0.45 * r), H.at(-0.35 * r, -0.4 * r)]), "base_hi"))

    # shorts over the hips and top of the thighs
    out += leg(j, "", fwd, far=False, shorts_only=False)
    out.append(("shorts", "shorts", "fill", smooth(shorts_shape(j, T, fwd)), "shorts"))

    # near arm on top
    out += arm(j, "", fwd, far=False)
    return out


def shorts_shape(j, T, fwd):
    hip, kn = j["hip"], j["knee"]
    back_thigh = bend_side(hip, kn, j["ankle"], (-fwd[0], -fwd[1]))
    Th, LT = limb_frame(hip, kn, back_thigh)  # +n = back of the thigh
    return [T.at(9.0, 10.6), T.at(9.5, -11.0), T.at(3.5, -15.0), T.at(-3.5, -13.6),
            Th.at(0.2 * LT, 9.9), Th.at(0.44 * LT, 9.0), Th.at(0.46 * LT, -0.4), Th.at(0.44 * LT, -9.9), Th.at(0.2 * LT, -10.2),
            T.at(-2.6, 9.2)]


def leg(j, k, fwd, far=False, shorts_only=False):
    out = []
    lay = "far" if far else "leg"
    hip, kn, an, heel, toe = j["hip"], j["knee" + k], j["ankle" + k], j["heel" + k], j["toe" + k]
    back_thigh = bend_side(hip, kn, an, (-fwd[0], -fwd[1]))
    Th, LT = limb_frame(hip, kn, back_thigh)  # +n = back (hamstrings)
    base = "far" if far else "base"
    thigh = [Th.at(0, 9.6), Th.at(0.35 * LT, 8.4), Th.at(0.8 * LT, 6.0), Th.at(1.0 * LT, 4.8), Th.at(1.04 * LT, 0),
             Th.at(1.0 * LT, -5.2), Th.at(0.78 * LT, -7.2), Th.at(0.5 * LT, -9.2), Th.at(0.2 * LT, -9.4), Th.at(0, -9.0)]
    out.append((lay, "thigh" + k, "fill", smooth(thigh), base))
    if not far:
        out.append((lay, "quad", "fill", smooth(spindle(Th, LT, 0.25, 0.97, -1, 3.4, 9.6, 0.55)), "base_hi"))
        out += [(lay, "quad_line", "line", s, "fibre") for s in fibres(Th, LT, 0.3, 0.95, -1, 3.4, 9.4, 5, 0.55)]
        out.append((lay, "ham", "fill", smooth(spindle(Th, LT, 0.3, 0.95, 1, 2.6, 8.0, 0.4)), "base"))
        out += [(lay, "ham_line", "line", s_, "fibre") for s_ in fibres(Th, LT, 0.34, 0.92, 1, 2.6, 7.8, 4, 0.4)]
        # kneecap
        out.append((lay, "kneecap", "fill", smooth([Th.at(0.93 * LT, -4.8), Th.at(0.99 * LT, -5.9), Th.at(1.05 * LT, -5.3),
                                                     Th.at(1.05 * LT, -4.0), Th.at(0.98 * LT, -3.8)]), "tendon"))
    front_shin = bend_side(kn, an, toe, (-back_thigh[0], -back_thigh[1]))  # the ankle folds towards the front
    back_shin = (-front_shin[0], -front_shin[1])
    Sh, LS = limb_frame(kn, an, back_shin)  # +n = back of the lower leg (calf)
    shin = [Sh.at(0, 5.4), Sh.at(0.3 * LS, 6.8), Sh.at(0.7 * LS, 3.6), Sh.at(1.0 * LS, 2.8), Sh.at(1.05 * LS, 0),
            Sh.at(1.0 * LS, -2.6), Sh.at(0.5 * LS, -3.8), Sh.at(0.1 * LS, -4.6), Sh.at(-0.04 * LS, -2)]
    out.append((lay, "shin" + k, "fill", smooth(shin), base))
    if not far:
        out.append((lay, "calf", "fill", smooth(spindle(Sh, LS, 0.06, 0.62, 1, 2.0, 7.2, 0.4)), "base_hi"))
        out += [(lay, "calf_line", "line", s, "fibre") for s in fibres(Sh, LS, 0.1, 0.6, 1, 2.0, 7.0, 4, 0.4)]
        out += [(lay, "shin_line", "line", polyline([Sh.at(t0 * LS, -3.2 + q), Sh.at(t1 * LS, -2.6 + q * 0.6)]), "fibre")
                for q, t0, t1 in ((0.0, 0.14, 0.7), (1.1, 0.12, 0.68))]
        # patellar tendon and Achilles tendon
        out.append((lay, "patellar", "fill", smooth([Sh.at(0.0, -4.4), Sh.at(0.16 * LS, -4.0), Sh.at(0.17 * LS, -2.4), Sh.at(0.01 * LS, -2.6)]), "tendon"))
        out.append((lay, "achilles", "fill", smooth([Sh.at(0.6 * LS, 3.4), Sh.at(0.98 * LS, 2.9), Sh.at(1.0 * LS, 1.5), Sh.at(0.62 * LS, 1.8)]), "tendon"))
    # trainer: heel to toe
    f_u = unit(sub(toe, heel))
    f_n = (-f_u[1], f_u[0])
    if f_n[1] < 0:
        f_n = (-f_n[0], -f_n[1])
    F = Frame(heel, f_u, f_n)
    fl = length(sub(toe, heel)) + 2
    shoe = [F.at(-1.5, 0.2), F.at(-1.2, 6.4), F.at(fl * 0.3, 8.2), F.at(fl * 0.62, 6.4), F.at(fl * 0.92, 3.6),
            F.at(fl, 1.2), F.at(fl * 0.95, -0.6), F.at(fl * 0.4, -0.8)]
    out.append((lay, "shoe" + k, "fill", smooth(shoe), "shoe"))
    if not far:
        out.append((lay, "sole", "line", polyline([F.at(-1.2, 0.4), F.at(fl * 0.5, -0.2), F.at(fl * 0.96, 0.2)]), "sole"))
    return out


def pec_shapes(j, fwd, A, LA):
    """Chest muscle: from the breastbone and collarbone to the top of the upper arm. It is drawn over the arm root,
    like the front fold of the armpit, so it visibly stretches when the elbows go down and shortens on the press."""
    hip, sh = j["hip"], j["shoulder"]
    d = unit(sub(sh, hip))
    T = Frame(hip, d, (d[1], -d[0]))
    ins = A.at(0.27 * LA, 2.6)
    ins2 = A.at(0.12 * LA, 4.6)
    pec = [T.at(30.5, 11.6), T.at(35.5, 14.4), T.at(42, 15.2), T.at(48, 13.4), T.at(52.5, 9.6), T.at(53.5, 6.2), ins2, ins,
           T.at(33, 6.6)]
    out = [("arm", "pec", "fill", smooth(pec), "muscle:pec")]
    tend = [add(mul(ins, 0.7), mul(ins2, 0.3)), A.at(0.36 * LA, 2.2), A.at(0.3 * LA, 0.6), A.at(0.1 * LA, 3.0)]
    for q in [i / 11 for i in range(1, 11)]:
        a0 = add(mul(T.at(32, 12.6), 1 - q), mul(T.at(52.5, 8.6), q))
        mid = add(mul(a0, 0.55), mul(ins, 0.45))
        out.append(("arm", "pec_line", "line", polyline([a0, mid, add(mul(ins, 0.8), mul(ins2, 0.2))]), "fibre:pec"))
    return out


def arm(j, k, fwd, far=False):
    out = []
    lay = "far" if far else "arm"
    sh, el, ha = j["shoulder"], j["elbow" + k], j["hand" + k]
    front_arm = bend_side(sh, el, ha, fwd)
    A, LA = limb_frame(sh, el, front_arm)  # +n = front of the upper arm (biceps)
    base = "far" if far else "base"
    upper = [A.at(-2.5, 0), A.at(0.05 * LA, 6.0), A.at(0.5 * LA, 5.6), A.at(0.92 * LA, 4.2), A.at(1.06 * LA, 0),
             A.at(0.92 * LA, -4.4), A.at(0.45 * LA, -6.4), A.at(0.08 * LA, -6.0)]
    out.append((lay, "upper" + k, "fill", smooth(upper), base))
    if not far:
        out.append((lay, "biceps", "fill", smooth(spindle(A, LA, 0.2, 0.88, 1, 1.8, 6.2, 0.55)), "base_hi"))
        out += [(lay, "bi_line", "line", s_, "fibre") for s_ in fibres(A, LA, 0.24, 0.85, 1, 1.8, 6.0, 4, 0.55)]
        out.append((lay, "triceps", "fill", smooth(spindle(A, LA, 0.08, 0.92, -1, 1.6, 7.0, 0.38)), "muscle:triceps"))
        out += [(lay, "tri_line", "line", s, "fibre:triceps") for s in fibres(A, LA, 0.12, 0.9, -1, 1.6, 6.8, 5, 0.38)]
    # forearm and fist
    front_fore = bend_side(el, ha, add(ha, mul(unit(sub(ha, el)), 5)), front_arm)
    Fo, LF = limb_frame(el, ha, front_arm)
    fore = [Fo.at(-1.5, 0), Fo.at(0.12 * LF, 4.8), Fo.at(0.55 * LF, 3.6), Fo.at(0.95 * LF, 2.6), Fo.at(1.0 * LF, 0),
            Fo.at(0.95 * LF, -2.6), Fo.at(0.4 * LF, -4.2), Fo.at(0.05 * LF, -4.4)]
    out.append((lay, "fore" + k, "fill", smooth(fore), base))
    if not far:
        out.append((lay, "brachiorad", "fill", smooth(spindle(Fo, LF, 0.02, 0.6, 1, 1.4, 5.0, 0.3)), "base_hi"))
        out += [(lay, "fore_line", "line", s_, "fibre") for s_ in fibres(Fo, LF, 0.06, 0.58, 1, 1.4, 4.8, 3, 0.3)]
        out.append((lay, "wrist", "fill", smooth([Fo.at(0.76 * LF, 3.0), Fo.at(0.95 * LF, 2.8), Fo.at(0.95 * LF, -2.7), Fo.at(0.76 * LF, -3.4)]), "tendon"))
    fist = [Fo.at(0.92 * LF, 3.2), Fo.at(1.12 * LF, 3.8), Fo.at(1.22 * LF, 0.5), Fo.at(1.16 * LF, -3.0), Fo.at(0.95 * LF, -2.8)]
    out.append((lay, "fist" + k, "fill", smooth(fist), base))
    if not far:
        # deltoid: a small cap over the top of the upper arm; front head (helping) and back part
        front_d = [A.at(-3.2, 0.4), A.at(-1.6, 4.0), A.at(0.1 * LA, 5.4), A.at(0.26 * LA, 4.6), A.at(0.36 * LA, 2.2),
                   A.at(0.37 * LA, 0.6), A.at(0.14 * LA, 0.8)]
        back_d = [A.at(-3.2, 0.4), A.at(0.14 * LA, 0.8), A.at(0.37 * LA, 0.6), A.at(0.36 * LA, -2.8), A.at(0.24 * LA, -5.8),
                  A.at(0.06 * LA, -6.4), A.at(-2.2, -4.2)]
        out.append((lay, "back_delt", "fill", smooth(back_d), "base_hi"))
        out.append((lay, "front_delt", "fill", smooth(front_d), "muscle:front_delt"))
        out += [(lay, "delt_line", "line", polyline([A.at(-1.2, 1.8 + 1.4 * q), A.at(0.16 * LA, 2.4 + 2.2 * q), A.at(0.33 * LA, 1.2 + 1.0 * q)]), "fibre:front_delt")
                for q in (0.1, 0.3, 0.5, 0.7, 0.9)]
        # chest last, so it is never hidden under the shoulder
        out += pec_shapes(j, fwd, A, LA)
    return out


# ---------- kit ----------
def kit_svg(g, j, frames_j=None):
    """Bench pads, posts and dumbbells, drawn with more detail than version 1."""
    t = g["t"]
    if t == "rect":
        x, y = mp.place(g["at"], j)
        w, h, r = g["w"], g["h"], g.get("rot", 0)
        return (f'<g transform="translate({f1(x)} {f1(-y)}) rotate({f1(-r)})">'
                f'<rect x="0" y="{f1(-h)}" width="{f1(w)}" height="{f1(h)}" rx="3.2" fill="{PAD}" stroke="{PAD_HI}" stroke-width="1"/>'
                f'<line x1="2.5" y1="{f1(-h + 1.6)}" x2="{f1(w - 2.5)}" y2="{f1(-h + 1.6)}" stroke="{PAD_HI}" stroke-width="0.8" stroke-dasharray="2 1.6"/>'
                f'</g>')
    if t == "link":
        a, b = mp.pt(g["from"], j), mp.pt(g["to"], j)
        return (f'<line x1="{f1(a[0])}" y1="{f1(-a[1])}" x2="{f1(b[0])}" y2="{f1(-b[1])}" stroke="{FRAME}" '
                f'stroke-width="{f1(g.get("w", 4))}" stroke-linecap="round"/>')
    return ""


def dumbbell_parts(c, far=False):
    """A hex dumbbell seen end-on, with the far head peeking out behind."""
    x, y = c[0], -c[1]
    sh = 0.5 if far else 0.72
    parts = []
    hexa = lambda cx, cy, r: "M" + " L".join(  # noqa: E731
        f"{f1(cx + r * math.cos(math.radians(30 + 60 * i)))} {f1(cy + r * math.sin(math.radians(30 + 60 * i)))}" for i in range(6)) + "Z"
    parts.append(f'<path d="{hexa(x - 4.2, y - 2.4, 9.6)}" fill="{PLATE}" stroke="{PLATE_EDGE}" stroke-width="1" opacity="{sh}"/>')
    parts.append(f'<line x1="{f1(x - 4.2)}" y1="{f1(y - 2.4)}" x2="{f1(x)}" y2="{f1(y)}" stroke="{STEEL_DARK}" stroke-width="3.4" stroke-linecap="round"/>')
    parts.append(f'<path d="{hexa(x, y, 9.6)}" fill="{PLATE}" stroke="{PLATE_EDGE}" stroke-width="1.2" opacity="{sh}"/>')
    parts.append(f'<path d="{hexa(x, y, 6.2)}" fill="none" stroke="{PLATE_EDGE}" stroke-width="0.8" opacity="{sh}"/>')
    parts.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="2.2" fill="{STEEL}" opacity="{sh}"/>')
    return parts


# ---------- building the picture ----------
def build(slug, name):
    spec = POSES[slug]
    info = MUSCLES[slug]
    A = spec["a"]
    B = A if spec.get("hold") else spec["b"]
    down_first = spec.get("lower", "ab") == "ab"
    t_ab, t_ba = (LOWER, LIFT) if down_first else (LIFT, LOWER)
    s_ab, s_ba = (STEPS_DOWN, STEPS_UP) if down_first else (STEPS_UP, STEPS_DOWN)

    samples, times, phase = [0.0, 0.0], [0.0, HOLD_A], ["top", "top"]
    t = HOLD_A
    for i in range(1, s_ab + 1):
        samples.append(ease(i / s_ab))
        times.append(t + t_ab * i / s_ab)
        phase.append("down" if down_first else "up")
    t += t_ab + HOLD_B
    samples.append(1.0)
    times.append(t)
    phase.append("bottom")
    for i in range(1, s_ba + 1):
        samples.append(ease(1 - i / s_ba))
        times.append(t + t_ba * i / s_ba)
        phase.append("up" if down_first else "down")
    total = times[-1]
    keys = ";".join(f1(x / total) if i < len(times) - 1 else "1" for i, x in enumerate(times))
    keys = ";".join(("%.4f" % (x / total)).rstrip("0").rstrip(".") if i < len(times) - 1 else "1" for i, x in enumerate(times))
    dur = f"{round(total, 2)}s"

    poses = [mp.solve({k: lerp(A[k], B.get(k, A[k]), s) for k in A}, "side") for s in samples]
    shapes = [body_shapes(j) for j in poses]
    kit = spec.get("kit", [])

    # how hard each named muscle is working in each frame (0 to 1): most on the push, a little at the stretch
    def effort(ph):
        return {"top": 0.25, "down": 0.55, "bottom": 0.75, "up": 1.0}[ph]

    # ---- layout, in picture pixels (400 x 300): movement on the left, muscle map card on the right ----
    W, H = 400, 300
    STAGE = (6, 8, 256, 252)        # x0, y0, x1, y1 for the moving figure
    CARD = (262, 10, 392, 250)      # muscle map card (kept clear of the Play button, bottom right)

    xs, ys = [], [0.0]
    for sh_list in shapes:
        for _, _, kind, dpath, _ in sh_list:
            if kind != "fill":
                continue
            nums = [float(v) for v in dpath.replace("M", " ").replace("C", " ").replace("L", " ").replace("Z", " ").split()]
            xs += nums[0::2]
            ys += [-v for v in nums[1::2]]
    for j in poses:
        for g in kit:
            if g["t"] == "dumbbell":
                c = mp.pt(g["at"], j)
                xs += [c[0] - 15, c[0] + 11]
                ys += [c[1] - 11, c[1] + 13]
            elif g["t"] == "rect":
                x, y = mp.place(g["at"], j)
                for p in [(0, 0), (g["w"], 0), (g["w"], g["h"]), (0, g["h"])]:
                    q = add((x, y), rot(p, g.get("rot", 0)))
                    xs.append(q[0])
                    ys.append(q[1])
    x0, x1, y0, y1 = min(xs) - 4, max(xs) + 4, min(ys), max(ys) + 4
    s = min((STAGE[2] - STAGE[0]) / (x1 - x0), (STAGE[3] - STAGE[1]) / (y1 - y0))
    tx = STAGE[0] + ((STAGE[2] - STAGE[0]) - s * (x1 - x0)) / 2 - s * x0
    ty = STAGE[3] + s * y0          # floor (y = 0) sits on the bottom of the stage
    U = 1 / s                       # one picture pixel, in world units

    def colours(role):
        if role.startswith("muscle:") or role.startswith("fibre:"):
            m = role.split(":")[1]
            if m in info["work"]:
                return ("work", WORK, WORK_HI)
            if m in info["help"]:
                return ("help", HELP, HELP_HI)
            return ("base", BODY, BODY_HI)
        return {"base": ("base", BODY, BODY_HI), "base_hi": ("base", "#835b5b", BODY_HI), "tendon": ("tendon", TENDON, TENDON_LINE), "fibre": ("fibre", FIBRE, FIBRE), "far": ("far", FAR_BODY, FAR_BODY),
                "shorts": ("shorts", SHORTS, SHORTS_EDGE), "shoe": ("shoe", SHOE, "#2c2e36"), "detail": ("detail", BODY_LINE, BODY_LINE), "tendon_line": ("tendon_line", TENDON, TENDON),
                "sole": ("sole", SOLE, SOLE)}[role]

    def anim(attr, values):
        if len(set(values)) == 1:
            return ""
        return f'<animate attributeName="{attr}" values="{";".join(values)}" keyTimes="{keys}" dur="{dur}" repeatCount="indefinite"/>'

    def shape_svg(idx, animate, glow_layer=False):
        parts = []
        base = shapes[idx[0]]
        for si, (layer, nm, kind, dpath, role) in enumerate(base):
            kind_c, fill, hi = colours(role)
            series = [shapes[i][si][3] for i in idx] if animate else [dpath]
            a = anim("d", series) if animate else ""
            if glow_layer:
                if kind_c not in ("work", "help") or kind != "fill":
                    continue
                op = [f1((0.3 if kind_c == "help" else 0.8) * effort(phase[i]) + 0.05) for i in idx] if animate else ["0.6"]
                parts.append(f'<path d="{dpath}" fill="{fill}" opacity="{op[0]}" filter="url(#glow)">{a}{anim("opacity", op) if animate else ""}</path>')
                continue
            if kind == "line":
                col = {"work": "#5a0d16", "help": "#6b3d05", "fibre": FIBRE, "tendon_line": TENDON, "sole": SOLE}.get(kind_c, BODY_LINE)
                wdt = {"sole": 1.3, "tendon_line": 0.6, "detail": 0.7}.get(kind_c, 0.45)
                opc = {"work": 0.45, "help": 0.45, "fibre": 0.55, "tendon_line": 0.5}.get(kind_c, 0.85)
                parts.append(f'<path d="{dpath}" fill="none" stroke="{col}" stroke-width="{f1(wdt)}" stroke-linecap="round" opacity="{opc}">{a}</path>')
            else:
                stroke = BODY_LINE if kind_c in ("base", "work", "help", "far") else hi
                if kind_c == "tendon":
                    stroke = TENDON_LINE
                fill = SHADE.get(fill, fill)
                parts.append(f'<path d="{dpath}" fill="{fill}" stroke="{stroke}" stroke-width="0.9" stroke-linejoin="round">{a}</path>')
        return parts

    def kit_layer(idx, animate, front):
        parts = []
        j0 = poses[idx[0]]
        for g in kit:
            is_db = g["t"] == "dumbbell"
            if is_db != front:
                continue
            if is_db:
                if animate:
                    cs = [mp.pt(g["at"], poses[i]) for i in idx]
                    c0 = cs[0]
                    moves = ";".join(f"{f1(c[0] - c0[0])} {f1(-(c[1] - c0[1]))}" for c in cs)
                    inner = "".join(dumbbell_parts(c0))
                    parts.append(f'<g>{inner}<animateTransform attributeName="transform" type="translate" values="{moves}" '
                                 f'keyTimes="{keys}" dur="{dur}" repeatCount="indefinite"/></g>')
                else:
                    parts.append("".join(dumbbell_parts(mp.pt(g["at"], j0))))
            else:
                parts.append(kit_svg(g, j0))
        return parts

    def far_dumbbell(idx, animate):
        if "hand2" not in poses[0]:
            return []
        cs = [poses[i]["hand2"] for i in idx]
        c0 = cs[0]
        inner = "".join(dumbbell_parts(c0, far=True))
        if not animate:
            return [f'<g opacity="0.7">{inner}</g>']
        moves = ";".join(f"{f1(c[0] - c0[0])} {f1(-(c[1] - c0[1]))}" for c in cs)
        return [f'<g opacity="0.7">{inner}<animateTransform attributeName="transform" type="translate" values="{moves}" '
                f'keyTimes="{keys}" dur="{dur}" repeatCount="indefinite"/></g>']

    def scene(idx, animate):
        order = ["far", "torso", "head", "leg", "shorts", "arm"]
        body = shape_svg(idx, animate)
        by_layer = {k: [] for k in order}
        for (layer, *_), svg in zip([s_ for s_ in shapes[idx[0]]], body):
            by_layer[layer].append(svg)
        glow = shape_svg(idx, animate, glow_layer=True)
        return ("".join(kit_layer(idx, animate, False)) + "".join(far_dumbbell(idx, animate)) + "".join(by_layer["far"]) +
                "".join(by_layer["torso"]) + "".join(by_layer["head"]) + "".join(by_layer["leg"]) + "".join(by_layer["shorts"]) +
                "".join(by_layer["arm"]) + f'<g style="mix-blend-mode:screen">{"".join(glow)}</g>' +
                "".join(kit_layer(idx, animate, True)))

    # dashed track of the dumbbell (where it should travel)
    track_pts = [mp.pt("hand", j) for j in poses[2:2 + s_ab + 1]]
    track = (f'<path d="{polyline(track_pts)}" fill="none" stroke="{MUTED}" stroke-width="{f1(1.1 * U)}" '
             f'stroke-dasharray="{f1(3 * U)} {f1(3 * U)}" opacity="0.55"/>')

    # bench angle: an arc from flat up to the back pad, so the most important setup point is visible
    angle_svg = ""
    if info.get("angle"):
        ang = info["angle"]
        pad = next(g for g in kit if g["t"] == "rect" and g.get("rot"))
        at = mp.place(pad["at"], poses[0])
        rr = math.radians(pad["rot"])
        vx, vy = at[0] - pad["h"] * math.sin(rr), at[1] + pad["h"] * math.cos(rr)   # underside of the pad, seat end
        r = 30
        p1 = (vx - r, vy)
        p2 = (vx - r * math.cos(math.radians(ang)), vy + r * math.sin(math.radians(ang)))
        lab = (vx - 0.66 * r * math.cos(math.radians(ang / 2)), vy + 0.66 * r * math.sin(math.radians(ang / 2)) - 0.5)
        angle_svg = (f'<path d="M{f1(vx)} {f1(-vy)} L{f1(p1[0])} {f1(-p1[1])} A{r} {r} 0 0 1 {f1(p2[0])} {f1(-p2[1])} Z" '
                     f'fill="{TEXT}" fill-opacity="0.07" stroke="{MUTED}" stroke-width="{f1(1 * U)}" stroke-opacity="0.8"/>'
                     f'<text x="{f1(lab[0])}" y="{f1(-lab[1] + 2 * U)}" font-size="{f1(11 * U)}" font-weight="700" fill="{TEXT}" '
                     f'text-anchor="middle">{ang}°</text>')

    # ---- muscle map card ----
    roles = {}
    for grp, role in info["map"].items():
        for nm in fm.GROUPS[grp]:
            roles[nm] = role
    map_cols = {"work": WORK, "work2": WORK_SOFT, "help": HELP}
    map_fill = {k: SHADE[v] for k, v in map_cols.items()}

    def map_anim(animate):
        def f(role):
            if not animate:
                return ""
            vals = [f1(0.15 + 0.75 * effort(phase[i])) for i in range(len(phase))]
            return anim("opacity", vals)
        return f

    cx0, cy0, cx1, cy1 = CARD
    crop0, crop1 = info.get("map_crop", (0, 205))   # which part of the 200-tall map to show
    mh = 164                                    # map height in pixels
    msc = min(mh / (crop1 - crop0), (cx1 - cx0 - 16) / 82)
    mx = (cx0 + cx1) / 2 - 50 * msc
    my = cy0 + 8 - crop0 * msc

    def map_body(animate):
        mdefs, mbody = fm.front_map(roles, map_cols, map_anim(animate), "mglow", map_fill, SHADE.get(fm.BASE_SHADE, fm.BASE))
        return f"<defs>{mdefs}</defs>{mbody}"

    def card(animate):
        legend = []
        ly = cy0 + 8 + mh + 22
        for k, (dot, label, bold) in enumerate(info["legend"]):
            col = {"work": WORK, "help": HELP}[dot]
            yy = ly + k * 17
            legend.append(f'<circle cx="{f1(cx0 + 14)}" cy="{f1(yy - 4)}" r="4.6" fill="{col}"/>'
                          f'<text x="{f1(cx0 + 24)}" y="{f1(yy)}" font-size="12" fill="{TEXT if bold else MUTED}" '
                          f'font-weight="{700 if bold else 400}">{label}</text>')
        return (f'<rect x="{cx0}" y="{cy0}" width="{cx1 - cx0}" height="{cy1 - cy0}" rx="12" fill="#1f1f27" stroke="#2c2c36"/>'
                f'<clipPath id="mclip"><rect x="{cx0 + 1}" y="{cy0 + 1}" width="{cx1 - cx0 - 2}" height="{f1(mh + 10)}" rx="11"/></clipPath>'
                f'<g clip-path="url(#mclip)"><g transform="translate({f1(mx)} {f1(my)}) scale({round(msc, 4)})">'
                f'{map_body(animate)}</g>'
                f'<rect x="{cx0}" y="{f1(cy0 + mh - 14)}" width="{cx1 - cx0}" height="26" fill="url(#fade)"/></g>' + "".join(legend))

    # ---- caption, bottom left: what to do in this part of the rep ----
    cap_x, cap_y = 14, 284
    cap_lines = [("down", info["down"], info["down2"]), ("bottom", info["bottom"], ""), ("up", info["up"], ""),
                 ("top", info["top"], "")]

    def caption(animate):
        out = []
        for ph, text, text2 in cap_lines:
            vis = [("1" if phase[i] == ph else "0") for i in range(len(phase))]
            op_anim = (f'<animate attributeName="opacity" values="{";".join(vis)}" keyTimes="{keys}" dur="{dur}" '
                       f'repeatCount="indefinite" calcMode="discrete"/>') if animate else ""
            start = vis[0] if animate else ("1" if ph == "bottom" else "0")
            out.append(f'<g opacity="{start}">{op_anim}<text x="{cap_x}" y="{cap_y}" font-size="14" '
                       f'font-weight="700" fill="{TEXT}">{text}</text>'
                       + (f'<text x="{cap_x}" y="{cap_y - 17}" font-size="12" fill="{MUTED}">{text2}</text>' if text2 else "")
                       + "</g>")
        return "".join(out)

    defs = (f'<defs>{shade_defs()}<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">'
            f'<feGaussianBlur stdDeviation="{f1(3.2 * U)}"/></filter>'
            f'<filter id="mglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4"/></filter>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f1f27" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#1f1f27"/></linearGradient>'
            f'<radialGradient id="spot" cx="32%" cy="48%" r="62%"><stop offset="0" stop-color="#25252d"/>'
            f'<stop offset="1" stop-color="{BG}"/></radialGradient></defs>')
    floor_y = ty
    bg = (f'<rect width="{W}" height="{H}" fill="url(#spot)"/>'
          f'<line x1="0" y1="{f1(floor_y)}" x2="{STAGE[2]}" y2="{f1(floor_y)}" stroke="#2c2c34" stroke-width="2"/>')
    world = lambda inner: f'<g transform="translate({f1(tx)} {f1(ty)}) scale({round(s, 4)})">{inner}</g>'  # noqa: E731
    shadow = f'<ellipse cx="{f1(tx + s * (x0 + x1) / 2)}" cy="{f1(floor_y + 1)}" rx="{f1(s * (x1 - x0) * 0.36)}" ry="3" fill="#000" opacity="0.35"/>'
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{name}: how it moves and which muscles work" font-family="Instrument Sans, Helvetica, Arial, sans-serif">'
            f'<title>{name}</title>{defs}{bg}{shadow}')
    all_idx = list(range(len(samples)))
    moving = head + world(track + scene(all_idx, True) + angle_svg) + card(True) + caption(True) + "</svg>"
    bottom = samples.index(1.0)
    still = head + world(track + scene([bottom], False) + angle_svg) + card(False) + caption(False) + "</svg>"
    return moving, still


def main():
    data = json.load(open(os.path.join(ROOT, "src", "data", "exercises.json"), encoding="utf-8"))
    names = {e["slug"]: e["name"] for e in data}
    want = sys.argv[1:] or sorted(MUSCLES)
    out_dir = os.path.join(ROOT, "public", "exercises", "v2")
    os.makedirs(out_dir, exist_ok=True)
    for slug in want:
        moving, still = build(slug, names[slug])
        for nm, svg in ((slug, moving), (slug + "-still", still)):
            with open(os.path.join(out_dir, nm + ".svg"), "w", encoding="utf-8") as f:
                f.write(svg)
        print(slug, f"{len(moving) // 1024} KB moving, {len(still) // 1024} KB still")


if __name__ == "__main__":
    main()
