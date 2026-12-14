"""14 Dec 21:05: dad's food checked against TNF and the research notes (Simon 21:01). Updates the 4 food drafts in place:
dad's whole plan and why; the shared shopping list in Anna's, Sam's and Simon's drafts (plus the list's price in their why)."""
import json, hashlib
DRAFT = {"anna": "deb92b55-e96a-49ae-961e-93ba28f3f81e", "sam": "7afab42e-8c18-4320-a8b8-6eac81c5ecbc",
         "simon": "11830680-c74a-4123-9094-99dbbeb66316", "robert": "46e219e3-2fde-49c6-beea-ab4f22fde002"}
SIMON = "Simon (14 Dec, 21:01): \"ok now use tnf and other to go through this food plan one by one and check weather it all meets the criteria of what they say and supplements too the supplements i gave where examples so use tnf and other the source we made a see what they say and change what is needed\"."
SPICE = "Simon (14 Dec): \"get rid of the hot one from dinners my dad cant do spice\"."
LIST_EFFECT = "About £234 a week for all four (was about £181 for three). Lidl prices are rough (not online)."
ROBERT_WHY = [
 {"point": "3,400 kcal (checked: passes)", "why": "Maintenance about 3,390-3,590 kcal (99.8 kg x 34-36: on his feet a lot). Lean bulk / maingain: maintenance to +5% (Coaching Rules); bottom end as he's 'in between' and has dieted for over 6 months. TNF: start from a sensible guess, watch the scale for weeks, gain slowly (0.25-0.75 lb a week) and change about 100 kcal at a time. TNF also says people at 25-30%+ body fat should lose fat first: his body fat isn't known, so the first photos and 2 weeks of weigh-ins decide whether he stays here or does a slow cut first.", "effect": "Slow gain, about 0.1-0.25 kg a week; change by about 100 kcal after 2-3 weeks."},
 {"point": "210 g protein, 90 g fat, 430 g carbs (protein up from 200)", "why": SIMON + " Protein 2.1 g/kg: rules 1.6-2.2, clients 40+ at the top end (Morton 2018: protein helped older people less); TNF thinks about 1.6 g/kg is enough, so this is generous, not short. Fat about 24% (rules 20-30%; TNF: very low fat is bad for natural lifters). Carbs the rest, before training and at dinner (TNF: carbs before training help).", "effect": "The day comes to 3,420-3,440 kcal, 210 g protein, 425-430 g carbs, 89-91 g fat, depending on the dinner."},
 {"point": "Protein in every main meal (changed)", "why": "Food - Protein and Food - Meal Timing: about 0.4 g/kg a meal over at least 4 meals (Schoenfeld & Aragon 2018), and 0.4-0.5 g/kg in the meals either side of training (Helms 2014). His before-training snack only had 26 g.", "effect": "Milk swapped for 200 g skyr in the before-training snack: 36 g protein now. Breakfast 40 g, lunch 57 g, dinner 60 g, evening 17 g."},
 {"point": "Omega-3 from food, not capsules (changed)", "why": "TNF eats 4 oz of salmon every day for his omega-3 (food first). NHS: at least 2 portions of fish a week, 1 oily; Which?: about 450 mg EPA and DHA a day. Dad only had fish once a week. A Sainsbury's 105 g tin of pink salmon has about 1.1 g EPA and DHA.", "effect": "Salmon instead of chicken in his wraps 2 days a week: with Friday's salmon, about 4 g EPA and DHA a week (roughly 600 mg a day). Fish oil capsules out; they're the back-up if he won't eat tinned salmon."},
 {"point": "Supplements: creatine and vitamin D only (changed)", "why": SIMON + " Creatine: the best-backed supplement (ISSN), 5 g suits his size. Vitamin D: NHS autumn and winter advice; food can't cover it. Multivitamin out: NHS says most people get all they need from a varied, balanced diet, and his has at least 6 portions of fruit and veg a day plus wholegrains, meat, fish and dairy. Fish oil out: the salmon covers it. No caffeine (evening training; TNF: sleep matters). No protein powder (food gives 210 g).", "effect": "Creatine 5 g a day, vitamin D 25 µg October to March. About £6 a month (was about £12). GP or pharmacist check if he takes medicines."},
 {"point": "Food quality (checked: passes, honey trimmed)", "why": "TNF: food quality matters, not just macros; mostly whole foods; keep foods you overeat out of the house. NHS: adults no more than 30 g of free sugars a day (honey counts).", "effect": "Whole foods throughout; honey capped at 25 g a day (about 20 g sugar); fruit 160 g at breakfast, an apple, 2 bananas and veg at every dinner."},
 {"point": "5 meals, very little cooking", "why": "His answers: 5 meals a day, cooks as little as possible, batch cooks 2-3 times a week, fridge and microwave at work. Food style left to the coach.", "effect": "No-cook breakfast, wraps to take to work with a batch of chicken (or a tin of salmon), a before-training snack, the family dinner and a small evening snack."},
 {"point": "Dinner: the 5 family dinners", "why": SPICE + " Same dinners as Simon, Anna and Sam.", "effect": "About 60 g protein and 110 g carbs a night; he takes about 25% of each pot. Dairy and gluten stay out of the dinners for Anna."},
 {"point": "Diet: 'Other' with no detail", "why": "He picked 'Other' without saying what.", "effect": "Plan written with no limits; a note asks him to tell his coach if there's anything he doesn't eat."},
 {"point": "Steroid answer: Yes, now", "why": "Simon (14 Dec): \"the steroid thing does not matter that much i just want to know when i am coaching someone\".", "effect": "Plan built the normal way. Nothing about steroids or PEDs in it."},
 {"point": "Family shopping list for all four", "why": "Simon (14 Dec): \"add this to the one me my brother and mum are on so we can all use one shopping list also same goes for the dinners\". Lidl and Sainsbury's.", "effect": LIST_EFFECT},
]

