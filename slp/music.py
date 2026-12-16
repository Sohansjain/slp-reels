"""Royalty-free music bed made from scratch (no samples, no licensing): beat, chords, arpeggio,
plus camera-shutter clicks at given times. Writes a stereo 44.1 kHz WAV."""
import wave
import numpy as np

SR = 44100
# Four progressions (MIDI root notes of chords, each chord = root, +3/4, +7) in different keys/moods.
PROGRESSIONS = [
    [(57, "m"), (53, "M"), (48, "M"), (55, "M")],   # Am F C G
    [(52, "m"), (48, "M"), (55, "M"), (50, "M")],   # Em C G D
    [(50, "m"), (46, "M"), (53, "M"), (48, "M")],   # Dm Bb F C
    [(55, "M"), (52, "m"), (48, "M"), (50, "M")],   # G Em C D
]

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def chord_notes(root, q): return [root, root + (3 if q == "m" else 4), root + 7]

def env(n, a, r):
    e = np.ones(n); ai = min(n, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    return e * np.exp(-np.arange(n) / (r * SR))

def tone(f, n, harm=(1, .5, .25)):
    t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm))

def add(buf, x, start):
    i = int(start * SR); j = min(len(buf), i + len(x))
    if i < len(buf): buf[i:j] += x[: j - i]

def shutter():
    n = int(0.09 * SR); rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    noise = np.diff(np.concatenate([[0], noise]))           # brighter
    click = noise * np.exp(-np.arange(n) / (0.012 * SR))
    second = np.zeros(n); k = int(0.045 * SR)
    second[k:] = noise[: n - k] * 0.7 * np.exp(-np.arange(n - k) / (0.01 * SR))
    return click + second

def make(path, dur, style=0, bpm=96, clicks=()):
    n = int(dur * SR); L = np.zeros(n); R = np.zeros(n)
    beat = 60 / bpm; bar = beat * 4; prog = PROGRESSIONS[style % len(PROGRESSIONS)]
    rng = np.random.default_rng(style)
    t = 0.0; ci = 0
    while t < dur:
        root, q = prog[ci % len(prog)]; notes = chord_notes(root, q)
        bn = int(bar * SR)
        pad = sum(tone(hz(m), bn, (1, .3, .1)) for m in notes) * env(bn, 0.4, 3.0) * 0.07
        add(L, pad, t); add(R, pad, t)
        bass = tone(hz(root - 12), bn, (1, .4)) * env(bn, 0.01, 1.2) * 0.22
        add(L, bass, t); add(R, bass, t)
        arp = notes + [notes[1] + 12, notes[2] + 12, notes[1] + 12, notes[0] + 12, notes[2]]
        for s in range(8):                                    # 8th-note arpeggio
            m = arp[s % len(arp)] + 12; sn = int(beat / 2 * SR * 1.6)
            p = tone(hz(m), sn, (1, .35, .12)) * env(sn, 0.003, 0.18) * 0.11
            pan = 0.5 + 0.35 * np.sin(s)
            add(L, p * (1 - pan) * 2, t + s * beat / 2); add(R, p * pan * 2, t + s * beat / 2)
        for b in range(4):
            kn = int(0.25 * SR); kt = np.arange(kn) / SR
            if b in (0, 2) or (b == 3 and ci % 2):
                kick = np.sin(2 * np.pi * (45 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 12) * 0.55
                add(L, kick, t + b * beat); add(R, kick, t + b * beat)
            if b in (1, 3):
                sn_ = rng.standard_normal(int(0.18 * SR)) * env(int(0.18 * SR), 0.001, 0.04) * 0.08
                add(L, sn_, t + b * beat); add(R, sn_, t + b * beat)
            for h in (0, 0.5):
                hn = int(0.05 * SR); hat = np.diff(np.concatenate([[0], rng.standard_normal(hn)]))
                hat *= np.exp(-np.arange(hn) / (0.008 * SR)) * 0.05
                add(L, hat * 0.7, t + (b + h) * beat); add(R, hat, t + (b + h) * beat)
        t += bar; ci += 1
    for c in clicks:
        s = shutter() * 0.5; add(L, s, c); add(R, s, c)
    # fade in/out
    f = np.ones(n); fi = int(0.6 * SR); fo = int(1.8 * SR)
    f[:fi] = np.linspace(0, 1, fi); f[-fo:] = np.linspace(1, 0, fo)
    st = np.stack([L * f, R * f], 1); st /= max(1e-9, np.abs(st).max()) / 0.9
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
