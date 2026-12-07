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
from muscles import MUSCLES  # noqa: E402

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

# Seconds, as in make_pictures.py (Coaching Rules: 2 to 3 seconds down).
LOWER, LIFT, HOLD_A, HOLD_B = 2.5, 1.2, 0.5, 0.6
STEPS_DOWN, STEPS_UP = 8, 5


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
    # glutes sit under the shorts; drawn over them (like an x-ray) only in exercises where they work
    back_thigh = bend_side(hip, j["knee"], j["ankle"], (-fwd[0], -fwd[1]))
    Th, LT = limb_frame(hip, j["knee"], back_thigh)
    # a rounded muscle behind the hip joint, halfway between the back of the torso and the back of the thigh
    bk = unit(add((-fwd[0], -fwd[1]), Th.n))
    along = (-bk[1], bk[0])
    c = add(hip, mul(bk, 7.0))
    gl = []
    for k in range(12):
        t = 2 * math.pi * k / 12
        gl.append(add(c, add(mul(along, 8.0 * math.cos(t)), mul(bk, (5.8 if math.sin(t) > 0 else 5.4) * math.sin(t)))))
    out.append(("glute", "glute", "fill", smooth(gl), "muscle:glute"))
    for q in (-0.6, -0.3, 0.0, 0.3, 0.6):
        a0 = add(c, add(mul(along, 6.8 * q - 2.6), mul(bk, 4.2 * (1 - abs(q)) - 0.6)))
        b0 = add(c, add(mul(along, 6.8 * q + 2.6), mul(bk, -2.8 - 1.2 * (1 - abs(q)))))
        out.append(("glute", "glute_line", "line", polyline([a0, b0]), "fibre:glute"))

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
GHOST = 0.72   # held weights are a little see-through so the working muscle shows behind them


def hexagon(cx, cy, r):
    return "M" + " L".join(f"{f1(cx + r * math.cos(math.radians(30 + 60 * i)))} {f1(cy + r * math.sin(math.radians(30 + 60 * i)))}"
                           for i in range(6)) + "Z"


def round_kit(t, x, y, far=False, r=None):
    """A piece of kit seen end-on, centred on (x, y) in SVG units (y already flipped)."""
    if t == "dumbbell":
        sh = 0.5 if far else GHOST
        return (f'<path d="{hexagon(x - 4.2, y - 2.4, 9.6)}" fill="{PLATE}" stroke="{PLATE_EDGE}" stroke-width="1" opacity="{sh}"/>'
                f'<line x1="{f1(x - 4.2)}" y1="{f1(y - 2.4)}" x2="{f1(x)}" y2="{f1(y)}" stroke="{STEEL_DARK}" stroke-width="3.4" stroke-linecap="round"/>'
                f'<path d="{hexagon(x, y, 9.6)}" fill="{PLATE}" stroke="{PLATE_EDGE}" stroke-width="1.2" opacity="{sh}"/>'
                f'<path d="{hexagon(x, y, 6.2)}" fill="none" stroke="{PLATE_EDGE}" stroke-width="0.8" opacity="{sh}"/>'
                f'<circle cx="{f1(x)}" cy="{f1(y)}" r="2.2" fill="{STEEL}" opacity="{sh}"/>')
    if t == "plate":  # barbell seen end-on: the plate, a collar and the bar end
        R = r or 21
        return (f'<g opacity="{GHOST}"><circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(R)}" fill="{PLATE}" stroke="{PLATE_EDGE}" stroke-width="1.4"/>'
                f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(R * 0.78)}" fill="none" stroke="{PLATE_EDGE}" stroke-width="0.8"/>'
                f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(R * 0.3)}" fill="#1c1d22" stroke="{PLATE_EDGE}" stroke-width="0.8"/></g>'
                f'<circle cx="{f1(x)}" cy="{f1(y)}" r="3.4" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="0.8"/>')
    if t == "handle":
        return (f'<circle cx="{f1(x)}" cy="{f1(y)}" r="4.4" fill="none" stroke="{STEEL}" stroke-width="2.2"/>'
                f'<circle cx="{f1(x)}" cy="{f1(y)}" r="1.6" fill="{STEEL_DARK}"/>')
    if t == "bar":
        return f'<circle cx="{f1(x)}" cy="{f1(y)}" r="3.6" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="0.8"/>'
    if t == "roller":
        R = r or 7
        return (f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(R)}" fill="{PAD}" stroke="{PAD_HI}" stroke-width="1.2"/>'
                f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{f1(R * 0.35)}" fill="{STEEL_DARK}"/>')
    raise ValueError(t)


