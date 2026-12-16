"""Builds the 4 food plans (Anna, Sam, Simon, Robert) and the family shopping list from plan3.py. 14 Dec 2026."""
import json
import math
from plan3 import DINNERS, WEEK, DAYS, FOOD, NAMES, mac, run, rest_totals, REST_FIXED, DAY_TARGET

o = run()
ORDER = ("simon", "robert", "sam", "anna")
WHO = {  # how each plan names the others
    "anna": {"anna": "you", "simon": "Simon", "sam": "Sam", "robert": "Robert"},
    "sam": {"sam": "you", "simon": "Simon", "anna": "your mum", "robert": "your dad"},
    "simon": {"simon": "you", "sam": "Sam", "anna": "mum", "robert": "dad"},
    "robert": {"robert": "you", "simon": "Simon", "sam": "Sam", "anna": "Anna"},
}
EACH = {"pepper": ("pepper", 160), "onion": ("onion", 150), "carrot": ("carrot", 80)}
# Cooked weight / raw weight (meat loses water, sauces simmer down). Used to turn shares into grams.
YIELD = {"chicken": 0.75, "turkey": 0.75, "beef": 0.72, "pepper": 0.85, "onion": 0.8, "sweetcorn": 1.0, "oil": 1.0,
         "beans": 1.0, "tomatoes": 0.8, "carrot": 0.9, "puree": 1.0, "stirfry": 0.9, "tamari": 1.0, "peas": 1.0}


def cooked_pot(d):
    tot, _ = pot_total(d)
    return sum(g * YIELD[f] for f, g in tot.items())


def r10(x):
    return int(10 * round(x / 10))
TIN = {"tomatoes": ("tin", 400), "beans": ("tin", 240), "sweetcorn": ("tin", 260)}


def r5(x):
    return int(5 * round(x / 5))


def fmt_g(food, g):
    if food == "oil":
        return f"{round(g)} g"
    if food == "tamari":
        return f"{r5(g)} ml"
    return f"{r5(g)} g"


def kcal(t):
    return f"{round(t[0] / 10) * 10:,}"


def pot_total(d):
    ks = sum(o["dinners"][d["id"]][w]["k"] for w in ORDER)
    return {f: g * ks for f, g in d["pot"].items()}, ks


def count_words(food, g):
    if food in EACH:
        n = g / EACH[food][1]
        n = max(1, round(n * 2) / 2)
        word = EACH[food][0] + ("s" if n > 1 else "")
        return f" ({n:g} {word})".replace(".5 ", "½ ").replace("(0½", "(½")
    if food in TIN:
        n = g / TIN[food][1]
        for top, words in ((0.6, "about half a tin"), (0.8, "about ¾ of a tin"), (1.15, "about 1 tin"), (1.35, "about 1¼ tins"), (1.65, "about 1½ tins"), (2.2, "about 2 tins")):
            if n <= top:
                return f" ({words})"
        return f" (about {round(n)} tins)"
    if food == "oil":
        return " (about 1 tbsp)" if 12 <= g <= 17 else f" (about {max(1, round(g / 5))} tsp)"
    return ""


def pot_note(d, me):
    tot, _ = pot_total(d)
    names = WHO[me]
    if d["shared"]:
        bits = []
        for f, g in tot.items():
            label = NAMES[f].split(" (")[0].lower()
            amount = f"{round(g)} g" if f == "oil" else (f"{r5(g)} ml" if f == "tamari" else f"{int(10 * round(g / 10))} g")
            bits.append(f"{amount} {label}{count_words(f, g)}")
        ks = sum(o["dinners"][d["id"]][w]["k"] for w in ORDER)
        cp = cooked_pot(d)
        share = ", ".join(f"{names[w]} about {r10(cp * o['dinners'][d['id']][w]['k'] / ks)} g" for w in (me,) + tuple(w for w in ORDER if w != me))
        return f"The pot for all 4 of you: {', '.join(bits)}. Cooked, it weighs about {r10(cp):,} g: {share}. {d['how']}"
    fish = sum(o["dinners"][d["id"]][w]["k"] * d["pot"]["salmon"] for w in ORDER)
    return f"For all 4 of you: about {r10(fish)} g salmon (about {round(fish / 90)} fillets), plus each person's own potatoes and peas below. {d['how']}"


