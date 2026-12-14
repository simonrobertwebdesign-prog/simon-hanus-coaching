"""Family food plans v3, 14 Dec 2026: dad (Robert) joins, no spicy dinner.

Simon (14 Dec 17:28): "ok lets start on my Dads workout routine and food plan ... Lidl and Sainsbury is the stores we shop at
and when making the shopping list add this to the one me my brother and mum are on so we can all use one shopping list also
same goes for the dinners also get rid of the hot one from dinners my dad cant do spice"

v2 notes (9 Dec 2026, evening):

Simon (20:36): "Mum is not vegetarian that was a mistake but can't have dairy or gluten so change it to that
also make 5 of the dinner meals also enough so I can have it aswell and hit my macros"

- Anna: no dairy, no gluten (strict: only foods labelled gluten free). Not vegetarian.
- 5 family dinners, all dairy free and gluten free. Same food for Anna, Sam and Simon, different amounts.
- Each person's dinner is sized to their own numbers:
  Simon: his app meals give about 2,060 kcal, 110 P, 320 C, 40 F, so dinner = 70 P, 80 C, 10 F (his targets 180/400/50).
  Sam: dinner about 50 P and 115 C; the rest of his day (porridge, chicken wraps) makes up his 2,150 / 120 / 285 / 55.
  Anna: dinner about 50 P; the rest of her day makes up 2,050 / 110 / 265 / 60.
- A dinner = k portions of the pot (meat and veg) + that person's own carb side, weighed dry or raw.
"""
import json
import numpy as np
from scipy.optimize import minimize

# per 100 g or 100 ml: kcal, protein, carbs, fat (UK labels)
FOOD = {
    # Anna's day (all gluten free and dairy free)
    "gf_oats": (362, 11.0, 58.0, 6.2),      # Sainsbury's Free From oats (181 kcal, 3.1 g fat per 50 g)
    "soya": (39, 3.0, 2.5, 1.8),            # Alpro Soya Original, fortified
    "soya_yog": (50, 4.0, 2.1, 2.3),        # Alpro Plain soya yogurt alternative
    "gf_bread": (245, 1.7, 41.0, 6.0),      # Sainsbury's Free From brown sliced, 2 slices = 76 g
    "fruit": (35, 0.9, 6.5, 0.2),           # frozen summer fruits
    "honey": (329, 0.3, 81.5, 0.0),
    "walnuts": (691, 15.0, 3.3, 68.5),
    "egg": (131, 12.6, 0.1, 9.0),           # medium egg about 50 g
    "cherry_tom": (18, 0.9, 3.0, 0.2),
    "banana": (95, 1.2, 21.0, 0.3),         # medium banana about 120 g peeled
    "pb": (610, 25.0, 12.0, 50.0),
    "tuna": (108, 25.0, 0.0, 0.9),          # tuna in spring water, drained
    # Robert's day
    "skyr": (63, 11.0, 4.0, 0.2),           # Arla skyr natural
    "ricecake": (387, 8.0, 81.0, 3.0),      # unsalted rice cakes, about 8 g each
    # Sam's day (he can have dairy and gluten)
    "oats": (375, 11.0, 60.4, 8.0),
    "milk": (50, 3.6, 4.8, 1.8),
    "wrap": (290, 9.0, 47.0, 6.5),          # wholemeal tortilla wrap about 62 g
    "chicken": (106, 24.0, 0.0, 1.1),       # raw chicken breast
    "cheddar": (416, 25.4, 0.1, 34.9),
    "salad": (17, 1.0, 2.5, 0.3),
    "apple": (52, 0.4, 12.0, 0.2),
    # dinners (all gluten free and dairy free)
    "turkey": (118, 25.5, 0.2, 1.7),        # 2% fat turkey breast mince
    "beef": (130, 21.5, 0.0, 4.7),          # 5% fat beef mince
    "salmon": (110, 20.5, 0.0, 3.0),        # wild pink salmon, frozen (Sainsbury's: 135 kcal, 3.4 g fat per 100 g cooked)
    "pepper": (32, 1.0, 6.4, 0.3),
    "onion": (36, 1.0, 7.9, 0.2),
    "sweetcorn": (82, 2.9, 15.0, 1.2),      # tinned, drained
    "tomatoes": (22, 1.1, 3.7, 0.2),        # chopped tomatoes
    "beans": (102, 7.6, 14.6, 0.6),         # kidney beans, drained
    "carrot": (34, 0.6, 7.9, 0.3),
    "puree": (82, 4.3, 13.5, 0.4),          # tomato puree
    "stirfry": (30, 1.6, 4.5, 0.3),         # fresh stir-fry veg pack
    "tamari": (100, 10.0, 12.0, 0.0),       # Kikkoman gluten free tamari
    "peas": (68, 5.5, 9.0, 0.9),            # frozen garden peas
    "oil": (900, 0.0, 0.0, 100.0),
    "rice": (352, 8.4, 78.0, 1.0),          # basmati, dry
    "gf_spag": (358, 6.5, 79.0, 1.5),       # Sainsbury's Free From spaghetti, dry
    "noodles": (360, 6.0, 81.0, 0.8),       # Thai Dragon rice noodles (gluten free), dry
    "potato": (75, 1.9, 16.0, 0.2),         # raw potatoes
}

