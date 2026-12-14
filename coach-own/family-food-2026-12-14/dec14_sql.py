"""14 Dec 2026: new drafts for the family food plans (dad added, chilli out) and dad's training.
Inserted as drafts so the live plans stay until Simon approves."""
import json
IDS = {"anna": "d070cc4c-6981-499a-9e12-9838ce354cc0", "sam": "47fd147e-f284-4900-a726-f9657ecd28a8",
       "simon": "230ba0dc-165e-4a5c-a24f-529c9315246b", "robert": "7b6056e2-756e-4871-91c3-cc7af0109654"}
VER = {"anna": 2, "sam": 2, "simon": 3, "robert": 1}
SPICE = "Simon (14 Dec): \"get rid of the hot one from dinners my dad cant do spice\"."
LIST = {"point": "Family shopping list for all four",
        "why": "Simon (14 Dec): \"add this to the one me my brother and mum are on so we can all use one shopping list also same goes for the dinners\". Lidl and Sainsbury's.",
        "effect": "About £229 a week for all four (was about £181 for three). Lidl prices are rough (not online)."}
CHILLI = {"point": "Chilli swapped for turkey mince, mash and peas", "why": SPICE,
          "effect": "Still 5 dinners. Fajitas now use sweet smoked paprika, cumin and garlic (no chilli); ginger is out of the stir-fry. Nothing is spicy."}
WHY = {
 "anna": [
  {"point": "2,050 kcal", "why": "Maintenance about 1,900-2,020 kcal (56 kg x 34-36: on her feet a lot, 5,000-8,000 steps). Bulk, new to training: maintenance to +5% (Coaching Rules). Top end, as she's light for 175 cm.", "effect": "Same as her live plan. Slow gain, about 0.25 kg a week."},
  {"point": "110 g protein, 60 g fat, 265 g carbs", "why": "Protein about 2 g/kg (rules 1.6-2.2). Fat 26% (rules 20-30%). Carbs the rest.", "effect": "The day comes to 1,980-2,090 kcal depending on the dinner (mince and salmon nights lower in carbs); protein 110-111 g every day."},
  {"point": "No dairy, no gluten (not vegetarian)", "why": "Simon (9 Dec): \"Mum is not vegetarian that was a mistake but can't have dairy or gluten\".", "effect": "Unchanged: every dinner and all her food is dairy free and gluten free."},
  CHILLI,
  {"point": "Dinners now for 4", "why": "Dad joins the family dinners (14 Dec).", "effect": "Her portion is the same food in the same amount; she takes about 24% of each pot now (was about 30% with 3)."},
  LIST],
 "sam": [
  {"point": "2,150 kcal", "why": "Maintenance about 2,380-2,520 kcal (70 kg x 34-36). Cut, steady: about 300 under, the gentlest end as he's 15 and still growing (Coaching Rules).", "effect": "Same as his live plan. About 0.25-0.5 kg a week."},
  {"point": "120 g protein, 55 g fat, 285 g carbs", "why": "Protein from his 66 kg goal weight, 1.6-2.2 g/kg. Fat about 23%.", "effect": "The day comes to 2,060-2,190 kcal depending on the dinner; protein 123-125 g every day."},
  CHILLI,
  {"point": "Dinners now for 4", "why": "Dad joins the family dinners (14 Dec). They stay dairy and gluten free for his mum.", "effect": "Same food in the same amount; he takes about 20% of each pot now."},
  LIST],
 "simon": [
  {"point": "Your own food from your tracking app", "why": "You sent your day of eating and your targets: 400 g carbs, 180 g protein, 50 g fat (7 Dec).", "effect": "Breakfast, lunch and snacks as you eat them."},
  {"point": "Dinner: the 5 family dinners", "why": "Simon (9 Dec): \"make 5 of the dinner meals also enough so I can have it aswell and hit my macros\".", "effect": "Each dinner is about 70 g protein, 80 g carbs and 10 g fat, so your day lands at 2,750-2,770 kcal, 179-181 g protein, 400-401 g carbs, 49-51 g fat. You take about 31% of each pot now there are 4 of you."},
  CHILLI, LIST],
 "robert": [
  {"point": "3,400 kcal", "why": "Maintenance about 3,390-3,590 kcal (99.8 kg x 34-36: on his feet a lot at work; the site takes the higher of job and steps). Lean bulk / maingain: maintenance to +5% (Coaching Rules). Bottom end, as he's 'in between' and has been dieting for over 6 months.", "effect": "Slow gain, about 0.1-0.25 kg a week. Change by about 100 kcal after 2-3 weeks of weigh-ins."},
  {"point": "200 g protein, 95 g fat, 435 g carbs", "why": "Protein 2.0 g/kg (rules 1.6-2.2, default 2.0). Fat 25% (rules 20-30%, default 25%). Carbs the rest, mostly before training and at dinner, as he trains 90 minutes in the evening.", "effect": "The day comes to 3,440-3,465 kcal, 199-200 g protein, 430-434 g carbs, 95-97 g fat, depending on the dinner."},
  {"point": "5 meals, very little cooking", "why": "His answers: 5 meals a day, cooks as little as possible, batch cooks 2-3 times a week, fridge and microwave at work. Food style left to the coach.", "effect": "No-cook breakfast, wraps to take to work with a batch of chicken, a before-training snack, the family dinner and a small evening snack."},
  {"point": "Dinner: the 5 family dinners", "why": SPICE + " Same dinners as Simon, Anna and Sam.", "effect": "About 60 g protein and 110 g carbs a night; he takes about 25% of each pot. Dairy and gluten stay out of the dinners for Anna."},
  {"point": "Diet: 'Other' with no detail", "why": "He picked 'Other' without saying what.", "effect": "Plan written with no limits; a note asks him to tell his coach if there's anything he doesn't eat."},
  {"point": "Steroid answer: Yes, now", "why": "Simon (14 Dec): \"the steroid thing does not matter that much i just want to know when i am coaching someone\".", "effect": "Plan built the normal way. Nothing about steroids or PEDs in it."},
  {"point": "Supplements: creatine, vitamin D, omega-3, multivitamin", "why": "Simon (14 Dec, 18:27): \"add all the extra supplements he should take as well like from creatine to maybe omega 3 to general vitamins\". Research note Food - Supplements: creatine is the best-backed; vitamin D is UK winter advice (10 µg; up to 25 µg is fine, limit 100 µg); fish oil and a multivitamin as Trexler suggests. No caffeine (he trains in the evening), no protein powder (food gives 200 g).", "effect": "Creatine 5 g, vitamin D 25 µg, fish oil 2 capsules (about 500 mg EPA and DHA), 1 A to Z multivitamin. About £12 a month at Sainsbury's, on the list as 'if you're out'. GP or pharmacist check if he takes medicines."},
  LIST],
}

