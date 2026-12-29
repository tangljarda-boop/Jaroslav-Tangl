"""Náhledový obrázek filmu „Taxi a kapr“: blender -b --factory-startup -P taxi_nahled.py -- [procenta] [vzorky]; pak python3 taxi_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/taxi_out/nahled_foto.png", HERE + "/taxi_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import taxi_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__") and k != "FOTO"})      # FOTO filmu je rodinná fotka
    t = 54.
    for o in (J.body, J.face, D.body, D.face, K.o, K.cepice, TASKA, UCHA, POT, STOVKA, *STOVKA.children, FOTKA, f_):
        o.hide_render = True
    J_ukaz(0)
    cesta(66)
    M = auto(0, 0, 0, 66, t=t)
    print("DILY", [(o.name, [round(c, 2) for c in o.location]) for o in AUTO.children_recursive if o.type == "MESH"])
    d = za_volantem(t, hlava=(-34, 6), twist=-10, tilt=4)
    rekni(D, M, d, prekvapeni=1., radost=0, zavrene_oci=0)
    x, y = SED_J
    rekni(J, M, sedi(-.80, -.02, pitch=4, bend=24, hlava=(-4, -10), tilt=8, L=(-.20, .16, 1.13), R=(-.18, -.16, 1.13), Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(30, 30)), Mrk=.30, Usmev=1., OboNahoru=.7)
    B = taska(M @ T(.42, -.36, .74) @ Rz(90).to_4x4() @ Matrix.Scale(1.25, 4), .28)
    K.poza(B, hlava=(4, 6, -6), ohyb=4, faze=1., pusa=.85, look=(0, 0), vicko=0, oci=1.22, mav=.6, vys=.05)
    ZRCATKO.hide_render = VUNE.hide_render = True
    uvnitr(66, 9)
    vypln((1.1, -.05, 1.62), (-.10, 0, 1.05), 30, "#FFE6CC", .5)
    kamera((2.02, .02, 1.50), (-.1, .02, 1.36), 52)
    PARA.set([], [])
    snezi(VLOCKY, t, -ULICE.location.x, kam.location, (AUTO.matrix_world @ R.KAROS).inverted())
    sc.render.resolution_percentage, sc.cycles.samples = proc, vz
    sc.render.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 48)
    else:
        from salat_nahled import text
        text(FOTO, VEN, (("KAPR JEDE", 84, "#FFFFFF"), ("TAXÍKEM?!", 282, "#FFD23F")))