NAMES = {
    "chicken": "Chicken breast (raw)", "turkey": "Turkey breast mince, 2% fat (raw)", "beef": "Beef mince, 5% fat (raw)",
    "salmon": "Wild pink salmon (weighed frozen)", "pepper": "Peppers", "onion": "Onion", "sweetcorn": "Sweetcorn (drained)",
    "tomatoes": "Chopped tomatoes", "beans": "Kidney beans (drained)", "carrot": "Carrot", "puree": "Tomato purée",
    "stirfry": "Stir-fry veg", "tamari": "Gluten free tamari (soy sauce)", "peas": "Frozen peas", "oil": "Olive oil",
    "rice": "Basmati rice (dry weight)", "gf_spag": "Gluten free spaghetti (dry weight)",
    "noodles": "Gluten free rice noodles (dry weight)", "potato": "Potatoes (raw weight)",
}

# The 5 dinners. "pot" is one portion (k = 1); everyone gets k portions. "side" is each person's own carb, weighed.
DINNERS = [
    {"id": "fajita", "label": "Chicken fajita bowl", "title": "Chicken fajita rice bowl",
     "pot": {"chicken": 130, "pepper": 70, "onion": 40, "sweetcorn": 40, "oil": 3},
     "side": ("rice", 30, 160, 5), "shared": True,
     "how": "Slice the chicken, peppers and onion; fry in the oil with sweet smoked paprika, cumin and garlic (no chilli); stir in the sweetcorn. Squeeze of lime. Make the seasoning yourself: shop fajita mixes are spicy and often have wheat flour in them."},
    {"id": "mince", "label": "Mince and mash", "title": "Turkey mince, mash and peas",
     "pot": {"turkey": 130, "onion": 40, "carrot": 50, "peas": 50, "puree": 15, "oil": 2},
     "side": ("potato", 150, 650, 25), "shared": True,
     "how": "Fry the onion in the oil, brown the mince, add grated carrot, garlic, the tomato purée, dried mixed herbs and a mug of water. Simmer 20 minutes and stir in the peas for the last 3. Boil the potatoes for 20 minutes and mash them with a splash of their cooking water (no butter or milk). No spice."},
    {"id": "bolognese", "label": "Spaghetti bolognese", "title": "Beef and turkey bolognese with gluten free spaghetti",
     "pot": {"beef": 60, "turkey": 60, "tomatoes": 120, "onion": 40, "carrot": 40, "puree": 10},
     "side": ("gf_spag", 30, 160, 5), "shared": True,
     "how": "Brown both minces in a dry pan (5% beef needs no oil), add the onion, grated carrot and garlic, then the tomatoes, purée and dried mixed herbs. Simmer 25 minutes. Cook the gluten free spaghetti in its own pan."},
    {"id": "stirfry", "label": "Chicken stir-fry", "title": "Chicken stir-fry with rice noodles",
     "pot": {"chicken": 130, "stirfry": 150, "tamari": 10, "oil": 3},
     "side": ("noodles", 30, 160, 5), "shared": True,
     "how": "Fry thin strips of chicken in the oil, add garlic, then the veg for 3 minutes, then the tamari. Soak or boil the rice noodles and toss them in. Use tamari, not normal soy sauce: normal soy sauce has wheat in it."},
    {"id": "fish", "label": "Salmon and potatoes", "title": "Salmon, potatoes and peas",
     "pot": {"salmon": 160, "peas": 80},
     "side": ("potato", 150, 650, 25), "shared": False,
     "how": "Bake the salmon from frozen for 20 to 25 minutes at 200°C with lemon, garlic and black pepper. Boil the potatoes (cut in chunks) for 15 to 20 minutes and the peas for 3 minutes. No oil needed. Each person weighs their own salmon: the fillets are about 90 g each."},
]
WEEK = ["fajita", "mince", "bolognese", "stirfry", "fish", "mince", "bolognese"]  # Mon..Sun; mince and bolognese cooked double
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

