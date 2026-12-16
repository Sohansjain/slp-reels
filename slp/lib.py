"""Shared helpers for Shutter Lens Photography animated Reels (1080x1920, 30fps)."""
import math, subprocess
import os
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (14, 14, 16); FG = (240, 236, 228); ACC = (255, 176, 59); MUTED = (140, 136, 130)
_F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts") + "/"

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

def render(frame_fn, dur, out, style=0, clicks=(), bpm=96, chord=None):
    """Render frames + music bed. clicks = scene-change times (s) for a camera-shutter sound.
    style picks one of four chord progressions; vary it between Reels."""
    import tempfile
    from slp.music import make
    if chord is not None: style = chord
    wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    make(wav, dur, style=style, bpm=bpm, clicks=clicks)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(FPS * dur)):
        p.stdin.write(frame_fn(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit("ffmpeg failed")
    os.unlink(wav)
