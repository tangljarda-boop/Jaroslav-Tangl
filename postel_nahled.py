"""Náhledový obrázek filmu „Převlíkám postel“: blender -b --factory-startup -P postel_nahled.py -- [procenta] [vzorky]; pak python3 postel_nahled.py dopíše nadpis."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/postel_out/nahled_foto.png", HERE + "/postel_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import postel_scena as R
    globals().update({k: v for k, v in vars(R).items() if not k.startswith("__")})
    svetlo("noc")
    for o in (STARE, NOVE, DEKA):
        o.set(None)
    for o in (POLSTAR, POVLAK, *STATICKE):
        o.hide_render = True
    # Jarpos se zapřel nohou o postel a tahá vší silou
    s = 1.
    ruce = V((-.70, -.20, 1.02))
    J.poza(hip=(-1.20, -.12, .84), yaw=76, pitch=-22, bend=-3, twist=-4, hlava=(-34, -2), tilt=-7, look=(.35, -.55, .85), L=ruce + V((0, .13, 0)), R=ruce - V((0, .13, 0)), Ld=(1, 0, -.12), Rd=(1, 0, -.12), Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(92, 92),
           fL=(-.93, .10, .30, 90, -28), fR=(-1.22, -.30, .12, 78, 0), Soustredeni=1., OboDolu=.9, Udiv=.62, Mrk=.12)
    # Arny drží prostěradlo jednou tlapkou a tváří se, že nic
    ruce = (J.dlan(".L") + J.dlan(".R")) / 2                   # látka začíná přesně v dlaních
    X, Y = .26, -.55
    A.poza(kde=(X, Y, TOP + .014), yaw=-14, akce=("Sed", 49), krk=(-6, -4, 0), hl=(24, -3, -9), tlapky={"P.R": (-.150, -.190, .012, 0)}, Usmev=1.15, Privrene=.42, Zornice=.35, Mrk=0., ocas=(0, 12), usi=4)
    # prostěradlo: od rukou napnuté pod tlapku, pak leží na posteli
    P = NOVE.L.uv
    u, v = (P[:, 0] + .9) / 1.8, P[:, 1]
    np_ = np
    kon = .56                                                  # kde se látka dotkne matrace
    f = np_.clip(u / kon, 0, 1)
    sir = .13 + .87 * f ** .75                                 # u rukou je nabraná
    tl = V((X - .15, Y - .17, TOP))
    x = np_.where(u < kon, ruce.x + (tl.x - .02 - ruce.x) * f, tl.x + (u - kon) / (1 - kon) * .60)
    y0 = ruce.y + (tl.y + .10 - ruce.y) * f
    y = np_.clip(y0 + v * .80 * sir, -1.02, .98)
    vis = (1 - f) * np_.abs(v) ** 1.3 * .62                    # okraje visí
    zahyb = .028 * (1 - f) ** .6 * np_.sin(v * 19 + 1.2) + .012 * np_.sin(v * 11 + u * 9) * (1 - .6 * f)
    z = ruce.z + (TOP + .014 - ruce.z) * f ** .92 - vis + zahyb
    lem = u < .035
    z = np_.where(lem, z - .07, np_.maximum(z, np_.where(x > -.72, TOP + .012 + .006 * np_.sin(x * 17 + y * 13), .06)))
    NOVE.set(np_.stack([x, y, z], 1))
    for i, (dx, dy, dz) in enumerate(((-.16, -.30, .22), (.10, -.28, .30), (.24, -.22, .12))):      # krůpěje potu
        if i < len(kapky):
            kapky[i].hide_render = False
            kapky[i].location, kapky[i].scale = J.pos["head"] + V((dx, dy, dz)), (1.5,) * 3
    prisvit((.9, -2.2, 1.9), (-.3, -.2, 1.0), 46)
    kamera((.98, -1.92, 1.22), (-.44, -.16, 1.10), 62, roll=-2)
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
        text(FOTO, VEN, (("KOCOURE,", 84, "#FFFFFF"), ("PUSŤ TO!", 282, "#FFD23F")))
