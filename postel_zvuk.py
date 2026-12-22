"""Zvuk, titulky a složení videa „Převlíkám postel“ (postel_scena.py) do MP4 1080×1920.

Spuštění:  python postel_zvuk.py [složka s podsložkou snimky]        (potřebuje numpy a ffmpeg; výchozí ./postel_out)
Hlas:      postel_hlas/L00.mp3 … L10.mp3 a slova.json (časy slov uvnitř vět). Ostatní zvuky jsou syntéza, bez cizích nahrávek.
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "postel_out")
HLAS = os.path.join(HERE, "postel_hlas")
SR, FPS, DUR = 48000, 24, 60.0
N = int(SR * DUR)
rng = np.random.default_rng(4)
hudba, efekty, hlas = np.zeros(N), np.zeros(N), np.zeros(N)
ZAC = [.35, 5.5, 8.3, 12.0, 15.4, 19.3, 28.2, 37.55, 41.3, 45.4, 54.1]      # začátky vět, stejné jako VETY v postel_scena.py


def cas(d):
    return np.arange(int(d * SR)) / SR


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, len(x))
    return y / max(np.abs(y).max(), 1e-9)


def sum_(d, lo, hi):
    return band(rng.normal(size=int(d * SR)), lo, hi)


def add(bus, t, sig, gain):
    i = int(t * SR)
    n = min(len(sig), N - i)
    if n > 0:
        bus[i:i + n] += sig[:n] * gain


def obal(d, nab, dob):
    x = cas(d)
    return np.clip(x / nab, 0, 1) * np.clip((d - x) / dob, 0, 1)


# ---------------------------------------------------------------------------- nástroje
def pizz(f, d=.5):
    x = cas(d)
    return sum(a * np.sin(2 * np.pi * f * h * x) * np.exp(-x * (7 + 4 * h)) for h, a in ((1, 1), (2, .55), (3, .3), (4, .12))) * np.minimum(1, x * 500)


def skrinka(f, d=1.8):
    x = cas(d)
    return (np.sin(2 * np.pi * f * x) * np.exp(-x * 2.6) + .35 * np.sin(2 * np.pi * f * 4.02 * x) * np.exp(-x * 7) + .18 * np.sin(2 * np.pi * f * 2 * x) * np.exp(-x * 4)) * np.minimum(1, x * 900)


def housle(f, d):
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + .006 * np.sin(2 * np.pi * 5.6 * x) * np.clip(x * 3 - .4, 0, 1))) / SR
    return sum(np.sin(ph * h) / h ** 1.25 for h in range(1, 9)) * obal(d, .12, .18) * .5


def nota(n):
    return 440 * 2 ** ((n - 69) / 12)


# ---------------------------------------------------------------------------- hudba: plíživé pizzicato → napětí → smutné housle → ukolébavka
def vzor(t0, t1, krok, rada, gain, bas=None):
    i, t = 0, t0
    while t < t1 - .05:
        n = rada[i % len(rada)]
        if n:
            add(hudba, t, pizz(nota(n)), gain * (1 if i % 4 == 0 else .75))
        if bas and i % 4 == 0:
            add(hudba, t, pizz(nota(bas[i // 4 % len(bas)]), .8), gain * 1.3)
        i, t = i + 1, t + krok


PLIZ = [57, 0, 60, 0, 64, 0, 63, 0, 62, 0, 60, 0, 59, 0, 56, 0]
vzor(0, 3.6, .15, PLIZ, .16, [45, 45, 40, 40])
vzor(5.2, 11.0, .15, PLIZ, .15, [45, 45, 40, 40])
vzor(11.3, 13.4, .13, [60, 64, 67, 72, 67, 64, 60, 64], .15, [48, 43])
vzor(15.0, 18.2, .16, PLIZ, .13, [45, 45, 40, 40])
vzor(18.9, 23.4, .125, [57, 57, 60, 57, 57, 57, 63, 62], .15, [45, 45, 44, 44])
vzor(25.9, 28.0, .11, [57, 60, 63, 66, 69, 66, 63, 60], .17, [45, 44, 43, 42])
for t0, n, d in ((28.6, 76, .8), (29.4, 74, .5), (29.9, 72, .8), (30.8, 71, .55), (31.35, 69, 1.0), (32.4, 72, .7), (33.1, 71, .5), (33.6, 68, .55), (34.15, 69, 1.1)):
    add(hudba, t0, housle(nota(n), d), .15)
vzor(36.0, 38.5, .10, [57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81], .14)
vzor(44.0, 47.6, .11, [69, 72, 75, 72, 69, 66, 63, 66], .15, [45, 39, 45, 38])
for t0, n in ((47.8, 57), (48.35, 56), (48.9, 55), (49.5, 53)):
    add(hudba, t0, pizz(nota(n), .9), .16)
UKOL = [(0, 76), (.45, 79), (.9, 84), (1.8, 83), (2.25, 79), (2.7, 76), (3.6, 77), (4.05, 81), (4.5, 84), (5.4, 83), (5.85, 79), (6.3, 74), (7.2, 72)]
for t0, n in UKOL:
    add(hudba, 51.7 + t0, skrinka(nota(n)), .10)
for t0, n in ((0, 48), (1.8, 43), (3.6, 53), (5.4, 43), (7.2, 48)):
    add(hudba, 51.7 + t0, skrinka(nota(n + 12), 2.2), .06)


# ---------------------------------------------------------------------------- efekty
def latka(t, d, gain, lo=500, hi=5200, f=9):                  # šustění: šum v krátkých nepravidelných vlnách
    x = cas(d)
    m = .35 + .65 * np.abs(np.sin(2 * np.pi * f * x / 2 + 2 * np.sin(x * 11)))
    add(efekty, t, sum_(d, lo, hi) * m * obal(d, .05, min(.2, d / 2)), gain)


def svist(t, d, gain, lo=250, hi=2600):
    add(efekty, t, sum_(d, lo, hi) * np.sin(np.pi * cas(d) / d) ** 2, gain)


def dopad(t, gain, f=78, d=.3):
    x = cas(d)
    add(efekty, t, np.sin(2 * np.pi * f * x * (1 - .5 * x)) * np.exp(-x * 20) + sum_(d, 80, 900) * np.exp(-x * 45) * .5, gain)


def vrz(t, d, gain, f0=210, f1=330):                          # napínání látky a dřeva
    x = cas(d)
    f = f0 + (f1 - f0) * x / d + 14 * np.sin(x * 37)
    add(efekty, t, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 23 * x) > .2) * obal(d, .1, .08) * .3 + sum_(d, 700, 3000) * obal(d, .1, .1) * .3, gain)


def lup(t, gain, f0=420, f1=1100):
    x = cas(.11)
    add(efekty, t, np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * x / .11) / SR) * np.exp(-x * 22), gain)


def kocka(t, body, d, gain, drs=0.):                          # hlas kočky: zdroj s formanty, body = průběh výšky
    x = cas(d)
    f = np.interp(x / d, np.linspace(0, 1, len(body)), body) * (1 + .012 * np.sin(2 * np.pi * 7 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    form = np.interp(x / d, [0, .35, 1], [900, 1700, 800])
    s = sum(np.sin(ph * h) * (np.exp(-((f * h - form) / 520) ** 2) + .35 * np.exp(-((f * h - 3000) / 700) ** 2) + .1) for h in range(1, 14))
    s = s / np.abs(s).max() * (1 - drs + drs * (.5 + .5 * np.sin(2 * np.pi * 27 * x)))
    add(efekty, t, s * obal(d, .05, d * .35), gain)


add(efekty, 0, sum_(DUR, 60, 240), .010)                      # tichý pokoj, hodiny, cvrčci za oknem
x_ = cas(DUR)
efekty += np.sin(2 * np.pi * 4300 * x_) * np.clip(np.sin(2 * np.pi * 21 * x_), 0, 1) * (np.sin(2 * np.pi * .9 * x_) > .1) * .0035
for i in range(60):
    add(efekty, i + .5, band(rng.normal(size=1200), 1800, 5200) * np.exp(-cas(.025) * 260), .022 if i % 2 else .016)
for t_, d_ in ((.02, .45), (.52, .42), (.98, .36), (1.4, .5), (1.94, .4), (2.4, .28), (2.72, .6)):
    latka(t_, d_, .10, f=16)                                  # boule pobíhá pod prostěradlem
lup(3.74, .30)
kocka(3.95, [520, 760, 640], .28, .10, .5)                    # „mrr?“
latka(5.6, 1.1, .20)
latka(8.0, .35, .06)
dopad(9.95, .22, 95)
svist(10.95, .62, .24)
latka(11.72, .35, .12)
svist(12.0, .55, .22)
dopad(12.5, .14, 60)
latka(12.75, .7, .11)
lup(13.75, .14, 300, 520)
dopad(17.5, .20, 95)
svist(18.48, .4, .16, 400, 3400)
dopad(18.96, .22, 88)
vrz(19.75, .35, .07)
vrz(20.55, .5, .09)
svist(21.6, .5, .20)
x_ = cas(1.9)
add(efekty, 23.65, band(np.sign(np.sin(2 * np.pi * np.cumsum(105 + 18 * np.sin(x_ * 2.6)) / SR)), 90, 1500) * (.55 + .45 * np.sin(2 * np.pi * 26 * x_)) * obal(1.9, .3, .4), .13)      # vrčení
for t_ in (24.95, 25.12):
    add(efekty, t_, sum_(.12, 1800, 7000) * np.exp(-cas(.12) * 30), .13)
for t_, d_ in ((25.95, .45), (26.7, .28), (27.25, .5)):
    vrz(t_, d_, .10)
    latka(t_, d_, .13)
lup(34.5, .10, 420, 300)
vrz(36.05, .8, .09)
vrz(37.0, .7, .09, 260, 390)
vrz(37.8, .9, .12, 300, 520)
x_ = cas(.55)                                                 # pustil: brnknutí, svist, rána, dopad na zem
add(efekty, 38.70, np.sin(2 * np.pi * np.cumsum(170 + 90 * np.exp(-x_ * 9) + 26 * np.sin(2 * np.pi * 17 * x_) * np.exp(-x_ * 5)) / SR) * np.exp(-x_ * 6), .30)
svist(38.72, .42, .26, 300, 4200)
x_ = cas(.16)
add(efekty, 38.82, np.sin(2 * np.pi * 620 * x_) * np.exp(-x_ * 34) + .7 * np.sin(2 * np.pi * 187 * x_) * np.exp(-x_ * 22), .42)
dopad(39.18, .60, 62, .4)
dopad(39.34, .25, 85)
latka(39.3, .8, .12, 400, 3600)
lup(42.05, .07, 900, 1300)
kocka(43.05, [480, 820, 700, 430], .62, .17)                  # „mňau“
for t_ in np.arange(44.0, 47.5, .37):
    latka(t_, .34, .15, f=14)
dopad(45.2, .12, 110)
svist(46.35, .3, .14)
dopad(47.66, .24, 70)
x_ = cas(1.0)
add(efekty, 48.0, sum_(1.0, 350, 1500) * np.sin(np.pi * np.clip(x_ / 1.0, 0, 1)) ** 1.5, .085)                                    # povzdech
latka(50.05, .75, .13)
lup(51.0, .22)
latka(56.55, .6, .07, 300, 2600)
x_ = cas(DUR - 56.6)                                          # předení až do konce
nad = .5 + .5 * np.sin(2 * np.pi * x_ / 1.55)
add(efekty, 56.6, band(rng.normal(size=len(x_)), 45, 420) * np.clip(np.sin(2 * np.pi * 25 * x_), 0, 1) ** 1.5 * (.55 + .45 * nad) * np.clip(x_ / .6, 0, 1), .19)
add(efekty, 58.98, band(rng.normal(size=1920), 1200, 6000) * np.exp(-cas(.04) * 160), .30)                                        # cvak vypínače
add(efekty, 59.36, skrinka(2093, .6), .10)

# ---------------------------------------------------------------------------- hlas
for i, t_ in enumerate(ZAC):
    f = os.path.join(HLAS, f"L{i:02d}.mp3")
    if os.path.exists(f):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        add(hlas, t_, a.astype(float), 1)
    else:
        print("CHYBÍ HLAS", f)


def efektivni(x):
    return np.sqrt(np.mean(x[np.abs(x) > 1e-3] ** 2)) if np.any(np.abs(x) > 1e-3) else 1


if hlas.any():
    hlas = np.tanh(hlas / efektivni(hlas) * .16 * 1.5) / 1.5
    ob = np.convolve(np.abs(hlas), np.ones(4800) / 4800, "same")
    duck = 1 - .55 * np.clip(ob / .03, 0, 1)
else:
    duck = 1
mix = hlas + (hudba * .55 + efekty * .75) * duck
mix[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))      # tvrdý konec bez lupnutí
wav = os.path.join(D, "zvuk.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
    w.writeframes((np.clip(mix / np.abs(mix).max() * .9, -1, 1) * 32767).astype("<i2").tobytes())


def hlasitost(filtr):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", filtr + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    e = e[e.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", e).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+)", e).group(1))


zisk = 0.
for _ in range(4):                                            # dorovnat na −14 LUFS i po limiteru
    zisk += -14 - hlasitost(f"volume={zisk}dB,alimiter=limit=0.76:level=0:attack=2:release=60,")[0]
af = f"volume={zisk}dB,alimiter=limit=0.76:level=0:attack=2:release=60"
print("HLASITOST LUFS, špička:", hlasitost(af + ","))

# ---------------------------------------------------------------------------- titulky: jedno slovo, bílé s tlustým černým okrajem
slova = json.load(open(os.path.join(HLAS, "slova.json"))) if os.path.exists(os.path.join(HLAS, "slova.json")) else []
cs = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
ass = """[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: S,Inter Black,92,&H00FFFFFF,&H00100C0A,&H80000000,0,1,9,3,8,60,60,1235
[Events]
Format: Layer, Start, End, Style, Text
"""
vse = [(ZAC[i] + a, ZAC[i] + b, s) for i, v in enumerate(slova) for a, b, s in v]
for j, (a, b, s) in enumerate(vse):
    konec = min(b + .35, vse[j + 1][0] if j + 1 < len(vse) else DUR)
    ass += f"Dialogue: 0,{cs(a)},{cs(konec)},S,{{\\fscx86\\fscy86\\t(0,80,\\fscx100\\fscy100)}}{s}\n"
open(os.path.join(D, "titulky.ass"), "w").write(ass)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", "snimky/%04d.png", "-i", "zvuk.wav",
                "-vf", "scale=1080:1920:flags=lanczos,eq=gamma=1.13:saturation=1.07,unsharp=5:5:0.35,ass=titulky.ass", "-af", af,
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", str(SR),
                "-movflags", "+faststart", "-t", str(DUR), "prevlikam_postel_9x16.mp4"], check=True, cwd=D)
print("HOTOVO", os.path.join(D, "prevlikam_postel_9x16.mp4"))