def rect_svg(x, y, w, h, r):
    return (f'<rect x="0" y="{f1(-h)}" width="{f1(w)}" height="{f1(h)}" rx="3.2" fill="{PAD}" stroke="{PAD_HI}" stroke-width="1" '
            f'transform="rotate({f1(-r)})"/>'
            f'<line x1="2.5" y1="{f1(-h + 1.6)}" x2="{f1(w - 2.5)}" y2="{f1(-h + 1.6)}" stroke="{PAD_HI}" stroke-width="0.8" '
            f'stroke-dasharray="2 1.6" transform="rotate({f1(-r)})"/>')


# ---------- text ----------
_FONTS = {}


def text_width(text, size, bold):
    """Width in pixels, so captions can be checked to fit."""
    from PIL import ImageFont
    key = (size, bold)
    if key not in _FONTS:
        name = "InstrumentSans-Bold.ttf" if bold else "InstrumentSans-Regular.ttf"
        _FONTS[key] = ImageFont.truetype(os.path.join(ROOT, "src", "assets", "pdf", name), size)
    return _FONTS[key].getlength(text)


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


LINE_OF = {"quad_line": "quad", "ham_line": "ham", "calf_line": "calf", "bi_line": "biceps", "tri_line": "triceps",
           "fore_line": "brachiorad", "pec_line": "pec", "delt_line": "front_delt", "obl_line": "oblique", "glute_line": "glute"}


# ---------- building the picture ----------
W, H = 400, 300
STAGE = (6, 8, 256, 252)        # x0, y0, x1, y1 for the moving figure
CARD = (262, 10, 392, 250)      # muscle map card (kept clear of the Play button, bottom right)
CAP_X, CAP_Y = 14, 284


def timeline(spec):
    """Samples (0 = pose a, 1 = pose b), their times and which part of the rep each is."""
    if spec.get("hold"):
        return [0.0, 0.0], [0.0, 3.0], ["hold", "hold"], "0;1", "3s"
    down_first = spec.get("lower", "ab") == "ab"
    t_ab, t_ba = (LOWER, LIFT) if down_first else (LIFT, LOWER)
    s_ab, s_ba = (STEPS_DOWN, STEPS_UP) if down_first else (STEPS_UP, STEPS_DOWN)
    samples, times, phase = [0.0, 0.0], [0.0, HOLD_A], ["a", "a"]
    t = HOLD_A
    for i in range(1, s_ab + 1):
        samples.append(ease(i / s_ab))
        times.append(t + t_ab * i / s_ab)
        phase.append("lower" if down_first else "lift")
    t += t_ab + HOLD_B
    samples.append(1.0)
    times.append(t)
    phase.append("b")
    for i in range(1, s_ba + 1):
        samples.append(ease(1 - i / s_ba))
        times.append(t + t_ba * i / s_ba)
        phase.append("lift" if down_first else "lower")
    total = times[-1]
    keys = ";".join(("%.4f" % (x / total)).rstrip("0").rstrip(".") if i < len(times) - 1 else "1" for i, x in enumerate(times))
    return samples, times, phase, keys, f"{round(total, 2)}s"


EFFORT = {"a": 0.25, "lower": 0.55, "b": 0.75, "lift": 1.0, "hold": 0.85}


