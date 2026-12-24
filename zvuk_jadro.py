"""Společný zvuk pro videa z pokoje: nástroje, efekty, míchání s hlasem, titulky a složení MP4 1080×1920 (potřebuje numpy a ffmpeg)."""
import json
import os
import re
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR, FPS, DUR = 48000, 24, float(os.environ.get("DELKA", 60))
N = int(SR * DUR)
rng = np.random.default_rng(4)
hudba, efekty, hlas = np.zeros(N), np.zeros(N), np.zeros(N)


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


def vzor(t0, t1, krok, rada, gain, bas=None):
    i, t = 0, t0
    while t < t1 - .05:
        n = rada[i % len(rada)]
        if n:
            add(hudba, t, pizz(nota(n)), gain * (1 if i % 4 == 0 else .75))
        if bas and i % 4 == 0:
            add(hudba, t, pizz(nota(bas[i // 4 % len(bas)]), .8), gain * 1.3)
        i, t = i + 1, t + krok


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


def pokoj():
    """Tichý pokoj, hodiny, cvrčci za oknem."""
    add(efekty, 0, sum_(DUR, 60, 240), .010)
    x_ = cas(DUR)
    efekty[:] += np.sin(2 * np.pi * 4300 * x_) * np.clip(np.sin(2 * np.pi * 21 * x_), 0, 1) * (np.sin(2 * np.pi * .9 * x_) > .1) * .0035
    for i in range(60):
        add(efekty, i + .5, band(rng.normal(size=1200), 1800, 5200) * np.exp(-cas(.025) * 260), .022 if i % 2 else .016)


# ---------------------------------------------------------------------------- složení
def efektivni(x):
    return np.sqrt(np.mean(x[np.abs(x) > 1e-3] ** 2)) if np.any(np.abs(x) > 1e-3) else 1


def hlasitost(wav, filtr):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", filtr + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    e = e[e.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", e).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+)", e).group(1))


ASS = """[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: S,Inter Black,92,&H00FFFFFF,&H00100C0A,&H80000000,0,1,9,3,8,60,60,1235
[Events]
Format: Layer, Start, End, Style, Text
"""


def sloz(D, HLAS, ZAC, vystup, ef=.75, ztis=.55, navic="", zisky={}, filtr="", crf=17):
    """Přidá hlas (HLAS/L00.mp3…, začátky vět ZAC, časy slov ve slova.json), smíchá, vypálí titulky a uloží D/vystup. ef = síla efektů, ztis = o kolik pod hlasem zeslábne vše ostatní, navic = další řádky titulků, zisky = {věta: zesílení} pro tišeji nahrané věty, filtr = obrazový filtr ffmpegu před ostřením a titulky, crf = komprese (víc = menší soubor)."""
    for i, t_ in enumerate(ZAC):
        f = os.path.join(HLAS, f"L{i:02d}.mp3")
        if os.path.exists(f):
            a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
            add(hlas, t_, a.astype(float), zisky.get(i, 1))
        else:
            print("CHYBÍ HLAS", f)

    if hlas.any():
        hlas[:] = np.tanh(hlas / efektivni(hlas) * .16 * 1.5) / 1.5
        ob = np.convolve(np.abs(hlas), np.ones(4800) / 4800, "same")
        duck = 1 - ztis * np.clip(ob / .03, 0, 1)
    else:
        duck = 1
    mix = hlas + (hudba * .55 + efekty * ef) * duck
    mix[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))      # tvrdý konec bez lupnutí
    wav = os.path.join(D, "zvuk.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(mix / np.abs(mix).max() * .9, -1, 1) * 32767).astype("<i2").tobytes())

    zisk = 0.
    for _ in range(4):                                            # dorovnat na −14 LUFS i po limiteru
        zisk += -14 - hlasitost(wav, f"volume={zisk}dB,alimiter=limit=0.76:level=0:attack=2:release=60,")[0]
    af = f"volume={zisk}dB,alimiter=limit=0.76:level=0:attack=2:release=60"
    print("HLASITOST LUFS, špička:", hlasitost(wav, af + ","))

    # titulky: jedno slovo, bílé s tlustým černým okrajem
    slova = json.load(open(os.path.join(HLAS, "slova.json"))) if os.path.exists(os.path.join(HLAS, "slova.json")) else []
    cs = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
    ass = ASS
    vse = [(ZAC[i] + a, ZAC[i] + b, s) for i, v in enumerate(slova) for a, b, s in v]
    for j, (a, b, s) in enumerate(vse):
        konec = min(b + .35, vse[j + 1][0] if j + 1 < len(vse) else DUR)
        ass += f"Dialogue: 0,{cs(a)},{cs(konec)},S,{{\\fscx86\\fscy86\\t(0,80,\\fscx100\\fscy100)}}{s}\n"
    open(os.path.join(D, "titulky.ass"), "w").write(ass + navic)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", "snimky/%04d.png", "-i", "zvuk.wav",
                    "-filter_complex", "scale=1080:1920:flags=lanczos," + (filtr + "," if filtr else "") + "eq=gamma=1.13:saturation=1.07,unsharp=5:5:0.35,ass=titulky.ass", "-af", af,
                    "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", str(SR),
                    "-movflags", "+faststart", "-t", str(DUR), vystup], check=True, cwd=D)
    print("HOTOVO", os.path.join(D, vystup))


def obrazek_na_zacatek(video, obrazek, vystup, delka):
    """Vloží obrázek jako první snímek (1/24 s), zvuk posune o stejný kus a poslední snímek zkrátí tak, aby video trvalo přesně `delka` sekund."""
    n = int(delka * 24 - 1e-6)                                   # pořadí posledního snímku (obrázek = 0)
    f = (f"[0:v]scale=1080:1920:out_range=tv,format=yuv420p,setsar=1[o];[1:v]setsar=1[v];[o][v]concat=n=2:v=1:a=0[obraz];"
         f"[1:a]adelay={SR // 24}S:all=1,atrim=end={delka},afade=t=out:st={delka - .02:.3f}:d=0.02[zvuk]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", obrazek, "-i", video, "-filter_complex", f, "-map", "[obraz]", "-map", "[zvuk]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-bf", "0", "-r", "24",
                    "-bsf:v", f"setts=time_base=1/2400:ts=N*100:duration=if(eq(N\\,{n})\\,{round(delka * 2400) - n * 100}\\,100)", "-video_track_timescale", "2400",
                    "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart", vystup], check=True)
