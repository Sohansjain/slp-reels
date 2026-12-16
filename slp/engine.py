"""Data-driven Reel builder: a tip from tips.json + one of the animated demos below -> video.

Timeline (DUR = 16 s): hook 0-2.8 s, title + animated demo 2.8-10.5 s,
cheat sheet 10.5-13.5 s, logo outro 13.5-16 s. A shutter click plays at each scene change.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from slp.lib import (W, H, BG, FG, ACC, MUTED, fB, fM, ease, fade, mix, ctext, canvas, outro, render)

DUR = 16.0
T_DEMO, T_CHEAT, T_OUT = 2.8, 10.5, 13.5
PW, PH = 900, 560                    # demo panel size
PX, PY = (W - PW) // 2, 1000         # demo panel position


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def pick(values, u):
    """Step through a list of labels as u goes 0 -> 1."""
    return values[min(len(values) - 1, int(u * len(values)))]


def panel():
    return Image.new("RGB", (PW, PH), (28, 30, 38))


def bokeh_bg(d, seed=3, n=28):
    random.seed(seed)
    for _ in range(n):
        x, y, s = random.randint(0, PW), random.randint(0, PH), random.randint(16, 40)
        d.ellipse([x-s, y-s, x+s, y+s], fill=random.choice([(255,190,90),(255,140,90),(120,170,255),(255,230,170)]))


def person(d, cx, base, scale=1.0, col=(60, 90, 140)):
    r = 50 * scale
    d.ellipse([cx-r, base-310*scale-r, cx+r, base-310*scale+r], fill=(236, 200, 170))
    d.rounded_rectangle([cx-90*scale, base-260*scale, cx+90*scale, base], int(60*scale), fill=col)


# ---------------------------------------------------------------- demos
# Each demo(u, t, p) returns a PW x PH image; u is 0..1 progress, p is the tip's "demo" dict.

def demo_iris(u, t, p):
    im = panel(); d = ImageDraw.Draw(im); bokeh_bg(d)
    im = im.filter(ImageFilter.GaussianBlur(u * 22)) if u > 0.02 else im
    d = ImageDraw.Draw(im); person(d, PW // 2, PH)
    # small iris in the corner
    cx, cy, R = 110, 110, 80
    d.ellipse([cx-R, cy-R, cx+R, cy+R], fill=(22, 22, 26), outline=(70, 70, 78), width=6)
    r = R * (0.2 + 0.75 * u); rot = u * 0.9
    pts = [(cx + r*math.cos(rot + k*math.pi/3), cy + r*math.sin(rot + k*math.pi/3)) for k in range(6)]
    d.polygon(pts, fill=(255, 214, 140), outline=ACC)
    return im


def demo_shutter(u, t, p):
    im = panel(); d = ImageDraw.Draw(im)
    d.rectangle([0, PH-120, PW, PH], fill=(40, 42, 50))
    for i in range(0, PW, 120): d.rectangle([i, PH-70, i+60, PH-60], fill=(200, 190, 120))
    # moving subject; slower shutter (u -> 1) = longer horizontal motion blur
    import numpy as np
    x = 150 + (t * 260) % (PW - 300); y = PH - 190
    layer = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([x-110, y-50, x+110, y+30], 26, fill=(255, 120, 80, 255))
    ld.rectangle([x-60, y-40, x+40, y-10], fill=(180, 220, 255, 255))
    ld.ellipse([x-80, y+10, x-30, y+60], fill=(20, 20, 20, 255)); ld.ellipse([x+30, y+10, x+80, y+60], fill=(20, 20, 20, 255))
    L = int(1 + u * 160)
    if L > 2:
        a = np.asarray(layer).astype(np.float32); a[..., :3] *= a[..., 3:4] / 255.0
        k = np.ones(L, np.float32) / L
        acc = np.zeros_like(a)
        for i in range(0, L, 2):
            acc[:, i:] += a[:, :PW - i] * (2.0 / L)
        rgb = np.where(acc[..., 3:4] > 0, acc[..., :3] / np.maximum(acc[..., 3:4], 1e-3) * 255.0, 0)
        layer = Image.fromarray(np.dstack([rgb, acc[..., 3:4]]).clip(0, 255).astype(np.uint8), "RGBA")
    im.paste(layer, (0, 0), layer)
    if p.get("night"):
        im = Image.blend(im, Image.new("RGB", im.size, (8, 10, 30)), 0.45)
    return im


def demo_iso(u, t, p):
    im = panel(); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, PH], fill=(40, 46, 70)); d.ellipse([620, 60, 760, 200], fill=(240, 230, 190))
    d.polygon([(0, PH), (300, 260), (560, PH)], fill=(30, 34, 50)); d.polygon([(380, PH), (700, 300), (PW, PH)], fill=(24, 28, 42))
    bright = 0.35 + 0.65 * u
    im = Image.eval(im, lambda v: min(255, int(v * (0.6 + bright))))
    rnd = random.Random(int(t * 30))
    noise = Image.effect_noise((PW // 3, PH // 3), 60 + 140 * u).resize((PW, PH), Image.NEAREST).convert("RGB")
    return Image.blend(im, noise, 0.02 + 0.33 * u)


def demo_grid(u, t, p):
    im = panel(); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, int(PH*0.62)], fill=(70, 110, 160)); d.rectangle([0, int(PH*0.62), PW, PH], fill=(60, 90, 60))
    cx = PW / 2 + (PW / 3 - PW / 2) * ease(u * 1.4) if not p.get("space") else PW / 2 + (PW * 0.78 - PW / 2) * ease(u * 1.4)
    person(d, cx, int(PH * 0.95), 0.8, (150, 60, 60))
    a = ease((u - 0.1) * 3)
    col = mix(ACC, a) if a > 0 else None
    if col:
        for k in (1, 2):
            d.line([(PW*k/3, 0), (PW*k/3, PH)], fill=(255, 176, 59), width=3)
            d.line([(0, PH*k/3), (PW, PH*k/3)], fill=(255, 176, 59), width=3)
    return im


def demo_lines(u, t, p):
    im = panel(); d = ImageDraw.Draw(im)
    vx, vy = PW / 2, PH * 0.38
    d.rectangle([0, 0, PW, vy], fill=(80, 120, 170)); d.rectangle([0, vy, PW, PH], fill=(50, 70, 50))
    d.polygon([(vx-8, vy), (vx+8, vy), (PW*0.85, PH), (PW*0.15, PH)], fill=(60, 60, 66))
    k = ease(u * 1.3)
    for side in (-1, 1):
        x0 = vx + side * PW * 0.35
        d.line([(x0, PH), (x0 + (vx - x0) * k, PH + (vy - PH) * k)], fill=(255, 214, 140), width=8)
    for i in range(6):
        f = (i / 6 + t * 0.4) % 1
        y = vy + (PH - vy) * f ** 2; w = 4 + 14 * f
        d.rectangle([vx - w/2, y, vx + w/2, y + 6 + 30 * f], fill=(240, 236, 228))
    person(d, vx, vy + 20, 0.18, (150, 60, 60))
    return im


def _lerp(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def demo_sky(u, t, p):
    stops = [((90, 150, 220), (200, 225, 255)), ((255, 140, 60), (255, 210, 120)), ((20, 40, 110), (90, 110, 180))]
    seg = min(1.999, u * 2); i = int(seg); k = ease(seg - i)
    top = _lerp(stops[i][0], stops[i+1][0], k); bot = _lerp(stops[i][1], stops[i+1][1], k)
    im = panel(); d = ImageDraw.Draw(im)
    for y in range(PH):
        d.line([(0, y), (PW, y)], fill=_lerp(top, bot, y / PH))
    sy = 80 + u * 520
    d.ellipse([PW*0.62-50, sy-50, PW*0.62+50, sy+50], fill=_lerp((255, 245, 210), (255, 120, 60), u))
    d.polygon([(0, PH), (0, PH-140), (250, PH-220), (520, PH-150), (PW, PH-240), (PW, PH)], fill=(15, 15, 22))
    if p.get("silhouette"):
        person(d, PW * 0.35, PH - 150, 0.9, (15, 15, 22)); d.ellipse([PW*0.35-45, PH-475, PW*0.35+45, PH-385], fill=(15, 15, 22))
    return im


def demo_histogram(u, t, p):
    im = panel(); d = ImageDraw.Draw(im)
    centre = (0.12 + 0.76 * u) if not p.get("balance") else 0.5 + 0.35 * math.sin(u * math.pi * 2) * (1 - u)
    n = 48
    for i in range(n):
        x = i / (n - 1)
        h = math.exp(-((x - centre) ** 2) / 0.03) * 0.85 + 0.05 + 0.04 * math.sin(i * 1.7)
        bx = 40 + i * (PW - 80) / n
        clipped = (x < 0.04 or x > 0.96) and h > 0.3
        d.rectangle([bx, PH - 60 - h * (PH - 120), bx + (PW - 80) / n - 3, PH - 60], fill=(255, 90, 80) if clipped else (240, 236, 228))
    d.line([(40, PH - 58), (PW - 40, PH - 58)], fill=(90, 90, 96), width=3)
    d.text((40, PH - 48), "shadows", font=fM(28), fill=MUTED)
    tw = d.textlength("highlights", font=fM(28)); d.text((PW - 40 - tw, PH - 48), "highlights", font=fM(28), fill=MUTED)
    return im


def demo_kelvin(u, t, p):
    im = panel(); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, PH], fill=(200, 200, 200)); d.rectangle([0, PH*0.65, PW, PH], fill=(150, 150, 150))
    person(d, PW / 2, PH - 20, 0.9, (240, 240, 240))
    tint = _lerp((60, 120, 255), (255, 150, 40), u)
    return Image.blend(im, Image.new("RGB", im.size, tint), 0.35)


def demo_focal(u, t, p):
    im = panel(); d = ImageDraw.Draw(im); bokeh_bg(d, 5, 18)
    im = im.filter(ImageFilter.GaussianBlur(4 + 14 * u)); d = ImageDraw.Draw(im)
    cx, cy = PW / 2, PH / 2 + 30
    w = 170 - 30 * u; h = 220
    d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=(236, 200, 170))
    nose = 70 * (1 - u) + 28
    d.ellipse([cx - nose/2, cy - 10, cx + nose/2, cy - 10 + nose], fill=(220, 175, 145))
    for s in (-1, 1): d.ellipse([cx + s*70 - 16, cy - 70, cx + s*70 + 16, cy - 40], fill=(40, 30, 30))
    return im


def demo_compare(u, t, p):
    im = Image.new("RGB", (PW, PH), BG); d = ImageDraw.Draw(im)
    rows = [("x", p.get("bad", "")), ("ok", p.get("good", ""))]
    for i, (kind, text) in enumerate(rows):
        a = ease((u - i * 0.35) * 3)
        if a <= 0: continue
        y0 = i * (PH // 2) + 10; col = (255, 95, 85) if kind == "x" else (110, 220, 140)
        d.rounded_rectangle([0, y0, PW, y0 + PH//2 - 20], 28, fill=mix((30, 32, 40), a), outline=mix(col, a), width=4)
        cx, cy = 80, y0 + (PH//2 - 20) // 2
        if kind == "x":
            d.line([(cx-28, cy-28), (cx+28, cy+28)], fill=mix(col, a), width=10); d.line([(cx-28, cy+28), (cx+28, cy-28)], fill=mix(col, a), width=10)
        else:
            d.line([(cx-30, cy), (cx-8, cy+26), (cx+32, cy-26)], fill=mix(col, a), width=10, joint="curve")
        lines = wrap(d, text, fM(44), PW - 190)[:3]
        ty = cy - len(lines) * 27
        for k, ln in enumerate(lines): d.text((150, ty + k * 54), ln, font=fM(44), fill=mix(FG, a))
    return im


DEMOS = {f.__name__[5:]: f for f in [demo_iris, demo_shutter, demo_iso, demo_grid, demo_lines, demo_sky,
                                     demo_histogram, demo_kelvin, demo_focal, demo_compare]}


def build(tip):
    demo = DEMOS[tip["demo"]["type"]]; p = tip["demo"]
    hook = tip["hook"]; values = p.get("values"); labels = p.get("labels", ["", ""])
    no = int(tip["id"])

    def frame(t):
        im, d = canvas(no)
        if t < T_DEMO:
            a = fade(t, 0, T_DEMO)
            for i, ln in enumerate(hook):
                ctext(d, 680 + i * 105, ln, fB(82 if len(ln) < 22 else 70), ACC if i == len(hook) - 1 else FG, a)
            ctext(d, 700 + len(hook) * 105 + 90, tip.get("tease", ""), fM(52), MUTED, fade(t, 1.2, T_DEMO))
        elif t < T_CHEAT:
            a = fade(t, T_DEMO, T_CHEAT); u = ease((t - 3.6) / 5.5)
            title = tip["title"].upper()
            ctext(d, 300, title, fB(110 if len(title) < 13 else 84), ACC, a)
            for i, ln in enumerate(wrap(d, tip["subtitle"], fM(48), 940)[:3]):
                ctext(d, 460 + i * 62, ln, fM(48), FG, a)
            if values:
                ctext(d, 820, pick(values, u), fB(120), FG, a)
            py = PY if values else 700
            im.paste(demo(u, t, p), (PX, py)); d = ImageDraw.Draw(im)
            if p["type"] != "compare":
                d.rectangle([PX, py, PX + PW, py + PH], outline=(60, 60, 66), width=3)
            lbl = labels[0] if u < 0.5 else labels[1]
            if lbl: ctext(d, py + PH + 40, lbl, fM(50), FG, a)
            if p.get("note"): ctext(d, py + PH + 115, p["note"], fM(36), MUTED, a)
        elif t < T_OUT:
            a = fade(t, T_CHEAT, T_OUT)
            ctext(d, 500, tip.get("cheat_title", "Cheat sheet"), fB(90), FG, a)
            for i, (k, v) in enumerate(tip["cheat"][:3]):
                b = a * ease((t - T_CHEAT - 0.3 - i * 0.35) / 0.4)
                ctext(d, 740 + i * 230, k, fB(76 if len(k) < 20 else 60), ACC, b)
                ctext(d, 840 + i * 230, v, fM(46), FG, b)
        else:
            outro(im, d, t, T_OUT)
        return im
    return frame


def render_tip(tip, out):
    render(build(tip), DUR, out, style=int(tip["id"]) % 4, bpm=88 + (int(tip["id"]) * 7) % 22,
           clicks=(T_DEMO, T_CHEAT, T_OUT))
