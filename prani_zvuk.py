"""Zvuk a složení videa „Seznam přání“: python3 prani_zvuk.py [složka se snimky/] [výstup.mp4]"""
import os
import re
import sys

from zvuk_jadro import *          # noqa: F403
from zvuk_jadro import DUR, SR, add, cas, dopad, efekty, housle, hudba, json, kocka, latka, lup, nota, np, obal, obrazek_na_zacatek, pizz, rng, skrinka, sloz, sum_, svist, vrz      # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "prani_out"))
scena = open(os.path.join(HERE, "prani_scena.py")).read()        # časy vět jsou jen na jednom místě
ZAC = json.loads(re.search(r"^ZAC = (\[.*?\])", scena, re.M).group(1))


# ---------------------------------------------------------------------------- hudba: „Jingle Bells“ (Pierpont 1857) pro hraní, „Tichá noc“ (Gruber 1818) pro vzpomínku; vlastní aranž
def rolnicky(t, gain):
    x = cas(.22)
    add(efekty, t, sum(np.sin(2 * np.pi * f * x + f) for f in (5230, 6110, 7040, 8210)) * .16 * np.exp(-x * 22) + sum_(.22, 6000, 12000) * np.exp(-x * 30) * .6, gain)


def melodie(t, doba, noty, gain, posun=0, nastroj="skrinka"):
    """noty = [(tón nebo 0, počet dob)…]; vrací čas konce."""
    for n, d in noty:
        if n:
            f = nota(n + posun)
            if nastroj == "pizz":
                add(hudba, t, pizz(f, .5), gain * 1.6)
            else:
                add(hudba, t, skrinka(f, 1.9), gain), add(hudba, t, skrinka(2 * f, 1.1), gain * .25)
        t += d * doba
    return t


def doprovod(t, doba, akordy, gain, dob=4):
    """Basa na první dobu, akord na ostatní; akordy = [(bas, (tóny))…] po taktech."""
    for bas, ak in akordy:
        add(hudba, t, pizz(nota(bas), .9), gain * 1.6)
        for j in range(1, dob):
            for a in ak:
                add(hudba, t + j * doba, pizz(nota(a), .4), gain * .45)
        t += dob * doba


C, F_, G, D7 = (48, (60, 64, 67)), (53, (60, 65, 69)), (43, (59, 62, 67)), (50, (60, 66, 69))
RB = [(76, 1), (76, 1), (76, 2), (76, 1), (76, 1), (76, 2), (76, 1), (79, 1), (72, 1.5), (74, .5), (76, 4),
      (77, 1), (77, 1), (77, 1.5), (77, .5), (77, 1), (76, 1), (76, 1), (76, .5), (76, .5), (76, 1), (74, 1), (74, 1), (76, 1), (74, 2), (79, 2)]
RB2 = RB[:-8] + [(79, 1), (79, 1), (77, 1), (74, 1), (72, 4)]
b = 60 / 184                                                    # rychlé rolničky
# 0–2,9 s: zvědavý úvod, zastaví se, když seznam sklouzne
melodie(.15, b, RB[:8], .085), doprovod(.15, b, [C, C], .10)
# honička 3,05–4,9
for i in range(12):
    add(hudba, 3.05 + i * .155, pizz(nota((60, 64, 67, 72, 67, 64, 62, 65, 69, 74, 77, 79)[i]), .3), .16 + .006 * i)
    add(hudba, 3.05 + i * .155, pizz(nota((48, 0, 48, 0, 43, 0, 50, 0, 50, 0, 43, 0)[i] or 36), .3), .10)
# 5–7,9 s: dítě s katalogem; tlumeně, pak zadržený dech
melodie(5.0, b * 1.1, RB[:9], .085, 12), doprovod(5.0, b * 1.1, [C, C], .07)
x = cas(.75)
add(hudba, 7.30, sum(np.sin(2 * np.pi * np.cumsum(nota(n) * (1 + .25 * x / .75)) / SR) for n in (60, 64, 67)) * (x / .75) ** 2 * .35, .12)
# 8–11,5 s: lavina = plné „Rolničky“
melodie(8.02, b, RB, .13, 0), doprovod(8.02, b, [C, C, C], .15)
for i in range(11):
    rolnicky(8.02 + i * b, .040)
for i, n in enumerate((79, 76, 72, 67, 64, 60, 55)):              # sesypání
    add(hudba, 11.22 + i * .055, pizz(nota(n), .3), .15)
