"""Food plans for Simon's mum (Anna) and brother (Sam), 9 Dec 2026.

Targets from the Coaching Rules (as in the site's starting numbers, src/lib/insights.js):
- Anna: 56 kg, 175 cm, 45, on her feet a lot, 5-8k steps -> maintenance 56 x 34-36 = 1,900-2,020 (mid 1,960).
  Bulk, new to training and not sure of body fat -> maintenance to +5% -> 1,950-2,050. Top end (she's light for her height): 2,050.
  Protein 1.6-2.2 g/kg = 90-123 g -> 110 g (about 2 g/kg). Fat 20-30% -> 60 g (26%). Carbs the rest.
- Sam: 70 kg, 170 cm, 15, student, 8-12k steps -> 70 x 34-36 = 2,380-2,520 (mid 2,450).
  Cut, steady (0.5-0.7%/week) -> 1,950-2,150. Top end (the gentlest cut; he's 15 and still growing): 2,150.
  Carrying extra fat, goal 66 kg -> protein from goal weight 106-145 g -> 120 g. Fat 60 g (25%). Carbs the rest.
Dinner is the same vegetarian chilli for both (Anna is vegetarian), different amounts.
"""
import json
import numpy as np
from scipy.optimize import minimize

# per 100 g (or per 100 ml): kcal, protein, carbs, fat. UK label values.
FOOD = {
    "oats": (375, 11.0, 60.4, 8.0),          # porridge oats
    "milk": (50, 3.6, 4.8, 1.8),             # semi-skimmed
    "skyr": (63, 11.0, 4.0, 0.2),            # natural skyr, 0% fat
    "fruit": (35, 0.9, 6.5, 0.2),            # frozen summer fruits
    "honey": (329, 0.3, 81.5, 0.0),
    "walnuts": (691, 15.0, 3.3, 68.5),
    "egg": (131, 12.6, 0.1, 9.0),            # medium egg about 50 g
    "bread": (237, 10.0, 40.0, 2.5),         # wholemeal, slice about 40 g
    "cherry_tom": (18, 0.9, 3.0, 0.2),
    "banana": (95, 1.2, 21.0, 0.3),          # medium banana about 120 g peeled
    "pb": (610, 25.0, 12.0, 50.0),           # smooth peanut butter
    "ricecake": (387, 8.0, 82.0, 3.2),       # unsalted rice cake about 8.5 g
    "wrap": (290, 9.0, 47.0, 6.5),           # wholemeal tortilla wrap about 62 g
    "chicken": (106, 24.0, 0.0, 1.1),        # raw chicken breast
    "cheddar": (416, 25.4, 0.1, 34.9),
    "salad": (17, 1.0, 2.5, 0.3),            # lettuce, cucumber, tomato
    "apple": (52, 0.4, 12.0, 0.2),           # medium apple about 150 g
    "quorn": (103, 14.5, 2.6, 1.7),          # Quorn mince
    "beans": (102, 7.6, 14.6, 0.6),          # red kidney beans, drained
    "tomatoes": (22, 1.1, 3.7, 0.2),         # chopped tomatoes
    "onion": (36, 1.0, 7.9, 0.2),
    "pepper": (32, 1.0, 6.4, 0.3),
    "oil": (900, 0.0, 0.0, 100.0),           # olive oil
    "rice": (352, 8.4, 78.0, 1.0),           # basmati, dry
}
# The chilli pot, per 1 portion (k = 1). Same pot for both; each gets k portions.
CHILLI = {"quorn": 100, "beans": 60, "tomatoes": 100, "onion": 40, "pepper": 40, "oil": 4}

TARGET = {
    "anna": {"kcal": 2050, "p": 110, "c": 268, "f": 60},
    "sam": {"kcal": 2150, "p": 120, "c": 283, "f": 60},
}

