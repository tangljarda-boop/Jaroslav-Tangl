"""Vánoční profilový obrázek kanálu: Jarpos, Marmodl a Arnymod před ozdobenými stromky.
blender -b --factory-startup -P profilovka.py -- <výstup.png> [strana v px] [vzorky]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from taxi_ulice import *          # noqa: E402,F403 – stromky a s nimi i jadro3d

argv = sys.argv[sys.argv.index("--") + 1:]
for n in ("Jarpos", "Marmodl", "Arnymod"):
    nacti(n)
J, M, A = Muz("Jarpos"), Muz("Marmodl"), Kocour()

# ---------------------------------------------------------------- pozadí
sc.world = bpy.data.worlds.new("Noc")
sc.world.use_nodes = True
nt = sc.world.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = srgb("#4A6FB5"), .55
z = Obj("Zed").box((0, 7, 3), (16, .1, 12), mat("p_noc", "#1B4A80", em=.40))
z.done()
mat("u_jehlici", "#2E9A5C"), mat("u_jehlici2", "#3DB06C"), mat("u_lucerna", "#FFC22E", em=2.2)      # živější zeleň, zlaté hvězdy
s = Obj("Stromky")
for x, y, v in ((-1.06, 2.0, 1.98), (1.12, 2.2, 1.94), (-2.0, 4.6, 2.3), (2.1, 4.9, 2.35), (.05, 5.2, 2.75)):
    smrk(s, x, y, v, zdoba=True)
s.box((0, 5, .1), (14, 8, .62), SN[1])
s.done()
g = Obj("Girlandy")
for y, z0, pr in ((1.2, 2.62, .22), (3.4, 2.98, .26)):
    for i in range(23):
        x = -2.6 + i * .236
        g.ball((x, y, z0 - pr * (1 - ((x % 2.0) - 1) ** 2)), (.034,) * 3, mat(f"p_sv{i % 4}", ("#FFC64A", "#FF5A4A", "#7FE0FF", "#FFE9B8")[i % 4], em=7), 1)
g.done()
f = Obj("Vlocky")
rn = random.Random(5)
for i in range(170):
    y = rn.uniform(-1.1, 3.5)
    f.ball((rn.uniform(-1.6, 1.6), y, rn.uniform(.9, 2.7)), (rn.uniform(.007, .014),) * 3, mat("p_vlocka", "#FFFFFF", em=1.2), 1)
f.done()

# ---------------------------------------------------------------- postavy
J.poza(hip=(-.20, -1.6, .95), yaw=12, tilt=7, side=3, L=(.36, -1.48, 1.28), Ld=(.3, -.9, -.2), Lpole=(.2, 1, -.3), hlava=(-6, 2), Usmev=1)
M.poza(hip=(.21, -1.66, .95), yaw=-12, tilt=-9, side=-3, hlava=(6, 2), Usmev=1)
d = Obj("Darek").box((0, -2.02, .86), (.46, .34, .24), mat("p_darek", "#C6283A")).box((0, -2.02, .861), (.07, .345, .243), mat("p_stuha", "#F2C14E")).box((0, -2.02, .861), (.465, .07, .243), mat("p_stuha", "#F2C14E"))
obrys(d.done(), .006)
A.poza(kde=(.0, -2.0, .985), akce=("Sed", 60), Usmev=1, hl=(0, 4, 5))

# ---------------------------------------------------------------- světlo a kamera
lampa("Hlavni", "AREA", (-1.6, -4.2, 2.6), (0, -1.7, 1.45), 125, "#FFE3C2", size=1.4)
lampa("Vypln", "AREA", (2.2, -3.6, 1.6), (0, -1.7, 1.4), 24, "#D5E2FF", size=2)
for x, b in ((-1.3, "#FFB45A"), (1.35, "#FFB45A")):            # protisvětlo od stromků odlepí tmavé tričko i kocoura od pozadí
    lampa("Kontra", "AREA", (x, -.5, 2.3), (0, -1.8, 1.45), 60, b, size=.5)
lampa("Stromky_sv", "AREA", (0, -.7, 3.6), (0, 2.6, 1.0), 170, "#FFF0D8", size=2.5)
kamera((0, -4.3, 1.50), (.01, -1.7, 1.435), 25.5)
kam.data.dof.use_dof, kam.data.dof.focus_distance, kam.data.dof.aperture_fstop = True, 2.42, 1.3
r.resolution_x = r.resolution_y = int(argv[1]) if len(argv) > 1 else 1600
r.resolution_percentage, sc.cycles.samples = 100, int(argv[2]) if len(argv) > 2 else 96
sc.cycles.denoising_quality, sc.cycles.denoising_prefilter = "HIGH", "ACCURATE"
r.filepath = os.path.abspath(argv[0])
bpy.ops.render.render(write_still=True)
