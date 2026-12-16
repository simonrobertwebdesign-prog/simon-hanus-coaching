"""16 Dec 14:57: dad's supplements per Simon. Updates only dad's food draft (the other three food plans are live and stay as they are)."""
import json, hashlib, sys
sys.argv = sys.argv[:1]
from dec14c_food_sql import ROBERT_WHY, lit, pg
SIMON3 = "Simon (16 Dec, 14:57): \"magnesium should be their for sleep same as zinc both taken in afternoon and in mornings vitamin b and vitamin c and 2 fish oils so 4 a day in total\"."
why = json.loads(json.dumps(ROBERT_WHY))
for e in why:
    if e["point"].startswith("Omega-3"):
        e["why"] = SIMON3 + " " + e["why"]
        e["effect"] = "4 fish oil capsules a day (2 with breakfast, 2 with dinner; about 1,000 mg EPA and DHA) plus the Friday salmon."
    if e["point"].startswith("Supplements"):
        e["point"] = "Supplements: creatine, vitamin D, B, C, fish oil, magnesium and zinc"
        e["why"] = SIMON3 + " Doses kept within UK supplement limits: magnesium 375 mg (under 400), zinc 15 mg (25 or less), vitamin B6 6.4 mg in all (10 or less), vitamin C 500 mg (1,000 or less). Creatine: the best-backed supplement (ISSN). Vitamin D: autumn and winter. No multivitamin on top. No caffeine (evening training). No protein powder (food gives 210 g)."
        e["effect"] = "Morning with breakfast: vitamin D, vitamin B complex, vitamin C, 2 fish oil. Afternoon: magnesium and zinc. Dinner: 2 fish oil. Creatine any time. About £22 a month. GP or pharmacist check if he takes medicines."
r = json.load(open("robert-food-v3.json")); r.pop("_share", None)
open("dec16_food.sql", "w").write(f"update plans set content = {lit(r)}, why = {lit(why)} where id = '46e219e3-2fde-49c6-beea-ab4f22fde002' and status = 'draft' returning id, md5(content::text) c, md5(why::text) w;")
print(hashlib.md5(pg(r).encode()).hexdigest(), hashlib.md5(pg(why).encode()).hexdigest())
