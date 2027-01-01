"""Zvuk, titulky a složení výzvy na Instagram: DELKA=15 python3 vyzva_zvuk.py složka_se_snimky/ výstup.mp4
Hudba i efekty jsou spočítané; Arnyho motiv je Habanera z Carmen (Bizet 1875, volné dílo). Časy drží vyzva_cas.py.
"""
import json
import os
import subprocess
import sys

os.environ["DELKA"] = "15"
from vyzva_cas import E, HLASY, S, SLOVA, STRIHY, T_BUB, T_DOLU, T_KAPR, T_MOL, T_NOS, TUKY, VETY, ZABERY, ZAC, KONEC, slovo          # noqa: E402
from zvuk_jadro import (SR, add, akord, boing, buben, cas, chor, cinkot, cvak, dopad, drnk, efektivni, efekty, hrej, hudba, latka, lup, nahani, nota, np, obal, pizz, pod, raketka, skrinka, sloz,          # noqa: E402
                        struna, sum_, sust, svist, vrz)

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "vyzva_out/film")
B, C, D_, E_, F = (x for _, x in STRIHY[1:])


def kridla(t0, t1, g0, g1):
    """Třepotání mola: šum sekaný křídly, sílí, jak se blíží k objektivu."""
    d = t1 - t0
    x = cas(d)
    add(efekty, t0, sum_(d, 300, 3600) * np.clip(np.sin(2 * np.pi * 23 * x), 0, 1) ** 2 * np.linspace(g0, g1, len(x)) * obal(d, .04, .03), 1.)


