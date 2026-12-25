"""Zvuk a složení videa „Předsevzetí“: python3 stavba_zvuk.py [složka se snimky/] [výstup.mp4]"""
import re
import sys

from zvuk_jadro import *          # noqa: F403
from zvuk_jadro import N, add, band, cas, dopad, efekty, hudba, kocka, latka, lup, nota, obal, pizz, rng, skrinka, sloz, sum_, svist, vrz, vzor

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "stavba_out"))
scena = open(os.path.join(HERE, "stavba_scena.py")).read()       # časy vět jsou jen na jednom místě
ZAC = json.loads(re.search(r"^ZAC = (\[.*?\])", scena, re.M).group(1))


# ---------------------------------------------------------------------------- efekty
def motor(body, gain, valec=.75, hrub=.5):
    """Motor: (čas, Hz, síla); valec = klepání dieselu, hrub = šum."""
    x = cas(DUR)
    T_, F_, G_ = zip(*body)
    f, g = np.interp(x, T_, F_), np.interp(x, T_, G_)
    f = f * (1 + .02 * np.sin(2 * np.pi * 3.1 * x) + .012 * np.sin(2 * np.pi * 7.3 * x))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * h + h) / h ** .9 for h in (1, 2, 3, 4, 6, 8)) * (valec + (1 - valec) * np.sin(ph / 2))
    efekty[:] += (np.tanh(s * .6) * .5 + band(rng.normal(size=len(x)), 90, 900) * np.interp(x, T_, np.array(F_) / 90) * hrub) * g * gain


def hydraulika(t, d, gain, f0=180, f1=300):
    """Hydraulika ramene: kvílení čerpadla a šum oleje."""
    x = cas(d)
    ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.sin(np.pi * x / d) ** 2) / SR
    add(efekty, t, (sum(np.sin(ph * h) / h for h in (1, 2, 3, 5)) * .22 + sum_(d, 600, 2600) * .30) * obal(d, .08, .15), gain)


def krok_snih(t, gain):
    x = cas(.17)
    add(efekty, t, sum_(.17, 900, 5200) * np.abs(np.sin(2 * np.pi * 31 * x)) * obal(.17, .02, .1), gain)
    dopad(t, gain * .5, 70, .15)


def sesun(t, d, gain):
    """Sníh padá ze lžíce: šustivá lavina a těžký dopad."""
    add(efekty, t, sum_(d, 300, 4200) * obal(d, .12, d * .6) * (.7 + .3 * np.abs(np.sin(2 * np.pi * 13 * cas(d)))), gain)
    dopad(t + .45, gain * 1.6, 52, .45)
    dopad(t + .60, gain * 1.1, 44, .5)


def pipani(t0, t1, gain):
    """Couvací pípání stroje."""
    t = t0
    while t < t1:
        x = cas(.32)
        add(efekty, t, (np.sin(2 * np.pi * 1180 * x) + .3 * np.sin(2 * np.pi * 2360 * x)) * obal(.32, .01, .03), gain)
        t += .72


def nadech(t, gain, ven):
    d = .24 if ven else .20
    add(efekty, t, sum_(d, 500 if ven else 1100, 2300 if ven else 4200) * np.sin(np.pi * cas(d) / d) ** 1.5, gain)


def ohen(t0, t1, gain):
    add(efekty, t0, sum_(t1 - t0, 90, 700) * obal(t1 - t0, .1, .1), gain * .35)
    for _ in range(int((t1 - t0) * 9)):
        add(efekty, rng.uniform(t0, t1 - .05), sum_(.018, 1200, 7000) * np.exp(-cas(.018) * 260), gain * rng.uniform(.4, 1.6))


def cinkot(t, gain, fs=(2093, 2637, 3136)):
    for i, f in enumerate(fs):
        add(efekty, t + i * .07, skrinka(f, .8), gain)


x_ = cas(DUR)
add(efekty, 0, sum_(DUR, 120, 700) * (.7 + .3 * np.sin(2 * np.pi * .11 * x_)), .012)                      # zimní vítr
motor([(0, 46, .75), (.45, 48, .7), (1.2, 74, 1.), (1.5, 58, .8), (2.28, 44, .6), (2.32, 38, .22), (4.8, 38, .22), (4.9, 48, .5), (5.3, 62, .8), (6.3, 46, .55), (6.95, 42, .4), (7.05, 38, .14), (13.7, 38, .14), (13.8, 40, .22),
       (19.75, 40, .22), (19.8, 40, 0), (22.1, 40, 0), (22.2, 38, .12), (26.1, 38, .12), (26.2, 38, 0), (44.4, 38, 0), (44.5, 40, .24), (51.95, 40, .22), (53.0, 58, .50), (54.75, 60, .55), (55.05, 72, .85), (55.75, 48, .5), (57.9, 42, .35), (58.05, 46, .6), (60, 44, .55)], .050)      # bagr
