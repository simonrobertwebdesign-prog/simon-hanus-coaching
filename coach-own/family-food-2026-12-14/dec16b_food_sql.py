"""16 Dec 15:07: vitamin D all year, vitamin C 1000 mg, no supplements on the family list. Dad's food draft only."""
import json, hashlib, sys
sys.argv = sys.argv[:1]
from dec14c_food_sql import lit, pg
exec(open("dec16_food_sql.py").read().split("r = json.load")[0].split('"""', 2)[2])  # gives `why` as written at 14:57
SIMON4 = "Simon (16 Dec, 15:07): \"dates on vitamin d dont matter and vitamin c i think we have is 1000 mg and magnesium is also 1000mg and no leave suplimnets out of group shopping\"."
for e in why:
    if e["point"].startswith("Supplements"):
        e["why"] = e["why"].replace("Doses kept within UK supplement limits: magnesium 375 mg (under 400), zinc 15 mg (25 or less), vitamin B6 6.4 mg in all (10 or less), vitamin C 500 mg (1,000 or less).",
            SIMON4 + " Doses within UK supplement limits: zinc 15 mg (25 or less), vitamin B6 6.4 mg in all (10 or less), vitamin C 1,000 mg (the top of the limit), vitamin D 25 µg all year (100 or less). Magnesium stays at 375 mg (under 400) until Simon checks how much magnesium his 1000 mg pot gives per tablet.")
        e["why"] = e["why"].replace(" Vitamin D: autumn and winter.", "")
        e["effect"] = "Morning with breakfast: vitamin D (all year), vitamin B complex, vitamin C 1,000 mg, 2 fish oil. Afternoon: magnesium and zinc. Dinner: 2 fish oil. Creatine any time. Not on the family shopping list. GP or pharmacist check if he takes medicines."
    if e["point"].startswith("Family shopping list"):
        e["why"] += " " + SIMON4
        e["effect"] = "About £231 a week for all four (was about £181 for three). Lidl prices are rough (not online). No supplements on the list."
json.dump(why, open("dec16b_why.json", "w"), ensure_ascii=False)
r = json.load(open("robert-food-v3.json")); r.pop("_share", None)
open("dec16b_food.sql", "w").write(f"update plans set content = {lit(r)}, why = {lit(why)} where id = '46e219e3-2fde-49c6-beea-ab4f22fde002' and status = 'draft' returning id, md5(content::text) c, md5(why::text) w;")
print(hashlib.md5(pg(r).encode()).hexdigest(), hashlib.md5(pg(why).encode()).hexdigest())
for e in why:
    if e["point"].startswith(("Supplements", "Family")): print(e["why"][:400]); print(e["effect"])
