"""Fail if any tip text is wider than the screen at the size the engine draws it."""
import json, sys
from PIL import Image, ImageDraw
sys.path.insert(0, ".")
from slp.lib import fB, fM
from slp.engine import wrap
d = ImageDraw.Draw(Image.new("RGB", (10, 10))); MAX = 1000; bad = []
def chk(tid, what, txt, f):
    w = d.textlength(txt, font=f)
    if w > MAX: bad.append((tid, what, txt, int(w)))
for t in json.load(open("tips.json")):
    i = t["id"]
    for ln in t["hook"]: chk(i, "hook", ln, fB(82 if len(ln) < 22 else 70))
    chk(i, "tease", t["tease"], fM(52))
    ti = t["title"].upper(); chk(i, "title", ti, fB(110 if len(ti) < 13 else 84))
    if len(wrap(d, t["subtitle"], fM(48), 940)) > 2: bad.append((i, "subtitle >2 lines", t["subtitle"], 0))
    for v in t["demo"].get("values", []): chk(i, "value", v, fB(120))
    for l in t["demo"].get("labels", []): chk(i, "label", l, fM(50))
    if t["demo"].get("note"): chk(i, "note", t["demo"]["note"], fM(36))
    for p in ("bad", "good"):
        if p in t["demo"] and len(wrap(d, t["demo"][p], fM(44), 710)) > 3: bad.append((i, p + " >3 lines", t["demo"][p], 0))
    chk(i, "cheat_title", t["cheat_title"], fB(90))
    for k, v in t["cheat"]: chk(i, "cheat k", k, fB(76 if len(k) < 20 else 60)); chk(i, "cheat v", v, fM(46))
for b in bad: print(b)
print("OK" if not bad else f"{len(bad)} problems")
sys.exit(1 if bad else 0)