def dinner_meals(me):
    meals = []
    for i, d in enumerate(DINNERS, 1):
        r = o["dinners"][d["id"]][me]
        items = []
        if d["shared"]:
            ks = sum(o["dinners"][d["id"]][w]["k"] for w in ORDER)
            pct = round(100 * r["k"] / ks)
            items.append({"food": "Your portion of the cooked pot", "amount": f"about {r10(cooked_pot(d) * r['k'] / ks)} g ({pct}%)"})
            for f, g in d["pot"].items():
                items.append({"food": f"In your share: {NAMES[f].replace(' (raw)', ', raw')}", "amount": fmt_g(f, g * r["k"])})
        else:
            for f, g in d["pot"].items():
                amt = fmt_g(f, g * r["k"])
                if f == "salmon":
                    amt += f" (about {max(1, round(g * r['k'] / 90))} fillets)"
                items.append({"food": NAMES[f], "amount": amt})
        side = d["side"][0]
        items.append({"food": NAMES[side], "amount": f"{r5(r['side'])} g"})
        t = r["t"]
        meals.append({
            "group": "Dinner: pick one of 5",
            "label": d["label"],
            "name": f"Dinner {i}: {d['title']} (about {kcal(t)} kcal)",
            "items": items,
            "note": pot_note(d, me),
            "macros": {"kcal": round(t[0]), "p": round(t[1]), "c": round(t[2]), "f": round(t[3])},
        })
    return meals


def day_range(me):
    days = [o["days"][me][d["id"]] for d in DINNERS]
    lo = [min(x[i] for x in days) for i in range(4)]
    hi = [max(x[i] for x in days) for i in range(4)]
    def rng(i, unit=""):
        a, b = round(lo[i]), round(hi[i])
        if i == 0:
            a, b = round(a / 10) * 10, round(b / 10) * 10
            return f"{a:,}" if a == b else f"{a:,} to {b:,}"
        return f"{a}" if a == b else f"{a} to {b}"
    week = sum(o["days"][me][i] for i in WEEK) / 7
    return rng(0), rng(1), rng(2), rng(3), week


WEEK_NOTE = ("The week this shopping list is for: " + ", ".join(f"{DAYS[i]} {next(d['label'] for d in DINNERS if d['id'] == w).lower()}" for i, w in enumerate(WEEK))
             + ". Cook the mince and the bolognese once for 2 nights each and keep the second half in the fridge. Swap the days round as you like.")
GLUTEN_NOTE = ("Every dinner is dairy free and gluten free, so it suits your mum, and none is spicy, for your dad. Grain foods (oats, bread, pasta, noodles) must say gluten free on the pack. "
               "Normal soy sauce, stock cubes, gravy granules and ready-made spice mixes often have wheat in them, so use plain spices and tamari.")
WEIGH_NOTE = ("Weigh rice, pasta and noodles dry, potatoes raw, and meat and fish raw. For your portion of a pot: put your plate on the scales, zero them, and spoon on your grams. "
              "Pots cook down a bit differently each time, so if a pot looks much bigger or smaller than its weight here, weigh the whole pot (take the pan's weight off) and take your % of it instead.")


