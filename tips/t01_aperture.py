import math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, __file__.rsplit("/tips/", 1)[0])
from slp.lib import *

TIP, DUR = 1, 15
FST = [16, 11, 8, 5.6, 4, 2.8, 1.8]

def iris(d, cx, cy, R, o):
    d.ellipse([cx-R-24, cy-R-24, cx+R+24, cy+R+24], fill=(38, 38, 42))
    d.ellipse([cx-R, cy-R, cx+R, cy+R], fill=(22, 22, 26))
    r = R * (0.18 + 0.80 * o); rot = o * 0.9
    pts = [(cx + r*math.cos(rot + k*math.pi/3), cy + r*math.sin(rot + k*math.pi/3)) for k in range(6)]
    for k, (x, y) in enumerate(pts):
        a = rot + k*math.pi/3 + math.pi/2 + 0.35
        d.line([(x, y), (cx + R*math.cos(a), cy + R*math.sin(a))], fill=(70, 70, 78), width=4)
    d.polygon(pts, fill=(255, 214, 140), outline=ACC, width=5)

def scene(blur):
    im = Image.new("RGB", (900, 560), (28, 30, 38)); d = ImageDraw.Draw(im); random.seed(3)
    for _ in range(28):
        x, y, s = random.randint(0, 900), random.randint(0, 560), random.randint(16, 40)
        d.ellipse([x-s, y-s, x+s, y+s], fill=random.choice([(255,190,90),(255,140,90),(120,170,255),(255,230,170)]))
    if blur > 0.3: im = im.filter(ImageFilter.GaussianBlur(blur))
    d = ImageDraw.Draw(im)
    d.ellipse([400, 150, 500, 250], fill=(236, 200, 170)); d.rounded_rectangle([360, 250, 540, 560], 60, fill=(60, 90, 140))
    return im

def frame(t):
    im, d = canvas(TIP)
    if t < 2.8:
        a = fade(t, 0, 2.8)
        ctext(d, 680, "Why is the background", fB(82), FG, a)
        ctext(d, 785, "blurry in some photos", fB(82), FG, a)
        ctext(d, 890, "and sharp in others?", fB(82), ACC, a)
        ctext(d, 1080, "It's one setting.", fM(52), MUTED, fade(t, 1.2, 2.8))
    elif t < 10.5:
        u = ease((t - 3.6) / 5.5); a = fade(t, 2.8, 10.5)
        ctext(d, 250, "APERTURE", fB(110), ACC, a)
        iris(d, W//2, 640, 230, u)
        fv = min(FST, key=lambda x: abs(math.log(x / (16 * (1.8/16)**u))))
        ctext(d, 920, f"f/{fv:g}", fB(120), FG, a)
        im.paste(scene(u * 22), ((W-900)//2, 1090)); d = ImageDraw.Draw(im)
        d.rectangle([(W-900)//2, 1090, (W+900)//2, 1650], outline=(60, 60, 66), width=3)
        ctext(d, 1690, "Sharp background" if u < 0.5 else "Blurry background (bokeh)", fM(50), FG, a)
        ctext(d, 1765, "small f-number = wide opening = more blur", fM(36), MUTED, a)
    elif t < 13.2:
        a = fade(t, 10.5, 13.2)
        ctext(d, 520, "Cheat sheet", fB(90), FG, a)
        for i, (k, v) in enumerate([("f/1.8 – f/2.8", "Portraits & night"), ("f/4 – f/5.6", "Street & groups"), ("f/8 – f/16", "Landscapes")]):
            b = a * ease((t - 10.8 - i*0.35) / 0.4)
            ctext(d, 760 + i*230, k, fB(80), ACC, b); ctext(d, 860 + i*230, v, fM(48), FG, b)
    else:
        outro(im, d, t, 13.2)
    return im

if __name__ == "__main__":
    render(frame, DUR, sys.argv[1] if len(sys.argv) > 1 else "reels/01_aperture.mp4", style=0, clicks=(2.8, 10.5, 13.2))