motor([(0, 30, 0), (26.2, 30, 0), (26.3, 34, .05), (33.7, 36, .07), (33.9, 40, .22), (35.4, 44, .55), (38.4, 50, .8), (40.4, 52, .85), (40.6, 40, .7), (41.0, 29, .65), (43.70, 29, .65), (43.76, 29, 0), (48.4, 34, 0), (48.7, 44, .45), (50.8, 48, .6), (53.2, 42, .1), (53.4, 42, 0), (60, 42, 0)], .060, .7, .7)      # popeláři

# háček: lžíce letí do objektivu
kocka(.06, (520, 700, 860, 640), .30, .20), lup(.42, .16, 300, 700), hydraulika(.35, .5, .12), hydraulika(.85, .6, .20, 220, 420), svist(.80, .60, .22, 150, 1800)
dopad(1.36, .30, 95, .25), vrz(1.36, .14, .12, 420, 300), sesun(1.38, .8, .16), dopad(2.22, .42, 58, .3)
# příchod do práce
for t in np.arange(2.75, 7.0, .43):                             # šourání
    krok_snih(t, .13), latka(t + .10, .22, .05, 900, 4200, 15)
pipani(2.5, 4.7, .030)
hydraulika(4.85, .5, .10), vrz(5.32, .2, .10, 300, 220), sesun(5.35, 1.0, .20)
lup(6.52, .10, 1500, 2300)                                      # nic, jde dál
svist(7.0, .5, .08), svist(8.05, .35, .05, 200, 900), lup(8.56, .16, 260, 620)      # klimbne a trhne sebou
ohen(9.15, 19.8, .040), ohen(22.15, 26.2, .040), ohen(44.4, 55.5, .040)
latka(9.5, .3, .10), lup(9.96, .24, 380, 1250)                  # lekne se
latka(10.8, .25, .07), svist(12.6, .3, .10), dopad(12.98, .14, 150, .12)             # ukáže na kalendář
for t in (14.05, 14.35, 14.66):
    svist(t, .17, .08, 500, 2800)                               # mávne rukou
latka(16.15, .3, .07), latka(17.5, .35, .09), cinkot(17.86, .035, (1568, 1976, 2349))      # mrkev
for t in np.arange(19.85, 22.1, .32):
    krok_snih(t, .15)
cinkot(19.95, .05), lup(20.55, .12, 500, 900)                   # pivo
latka(22.25, .3, .08), lup(23.28, .20, 420, 1100), svist(25.35, .9, .16, 120, 2200)
# noční běh z prvního pohledu
KROK = 2.15 / 3.35 / 2
for i, t in enumerate(np.arange(26.35, 40.75, KROK)):
    krok_snih(t, .17 if i % 2 else .14)
    if i % 2 == 0:
        nadech(t + .05, .060, True)
    elif i % 4 == 1:
        nadech(t + .05, .040, False)
for t in (28.32, 28.47):
    add(efekty, t, np.sin(2 * np.pi * 2350 * cas(.09)) * obal(.09, .005, .03), .055)      # hodinky pípnou
svist(35.0, .5, .12, 150, 1500), lup(35.25, .16, 240, 520)
latka(38.25, .4, .09, 1500, 7000, 12), lup(38.72, .10, 900, 1500)                      # jízdenka
vrz(40.5, .55, .22, 720, 560), latka(40.6, .7, .10, 700, 3800, 21)                       # brzdy
add(efekty, 41.05, sum_(.6, 1800, 8000) * np.exp(-cas(.6) * 6), .12)                    # vzduchové brzdy
hydraulika(41.7, .55, .16, 160, 260), dopad(42.24, .26, 84, .3), lup(42.75, .24, 180, 560), svist(42.9, .8, .20, 160, 1900)
dopad(43.71, .60, 60, .5), latka(43.72, .5, .16, 300, 2600, 17)                          # pytel na objektivu
for i in range(3):
    lup(44.02 + i * .10, .05, 900 - 160 * i, 620 - 120 * i)
# smích na stavbě
for t in np.arange(44.75, 48.4, .87):
    dopad(t, .11, 170, .1)                                      # plácá se do kolena
for t in np.arange(48.9, 54.9, .87):
    dopad(t, .06, 170, .1)
for i in range(5):                                              # Arnymod se chichotá a dostane nápad
    kocka(47.34 + i * .13, (620, 760, 640), .10, .13)
kocka(48.08, (420, 560, 760), .30, .16)
latka(49.4, .3, .08), lup(49.95, .14, 420, 900)
for t in (50.0, 50.42):                                         # popeláři odtroubí
    for f in (311, 392, 466):
        add(efekty, t, np.sign(np.sin(2 * np.pi * f * cas(.26))) * obal(.26, .02, .05) * .3 + 0, .075)