def anna_plan():
    x = o["rest"]["anna"]
    eggs = int(x["l_eggs"] / 50)
    slices = round(x["l_bread"] / 38)
    rest = rest_totals("anna", list(x.values()))
    b = sum(mac(f, x[k]) for k, f in (("b_oats", "gf_oats"), ("b_soya", "soya"), ("b_fruit", "fruit"), ("b_honey", "honey"), ("b_walnuts", "walnuts")))
    l = mac("egg", x["l_eggs"]) + mac("gf_bread", x["l_bread"]) + mac("cherry_tom", 100) + mac("tuna", x["l_tuna"])
    s = mac("soya_yog", x["s_yog"]) + mac("banana", 120) + mac("pb", x["s_pb"])
    kc, p, c, f, week = day_range("anna")
    meals = [
        {"name": f"Breakfast: gluten free porridge (about {kcal(b)} kcal)", "items": [
            {"food": "Gluten free porridge oats (Sainsbury's Free From)", "amount": f"{x['b_oats']} g"},
            {"food": "Alpro soya drink, original (cook the oats in it)", "amount": f"{x['b_soya']} ml"},
            {"food": "Frozen summer fruits", "amount": f"{x['b_fruit']} g"},
            {"food": "Runny honey", "amount": f"{x['b_honey']} g (1 tbsp)" if x["b_honey"] == 15 else f"{x['b_honey']} g"},
            {"food": "Walnuts", "amount": f"{x['b_walnuts']} g"}]},
        {"name": f"Lunch: eggs on gluten free toast (about {kcal(l)} kcal)", "items": [
            {"food": "Medium eggs (boiled, poached, or scrambled in a non-stick pan with no butter or milk)", "amount": f"{eggs}"},
            {"food": "Gluten free brown bread (Sainsbury's Free From)", "amount": f"{slices} slices"},
            {"food": "Cherry tomatoes", "amount": "100 g (about 8)"}] + ([{"food": "Tuna in spring water, drained", "amount": f"{x['l_tuna']} g"}] if x["l_tuna"] else [])},
        {"name": f"Snack (about {kcal(s)} kcal)", "items": [
            {"food": "Alpro plain soya yogurt", "amount": f"{x['s_yog']} g"},
            {"food": "Banana", "amount": "1"},
            {"food": "Smooth peanut butter", "amount": f"{x['s_pb']} g (1 tbsp)" if x["s_pb"] == 15 else f"{x['s_pb']} g"}]},
    ] + dinner_meals("anna")
    T = DAY_TARGET["anna"]
    return {
        "title": "Your food: 2,050 kcal, 110 g protein",
        "calories": T["kcal"], "protein_g": T["p"], "carbs_g": T["c"], "fat_g": T["f"],
        "summary": "Built for building muscle: about your maintenance to 5% over, so you gain slowly and mostly muscle. No dairy and no gluten anywhere. 4 meals. Dinner is one of 5 family dinners, the same food as Simon, Sam and Robert, in your amount.",
        "meals": meals,
        "supplements": [{"name": "Creatine monohydrate (optional)", "dose": "3 to 5 g", "when": "Once a day, any time, in water",
                         "why": "The best-proven supplement for strength and muscle, and you said you're open to it. Plain creatine has no dairy or gluten. Not needed to hit your numbers."}],
        "swaps": ["Eggs ↔ a small tin of tuna in spring water (about 110 g drained) on the same toast",
                  "Walnuts ↔ almonds (same weight)",
                  "Summer fruits ↔ any fruit (about the same weight)",
                  "Any dinner ↔ any of the other 4, any night"],
        "notes": [
            f"Your day comes to {kc} kcal: {p} g protein, {c} g carbs and {f} g fat, depending on the dinner. Potato nights (mince and mash, and salmon) are a little lower in carbs. Over the week it averages about {round(week[0] / 10) * 10:,} kcal and {round(week[1])} g protein.",
            "Every dinner is also free of spice, because Robert can't have it.",
            "No dairy: no milk, butter, cheese, yogurt or cream. The Alpro soya drink and yogurt have calcium added, which helps make up for the dairy.",
            "No gluten: anything made from grain (oats, bread, pasta, noodles) must say gluten free on the pack. Rice, potatoes, meat, fish, eggs, fruit, veg, nuts and plain spices are gluten free already. If you have coeliac disease, also keep your food away from crumbs: your own toaster or toaster bags, and clean boards and pans.",
            WEIGH_NOTE, WEEK_NOTE,
            "Weigh yourself most mornings. If the weekly average isn't going up slowly (about 0.25 kg a week) after 2 weeks, your coach adds about 100 kcal.",
        ],
    }


def sam_plan():
    x = o["rest"]["sam"]
    b = mac("oats", x["b_oats"]) + mac("milk", x["b_milk"]) + mac("pb", x["b_pb"]) + mac("banana", 120)
    l = mac("wrap", 124) + mac("chicken", x["l_chicken"]) + mac("cheddar", x["l_cheddar"]) + mac("salad", 50) + mac("apple", 150)
    kc, p, c, f, week = day_range("sam")
    meals = [
        {"name": f"Breakfast: porridge (about {kcal(b)} kcal)", "items": [
            {"food": "Porridge oats", "amount": f"{x['b_oats']} g"},
            {"food": "Semi-skimmed milk", "amount": f"{x['b_milk']} ml"},
            {"food": "Smooth peanut butter, stirred in", "amount": f"{x['b_pb']} g"},
            {"food": "Banana, sliced on top", "amount": "1"}]},
        {"name": f"Lunch: chicken wraps (about {kcal(l)} kcal)", "items": [
            {"food": "Wholemeal tortilla wraps", "amount": "2"},
            {"food": "Chicken breast (raw weight; cook a batch for the week)", "amount": f"{x['l_chicken']} g"},
            {"food": "Grated mature cheddar", "amount": f"{x['l_cheddar']} g"},
            {"food": "Salad: lettuce, cucumber, tomato", "amount": "50 g"},
            {"food": "Apple", "amount": "1"}]},
    ] + dinner_meals("sam")
    T = DAY_TARGET["sam"]
    return {
        "title": "Your food: 2,150 kcal, 120 g protein",
        "calories": T["kcal"], "protein_g": T["p"], "carbs_g": T["c"], "fat_g": T["f"],
        "summary": "A gentle cut: about 300 kcal under your maintenance, so you lose fat slowly while you keep growing and getting stronger. 3 meals, whole foods only. Dinner is one of 5 family dinners, the same food as your mum, your dad and Simon, in your amount.",
        "meals": meals,
        "supplements": [],
        "swaps": ["Chicken ↔ a tin of tuna in water, drained, or turkey breast (same weight)",
                  "Wraps ↔ 3 slices of wholemeal bread",
                  "Apple ↔ any fruit",
                  "Any dinner ↔ any of the other 4, any night"],
        "notes": [
            f"Your day comes to {kc} kcal: {p} g protein, {c} g carbs and {f} g fat, depending on the dinner. Potato nights (mince and mash, and salmon) are a little lower in carbs. Over the week it averages about {round(week[0] / 10) * 10:,} kcal.",
            GLUTEN_NOTE, WEIGH_NOTE, WEEK_NOTE,
            "Weigh yourself most mornings. Aim to lose about 0.25 to 0.5 kg a week. Don't eat less than this: you're still growing, so your coach changes it, not you.",
        ],
    }