def zvuky():
    # A: ticho v prázdné krabici
    for i, n in enumerate((52, 53)):
        add(hudba, .06 + .22 * i, pizz(nota(n), .6), .20)
    vrz(.04, .30, .045, 260, 340), lup(.44, .12, 700, 380), latka(.10, .26, .05)
    # B: otočit, zatřást, nic – jen mol
    svist(B + .06, .32, .12, 250, 1900), latka(B + .02, .40, .11), dopad(B + .44, .20, 105, .16)
    for i in range(11):                                        # prázdná krabice drncá
        t = 1.74 + i / 10.4
        dopad(t, .17 - .006 * i, 150 + 18 * (i % 2), .07), latka(t, .06, .07)
    for i, n in enumerate((60, 59, 58, 57)):                   # klesající hudební povzdech
        add(hudba, 1.70 + .30 * i, pizz(nota(n), .5), .15), add(hudba, 1.70 + .30 * i, pizz(nota(n - 12), .5), .13)
    lup(T_MOL, .17, 420, 1300), kridla(T_MOL, C + .04, .05, .20)
    # C + D: veselé ukulele, dokud Jarda nedomluví
    UKU = [(60, 64, 67, 72), (55, 59, 62, 67), (57, 60, 64, 69), (53, 57, 60, 65)]
    svist(C - .14, .30, .17, 300, 3400), svist(D_ - .14, .30, .17, 300, 3400)
    drnk(C, T_KAPR - .05, .169, UKU, .070)
    for i in range(int((T_KAPR - C) / .338)):
        t = C + .338 * i
        (buben if i % 2 == 0 else sust)(t, .20 if i % 2 == 0 else .05), sust(t + .169, .022)
    for i in range(3):
        lup(T_DOLU + .05 + .21 * i, .10, 900 - 120 * i, 480)
    for i, n in enumerate((60, 64, 67, 72, 76, 79, 84)):       # bubliny vyskakují po tónech
        lup(T_BUB + .055 * i, .16, 420 + 90 * i, 900 + 160 * i), add(efekty, T_BUB + .055 * i, skrinka(nota(n), .7), .055)
    cinkot(T_BUB + .40, .030)
    a, b = slovo(3, 2), T_KAPR - .25                           # lajky naskakují čím dál rychleji
    for i in range(22):
        u = (i / 21) ** .62
        cvak(a + (b - a) * u, .045, 1300 + 70 * i)
    nahani(b - .30, .50, .05, 300, 1500)
    lup(T_KAPR, .24, 300, 1500), raketka(T_KAPR + .03, .16, .5), svist(T_KAPR + .05, 1.15, .20, 300, 2600), chor(T_KAPR, 1.0, .030, (60, 64, 67, 72, 76, 79)), cinkot(T_KAPR, .045)
    for i, n in enumerate((72, 76, 79, 84, 88, 84)):
        add(hudba, T_KAPR + .14 * i, struna(nota(n), .5), .11)
    svist(E_ - .24, .34, .24, 400, 4200)
    # E: Arny a jeho lajky (Habanera potichu v base)
    for i, t in enumerate(TUKY):
        lup(t, .15, 520 + 45 * i, 1150 + 60 * i), add(efekty, t, skrinka(nota(72 + (0, 2, 4, 5, 7, 9, 11, 12, 14, 16)[i]), .5), .045)
    for i, (n, d) in enumerate(((38, .36), (45, .12), (41, .24), (45, .24)) * 3):
        t = E_ + .10 + .96 * (i // 4) + (0, .36, .48, .72)[i % 4]
        if t < F - .1:
            add(hudba, t, pizz(nota(n), .5), .22)
    hrej(E_ + .10, .24, [(74, 1), (73, 1), (72, .66), (72, .66), (72, .66), (71, 1), (70, 1), (69, .66), (69, .66), (69, .66)], .10, lambda f, d: pizz(f, .4), F - .05)
    # F: pozvánka a mol na čumáku
    svist(F - .06, .24, .10, 300, 2600), akord(F, (60, 64, 67, 72), .075, 1.3), buben(F, .24), chor(F, 1.8, .028, (60, 64, 67, 72, 76, 79))
    for i in range(12):
        cvak(13.30 + .062 * i, .075, 1500 + 90 * (i % 3))
    svist(F + .25, 1.0, .10, 350, 2200), kridla(F + .1, T_NOS, .05, .11)
    for i, (n, u) in enumerate(((67, 0), (72, .17), (76, .34), (79, .51), (84, .68))):
        add(hudba, 13.24 + u, struna(nota(n), .6), .12), add(hudba, 13.24 + u, struna(nota(pod(n)), .6), .06)
    boing(T_NOS, .14, 190), lup(T_NOS + .30, .07, 700, 420)
    akord(14.52, (60, 64, 67, 76), .085, .46), add(hudba, 14.52, pizz(nota(36), .46), .26)


VYSKY = dict(a=1300, b=1390, c=1330, d=1390, e=1300, f=1330)     # nad popiskem Instagramu a mimo obličeje i texty v bublinách
BARVY = dict(K="FFE08A", M="FFFFFF", J="9BE88F", A="45C3FF")     # BGR: každý mluví svou barvou
FILTR = ("split[a][b];[b]scale=270:480:flags=area,curves=all='0/0 0.74/0 1/1',gblur=sigma=6.5,eq=saturation=1.3,scale=1080:1920:flags=bicubic,format=gbrp[c];[a]format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity=0.50,"
         "curves=all='0/0 0.2/0.168 0.5/0.495 0.8/0.82 1/1',eq=saturation=1.08,format=gbrp,vignette=angle=0.30")


def hlasy():
    """Srovná věty na stejnou hlasitost a přidá titulkům místo a barvu mluvčího."""
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    slova, zisky = [], {}
    for i, (v, z) in enumerate(zip(SLOVA, ZAC)):
        zdroj, cil = os.path.join(HLASY, f"L{i:02d}.mp3"), os.path.join(ven, f"L{i:02d}.mp3")
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", zdroj, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        assert np.abs(a).max() > .05, f"věta {i} je tichá"
        zisky[i] = float(np.clip(.12 / efektivni(a), .5, 6))
        if os.path.lexists(cil):
            os.remove(cil)
        os.symlink(zdroj, cil)
        slova.append([[a_, b_, f"{{\\pos(540,{next(VYSKY[n] for n, od, do in ZABERY if od <= z + a_ < do)})\\c&H{BARVY[VETY[i][0]]}&}}{s}"] for a_, b_, s in v["slova"]])
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


# závěrečná výzva jako pevný nápis
cs = lambda t: f"0:00:{t:05.2f}"
NAVIC = "".join(f"Dialogue: 1,{cs(a)},{cs(KONEC)},S,{{\\pos(540,{y})\\fs{v}\\c&H{c}&\\fscx60\\fscy60\\t(0,110,\\fscx108\\fscy108)\\t(110,190,\\fscx100\\fscy100)}}{s}\n"
                for a, y, v, c, s in ((13.22, 1330, 112, "FFFFFF", "NAPIŠ NÁM HO"), (13.50, 1450, 112, "3FD2FF", "DO KOMENTÁŘŮ!")))

if __name__ == "__main__":
    zvuky()
    efekty[:] = np.tanh(efekty / .22) * .22
    HL, ZI = hlasy()
    sloz(D, HL, ZAC, sys.argv[2] if len(sys.argv) > 2 else "vyzva_FINAL.mp4", ef=1.25, ztis=.72, zisky=ZI, filtr=FILTR, navic=NAVIC, crf=18)
