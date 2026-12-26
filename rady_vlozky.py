"""
Videa ve videu: krátké smyčky na výšku pro displej obřího telefonu (nudný začátek, kočka jde, kočka padá, náčrt pádu).
  blender -b --factory-startup -P rady_vlozky.py -- [jména]      →  rady_textury/vlozky/<jméno>_NN.jpg
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rady_svet import *          # noqa: E402,F403

OUT = os.path.join(HERE, "rady_textury", "vlozky")
os.makedirs(OUT, exist_ok=True)
r.resolution_x, r.resolution_y = 432, 936
r.image_settings.file_format, r.image_settings.quality = "JPEG", 88
sc.cycles.samples = 10


def snimek(jm, i, kam_, fn, t):
    ZIVE.clear(), SCENA.clear(), OBSAH.clear()
    for q in (J, M, D, A):
        q.body.hide_render = q.face.hide_render = True
    kamera(*kam_[:2], fov=kam_[2])
    kam.matrix_world = Matrix.LocRotScale(kam.location, kam.rotation_euler, None)
    kam.data.dof.use_dof = False
    fn(t)
    bpy.context.view_layer.update()
    ukaz()
    for o in sada("studio").all_objects:
        if vynech(o, ("monitor",)):                                 # klíčovaná obrazovka by na displeji zůstala zelená
            o.hide_render = True
    r.filepath = os.path.join(OUT, f"{jm}_{i:02d}.jpg")
    bpy.ops.render.render(write_still=True)


def nuda(t):
    """Nudný začátek: mávání před stěnou."""
    d = mluv(M, t, -.18, .55, 4, [(-9, "mavni", dict(strana="L", L=(.16 + .05 * math.sin(t * 9), .22, 1.52)))], pohled="kam", nalada=.6, tvar=dict(Udiv=.8 * (int(t * 8) % 3 > 0), Mrk=0))
    hraj(M, d)


def jde(t):
    """Kočka jde po pokoji zleva doprava."""
    hraj(A, dict(kde=(-1.25 + 1.0 * t, .35, 0), yaw=90, akce=("Walk", (t * 30) % 24 + 1), mavni=(8, t * 6), Zornice=.6, Usmev=.3))


def pada(t):
    """Kočka klouže ze skříně a letí na matraci."""
    z0, z1 = .55, 1.10
    if t < z0:
        hraj(A, cici(t, (-2.0 + .15 * w(t, .2, 9, .35), 1.02, 1.955), 0, krk=(0, 26, 0), telo=(0, -.10 * w(t, .2, 9, .3), 0), Udiv=.6 * w(t, .3), Zornice=1.))
    else:
        u = min(1., (t - z0) / (z1 - z0))
        p = oblouk(min(t, z1), z0, z1, (-1.85, .92, 2.02), (-2.15, .38, .24))
        hraj(A, dict(kde=tuple(p), yaw=-30 - 40 * u, pitch=-70 * math.sin(math.pi * u), roll=170 * math.sin(math.pi * u * .5) * (u < 1), akce=("Jump", 12), krk=(0, 0, 0), Zornice=1., Udiv=1. * (u < 1), Mrk=1. * (u >= 1), usi=26))


CO = dict(nuda=(((-.2, -2.0, 1.55), (-.12, .5, 1.42), 44), nuda, [i / 8 for i in range(8)]),
          jde=(((-.55, -3.6, 1.0), (-.55, .4, .85), 42), jde, [i / 12 for i in range(18)]),
          pada=(((-1.55, -3.4, 1.35), (-2.0, .8, 1.30), 45), pada, [i / 12 for i in range(20)]))
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    postav("studio")
    for jm, (k_, fn, T_) in CO.items():
        if not a or jm in a:
            for i, t in enumerate(T_):
                snimek(jm, i, k_, fn, t)
