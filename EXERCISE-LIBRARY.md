# Exercise library

Every exercise has **one** written how-to and **one** picture. They're made once and reused for
every client, so a new plan only needs work when it uses an exercise we haven't done before.

Clients see a **How to** button next to each exercise in their training plan, and a
**How to do it** fold-out while logging a workout. The picture moves (start → finish → back,
lowering for 2.5 seconds); phones set to "reduce motion" start on a still picture, and everyone gets a Pause / Play button.

## Where things live

| What | Where |
|---|---|
| Written how-to (name, other names, muscles, kit, set up, steps, tips, mistakes) | `src/data/exercises.json` |
| Poses for each picture | `exercise-library/poses.py` |
| The script that draws the pictures | `exercise-library/make_pictures.py` |
| The pictures | `public/exercises/<slug>.svg` (moving) and `<slug>-still.svg` (for the Pause button) |
| Page to check them all by eye | `python3 exercise-library/make_sheet.py`, then open `exercise-library/sheet.html` |

The plan matches exercises by name, ignoring capitals, spaces and dashes, and also checks each
entry's `aliases` (other names). "Barbell bench press" finds "Bench press" because it's an alias.

## When a new plan uses an exercise we don't have

The coach area shows **"No how-to picture yet"** under any exercise name it can't match.
The exercise box also suggests names from the library as you type: pick one of those when it's
the same exercise.

1. **Same exercise, different name?** Add the name to that entry's `aliases` in
   `src/data/exercises.json`. Done, no new picture needed.
2. **New exercise.** Add an entry to `src/data/exercises.json`, copying the nearest one:
   - `slug`: lowercase with dashes, e.g. `cable-lateral-raise`. Never change a slug once used.
   - Plain words, like talking to someone in the gym. No jargon, no claims.
   - Lowering always says **2–3 seconds** (Coaching Rules).
   - 2–3 set-up lines, 3–4 steps, 1–2 tips, 2 mistakes.
3. **Add its poses** in `exercise-library/poses.py`: copy the closest exercise, rename the key to
   the slug, then change the numbers. The top of that file explains every setting. Usually only
   the hand or foot positions change.
4. **Draw it:** `python3 exercise-library/make_pictures.py <slug>`
   (no slug = redraw everything). The script stops and says so if a slug has text but no pose,
   or a pose but no text.
5. **Check it:** run `make_sheet.py` and look at the new card. Look for: elbows and knees bending
   the right way, kit touching the hands or feet, nothing cut off, the still picture making sense.
   Fix the numbers in `poses.py` and redraw until it looks right.
6. **Build, test, push** as usual (`COACHING-RUNBOOK.md`). The "No how-to picture yet" note in
   the coach area disappears once it's live.

## Tips for poses

- Units are centimetres, side view, facing right, floor at 0. Ankles on the floor are at y 4.
  Standing hip height is 91.5.
- A pose only gives hip, lean (`trunk`), hands and feet. Elbows and knees work themselves out.
  If one bends the wrong way, flip `elbow` or `knee` between 1 and -1.
- Joints that pivot (curls, leg curls, pushdowns) use `["arc", cx, cy, r, degrees]` with the
  pivot as the centre, so the hand or foot swings in a circle instead of a straight line.
- `lower` says which half of the movement is the slow one: `"ab"` when going from the start pose
  to the finish pose lowers the weight (squat, bench), `"ba"` when coming back does (curl, row).
- Arms out to the sides (lateral raise, flies) read better from the front: `"view": "front"`.
- Holds (plank) use `"hold": True` and only need the `a` pose.