class Pic:
    """Shared parts of one picture: timing, colours, card and captions."""

    def __init__(self, slug, name):
        self.slug, self.name = slug, name
        self.spec = POSES[slug]
        self.info = MUSCLES[slug]
        self.samples, self.times, self.phase, self.keys, self.dur = timeline(self.spec)

    def anim(self, attr, values, extra=""):
        if len(set(values)) == 1:
            return ""
        return (f'<animate attributeName="{attr}" values="{";".join(values)}" keyTimes="{self.keys}" dur="{self.dur}" '
                f'repeatCount="indefinite"{extra}/>')

    def glow_values(self, k_work=0.8, base=0.05):
        if self.spec.get("hold"):
            return None
        return [f1(k_work * EFFORT[p] + base) for p in self.phase]

    def map_anim(self, animate):
        def f(role):
            if not animate:
                return ""
            if self.spec.get("hold"):
                return '<animate attributeName="opacity" values="0.45;0.9;0.45" dur="3s" repeatCount="indefinite"/>'
            return self.anim("opacity", [f1(0.15 + 0.75 * EFFORT[p]) for p in self.phase])
        return f

    # ---- the card: muscle map(s) and legend ----
    def card(self, animate, with_map=True):
        info = self.info
        cx0, cy0, cx1, cy1 = CARD
        legend = []
        n = len(info["legend"])
        if with_map:
            mh = 164
            ly = cy0 + 8 + mh + 22
            top = cy0
        else:
            mh = 0
            top = cy0
            ly = cy0 + 26
            cy1 = cy0 + 18 + 17 * n
        for k, (dot, label, bold) in enumerate(info["legend"]):
            col = {"work": WORK, "work2": WORK_SOFT, "help": HELP}[dot]
            yy = ly + k * 17
            assert text_width(label, 12, bold) <= cx1 - cx0 - 26, (self.slug, label, text_width(label, 12, bold))
            legend.append(f'<circle cx="{f1(cx0 + 12.5)}" cy="{f1(yy - 4)}" r="4.6" fill="{col}"/>'
                          f'<text x="{f1(cx0 + 22)}" y="{f1(yy)}" font-size="12" fill="{TEXT if bold else MUTED}" '
                          f'font-weight="{700 if bold else 400}">{esc(label)}</text>')
        out = [f'<rect x="{cx0}" y="{top}" width="{cx1 - cx0}" height="{cy1 - top}" rx="12" fill="#1f1f27" stroke="#2c2c36"/>']
        if with_map:
            maps = info["maps"]
            cols = {"work": WORK, "work2": WORK_SOFT, "help": HELP}
            fills = {k: SHADE[v] for k, v in cols.items()}
            gap = 4
            slot = (cx1 - cx0 - 12 - gap * (len(maps) - 1)) / len(maps)
            for i, (view, (c0, c1), groups) in enumerate(maps):
                roles = {}
                for grp, role in groups.items():
                    for nm in fm.GROUPS[view][grp]:
                        roles[nm] = role
                # width of the body inside the crop, so the map fills its slot
                legs_only = c0 > 85
                pts = [p for nm_, ps in fm.SHAPES[view] if not (legs_only and nm_ in fm.ARM) for p in ps if c0 - 2 <= p[1] <= c1 + 2]
                xs = [p[0] for p in pts] + [100 - p[0] for p in pts]
                bw = max(xs) - min(xs) + 6
                msc = min(mh / (c1 - c0), slot / bw)
                sx0 = cx0 + 6 + i * (slot + gap)
                mx = sx0 + slot / 2 - 50 * msc
                my = cy0 + 8 + (mh - (c1 - c0) * msc) / 2 - c0 * msc
                cid = f"mclip{i}"
                mdefs, mbody = fm.body_map(view, roles, cols, self.map_anim(animate), "mglow", fills, SHADE.get(fm.BASE_SHADE, fm.BASE), crop=(c0, c1))
                out.append(f'<defs>{mdefs}<clipPath id="{cid}"><rect x="{f1(sx0)}" y="{f1(max(cy0 + 1, my + c0 * msc))}" width="{f1(slot)}" height="{f1(min(mh + 10, (c1 - c0) * msc))}" rx="10"/></clipPath></defs>'
                           f'<g clip-path="url(#{cid})"><g transform="translate({f1(mx)} {f1(my)}) scale({round(msc, 4)})">{mbody}</g>'
                           + (f'<rect x="{f1(sx0)}" y="{f1(my + c1 * msc - 22)}" width="{f1(slot)}" height="23" fill="url(#fade)"/>' if c1 < 196 else "")
                           + "</g>")
        return "".join(out) + "".join(legend)

    # ---- caption, bottom left: what to do in this part of the rep ----
    def caption(self, animate):
        info = self.info
        if self.spec.get("hold"):
            parts = [("hold", info["hold"], info.get("hold2", ""))]
        else:
            parts = [(ph, info[ph], info.get(ph + "2", "")) for ph in ("a", "lower", "b", "lift")]
        out = []
        for ph, text, text2 in parts:
            assert text_width(text, 14, True) <= 244, (self.slug, text, text_width(text, 14, True))
            assert not text2 or text_width(text2, 12, False) <= 244, (self.slug, text2)
            vis = [("1" if p == ph else "0") for p in self.phase]
            op_anim = (f'<animate attributeName="opacity" values="{";".join(vis)}" keyTimes="{self.keys}" dur="{self.dur}" '
                       f'repeatCount="indefinite" calcMode="discrete"/>') if animate and len(set(vis)) > 1 else ""
            start = vis[0] if animate else ("1" if ph in ("b", "hold") else "0")
            out.append(f'<g opacity="{start}">{op_anim}<text x="{CAP_X}" y="{CAP_Y}" font-size="14" '
                       f'font-weight="700" fill="{TEXT}">{esc(text)}</text>'
                       + (f'<text x="{CAP_X}" y="{CAP_Y - 17}" font-size="12" fill="{MUTED}">{esc(text2)}</text>' if text2 else "")
                       + "</g>")
        return "".join(out)

    def defs(self, U):
        return (f'<defs>{shade_defs()}<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">'
                f'<feGaussianBlur stdDeviation="{f1(3.2 * U)}"/></filter>'
                f'<filter id="mglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.4"/></filter>'
                f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f1f27" stop-opacity="0"/>'
                f'<stop offset="1" stop-color="#1f1f27"/></linearGradient>'
                f'<radialGradient id="spot" cx="32%" cy="48%" r="62%"><stop offset="0" stop-color="#25252d"/>'
                f'<stop offset="1" stop-color="{BG}"/></radialGradient></defs>')

    def head(self, U, floor_y):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
                f'aria-label="{esc(self.name)}: how it moves and which muscles work" font-family="Instrument Sans, Helvetica, Arial, sans-serif">'
                f'<title>{esc(self.name)}</title>{self.defs(U)}<rect width="{W}" height="{H}" fill="url(#spot)"/>'
                + (f'<line x1="0" y1="{f1(floor_y)}" x2="{STAGE[2]}" y2="{f1(floor_y)}" stroke="#2c2c34" stroke-width="2"/>'
                   if floor_y is not None else ""))