DINNER_TARGET = {  # protein, carbs, fat, kcal for dinner
    "simon": {"p": 70, "c": 80, "f": 10, "kcal": 710},
    "robert": {"p": 60, "c": 110, "f": 10, "kcal": 770},
    "sam": {"p": 50, "c": 115, "f": 9, "kcal": 745},
    "anna": {"p": 55, "c": 110, "f": 9, "kcal": 745},
}
DAY_TARGET = {
    "anna": {"kcal": 2050, "p": 110, "c": 265, "f": 60},
    "sam": {"kcal": 2150, "p": 120, "c": 285, "f": 55},
    "simon": {"kcal": 2770, "p": 180, "c": 400, "f": 50},
    "robert": {"kcal": 3400, "p": 210, "c": 430, "f": 90},  # 14 Dec 21:05: protein 2.1 g/kg (40+: top end), fat about 24%
}
CAP = {("sam", "potato"): 500, ("anna", "potato"): 450}  # no more than about 2 potatoes
SIMON_REST = np.array([2060, 110, 320, 40])  # his app's breakfast, lunch and snacks


def mac(food, g):
    return np.array(FOOD[food]) * g / 100


def dinner_totals(d, k, side_g):
    t = sum((mac(f, g * k) for f, g in d["pot"].items()), np.zeros(4))
    return t + mac(d["side"][0], side_g)


def dinner_loss(t, T):
    kcal, p, c, f = t
    e = [(p - T["p"]) / T["p"] * 2.0, (c - T["c"]) / T["c"], (f - T["f"]) / max(T["f"], 8) * 0.6, (kcal - T["kcal"]) / T["kcal"]]
    short = max(0, T["p"] - 2 - p) / T["p"] * 4
    return sum(v * v for v in e) + short ** 2


def solve_dinner(d, who):
    T = DINNER_TARGET[who]
    food, lo, hi, step = d["side"]
    hi = min(hi, CAP.get((who, food), hi))
    best = None
    for k10 in range(5, 31):
        k = k10 / 10
        for g in np.arange(lo, hi + 0.1, step):
            L = dinner_loss(dinner_totals(d, k, g), T)
            if best is None or L < best[0]:
                best = (L, k, float(g))
    return {"k": best[1], "side": best[2], "t": dinner_totals(d, best[1], best[2])}


# Non-dinner meals. name -> (food, low, high, step)
REST_VARS = {
    "anna": {
        "b_oats": ("gf_oats", 50, 60, 5), "b_soya": ("soya", 200, 300, 25), "b_fruit": ("fruit", 100, 150, 10),
        "b_honey": ("honey", 0, 15, 5), "b_walnuts": ("walnuts", 10, 20, 5),
        "l_eggs": ("egg", 100, 150, 50), "l_bread": ("gf_bread", 76, 114, 38), "l_tuna": ("tuna", 0, 56, 56),
        "s_yog": ("soya_yog", 100, 200, 25), "s_pb": ("pb", 10, 20, 5),
    },
    "robert": {
        "b_skyr": ("skyr", 200, 350, 50), "b_oats": ("oats", 50, 100, 5), "b_fruit": ("fruit", 100, 200, 10),
        "b_honey": ("honey", 10, 10, 5), "b_walnuts": ("walnuts", 10, 40, 5),  # honey 10 g here + 20 g evening = 30 g (Simon 21:14: keep honey; NHS free-sugar limit 30 g)
        "l_wrap": ("wrap", 124, 186, 62), "l_chicken": ("chicken", 120, 200, 10), "l_cheddar": ("cheddar", 20, 40, 5),
        "s_banana": ("banana", 120, 240, 120), "s_ricecake": ("ricecake", 16.6, 49.8, 8.3), "s_pb": ("pb", 15, 30, 5), "s_skyr": ("skyr", 150, 300, 50),
        "e_skyr": ("skyr", 150, 300, 50), "e_honey": ("honey", 20, 20, 5),
    },
    "sam": {
        "b_oats": ("oats", 80, 100, 5), "b_milk": ("milk", 250, 300, 25), "b_pb": ("pb", 10, 20, 5),
        "l_chicken": ("chicken", 110, 140, 10), "l_cheddar": ("cheddar", 20, 30, 5),
    },
}
REST_FIXED = {
    "anna": {"l_tom": ("cherry_tom", 100), "s_banana": ("banana", 120)},
    "robert": {"l_salad": ("salad", 50), "l_apple": ("apple", 150)},
    "sam": {"b_banana": ("banana", 120), "l_wrap": ("wrap", 124), "l_salad": ("salad", 50), "l_apple": ("apple", 150)},
}


