"""14 Dec evening: replace dad's training draft (v5 20:23: moved onto Heroez Gym machines; was v4 20:12 TNF back set-up)."""
import json
t = json.load(open("robert-training.json"))
def lit(x):
    s = json.dumps(x, ensure_ascii=False); assert "$c$" not in s; return "$c$" + s + "$c$::jsonb"
open("dec14b_robert_training.sql", "w").write(
    f"update plans set content = {lit(t['content'])}, why = {lit(t['why'])} where id = 'c43cdcfd-2256-4f06-9f7a-fb7fa6086dea' and status = 'draft' returning id;")
