"""Front and back muscle maps for the exercise pictures (version 2).

A body seen from the front, 100 wide and 200 tall (y down, centre line x = 50). Each muscle is drawn on the left
half and mirrored, like the muscle maps on MuscleWiki and StrengthLog, so a client can see at a glance which
muscles should be working. Names here are the ones MUSCLES in make_anatomy.py uses.
"""


def f1(v):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def sm(points):
    """Smooth closed path (Catmull-Rom) through the points, SVG coordinates as given."""
    p = points
    n = len(p)
    out = [f"M{f1(p[0][0])} {f1(p[0][1])}"]
    for i in range(n):
        p0, p1, p2, p3 = p[(i - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f"C{f1(c1[0])} {f1(c1[1])} {f1(c2[0])} {f1(c2[1])} {f1(p2[0])} {f1(p2[1])}")
    return "".join(out) + "Z"


# Left half of the body (the figure's right side). Order = drawing order.
FRONT = [
    ("trap", [(46.5, 24.5), (45, 29.5), (39, 32.6), (32.5, 34.8), (37, 36.2), (44.5, 35), (48.5, 33)]),
    ("lat", [(31, 47), (30.6, 56), (32.2, 67), (34.4, 78), (36.4, 88), (37.4, 84), (36.6, 70), (35, 58), (33.4, 50)]),
    ("side_delt", [(31.5, 35), (26, 36.8), (22.6, 42.2), (21.8, 49.6), (23.6, 55.6), (27.2, 57.8), (27, 50), (28, 42.4), (31.4, 37.6)]),
    ("front_delt", [(35, 36.6), (30.4, 37.4), (27.6, 42.8), (27, 51.5), (28.2, 57.6), (30.6, 52), (32.2, 45), (35.8, 39.4)]),
    ("pec_upper", [(50, 34.6), (42.5, 34.8), (36.6, 36.6), (32.8, 40.2), (31.2, 44.6), (36.5, 43.6), (43.5, 43.2), (50, 43.2)]),
    ("pec_lower", [(50, 43.8), (43, 43.8), (36, 44.3), (31, 45.6), (29.6, 49.2), (32.4, 53.8), (37.2, 58.2), (43.4, 60), (50, 59.4)]),
    ("serratus1", [(33.6, 58.5), (37.6, 60.6), (38.2, 63.4), (34.2, 62.4)]),
    ("serratus2", [(34.2, 63.8), (38.2, 66), (38.7, 68.8), (34.8, 68)]),
    ("serratus3", [(34.9, 69.3), (38.8, 71.3), (39.2, 74), (35.5, 73.4)]),
    ("oblique", [(39.5, 61.5), (43.2, 62.8), (43.3, 76), (42.8, 88), (41.2, 96), (38.2, 97), (36.8, 88), (35.8, 78.5), (36.4, 70)]),
    ("abs1", [(44.4, 61.2), (47.2, 60.4), (49.6, 60.5), (49.6, 67.6), (47.2, 68), (44.2, 67.6)]),
    ("abs2", [(44.2, 69.2), (47.2, 68.9), (49.6, 69), (49.6, 76.8), (47.2, 77.2), (44.1, 76.8)]),
    ("abs3", [(44.1, 78.4), (47.2, 78.1), (49.6, 78.2), (49.6, 86.2), (47.2, 86.6), (44, 86.2)]),
    ("abs4", [(44, 87.8), (47.2, 87.6), (49.6, 87.7), (49.6, 100.5), (47.4, 99.8), (45.2, 95)]),
    ("triceps", [(22.6, 52.5), (20.2, 60.5), (18.7, 70), (18.8, 79), (20.6, 81.4), (21.4, 72), (22.6, 62.5), (24.2, 55.5)]),
    ("biceps", [(27.6, 57.2), (24.6, 60.4), (22.6, 68.2), (22.2, 76.2), (23.6, 82), (26.2, 80.2), (27.6, 72.2), (28.6, 63)]),
    ("inner_arm", [(29.2, 58.6), (28.8, 66.4), (28, 76), (26.8, 82.2), (28.4, 82.6), (29.8, 72.2), (30.2, 62.2)]),
    ("forearm_out", [(19.2, 83.4), (16.6, 90.4), (15.1, 100.6), (14.6, 112), (17.1, 113), (18.6, 102.2), (21, 90.4), (22.6, 84.2)]),
    ("forearm_in", [(22.6, 84.2), (21, 90.4), (18.6, 102.2), (17.1, 113), (20.6, 113), (22.6, 100.4), (25.6, 90.2), (26.7, 84.2), (24.6, 82.7)]),
    ("hand", [(14.6, 113.6), (13, 118.2), (13.6, 125), (16.6, 128.2), (19.6, 125.2), (21.1, 118.4), (20.6, 113.6)]),
    ("shorts", [(36.8, 95.8), (50, 97.4), (50, 112), (48.6, 125.4), (38.2, 127.2), (31.8, 123.2), (33.4, 108)]),
    ("quad_out", [(33, 123), (31.4, 132), (31.6, 141.4), (33.2, 150.4), (35.6, 156.2), (37.2, 150.6), (36.6, 138.4), (35.6, 127)]),
    ("quad_mid", [(37.2, 124.5), (36, 130), (36.6, 140.4), (38.4, 151), (40.6, 152.6), (41.6, 140.4), (41.2, 130), (39.8, 125)]),
    ("adductor", [(41.6, 125.8), (41.6, 131.6), (43.2, 139.2), (45.6, 140.6), (47.1, 132), (47.6, 126.2)]),
    ("quad_in", [(42.2, 138.6), (40.6, 146.4), (41.6, 153.2), (44.6, 155.4), (46.2, 149.2), (45.2, 141.2)]),
    ("knee", [(35.6, 155.6), (35, 160.2), (37, 163.6), (41, 163.8), (43.2, 159.4), (42.2, 155.4)]),
    ("calf_out", [(35, 164.2), (33, 172.4), (33.6, 182.2), (35.6, 190), (37.6, 186), (37.6, 175), (37.1, 166)]),
    ("shin", [(37.6, 165), (38, 176), (38.6, 188.2), (40.6, 190.2), (40.6, 178), (41.1, 166)]),
    ("calf_in", [(41.6, 164.2), (42.7, 172.4), (43.1, 180.2), (42.1, 190), (41.1, 186), (41.1, 172)]),
    ("shoe", [(35.6, 191), (34.6, 196.2), (36.1, 199.6), (41.6, 200), (43.1, 196.2), (42.1, 191)]),
]

# Muscle groups clients know, for MUSCLES in make_anatomy.py
GROUPS = {
    "upper_chest": ["pec_upper"], "lower_chest": ["pec_lower"], "chest": ["pec_upper", "pec_lower"],
    "front_delt": ["front_delt"], "side_delt": ["side_delt"], "triceps": ["triceps"], "biceps": ["biceps", "inner_arm"],
    "forearms": ["forearm_out", "forearm_in"], "abs": ["abs1", "abs2", "abs3", "abs4"], "obliques": ["oblique"],
    "quads": ["quad_out", "quad_mid", "quad_in"], "adductors": ["adductor"], "calves": ["calf_out", "calf_in"],
    "traps": ["trap"], "lats": ["lat"],
}

BASE = "#454b58"
BASE_SHADE = "#565e6d"  # shaded like the side figure
BASE_LINE = "#16161b"
UNDER = "#2a2e37"
SHORTS = "#101116"


def front_map(roles, colours, effort_anim, glow_id, fills=None, base_fill=BASE):
    """SVG for the front map, 100 x 200 units. roles: {shape name: 'work' | 'work2' | 'help'}.
    colours: {'work': ..., 'work2': ..., 'help': ...}. effort_anim(role) returns an <animate> for the glow opacity
    (or "" for a still picture)."""
    shapes, glows, under = [], [], []
    for name, pts in FRONT:
        role = roles.get(name)
        if name == "shorts":
            fill, stroke = SHORTS, "#2b2d35"
        elif name == "shoe":
            fill, stroke = "#0d0e12", "#2c2e36"
        else:
            fill, stroke = ((fills or colours)[role] if role else base_fill), BASE_LINE
        d = sm(pts)
        under.append(f'<path d="{d}" fill="{UNDER}" stroke="{UNDER}" stroke-width="3.2" stroke-linejoin="round"/>')
        shapes.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="0.7" stroke-linejoin="round"/>')
        if role == "work":
            glows.append(f'<path d="{d}" fill="{colours[role]}" filter="url(#{glow_id})" opacity="0.6">{effort_anim(role)}</path>')
    half = "".join(under) + "".join(shapes)
    glow_half = "".join(glows)
    head = (f'<ellipse cx="50" cy="13.6" rx="10.4" ry="12.8" fill="{UNDER}"/>'
            f'<ellipse cx="50" cy="13.6" rx="9.2" ry="11.6" fill="{BASE}" stroke="{BASE_LINE}" stroke-width="0.7"/>'
            f'<path d="M44.8 22.4 L55.2 22.4 L56.6 31.4 L50 33.2 L43.4 31.4Z" fill="{BASE}" stroke="{BASE_LINE}" stroke-width="0.7"/>')
    return (f'{head}<g id="fm-half">{half}</g><g transform="translate(100 0) scale(-1 1)">{half}</g>'
            f'<g style="mix-blend-mode:screen">{glow_half}<g transform="translate(100 0) scale(-1 1)">{glow_half}</g></g>')