def fit(xs, ys, floor=True):
    """Scale and offset that put world points (y up) into the stage, floor on the stage bottom."""
    x0, x1, y0, y1 = min(xs) - 4, max(xs) + 4, min(ys), max(ys) + 4
    s = min((STAGE[2] - STAGE[0]) / (x1 - x0), (STAGE[3] - STAGE[1]) / (y1 - y0))
    tx = STAGE[0] + ((STAGE[2] - STAGE[0]) - s * (x1 - x0)) / 2 - s * x0
    ty = STAGE[3] + s * y0 if floor else STAGE[1] + ((STAGE[3] - STAGE[1]) - s * (y1 - y0)) / 2 + s * y1
    return s, tx, ty, (x0, x1)


def build(slug, name):
    if POSES[slug].get("view") == "front":
        return build_flat(slug, name)
    P = Pic(slug, name)
    spec, info = P.spec, P.info
    A = spec["a"]
    B = A if spec.get("hold") else spec["b"]
    samples, phase = P.samples, P.phase
    poses = [mp.solve({k: lerp(A[k], B.get(k, A[k]), s) for k in A}, "side") for s in samples]
    shapes = [body_shapes(j) for j in poses]
    kit = spec.get("kit", [])
    work, help_, work2 = set(info["work"]), set(info.get("help", [])), set(info.get("work2", []))

    # ---- frame: everything that appears in any frame ----
    xs, ys = [], [0.0]
    for sh_list in shapes:
        for _, nm, kind, dpath, _ in sh_list:
            if kind != "fill" or (nm == "glute" and "glute" not in work | help_):
                continue
            nums = [float(v) for v in dpath.replace("M", " ").replace("C", " ").replace("L", " ").replace("Z", " ").split()]
            xs += nums[0::2]
            ys += [-v for v in nums[1::2]]
    for j in poses:
        for g in kit:
            for tag, a in mp.kit_shapes(g, j):
                if tag == "circle":
                    r = a["r"] + (2 if g["t"] != "dumbbell" else 4)
                    xs += [a["cx"] - r - 5, a["cx"] + r]
                    ys += [a["cy"] - r, a["cy"] + r + 3]
                elif tag == "line":
                    xs += [a["x1"], a["x2"]]
                    ys += [a["y1"], a["y2"]]
                else:
                    for p in [(0, 0), (a["w"], 0), (a["w"], a["h"]), (0, a["h"])]:
                        q = add((a["x"], a["y"]), rot(p, a["rot"]))
                        xs.append(q[0])
                        ys.append(q[1])
    floor = spec.get("floor", True)
    if not floor:
        ys.remove(0.0)
    s, tx, ty, (x0, x1) = fit(xs, ys, floor)
    U = 1 / s

    def colours(nm, role):
        m = role.split(":")[1] if role.startswith(("muscle:", "fibre:")) else LINE_OF.get(nm, nm)
        if m in work:
            return ("work", WORK, WORK_HI)
        if m in work2:
            return ("work", WORK_SOFT, WORK_HI)
        if m in help_:
            return ("help", HELP, HELP_HI)
        if role.startswith("muscle:"):
            return ("base", BODY, BODY_HI)
        if role.startswith("fibre:"):
            return ("fibre", FIBRE, FIBRE)
        return {"base": ("base", BODY, BODY_HI), "base_hi": ("base", "#835b5b", BODY_HI), "far": ("far", FAR_BODY, FAR_BODY),
                "tendon": ("tendon", TENDON, TENDON_LINE), "fibre": ("fibre", FIBRE, FIBRE),
                "shorts": ("shorts", SHORTS, SHORTS_EDGE), "shoe": ("shoe", SHOE, "#2c2e36"), "detail": ("detail", BODY_LINE, BODY_LINE),
                "tendon_line": ("tendon_line", TENDON, TENDON), "sole": ("sole", SOLE, SOLE)}[role]

    def shape_svg(idx, animate, glow_layer=False):
        parts = []
        base = shapes[idx[0]]
        glow_vals = P.glow_values()
        for si, (layer, nm, kind, dpath, role) in enumerate(base):
            if nm in ("glute", "glute_line") and "glute" not in work | help_:
                parts.append("")
                continue
            kind_c, fill, hi = colours(nm, role)
            series = [shapes[i][si][3] for i in idx] if animate else [dpath]
            a = P.anim("d", series) if animate else ""
            if glow_layer:
                if kind_c not in ("work", "help") or kind != "fill":
                    continue
                k = 0.3 if kind_c == "help" else 0.8
                if animate and glow_vals:
                    op = [f1(k * EFFORT[phase[i]] + 0.05) for i in idx]
                    oa = P.anim("opacity", op)
                elif animate:
                    op, oa = ["0.6"], '<animate attributeName="opacity" values="0.35;0.75;0.35" dur="3s" repeatCount="indefinite"/>'
                else:
                    op, oa = ["0.6"], ""
                parts.append(f'<path d="{dpath}" fill="{fill}" opacity="{op[0]}" filter="url(#glow)">{a}{oa}</path>')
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
                parts.append(f'<path d="{dpath}" fill="{SHADE.get(fill, fill)}" stroke="{stroke}" stroke-width="0.9" stroke-linejoin="round">{a}</path>')
        return parts

    def moving_group(inner, cs, animate):
        """Wrap kit drawn at cs[0] so it follows cs in every frame."""
        if not animate or max(abs(c[0] - cs[0][0]) + abs(c[1] - cs[0][1]) for c in cs) < 0.05:
            return inner
        moves = ";".join(f"{f1(c[0] - cs[0][0])} {f1(-(c[1] - cs[0][1]))}" for c in cs)
        return (f'<g>{inner}<animateTransform attributeName="transform" type="translate" values="{moves}" '
                f'keyTimes="{P.keys}" dur="{P.dur}" repeatCount="indefinite"/></g>')

    def kit_layer(idx, animate, front):
        parts = []
        frames = [poses[i] for i in idx]
        for g in kit:
            if mp.in_front(g) != front:
                continue
            t = g["t"]
            if t in ("dumbbell", "plate", "handle", "bar", "roller"):
                cs = [mp.pt(g["at"], j) for j in frames]
                if t == "dumbbell" and g["at"] == "hand" and "hand2" in frames[0] and not front:
                    pass
                parts.append(moving_group(round_kit(t, cs[0][0], -cs[0][1], r=g.get("r")), cs, animate))
            elif t in ("link", "cable"):
                ends = [(mp.pt(g["from"], j), mp.pt(g["to"], j)) for j in frames]
                (a0, b0) = ends[0]
                anims = ""
                if animate:
                    for k, get in (("x1", lambda e: e[0][0]), ("y1", lambda e: -e[0][1]), ("x2", lambda e: e[1][0]), ("y2", lambda e: -e[1][1])):
                        vals = [get(e) for e in ends]
                        if max(vals) - min(vals) > 0.05:
                            anims += P.anim(k, [f1(v) for v in vals])
                if t == "cable":
                    parts.append(f'<line x1="{f1(a0[0])}" y1="{f1(-a0[1])}" x2="{f1(b0[0])}" y2="{f1(-b0[1])}" stroke="{STEEL}" '
                                 f'stroke-width="1.3" stroke-linecap="round">{anims}</line>'
                                 f'<circle cx="{f1(b0[0])}" cy="{f1(-b0[1])}" r="4.6" fill="{PAD}" stroke="{STEEL}" stroke-width="1.6"/>')
                else:
                    parts.append(f'<line x1="{f1(a0[0])}" y1="{f1(-a0[1])}" x2="{f1(b0[0])}" y2="{f1(-b0[1])}" stroke="{FRAME}" '
                                 f'stroke-width="{f1(g.get("w", 4))}" stroke-linecap="round">{anims}</line>')
            elif t == "rect":
                cs = [mp.place(g["at"], j) for j in frames]
                inner = rect_svg(0, 0, g["w"], g["h"], g.get("rot", 0))
                if animate and max(abs(c[0] - cs[0][0]) + abs(c[1] - cs[0][1]) for c in cs) > 0.05:
                    moves = ";".join(f"{f1(c[0])} {f1(-c[1])}" for c in cs)
                    parts.append(f'<g transform="translate({f1(cs[0][0])} {f1(-cs[0][1])})">{inner}<animateTransform attributeName="transform" '
                                 f'type="translate" values="{moves}" keyTimes="{P.keys}" dur="{P.dur}" repeatCount="indefinite"/></g>')
                else:
                    parts.append(f'<g transform="translate({f1(cs[0][0])} {f1(-cs[0][1])})">{inner}</g>')
        # far dumbbell in the far hand, behind the body
        if not front and "hand2" in frames[0]:
            for g in kit:
                if g["t"] == "dumbbell" and g["at"] == "hand":
                    cs = [j["hand2"] for j in frames]
                    parts.append(f'<g opacity="0.7">{moving_group(round_kit("dumbbell", cs[0][0], -cs[0][1], far=True), cs, animate)}</g>')
        return parts

    def scene(idx, animate):
        order = ["far", "torso", "head", "leg", "shorts", "glute", "arm"]
        body = shape_svg(idx, animate)
        by_layer = {k: [] for k in order}
        for (layer, *_), svg in zip(shapes[idx[0]], body):
            by_layer[layer].append(svg)
        glow = shape_svg(idx, animate, glow_layer=True)
        return ("".join(kit_layer(idx, animate, False)) + "".join("".join(by_layer[k]) for k in order) +
                f'<g style="mix-blend-mode:screen">{"".join(glow)}</g>' + "".join(kit_layer(idx, animate, True)))

    # dashed track of the hand (where the weight should travel)
    track = ""
    if not spec.get("hold") and info.get("track", True):
        b_i = samples.index(1.0)
        track_pts = [mp.pt("hand", j) for j in poses[1:b_i + 1]]
        if length(sub(track_pts[0], track_pts[-1])) > 6:
            track = (f'<path d="{polyline(track_pts)}" fill="none" stroke="{MUTED}" stroke-width="{f1(1.1 * U)}" '
                     f'stroke-dasharray="{f1(3 * U)} {f1(3 * U)}" opacity="0.5"/>')

    # setup angle marker (incline bench)
    angle_svg = ""
    if info.get("angle"):
        ang = info["angle"]
        pad = next(g for g in kit if g["t"] == "rect" and g.get("rot"))
        at = mp.place(pad["at"], poses[0])
        rr = math.radians(pad["rot"])
        vx, vy = at[0] - pad["h"] * math.sin(rr), at[1] + pad["h"] * math.cos(rr)
        r = 30
        p1 = (vx - r, vy)
        p2 = (vx - r * math.cos(math.radians(ang)), vy + r * math.sin(math.radians(ang)))
        lab = (vx - 0.66 * r * math.cos(math.radians(ang / 2)), vy + 0.66 * r * math.sin(math.radians(ang / 2)) - 0.5)
        angle_svg = (f'<path d="M{f1(vx)} {f1(-vy)} L{f1(p1[0])} {f1(-p1[1])} A{r} {r} 0 0 1 {f1(p2[0])} {f1(-p2[1])} Z" '
                     f'fill="{TEXT}" fill-opacity="0.07" stroke="{MUTED}" stroke-width="{f1(1 * U)}" stroke-opacity="0.8"/>'
                     f'<text x="{f1(lab[0])}" y="{f1(-lab[1] + 2 * U)}" font-size="{f1(11 * U)}" font-weight="700" fill="{TEXT}" '
                     f'text-anchor="middle">{ang}°</text>')

    floor_y = ty if floor else None
    shadow = (f'<ellipse cx="{f1(tx + s * (x0 + x1) / 2)}" cy="{f1(ty + 1)}" rx="{f1(s * (x1 - x0) * 0.36)}" ry="3" fill="#000" opacity="0.35"/>'
              if floor else "")
    world = lambda inner: f'<g transform="translate({f1(tx)} {f1(ty)}) scale({round(s, 4)})">{inner}</g>'  # noqa: E731
    head = P.head(U, floor_y) + shadow
    all_idx = list(range(len(samples)))
    moving = head + world(track + scene(all_idx, True) + angle_svg) + P.card(True) + P.caption(True) + "</svg>"
    show = samples.index(1.0) if not spec.get("hold") else 0
    still = head + world(track + scene([show], False) + angle_svg) + P.card(False) + P.caption(False) + "</svg>"
    return moving, still


