"""Draws the 3 test adverts for Simon Hanus Coaching in feed (1080x1350) and story (1080x1920) sizes.
Same look as the website and its share image: near-black, crimson and purple glows, Anybody + Instrument Sans,
calibrated bumper plates (steel 15 = One-off, crimson 20 = Monthly, purple 25 = Premium)."""
import math, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ASSETS = "file:///home/claude/simon-hanus-coaching/src/assets"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ads/out")
OUT.mkdir(parents=True, exist_ok=True)

RING = {"steel": "#d8dadd", "red": "#c4162f", "purple": "#8b3fd1"}


def plate(cx, cy, R, ring, kg, label_size=None):
    """One bumper plate, scaled from the share image's 265 px plate."""
    s = R / 265
    def poly(r):
        pts = []
        for k in range(12):
            a = math.radians(15 + 30 * k)
            pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
        return " ".join(pts)
    fs = label_size or 40 * s
    return f"""
<polygon points="{poly(R)}" fill="#18181b" stroke="#2e2e34" stroke-width="{3*s:.1f}"/>
<polygon points="{poly(R*0.9)}" fill="none" stroke="#25252a" stroke-width="{2*s:.1f}"/>
<circle cx="{cx}" cy="{cy}" r="{169.6*s:.1f}" fill="none" stroke="{RING[ring]}" stroke-width="{11.9*s:.1f}"/>
<circle cx="{cx}" cy="{cy}" r="{159*s:.1f}" fill="none" stroke="#b0122d" stroke-width="{2*s:.1f}" opacity=".5"/>
<rect x="{cx-106*s:.1f}" y="{cy-212*s:.1f}" width="{212*s:.1f}" height="{37.1*s:.1f}" rx="{18.55*s:.1f}" fill="#0c0c0e"/>
<rect x="{cx-106*s:.1f}" y="{cy+174.9*s:.1f}" width="{212*s:.1f}" height="{37.1*s:.1f}" rx="{18.55*s:.1f}" fill="#0c0c0e"/>
<circle cx="{cx}" cy="{cy}" r="{66.25*s:.1f}" fill="#d8dadd"/><circle cx="{cx}" cy="{cy}" r="{55.65*s:.1f}" fill="#bfc1c5"/><circle cx="{cx}" cy="{cy}" r="{31.8*s:.1f}" fill="#141416"/>
<text x="{cx}" y="{cy-95.4*s:.1f}" text-anchor="middle" font-family="Anybody" font-weight="900" font-size="{fs:.1f}" fill="#f4f4f5" style="font-variation-settings:'wdth' 125">{kg} KG</text>
<text x="{cx}" y="{cy+124.55*s:.1f}" text-anchor="middle" font-family="Anybody" font-weight="900" font-size="{fs:.1f}" fill="#f4f4f5" style="font-variation-settings:'wdth' 125">{kg} KG</text>"""


