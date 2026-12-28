"""Náhledový obrázek filmu „Výchova kočky“: blender -b --factory-startup -P kocka_nahled.py -- [procenta] [vzorky]; pak python3 kocka_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/kocka_out/nahled_foto.png", HERE + "/kocka_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import kocka_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__")})
    t = .9
    nalada(0)
    scena((M, A), ("kniha_k", "sklenice0"), ("lampy", "zidle0", "zidle1", "zidle2"))
    X, Y = XS + .13, YS - .16                                  # Arny na stole, za ním pyšná Marmodl s knihou

    def p(t):
        return stuj(M, XS - .16, .30, 4, bend=-2, hlava=(4, -5), tilt=7, R=(-.20, -.25, 1.18), Rd=(.55, -.12, .45), Rp=(0, -.55, .85), Rpole=(-.8, .2, -.7), L=(.24, -.30, 1.12), Ld=(.30, -.80, .10), Lp=(-.2, 0, -1),
                    Lpole=(.8, .3, -.6), pest=(70, 14))
    vlasy(lambda t: {**p(t), "Usmev": 1., "Udiv": .45, "OboNahoru": .9, "Mrk": 0.}, t)
    kniha_m()
    arny(t, (X, Y, ZS), 2, tlapky={"P.R": (-.195, -.215, .135, -20)}, krk=(-5, -3, 0), hl=(-7, -2, -7), Privrene=.52, Usmev=1.2, Zornice=.35, Mrk=0., usi=10)
    # růžky a svatozář pověšená na jednom z nich
    cervena, zlata = ma("RuzekN", "#E0261C", .35), ma("ZarN", "#FFB21E", .30, em=.75)
    for s in (1, -1):
        g = Obj(f"ruzek{s}")
        B = [(s * .040, 0, 0), (s * .052, 0, .040), (s * .080, 0, .078), (s * .092, 0, .118)]
        for q0, q1, r0, r1 in zip(B, B[1:], (.021, .018, .011), (.018, .011, .001)):
            g.cyl(q0, q1, r0, r1, cervena, 10)
        na_hlavu(vec(f"ruzek{s}", g), (0, -.110, .500))
    g = trubka("svatozarN", [(.090 * math.cos(i * math.pi / 18), .090 * math.sin(i * math.pi / 18), 0) for i in range(36)], .011, zlata, True, hran=2)
    na_hlavu(g, (.128, -.110, .575), R4(0, 0, 52).to_4x4())
    VECI["sklenice0"].matrix_world = T(X - .272, YS - .325, ZS + .022) @ R4(0, 14, -27)
    kamera((XS + .02, -1.98, 1.06), (XS + .02, .30, 1.44), 46.5, roll=-2)
    svetla(1.5, 1.4)
    sc.render.resolution_percentage, sc.cycles.samples = proc, vz
    sc.render.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 24)
    else:
        from salat_nahled import text
        text(FOTO, VEN, (("VYCHOVANÁ", 84, "#FFFFFF"), ("KOČKA?!", 306, "#FFD23F")))
