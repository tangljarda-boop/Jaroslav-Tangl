"""Náhledový obrázek filmu „Bokem na Ještěd“: blender -b --factory-startup -P drift_nahled.py -- [procenta] [vzorky]; pak python3 drift_nahled.py [film.mp4 výstup.mp4] dopíše nadpis a vloží náhled jako první snímek filmu."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/drift_out/nahled_foto.png", HERE + "/drift_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import drift_scena as R
    globals().update({k: v for k, v in vars(R).items() if k not in globals()})
    nastav(54.0)
    for q in (J, M, K, P):
        ukaz(q, False) if "ukaz" in globals() else [setattr(o, "hide_render", True) for o in (*LIDE[q], *[o for o, _ in PRIL[q]])]
    for n, d in STIT.values():
        n.hide_render = d.hide_render = True
    for z, x, y, yw, be in (("M", -1.55, 2.6, 34, 34), ("E", 1.75, 5.6, -36, -34)):          # obě auta bokem proti kameře
        a = AUTA[z]
        f = lambda t, x=x, y=y, yw=yw, be=be: {**stoji(400), "x": CX + x + .9 * (54 - t) * be / 12, "y": CY + y + 7 * (54 - t), "z": VYSKA + .04, "yaw": yw, "smer": yw - be, "uhel": be, "klop": 0., "pricny": 0., "rizeni": -be * .9, "naklon": be / 9, "v": 9., "s": 7 * t, "sprej": 1., "prokluz": 2.}
        a.poza(f(54.), neon=3., sviti=.35, kuzel=True, kabina=20), a.sneh(f, 54., 1.5, .9), posadka(z, 54.)
        a.ustup(1.2, 2.6)
    a = AUTA["T"]
    a.poza({**stoji(400), "x": CX + .1, "y": CY + 11.5, "z": VYSKA + 2.3, "yaw": 8, "smer": 8, "klop": -9., "pricny": 4.}, sviti=.5), posadka("T", 54.)
    hraj(A, dict(kde=(CX + .05, CY - 1.15, VYSKA + .03), yaw=0, akce=("Sed", 60), hl=(0, -6, 0)), **tvar(57.5, "A"))
    kam_((CX + .02, CY - 2.75, VYSKA + .46), (CX + .05, CY + 2, VYSKA + 1.72), 58)
    vypln((CX - 1.5, CY - 3.2, VYSKA + 1.5), (CX, CY - 1.1, VYSKA + .5), 60, "#FFE2C0", 1.2)
    lampa("Na_taxi", "AREA", (CX - 3.2, CY + 5.2, VYSKA + 1.4), (CX, CY + 10.5, VYSKA + 3.2), 900, "#FFE8C8", size=2.5)
    lampa("Na_auta", "AREA", (CX + 2.6, CY - .6, VYSKA + 2.8), (CX + 1.2, CY + 5, VYSKA + .7), 330, "#DCE6FF", size=1.6)
    print("DYM", [len(AUTA[z].mrak[0]) for z in "EMT"])
    sc.render.resolution_percentage, sc.cycles.samples = proc, vz
    sc.render.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "0", "1"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 48)
    else:
        from salat_nahled import text
        text(FOTO, VEN, (("BOKEM", 70, "#FFFFFF"), ("NA JEŠTĚD", 300, "#FFD23F")))
        if len(sys.argv) > 2:
            from zvuk_jadro import obrazek_na_zacatek
            obrazek_na_zacatek(sys.argv[1], VEN, sys.argv[2], 67.03, 20)