add(hudba, 12.03, pizz(nota(84), .4), .15)                        # míč na čepici
# 12,9–20 s: dospělý, stejná písnička pomaleji
melodie(12.92, .40, RB[:19], .070), doprovod(12.92, .40, [C, C, C, C], .085)
# 17–20,4: „Tichá noc“ se ozve z obrázku
TN = [(67, 1.5), (69, .5), (67, 1), (64, 3), (67, 1.5), (69, .5), (67, 1), (64, 3), (74, 2), (74, 1), (71, 3), (72, 2), (72, 1), (67, 3),
      (69, 2), (69, 1), (72, 1.5), (71, .5), (69, 1), (67, 1.5), (69, .5), (67, 1), (64, 3), (69, 2), (69, 1), (72, 1.5), (71, .5), (69, 1), (67, 1.5), (69, .5), (67, 1), (64, 3),
      (74, 2), (74, 1), (77, 1.5), (74, .5), (71, 1), (72, 3), (76, 3), (72, 1.5), (67, .5), (64, 1), (67, 1.5), (65, .5), (62, 1), (60, 3)]
TA = [C, C, C, C, G, G, C, C, F_, F_, C, C, F_, F_, C, C, G, G, C, C, C, G, C]
q = .30                                                           # 24 taktů × 3 doby = od 20,5 do 42,1
melodie(20.5, q, TN, .13, 12)
for i, (bas, ak) in enumerate(TA):
    t = 20.5 + i * 3 * q
    for j, n in enumerate((bas, ak[0], ak[1])):
        add(hudba, t + j * q, skrinka(nota(n), 1.6), .050)
    if i % 2 == 0:
        for n in ak[:2]:
            add(hudba, t, housle(nota(n), 6 * q), .022)           # teplé smyčce pod hrací skříňkou
# 42–48,8: otázka; jen řídké tóny
for i, n in enumerate((60, 67, 72, 76, 0, 74, 72, 67, 65, 69, 72, 77, 0, 76, 74, 71)):
    if n:
        add(hudba, 42.3 + i * .40, skrinka(nota(n), 1.8), .075)
for t, ak in ((42.3, C), (45.5, F_), (47.1, G)):
    for n in ak[1][:2]:
        add(hudba, t, housle(nota(n), 1.7), .024)
# 49–54: ponaučení, napětí v krabici, výbuch radosti, závěr
doprovod(49.0, .46, [C, F_], .09, 4)
melodie(49.0, .46, [(72, 2), (76, 2), (77, 2)], .07)
for i in range(6):
    add(hudba, 50.95 + i * .155, pizz(nota(60 + i), .2), .10 + .012 * i)
for n in (48, 60, 64, 67, 72):
    add(hudba, 51.95, pizz(nota(n), .9), .17)
t_ = melodie(52.35, .30, RB2[:10], .115)
doprovod(52.35, .30, [C, C, C, C], .12)
melodie(52.35 + 16 * .30, .30, [(79, 1), (79, 1), (77, 1), (74, 1)], .115), doprovod(52.35 + 16 * .30, .30, [G], .12)
for i in range(20):
    rolnicky(52.35 + i * .30, .034 if i % 2 == 0 else .020)
for i, m in enumerate((36, 48, 60, 64, 67, 72, 76, 79, 84)):     # závěrečný akord
    add(hudba, 58.40 + i * .035, skrinka(nota(m), 1.5) if m > 50 else pizz(nota(m), 1.4), .13)


# ---------------------------------------------------------------------------- efekty
def cinkot(t, gain, fs=(2093, 2637, 3136), krok=.05):
    for i, f in enumerate(fs):
        add(efekty, t + i * krok, skrinka(f, .7), gain)


def papir(t, d, gain, hust=60):
    """Šustění papíru: krátká ostrá lupnutí a tenký šum."""
    add(efekty, t, sum_(d, 2500, 9000) * obal(d, .03, .06) * (.4 + .6 * np.abs(np.sin(cas(d) * 47))), gain * .5)
    for _ in range(int(d * hust)):
        add(efekty, t + rng.uniform(0, d), sum_(.012, 2000, 9000) * np.exp(-cas(.012) * 300), gain * rng.uniform(.4, 1.3))