def robert_plan():
    x = o["rest"]["robert"]
    wraps = round(x["l_wrap"] / 62)
    cakes = round(x["s_ricecake"] / 8.3)
    bananas = round(x["s_banana"] / 120)
    b = mac("skyr", x["b_skyr"]) + mac("oats", x["b_oats"]) + mac("fruit", x["b_fruit"]) + mac("honey", x["b_honey"]) + mac("walnuts", x["b_walnuts"])
    l = mac("wrap", x["l_wrap"]) + mac("chicken", x["l_chicken"]) + mac("cheddar", x["l_cheddar"]) + mac("salad", 50) + mac("apple", 150)
    s = mac("banana", x["s_banana"]) + mac("ricecake", x["s_ricecake"]) + mac("pb", x["s_pb"]) + mac("skyr", x["s_skyr"])
    e = mac("skyr", x["e_skyr"]) + mac("honey", x["e_honey"])
    kc, p, c, f, week = day_range("robert")
    T = DAY_TARGET["robert"]
    dm = dinner_meals("robert")
    meals = [
        {"name": f"Breakfast: skyr, oats and fruit (about {kcal(b)} kcal)", "items": [
            {"food": "Arla skyr natural", "amount": f"{x['b_skyr']} g"},
            {"food": "Porridge oats (stir in raw, or soak overnight)", "amount": f"{x['b_oats']} g"},
            {"food": "Frozen summer fruits", "amount": f"{x['b_fruit']} g"},
            {"food": "Runny honey", "amount": f"{x['b_honey']} g"},
            {"food": "Walnuts", "amount": f"{x['b_walnuts']} g"}]},
        {"name": f"Lunch: chicken wraps to take to work (about {kcal(l)} kcal)", "items": [
            {"food": "Wholemeal tortilla wraps", "amount": f"{wraps}"},
            {"food": "Chicken breast (raw weight; cook a batch for the week)", "amount": f"{x['l_chicken']} g"},
            {"food": "Grated mature cheddar", "amount": f"{x['l_cheddar']} g"},
            {"food": "Salad: lettuce, cucumber, tomato", "amount": "50 g"},
            {"food": "Apple", "amount": "1"}]},
        {"name": f"Before training: 1 to 2 hours before (about {kcal(s)} kcal)", "items": [
            {"food": "Bananas", "amount": f"{bananas}"},
            {"food": "Unsalted rice cakes", "amount": f"{cakes}"},
            {"food": "Smooth peanut butter (on the rice cakes)", "amount": f"{x['s_pb']} g"},
            {"food": "Arla skyr natural (for protein before training)", "amount": f"{x['s_skyr']} g"}]},
    ] + dm + [
        {"name": f"Evening (about {kcal(e)} kcal)", "items": [
            {"food": "Arla skyr natural", "amount": f"{x['e_skyr']} g"},
            {"food": "Runny honey", "amount": f"{x['e_honey']} g"}]},
    ]
    share = round(sum(100 * o["dinners"][d["id"]]["robert"]["k"] / sum(o["dinners"][d["id"]][w]["k"] for w in ORDER) for d in DINNERS if d["shared"]) / 4)
    return {
        "title": "Your food: 3,400 kcal, 210 g protein",
        "calories": T["kcal"], "protein_g": T["p"], "carbs_g": T["c"], "fat_g": T["f"],
        "summary": "Built for a slow lean bulk: about your maintenance, so you keep building without gaining much fat. 5 meals with very little cooking, and a lunch you can take to work. Dinner is one of 5 family dinners, the same food as Simon, Anna and Sam, in your amount. Nothing spicy.",
        "meals": meals,
        "supplements": ROBERT_SUPPS,
        "swaps": ["Skyr ↔ 0% fat Greek style yogurt (same weight)",
                  "Chicken ↔ a tin of tuna in water, drained, or turkey breast (same weight)",
                  f"{wraps} wraps ↔ 5 slices of wholemeal bread",
                  "Walnuts ↔ almonds or mixed nuts (same weight)",
                  "Any dinner ↔ any of the other 4, any night"],
        "notes": [
            f"Your day comes to {kc} kcal: {p} g protein, {c} g carbs and {f} g fat, depending on the dinner.",
            "You train in the evening: have the before-training snack 1 to 2 hours before you go, and dinner after.",
            "Every dinner is dairy free and gluten free for Anna, and none is spicy.",
            WEIGH_NOTE, WEEK_NOTE,
            "You picked \"Other\" for your diet without saying what. Tell your coach if there's anything you don't eat.",
            "Every main meal, the before-training snack included, has about 40 g protein or more, so your protein is spread through the day.",
            "Supplements by time of day: morning with breakfast, vitamin D, vitamin B, vitamin C and 2 fish oil; afternoon, magnesium and zinc; dinner, 2 fish oil; creatine any time. No multivitamin needed on top.",
            "Supplements: if you take any medicines, check with your GP or pharmacist before starting them (fish oil, for example, can matter with blood thinners). Plain fish oil, not cod liver oil.",
            "No pre-workout or caffeine needed: you train in the evening and caffeine late in the day can spoil your sleep. No protein powder needed either: your food already gives 210 g protein.",
            "Weigh yourself most mornings. This starts at about your maintenance. If the weekly average isn't creeping up (about 0.1 to 0.25 kg a week) after 2 to 3 weeks, your coach adds about 100 kcal; if it goes up faster, your coach takes a little off.",
        ],
        "_share": share,
    }


