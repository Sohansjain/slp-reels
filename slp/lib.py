"""Shared helpers for Shutter Lens Photography animated Reels (1080x1920, 30fps)."""
import math, subprocess
import os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (14, 14, 16); FG = (240, 236, 228); ACC = (255, 176, 59); MUTED = (140, 136, 130)
_F = "/usr/share/fonts/opentype/inter/"

def fB(s): return ImageFont.truetype(_F + "Inter-Bold.otf", s)
def fM(s): return ImageFont.truetype(_F + "Inter-Medium.otf", s)

def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def fade(t, start, end, fin=0.5, fout=0.4):
    """Opacity for an element shown between start and end seconds."""
    return ease((t - start) / fin) * (1 - ease((t - (end - fout)) / fout))

def mix(c, a):
    return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))

def ctext(d, y, txt, f, fill, alpha=1.0):
    w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=mix(fill, alpha))

LOGO_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logo.png")

@lru_cache(maxsize=16)
def logo(size):
    return Image.open(LOGO_PATH).convert("RGBA").resize((size, size), Image.LANCZOS)

def paste_logo(im, size, x, y, alpha=1.0):
    lg = logo(size)
    if alpha < 1:
        lg = lg.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * alpha)))
    im.paste(lg, (int(x), int(y)), lg)

def canvas(tip_no):
    im = Image.new("RGB", (W, H), BG)
    paste_logo(im, 120, 60, 70)
    d = ImageDraw.Draw(im)
    d.text((200, 94), "SHUTTER LENS PHOTOGRAPHY", font=fB(32), fill=FG)
    d.text((200, 138), f"PHOTO TIP #{tip_no:02d}", font=fM(28), fill=ACC)
    return im, d

def outro(im, d, t, start):
    a = ease((t - start) / 0.5)
    size = int(300 + 80 * ease((t - start) / 0.8))
    paste_logo(im, size, (W - size) / 2, 560 - size / 2, a)
    ctext(d, 820, "Save this for your", fB(80), FG, a); ctext(d, 920, "next shoot", fB(80), ACC, a)
    ctext(d, 1110, "Follow @shutterlensphotography", fM(50), FG, a)
    ctext(d, 1180, "for a new photo tip every day", fM(42), MUTED, a)

# A few soft chords so consecutive Reels don't all sound the same.
CHORDS = [(220, 277.18, 329.63, 440), (196, 246.94, 293.66, 392), (174.61, 220, 261.63, 349.23), (233.08, 293.66, 349.23, 466.16)]

def render(frame_fn, dur, out, chord=0):
    a, b, c, e = CHORDS[chord % len(CHORDS)]
    expr = (f"0.06*sin(2*PI*{a}*t)*(1+0.3*sin(2*PI*0.25*t))+0.045*sin(2*PI*{b}*t)"
            f"+0.04*sin(2*PI*{c}*t)+0.03*sin(2*PI*{e}*t)")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=44100:d={dur}",
        "-af", f"afade=t=in:d=1.5,afade=t=out:st={dur-2}:d=2,lowpass=f=1800",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(FPS * dur)):
        p.stdin.write(frame_fn(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit("ffmpeg failed")
