"""
Hračky z katalogu pro „Seznam přání“ (vlastní low-poly tvary): slovník HR = {jméno: objekt}, střed hračky je v počátku.
Ikony do katalogu:  blender -b --factory-startup -P prani_hracky.py -- ikony      (uloží prani_textury/ikona_*.png)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *          # noqa: E402,F403

if "obrys" not in bpy.data.materials:
    nacti("Jarpos_vanoce")                                      # přinese materiál obrysu
H = {n: mat("hr_" + n, c, .45) for n, c in dict(cervena="#C8322E", modra="#2E5F9E", zelena="#3F8A4A", zluta="#E8B53A", krem="#F0E2C4", hneda="#A8703C", hneda_sv="#D3A469", cerna="#241E1E", drevo="#C99A5B", seda="#AEB6BE", tyrkys="#5FA9B0", oranz="#DB7A2B").items()}
H_OKO = mat("hr_oko", "#FFD447", em=1.2)
HR = {}


def hracka(jm, o, th=.0032, bevel=.004):
    HR[jm] = obrys(o.done(bevel), th)


o = Obj("Hr_medved").ball((0, 0, -.02), (.062, .056, .070), H["hneda"]).ball((0, -.008, .078), (.052, .048, .048), H["hneda"]).ball((0, -.045, -.020), (.036, .020, .044), H["hneda_sv"], 1)
o.ball((0, -.050, .066), (.024, .020, .018), H["hneda_sv"], 1).ball((0, -.070, .072), (.009, .006, .007), H["cerna"], 1).box((0, .0, .036), (.085, .085, .014), H["cervena"])
for sg in (1, -1):
    o.ball((sg * .038, 0, .118), (.019, .012, .019), H["hneda"], 1).ball((sg * .019, -.050, .090), (.0065,) * 3, H["cerna"], 1).cyl((sg * .048, -.005, .015), (sg * .084, -.052, -.012), .022, .019, H["hneda"], 7).ball((sg * .086, -.055, -.014), (.020,) * 3, H["hneda_sv"], 1)
    o.cyl((sg * .034, -.02, -.068), (sg * .052, -.098, -.070), .026, .024, H["hneda"], 7).cyl((sg * .052, -.098, -.070), (sg * .054, -.106, -.070), .022, .020, H["hneda_sv"], 7)
    o.box((sg * .020, -.052, .034), (.030, .010, .020), H["cervena"], ry=sg * 18)
hracka("medved", o, bevel=0)

o = Obj("Hr_vlacek").box((0, 0, -.045), (.215, .078, .022), H["zluta"]).cyl((-.02, 0, .000), (.092, 0, .000), .036, .036, H["cervena"], 10).cyl((.092, 0, 0), (.100, 0, 0), .030, .026, H["krem"], 10)
o.box((-.062, 0, .012), (.070, .080, .095), H["modra"]).box((-.062, 0, .024), (.040, .084, .036), H["krem"]).box((-.062, 0, .066), (.092, .098, .014), H["zelena"]).cyl((.062, 0, .030), (.062, 0, .078), .013, .017, H["cerna"], 8).cyl((.022, 0, .030), (.022, 0, .048), .011, .008, H["zluta"], 8)
for x, r_ in ((-.070, .027), (.058, .022), (.005, .022)):
    for sg in (1, -1):
        o.cyl((x, sg * .040, -.054), (x, sg * .054, -.054), r_, r_, H["drevo"], 10).cyl((x, sg * .054, -.054), (x, sg * .057, -.054), .007, .007, H["cervena"], 6)
hracka("vlacek", o, bevel=0)

o = Obj("Hr_vagon").box((0, 0, -.030), (.150, .074, .020), H["zluta"]).box((0, 0, .000), (.140, .070, .042), H["zelena"]).box((0, 0, .024), (.120, .050, .008), H["cerna"]).box((-.030, 0, .040), (.038, .038, .038), H["cervena"], rz=12).box((.020, .004, .040), (.036, .036, .036), H["modra"], rz=-20).ball((.052, 0, .038), (.018,) * 3, H["zluta"], 1)
for x in (-.045, .045):
    for sg in (1, -1):
        o.cyl((x, sg * .037, -.040), (x, sg * .050, -.040), .021, .021, H["drevo"], 10).cyl((x, sg * .050, -.040), (x, sg * .053, -.040), .006, .006, H["cervena"], 6)
o.cyl((.075, 0, -.034), (.098, 0, -.040), .004, .004, H["cerna"], 5)
hracka("vagon", o, bevel=0)

o = Obj("Hr_raketa").cyl((0, 0, -.095), (0, 0, -.020), .028, .046, H["krem"], 10).cyl((0, 0, -.020), (0, 0, .045), .046, .038, H["krem"], 10).cyl((0, 0, .045), (0, 0, .120), .038, .002, H["cervena"], 10).cyl((0, 0, -.112), (0, 0, -.095), .034, .024, H["seda"], 10)
o.cyl((0, -.030, .008), (0, -.048, .008), .018, .018, H["seda"], 10).cyl((0, -.048, .008), (0, -.050, .008), .013, .013, H["modra"], 10)
for a in (90, 210, 330):
    q = V((math.cos(rad(a)), math.sin(rad(a)), 0))
    n_ = V((-q.y, q.x, 0)) * .006
    pt = [q * .034 + V((0, 0, -.035)), q * .085 + V((0, 0, -.118)), q * .066 + V((0, 0, -.122)), q * .026 + V((0, 0, -.088))]
    for sg in (1, -1):
        o.poly([p + n_ * sg for p in pt][::sg], H["cervena"])
    for p, p2 in zip(pt, pt[1:] + pt[:1]):
        o.poly([p - n_, p2 - n_, p2 + n_, p + n_], H["cervena"])
hracka("raketa", o, bevel=0)

o = Obj("Hr_robot").box((0, 0, -.012), (.092, .062, .086), H["tyrkys"]).box((0, -.002, .062), (.070, .054, .052), H["seda"]).cyl((0, 0, .088), (0, 0, .110), .003, .003, H["cerna"], 5).ball((0, 0, .113), (.008,) * 3, H["cervena"], 1).box((0, -.032, -.006), (.058, .006, .044), H["krem"])
o.box((-.014, -.036, .004), (.016, .005, .010), H["cervena"]).box((.010, -.036, .004), (.020, .005, .010), H["zluta"]).box((0, -.036, -.016), (.044, .005, .008), H["modra"]).box((0, -.030, .046), (.034, .006, .008), H["cerna"])
for sg in (1, -1):
    o.cyl((sg * .017, -.026, .070), (sg * .017, -.034, .070), .011, .011, H_OKO, 8).cyl((sg * .036, 0, .062), (sg * .044, 0, .062), .012, .008, H["cervena"], 8)
    o.box((sg * .060, -.012, .008), (.020, .024, .024), H["seda"]).box((sg * .062, -.034, .008), (.016, .044, .016), H["seda"]).box((sg * .062, -.062, .008), (.024, .014, .028), H["cervena"])
    o.box((sg * .024, 0, -.072), (.026, .034, .034), H["seda"]).box((sg * .025, -.008, -.095), (.034, .058, .018), H["cervena"])
hracka("robot", o, bevel=0)

o = Obj("Hr_auto").box((0, 0, -.012), (.190, .086, .040), H["oranz"]).box((-.012, 0, .028), (.096, .074, .042), H["krem"]).box((-.012, 0, .030), (.080, .078, .026), H["modra"]).box((-.012, 0, .030), (.100, .058, .026), H["modra"]).box((.094, 0, -.022), (.012, .090, .014), H["seda"]).box((-.094, 0, -.022), (.012, .090, .014), H["seda"])
for x in (-.056, .056):
    for sg in (1, -1):
        o.cyl((x, sg * .034, -.034), (x, sg * .049, -.034), .024, .024, H["cerna"], 10).cyl((x, sg * .049, -.034), (x, sg * .052, -.034), .012, .012, H["krem"], 8)
for sg in (1, -1):
    o.cyl((.094, sg * .028, -.004), (.100, sg * .028, -.004), .010, .010, H["zluta"], 8)
hracka("auto", o, bevel=0)

o = Obj("Hr_mic").ball((0, 0, 0), (.072,) * 3, H["cervena"], 2)
o.mats += [H["krem"], H["modra"], H["zluta"]]
for f in o.bm.faces:
    c = f.calc_center_median()
    f.material_index = 3 if abs(c.z) > .060 else (int(math.atan2(c.y, c.x) / (math.pi / 3) + 6) % 3 + 0)
hracka("mic", o, bevel=0)

o = Obj("Hr_buben").cyl((0, 0, -.045), (0, 0, .045), .072, .072, H["cervena"], 14).cyl((0, 0, .045), (0, 0, .050), .068, .068, H["krem"], 14)
for z in (-.045, .042):
    o.cyl((0, 0, z - .006), (0, 0, z + .006), .077, .077, H["zluta"], 14)
for i in range(14):
    a, b = 2 * math.pi * i / 14, 2 * math.pi * (i + .5) / 14
    for u, v_ in ((a, b), (2 * math.pi * (i + 1) / 14, b)):
        o.cyl((.075 * math.cos(u), .075 * math.sin(u), .036), (.075 * math.cos(v_), .075 * math.sin(v_), -.038), .0025, .0025, H["krem"], 4)
for sg in (1, -1):
    o.cyl((sg * .05, -.02, .058), (sg * -.045, .03, .062 + .006 * sg), .005, .005, H["drevo"], 6).ball((sg * -.045, .03, .062 + .006 * sg), (.010,) * 3, H["krem"], 1)
hracka("buben", o, bevel=0)

o = Obj("Hr_kostky")
for c, rz, a, b in (((-.036, 0, -.035), 8, "cervena", "zluta"), ((.040, -.004, -.035), -10, "modra", "krem"), ((.004, .002, .036), 24, "zelena", "zluta")):
    o.box(c, (.070, .070, .070), H[a], rz=rz)
    for s_ in ((.046, .046, .0725), (.046, .0725, .046), (.0725, .046, .046)):
        o.box(c, s_, H[b], rz=rz)
hracka("kostky", o, bevel=0)

o = Obj("Hr_letadlo").cyl((-.105, 0, .008), (.010, 0, 0), .012, .030, H["modra"], 8).cyl((.010, 0, 0), (.078, 0, 0), .030, .026, H["modra"], 8).box((.028, 0, .034), (.052, .250, .010), H["cervena"]).box((.028, 0, -.022), (.048, .200, .010), H["cervena"]).box((-.092, 0, .012), (.032, .085, .007), H["cervena"]).box((-.096, 0, .034), (.034, .007, .044), H["zluta"])
for sg in (1, -1):
    for x in (.010, .046):
        o.cyl((x, sg * .075, -.020), (x, sg * .075, .032), .0035, .0035, H["drevo"], 5)
    o.cyl((.044, sg * .030, -.050), (.044, sg * .042, -.050), .016, .016, H["cerna"], 9)
o.cyl((.078, 0, 0), (.092, 0, 0), .010, .005, H["zluta"], 7).box((.088, 0, 0), (.005, .014, .105), H["drevo"], rx=35)
hracka("letadlo", o, bevel=0)

if __name__ == "__main__" and "ikony" in sys.argv:
    for x in bpy.data.objects:
        if x.type in ("MESH", "ARMATURE", "LATTICE"):
            x.hide_render = True
    os.makedirs(HERE + "/prani_textury", exist_ok=True)
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = .7
    lampa("a", "AREA", (-1, -1.6, 1.6), (0, 0, 0), 40, "#FFFFFF", size=1)
    r.film_transparent, r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = True, 260, 260, 100, 16
    r.image_settings.color_mode = "RGBA"
    kamera((-.30, -.62, .32), (0, 0, 0), 24)
    for n, x in HR.items():
        x.hide_render, x.rotation_euler = False, (0, 0, rad({"vlacek": -30, "auto": -30, "letadlo": -35, "vagon": -30}.get(n, -12)))
        r.filepath = f"{HERE}/prani_textury/ikona_{n}.png"
        bpy.ops.render.render(write_still=True)
        x.hide_render = True