# Robert's supplements (14 Dec, Simon: "add all the extra supplements he should take as well like from creatine to maybe omega 3 to general vitamins").
# Prices: Sainsbury's online, Dec 2026 (rough).
ROBERT_SUPPS = [  # 16 Dec 14:57, Simon: "magnesium should be their for sleep same as zinc both taken in afternoon and in mornings vitamin b and vitamin c and 2 fish oils so 4 a day in total"
    {"name": "Creatine monohydrate", "dose": "5 g (1 level scoop)", "when": "Once a day, every day (rest days too). Stir into a glass of water or your before-training skyr",
     "why": "The best-proven supplement for strength and muscle. 5 g suits your size. It takes about 3 to 4 weeks to build up in your muscles, so keep taking it. Plain creatine monohydrate powder, 250 g, about £8 to £9 at Sainsbury's (about 7 weeks)."},
    {"name": "Vitamin D", "dose": "25 µg (1,000 IU), 1 tablet", "when": "Morning, with breakfast, October to March (all year if you're rarely outside in daylight)",
     "why": "UK advice is that everyone should consider vitamin D in autumn and winter, as there isn't enough sun to make it, and food alone won't cover it. 25 µg is a safe dose for adults (don't go over 100 µg a day in total). Sainsbury's Vitamin D 25 µg, 90 tablets, about £3.50."},
    {"name": "Vitamin B complex", "dose": "1 tablet (Vitabiotics Ultra B Complex)", "when": "Morning, with breakfast",
     "why": "All 8 B vitamins, which help turn food into energy and reduce tiredness. 1 a day gives 5 mg of vitamin B6; with the little in the magnesium that's 6.4 mg, under the 10 mg a day UK limit for B6 from supplements (more over a long time can cause tingling and numbness). Vitabiotics Ultra B Complex, 60 tablets, about £5 at Sainsbury's (2 months)."},
    {"name": "Vitamin C", "dose": "500 mg, 1 tablet", "when": "Morning, with breakfast",
     "why": "Supports the immune system and helps reduce tiredness. 500 mg is well under 1,000 mg a day, above which it can upset the stomach. Sainsbury's Slow Release Vitamin C 500 mg, 60 tablets, about £3.40 (2 months)."},
    {"name": "Omega-3 fish oil", "dose": "4 capsules a day (about 1,000 mg EPA and DHA)", "when": "2 with breakfast and 2 with dinner",
     "why": "Omega-3 for general health, on top of Friday's salmon. Check the back of the pack for EPA and DHA, not the big number on the front. Plain fish oil, not cod liver oil. Ask your GP first if you're on blood thinners. Sainsbury's Omega 3 Fish Oil 1000 mg, 180 capsules, about £13 (about 6 weeks at 4 a day)."},
    {"name": "Magnesium", "dose": "375 mg, 1 tablet", "when": "Afternoon",
     "why": "Taken to help sleep and recovery; magnesium also helps reduce tiredness. 375 mg stays under 400 mg a day from supplements (more can upset the stomach). Sainsbury's Magnesium 375 mg (with a little vitamin B6), 60 tablets, about £4.40 (2 months)."},
    {"name": "Zinc", "dose": "15 mg, 1 tablet", "when": "Afternoon, with the magnesium",
     "why": "Taken to help sleep and recovery; zinc also supports the immune system. Keep zinc from supplements at 25 mg a day or less: more over a long time can lower copper and lead to anaemia. Sainsbury's Zinc 15 mg, 60 tablets, about £1.75 (2 months)."},
]
# Dad's own supplement lines on his copy of the family list (16 Dec: the other three plans are live, so the shared list stays as it is)
ROBERT_EXTRAS = [
    ("Sainsbury's", "Vitabiotics Ultra B Complex, 60 tablets", "1, if you're out", "£5.00", "(Robert; lasts 2 months)"),
    ("Sainsbury's", "Immune slow release vitamin C 500mg, 60 tablets", "1, if you're out", "£3.40", "(Robert; lasts 2 months)"),
    ("Sainsbury's", "Magnesium 375mg tablets, 60", "1, if you're out", "£4.40", "(Robert; lasts 2 months)"),
    ("Sainsbury's", "Zinc 15mg tablets, 60", "1, if you're out", "£1.75", "(Robert; lasts 2 months)"),
]


