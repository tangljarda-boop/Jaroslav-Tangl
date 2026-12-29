"""Náhledový obrázek japonského Silvestra: DIL=jp blender -b --factory-startup -P snezitko_jp_nahled.py -- [procenta] [vzorky] [kam]; pak python3 snezitko_jp_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/japonsko_out/nahled_foto.png", HERE + "/japonsko_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz, kam):
    import snezitko_jp_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__") and k not in ("FOTO", "VEN")})
    t = 40.95
    C, fov = V((-4.36, -4.70, 1.22)), 60
    P = (tuple(C), (-5.22, 3.4, 1.86), fov)
    vpr = (V(P[1]) - C).normalized()
    pravo = vpr.cross(V((0, 0, 1))).normalized()
    nad, f = pravo.cross(vpr), 960 / math.tan(math.radians(fov / 2))
    na = lambda px, py, d: C + (vpr + pravo * ((px - 540) / f) + nad * ((960 - py) / f)) * d      # bod v hloubce d pod obrazovým bodem (1080 × 1920)
    jp(t, (), P[0], mista=[(-6.9, 1.5), (-1.6, .4), (-7.3, -.4)], poza=1)
    vlna(t, t - .22, "vlna_z", 9., 1.6, 1.)
    # táta v panice, na rameni se mu tulí lenost; Kuba pod zvonem vytřeštěně kouká na diváka
    o = na(300, 800, 1.95)
    zahraj(J, lambda t: {**stuj(J, o.x, o.y, 2, o.z - 1.64, bend=4, hlava=(-14, 0), tilt=8, L=(.40, -.20, 1.34), R=(-.40, -.20, 1.34), Ld=(.35, -.3, .9), Rd=(-.35, -.3, .9), Lp=(0, -1, .2), Rp=(0, -1, .2), pest=(4, 4)), **{**tvar(t, None, -.1, Udiv=1.7, OboNahoru=1.1), "Mrk": -.2}}, t)
    zlo("lenoch0", na_kost(J, "chest", (.215, .02, 1.44)).to_translation(), -14, t, 0, naklon=-14, vel=.95)
    o = na(735, 1290, 1.50)
    zahraj(K, lambda t: {**stuj(K, o.x, o.y, 2, o.z - 1.03, L=(.19, -.20, .86), R=(-.19, -.20, .86), Ld=(-.3, -.2, 1), Rd=(.3, -.2, 1), Lp=(-1, 0, .1), Rp=(1, 0, .1), pest=(4, 4), hlava=(4, -4), tilt=-6), **{**tvar(t, None, .3, Udiv=1.6, OboNahoru=1.2), "Mrk": -.2}}, t)
    for jm, px, py, d, yaw, v, n in (("mlsoun0", 190, 1560, 1.35, 20, .80, 10), ("certik0", 105, 710, 2.1, 22, .70, 14), ("ryba0", 960, 730, 2.3, -14, .62, -14), ("mobil0", 975, 1040, 1.9, -22, .62, -12), ("bramburek0", 470, 1690, 1.30, 4, .55, -6)):
        X = na(px, py, d)
        zlo(jm, X, yaw, t, 0, vel=v, naklon=n)
    kamera(*P), svetla(5.6, 2.6)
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
        text(FOTO, VEN, (("108 ZLOZVYKŮ!", 84, "#FFFFFF"), ("KOLIK MÁTE VY?", 270, "#FFD23F")))
