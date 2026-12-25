"""Zvuk, titulky a složení videa „Víš, co je dnes největší problém?“ (pravi_scena.py) do MP4 1080×1920.

Spuštění:  python pravi_zvuk.py [složka s podsložkou snimky]        (potřebuje numpy a ffmpeg; výchozí ./pravi_out)
Hlas:      pravi_hlas/L00.mp3 … L07.mp3 a slova.json (časy slov uvnitř vět). Ostatní zvuky jsou syntéza (zvuk_jadro.py), bez cizích nahrávek.
"""
import sys

from zvuk_jadro import *          # noqa: F403

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "pravi_out")
ZAC = [.5, 6.6, 15.0, 22.7, 30.4, 38.0, 45.9, 52.3]           # začátky vět, stejné jako ZAC v pravi_scena.py


# ---------------------------------------------------------------------------- hudba: tiché piano v moll → prázdno → teplý dur
def piano(n, t, gain, d=3.2):
    f, x = nota(n), cas(d)
    add(hudba, t, sum(a * np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * x) * np.exp(-x * (1.1 + .75 * h)) for h, a in ((1, 1), (2, .42), (3, .2), (4, .09), (5, .04))) * np.minimum(1, x * 220) * np.clip((d - x) / .3, 0, 1), gain)


def plocha(t, d, noty, gain):
    x = cas(d)
    s = sum(np.sin(2 * np.pi * nota(n) * q * x + n) * a for n in noty for q, a in ((.9975, .5), (1.0025, .5), (2.001, .16)))
    add(hudba, t, s * obal(d, 1.1, 1.3), gain / len(noty))


AM, F, C, G, DM, E = (57, 60, 64, 45), (57, 60, 65, 41), (55, 60, 64, 48), (55, 59, 62, 43), (57, 62, 65, 50), (56, 59, 64, 40)


def doprovod(t, akord, gain=.13, krok=.5, vzorek=(3, 0, 1, 2, 1, 0, 1, 2)):
    for i, q in enumerate(vzorek):
        piano(akord[q], t + i * krok, gain * (1.25 if q == 3 else .8))
    plocha(max(0, t - .2), len(vzorek) * krok + 1.2, akord[:3], .10)


for i, a in enumerate((AM, F, AM, E, AM, F, C, G, DM, AM)):   # 4 s na akord, do 40. sekundy
    doprovod(.1 + 4 * i, a)
for t0, n in ((4.1, 72), (5.1, 71), (12.1, 76), (12.9, 74), (13.7, 71), (20.1, 72), (20.9, 69), (28.2, 71), (28.9, 67), (35.6, 69), (36.4, 65)):
    piano(n + 12, t0, .075)                                    # ozvěna mezi větami
for i, n in enumerate((57, 56, 55, 53)):                      # stíny odcházejí: sestup, pak ticho
    piano(n, 40.25 + i * .72, .17), piano(n - 12, 40.25 + i * .72, .15)
plocha(40.1, 3.5, (45, 52, 53), .13)
for t0, n in ((46.6, 69), (48.1, 64), (49.6, 65), (50.6, 64)):
    piano(n, t0, .09)
for t0, a in ((51.78, C), (53.8, G), (55.8, F)):
    doprovod(t0, a, .13, .25)
doprovod(57.05, (60, 64, 67, 36), .15, .3, (3, 0, 1, 2, 1, 2, 1, 2, 1))
plocha(56.9, 3.1, (48, 60, 64, 67), .16)
for i, n in enumerate((72, 76, 79, 84, 88)):
    add(hudba, 57.05 + i * .11, skrinka(nota(n), 2.4), .085)   # srdce na zdi

add(hudba, 58.42, skrinka(nota(84), 1.6), .10)                 # „Začíná u tebe.“

# ---------------------------------------------------------------------------- efekty
pokoj()


def papir(t, d, gain):                                        # trhání: hustá praskavá zrna, výška klesá
    x = cas(d)
    zrna = (rng.random(len(x)) < .012 + .02 * x / d) * rng.normal(size=len(x))
    add(efekty, t, band(np.convolve(zrna, np.exp(-cas(.004) * 900), "same"), 900, 9000) * obal(d, .01, .08) + sum_(d, 1500, 7000) * obal(d, .02, .1) * .35, gain)


def kroky(t, gain, n=5, krok=.32):
    for i in range(n):
        dopad(t + i * krok, gain * .78 ** i, 70, .18)
        add(efekty, t + i * krok, sum_(.07, 300, 1600) * np.exp(-cas(.07) * 70), gain * .9 * .78 ** i)      # podrážka, slyšet i z mobilu


def cvak(t, gain):
    add(efekty, t, band(rng.normal(size=1920), 1200, 6000) * np.exp(-cas(.04) * 160), gain)