BASE_CSS = f"""
@font-face{{font-family:Anybody;src:url({ASSETS}/anybody-latin.woff2) format("woff2");font-weight:100 900;font-stretch:50% 150%}}
@font-face{{font-family:Anybody;font-style:italic;src:url({ASSETS}/anybody-latin-italic.woff2) format("woff2");font-weight:100 900;font-stretch:50% 150%}}
@font-face{{font-family:"Instrument Sans";src:url({ASSETS}/instrument-sans-latin.woff2) format("woff2");font-weight:400 700;font-stretch:75% 100%}}
html,body{{margin:0;background:#141416}}
.ad{{position:relative;overflow:hidden;width:1080px;background:#141416;color:#f4f4f5;font-family:"Instrument Sans";
  background-image:radial-gradient(760px 560px at 88% 72%,rgba(158,16,40,.34),transparent 70%),radial-gradient(620px 460px at 100% 6%,rgba(109,40,184,.26),transparent 70%)}}
.brand{{position:absolute;left:84px;font-family:Anybody;font-weight:850;font-size:34px;font-variation-settings:'wdth' 112;letter-spacing:-.01em;display:flex;align-items:center;gap:16px}}
.brand i{{width:34px;height:34px;border-radius:50%;border:6px solid #9e1028;box-sizing:border-box;display:inline-block}}
svg.layer{{position:absolute;left:0;top:0}}
.h{{position:absolute;left:78px;margin:0;font-family:Anybody;font-weight:900;letter-spacing:-.03em;line-height:.9;font-variation-settings:'wdth' 125}}
.h .o{{display:block;font-style:italic;color:transparent;-webkit-text-stroke:4px #f4f4f5}}
.lede{{position:absolute;left:84px;margin:0;font-size:40px;line-height:1.28;color:#d4d4d8}}
.price{{position:absolute;left:84px;font-family:Anybody;font-weight:900;font-variation-settings:'wdth' 118;letter-spacing:-.02em}}
.col{{position:absolute;left:84px;right:84px;display:flex;flex-direction:column;gap:30px}}
.hf{{margin:0;font-family:Anybody;font-weight:900;letter-spacing:-.03em;line-height:.95;font-variation-settings:'wdth' 112}}
.hf .o{{font-style:italic;color:transparent;-webkit-text-stroke:3px #f4f4f5}}
.lf{{margin:0;font-size:38px;line-height:1.28;color:#d4d4d8;max-width:900px}}
.pf{{font-family:Anybody;font-weight:900;font-variation-settings:'wdth' 118;letter-spacing:-.02em;font-size:46px}}
.price small{{display:block;font-family:"Instrument Sans";font-weight:500;font-size:32px;letter-spacing:0;color:#a1a1aa;margin-top:10px}}
"""


def page(w, h, body):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE_CSS}</style></head><body><div class='ad' style='height:{h}px'>{body}</div></body></html>"


# ---------- Advert 1: Stronger by design (the three plates are the three plans) ----------
def ad1(h):
    story = h > 1500
    top = 300 if story else 84
    plates_y = (1180 if story else 930)
    R = 132
    xs = [228, 540, 852]
    rows = [("steel", 15, "One-off", "£80 once"), ("red", 20, "Monthly", "£60 a month"), ("purple", 25, "Premium", "£100 a month")]
    svg = "".join(plate(x, plates_y, R, ring, kg) for x, (ring, kg, _, _) in zip(xs, rows))
    labels = "".join(
        f"<div style='position:absolute;left:{x-150}px;top:{plates_y+R+34}px;width:300px;text-align:center'>"
        f"<div style='font-family:Anybody;font-weight:850;font-size:36px;font-variation-settings:\"wdth\" 112'>{name}</div>"
        f"<div style='font-size:31px;color:#c9c9cf;margin-top:6px'>{price}</div></div>"
        for x, (_, _, name, price) in zip(xs, rows))
    return f"""
<svg class="layer" width="1080" height="{h}">{svg}</svg>
<div class="brand" style="top:{top}px"><i></i>Simon Hanus Coaching</div>
<h1 class="h" style="top:{top+110}px;font-size:120px;white-space:nowrap">Stronger<span class="o">by design.</span></h1>
<p class="lede" style="top:{top+460}px;max-width:860px">Online coaching. Training and food plans built for you and checked by your coach.</p>
{labels}"""


# ---------- Advert 2: your shopping list ----------
ITEMS = [
    ("Chicken breast fillets", "2 kg", "£11.60"),
    ("Basmati rice", "1 kg", "£1.65"),
    ("Porridge oats", "1 kg", "£0.95"),
    ("Greek-style yoghurt", "1 kg", "£1.60"),
    ("Eggs, large", "12", "£2.90"),
    ("Frozen mixed veg", "1 kg", "£1.10"),
]


