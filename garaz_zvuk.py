"""Zvuk ke scéně garaz_scena.py (syntéza, bez cizích nahrávek) a složení MP4 1080x1920.
Spuštění:  python garaz_zvuk.py [složka]      (výchozí ./garaz_out; potřebuje numpy a ffmpeg)"""
import os
import subprocess
import sys
import wave

import numpy as np

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "garaz_out")
SR, FPS, N = 48000, 30, 165
t = np.arange(int(SR * N / FPS)) / SR
rng = np.random.default_rng(3)
out = np.zeros_like(t)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, len(x))
    return y / np.abs(y).max()


def add(frame, sig, gain):
    i = int((frame - 1) / FPS * SR)
    n = min(len(sig), len(out) - i)
    out[i:i + n] += sig[:n] * gain


def tone(f, dur, decay, harm=((1, 1), (2, .35), (3, .15))):
    x = np.arange(int(dur * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * k * x) for k, a in harm) * np.exp(-x * decay) * np.minimum(1, x * 200)


noise = rng.normal(size=len(t))
out += band(noise, 60, 260) * .012                                                      # tichá noc
out += np.sin(2 * np.pi * 4300 * t) * np.clip(np.sin(2 * np.pi * 21 * t), 0, 1) * (np.sin(2 * np.pi * .9 * t) > .1) * .008   # cvrčci
fr = t * FPS + 1
out += band(noise, 900, 4200) * (.45 + .55 * np.abs(np.sin(2 * np.pi * fr / 15))) ** 2 * np.clip((48 - fr) / 4, 0, 1) * .09    # leštění
thud = tone(85, .25, 26)
for f_, g in ((89, .20), (98, .22), (123, .16)):                                        # dva kroky, dopad kočky
    add(f_, thud, g)
x = np.arange(int(.28 * SR)) / SR
add(106, band(rng.normal(size=len(x)), 300, 2600) * np.sin(np.pi * x / .28) ** 2, .16)  # švih paže
for i, f_ in enumerate((523.25, 659.25, 783.99)):                                       # nápad: tři tóny u plakátu
    add(57 + i * 4, tone(f_, .8, 5), .07)
for f_ in (261.63, 392.0, 523.25, 659.25, 1046.5):                                      # vítězný akord s pěstí
    add(113, tone(f_, 1.7, 2.2), .075)
add(113, tone(65.4, .6, 7), .25)
out *= np.clip((t[-1] - t) / .35, 0, 1)
out = np.tanh(out * 1.6) * .8
wav = os.path.join(D, "zvuk.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(D, "snimky", "%04d.png"), "-i", wav,
                "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-movflags", "+faststart", "-t", str(N / FPS),
                os.path.join(D, "velka_cena_zitra_9x16.mp4")], check=True)