def hracka(t, gain, druh):
    """Dopad hračky: dřevo, plech, plyš, bubínek nebo gumový míč."""
    x = cas(.16)
    if druh == 0:
        f = rng.uniform(380, 900)
        add(efekty, t, (np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 2.7 * x)) * np.exp(-x * 55), gain)
    elif druh == 1:
        f = rng.uniform(1300, 2400)
        add(efekty, t, (np.sin(2 * np.pi * f * x) + .6 * np.sin(2 * np.pi * f * 1.51 * x)) * np.exp(-x * 34), gain * .55)
    elif druh == 2:
        dopad(t, gain * .8, rng.uniform(100, 140), .12)
    elif druh == 3:
        add(efekty, t, (np.sin(2 * np.pi * 190 * x * (1 - x)) + .4 * sum_(.16, 300, 2500)) * np.exp(-x * 26), gain)
    else:
        lup(t, gain, 240, 420)


add(efekty, 0, sum_(DUR, 60, 420), .008)                        # krb hučí a praská
for _ in range(380):
    add(efekty, rng.uniform(0, DUR - .1), sum_(.02, 1000, 7500) * np.exp(-cas(.02) * 240), .022 * rng.uniform(.3, 1.7))
# 1) seznam sklouzne, spadne, kutálí se; Arnymod za ním
papir(.10, .35, .06), latka(.55, .22, .04), papir(1.9, .2, .04), papir(2.90, .30, .12)
lup(2.96, .16, 700, 180), svist(3.06, .36, .12, 300, 2400), dopad(3.43, .28, 110, .2), papir(3.45, 1.35, .13, 90)
add(efekty, 3.45, sum_(1.4, 90, 420) * obal(1.4, .1, .3) * (.5 + .5 * np.abs(np.sin(cas(1.4) * 30))), .10)
svist(3.36, .40, .12, 400, 3000), dopad(3.80, .18, 130, .15)
for t in np.arange(3.86, 4.42, .075):
    dopad(t, .07, 190, .06)
kocka(4.42, (480, 760, 900, 700), .34, .20), svist(4.40, .36, .10), dopad(4.80, .22, 120, .15), papir(4.78, .12, .18, 120)
# 2) katalog
papir(5.05, .30, .06), papir(6.25, .8, .035), papir(7.30, .45, .10), dopad(7.80, .10, 150, .1)
for i, f in enumerate((1568, 1976, 2349, 2637, 3136, 3520)):      # magické zazáření
    add(efekty, 7.55 + i * .07, skrinka(f, .9), .035 + .006 * i)
dopad(8.0, .42, 62, .5), svist(7.98, .6, .15, 200, 5000), lup(8.0, .20, 200, 900)
for i in range(86):                                             # dopady přesně podle laviny ve scéně: start + let
    t0 = 8.0 + (i * .012 if i < 16 else .22 + 2.12 * ((i - 16) / 70) ** .9)
    hracka(t0 + 1.12 + rng.uniform(-.1, .1), .10 + .05 * rng.random(), i * 7 % 5)
    if i % 5 == 0:
        svist(t0, .4, .05, 500, 3500)
dopad(11.55, .30, 80, .3), svist(11.62, .34, .06, 700, 2500)
x = cas(.22)
add(efekty, 11.98, np.sin(2 * np.pi * np.cumsum(260 + 380 * np.exp(-x * 9) * np.abs(np.sin(x * 40))) / SR) * np.exp(-x * 13), .30)      # boing od čepice
hracka(12.60, .14, 4), lup(12.72, .08, 240, 380)
# 3) velký Jaramod se vynoří, Arnymod a míč
svist(12.84, .34, .18), dopad(12.90, .30, 84, .25)
for i in range(16):
    hracka(12.95 + .035 * i + rng.uniform(0, .05), .085, i % 5)
for i in range(1, 4):
    lup(14.35 + i * np.pi / 4.6, .09, 250, 430)
for t in np.arange(14.55, 15.85, .09):
    dopad(t, .035, 180, .06)
latka(14.05, .22, .04), svist(15.42, .3, .06), latka(15.46, .25, .05), hracka(16.46, .09, 0), hracka(16.54, .09, 1), latka(16.55, .35, .06)
# obrázek: Arnymod za ním skáče
for n in range(4):
    a = 16.86 + n * .82
    svist(a, .5, .045, 400, 2400), dopad(a + .70, .07, 150, .12), lup(a + .20, .045, 260, 460)
cinkot(18.0, .020, (2637,)), svist(19.3, 1.25, .16, 200, 3200)
for i, f in enumerate((1047, 1319, 1568, 2093, 2637, 3136)):
    add(efekty, 19.9 + i * .10, skrinka(f, 1.4), .035)
# 4) vzpomínka: zlaté cinknutí u každého jména, prskavka
for t in (22.83, 23.67, 24.51):
    cinkot(t, .030, (1568, 2093, 2637), .06)