def build_flat(slug, name):
    """Front or back view (lateral raise, cable fly, rear delt fly): the muscle map figure itself moves its arms."""
    P = Pic(slug, name)
    spec, info = P.spec, P.info
    view = info.get("view", "front")
    A, B = spec["a"], spec["b"]
    poses = [mp.solve({k: lerp(A[k], B.get(k, A[k]), s) for k in A}, "front") for s in P.samples]
    rest = math.degrees(math.atan2(fm.HAND_REST[1] - fm.SHOULDER_PIVOT[1], fm.HAND_REST[0] - fm.SHOULDER_PIVOT[0]))

    def arm_angle(j):
        v = sub(j["ha-1"], j["sh-1"])
        a = math.degrees(math.atan2(-v[1], v[0])) - rest
        return (a + 180) % 360 - 180

    # turn the arm smoothly from where it is in pose a to pose b (going via the hand positions makes it jump)
    a_a = info.get("angle_a", arm_angle(poses[0]))
    a_b = info.get("angle_b", arm_angle(poses[P.samples.index(1.0)]))
    angles = [a_a + (a_b - a_a) * s for s in P.samples]
    delt_k = info.get("delt_follow", 0.35)
    px, py = fm.SHOULDER_PIVOT
    arm_anim = (
        f'<animateTransform attributeName="transform" type="rotate" values="{";".join(f"{f1(a)} {px} {py}" for a in angles)}" '
        f'keyTimes="{P.keys}" dur="{P.dur}" repeatCount="indefinite"/>')
    delt_anim = (f'<animateTransform attributeName="transform" type="rotate" '
                 f'values="{";".join(f"{f1(a * delt_k)} {px} {py - 6}" for a in angles)}" '
                 f'keyTimes="{P.keys}" dur="{P.dur}" repeatCount="indefinite"/>')
    hx, hy = fm.HAND_REST
    held = ""
    if info.get("held") == "dumbbell":
        held = round_kit("dumbbell", hx, hy + 3)
    elif info.get("held") == "handle":
        held = round_kit("handle", hx, hy + 2)

    roles = {}
    for grp, role in info["figure"].items():
        for nm in fm.GROUPS[view][grp]:
            roles[nm] = role
    cols = {"work": WORK, "work2": WORK_SOFT, "help": HELP}
    fills = {k: SHADE[v] for k, v in cols.items()}

    # cables: from each hand to a pulley (map units). Hands per frame, both sides.
    pulleys = info.get("pulleys")  # [(x, y) for the left-hand cable]; the right one is mirrored
    hands = [fm.arm_hand(a) for a in angles]

    def figure(idx, animate):
        behind = view == "back"
        if animate:
            arm = {"anim": arm_anim, "delt": delt_anim, "held": held, "behind": behind}
        else:  # still: the arm where it is in this frame
            a0 = angles[idx[0]]
            arm = {"held": held, "behind": behind, "attr": f' transform="rotate({f1(a0)} {px} {py})"',
                   "delt_attr": f' transform="rotate({f1(a0 * delt_k)} {px} {py - 6})"'}
        return fm.body_map(view, roles, cols, P.map_anim(animate), "glow2", fills, SHADE.get(fm.BASE_SHADE, fm.BASE), arm=arm)

    def cables(idx, animate):
        if not pulleys:
            return ""
        out = []
        (qx, qy), cross = pulleys, info.get("cross", False)
        for side in (1, -1):
            pts = []
            for i in idx:
                h = hands[i]
                hxx = h[0] if side == 1 else 100 - h[0]
                pts.append((hxx, h[1]))
            # pulley on the same side, or the other side when the cables cross (rear delt fly)
            pxx = qx if (side == 1) != cross else 100 - qx
            a0 = pts[0]
            anims = ""
            if animate:
                anims = P.anim("x1", [f1(p[0]) for p in pts]) + P.anim("y1", [f1(p[1]) for p in pts])
            out.append(f'<line x1="{f1(a0[0])}" y1="{f1(a0[1])}" x2="{f1(pxx)}" y2="{f1(qy)}" stroke="{STEEL}" stroke-width="1.1" '
                       f'stroke-linecap="round">{anims}</line>'
                       f'<circle cx="{f1(pxx)}" cy="{f1(qy)}" r="4.4" fill="{PAD}" stroke="{STEEL}" stroke-width="1.4"/>')
        posts = "".join(f'<line x1="{f1(x)}" y1="{f1(qy - 10)}" x2="{f1(x)}" y2="200" stroke="{FRAME}" stroke-width="4" stroke-linecap="round"/>'
                        for x in (qx - 6, 106 - qx))
        return posts, "".join(out)

    # how big: arms at their widest
    xs, ys = [0, 100], [0, 200]
    for h in hands:
        xs += [h[0] - 12, 100 - h[0] + 12]
        ys += [h[1] - 12, h[1] + 12]
    if pulleys:
        xs += [pulleys[0] - 10, 110 - pulleys[0]]
        ys += [pulleys[1] - 14]
    # map units are y down; fit() wants y up, so flip
    s, tx, ty, (x0, x1) = fit(xs, [200 - y for y in ys], True)
    U = 1 / s
    world = lambda inner: f'<g transform="translate({f1(tx)} {f1(ty - 200 * s)}) scale({round(s, 4)})">{inner}</g>'  # noqa: E731
    shadow = f'<ellipse cx="{f1(tx + 50 * s)}" cy="{f1(ty + 1)}" rx="{f1(30 * s)}" ry="3" fill="#000" opacity="0.35"/>'
    head = P.head(U, ty) + shadow
    all_idx = list(range(len(P.samples)))
    show = P.samples.index(1.0)

    def assemble(idx, animate):
        mdefs, mbody = figure(idx, animate)
        cab = cables(idx, animate)
        posts, lines = cab if cab else ("", "")
        behind = info.get("cables_behind", False)
        inner = f"<defs>{mdefs}</defs>{posts}" + (lines + mbody if behind else mbody + lines)
        return world(inner)

    moving = head + assemble(all_idx, True) + P.card(True, with_map=False) + P.caption(True) + "</svg>"
    still = head + assemble([show], False) + P.card(False, with_map=False) + P.caption(False) + "</svg>"
    # the glow filter for the figure is in map units
    moving = moving.replace("</defs>", '<filter id="glow2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter></defs>', 1)
    still = still.replace("</defs>", '<filter id="glow2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter></defs>', 1)
    return moving, still


