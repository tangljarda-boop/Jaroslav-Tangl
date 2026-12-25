"""Náhledový obrázek k videu „Guláš od Ježíška“: blender -b --factory-startup -P gulas_nahled.py -- [procenta] [vzorky]; pak python3 gulas_nahled.py dopíše text."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/gulas_out/nahled_foto.png", HERE + "/gulas_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    from gulas_scena import (A, CIB, J, K, KOB, M, O, POT, R4, T, V, XO, bpy, cici, dej_jiskry, franta, hraj, jeviste, jiskry, kamera, klek, kocour, krabice, miska, na_tvar, odklid, okoli, prilby, prostor, r, sc, ukaz, za_gaucem, zlata, zona, zv)
    t = 41.0
    okoli(t)
    jeviste((K, J, A), (), False)
    odklid("K_stolicka")
    zona("O", KLIC=120, STROM=40)
    kamera((-.33, -2.70, .98), (-.33, -.9, .94), 46)
    b, n = prostor(XO, -.92, 0)
    fx = V((XO + .205, -1.10, .80))                             # Franta tvář na tvář s klukem
    d = klek(XO, -.92, 0, hip=(XO, -.92, .43), bend=2, hlava=(2, -6), tilt=-10)
    d["R"], d["Rd"], d["Rp"], d["Rpole"] = tuple(fx + V((-.05, -.10, -.035))), (.9, -.35, .10), (.2, .9, 0), n(-.9, -.2, -.5)
    d["L"], d["Ld"], d["Lp"], d["Lpole"] = tuple(fx + V((.115, .02, .05))), (-.35, -.6, .7), (-1, .1, 0), n(.9, .2, -.6)
    d.update(pest=(26, 26), Usmev=1., Udiv=.55, OboNahoru=1., Mrk=0.)
    hraj(K, lambda _: d, t)
    O["O_stolek"].matrix_world = T(XO, -1.42, .02)              # krabička na stolku, ať je v záběru
    X = T(XO - .02, -1.42, .40) @ R4(-7)
    hromada = (*POT, *CIB)
    for i, (o, p) in enumerate(zip(hromada, ((-.155, .03, .225), (-.055, .06, .250), (.045, .03, .235), (.140, .07, .245), (-.105, -.07, .220), (.000, -.08, .225), (.100, -.06, .230), (.175, -.03, .225)))):
        o.matrix_world = X @ T(*p) @ R4(50 * i, 25 * (i % 3) if i < 6 else 0)
    rek = krabice(X, viko=False) + [*hromada] + franta(T(*fx) @ R4(-6, 0, 8) @ zv(1.75), 1.25, 1.25, 1., (-.1, .0), .55, zidle=False)
    hraj(J, lambda _: za_gaucem(J, -.98, t, .42, look=(XO, -1, .8), Udiv=.8, OboNahoru=1., Usmev=-.4), t)
    hraj(M, lambda _: za_gaucem(M, .3, t, .4), t)               # máma není v záběru, prilby() ji ale potřebují mít v póze
    rek += prilby(t)[:1] + dej_jiskry(jiskry(t, t - .32, tuple(X.translation + V((0, 0, .3))), 60, 1.0, .9, .007))
    rek += miska((-.01, -.62, KOB), 20)
    kocour(lambda t: cici((-.01, -.62, KOB + .13), 8, t, krk=(0, 4, 0), Zornice=1.), t)
    ukaz(rek)
    zlata(tuple(X.translation + V((0, -.02, .34))), 5)
    na_tvar((-.9, -2.5, 1.35), (XO, -.95, .95), 11)
    r.resolution_percentage, sc.cycles.samples = proc, vz
    r.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 48)
    else:
        from salat_nahled import text
        text(FOTO, VEN, (("K VÁNOCŮM", 90, "#FFFFFF"), ("BRAMBORY?!", 262, "#FFD23F")))