def simon_plan(v1):
    c = json.loads(json.dumps(v1))
    for k in ("shopping", "shopping_title", "shopping_note"):
        c.pop(k, None)
    meals = [m for m in c["meals"] if not m["name"].startswith("Dinner")]
    snacks = [m for m in meals if m["name"].startswith("Snacks")]
    others = [m for m in meals if not m["name"].startswith("Snacks")]
    c["meals"] = others + dinner_meals("simon") + snacks
    kc, p, cc, f, week = day_range("simon")
    c["summary"] = ("Your own food plan, from your tracking app (7 Dec 2026). Breakfast, lunch and snacks stay the same each day. "
                    "Dinner is one of 5 family dinners (no dairy or gluten for mum, no spice for dad), sized so your day hits your numbers.")
    c["notes"] = [
        "Breakfast, lunch and snacks come to about 2,060 kcal (about 110 g protein, 320 g carbs and 40 g fat). Each dinner is about 70 g protein, 80 g carbs and 10 g fat.",
        f"With any of the 5 dinners your day comes to {kc} kcal: {p} g protein, {cc} g carbs and {f} g fat.",
        WEIGH_NOTE, WEEK_NOTE,
        "Amounts are as you log them in your tracking app.",
    ]
    return c


# ---------- shopping list ----------
# product: (shop, item, pack size in g/ml/count, price, unit word)
PRODUCTS = {
    "oats": ("Lidl", "Crownfield porridge oats, 1 kg", 1000, 1.05, "bag"),
    "fruit": ("Lidl", "Freshona frozen summer fruits, 500 g", 500, 1.79, "bag"),
    "topper": ("Lidl", "Freshona frozen breakfast topper fruit, 500 g", 500, 1.99, "bag"),
    "walnuts": ("Lidl", "Alesto walnuts, 200 g", 200, 1.99, "bag"),
    "egg": ("Lidl", "Woodcote 12 medium free range eggs", 12, 2.49, "box"),
    "cherry_tom": ("Lidl", "Cherry tomatoes, 250 g", 250, 0.79, "punnet"),
    "banana": ("Lidl", "Bananas, loose", 1, 0.15, ""),
    "pb": ("Lidl", "Smooth peanut butter, 340 g", 340, 1.29, "jar"),
    "ricecake": ("Lidl", "Unsalted rice cakes, 100 g (about 12)", 12, 0.65, "pack"),
    "rice": ("Lidl", "Golden Sun basmati rice, 1 kg", 1000, 1.69, "bag"),
    "cheddar": ("Lidl", "Mature cheddar, 400 g", 400, 2.49, "block"),
    "chicken": ("Lidl", "British chicken breast fillets, 1 kg", 1000, 6.79, "pack"),
    "beef": ("Lidl", "British beef mince 5% fat, 500 g", 500, 4.99, "pack"),
    "wrap": ("Lidl", "Wholemeal tortilla wraps, 8 pack", 8, 1.09, "pack"),
    "milk": ("Lidl", "Semi-skimmed milk, 4 pints (2.27 L)", 2272, 1.45, "bottle"),
    "salad": ("Lidl", "Mixed salad, 200 g", 200, 0.79, "bag"),
    "apple": ("Lidl", "Apples, loose", 1, 0.30, ""),
    "beans": ("Lidl", "Red kidney beans in water, 400 g tin (240 g drained)", 240, 0.39, "tin"),
    "tomatoes": ("Lidl", "Chopped tomatoes, 400 g tin", 400, 0.42, "tin"),
    "sweetcorn": ("Lidl", "Sweetcorn in water, 326 g tin (260 g drained)", 260, 0.55, "tin"),
    "onion": ("Lidl", "Brown onions, 1 kg (about 7)", 1000, 0.89, "bag"),
    "pepper": ("Lidl", "Peppers, 3 pack", 480, 1.09, "pack"),
    "carrot": ("Lidl", "Carrots, 1 kg", 1000, 0.55, "bag"),
    "puree": ("Lidl", "Tomato purée, 200 g tube", 200, 0.55, "tube"),
    "stirfry": ("Lidl", "Stir fry vegetable mix, about 320 g", 320, 1.09, "bag"),
    "peas": ("Lidl", "Freshona frozen garden peas, 1 kg", 1000, 1.35, "bag"),
    "potato": ("Lidl", "White potatoes, 2 kg", 2000, 1.29, "bag"),
    "garlic": ("Lidl", "Garlic, 4 bulbs", 1, 0.69, "pack"),
    "lemon": ("Lidl", "Lemon", 1, 0.30, ""),
    "turkey": ("Sainsbury's", "British 2% fat turkey breast mince, 500 g", 500, 4.95, "pack"),
    "salmon": ("Sainsbury's", "Wild pink salmon fillets, frozen, 360 g (about 4)", 360, 5.50, "pack"),
    "salmon_tin": ("Sainsbury's", "Wild Pacific pink salmon, 105 g tin", 1, 1.85, "tin"),
    "gf_oats": ("Sainsbury's", "Free From oats (gluten free), 450 g", 450, 1.70, "bag"),
    "gf_bread": ("Sainsbury's", "Free From brown sliced bread (gluten free), 535 g", 535, 1.90, "loaf"),
    "soya": ("Sainsbury's", "Alpro soya original drink, 1 L", 1000, 2.10, "carton"),
    "soya_yog": ("Sainsbury's", "Alpro plain soya yogurt, 500 g", 500, 1.90, "tub"),
    "gf_spag": ("Sainsbury's", "Free From spaghetti (gluten free), 500 g", 500, 0.75, "bag"),
    "noodles": ("Sainsbury's", "Thai Dragon pad thai rice noodles (gluten free), 200 g", 200, 1.25, "pack"),
    "skyr": ("Sainsbury's", "Arla skyr natural, 1 kg", 1000, 3.20, "tub"),
    "honey": ("Sainsbury's", "Rowse runny honey, 340 g", 340, 3.00, "jar"),
    "cocopops": ("Sainsbury's", "Kellogg's Coco Pops, 480 g", 480, 3.30, "box"),
}
EXTRAS = [  # bought now and then, not every week
    ("Sainsbury's", "Kikkoman gluten free tamari, 250 ml", "1, if you're out", "£3.00", "(stir-fry; lasts about 5 weeks)"),
    ("Lidl", "Olive oil, 500 ml", "1, if you're out", "£3.99", "(all dinners; lasts about 6 weeks)"),
    ("Sainsbury's", "Creatine monohydrate powder (plain), 250 g", "1, if you're out", "£8.57", "(Robert, and Anna if she takes it; about 7 weeks for one person)"),
    ("Sainsbury's", "Bones vitamin D 25µg tablets, 90", "1, if you're out", "£3.50", "(Robert; lasts 3 months)"),
    ("Sainsbury's", "Omega 3 fish oil 1000mg capsules, 180", "1, if you're out", "£13.00", "(Robert; 2 a day, lasts 3 months)"),
    ("Lidl", "Plain dried herbs and spices: sweet smoked paprika, ground cumin, garlic granules, dried mixed herbs", "1 each, if you're out", "£2.76", "(nothing hot; check each says gluten free or has nothing but the herb or spice in it)"),
]