# závěr: Arnymod je zasype
hydraulika(52.0, .9, .08), hydraulika(52.75, 1.7, .15, 200, 360)
vrz(54.97, .2, .14, 320, 220), sesun(55.01, 1.2, .30), dopad(55.57, .50, 46, .6)
add(efekty, 55.60, sum_(1.5, 2500, 9000) * np.exp(-cas(1.5) * 2.6), .12)                 # oheň zasyčí
lup(56.2, .13, 1300, 1900), lup(56.4, .13, 1500, 2100), latka(56.65, .3, .06), latka(56.8, .2, .10), lup(56.98, .26, 300, 1250)
kocka(58.16, (430, 640, 700, 520), .42, .22)
lup(58.88, .24, 1500, 2300), cinkot(58.90, .04)

# ---------------------------------------------------------------------------- hudba: úsměvné brnkání, v noci tajemná skříňka
Q = .25
vzor(0, 2.2, Q, [67, 0, 71, 74, 0, 71, 67, 0], .11, [43, 50])
vzor(2.3, 6.9, Q * 2, [55, 0, 58, 0, 62, 0, 58, 0], .10, [43, 41, 39, 38])                                # unavený pochod
for t, m in ((7.05, 62), (7.55, 61), (8.05, 60), (8.58, 67)):
    add(hudba, t, pizz(nota(m), .7), .16)
vzor(9.2, 13.6, Q * 2, [67, 0, 71, 0, 74, 0, 71, 0], .08, [43, 48])
vzor(13.8, 19.7, Q * 2, [71, 0, 74, 0, 79, 0, 74, 0], .08, [43, 45, 48, 50])
vzor(19.85, 22.1, Q, [79, 0, 83, 86, 0, 83, 79, 0], .09, [43, 50])
vzor(22.2, 25.2, Q * 2, [67, 0, 71, 0, 74, 0, 71, 0], .08, [43, 48])
for i, t in enumerate(np.arange(26.3, 40.4, .64)):                                                        # noc
    m = (76, 79, 83, 79, 74, 78, 81, 78)[i % 8]
    add(hudba, t, skrinka(nota(m)), .075)
    add(hudba, t, pizz(nota((40, 40, 38, 38)[i // 2 % 4]), .7), .13)
for t, m in ((40.9, 52), (41.4, 51), (41.9, 50), (42.4, 49)):
    add(hudba, t, pizz(nota(m), .8), .20)
vzor(44.8, 51.9, Q, [67, 0, 71, 74, 0, 71, 79, 0, 72, 0, 76, 79, 0, 76, 72, 0], .10, [43, 50, 48, 50])
vzor(52.0, 55.0, Q * 2, [67, 0, 68, 0, 69, 0, 70, 0], .10, [43, 44, 45, 46])                              # napětí
for i, m in enumerate((74, 71, 67, 71, 74, 79)):
    add(hudba, 56.1 + i * .25, pizz(nota(m), .6), .12)
for m in (55, 67, 71, 74, 79):
    add(hudba, 59.15, skrinka(nota(m), .8), .09)

# ---------------------------------------------------------------------------- závěrečná otázka na obrazovce
nadpis = "".join(f"Dialogue: 1,0:00:{a:05.2f},0:01:00.00,S,{{\\an5\\pos(540,{y})\\fs{fs}\\1c&H{barva}&\\3c&H2A150A&\\bord12\\fad(200,0)\\fscx80\\fscy80\\t(0,200,\\fscx100\\fscy100)}}{txt}\n"
                 for a, y, fs, barva, txt in ((56.0, 200, 92, "FFFFFF", "A jaké máte"), (56.15, 318, 116, "1FCDFF", "PŘEDSEVZETÍ"), (56.3, 436, 92, "FFFFFF", "vy?")))
def ztlum(a, b, hz):
    """Dolní propust mezi časy a–b: sníh nebo pytel přes uši."""
    m = np.interp(cas(DUR), [a, a + .03, b - .05, b], [0, 1, 1, 0])
    for bus in (hudba, efekty):
        X = np.fft.rfft(bus)
        X /= 1 + (np.fft.rfftfreq(N, 1 / SR) / hz) ** 4
        bus[:] = bus * (1 - m) + np.fft.irfft(X, N) * m


ztlum(2.02, 2.31, 500), ztlum(43.80, 44.42, 320), ztlum(55.72, 56.15, 700)
efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
if __name__ == "__main__":
    sloz(D, os.path.join(HERE, "stavba_hlas"), ZAC, sys.argv[2] if len(sys.argv) > 2 else "predsevzeti_FINAL.mp4", ef=2.0, ztis=.88, navic=nadpis, zisky={0: .8, 1: .8, 2: .9, 3: 1.15, 4: 1.35, 5: 1.4, 6: 1.25, 8: 1.1, 10: 1.6, 11: 1.25, 12: 1.15, 13: .85})      # dorovná tišeji nahrané věty
