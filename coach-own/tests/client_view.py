"""Check a client's plans the way the client and the coach will see them, before telling Simon.

Real site code, pretend database (nothing touches the live database). Phone size for the client.

Setup, once per session (from the repo folder):
    npm ci
    BASE_PATH=/simon-hanus-coaching/ npx vite build --outDir /tmp/livecheck --emptyOutDir
    pip install playwright --break-system-packages   # if missing; uses Chrome at /usr/bin/google-chrome

Run:
    python3 coach-own/tests/client_view.py --training <training.json> --food <food.json> [--plan premium|monthly|oneoff] [--age 30] [--out /tmp/client_view]

Each JSON may be the plan content itself or {"content": ..., "why": ...}. Prints PASS/FAIL lines, then ALL PASS or SOME FAILED.
Screenshots and the two PDFs go to --out. Checks don't depend on the day of the week (the Training tab opens on the next workout).
"""
import argparse, base64, json, mimetypes, pathlib, re, time
from playwright.sync_api import sync_playwright

a = argparse.ArgumentParser()
a.add_argument("--training"); a.add_argument("--food")
a.add_argument("--plan", default="premium"); a.add_argument("--age", default="30")
a.add_argument("--out", default="/tmp/client_view"); a.add_argument("--build", default="/tmp/livecheck")
args = a.parse_args()
LIVE = "https://simonrobertwebdesign-prog.github.io/simon-hanus-coaching/"
REF = "azoywyvjgxnwohiihegs"; UID = "99999999-2222-3333-4444-555555555555"
root = pathlib.Path(args.build); out = pathlib.Path(args.out); out.mkdir(parents=True, exist_ok=True)
def load(p):
    if not p: return None
    j = json.load(open(p)); return j.get("content", j) if "content" in j and "title" not in j else j