def shopping():
    need = {}   # product -> amount
    who = {}

    def add(p, amt, person):
        need[p] = need.get(p, 0) + amt
        who.setdefault(p, set()).add(person)

    # dinners for the week
    for night in WEEK:
        d = next(x for x in DINNERS if x["id"] == night)
        for w in ORDER:
            r = o["dinners"][night][w]
            for f, g in d["pot"].items():
                if f in ("oil", "tamari"):
                    continue
                add(f, g * r["k"], "dinners")
            add(d["side"][0], r["side"], "dinners")
        if night in ("fajita", "mince", "bolognese", "stirfry"):
            add("garlic", 1 / 8, "dinners")
        if night == "fish":
            add("lemon", 1, "dinners")
    # Anna's other meals
    xa = o["rest"]["anna"]
    for k, f in (("b_oats", "gf_oats"), ("b_soya", "soya"), ("b_fruit", "fruit"), ("b_honey", "honey"), ("b_walnuts", "walnuts"),
                 ("l_bread", "gf_bread"), ("s_yog", "soya_yog"), ("s_pb", "pb")):
        add(f, 7 * xa[k], "Anna")
    add("egg", 7 * xa["l_eggs"] / 50, "Anna")
    add("cherry_tom", 700, "Anna")
    add("banana", 7, "Anna")
    # Sam's other meals
    xs = o["rest"]["sam"]
    add("oats", 7 * xs["b_oats"], "Sam"); add("milk", 7 * xs["b_milk"], "Sam"); add("pb", 7 * xs["b_pb"], "Sam")
    add("banana", 7, "Sam"); add("wrap", 14, "Sam"); add("chicken", 7 * xs["l_chicken"], "Sam")
    add("cheddar", 7 * xs["l_cheddar"], "Sam"); add("salad", 350, "Sam"); add("apple", 7, "Sam")
    # Robert's other meals
    xr = o["rest"]["robert"]
    for k, f in (("b_skyr", "skyr"), ("e_skyr", "skyr"), ("b_oats", "oats"), ("b_fruit", "fruit"), ("b_honey", "honey"), ("e_honey", "honey"), ("b_walnuts", "walnuts"),
                 ("l_cheddar", "cheddar"), ("s_pb", "pb"), ("s_skyr", "skyr")):
        add(f, 7 * xr[k], "Robert")
    add("chicken", 7 * xr["l_chicken"], "Robert")
    add("wrap", 7 * round(xr["l_wrap"] / 62), "Robert"); add("salad", 350, "Robert"); add("apple", 7, "Robert")
    add("banana", 7 * round(xr["s_banana"] / 120), "Robert"); add("ricecake", 7 * round(xr["s_ricecake"] / 8.3), "Robert")
    # Simon's other meals (from his app)
    for f, g in (("skyr", 300), ("fruit", 300), ("honey", 90), ("walnuts", 20), ("oats", 50), ("chicken", 160), ("cheddar", 20), ("topper", 250), ("cocopops", 50)):
        add(f, 7 * g, "Simon")
    add("wrap", 14, "Simon"); add("ricecake", 42, "Simon")

    order = list(PRODUCTS)
    rows = []
    for p in order:
        if p not in need:
            continue
        shop, item, size, price, unit = PRODUCTS[p]
        n = math.ceil(need[p] / size - 0.03)
        if unit:
            amount = f"{n} {unit}{'s' if n > 1 and unit not in ('box',) else ''}".replace("boxs", "boxes").replace("loafs", "loaves").replace("pouchs", "pouches")
            if unit == "box" and n > 1:
                amount = f"{n} boxes"
        else:
            amount = str(n)
        people = who[p]
        names = [x for x in ("Anna", "Robert", "Sam", "Simon") if x in people]
        if "dinners" in people:
            note = "(dinners" + (", " + ", ".join(names) if names else "") + ")"
        else:
            note = "(all 4)" if len(names) == 4 else f"({', '.join(names)})"
        rows.append({"shop": shop, "item": item, "amount": amount, "price": f"£{n * price:.2f}", "note": note, "_need": need[p], "_n": n, "_size": size})
    rows.sort(key=lambda r: 0 if r["shop"] == "Lidl" else 1)
    for shop, item, amount, price, note in EXTRAS:
        rows.append({"shop": shop, "item": item, "amount": amount, "price": price, "note": note})
    return rows


