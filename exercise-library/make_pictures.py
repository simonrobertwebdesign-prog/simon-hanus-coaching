"""Draw every exercise in the library as an animated picture.

    python3 exercise-library/make_pictures.py              # all exercises
    python3 exercise-library/make_pictures.py bench-press  # just one

Reads the names from src/data/exercises.json and the poses from exercise-library/poses.py, and
writes public/exercises/<slug>.svg (plus <slug>-still.svg). Each picture shows a figure moving from the start pose to the
finish pose and back, with the lowering taking 2.5 seconds (Coaching Rules: 2 to 3 seconds down).
<slug>-still.svg shows the start pose faint and the finish pose solid. The app shows the still one
to phones set to "reduce motion" and when someone taps Pause.
Plain Python 3, nothing to install.

How a pose works: it says where the hip is, how far the body leans, and where the hands and feet
go. Elbows and knees are worked out from the bone lengths, so a pose needs only a few numbers and
limbs never stretch. Units are centimetres, side view, facing right, y up from the floor.
EXERCISE-LIBRARY.md explains how to add an exercise.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from poses import POSES  # noqa: E402

# Body, about 176 cm tall.
TORSO, NECK, HEAD_R = 50.0, 7.0, 10.5
UPPER_ARM, FOREARM = 29.0, 30.0
THIGH, SHIN = 44.0, 44.0
HEEL, TOE = 6.0, 17.0
SHOULDER_HALF, HIP_HALF = 19.0, 9.0  # front view only
WIDTH = {"torso": 21, "thigh": 14, "shin": 11, "foot": 6, "upper": 10, "fore": 8.5}

INK = "#ecebef"     # body, near side
FAR = "#7f7f8c"     # far arm and leg
STEEL = "#b9bcc6"   # bars, handles, cables
PLATE = "#d12a45"   # weights (brand red, light enough to stand out on dark)
PLATE_RIM = "#ef5a71"
PAD = "#34343c"     # benches and machine pads
PAD_EDGE = "#6e6e7a"
FLOOR = "#3a3a42"

# Seconds: lowering 2.5, lifting 1.2, a short pause at each end.
LOWER, LIFT, HOLD_A, HOLD_B, STEPS = 2.5, 1.2, 0.5, 0.35, 8


# ---------- maths ----------
def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def length(a):
    return math.hypot(a[0], a[1])


def unit(v):
    d = length(v) or 1.0
    return (v[0] / d, v[1] / d)


def rot(v, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def lean(deg):
    """Torso direction: 0 = straight up, 90 = lying flat with the head to the right, -90 = head to the left."""
    r = math.radians(deg)
    return (math.sin(r), math.cos(r))


def two_bone(root, target, l1, l2, bend):
    """Middle joint and end point of a limb reaching from root towards target. bend +1 or -1 picks the side."""
    d_vec = sub(target, root)
    d = max(min(length(d_vec), l1 + l2 - 0.01), abs(l1 - l2) + 0.01)
    u = unit(d_vec)
    cos_a = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    a = math.degrees(math.acos(max(-1.0, min(1.0, cos_a))))
    mid = add(root, mul(rot(u, bend * a), l1))
    end = add(mid, mul(unit(sub(add(root, mul(u, d)), mid)), l2))
    return mid, end


def lerp(a, b, t):
    if isinstance(a, str):
        return a
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return [lerp(x, y, t) for x, y in zip(a, b)]


def ease(t):
    return t * t * (3 - 2 * t)


def fmt(v):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


# ---------- solving a pose ----------
def place(spec, j):
    """A point: [x, y]; [joint, dx, dy] next to a joint already worked out; or ["arc", cx, cy, r, degrees]
    (a point swinging round a centre, used for joints that pivot, like the knee on a leg extension)."""
    if spec[0] == "arc":
        _, cx, cy, r, a = spec
        return (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    if isinstance(spec[0], str):
        return add(j[spec[0]], (spec[1], spec[2]))
    return (spec[0], spec[1])


def solve(p, view):
    j = {"hip": tuple(p["hip"])}
    if view == "front":
        j["neck_base"] = add(j["hip"], (0, TORSO))
        j["head"] = add(j["neck_base"], (0, NECK + HEAD_R))
        for side in (1, -1):
            sh = add(j["neck_base"], (side * SHOULDER_HALF, -3))
            hand = place(p["hand"], j)
            el, ha = two_bone(sh, (side * hand[0], hand[1]), UPPER_ARM, FOREARM, side * p.get("elbow", 1))
            hp = add(j["hip"], (side * HIP_HALF, 0))
            foot = place(p["foot"], j)
            kn, an = two_bone(hp, (side * foot[0], foot[1]), THIGH, SHIN, side * p.get("knee", -1))
            j.update({f"sh{side}": sh, f"el{side}": el, f"ha{side}": ha, f"hp{side}": hp, f"kn{side}": kn, f"an{side}": an})
    else:
        j["shoulder"] = add(j["hip"], mul(lean(p.get("trunk", 0)), TORSO))
        j["head"] = add(j["shoulder"], mul(lean(p.get("trunk", 0) + p.get("head", 0)), NECK + HEAD_R))
        legs = [("", "foot", "knee", "toes")]
        arms = [("", "hand", "elbow")]
        if not p.get("solo"):
            legs.append(("2", "foot2", "knee2", "toes2"))
            arms.append(("2", "hand2", "elbow2"))
        for leg, foot, bend, toes in legs:
            if foot not in p and leg:  # far leg: just behind the near one unless the pose says otherwise
                if "ankle" not in j:
                    continue
                target, b, angle = add(j["ankle"], (-5, 0)), p.get("knee", 1), p.get("toes", 0)
            elif foot in p:
                target, b, angle = place(p[foot], j), p.get(bend, 1), p.get(toes, 0)
            else:
                continue
            knee, ankle = two_bone(j["hip"], target, THIGH, SHIN, b)
            j["knee" + leg], j["ankle" + leg] = knee, ankle
            j["heel" + leg] = add(ankle, mul(rot((-1, 0), -angle), HEEL))
            j["toe" + leg] = add(ankle, mul(rot((1, 0), -angle), TOE))
        for arm, hand, bend in arms:
            if hand not in p and arm:
                if "hand" not in p:
                    continue
                target, b = add(j["hand"], (-4, 0)), p.get("elbow", -1)
            elif hand in p:
                target, b = place(p[hand], j), p.get(bend, -1)
            else:
                continue
            elbow, h = two_bone(j["shoulder"], target, UPPER_ARM, FOREARM, b)
            j["elbow" + arm], j["hand" + arm] = elbow, h
    for k, v in p.items():  # extra named points, e.g. "@roller" for a machine pad
        if k.startswith("@"):
            j[k[1:]] = place(v, j)
    return j


def segments(j, view):
    """Body as (from, to, colour, width), far side first so the near side draws on top."""
    if view == "front":
        out = []
        for side in (-1, 1):
            out += [(j[f"hp{side}"], j[f"kn{side}"], INK, WIDTH["thigh"]), (j[f"kn{side}"], j[f"an{side}"], INK, WIDTH["shin"])]
        out += [(j["hip"], j["neck_base"], INK, WIDTH["torso"] + 6), (j["sh-1"], j["sh1"], INK, 12)]
        for side in (-1, 1):
            out += [(j[f"sh{side}"], j[f"el{side}"], INK, WIDTH["upper"]), (j[f"el{side}"], j[f"ha{side}"], INK, WIDTH["fore"])]
        return out
    out = []
    if "knee2" in j:
        out += [(j["hip"], j["knee2"], FAR, WIDTH["thigh"]), (j["knee2"], j["ankle2"], FAR, WIDTH["shin"]),
                (j["heel2"], j["toe2"], FAR, WIDTH["foot"])]
    if "elbow2" in j:
        out += [(j["shoulder"], j["elbow2"], FAR, WIDTH["upper"]), (j["elbow2"], j["hand2"], FAR, WIDTH["fore"])]
    if "knee" in j:
        out += [(j["hip"], j["knee"], INK, WIDTH["thigh"]), (j["knee"], j["ankle"], INK, WIDTH["shin"]),
                (j["heel"], j["toe"], INK, WIDTH["foot"])]
    out.append((j["hip"], j["shoulder"], INK, WIDTH["torso"]))
    if "elbow" in j:
        out += [(j["shoulder"], j["elbow"], INK, WIDTH["upper"]), (j["elbow"], j["hand"], INK, WIDTH["fore"])]
    return out


# ---------- equipment ----------
HELD = {"plate", "dumbbell", "handle", "cable"}
ROUND = {  # kit drawn as a circle: radius, fill, edge, edge width
    "plate": (21, PLATE, PLATE_RIM, 3),
    "dumbbell": (9, PLATE, PLATE_RIM, 2),
    "handle": (4, STEEL, None, 0),
    "bar": (3.5, STEEL, None, 0),
    "roller": (7, PAD, PAD_EDGE, 1.5),
}


def pt(spec, j):
    return j[spec] if isinstance(spec, str) else place(spec, j)


def kit_shapes(g, j):
    """Shapes for one piece of kit in this pose, in world units: [(tag, attributes)]."""
    t = g["t"]
    if t in ROUND:
        r, fill, edge, ew = ROUND[t]
        c = pt(g["at"], j)
        out = [("circle", {"cx": c[0], "cy": c[1], "r": g.get("r", r), "fill": fill, "stroke": edge, "sw": ew})]
        if t == "plate":
            out.append(("circle", {"cx": c[0], "cy": c[1], "r": 3, "fill": STEEL, "stroke": None, "sw": 0}))
        return out
    if t in ("cable", "link"):
        a, b = pt(g["from"], j), pt(g["to"], j)
        out = [("line", {"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "stroke": STEEL if t == "cable" else PAD_EDGE,
                         "width": g.get("w", 1.6 if t == "cable" else 4)})]
        if t == "cable":  # pulley
            out.append(("circle", {"cx": b[0], "cy": b[1], "r": 5, "fill": "none", "stroke": STEEL, "sw": 2}))
        return out
    if t == "rect":  # bench, seat or pad; "at" is its bottom-left corner, "rot" turns it anticlockwise
        x, y = pt(g["at"], j)
        return [("rect", {"x": x, "y": y, "w": g["w"], "h": g["h"], "rot": g.get("rot", 0)})]
    raise ValueError("unknown kit: " + t)


def in_front(g):
    return g.get("front", g["t"] in HELD)


# ---------- svg ----------
def element(tag, a, frames=None, clock=None):
    """One shape. a is in world units (y up). frames: the same shape in every animation frame."""
    if tag == "line":
        pos = lambda s: {"x1": s["x1"], "y1": -s["y1"], "x2": s["x2"], "y2": -s["y2"]}  # noqa: E731
        head = f'<line stroke="{a["stroke"]}" stroke-width="{fmt(a["width"])}" stroke-linecap="round"'
    elif tag == "circle":
        pos = lambda s: {"cx": s["cx"], "cy": -s["cy"]}  # noqa: E731
        edge = f' stroke="{a["stroke"]}" stroke-width="{fmt(a["sw"])}"' if a["stroke"] else ""
        head = f'<circle r="{fmt(a["r"])}" fill="{a["fill"]}"{edge}'
    else:  # rect: a group placed at its corner so it can slide as one piece
        corner = lambda s: (s["x"], -s["y"])  # noqa: E731
        x, y = corner(a)
        anim = ""
        if frames:
            pts = [corner(f) for f in frames]
            if max(abs(p[0] - x) + abs(p[1] - y) for p in pts) > 0.05:
                anim = (f'<animateTransform attributeName="transform" type="translate" '
                        f'values="{";".join(f"{fmt(p[0])} {fmt(p[1])}" for p in pts)}" keyTimes="{clock[0]}" '
                        f'dur="{clock[1]}s" repeatCount="indefinite"/>')
        turn = f' transform="rotate({fmt(-a["rot"])})"' if a["rot"] else ""
        return (f'<g transform="translate({fmt(x)} {fmt(y)})"><rect x="0" y="{fmt(-a["h"])}" width="{fmt(a["w"])}" '
                f'height="{fmt(a["h"])}" rx="3" fill="{PAD}" stroke="{PAD_EDGE}" stroke-width="1.5"{turn}/>{anim}</g>')
    first = pos(a)
    attrs = "".join(f' {k}="{fmt(v)}"' for k, v in first.items())
    anim = ""
    if frames:
        series = [pos(f) for f in frames]
        for k in first:
            vals = [s[k] for s in series]
            if max(vals) - min(vals) > 0.05:
                anim += (f'<animate attributeName="{k}" values="{";".join(fmt(v) for v in vals)}" keyTimes="{clock[0]}" '
                         f'dur="{clock[1]}s" repeatCount="indefinite"/>')
    tag_name = head.split(" ")[0][1:]
    return f"{head}{attrs}>{anim}</{tag_name}>" if anim else f"{head}{attrs}/>"


def build(spec):
    view = spec.get("view", "side")
    A = spec["a"]
    B = A if spec.get("hold") else spec["b"]
    kit = spec.get("kit", [])
    down_first = spec.get("lower", "ab") == "ab"  # does moving from a to b lower the weight?
    t_ab, t_ba = (LOWER, LIFT) if down_first else (LIFT, LOWER)

    # One cycle: hold a, move to b, hold b, move back to a.
    samples, times = [0.0, 0.0], [0.0, HOLD_A]
    t = HOLD_A
    samples += [ease(i / STEPS) for i in range(1, STEPS + 1)]
    times += [t + t_ab * i / STEPS for i in range(1, STEPS + 1)]
    t += t_ab + HOLD_B
    samples.append(1.0)
    times.append(t)
    samples += [ease(1 - i / STEPS) for i in range(1, STEPS + 1)]
    times += [t + t_ba * i / STEPS for i in range(1, STEPS + 1)]
    total = times[-1]
    clock = (";".join(fmt(x / total) if i < len(times) - 1 else "1" for i, x in enumerate(times)), round(total, 2))

    frames = []
    for s in samples:
        j = solve({k: lerp(A[k], B.get(k, A[k]), s) for k in A}, view)
        frames.append((j, segments(j, view), [kit_shapes(g, j) for g in kit]))

    # Frame the picture round everything that appears, floor included.
    xs, ys = [], [0.0]
    for j, segs, shapes in frames:
        for a, b, _, w in segs:
            xs += [a[0] - w / 2, a[0] + w / 2, b[0] - w / 2, b[0] + w / 2]
            ys += [a[1] - w / 2, a[1] + w / 2, b[1] - w / 2, b[1] + w / 2]
        xs += [j["head"][0] - HEAD_R, j["head"][0] + HEAD_R]
        ys += [j["head"][1] - HEAD_R, j["head"][1] + HEAD_R]
        for piece in shapes:
            for tag, a in piece:
                if tag == "circle":
                    xs += [a["cx"] - a["r"], a["cx"] + a["r"]]
                    ys += [a["cy"] - a["r"], a["cy"] + a["r"]]
                elif tag == "line":
                    xs += [a["x1"], a["x2"]]
                    ys += [a["y1"], a["y2"]]
                else:
                    for p in [(0, 0), (a["w"], 0), (a["w"], a["h"]), (0, a["h"])]:
                        q = add((a["x"], a["y"]), rot(p, a["rot"]))
                        xs.append(q[0])
                        ys.append(q[1])
    if not spec.get("floor", True):
        ys.remove(0.0)
    pad = 8
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    w, h = x1 - x0, y1 - y0
    if w / h < 4 / 3:  # every picture 4:3 so they line up in the app
        grow = h * 4 / 3 - w
        x0, x1 = x0 - grow / 2, x1 + grow / 2
    else:
        grow = w * 3 / 4 - h
        y0, y1 = y0 - grow * 0.25, y1 + grow * 0.75

    def figure(idx, animate, opacity=1):
        f0 = frames[idx[0]]
        each = (lambda get: [get(frames[i]) for i in idx]) if animate else (lambda get: None)  # noqa: E731
        c = clock if animate else None
        parts = []

        def draw_kit(front):
            for gi, g in enumerate(kit):
                if in_front(g) == front:
                    for si, (tag, a) in enumerate(f0[2][gi]):
                        parts.append(element(tag, a, each(lambda f: f[2][gi][si][1]), c))

        def line(seg):
            a, b, col, w = seg
            return {"x1": a[0], "y1": a[1], "x2": b[0], "y2": b[1], "stroke": col, "width": w}

        draw_kit(False)
        for si, seg in enumerate(f0[1]):
            parts.append(element("line", line(seg), each(lambda f: line(f[1][si])), c))
        hd = lambda f: {"cx": f[0]["head"][0], "cy": f[0]["head"][1], "r": HEAD_R, "fill": INK, "stroke": None, "sw": 0}  # noqa: E731
        parts.append(element("circle", hd(f0), each(hd), c))
        draw_kit(True)
        return (f'<g opacity="{opacity}">' if opacity < 1 else "<g>") + "".join(parts) + "</g>"

    floor = (f'<line x1="{fmt(x0)}" y1="0" x2="{fmt(x1)}" y2="0" stroke="{FLOOR}" stroke-width="2"/>'
             if spec.get("floor", True) else "")
    still = figure([0], False) if spec.get("hold") else figure([0], False, 0.3) + figure([samples.index(1.0)], False)
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{fmt(x0)} {fmt(-y1)} {fmt(x1 - x0)} {fmt(y1 - y0)}" '
            f'role="img" aria-label="{spec["name"]}, how it moves"><title>{spec["name"]}</title>')
    if spec.get("hold"):
        moving = head + floor + still + "</svg>"
    else:
        moving = head + floor + figure(list(range(len(samples))), True) + "</svg>"
    return moving, head + floor + still + "</svg>"


def main():
    sys.exit("The pictures are made by make_anatomy.py now (version 2, 7 Dec 2026). This file only supplies the poses maths.")
    data = json.load(open(os.path.join(ROOT, "src", "data", "exercises.json"), encoding="utf-8"))
    names = {e["slug"]: e["name"] for e in data}
    no_pose, no_text = sorted(set(names) - set(POSES)), sorted(set(POSES) - set(names))
    if no_pose or no_text:
        sys.exit(f"Poses and text don't match. No pose yet: {no_pose}. No text yet: {no_text}.")
    want = sys.argv[1:] or sorted(POSES)
    out_dir = os.path.join(ROOT, "public", "exercises")
    os.makedirs(out_dir, exist_ok=True)
    for slug in want:  # <slug>.svg moves; <slug>-still.svg is for the Pause button
        for name, svg in zip((slug, slug + "-still"), build(dict(POSES[slug], name=names[slug]))):
            with open(os.path.join(out_dir, name + ".svg"), "w", encoding="utf-8") as f:
                f.write(svg)
    print(f"Drew {len(want)} picture{'' if len(want) == 1 else 's'} into public/exercises/")


if __name__ == "__main__":
    main()