for t in (22.31, 22.79, 27.56, 27.98):
    dopad(t, .06, 120, .12)
latka(26.1, .3, .04), add(efekty, 26.50, sum_(.18, 3000, 11000) * np.exp(-cas(.18) * 18), .12)
d = 2.75
add(efekty, 26.55, sum_(d, 3500, 12000) * obal(d, .1, .5) * (.35 + .65 * rng.random(int(d * SR) // 480 + 1).repeat(480)[:int(d * SR)]), .055)
for _ in range(120):
    add(efekty, 26.6 + rng.uniform(0, 2.6), sum_(.008, 3000, 12000) * np.exp(-cas(.008) * 420), .10 * rng.random())
# 5) vláček klape po koberci, tleskání, siluety se rozplynou
for t in np.arange(29.3, 36.6, .29):
    g = .040 if t < 34.6 else .025
    dopad(t, g, 240, .05), dopad(t + .075, g * .8, 210, .05)
for t in np.arange(30.55, 31.6, .242):
    add(efekty, t, sum_(.05, 700, 3500) * np.exp(-cas(.05) * 90), .05)
for i in range(46):
    add(efekty, 34.2 + 2.3 * (i / 46) ** .8 + rng.uniform(0, .05), skrinka(rng.choice((1568, 1976, 2093, 2637, 3136, 3951)), 1.0), .016)
svist(34.1, 1.8, .06, 900, 5000)
# 6) světlo ze dveří, Arnymod s míčem
svist(38.40, .8, .06, 200, 1600), vrz(38.9, .30, .03, 260, 320)
for t in np.arange(39.4, 40.75, .10):
    dopad(t, .05, 185, .06)
for t in (39.6, 40.05, 40.5):
    lup(t, .07, 250, 430)
kocka(41.05, (420, 600, 680, 520), .42, .10)
# 7) otázka: Arnymod po opěradle, lístek
for i in range(1, 4):
    lup(42.95 + i * np.pi / 4.6, .05, 250, 430)
for t in np.arange(43.15, 44.45, .09):
    dopad(t, .022, 180, .06)
latka(42.05, .25, .04), latka(43.2, .25, .04), latka(45.6, .25, .04), papir(45.80, .45, .09), cinkot(46.30, .045, (2093, 2637, 3136), .07)
# 8) krabice se vrtí a vybuchne
for t in (49.75, 50.05, 50.95, 51.35, 51.55, 51.72):
    dopad(t, .11, 150, .10), latka(t, .10, .06, 1200, 6000), vrz(t + .02, .08, .04, 300, 260)
dopad(51.92, .42, 70, .4), lup(51.92, .28, 260, 1200), svist(51.94, .6, .16, 300, 3600), cinkot(51.98, .06, (2093, 2637, 3136, 3951), .04)
kocka(52.04, (460, 720, 860, 620), .52, .26), dopad(52.64, .16, 170, .12), dopad(52.76, .07, 190, .1)
svist(53.52, .48, .09), dopad(54.05, .14, 120, .15), latka(54.6, .5, .06)
d = 4.6
x = cas(d)
add(efekty, 55.2, sum(np.sin(2 * np.pi * f * x) for f in (52, 104, 156)) * (.5 + .5 * np.sin(2 * np.pi * 24 * x)) * (.55 + .45 * np.sin(2 * np.pi * .42 * x)) * obal(d, .5, .4), .035)      # předení

efekty[:] = np.tanh(efekty / .2) * .2                           # měkký strop: žádný efekt nepřebije hlas
hudba *= 1.5                                                    # mimo řeč hlasitěji, pod hlasem ji ztis stáhne na původní úroveň
if __name__ == "__main__":
    # 11 bloom: jen nejjasnější místa se rozostří a přičtou k obrazu
    zar = "split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=sigma=26,eq=saturation=1.3[c];[a][c]blend=all_mode=screen:all_opacity=0.42,format=gbrp"
    sloz(D, os.path.join(HERE, "prani_hlas"), ZAC, sys.argv[2] if len(sys.argv) > 2 else "seznam_prani_FINAL.mp4", ef=2.0, ztis=.80, filtr=zar, crf=20)
    if len(sys.argv) < 2:                                       # verze pro Shorts: náhled jako první snímek, celkem 60,01 s
        obrazek_na_zacatek(os.path.join(D, "seznam_prani_FINAL.mp4"), os.path.join(HERE, "seznam_prani_NAHLED.jpg"), os.path.join(D, "seznam_prani_FINAL_s_nahledem.mp4"), 60.01)