train, food = load(args.training), load(args.food)
now = int(time.time())
def b64(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip("=")
def session_for(uid, email, name):
    jwt = b64({"alg": "HS256", "typ": "JWT"}) + "." + b64({"sub": uid, "exp": now + 7200, "role": "authenticated", "aud": "authenticated", "email": email}) + ".sig"
    user = {"id": uid, "aud": "authenticated", "role": "authenticated", "email": email, "app_metadata": {"provider": "email"}, "user_metadata": {"full_name": name}, "created_at": "2026-11-01T10:00:00Z"}
    return {"access_token": jwt, "token_type": "bearer", "expires_in": 7200, "expires_at": now + 7200, "refresh_token": "fake", "user": user}
client = {"id": UID, "full_name": "Test Client", "email": "client@example.com", "plan": args.plan, "status": "paid", "payment_confirmed": True, "stripe_session_id": "cs_live_test", "created_at": "2026-09-01T10:00:00Z"}
plans = []
for kind, c in (("training", train), ("nutrition", food)):
    if c: plans.append({"id": "p" + kind, "client_id": UID, "kind": kind, "status": "live", "version": 1, "content": c, "why": [], "created_at": "2026-12-09T10:00:00Z", "approved_at": "2026-12-09T10:00:00Z"})

def site(route):
    path = route.request.url.split("/simon-hanus-coaching/", 1)[1].split("?")[0].split("#")[0] or "index.html"
    f = root / path
    if not f.is_file(): f = root / "index.html"
    route.fulfill(status=200, body=f.read_bytes(), content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream")

def make_db(role, uid):
    def handle(route):
        req = route.request; url = req.url
        obj = "vnd.pgrst.object" in (req.headers.get("accept") or "")
        def ok(data, status=200): route.fulfill(status=status, content_type="application/json", body=json.dumps(data), headers={"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"})
        if req.method == "OPTIONS": return ok({})
        if "/auth/v1/user" in url: return ok({"id": uid})
        m = re.search(r"/rest/v1/(rpc/)?([a-z_]+)", url); t = m.group(2) if m else ""
        if t == "is_coach": return ok(role == "coach")
        if role == "coach":
            data = {"profiles": [{"id": uid, "role": "coach", "full_name": "Coach"}], "clients": [client],
                    "plans": [dict(pl, status="draft") for pl in plans]}.get(t, [])
        else:
            data = {"profiles": [{"id": uid, "role": "client", "full_name": "Test Client"}], "clients": [client], "plans": plans,
                    "questionnaires": [{"answers": {"age": args.age}}]}.get(t, [])
        if obj: return ok(data[0]) if data else ok({"message": "no rows"}, 406)
        return ok(data)
    return handle

res = []
def check(name, cond): res.append(bool(cond)); print("PASS" if cond else "FAIL", name)

# Data checks that need no browser
SUPP_WORDS = ("creatine", "vitamin", "fish oil", "omega", "magnes", "zinc", "b complex", "multivit", "capsule", "tablets")
if food:
    rows = food.get("shopping") or []
    check("No supplements on the shopping list", not [r for r in rows if any(w in r["item"].lower() for w in SUPP_WORDS)])
    if args.plan != "premium": check("Shopping list empty (Premium only)", not rows)
    for s in food.get("supplements") or []:
        check(f"Supplement '{s.get('name')}' has dose, when and why", all(s.get(k) for k in ("name", "dose", "when", "why")))
if train:
    names = [ex["name"] for d in train.get("days", []) for ex in d.get("exercises", [])]
    lib = json.load(open(pathlib.Path(__file__).resolve().parents[2] / "src/data/exercises.json"))
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    known = set()
    for e in (lib if isinstance(lib, list) else lib.get("exercises", lib.values())):
        known.add(norm(e["name"])); known.update(norm(x) for x in e.get("aliases", []))
    missing = sorted({n for n in names if norm(n) not in known})
    check("Every exercise has a How to in the library" + (f" (missing: {', '.join(missing)})" if missing else ""), not missing)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx = b.new_context(viewport={"width": 390, "height": 844}, accept_downloads=True)
    ctx.route("https://simonrobertwebdesign-prog.github.io/**", site)
    ctx.route(f"https://{REF}.supabase.co/**", make_db("client", UID))
    ctx.add_init_script(f"localStorage.setItem('sb-{REF}-auth-token', {json.dumps(json.dumps(session_for(UID, 'client@example.com', 'Test Client')))});")
    d = ctx.new_page(); errs = []; d.on("pageerror", lambda e: errs.append(str(e)))
    d.goto(LIVE + "#app"); d.wait_for_timeout(2500)
    check("Today page loads", "undefined" not in d.locator("main").inner_text())
    d.screenshot(path=str(out / "today.png"))
    over = lambda: d.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    if train:
        d.evaluate("location.hash='app-training'"); d.wait_for_timeout(1200)
        t = d.locator("main").inner_text()
        check("Training page shows the plan title", train.get("title", "") in t)
        check("Training page shows an exercise from the plan", any(n.lower() in t.lower() for n in names))
        check("No 'undefined' on the training page", "undefined" not in t)
        check("No sideways scroll on the training page", not over())
        d.screenshot(path=str(out / "training.png"), full_page=True)
        with d.expect_download(timeout=30000) as dl: d.locator(".pdf-dl button").click()
        dl.value.save_as(str(out / "training plan.pdf")); check("Training PDF downloads", True)
    if food:
        d.evaluate("location.hash='app-food'"); d.wait_for_timeout(1200)
        ft = d.locator("main").inner_text()
        check("Food page shows the plan title", food.get("title", "") in ft)
        check("No 'undefined' on the food page", "undefined" not in ft)
        groups = {}
        for m in food.get("meals", []):
            if m.get("group"): groups.setdefault(m["group"], []).append(m)
            else: check(f"Meal shown: {m['name'][:40]}", m["name"] in ft)
        for g, ms in groups.items():
            check(f"Meal group shown: {g}", g in ft)
            check(f"{len(ms)} buttons for {g}", d.locator(".meal .choices button").count() >= len(ms))
        for s in food.get("supplements") or []:
            check(f"Supplement shown: {s['name']}", s["name"] in ft)
        if food.get("shopping") and args.plan == "premium":
            check("Shopping list shown", food.get("shopping_title", "Shopping list") in ft or "Shopping list" in ft)
        check("No sideways scroll on the food page", not over())
        d.screenshot(path=str(out / "food.png"), full_page=True)
        with d.expect_download(timeout=30000) as dl: d.locator(".pdf-dl button").click()
        dl.value.save_as(str(out / "food plan.pdf")); check("Food PDF downloads", True)
    d.evaluate("location.hash='app-checkins'"); d.wait_for_timeout(1000)
    check("Check-ins page loads", "Check-ins" in d.locator("main").inner_text())
    check("No page errors (client)", not errs); errs and print(errs)
    ctx.close()

    ctx = b.new_context(viewport={"width": 1280, "height": 860})
    ctx.route("https://simonrobertwebdesign-prog.github.io/**", site)
    ctx.route(f"https://{REF}.supabase.co/**", make_db("coach", "coach-1"))
    ctx.add_init_script(f"localStorage.setItem('sb-{REF}-auth-token', {json.dumps(json.dumps(session_for('coach-1', 'hsimonrobert26@gmail.com', 'Coach')))});")
    d = ctx.new_page(); errs = []; d.on("pageerror", lambda e: errs.append(str(e)))
    d.goto(LIVE + "#coach-approvals"); d.wait_for_timeout(3000)
    pv = d.locator("main").inner_text()
    check("Coach Approvals shows the drafts", all(c.get("title", "") in pv for c in (train, food) if c))
    d.screenshot(path=str(out / "coach-approvals.png"), full_page=True)
    check("No page errors (coach)", not errs); errs and print(errs)
    b.close()
print("ALL PASS" if all(res) else "SOME FAILED")
