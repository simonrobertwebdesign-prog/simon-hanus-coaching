# Daily coaching run (for Claude)

Runs once a day in the Claude app's built-in browser on Simon's PC (simsbox11). Simon is logged in to the site there as the coach.
**Nothing reaches a client without Simon's yes**: everything Claude makes is a draft in the coach area's Approvals page.

## 0. Read first
From Simon's Brain (`Documents\Brain`): Start, Rules for AI, Next Time, then
`Projects/Coaching Website/` → The Plan, Coaching Lessons, and `Research/Coaching Rules.md`
(built from the training and food research in `Research/`; open the topic notes it links when you need the detail).
Order of authority: Simon's Coaching Lessons → Coaching Rules → this runbook.

## 1. Open the coach area
Open `https://simonrobertwebdesign-prog.github.io/simon-hanus-coaching/#coach-approvals` in the built-in browser.
If it shows the log-in page, stop and message Simon: "Please log in to the coach area so I can do today's check-ins."

## 2. Get today's list
In the page run `await SHC.todo()`. It returns:
`checkPayments`, `plansToMake`, `plansToRedo`, `checkinsDue`, `checkinsToRedo`, `waitingForSimon`.

### No-payment accounts (`own: true`): Simon, his mum, his brother and his dad
Simon also uses the site as his own client (6 Dec 2026, his words: "i still also want to use my own website ... so i can be like my own client"). His client account is marked `own-account` instead of a Stripe session. For it: **never** look in Stripe (no payment, Monday or before-check-in checks), never draft a plan unless he asks in chat, and give no friend codes. Do his check-ins like any Premium client's (he chose that), and redo anything he sends back. `SHC.todo()` already leaves him out of the payment and new-plan lists.

Simon's mum and brother use the same kind of account (8 Dec 2026, his words: "they will both sign up as them selves then we can add the training in no payments just like me just straight in"). Training only for now, both on the same home plan (`coach-own/family-training-2026-12-08.json`), no food plan. Same rules: no Stripe, no plans unless Simon asks, no friend codes. With no food plan they aren't active, so no check-ins are due; their Food and Check-ins pages say "for now".