# Variables: name -> (food, low, high, step in grams). Fixed items: food -> grams.
VARS = {
    "anna": {
        "b_skyr": ("skyr", 150, 250, 10), "b_oats": ("oats", 40, 80, 5), "b_fruit": ("fruit", 100, 200, 10),
        "b_honey": ("honey", 10, 25, 5), "b_walnuts": ("walnuts", 10, 20, 5),
        "l_eggs": ("egg", 100, 150, 50), "l_bread": ("bread", 80, 120, 40),
        "s_pb": ("pb", 10, 20, 5), "s_ricecake": ("ricecake", 17, 34, 8.5),
        "d_k": ("chilli", 0.8, 1.6, 0.1), "d_rice": ("rice", 60, 110, 5), "d_skyr": ("skyr", 0, 60, 10), "d_cheddar": ("cheddar", 0, 20, 5),
    },
    "sam": {
        "b_oats": ("oats", 60, 90, 5), "b_milk": ("milk", 200, 300, 25), "b_honey": ("honey", 0, 20, 5),
        "l_wrap": ("wrap", 124, 124, 62), "l_chicken": ("chicken", 100, 180, 10), "l_cheddar": ("cheddar", 0, 25, 5),
        "d_k": ("chilli", 1.0, 1.8, 0.1), "d_rice": ("rice", 70, 130, 5), "d_skyr": ("skyr", 0, 80, 10), "d_cheddar": ("cheddar", 0, 25, 5),
    },
}
FIXED = {
    "anna": {"l_tom": ("cherry_tom", 100), "s_banana": ("banana", 120)},
    "sam": {"b_banana": ("banana", 120), "l_salad": ("salad", 50), "l_apple": ("apple", 150)},
}


def totals(person, x):
    t = np.zeros(4)
    for (name, (food, *_)), v in zip(VARS[person].items(), x):
        if food == "chilli":
            for f, g in CHILLI.items():
                t += np.array(FOOD[f]) * g * v / 100
        else:
            t += np.array(FOOD[food]) * v / 100
    for food, g in FIXED[person].values():
        t += np.array(FOOD[food]) * g / 100
    return t


def loss(person, x):
    k, p, c, f = totals(person, x)
    T = TARGET[person]
    e = [(k - T["kcal"]) / T["kcal"], (p - T["p"]) / T["p"] * 1.5, (c - T["c"]) / T["c"], (f - T["f"]) / T["f"]]
    under_p = max(0, T["p"] - p) / T["p"] * 4   # protein must not fall short
    return sum(v * v for v in e) + under_p ** 2


def solve(person):
    V = VARS[person]
    lo = [v[1] for v in V.values()]
    hi = [v[2] for v in V.values()]
    x0 = [(a + b) / 2 for a, b in zip(lo, hi)]
    r = minimize(lambda x: loss(person, x), x0, bounds=list(zip(lo, hi)), method="L-BFGS-B")
    # round to practical steps, then try nearby steps to fix what rounding broke
    steps = [v[3] for v in V.values()]
    x = [round(round(v / s) * s, 3) for v, s in zip(r.x, steps)]
    best = (loss(person, x), x)
    improved = True
    while improved:
        improved = False
        for i, s in enumerate(steps):
            for d in (-s, s):
                y = list(best[1])
                y[i] = round(y[i] + d, 3)
                if lo[i] - 1e-9 <= y[i] <= hi[i] + 1e-9 and loss(person, y) < best[0] - 1e-12:
                    best = (loss(person, y), y)
                    improved = True
    return dict(zip(V.keys(), best[1]))


if __name__ == "__main__":
    out = {}
    for person in ("anna", "sam"):
        x = solve(person)
        k, p, c, f = totals(person, list(x.values()))
        out[person] = {"amounts": x, "totals": {"kcal": round(k), "p": round(p), "c": round(c), "f": round(f)}}
        print(person, out[person]["totals"], "target", TARGET[person])
        print("  ", x)
    json.dump(out, open("/home/claude/family-food/solved.json", "w"), indent=1)
