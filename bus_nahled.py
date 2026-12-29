"""Náhledový obrázek filmu „Ujíždí mi autobus!“: blender -b --factory-startup -P bus_nahled.py -- [procenta] [vzorky]; pak python3 bus_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/bus_out/nahled_foto.png", HERE + "/bus_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import bus_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__") and k not in ("FOTO", "VEN")})
    t = Z["c4"][0] + 1.25
    KX, KY = -4.30, 11.45                                      # Kuba těsně u kamery, za ním autobus ujíždí do svítání
    uklid(kolem=(-2, 4, 0))
    M_ = BUS.poza(XS + .30, -.9, 2.2, 3.2, t=t, klop=-1.2, naklon=.6)
    hraj(P, ridi(t, 0), M_), vzadu(t, M_)
    hraj(K, stuj(K, KX, KY, 176, .13, bend=-2, hlava=(-5, -3), tilt=-7, ramena=16, L=(.128, -.185, .900), R=(-.128, -.185, .900), Ld=(.04, .10, 1), Rd=(-.04, .10, 1), Lp=(-1, .35, 0), Rp=(1, .35, 0), Lpole=(.9, .1, -.35), Rpole=(-.9, .1, -.35),
                 pest=(8, 8)), **{**tvar(t, None, -.5, **STRACH), "Udiv": 2.7, "Mrk": -.25})
    batoh_na_zada()
    skate(T(-3.78, 10.86, .13) @ R4(200), 0)
    arny(t, (-3.78, 10.86, .22), 206, krk=(-14, 6, 0), hl=(0, 4, 0), Zornice=.6, Privrene=.42, Mrk=0.)
    bpy.data.objects["Znacky"].hide_render = True              # značka přechodu by se prala s nadpisem
    for v in bpy.data.objects["Zahrady"].data.vertices:       # drát nad chodníkem by Kubovi vedl z hlavy
        if abs(v.co.x + 4) < .5 and v.co.z > 4.7:
            v.co.z = -60
    kamera((-4.25, 12.80, 1.10), (-3.70, 5.0, 1.155), 53, -2.5, 0, 0)
    vypln((-3.5, 12.9, 1.9), (KX, KY, 1.0), 46)
    konec_snimku(t, bez=mimo_vuz(M_))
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
        text(FOTO, VEN, (("UJÍŽDÍ MI", 84, "#FFFFFF"), ("AUTOBUS!", 300, "#FFD23F")))
