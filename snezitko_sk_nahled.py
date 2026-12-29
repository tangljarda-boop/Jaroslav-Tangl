"""Náhledový obrázek skotského Silvestra: DIL=sk blender -b --factory-startup -P snezitko_sk_nahled.py -- [procenta] [vzorky] [kam]; pak python3 snezitko_sk_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/skotsko_out/nahled_foto.png", HERE + "/skotsko_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz, kam):
    """Pohled zevnitř chaloupky: Marmodl drží Kubu dlaní na čele, táta čeká s dary a Arny už dávno sedí uvnitř."""
    import snezitko_sk_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__") and k not in ("FOTO", "VEN")})
    t = 31.4
    C, fov = V((XD + .02, -4.62, 1.06)), 58
    P = (tuple(C), (XD, -7.4, 1.16), fov)
    vpr = (V(P[1]) - C).normalized()
    pravo = vpr.cross(V((0, 0, 1))).normalized()
    nad, f = pravo.cross(vpr), 960 / math.tan(math.radians(fov / 2))
    na = lambda px, py, d: C + (vpr + pravo * ((px - 540) / f) + nad * ((960 - py) / f)) * d      # bod v hloubce d pod obrazovým bodem (1080 × 1920)
    chalupa_(t, P, 1., True)
    o = na(455, 965, 1.30)                                     # Kuba s přilbou, dlaň mu mačká tvář
    kx, ky, kz = o.x, o.y, o.z - 1.03
    hraj(K, {**stuj(K, kx, ky, 180, kz, L=(.36, -.22, .98), R=(-.34, -.24, .84), Ld=(.6, -.3, .7), Rd=(-.6, -.3, .7), Lp=(0, -1, 0), Rp=(0, -1, 0), pest=(4, 4), hlava=(0, 2), tilt=-13), **{**tvar(t, None, -.5, 1.2, OboNahoru=1.5, Udiv=.7), "Mrk": -.2}})
    dej("prilba_k", na_kost(K, "head", (0, -.012, 1.120)) @ R4(-10, "X") @ Z4(.92))
    X, Y = kx + .60, ky - .02
    zahraj(M, lambda t: {**stuj(M, X, Y, -90, kz + .02, R=tb(X, Y, -90, kz + .02)(kx + .150, ky + .185, kz + .905), Rd=(0, -.25, 1), Rp=(.85, -.5, 0), Rpole=(-.6, .4, -.6), L=(.30, .25, .80), pest=(10, 0)), **tvar(t, None, .1)}, t)
    o = na(835, 600, 2.55)                                     # táta s dary
    T_ = o
    hraj(J, {**stuj(J, o.x, o.y, 176, .0, L=(.16, -.36, 1.08), R=(-.16, -.36, 1.08), Ld=(-.45, -.85, 0), Rd=(.45, -.85, 0), Lp=(0, 0, 1), Rp=(0, 0, 1), pest=(10, 10), hlava=(8, 2)), **{**tvar(t, None, .9, OboNahoru=1.1, Udiv=.5), "Mrk": -.1}})
    dej("bun", T(o.x, o.y + .36, 1.10) @ R4(180)), dej("whisky", T(o.x - .02, o.y + .36, 1.24))
    o = na(800, 1465, .98)                                     # Arny už sedí uvnitř a má korunu
    arny(t, (o.x, o.y, o.z - .40), 180, hl=(6, -4, 4), Privrene=.52, Zornice=.6, Usmev=.9), kroj_a(True)
    palba(t, [(t - .30, (XD + 1.2, -12.5, 5.0), 2.2, "#FFC43B"), (t - .22, (XD - 1.5, -13., 4.6), 1.9, "#FF5470"), (t - .36, (XD - .2, -14., 6.4), 2.4, "#5CC8FF")], (XD, -9.5, 4.), 160, (XD, -6.2, 1.))
    zare_ohne(t, (T_.x + .5, T_.y + 1.3, 2.05), (T_.x, T_.y, 1.5), 75, "#FFD2A0")
    kamera(*P), svetla(3.0, 2.0)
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
        text(FOTO, VEN, (("BLONĎÁK NESMÍ", 84, "#FFFFFF"), ("VEJÍT PRVNÍ?!", 270, "#FFD23F")))