def embed_font(svg):
    """Pictures load as <img>, which can't use the page's fonts, so each file carries a tiny Instrument Sans
    (only the letters it uses). Same look on every phone. Font licence: src/assets/pdf/OFL.txt."""
    import base64
    import io
    import re
    from fontTools import subset
    from fontTools.ttLib import TTFont
    texts = re.findall(r"<text[^>]*>([^<]*)</text>", svg)
    chars = set("".join(texts).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")) | {" "}
    faces = []
    for weight, fname in ((400, "InstrumentSans-Regular.ttf"), (700, "InstrumentSans-Bold.ttf")):
        f = TTFont(os.path.join(ROOT, "src", "assets", "pdf", fname))
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern"]
        opts.name_IDs = []
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars)))
        sub.subset(f)
        buf = io.BytesIO()
        f.flavor = "woff2"
        f.save(buf)
        faces.append(f"@font-face{{font-family:IS;font-weight:{weight};src:url(data:font/woff2;base64,"
                     f"{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")
    svg = svg.replace('font-family="Instrument Sans, Helvetica, Arial, sans-serif">',
                      'font-family="IS, Helvetica, Arial, sans-serif">', 1)
    return svg.replace("<defs>", f"<style>{''.join(faces)}</style><defs>", 1)


def main():
    data = json.load(open(os.path.join(ROOT, "src", "data", "exercises.json"), encoding="utf-8"))
    names = {e["slug"]: e["name"] for e in data}
    want = sys.argv[1:] or sorted(MUSCLES)
    out_dir = os.path.join(ROOT, "public", "exercises")
    os.makedirs(out_dir, exist_ok=True)
    for slug in want:
        moving, still = (embed_font(x) for x in build(slug, names[slug]))
        for nm, svg in ((slug, moving), (slug + "-still", still)):
            with open(os.path.join(out_dir, nm + ".svg"), "w", encoding="utf-8") as f:
                f.write(svg)
        print(slug, f"{len(moving) // 1024} KB moving, {len(still) // 1024} KB still")


if __name__ == "__main__":
    main()