if __name__ == "__main__":
    import sys
    v1 = json.load(open("simon-v1.json"))
    rows = shopping()
    total = sum(float(r["price"][1:]) for r in rows if "_n" in r)
    clean = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
    fam = {
        "shopping_title": "Family shopping list: Simon, Anna, Sam and Robert",
        "shopping_note": "One week for all four of you, bought together: Lidl first, then Sainsbury's for the gluten free things, turkey and salmon. Lidl doesn't put its prices online, so its prices are rough. Everything for the dinners and for Anna is dairy free and gluten free, and nothing is spicy.",
        "shopping": clean,
    }
    plans = {"anna": anna_plan(), "sam": sam_plan(), "simon": simon_plan(v1), "robert": robert_plan()}
    for k, p in plans.items():
        p.update(json.loads(json.dumps(fam)))
        if k == "robert":  # dad's supplements on his copy only; fish oil now 4 a day
            for r in p["shopping"]:
                if r["item"].startswith("Omega 3 fish oil"):
                    r["note"] = "(Robert; 4 a day, lasts about 6 weeks)"
            at = max(i for i, r in enumerate(p["shopping"]) if r["note"].startswith("(Robert")) + 1
            p["shopping"][at:at] = [{"shop": a, "item": b, "amount": c, "price": d, "note": e} for a, b, c, d, e in ROBERT_EXTRAS]
        p.pop("_share", None)
        for m in p["meals"]:
            m.pop("macros", None)
        json.dump(p, open(f"{k}-food-v3.json", "w"), ensure_ascii=False, indent=1)
    json.dump(fam, open("family-shopping-v3.json", "w"), ensure_ascii=False, indent=1)
    print(f"weekly total about £{total:.2f} (+ extras when you're out)")
    for r in rows:
        extra = f"  need {r['_need']:.0f} / {r['_n']}x{r['_size']}" if "_n" in r else ""
        print(f"{r['shop']:12} {r['item'][:58]:58} {r['amount']:22} {r['price']:7} {r['note']}{extra}")