def rest_totals(who, x):
    t = np.zeros(4)
    for (food, *_), v in zip(REST_VARS[who].values(), x):
        t += mac(food, v)
    for food, g in REST_FIXED[who].values():
        t += mac(food, g)
    return t


# Protein in each main meal, about 0.4 g/kg (Food - Protein, Food - Meal Timing: Schoenfeld & Aragon 2018; Helms 2014 for the meals
# either side of training). Added 14 Dec 21:05 after Simon asked to check dad's food against TNF and our sources.
MEAL_MIN_P = {"robert": {"b": 36, "l": 36, "s": 36}}


def meal_protein(who, x):
    t = {}
    for (key, (food, *_)), v in zip(REST_VARS[who].items(), x):
        t[key[0]] = t.get(key[0], 0) + mac(food, v)[1]
    for key, (food, g) in REST_FIXED[who].items():
        t[key[0]] = t.get(key[0], 0) + mac(food, g)[1]
    return t


def rest_loss(who, x, avg_dinner):
    kcal, p, c, f = rest_totals(who, x) + avg_dinner
    T = DAY_TARGET[who]
    e = [(kcal - T["kcal"]) / T["kcal"], (p - T["p"]) / T["p"] * 1.5, (c - T["c"]) / T["c"], (f - T["f"]) / T["f"]]
    short = max(0, T["p"] - p) / T["p"] * 4
    meal = 0
    if who in MEAL_MIN_P:
        mp = meal_protein(who, x)
        meal = sum((max(0, lo - mp.get(m, 0)) / lo * 3) ** 2 for m, lo in MEAL_MIN_P[who].items())
    return sum(v * v for v in e) + short ** 2 + meal


def solve_rest(who, avg_dinner):
    V = REST_VARS[who]
    lo = [v[1] for v in V.values()]
    hi = [v[2] for v in V.values()]
    steps = [v[3] for v in V.values()]
    r = minimize(lambda x: rest_loss(who, x, avg_dinner), [(a + b) / 2 for a, b in zip(lo, hi)], bounds=list(zip(lo, hi)), method="L-BFGS-B")
    x = [min(max(round(v / s) * s, a), b) for v, s, a, b in zip(r.x, steps, lo, hi)]
    best = (rest_loss(who, x, avg_dinner), x)
    improved = True
    while improved:
        improved = False
        for i, s in enumerate(steps):
            for d in (-s, s):
                y = list(best[1])
                y[i] = round(y[i] + d, 3)
                if lo[i] - 1e-9 <= y[i] <= hi[i] + 1e-9:
                    L = rest_loss(who, y, avg_dinner)
                    if L < best[0] - 1e-12:
                        best, improved = (L, y), True
    return dict(zip(V.keys(), best[1]))


def run():
    out = {"dinners": {}, "rest": {}, "days": {}}
    for d in DINNERS:
        out["dinners"][d["id"]] = {who: solve_dinner(d, who) for who in ("simon", "robert", "sam", "anna")}
    for who in ("anna", "sam", "robert"):
        avg = np.mean([out["dinners"][i][who]["t"] for i in WEEK], axis=0)
        out["rest"][who] = solve_rest(who, avg)
    for who in ("anna", "sam", "simon", "robert"):
        rest = SIMON_REST if who == "simon" else rest_totals(who, list(out["rest"][who].values()))
        out["days"][who] = {d["id"]: rest + out["dinners"][d["id"]][who]["t"] for d in DINNERS}
        out["days"][who]["_rest"] = rest
    return out


if __name__ == "__main__":
    o = run()
    for d in DINNERS:
        print(f"\n{d['title']}")
        for who in ("simon", "robert", "sam", "anna"):
            r = o["dinners"][d["id"]][who]
            k, p, c, f = r["t"]
            print(f"  {who:6} k={r['k']:.1f} {d['side'][0]}={r['side']:.0f}  -> {k:.0f} kcal P{p:.0f} C{c:.0f} F{f:.1f}")
    for who in ("anna", "sam", "robert"):
        print(who, o["rest"][who])
    for who in ("anna", "sam", "simon", "robert"):
        print(f"\n{who} day (target {DAY_TARGET[who]}):")
        print("  rest:", np.round(o["days"][who]["_rest"]))
        for d in DINNERS:
            k, p, c, f = o["days"][who][d["id"]]
            print(f"  {d['id']:10} {k:5.0f} kcal P{p:4.0f} C{c:4.0f} F{f:4.0f}")