def bzuk(t, d, gain):
    x = cas(d)
    add(efekty, t, np.sign(np.sin(2 * np.pi * 100 * x)) * (.5 + .5 * rng.random(len(x))) * obal(d, .004, .03), gain)


x_ = cas(3.6)                                                 # stín žije: hluboké dunění, pak úskok
add(efekty, .05, np.sin(2 * np.pi * (48 + 3 * np.sin(x_ * 2)) * x_) * obal(3.6, .5, .3), .10)
latka(1.42, .35, .07)
latka(3.3, .4, .09)
svist(3.58, .20, .22, 500, 4200)
latka(4.6, .4, .06)
latka(6.95, .45, .09, 1200, 6000)
vrz(9.35, .75, .06, 180, 330)
papir(10.10, .34, .62)
dopad(10.14, .34, 58, .4)
latka(10.95, .8, .05, 1500, 6000, 6)
dopad(11.86, .05, 220, .08)
latka(15.15, .45, .08)
x_ = cas(1.35)                                                # nos: plíživé vrzání a vystřelení s drnčením
vrz(17.0, 1.3, .045, 150, 260)
x_ = cas(.32)
add(efekty, 18.32, np.sin(2 * np.pi * np.cumsum(260 + 900 * (x_ / .32) ** 2) / SR) * obal(.32, .03, .05), .16)
x_ = cas(.7)
add(efekty, 18.62, np.sin(2 * np.pi * (150 + 40 * np.exp(-x_ * 6)) * x_ + 2.2 * np.sin(2 * np.pi * 16 * x_)) * np.exp(-x_ * 6), .20)
latka(19.3, .45, .07)
latka(22.9, .5, .035, 2500, 7000, 5)
svist(25.25, .75, .10, 250, 1500)
svist(25.95, .75, .10, 250, 1500)
lup(26.15, .10, 700, 1500)
lup(26.95, .10, 700, 1500)
latka(28.25, .6, .08)
svist(31.75, .42, .14, 200, 1800)
dopad(33.05, .30, 110, .3)
dopad(33.66, .42, 100, .4)
add(efekty, 35.3, skrinka(1568, .5), .05)
add(efekty, 35.52, skrinka(1175, .7), .07)
latka(38.75, .45, .08)
for t_, g_ in ((40.45, .16), (41.15, .16), (41.65, .15), (42.40, .22)):
    kroky(t_, g_)
latka(42.1, .5, .07)
bzuk(43.0, .14, .05)
bzuk(43.28, .18, .06)
cvak(43.60, .22)
x_ = cas(.5)
add(efekty, 43.62, np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x_ * 7)) / SR) * np.exp(-x_ * 7), .12)
x_ = cas(1.1)
add(efekty, 44.0, sum_(1.1, 350, 1500) * np.sin(np.pi * x_ / 1.1) ** 1.5, .07)                                                    # povzdech
for t_ in (47.35, 47.95, 48.55):                              # další „přítel“
    add(efekty, t_, skrinka(1760, .35), .10)
    add(efekty, t_ + .07, skrinka(2349, .4), .09)
latka(50.1, .5, .05)
dopad(50.72, .30, 190, .14)
cvak(50.72, .12)
cvak(51.70, .40)
latka(53.95, .5, .09)
vrz(54.5, .22, .05)
svist(54.22, .45, .13)
dopad(54.76, .34, 130)
latka(54.76, .35, .12)
for i in range(7):
    dopad(55.05 + i * .24, .035, 140, .08)                    # tlapky po dece
kocka(56.05, [500, 720, 620], .26, .09, .5)                   # „mrr?“
latka(56.4, .5, .06)
x_ = cas(DUR - 57.3)                                          # předení až do konce
add(efekty, 57.3, band(rng.normal(size=len(x_)), 45, 700) * np.clip(np.sin(2 * np.pi * 25 * x_), 0, 1) ** 1.5 * (.55 + .45 * (.5 + .5 * np.sin(2 * np.pi * x_ / 1.55))) * np.clip(x_ / .6, 0, 1), .21)

# moudro bez hlasu, napsané do stínu srdce na zdi
MOUDRO = "".join(f"Dialogue: 1,0:00:{a},0:00:{b},S,{{\\an5\\pos(548,{y})\\fs{v}\\bord4\\shad0\\fad(120,0)}}{s}\n" for a, b, y, v, s in (
    ("56.98", "58.42", 590, 80, "Změna\\Nnezačíná\\Nu druhých."), ("58.42", "60.00", 585, 104, "Začíná\\Nu tebe.")))
sloz(D, os.path.join(HERE, "pravi_hlas"), ZAC, "co_je_nejvetsi_problem_9x16.mp4", ef=2.0, ztis=.85, navic=MOUDRO)