## 3. Payments
Payments are **real** since 29 Nov 2026 (live Stripe account **Simon Hanus Coaching**, `acct_1UegDPB01btJOCnt`). The Stripe connector only reaches the test sandbox, so check real payments in the Claude app's built-in browser:
1. Open `https://dashboard.stripe.com/acct_1UegDPB01btJOCnt/search?query=<stripe_session_id>` (a `cs_live_...` id). If the client has no session id, search their email instead.
2. Open the result. It counts as paid only if the payment shows **Succeeded** (or the checkout session is **Complete**), the amount matches their plan (One-off £80, Monthly £60/month, Premium £100/month), and the session's `client_reference_id` is the client's id.
3. Paid → `await SHC.confirmPayment(id, sessionId)`. Not found, failed or a different amount → don't confirm; put it in the report for Simon.
   - **Discount codes (since 6 Dec 2026; Simon said "update the daily run" at 19:40, so confirm them yourself):** a payment can be lower than the plan price only if the Stripe payment shows one of our codes and the amount is exactly right:
     - a `FRIEND-…` code on coupon "Friend's code 15%": first payment One-off £68, Monthly £51, Premium £85;
     - a code on coupon "Family and friends" (100% off): £0, checkout session **Complete**.
     The other checks still apply (Succeeded or Complete, `client_reference_id` is the client's id). Then `await SHC.confirmPayment(id, sessionId)`, and for a `FRIEND-…` code also `await SHC.recordGiftUse(code, id)` (this counts the friend for the client who gave it; it changes nothing in Stripe). In the report say which code was used. Any other code, coupon or amount: don't confirm; tell Simon.
4. **Friend codes (6 Dec 2026 rules):** clients on Monthly or Premium get one code after 2 months. Up to 3 new friends get 15% off their first payment; for each one who pays, the client who gave the code gets 10% off their next month (up to 30%).
   - `todo().giftsDue`: clients who've earned a code and don't have one. Report: "Jamie has earned a friend code: press Give code in Approvals". Never give it yourself.
   - `todo().codeUsesToConfirm`: new clients who came through a friend's link. Check their Stripe payment shows the 15% off; if it does, `SHC.recordGiftUse(code, friendId)`. If it doesn't (they removed the code), leave it and say so in the report.
   - `todo().rewardsDue`: clients whose friends joined. Report: "Add X% off Jamie's next payment in Stripe (coupon 'Friend reward X%'), then press Done in Stripe in Approvals". Never apply coupons or change any payment yourself: Simon does it.
   - If `giftCodesLeft` is under 2, tell Simon to make more codes in Stripe (Coupons, "Friend's code 15%", +, first-time orders only, limit 3 uses) and add them in Approvals.
A `cs_test_...` session id means someone paid in test mode (no real money): don't confirm it, tell Simon.
Never refund, cancel or change anything in Stripe.

**First real payment ever:** put this at the top of the report: "You've got your first paying client, so pay the ICO data protection fee now (£52 a year at ico.org.uk/fee)." Simon decided on 30 Nov to pay it when the first client pays. Keep reminding him in each report until he says it's paid, then note it in the Brain.

### Monthly payments still going? (Mondays, and before any check-in)
`todo().payingMonthly` lists Monthly and Premium clients. For each one, search their email at `https://dashboard.stripe.com/acct_1UegDPB01btJOCnt/search?query=<email>` and open their subscription.
- **Active:** nothing to do.
- **Past due / payment failed:** Stripe retries by itself. Tell Simon (name, plan, since when). Keep drafting as normal unless Simon says pause.
- **Cancelled, or "cancels on <date>":** tell Simon. Coaching carries on to the end of the month they paid for (the terms say so); after that date, don't draft check-ins for them.
Only look: never retry, refund, cancel or change a subscription yourself.

## 4. New plans (`plansToMake`)
**Follow `coach-own/new-client-skill/SKILL.md`** (the coaching-new-client skill, 16 Dec 2026): the order of work, the checks before saving, and the mistakes from the family run-through. The details below still apply.
`await SHC.client(id)` gives the answers, flags and logs.
- Heart, chest pain, dizziness/fainting, pregnancy or eating-disorder answers: **don't draft**. Tell Simon first.
- Flag "Using steroids or other PEDs now": draft as normal and mention it to Simon in the report; it's only so he knows who he's coaching. Simon (14 Dec): "the steroid thing does not matter that much i just want to know when i am coaching someone". Never give advice on steroids or PEDs. Past use: just note it.
- Flag "Under 18": coach exactly like everyone else (Coaching Rules), food included. There are no progress photos for under-18s; use lifts, weigh-ins and check-ins.
- Food plans: meals are mostly whole, natural foods. Protein powder is fine in a meal if it's needed to hit protein.
- Meal choices (added 9 Dec): meals that share a `group` (e.g. `"Dinner: pick one of 5"`) show on the client's Food page as one block with a button per meal (`label` is the button text). A meal can also have a `note` (shown under it, and in the PDF), e.g. the pot recipe for a family dinner. Simon (9 Dec): "make 5 of the dinner meals".
- Any other supplements go in the food plan's own `supplements` list (`{ name, dose, when, why }`), never mixed into the meals. Give each one a time of day. Keep doses within UK safe amounts from supplements (actual magnesium 400 mg, zinc 25 mg, vitamin B6 10 mg across all pots, vitamin C 1,000 mg, vitamin D 100 µg; read the back of the pot, not the front); anything above that, or for a client on medicine or with a health condition, mark `big_change` and say why in the report.
- Injuries and joint problems: plan around them and say how in the notes.
- Draft the training plan and the food plan from Coaching Rules (sections 0–3) and the lessons.
- **Starting calories:** `start` (from `SHC.client`) gives the formula guess (`formula`, bodyweight × 31–40 by job and steps), `tracked` (their own maintenance number, or what they eat now if their weight has been steady) and `protein`. If `tracked` is there and within about 15% of the formula, start from `tracked`. If it's far off, start between the two and say why in the notes. If they track and their weight is going up or down, maintenance is roughly what they eat now minus (going up) or plus (going down) a few hundred kcal: say it's a guess and let the first 2–3 weeks of weigh-ins fix it.
- **Other answers to use:** `body_now` (Lean → slower cut, 0.25–0.5% a week; Carrying extra fat → protein from goal weight), `dieting` (2–6 months or more and wanting to lose → think about 1–2 weeks at maintenance first, and mark it for Simon), `train_days` (lay the week out on those days), `priority` (up to 2 muscles get extra sets, up to ~20 a week), `other_activity` (counts as activity; keep leg work sensible around matches), `scales` (no kitchen scales → portions in handfuls, cups or pieces; no bathroom scales → ask them to get some in the first message and use waist and photos meanwhile).
- **Goal (changed 25 Nov):** the questionnaire now names it: Cut, Bulk, Lean bulk / maingain, Recomp, Get stronger, Get fitter and healthier, or "Not sure: my coach decides". `start.suggest` gives a first calorie range for the goal (Coaching Rules, section 3); for "coach decides", propose one from `body_now`, `experience` and `goal_weight` and say why in the note to Simon. `cut_pace` "Faster" only applies if they're not lean; otherwise keep it steady and say so.
- **Training answers (added 25 Nov):** `consistent` ("coming back after a break" → start at the lower end of sets and 2–3 reps in reserve for 2–4 weeks), `gym_name` (match the machines they'll have), `equipment` and `dumbbell_max` for home (pick exercises and rep ranges the weights allow), `style_pref` (lean the rep ranges that way within the rules), `cardio_likes` (use those for any cardio or step targets), `likes_ex` stay in where they fit, `dislikes_ex` stay out.
- **Food answers (added 25 Nov):** `food_style` decides powders: "All natural, whole foods only" → no shakes or bars at all; "Mostly whole foods, plus protein powder" → one scoop a day at most unless protein can't be hit otherwise; "A mix" → shakes and bars are fine. `supps_open` decides the Supplements table: "None" → leave it empty; "Just protein powder" → nothing else; "Open to proven ones" → only what [[Food - Supplements]] supports, within safe limits. `budget` is now a weekly amount in pounds. `eating_out` 3+ times a week → build in takeaway choices rather than banning them. `event` → plan the pace to the date. `compete` "show or meet booked" → tell Simon before drafting (prep is different work).
- **Three questionnaires (added 30 Nov):** each plan asks a different amount (`src/lib/tiers.js`). One-off asks the essentials; Monthly adds their day, training history and how they eat now; Premium asks everything, including `shops`, `budget`, `household` (who they shop and cook for: sets the amounts), `prep` (fresh, batch cook or grab-and-go), `kitchen` (only use kit they have) and `day_shape` (a normal weekday: time meals around it). Answers a plan doesn't ask are simply missing: work from what's there and don't ask for the rest. **Shopping lists are Premium only** (Simon, 30 Nov: "i dont think we should do a shopping list for £60"). One-off and Monthly food plans use everyday foods any big supermarket sells, with easy swaps, and leave `shopping` empty.
- **Shops and shopping list, Premium only (added 25 Nov):** `shops` (plus `shops_other`), `shop_size` and `shop_where` say where they buy food. Build every meal only from foods those shops sell, and fill the food plan's `shopping` list: `[{ shop, item, amount, price, note? }]`, one row per product **as the shop sells it** (own-brand name and pack size, e.g. "Chicken breast fillets, 1 kg pack"), the amount for one week of the plan, and a rough price. Check products and prices on the shop's own website (WebSearch/WebFetch; if the site won't load, use the browser). Small stores ("Express, Local, Metro") carry less: stick to everyday lines. Aldi and Lidl have fewer lines and change stock: prefer their regular range. Never put supplements on the shopping list (Simon, 16 Dec: "no leave suplimnets out of group shopping"). Keep the week's total inside `budget`, say the total in the note to Simon, and put out-of-stock alternatives in `swaps`. Prices are a guide; the client sees that.
- **Also read:** `normal_day` (build the food plan from what they already eat where you can; small swaps beat a whole new diet), `coached_before` ("didn't work out" → keep the first plan simple and explain the why), `anything_else` (holidays, questions: answer questions in the plan's message to Simon for him to pass on). `found_us` is for Simon only.
- **One-off plans:** the client area shows a fixed "Adjust it yourself" guide on their Check-ins page. Keep the plan's own notes in line with it.
- Every plan gets 2–5 short `why` notes: `{ point, why, effect }`, in plain words.
- **Exercise names (added 2 Dec):** name each exercise exactly as it's called in `src/data/exercises.json` (or one of its `aliases`) so the client gets the How to picture and steps. If the plan needs an exercise that isn't in the library, use it anyway and list it in the report as "needs a how-to: <name>". Making the picture and text is a separate job (`EXERCISE-LIBRARY.md`), done by hand, not by the daily run.
- Save: `await SHC.draftPlan(id, "training" | "nutrition", content, why)`.

Content shapes are in `src/lib/seed.js` (`TRAINING_JAMIE`, `FOOD_JAMIE`).

**Worked example (25 Nov playthrough):** `src/lib/seed-sam.json` holds Sam Carter's full answers, both drafted plans and their why notes, built from real Tesco products. Use it as the standard for detail: every meal in grams, day totals checked by adding up the labels (aim within about 50 kcal of the target), a shopping list with weekly amounts and prices, starting weights in the exercise notes, and dates (holidays, Christmas, events) planned in. Simon's write-up: the "First client playthrough: Sam Carter" doc.

## 5. Redo what Simon sent back (`plansToRedo`, `checkinsToRedo`)
Read his feedback. Save the lesson in the Brain's Coaching Lessons note **in his exact words**. Then redo it:
`await SHC.redoPlan(planId, content, why)` or `await SHC.draftCheckin(id, {..., checkin_id})`.

## 6. Check-ins (`checkinsDue`)
`await SHC.client(id)` → use `summary`: sessions done vs planned, missed sessions, lift trends (stalled lifts), bodyweight trend per week, the client's check-in answers.
Look at the photos too: open `#coach-client-<id>`, Photos tab, and take a screenshot of the compare view.

Rules (short form of Coaching Rules section 4; use 2-week weight averages, ignore week 1 of a new plan):
| What you see | Change |
|---|---|
| Building, not gaining for 2–3 weeks | +100–200 kcal |
| Building, gaining faster than target (beginner–intermediate 0.25–0.5%/week, advanced 0.1–0.25%) | −100–200 kcal |
| Cutting, losing under 0.25% of bodyweight a week for 2 weeks, good adherence | −100–200 kcal (carbs/fat), or +2,000 steps a day |
| Cutting, losing over 1% of bodyweight a week | +100–200 kcal |
| Under about 80% of sessions or food days done | Don't change the numbers; make the plan easier to stick to |
| A lift stuck 2–3 weeks with good sleep and food | Check RIR, then change its rep range or swap it |
| Performance down 2 sessions running, sore joints, bad sleep | Deload week (half the sets, 3–4 RIR) or cut a third of the sets |
| 8–12 weeks of dieting, or hunger/mood/training falling apart | Offer 1–2 weeks at maintenance |
| Pain, injury or feeling unwell mentioned | No changes; flag it for Simon |

If the plan changes, save a new plan version with `SHC.draftPlan(...)` too.

Then save the check-in: `await SHC.draftCheckin(id, { message, changes, report, big_change, checkin_id })`
- `message`: to the client. Warm, specific numbers, what's working, what changes and why. Under 120 words.
- `changes`: one short line per change.
- `report`: for Simon. What happened, what you changed, why. Two to four sentences.
- `big_change: true` when calories change by more than 200, training days change, pain or health comes up, or fewer than 60% of sessions were done.

## 7. Tell Simon
One short message: how many things are waiting in Approvals, big changes first, with the link `https://simonrobertwebdesign-prog.github.io/simon-hanus-coaching/#coach-approvals`.
If there's nothing to do, don't message him.

## 8. Brain
Add a line to today's log, update the Current state section of Coaching Website Hub if anything changed.