def lit(x):
    s = json.dumps(x, ensure_ascii=False); assert "$c$" not in s; return "$c$" + s + "$c$::jsonb"

def pg(x):
    if isinstance(x, dict):
        ks = sorted(x, key=lambda k: (len(k.encode()), k.encode()))
        return "{" + ", ".join(json.dumps(k, ensure_ascii=False) + ": " + pg(x[k]) for k in ks) + "}"
    if isinstance(x, list): return "[" + ", ".join(pg(v) for v in x) + "]"
    return json.dumps(x, ensure_ascii=False)

r = json.load(open("robert-food-v3.json")); r.pop("_share", None)
sql = (f"update plans set content = {lit(r)}, why = {lit(ROBERT_WHY)} where id = '{DRAFT['robert']}' and status = 'draft' returning id;\n"
       f"update plans p set content = p.content || jsonb_build_object('shopping', r.content->'shopping'), "
       f"why = (select jsonb_agg(case when e->>'point' = 'Family shopping list for all four' then jsonb_set(e, '{{effect}}', to_jsonb('{LIST_EFFECT}'::text)) else e end order by i) from jsonb_array_elements(p.why) with ordinality as t(e, i)) "
       f"from plans r where r.id = '{DRAFT['robert']}' and p.id in ('{DRAFT['anna']}', '{DRAFT['sam']}', '{DRAFT['simon']}') and p.status = 'draft' returning p.id;\n"
       "select id, md5(content::text) c, md5(why::text) w from plans where id in (" + ", ".join(f"'{v}'" for v in DRAFT.values()) + ");")
open("dec14c_food.sql", "w").write(sql)
# expected md5s
exp = {}
for w in ("anna", "sam", "simon", "robert"):
    c = json.load(open(f"{w}-food-v3.json")); c.pop("_share", None)
    exp[w] = hashlib.md5(pg(c).encode()).hexdigest()
exp["robert_why"] = hashlib.md5(pg(ROBERT_WHY).encode()).hexdigest()
json.dump(exp, open("dec14c_expected.json", "w"), indent=1)
print(exp); print(len(sql))
