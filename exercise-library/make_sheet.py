"""Make a page showing every exercise picture, to check them by eye.

    python3 exercise-library/make_sheet.py

Writes exercise-library/sheet.html. Open it in a browser: top row of each card moves, bottom row
is the still picture people get with "reduce motion" on.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
data = json.load(open(os.path.join(ROOT, "src", "data", "exercises.json"), encoding="utf-8"))
cards = []
for e in data:
    cards.append(f'<figure><img src="../public/exercises/{e["slug"]}.svg" alt="">'
                 f'<img src="../public/exercises/{e["slug"]}-still.svg" alt=""><figcaption>{e["name"]} <small>({e["slug"]})</small></figcaption></figure>')
html = ("<!doctype html><meta charset=utf-8><title>Exercise pictures</title><style>"
        "body{background:#141416;color:#ddd;font:14px system-ui;margin:16px}"
        "figure{display:inline-block;width:260px;margin:8px;vertical-align:top}"
        "img{width:260px;height:195px;background:#1b1b21;border-radius:10px;display:block;margin-bottom:6px}"
        f"</style><h1>{len(data)} exercises</h1>{''.join(cards)}")
open(os.path.join(HERE, "sheet.html"), "w", encoding="utf-8").write(html)
print("Open exercise-library/sheet.html in a browser")
