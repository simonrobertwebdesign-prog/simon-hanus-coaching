---
name: coaching-new-client
description: Step-by-step for a new Simon Hanus Coaching client, from confirmed payment to training and food plans waiting in Approvals. Use when a new client pays, or Simon asks for a plan for someone.
---

# New coaching client: from payment to plans in Approvals

Built 16 Dec 2026 from the family run-through (Simon's mum, brother and dad, 8 to 16 Dec) and the Sam Carter playthrough (25 Nov). Simon (16 Dec 15:18): "ok now we have had a test through of what an actual client might be learn from this to make a almost script or skill so when a new client comes along we know exactly what to do and the step by steps to get it done this is mainly for you so all the mistakes taken to get to where we are now can be avoided and we can improve from there".

Master copy: `coach-own/new-client-skill/SKILL.md` in the repo simonrobertwebdesign-prog/simon-hanus-coaching. If this skill and the repo copy differ, the newer one wins; update both.

## Where things are
- Site: https://simonrobertwebdesign-prog.github.io/simon-hanus-coaching/ · coach area `#coach-approvals`.
- `COACHING-RUNBOOK.md` (repo): the mechanics. Payment checks in Stripe (step 3), `SHC.todo()`, `SHC.client(id)`, `SHC.draftPlan(...)`, what each questionnaire answer means (step 4), check-ins (step 6). This skill doesn't repeat those; it adds the order of work and the lessons.
- Brain (`Documents\Brain`, reach it with device_bash at `$HOME/mnt/Brain`): Start, Rules for AI, Next Time, then `Projects/Coaching Website/`: **Coaching Lessons** (Simon's words; they win over everything), `Research/Coaching Rules.md`, `Research/Food - Supplements.md`, `Research/TNF (Joel Twinem).md`, gym notes (`Research/Gym - <name>.md`).
- Worked examples in the repo: `src/lib/seed-sam.json` (one-person Premium plan from real Tesco products); `coach-own/robert-training-2026-12-14-v6.json` and `coach-own/robert-food-2026-12-16.json` (dad, final versions); `coach-own/family-food-2026-12-14/` (`plan3.py` solves food amounts, `build3.py` writes plans and the shopping list, `robert_training6.py` builds a training plan and counts sets).
- Phone test: `coach-own/tests/client_view.py` (setup in its header).

## Rules that never bend
- Nothing reaches a client without Simon's Yes. Everything is a draft in Approvals.
- Simon's word beats Claude's sources. If a source disagrees with what Simon asked, do what he asked and tell him the difference in one line. Never quietly cap, remove or swap something he asked for (honey, fish oil). If it's unsafe (over a safe limit, a health flag), don't write it: ask him first.
- Stripe is look-only. Never refund, cancel or change payments.
- Database: drafts go in through the coach area (`SHC.draftPlan`). Run SQL only when Simon has said yes to it. An unapproved draft can be updated in place; an approved plan needs a new draft.
- Never give advice on steroids or PEDs; a "Yes, now" answer is only noted for Simon.
- No natural-only or steroid-free claims anywhere. In client text say "your coach", not Simon's full name.
- Under 18: coach the same, but no progress photos.
- Client on medicine or with a health condition: supplements carry "check with your GP or pharmacist first".

## The steps

### 1. Read before anything
Brain: Start, Rules for AI, Next Time, Coaching Lessons, Coaching Rules. Then the runbook steps 3 and 4.

### 2. Payment
Confirm it in the live Stripe dashboard exactly as the runbook says (step 3). No confirmed payment, no plan. Own accounts (`own-account`: Simon and his family) skip this.

### 3. Read the answers and write a one-screen summary
`await SHC.client(id)`. Write down: goal and pace, age, height, weight, body now, days and session length, gym name or home kit, experience, priority muscles, injuries and what hurts, likes and dislikes, diet and allergies, food style, supplements stance, shops, budget, household, cooking, normal day, dates (holidays, events), anything else.

Then sort every odd answer into one of three:
- **Stop and ask Simon before drafting:** heart, chest pain, dizziness or fainting, pregnancy, eating-disorder answers; a show or meet booked; any health flag with no detail.
- **Ask Simon before drafting the part it changes:** an answer that looks wrong and would change the plan. Mum's questionnaire said "Vegetarian" and she isn't; the first plans were built on it and had to be redone.
- **Draft, and ask the client in the plan's notes:** gaps that don't change the plan much (dad's diet "Other" with no detail).

### 4. Look up their gym
Search the gym's own website and Instagram. List only machines the gym itself shows (brand and model), and save them in `Research/Gym - <name>.md`. Use machines where they're more stable than cables or dumbbells (TNF). Ask Simon about anything you can't confirm (dad: preacher curl machine). Home clients: use only the kit and dumbbell weights they listed.

### 5. Training plan
Work in this order:
1. **Frequency per muscle first**, from the days they have and their priorities. Dad: arms 3, back 2, shoulders 2, chest 1.5, legs 1.5.
2. **Never put the same muscle's direct work on back-to-back days.** Simon: "the training plan does not make sense to tarin arms after each over".
3. **Sessions about 16 to 20 hard sets.** More frequency spreads the sets; it doesn't add them. Simon: "16 to 22 range 22 is pushing it use TNF he knows more then me on this".
4. **Weekly direct sets** (TNF counts direct sets): priority muscles about 10 to 15 (up to about 20), the rest about 6 to 8 to keep and slowly grow. Dad: biceps 10, triceps 10, back 15, side delts 8, chest 7, quads 8. 2 to 4 hard sets per exercise.
5. **Priorities first in the session.**
6. **Back days by elbow position** (TNF): a frontal plane pull, an elbows-tucked lat row and a wide 90 degree upper-back row on each back day.
7. **Anything that hurts is out.** Ask what hurts; dad can't do cable or dumbbell laterals, so he uses the lateral raise machine.
8. **Simon's choices for one client stay with that client** (dad's big leg day on Saturday). At Heroez Gym: Smith shoulder press, not the shoulder press machine (Simon thinks it's poor).
9. **Age and joints** (40 and over, or sore joints): mostly machines, hack squat and leg press, heavy lifts 1 to 3 reps from failure.
10. **Home and new clients:** small weight jumps (mum's 9 kg curls were too big a jump), holds in seconds with a target they can't already beat (the plank at 20 to 40 seconds was too easy for mum and Sam).
11. **Exercise names** must match `src/data/exercises.json` (a name or an alias) so the How to works. One name per set-up: if two set-ups share a machine, give them two names (Chest-supported row and Machine row on the Eagle row). If the picture shows another version, add the alias and an "X version shown" line plus a machine tip to the library. Anything not in the library goes in the report as "needs a how-to: <name>".
12. **Count it with code**, like `robert_training6.py`: weekly direct sets per muscle, sets per session, no back-to-back days. Fix it before saving.

### 6. Food plan
1. **Calories:** the runbook's starting-calories rule (formula vs tracked, within about 15%). Body fat unknown and possibly high: say the first photos and 2 weeks of weigh-ins decide (TNF: lose fat first above about 25 to 30%).
2. **Macros:** protein 1.6 to 2.2 g/kg (40 and over: top end), about 0.4 g/kg in every main meal, including the meals either side of training (dad's before-training snack had 26 g until milk became skyr). Fat 20 to 30%. Carbs the rest, with carbs before training.
3. **Build from what they already eat** (`normal_day`), mostly whole foods, everything in grams. Rice, pasta and oats dry; potatoes, meat and fish raw.
4. **Solve the amounts with code** (`plan3.py`), not by hand. Day totals within about 50 kcal of the target; print the protein per meal and check it.
5. **Honey and sugar:** no NHS sugar cap (Simon: "dont listen to NHS when it comes to this"). Honey is only a top-up when carbs are short, never a swap for another food.
6. **Fish:** check fat per portion. Normal salmon was too fatty for Simon's dinner, so wild pink salmon. Keep lunches simple: chicken, not tinned fish, unless asked.
7. **A household sharing dinners:** every dinner suits everyone at the table (mum no dairy or gluten, dad no spice). Each person's portion of the cooked pot in grams, with the % as a back-up; their own rice, pasta or potatoes weighed separately. Simon: "make it by grams not just by percentage".
8. **Shopping list (Premium only):** real products as the shop sells them (own-brand name, pack size), a week's amount and a price from the shop's website. Lidl has no online prices, so say they're rough. Stay inside their budget and say the total. **No supplements on the list.** Simon: "no leave suplimnets out of group shopping".
9. **Supplements** go in their own table, never in the meals:
   - Start from what the client or Simon named; they are examples to check against TNF and `Food - Supplements` (Simon: "the supplements i gave where examples"). But keep what Simon personally wants (he likes fish oil), and if a source says drop something, tell him rather than dropping it.
   - **Ask what they already have** before picking products (dad already had vitamin C and magnesium).
   - Give every supplement a dose, a **time of day**, a why and where to buy. Simon: "magnesium should be their for sleep same as zinc both taken in afternoon and in mornings vitamin b and vitamin c".
   - **Read the back of the pot, not the front.** "1000 mg" on the front is often the whole compound; dad's magnesium pot is 1,800 mg of compounds but 384 mg of actual magnesium per 2 capsules. Amazon pages won't open for Claude, so ask for a photo of the label.
   - Vitamin D every day of the year (Simon: "dates on vitamin d dont matter").
   - Stay within UK safe amounts from supplements, per day:

     | Supplement | Most per day |
     |---|---|
     | Magnesium (actual magnesium) | 400 mg |
     | Zinc | 25 mg |
     | Vitamin B6, counted across every pot | 10 mg |
     | Vitamin C | 1,000 mg |
     | Vitamin D | 100 µg (25 µg is the usual dose) |
     | Creatine | 3 to 5 g |

     Fish oil: plain fish oil, not cod liver oil, and a GP check if they're on blood thinners. Over a limit: don't write it; ask Simon.
   - No caffeine for evening trainers. No protein powder if `food_style` says all natural, or if food already hits protein.

### 7. Why notes
For every plan: one `{ point, why, effect }` per real decision, in plain words. When the decision is Simon's, put his exact words in `why`.

### 8. Check before saving
- [ ] Every Coaching Lessons line that applies is followed.
- [ ] Training: set counts printed; sessions about 16 to 20; no muscle on back-to-back days; priorities first; nothing that hurts; every exercise name in the library.
- [ ] Food: day totals within about 50 kcal; protein in every main meal; dinners suit the whole household; amounts in grams.
- [ ] Supplements: dose, time, why and pot for each; under every UK limit; B6 added up; none on the shopping list.
- [ ] Questions for the client are in the notes; questions for Simon are in the report.

### 9. Save the drafts and prove they saved right
- `await SHC.draftPlan(id, "training" | "nutrition", content, why)`.
- Read the draft back and compare it with your file: md5 of the stored JSON (`select md5(content::text)`, with Simon's yes for SQL) against the same JSON made with `pg()` in `coach-own/family-food-2026-12-14/dec14c_food_sql.py` (it copies how Postgres writes JSON). They must match exactly.
- For a small later change to a draft, patch only the changed parts (`jsonb_set`) instead of resending the whole plan, then compare again.

### 10. Test it the way the client sees it
`python3 coach-own/tests/client_view.py --training <file> --food <file> --plan <their plan> --age <age>`. Everything must pass. Don't write checks that depend on the day of the week: the Training tab opens on the next workout, so a Monday-only check fails on a Wednesday.

### 11. Tell Simon, short
What's waiting in Approvals, the decisions he needs to make (one question each, with choices), anything flagged, and the link `#coach-approvals`. Plain words, no jargon.

### 12. Save everything
- Repo: plan files and the scripts that made them in `coach-own/` (`<name>-training-<date>.json`, `<name>-food-<date>.json`), commit and push.
- Brain: a client note (their key answers, the plan, each Simon decision in his exact words, versions), new lessons in Coaching Lessons in his exact words, the day log, Next Time.
- Project doc `claude/coaching-site-brief.md`.

### 13. When Simon changes something
Do it, then save his exact words in Coaching Lessons. If it's a rule for every client, add it to this skill and to the repo copy too.

## After approval: the first weeks
- Week 1 check-in changes nothing unless something is clearly off.
- Look for logging problems: a day saved twice (mum's Wednesday 9 Dec), weights that don't fit (Sam's 7 kg Romanian deadlifts when mum logs 32 kg), holds far over target.
- Simon's own family (`own-account`): check-ins only if Simon has said yes.

## Mistakes already made (don't repeat them)
| Mistake | Do this instead |
|---|---|
| Built mum's plans on a wrong "Vegetarian" answer | Check surprising answers with Simon before building on them |
| Arms on back-to-back days, 21 to 23 sets a session (dad v2) | Frequency first, no back-to-back, sessions about 16 to 20 |
| Generic exercises before checking the gym | Look up the gym's machines first |
| Library picture showed a different version from the plan | Add the alias plus a "version shown" line and a machine tip |
| Capped honey with the NHS sugar limit Simon hadn't asked for | Follow Simon; tell him about a source in one line, don't change his choice |
| Swapped fish oil for tinned salmon (food first) | Keep what Simon wants; suggest the swap instead |
| Vitamin D only October to March | All year |
| Supplements put on the family shopping list | Supplements stay off every shopping list |
| Nearly used the "1000 mg" on the front of a magnesium pot as the dose | Read actual magnesium on the back of the pot; ask for a photo |
| Picked new products when the family already had pots | Ask what they already have |
| Percent-only portions of a shared pot | Grams of the cooked pot, % as a back-up |
| Cod or normal salmon too fatty for a low-fat dinner | Check fat per portion; wild pink salmon |
| A test that only passed on Mondays | Tests that work on any day |
| Resent a whole 24 KB plan for a one-line change | Patch the changed parts, then compare |
