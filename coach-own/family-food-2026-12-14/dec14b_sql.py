"""14 Dec evening: replace dad's training draft (v3 19:40: arms 3x, back 2x, shoulders 2x, chest 1.5x, legs 1.5x)."""
import json
t = json.load(open("robert-training.json"))
def lit(x):
    s = json.dumps(x, ensure_ascii=False); assert "$c$" not in s; return "$c$" + s + "$c$::jsonb"
open("dec14b_robert_training.sql", "w").write(
    f"update plans set content = {lit(t['content'])}, why = {lit(t['why'])} where id = 'c43cdcfd-2256-4f06-9f7a-fb7fa6086dea' and status = 'draft' returning id;")
