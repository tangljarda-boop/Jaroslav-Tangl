"""Náhledový obrázek španělského Silvestra: DIL=es blender -b --factory-startup -P snezitko_es_nahled.py -- [procenta] [vzorky] [kam]; pak python3 snezitko_es_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/spanelsko_out/nahled_foto.png", HERE + "/spanelsko_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz, kam):
    import snezitko_es_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__") and k not in ("FOTO", "VEN")})
    t = 34.3
    P = ((.0, .74, 1.52), (.0, -3.0, 2.10), 57)
    mesto(t, (), P[0], zpet=True, na=(0, -1.4), poza=0)
    # Kuba vpředu: nafouklé tváře, vytřeštěné oči, další kuličku drží u pusy
    zahraj(K, lambda t: {**stuj(K, -.255, -.88, 172, .37, L=(.155, -.19, .845), Ld=(-.25, .1, 1), Lp=(-1, .2, 0), Lpole=(.9, 0, -.5), R=(-.155, -.19, .845), Rd=(.25, .1, 1), Rp=(1, .2, 0), Rpole=(-.9, 0, -.5), pest=(6, 6), hlava=(6, -6), tilt=5),
                         **{**tvar(t, None, .1, tvare=2.3, OboNahoru=1., Udiv=.5), "Mrk": -.2, "PohledL": .5}}, t)
    # táta vedle něj si sype do pusy celý hrozen
    X, Y = .335, -1.40
    zj = {**stuj(J, X, Y, 190, bend=4, hlava=(-10, -10)), **{**tvar(t, None, .5, Udiv=1.9, OboNahoru=1., tvare=.6), "Mrk": -.2}}
    hraj(J, zj)
    u = usta_bod(J)
    G_ = V((u.x + .10, u.y + .10, u.z + .16))
    zj.update(R=tuple(G_ + V((.05, -.01, .075))), Rd=(-.5, .2, -.85), Rpole=(.9, .1, -.5), pest=(20, 52))
    hraj(J, zj)
    dej("trs", T(*prsty(J, "R", .035)) @ Z4(1.5))
    zahraj(M, lambda t: {**stuj(M, .02, -2.45, 180, -.10, hlava=(0, -4), L=(.125, -.15, 1.435), Ld=(-.2, .1, .95), Lpole=(.9, 0, -.5), R=(-.125, -.15, 1.435), Rd=(.2, .1, .95), Rpole=(-.9, 0, -.5), pest=(8, 8)), **{**tvar(t, None, -.2, Udiv=1.9, OboNahoru=1.), "Mrk": -.2}}, t)
    for i, (x, y, z_) in enumerate(((.03, -.55, 1.76), (-.02, -.75, 1.95), (-.09, -1.0, 1.83), (.47, -.8, 1.99), (.07, -.35, 1.30), (-.47, -.8, 1.80))):
        kul(1 + i, V((x, y, z_)), 2.0, 47 * i)
    obri(t, (.4, -47., -30.), 181, 112, hl=(0, 12, 4), Zornice=.62, Usmev=.9, Privrene=.12)
    kamera(*P), svetla(3.0, 1.8)
    sc.render.resolution_percentage, sc.cycles.samples = proc, vz
    sc.render.filepath = kam
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 24, a[2] if len(a) > 2 else FOTO)
    else:
        from salat_nahled import text
        text(FOTO, VEN, (("12 KULIČEK", 84, "#FFFFFF"), ("ZA 36 VTEŘIN?", 290, "#FFD23F")))