def ad2(h):
    story = h > 1500
    top = 300 if story else 84
    card_top = top + (520 if story else 430)
    rows = "".join(
        f"<li><span class='box{' on' if i < 3 else ''}'></span><span class='it{' done' if i < 3 else ''}'>{a}</span><span class='am'>{b}</span><span class='pr'>{c}</span></li>"
        for i, (a, b, c) in enumerate(ITEMS))
    total = sum(float(c[1:]) for _, _, c in ITEMS)
    css = """
<style>
.card2{background:#222227;border:2px solid #34343b;border-radius:28px;padding:34px 40px 30px;box-shadow:0 30px 60px -30px #000}
.card2 .top{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}
.card2 .top b{font-family:Anybody;font-weight:850;font-size:36px;font-variation-settings:'wdth' 112}
.chip{background:#0e2419;color:#7fe0b0;border:2px solid #1f5a3d;border-radius:999px;padding:8px 20px;font-weight:700;font-size:28px}
.card2 ul{list-style:none;margin:0;padding:0}
.card2 li{display:grid;grid-template-columns:44px 1fr auto 110px;align-items:center;gap:16px;padding:12px 0;border-top:2px solid #2e2e34;font-size:30px}
.box{width:32px;height:32px;border-radius:8px;border:3px solid #6b6b75;box-sizing:border-box;position:relative}
.box.on{background:#9e1028;border-color:#9e1028}
.box.on::after{content:"";position:absolute;left:8px;top:2px;width:9px;height:17px;border:solid #fff;border-width:0 4px 4px 0;transform:rotate(45deg)}
.it.done{color:#8e8e98;text-decoration:line-through;text-decoration-color:#6b6b75}
.am{color:#a1a1aa}
.pr{text-align:right;font-weight:600}
.note{margin-top:14px;font-size:24px;color:#8e8e98}
</style>"""
    return f"""{css}
<div class="brand" style="top:{top}px"><i></i>Simon Hanus Coaching</div>
<div class="col" style="top:{top+104}px">
  <h1 class="hf" style="font-size:{92 if story else 88}px">Premium comes with a shopping list.</h1>
  <p class="lf">For the supermarket you already use, in your budget.</p>
  <div class="card2">
    <div class="top"><b>This week</b><span class="chip">About £{total:.2f}</span></div>
    <ul>{rows}</ul>
    <div class="note">Example list. Your real one is checked on your shop's website when your plan is made.</div>
  </div>
  <div class="pf">Premium, £100 a month</div>
</div>"""


# ---------- Advert 3: checked by your coach ----------
def ad3(h):
    story = h > 1500
    top = 300 if story else 84
    R = 250
    pcx, pcy = (960, 1360) if story else (965, 1130)
    pts = [
        "A training plan for your days and gym",
        "A food plan built around how you eat",
        "A check-in every 2 weeks",
        "Your own client area to log it all",
    ]
    lis = "".join(f"<li><span class='tick'></span>{p}</li>" for p in pts)
    css = """
<style>
ul.got{margin:6px 0 0;padding:0;list-style:none;max-width:660px}
ul.got li{display:grid;grid-template-columns:52px 1fr;gap:18px;align-items:start;font-size:33px;line-height:1.25;margin-bottom:22px}
.tick{width:44px;height:44px;border-radius:50%;background:#9e1028;position:relative;margin-top:-2px}
.tick::after{content:"";position:absolute;left:15px;top:8px;width:11px;height:21px;border:solid #fff;border-width:0 5px 5px 0;transform:rotate(45deg)}
</style>"""
    return f"""{css}
<svg class="layer" width="1080" height="{h}">{plate(pcx, pcy, R, 'red', 20)}</svg>
<div class="brand" style="top:{top}px"><i></i>Simon Hanus Coaching</div>
<div class="col" style="top:{top+104}px">
  <h1 class="hf" style="font-size:{124 if story else 120}px;line-height:.9;font-variation-settings:'wdth' 125">Checked<span class="o" style="display:block">by your coach.</span></h1>
  <p class="lf" style="max-width:880px">Every training and food plan is checked by your coach before it reaches you.</p>
  <ul class="got">{lis}</ul>
</div>
<div class="price" style="top:{1250 if story else 1110}px;font-size:84px">£60<span style="font-size:44px"> a month</span><small style='max-width:560px;line-height:1.3'>Monthly coaching.<br>Cancel future months any time.</small></div>"""


ADS = [("1-stronger-by-design", ad1), ("2-shopping-list", ad2), ("3-checked-by-your-coach", ad3)]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
    for name, fn in ADS:
        for label, h in (("feed", 1350), ("story", 1920)):
            html = OUT / f"advert-{name}-{label}.html"
            html.write_text(page(1080, h, fn(h)))
            pg = b.new_page(viewport={"width": 1080, "height": h})
            pg.goto(html.as_uri()); pg.wait_for_timeout(700)
            pg.screenshot(path=str(OUT / f"advert-{name}-{label}.png"))
            pg.close()
            print("made", name, label)
    b.close()