def lit(x):
    s = json.dumps(x, ensure_ascii=False)
    assert "$c$" not in s
    return "$c$" + s + "$c$::jsonb"

for who in ["anna", "sam", "simon", "robert"]:
    content = json.load(open(f"{who}-food-v3.json"))
    content.pop("_share", None)
    if who == "anna":
        body = lit(content)
    else:  # same list as Anna's new draft: copy it in SQL so it is pasted once
        for k in ("shopping_title", "shopping_note", "shopping"):
            content.pop(k)
        body = (lit(content) + " || (select jsonb_build_object('shopping_title', content->'shopping_title', "
                "'shopping_note', content->'shopping_note', 'shopping', content->'shopping') from plans "
                f"where client_id = '{IDS['anna']}' and kind = 'nutrition' and version = 2)")
    sql = (f"insert into plans (client_id, kind, version, status, content, why, created_by) values "
           f"('{IDS[who]}', 'nutrition', {VER[who]}, 'draft', {body}, {lit(WHY[who])}, 'claude') returning id, version;")
    open(f"dec14_{who}_food.sql", "w").write(sql)
t = json.load(open("robert-training.json"))
open("dec14_robert_training.sql", "w").write(
    f"insert into plans (client_id, kind, version, status, content, why, created_by) values "
    f"('{IDS['robert']}', 'training', 1, 'draft', {lit(t['content'])}, {lit(t['why'])}, 'claude') returning id, version;")
