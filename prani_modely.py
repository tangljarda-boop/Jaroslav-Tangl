"""
Postavy pro „Seznam přání“: Jara_maly (Jaramod jako sedmiletý kluk, bez vousů) a siluety ze vzpomínky – Mamka, Babicka, Deda.
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P prani_modely.py -- kluk | mamka | babicka | deda
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vanoce_modely import *          # noqa: E402,F403 – jadro3d, uloz, svetr, cepice, Siti

VLAK = """
..XXXXX...XX....
..X...X...XX....
..X...X...XX....
..X...XXXXXXXX..
..XXXXXXXXXXXXX.
..XXXXXXXXXXXXX.
..XXXXXXXXXXXXXX
..XXXXXXXXXXXXX.
...GG...GG..GG..
..GGGG.GGGGGGGG.
...GG...GG..GG..
................
................""".split()
RUCE, HLAVA = ("shoulder", "upper", "forearm", "hand", "ukaz", "prost", "malik", "palec", "ovl_pest"), ("head", "krk2", "vlasy", "ovl_krk", "konec")


def zmensi(arm, objekty, sb, sw, sh, sr, krk, zr):
    """Přepočítá postavu na jiné proporce: sb = výška těla a délka paží, sw = šířka, sh = hlava, sr = tloušťka paží; krk = výška krku, zr = výška osy paží."""
    trida = lambda n: "r" if n.startswith(RUCE) else "h" if n.startswith(HLAVA) else "t"

    def F(p, r_, h):
        x = math.copysign(min(abs(p.x), .17) * sw + max(0, abs(p.x) - .17) * sb, p.x)
        t = V((x, p.y * sw, p.z * sb))
        return t * (1 - r_ - h) + V((x, p.y * sr, zr * sb + (p.z - zr) * sr)) * r_ + V((p.x * sh, p.y * sh, krk * sb + (p.z - krk) * sh)) * h
    for o in objekty:
        vg = {g.index: trida(g.name) for g in o.vertex_groups if g.name != "konec"}
        W = []
        for v in o.data.vertices:
            s = {"r": 0., "h": 0., "t": 0.}
            for g in v.groups:
                if g.group in vg:
                    s[vg[g.group]] += g.weight
            c = sum(s.values()) or 1
            W.append((s["r"] / c, s["h"] / c))
        sk = o.data.shape_keys
        for body in ([kb.data for kb in sk.key_blocks] if sk else []) + [o.data.vertices]:
            for q, (r_, h) in zip(body, W):
                q.co = F(q.co, r_, h)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for b in arm.data.edit_bones:
        c = trida(b.name)
        w = (1., 0.) if c == "r" else (0., 1.) if c == "h" else (0., 0.)
        b.head, b.tail = F(b.head.copy(), *w), F(b.tail.copy(), *w)
    bpy.ops.object.mode_set(mode="OBJECT")


def kluk(N="Jara_maly", motiv=VLAK, zaklad="#DE9A2B", druha="#2C5A8C", vlasy="#6E4526", oboci="#5A3820", kalhoty="#4A6A8A", oci=(1.12, 1.16), santa=True, pihy=True, navic=None, rady=None):
    """Sedmiletý kluk z Jarpose; navic(tělo, obličej, líčka) = další úpravy před zmenšením."""
    a, b, f = svetr("Jarpos", N, ("muz_tricko",), lambda n, c: n == "muz_cerna" or n == "muz_bila" and c.z > 1, ((.17, 0, 1.415), (.45, 0, 1.385), (.66, 0, 1.36)),
                    (1.50, .9, .205, .140), (.12, .16), motiv, zaklad, druha, (1.468, .088, .084, .0), (.925, .196, .138, .006), rady)
    c = [cepice(N + "_cepice", a, (0, .010, 1.838), .150, .176, .42, .030, 1, .030, .050)] if santa else []
    KUZE = next(m for m in b.data.materials if m.name.startswith("muz_kuze"))
    TVAR = mat("kluk_tvare", "#E9967E")
    b.data.materials.append(b.data.materials[-1])              # obrys zůstane poslední
    b.data.materials[-2] = TVAR
    b.modifiers["Obrys"].material_offset = len(b.data.materials) - 1
    jm = [m.name.split(".")[0] for m in b.data.materials]
    bm = bmesh.new()
    bm.from_mesh(b.data)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if jm[q.material_index] == "muz_vousy"], context="FACES")      # pod vousy je hladká brada
    for v in bm.verts:
        if v.co.z > 1.50 and v.co.y < .03 and abs(v.co.x) < .13:
            if v.co.y < -.15 and v.co.z < 1.70:                 # menší nosánek
                v.co.y, v.co.z = -.148 + (v.co.y + .148) * .55, v.co.z + .006
            elif v.co.z < 1.60:                                # kulatější brada
                v.co.x *= 1.14
                v.co.y = min(v.co.y * 1.06, v.co.y) if v.co.y < -.08 else v.co.y
                v.co.z += (1.60 - v.co.z) * .20
    KU = jm.index("muz_kuze")                                  # dohladit: jemnější a kulatější obličej
    tv = [q for q in bm.faces if q.material_index == KU and q.calc_center_median().z > 1.505 and abs(q.calc_center_median().x) < .128 and len(q.verts) < 5]
    nos = {v for v in bm.verts if v.co.y < -.146 and abs(v.co.x) < .03}
    ven = bmesh.ops.subdivide_edges(bm, edges=list({e for q in tv for e in q.edges if not (set(e.verts) & nos)}), cuts=1, smooth=.85, use_grid_fill=True)
    tv = {v for q in bm.faces if q.material_index == KU and q.calc_center_median().z > 1.505 and abs(q.calc_center_median().x) < .128 for v in q.verts} - nos
    for _ in range(2):
        bmesh.ops.smooth_vert(bm, verts=[v for v in tv if not v.is_boundary and v.co.z < 1.72], factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for q in bm.faces:
        if all(v in tv for v in q.verts):
            q.smooth = True
    bm.to_mesh(b.data)
    bm.free()
    for ob_ in (f,):                                           # větší, udivené dětské oči
        jo = [m.name.split(".")[0] for m in ob_.data.materials]
        oko = {i for q in ob_.data.polygons if jo[q.material_index] in ("muz_oko_bila", "muz_duhovka", "muz_vicko") or jo[q.material_index] == "muz_cerna" for i in q.vertices}
        for sg in (1, -1):
            kus = [i for i in oko if ob_.data.vertices[i].co.x * sg > .012]
            c_ = sum((ob_.data.vertices[i].co for i in kus), V((0, 0, 0))) / len(kus)
            for kb in ob_.data.shape_keys.key_blocks:
                for i in kus:
                    d_ = kb.data[i].co - c_
                    kb.data[i].co = c_ + V((d_.x * oci[0], d_.y, d_.z * oci[1]))
    OB = [m.name.split(".")[0] for m in f.data.materials].index("muz_oboci")
    ob = {i for q in f.data.polygons if q.material_index == OB for i in q.vertices}
    for sg in (1, -1):                                         # tenčí obočí
        kus = [i for i in ob if f.data.vertices[i].co.x * sg > 0]
        for kb in f.data.shape_keys.key_blocks:
            cz, cx = (sum(kb.data[i].co[j] for i in kus) / len(kus) for j in (2, 0))
            for i in kus:
                kb.data[i].co.z = cz + (kb.data[i].co.z - cz) * .62
                kb.data[i].co.x = cx + (kb.data[i].co.x - cx) * .86
    f.data.materials[OB] = mat(N.lower() + "_oboci", oboci)
    for i, m in enumerate(b.data.materials):
        n = m.name.split(".")[0]
        if n in ("muz_kalhoty", "muz_tetovani", "muz_vlasy"):
            b.data.materials[i] = {"muz_kalhoty": mat(N.lower() + "_kalhoty", kalhoty), "muz_tetovani": KUZE, "muz_vlasy": mat(N.lower() + "_vlasy", vlasy)}[n]
    # tvářičky a pihy: placaté kapky na líčkách
    pr = Obj("Licka")
    for sg in (1, -1):
        pr.ball((sg * .076, -.107, 1.652), (.022, .008, .015), TVAR, 2)
        for dx, dz in ((-.020, .014), (.004, .020), (.022, .010)) if pihy else ():
            pr.ball((sg * (.055 + dx), -.126, 1.668 + dz * .6), (.0036, .003, .0036), mat("kluk_pihy", "#B8683F"), 1)
    pr = pr.done()
    g = pr.vertex_groups.new(name="head")
    g.add(range(len(pr.data.vertices)), 1, "REPLACE")
    pr.name = N + "_licka"
    pr.parent = a
    pr.modifiers.new("Armature", "ARMATURE").object = a
    if navic:
        navic(b, f, pr)
    zmensi(a, [b, f, pr, *c], .575, .70, .84, .74, 1.50, 1.385)
    for o, t in ((b, .0042), *((q, .0036) for q in c)):
        next(m for m in o.modifiers if m.type == "SOLIDIFY").thickness = t
    uloz(N, [a, b, f, *c, pr])


def silueta(N, novy, vyska, pridej, smaz):
    """Postava ze vzpomínky: jeden hřejivý materiál, rozpoznatelná jen obrysem."""
    nacti(N)
    arm, body, face = O[N + "_Kostra"], O[N], O[N + "_Oblicej"]
    odpoj(arm)
    M_ = mat("silueta_" + novy.lower(), "#7A3F1A")
    s = Siti(body, ())
    s.smaz(smaz)
    s.bm.to_mesh(body.data)
    s.bm.free()
    casti = []
    for kost, o in pridej(M_):
        o = o.done()
        o.vertex_groups.new(name=kost).add(range(len(o.data.vertices)), 1, "REPLACE")
        casti.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in casti + [body]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body
    body.modifiers.remove(next(m for m in body.modifiers if m.type == "SOLIDIFY"))
    bpy.ops.object.join()
    body.data.materials.clear()
    body.data.materials.append(M_)
    for p in body.data.polygons:
        p.material_index = 0
    for o, j in ((arm, "_Kostra"), (body, ""), (face, "_Oblicej")):
        o.name = novy + j
    face.hide_render = True
    muz = N == "Jarpos"
    zmensi(arm, [body, face], vyska, vyska * (1.06 if novy != "Mamka" else 1), .98, vyska, 1.50 if muz else 1.39, 1.385 if muz else 1.16)
    uloz(novy, [arm, body, face])


def sukne(m, z0, z1, r0, r1):
    o = Obj("Sukne").cyl((0, 0, z1), (0, 0, z0), r1, r0, m, 12)
    bmesh.ops.scale(o.bm, vec=(1, .80, 1), verts=o.bm.verts)
    return "hips", o


def mamka_casti(m):
    yield sukne(m, .97, .44, .150, .285)
    yield "head", Obj("Ofina").ball((0, .02, 1.70), (.135, .15, .09), m, 2)


def babicka_casti(m):
    yield sukne(m, .97, .20, .170, .300)
    yield "head", Obj("Drdol").ball((0, .02, 1.69), (.140, .155, .10), m, 2).ball((0, .10, 1.80), (.075, .075, .070), m, 2)
    sal = Obj("Pled").cyl((0, .01, 1.04), (0, .01, 1.37), .270, .085, m, 10)
    bmesh.ops.scale(sal.bm, vec=(1, .74, 1), verts=sal.bm.verts)
    yield "chest", sal


def deda_casti(m):
    yield "head", Obj("Bekovka").ball((0, .015, 1.875), (.165, .185, .060), m, 2).box((0, -.185, 1.845), (.19, .12, .018), m, rx=8)
    yield "spine", Obj("Bricho").ball((0, -.05, 1.12), (.185, .165, .19), m, 2)
    yield "hips", Obj("Kabat").cyl((0, 0, .80), (0, 0, 1.06), .205, .185, m, 10)


if __name__ == "__main__":
    co = sys.argv[sys.argv.index("--") + 1]
    if co == "kluk":
        kluk()
    elif co == "mamka":
        silueta("Marmodl", "Mamka", .97, mamka_casti, lambda n, c: n == "zena_bila" and c.z > 1.7 or n == "zena_stribro")
    elif co == "babicka":
        silueta("Marmodl", "Babicka", .90, babicka_casti, lambda n, c: n == "zena_bila" and c.z > 1.7 or n in ("zena_stribro",) or n == "zena_vlasy" and c.z < 1.64)
    else:
        silueta("Jarpos", "Deda", .95, deda_casti, lambda n, c: n == "muz_vlasy" and c.z > 1.88)
