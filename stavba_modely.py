"""
Modely pro video „Předsevzetí“ (stavba v zimě): Jardamodl a Pepamodl v pracovním, výstroj pro Arnymoda, bagr, jeřáb, popelářské auto.
Uloží je do postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b -P stavba_modely.py [-- jméno …]
Osy: všechno kouká a jezdí k −Y, výška je Z, rozměry v metrech.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taxi_modely import *          # noqa: E402,F403 – do_sbirky, uloz a s nimi jadro3d
from mathutils.bvhtree import BVHTree          # noqa: E402

# palety: stroje #FFC300/#FFCD00, výstražná oranžová #FF7900, sníh #F5FBFF #D7E7F5 #9EC2E6, svit lamp #F8AA1A
ZLU, ZLU2, CER, OCEL = mat("st_zluta", "#F5B916", rough=.45), mat("st_zluta_tm", "#C98F10", rough=.5), mat("st_cerna", "#24262C"), mat("st_ocel", "#8E97A8", rough=.35, metal=.6)
SN1, SN2 = mat("st_snih", "#EEF3FC"), mat("st_snih2", "#D3DFF1")
VES_O, VES_Z, REF = mat("vesta_oranz", "#FF6A13"), mat("vesta_zluta", "#D9EE1F"), mat("vesta_odraz", "#E9EEF5", rough=.3, em=.18)
CERV, BILA_, GUMA, SKLOT = mat("st_cervena", "#C8382B"), mat("st_bila", "#E9ECF2"), mat("st_guma", "#1C1D22"), mat("st_tma", "#0E1016")
SV_B, SV_C, SV_O = mat("sv_bile", "#FFF1CF", em=7), mat("sv_cervene", "#FF2A1C", em=5), mat("sv_oranz", "#FF8A12", em=5)


def obrys_material():
    """Průhledný zepředu, tmavý zezadu – stejný materiál obrysu, jaký má Jarpos."""
    if "obrys" not in bpy.data.materials:
        with bpy.data.libraries.load(f"{HERE}/postavy/jarpos/jarpos.blend") as (a, b):
            b.materials = ["obrys"]


def helma_tvar(bm, dl, ix, m, m2, S, r_, kost, sklon=0., bok=0.):
    """Stavební helma: kopule, hřeben a kšilt dopředu (podle modelů Hard Hat z Objaverse). S = střed spodního okraje, r_ = (rx, ry, rz)."""
    M = Matrix.Translation(S) @ (Rx(sklon) @ Ry(bok)).to_4x4()
    N_, R_ = 12, ((1.0, 0.), (1.0, .28), (.90, .60), (.66, .86), (.30, .985))
    novy = []

    def b(p):
        v = bm.verts.new(M @ V(p))
        v[dl][kost] = 1
        return v

    def f(vs, mm):
        q = bm.faces.new(vs)
        q.material_index = ix[mm]
        novy.append(q)
    rady = [[b((r_[0] * a * math.sin(w), -r_[1] * a * math.cos(w), r_[2] * z)) for w in (2 * math.pi * (i + .5) / N_ for i in range(N_))] for a, z in R_]
    for A, B in zip(rady, rady[1:]):
        for i in range(N_):
            f((A[i], A[(i + 1) % N_], B[(i + 1) % N_], B[i]), m)
    f(rady[-1], m)
    # okraj: vzadu úzký, vpředu kšilt
    lem = []
    for i in range(N_):
        w = 2 * math.pi * (i + .5) / N_
        pr = max(0, math.cos(w)) ** 1.5
        o_ = 1.06 + .34 * pr
        lem.append(((r_[0] * 1.06 * (1 - .10 * pr)) * math.sin(w), -r_[1] * o_ * math.cos(w), -.012 - r_[2] * .10 * pr))
    L1, L2 = [b(p) for p in lem], [b((p[0] * .97, p[1] * .97, p[2] - .012)) for p in lem]
    for i in range(N_):
        j = (i + 1) % N_
        f((L1[i], L1[j], rady[0][j], rady[0][i]), m)
        f((L2[i], L2[j], L1[j], L1[i]), m2)
    f(L2[::-1], m2)
    # hřeben
    h = [(-1.03, .20), (-.93, .62), (-.68, .93), (-.30, 1.08), (.12, 1.10), (.55, .98), (.86, .66)]
    for x0, x1 in ((-.13, .13),):
        A, B = [b((r_[0] * x0, r_[1] * y, r_[2] * z)) for y, z in h], [b((r_[0] * x1, r_[1] * y, r_[2] * z)) for y, z in h]
        for i in range(len(h) - 1):
            f((A[i + 1], A[i], B[i], B[i + 1]), m)
        d = [(b((r_[0] * x, r_[1] * y * .9, r_[2] * z * .86)) for y, z in h) for x in (x0, x1)]
        C, D_ = [list(q) for q in d]
        for i in range(len(h) - 1):
            f((A[i], A[i + 1], C[i + 1], C[i]), m)
            f((B[i + 1], B[i], D_[i], D_[i + 1]), m)
    return novy


def pasy(bm, plochy, roviny, vyber, i_pas):
    """Rozřízne plochy rovinami a mezi dvojicemi rovin je obarví reflexním pásem."""
    P_ = set(plochy)
    for co, no in roviny:
        g = list({v for f in P_ for v in f.verts} | {e for f in P_ for e in f.edges} | P_)
        ven = bmesh.ops.bisect_plane(bm, geom=g, plane_co=co, plane_no=no, dist=1e-5)
        P_ |= {f for f in ven["geom"] if isinstance(f, bmesh.types.BMFace)}
        P_ = {f for f in P_ if f.is_valid}
    for f in P_:
        if vyber(f.calc_center_median()):
            f.material_index = i_pas
    return P_


def limec(bm, dl, kost, prstence, i_ven, i_dov):
    """Stojací límec kolem krku z prstenců (poloměr x, poloměr y, výška); poslední dva jsou uvnitř."""
    lim = []
    for rx, ry, z in prstence:
        lim.append([bm.verts.new((rx * math.sin(w), .012 - ry * math.cos(w), z + .012 * math.cos(2 * w) - .022 * max(0, math.cos(w)))) for w in (2 * math.pi * (i + .5) / 12 for i in range(12))])
        for v in lim[-1]:
            v[dl][kost] = 1
    for j, (A, B) in enumerate(zip(lim, lim[1:])):
        for i in range(12):
            bm.faces.new((A[i], A[(i + 1) % 12], B[(i + 1) % 12], B[i])).material_index = i_ven if j < len(lim) - 2 else i_dov


# ============================================================================ JARDAMODL
def jardamodl():
    """Jarpos po probdělé noci: pracovní bunda, žlutá vesta, oranžová helma nakřivo a kruhy pod očima."""
    nacti("Jaramod")
    O = bpy.data.objects
    arm, body, face = O["Jaramod_Kostra"], O["Jaramod"], O["Jaramod_Oblicej"]
    for o, n_ in ((arm, "_Kostra"), (body, ""), (face, "_Oblicej")):
        o.name = "Jardamodl" + n_
    BUN, BUN2, RUK, OR = mat("jarda_bunda", "#33415F"), mat("jarda_lem", "#222C44"), mat("jarda_rukavice", "#B9824A"), mat("jarda_helma", "#FF7A14", rough=.35)
    OR2 = mat("jarda_helma_tm", "#B9520A")
    KRU = [mat(f"jarda_kruh{i}", c) for i, c in enumerate(("#9A7280", "#A97F88", "#B98E8F", "#C49A95"))]
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    jm = [m.name if m else "" for m in me.materials]
    ix = {}
    for m in (BUN, BUN2, RUK, OR, OR2, VES_Z, REF, *KRU):
        me.materials.append(m)
        ix[m] = len(me.materials) - 1
    vg = {g.name: g.index for g in body.vertex_groups}
    n = lambda f: jm[f.material_index] if f.material_index < len(jm) else ""
    kul = [f for f in bm.faces if n(f) in ("jara_vinova", "jara_velbloudi") and abs(f.calc_center_median().x) < .3]
    bmesh.ops.delete(bm, geom=kul, context="FACES")            # kulich a šála pryč
    trup = []
    for f in bm.faces:
        c, q = f.calc_center_median(), n(f)
        if q == "jara_vinova" and abs(c.x) > .6:
            f.material_index = ix[RUK]
        elif q == "jara_kabat":
            f.material_index = ix[BUN]
            if abs(c.x) < .2 and .84 < c.z < 1.47:
                trup.append(f)
        elif q == "jara_lem":
            f.material_index = ix[BUN2]
        elif q in ("jara_nos", "jara_tvare"):                  # střízlivý: žádný červený nos ani tváře
            f.material_index = jm.index("muz_kuze")
    # vesta: odsazená kopie trupu s pásy
    d = bmesh.ops.duplicate(bm, geom=trup)["geom"]
    ves = [f for f in d if isinstance(f, bmesh.types.BMFace)]
    bmesh.ops.remove_doubles(bm, verts=[v for v in d if isinstance(v, bmesh.types.BMVert)], dist=1e-4)
    ves = [f for f in ves if f.is_valid]
    for x in (-.128, .128):                                    # průramky: nahoře vesta končí před ramenem
        g = list({v for f in ves for v in f.verts} | {e for f in ves for e in f.edges} | set(ves))
        ven = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(x, 0, 0), plane_no=(1, 0, 0), dist=1e-5)
        ves = [f for f in set(ves) | {f for f in ven["geom"] if isinstance(f, bmesh.types.BMFace)} if f.is_valid]
    pryc = [f for f in ves if abs(f.calc_center_median().x) > .128 and f.calc_center_median().z > 1.27]
    ves = [f for f in ves if f not in set(pryc)]
    bmesh.ops.delete(bm, geom=pryc, context="FACES")
    paze = {i for g, i in vg.items() if g.startswith(("upper_arm", "shoulder", "forearm"))}
    for v in {v for f in ves for v in f.verts}:                # vesta drží na trupu, ruce ji nevytahují přes rameno
        w = 0
        for i in [i for i in v[dl].keys() if i in paze]:
            w += v[dl][i]
            del v[dl][i]
        if w:
            v[dl][vg["chest"]] = v[dl].get(vg["chest"], 0) + w
    bm.normal_update()
    for v in {v for f in ves for v in f.verts}:
        s_ = V((v.co.x, v.co.y * 1.2, 0))
        v.co += s_.normalized() * .020 if s_.length > 1e-4 else V()
        v.co.z += .004
    for f in ves:
        f.material_index = ix[VES_Z]
    rv = [(V((0, 0, z)), V((0, 0, 1))) for z in (.985, 1.04, 1.145, 1.20)] + [(V((x, 0, 0)), V((1, 0, 0))) for x in (-.105, -.070, .070, .105)]
    pasy(bm, ves, rv, lambda c: .985 < c.z < 1.04 or 1.145 < c.z < 1.20 or (c.z > 1.2 and .070 < abs(c.x) < .105), ix[REF])
    limec(bm, dl, vg["chest"], ((.146, .132, 1.415), (.112, .118, 1.450), (.104, .112, 1.505), (.092, .100, 1.505), (.086, .092, 1.43)), ix[BUN2], ix[BUN])
    # kruhy pod očima: jen lehký stín těsně pod víčky
    bm.faces.ensure_lookup_table()
    T_ = BVHTree.FromBMesh(bm)

    def povrch(x, z, vy):
        h = T_.ray_cast(V((x, -1, z)), V((0, 1, 0)))
        return V((x, (h[0].y if h[0] else -.12) - vy, z))
    NU, NV = 7, 3
    for sg in (1, -1):
        G_ = []
        for j in range(NV + 1):
            v_ = j / NV
            z = 1.689 - .017 * v_
            sir = .036 * (1 - .30 * v_) * (1 if j else .92)
            cx = .056 - .006 * v_
            vy = .003 + .003 * math.sin(math.pi * v_)
            G_.append([povrch(sg * (cx + sir * u), z - .012 * (1 - u * u), vy * (1 - .55 * u * u)) for u in (-1 + 2 * i / (NU - 1) for i in range(NU))])
        W = [[bm.verts.new(p) for p in rd] for rd in G_]
        for rd in W:
            for q in rd:
                q[dl][vg["head"]] = 1
        for j in range(NV):
            for i in range(NU - 1):
                q = (W[j][i], W[j + 1][i], W[j + 1][i + 1], W[j][i + 1])
                bm.faces.new(q if sg > 0 else q[::-1]).material_index = ix[KRU[min(3, int(j / NV * 4 + (abs(i - 2.5) > 2) * .9))]]
    helma_tvar(bm, dl, ix, OR, OR2, V((.006, .012, 1.842)), (.158, .182, .170), vg["head"], sklon=2, bok=8)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials["obrys"])           # obrys bere poslední materiál
    next(m for m in body.modifiers if m.type == "SOLIDIFY").material_offset = len(me.materials) - 1
    uloz("Jardamodl", [arm, body, face])


# ============================================================================ PEPAMODL v pracovním
def pepamodl():
    """Pepamodl uživatele (models/pepamodl) a na něm samostatné oblečení: oranžová bunda s pásy, bílá helma přes čepici."""
    with bpy.data.libraries.load(f"{HERE}/models/pepamodl/pepamodl_rig.blend") as (a, b):
        b.objects = ["kostra", "pepamodl", "pepamodl_obrys"]
    arm, body, ob_ = b.objects
    for o in b.objects:
        sc.collection.objects.link(o)
        o.animation_data_clear()
    bpy.data.materials["obrys"].name = "pepa_linka_oci"        # jiný „obrys“, než mají ostatní postavy
    obrys_material()
    body.data.shape_keys.animation_data_clear()
    for q in arm.pose.bones:
        q.bone.use_inherit_rotation = True
        for c in list(q.constraints):
            q.constraints.remove(c)
        q.rotation_mode, q.rotation_quaternion, q.location = "QUATERNION", (1, 0, 0, 0), (0, 0, 0)
    arm.name, body.name, ob_.name = "Pepamodl_Kostra", "Pepamodl", "Pepamodl_obrys"
    BIL, BIL2, RUK = mat("pepa_helma", "#F2F4F8", rough=.35), mat("pepa_helma_tm", "#AEB6C6"), mat("pepa_rukavice", "#3E4658")
    BOT = mat("pepa_boty", "#7A5A3E")
    jm = [m.name for m in body.data.materials]
    body.data.materials[jm.index("boty_bile")] = BOT
    body.data.materials.append(RUK)
    for p in body.data.polygons:                               # rukavice
        if jm[p.material_index] == "kuze" and abs(p.center.x) > .53:
            p.material_index = len(body.data.materials) - 1
    # oblečení: kopie mikiny a předloktí, odsazená od těla
    me = bpy.data.meshes.new("Pepamodl_bunda")
    ob = bpy.data.objects.new("Pepamodl_bunda", me)
    sc.collection.objects.link(ob)
    for g in body.vertex_groups:
        ob.vertex_groups.new(name=g.name)
    bm = bmesh.new()
    bm.from_mesh(body.data, use_shape_key=False)
    for l in list(bm.verts.layers.shape):
        bm.verts.layers.shape.remove(bm.verts.layers.shape[0])
    dl = bm.verts.layers.deform.verify()

    kapuce, hotovo = set(), set()                              # samostatné kusy kolem krku (kapuce, výstřih) se do bundy neberou
    for f0 in bm.faces:
        if f0 in hotovo:
            continue
        kus, fr = {f0}, [f0]
        while fr:
            g_ = fr.pop()
            for e_ in g_.edges:
                for h_ in e_.link_faces:
                    if h_ not in kus:
                        kus.add(h_)
                        fr.append(h_)
        hotovo |= kus
        z_ = [v.co.z for f in kus for v in f.verts]
        x_ = [abs(v.co.x) for f in kus for v in f.verts]
        if min(z_) > 1.22 and max(x_) < .185:
            kapuce |= kus

    def beru(f):
        c, q = f.calc_center_median(), jm[f.material_index] if f.material_index < len(jm) else ""
        kap = f in kapuce or c.z > 1.415 and abs(c.x) < .19
        return (q in ("mikina_seda", "mikina_zebrovani") and not kap and (c.z < 1.41 or abs(c.x) > .13)) or (q in ("kuze", "tetovani") and .30 < abs(c.x) < .535 and c.z < 1.3)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not beru(f)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    A_, B_ = V((.19, 0, 1.37)), V((.54, 0, 1.02))              # osa paže v klidové póze
    osa = (B_ - A_).normalized()
    for v in bm.verts:
        sg = 1 if v.co.x > 0 else -1
        p = V((abs(v.co.x), v.co.y, v.co.z))
        t = (p - A_).dot(osa) / (B_ - A_).length
        if p.x > .185 and t > .02:                             # rukáv: všude stejně tlustý, aby zakryl i vyhrnutou mikinu
            r_ = p - (A_ + osa * t * (B_ - A_).length)
            p = A_ + osa * t * (B_ - A_).length + r_.normalized() * max(r_.length + .016, .078 - .012 * t)
        else:
            s_ = V((p.x, p.y * 1.3, 0))
            p += s_.normalized() * .032 if s_.length > 1e-4 else V()
            p.z -= .012 * (p.z < .9)
        v.co = (sg * p.x, p.y, p.z)
    ix = {}
    for i, m in enumerate((VES_O, REF, BIL, BIL2, CER)):
        me.materials.append(m)
        ix[m] = i
    for f in bm.faces:
        f.material_index = 0
    trup = [f for f in bm.faces if abs(f.calc_center_median().x) < .19]
    ruce = [f for f in bm.faces if f not in set(trup)]
    pasy(bm, trup, [(V((0, 0, z)), V((0, 0, 1))) for z in (.93, .985, 1.085, 1.14)] + [(V((x, 0, 0)), V((1, 0, 0))) for x in (-.115, -.075, .075, .115)],
         lambda c: .93 < c.z < .985 or 1.085 < c.z < 1.14 or (c.z > 1.14 and .075 < abs(c.x) < .115), 1)
    os_t = lambda c: (V((abs(c.x), c.y, c.z)) - A_).dot(osa) / (B_ - A_).length
    pasy(bm, ruce, [(V((sg * (A_ + osa * u * (B_ - A_).length).x, 0, (A_ + osa * u * (B_ - A_).length).z)), V((sg * osa.x, 0, osa.z))) for sg in (1, -1) for u in (.30, .42, .66, .78)],
         lambda c: .30 < os_t(c) < .42 or .66 < os_t(c) < .78, 1)
    limec(bm, dl, body.vertex_groups["chest"].index, ((.178, .172, 1.285), (.172, .158, 1.36), (.118, .112, 1.425), (.104, .104, 1.492), (.092, .092, 1.492), (.088, .088, 1.40)), 0, 4)
    helma_tvar(bm, dl, ix, BIL, BIL2, V((0, .006, 1.772)), (.153, .150, .150), body.vertex_groups["head"].index, sklon=3)
    for x in (0,):                                             # zip
        T_ = BVHTree.FromBMesh(bm)
        zs = [.86 + .06 * i for i in range(10)]
        Lz, Pz = [], []
        for z in zs:
            h = T_.ray_cast(V((.001, -1, z)), V((0, 1, 0)))
            y = (h[0].y if h[0] else -.15) - .004
            for q, xx in ((Lz, -.008), (Pz, .008)):
                v = bm.verts.new((xx, y, z))
                v[dl][body.vertex_groups["chest" if z > 1.2 else "spine" if z > 1.02 else "hips"].index] = 1
                q.append(v)
        for i in range(len(zs) - 1):
            bm.faces.new((Lz[i], Pz[i], Pz[i + 1], Lz[i + 1])).material_index = 4
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob.parent = arm
    ob.modifiers.new("Armature", "ARMATURE").object = arm
    obrys(ob, .009)
    bez_mikiny(body, ob_)
    uloz("Pepamodl", [arm, body, ob_, ob])


def bez_mikiny(body, ob_):
    """Pod bundou není mikina (ani její obrys), aby nikde nekoukala; původní postava v models/pepamodl zůstává."""
    mik = {i for i, m in enumerate(body.data.materials) if m.name in ("mikina_seda", "mikina_zebrovani", "snurky", "kov")}
    T_ = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons])
    je = [p.material_index in mik for p in body.data.polygons]
    for o, pryc in ((ob_, lambda f: je[T_.find_nearest(f.calc_center_median())[2]]), (body, lambda f: f.material_index in mik)):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if pryc(f)], context="FACES")
        bm.to_mesh(o.data)
        bm.free()


# ============================================================================ výstroj pro kocoura: helma a vestička (nasazují se na kostru Arnymoda)
def kocour_vystroj():
    nacti("Arnymod")
    arm, body = bpy.data.objects["Arnymod_Kostra"], bpy.data.objects["Arnymod"]
    HEL, HEL2 = mat("arny_helma", "#FFC91A", rough=.35), mat("arny_helma_tm", "#C28E08")
    me = bpy.data.meshes.new("Arny_vystroj")
    ob = bpy.data.objects.new("Arny_vystroj", me)
    sc.collection.objects.link(ob)
    for g in body.vertex_groups:
        ob.vertex_groups.new(name=g.name)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    dl = bm.verts.layers.deform.verify()
    jm = [m.name for m in body.data.materials]
    vg = {g.name: g.index for g in body.vertex_groups}
    telo = {vg[n] for n in ("spine", "spine2", "chest") if n in vg}

    def beru(f):
        w = sum(sum(x for i, x in v[dl].items() if i in telo) for v in f.verts) / len(f.verts)
        return jm[f.material_index] in ("kocka_srst", "kocka_srst_tmava") and w > .55
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not beru(f)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * .010
    ix = {}
    for i, m in enumerate((VES_O, REF, HEL, HEL2)):
        me.materials.append(m)
        ix[m] = i
    ys = [v.co.y for v in bm.verts]
    y0, y1 = min(ys), max(ys)
    a, b_ = y0 + (y1 - y0) * .42, y0 + (y1 - y0) * .58
    for f in bm.faces:
        f.material_index = 0
    pasy(bm, list(bm.faces), [(V((0, y, 0)), V((0, 1, 0))) for y in (a, b_)], lambda c: a < c.y < b_, 1)
    helma_tvar(bm, dl, ix, HEL, HEL2, V((0, -.125, .452)), (.083, .088, .078), vg["head"], sklon=6)
    bm.to_mesh(me)
    bm.free()
    ob.parent = arm
    ob.modifiers.new("Armature", "ARMATURE").object = arm
    obrys(ob, .005)
    for o in (arm, body):
        for c in list(o.users_collection):
            c.objects.unlink(o)
    ob.parent = None
    ob.modifiers["Armature"].object = None
    uloz("Arny_vystroj", [ob])


# ============================================================================ pomocné tvary strojů
def profil(o, body, x0, x1, m, mb=None):
    """Deska s obrysem v rovině YZ (body po směru hodin při pohledu z +X), vytažená od x0 do x1."""
    A, B = [(x0, y, z) for y, z in body], [(x1, y, z) for y, z in body]
    o.poly(A, m).poly(B[::-1], m)
    for i in range(len(body)):
        j = (i + 1) % len(body)
        o.poly([A[i], B[i], B[j], A[j]], mb or m)
    return o


def srovnej(ob):
    """Sjednotí normály ven (profily jsou ručně zadané plochy)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


# klouby bagru (v prostoru otočné nástavby; y dopředu záporné)
B_VYL, B_NAS, B_LZI = V((-.30, -.82, 1.42)), 3.65, 1.95        # čep výložníku, délka výložníku, délka násady


def bagr():
    ob = []
    p = Obj("Bagr_podvozek")
    for sg in (1, -1):                                         # pásy: články po stadionové dráze
        X, r_, L_ = sg * .98, .40, 1.25
        dr = []
        for i in range(15):
            dr.append((-L_ + 2 * L_ * i / 15, 2 * r_ + .02, 0))
        for i in range(7):
            a = math.pi * (i + .5) / 7
            dr.append((L_ + r_ * math.sin(a), r_ + .02 + r_ * math.cos(a), -math.degrees(a)))
        for i in range(15):
            dr.append((L_ - 2 * L_ * i / 15, .02, 180))
        for i in range(7):
            a = math.pi * (i + .5) / 7
            dr.append((-L_ - r_ * math.sin(a), r_ + .02 - r_ * math.cos(a), 180 - math.degrees(a)))
        for i, (y, z, a) in enumerate(dr):
            p.box((X, y, z), (.52, .165, .055), GUMA if i % 2 else CER, rx=a)
            q = Rx(a) @ V((0, 0, .04))
            p.box((X, y + q.y, z + q.z), (.52, .03, .05), CER, rx=a)
        p.box((X, 0, r_ + .02), (.34, 2.1, .40), CER)
        for y in (-L_, L_):
            p.cyl((X - .19, y, r_ + .02), (X + .19, y, r_ + .02), .30, .30, ZLU2, 10).cyl((X + sg * .19, y, r_ + .02), (X + sg * .24, y, r_ + .02), .13, .10, CER, 8)
        for i in range(5):
            y = -.9 + .45 * i
            p.cyl((X - .2, y, .19), (X + .2, y, .19), .12, .12, OCEL, 8)
        p.box((X, 0, 2 * r_ + .085), (.44, 1.9, .05), SN1)
    p.box((0, 0, .62), (1.5, 1.1, .34), CER).cyl((0, 0, .78), (0, 0, .98), .52, .52, OCEL, 14)
    ob.append(p.done(.006))
    h = Obj("Bagr_nastavba")
    h.box((0, .35, 1.08), (2.25, 2.5, .20), CER)
    profil(h, [(.10, 1.16), (.10, 1.86), (.35, 1.98), (1.45, 1.98), (1.78, 1.80), (1.86, 1.16)], -1.12, 1.12, ZLU)     # motor a závaží
    profil(h, [(1.50, .99), (1.50, 1.62), (1.92, 1.58), (1.99, 1.35), (1.92, .99)], -1.14, 1.14, ZLU2)
    profil(h, [(-.62, 1.16), (-.62, 1.50), (.10, 1.62), (.10, 1.16)], -1.12, -.62, ZLU)                                  # skříň vpravo
    h.box((-.30, -.62, 1.36), (.36, .62, .52), CER)            # patka výložníku
    for i in range(6):
        h.box((1.125, .55 + i * .13, 1.55), (.02, .06, .40), CER)
    h.cyl((-.75, .95, 1.95), (-.75, .95, 2.42), .055, .055, CER, 8)
    h.box((0, 1.90, 1.36), (1.5, .16, .12), CER)
    for a in range(9):                                         # výstražné pruhy na závaží
        h.box((-1.0 + a * .25, 1.965, 1.12), (.11, .03, .14), SKLOT if a % 2 else BILA_, ry=28)
    profil(h, [(.36, 1.985), (.40, 2.09), (.9, 2.13), (1.42, 2.07), (1.46, 1.985)], -1.05, .98, SN1)                    # sníh na kapotě
    # kabina: vlevo (+X), sloupky, střecha, sedačka, páky
    x0, x1, y0, y1, z0, z1 = .16, 1.12, -1.02, .10, 1.18, 2.62
    for x in (x0 + .03, x1 - .03):
        h.box((x, y1 - .03, (z0 + z1) / 2), (.07, .07, z1 - z0), CER).cyl((x, y0 - .10, z0 + .02), (x, y0 + .10, z1), .038, .038, CER, 6)
        h.box((x, (y0 + y1) / 2 - .03, z0 + .04), (.07, y1 - y0 + .16, .10), ZLU).box((x, (y0 + y1) / 2 + .04, z1), (.07, y1 - y0 - .05, .07), CER)
    h.box((x1 - .03, -.42, (z0 + z1) / 2), (.06, .05, z1 - z0), CER)
    for y, z in ((y0 - .10, z0 + .04), (y0 + .10, z1), (y1 - .03, z1), (y1 - .03, z0 + .04)):
        h.box(((x0 + x1) / 2, y, z), (x1 - x0, .07, .09), CER)
    h.box(((x0 + x1) / 2, (y0 + y1) / 2 + .02, z1 + .06), (x1 - x0 + .10, y1 - y0 + .06, .08), ZLU).box(((x0 + x1) / 2, (y0 + y1) / 2 + .02, z1 + .15), (x1 - x0 + .02, y1 - y0 - .02, .12), SN1)
    h.box(((x0 + x1) / 2, y1 - .07, z0 + .28), (x1 - x0 - .1, .05, .5), ZLU2)
    h.box((.64, -.22, z0 + .22), (.46, .46, .34), CER).box((.64, -.22, z0 + .42), (.44, .44, .07), mat("st_sedak", "#3E4B66")).box((.64, .0, z0 + .72), (.44, .09, .60), mat("st_sedak", "#3E4B66"))
    h.box((.64, -.84, z0 + .20), (.60, .12, .32), CER)
    h.box((1.0, -.80, z0 + .52), (.17, .04, .24), mat("st_displej", "#7FE0FF", em=1.2), rx=-25)
    for x in (.24, 1.04):
        h.cyl((x, y0 + .02, 2.76), (x, y0 - .06, 2.75), .075, .085, CER, 10).cyl((x, y0 - .05, 2.75), (x, y0 - .075, 2.75), .066, .066, SV_B, 10)
    h.cyl((.95, -.05, 2.72), (.95, -.05, 2.80), .06, .06, CER, 8).cyl((.95, -.05, 2.80), (.95, -.05, 2.93), .055, .045, SV_O, 8)
    ob.append(srovnej(h.done(.008)))
    for i, x in enumerate((.52, .76)):                         # řídicí páky (samostatné, hýbou se s tlapkami)
        q = Obj(f"Bagr_paka{i}").cyl((0, 0, 0), (0, 0, .30), .014, .012, OCEL, 6).ball((0, 0, .32), (.035, .035, .04), CERV, 1).done()
        q.location = (x, -.55, 1.56)
        ob.append(q)
    g = Obj("Bagr_skla")
    SK = sklo_modre()
    g.poly([(x0 + .06, y0 - .10, z0 + .1), (x1 - .06, y0 - .10, z0 + .1), (x1 - .06, y0 + .10, z1 - .04), (x0 + .06, y0 + .10, z1 - .04)], SK)
    g.poly([(x1 - .02, y0 - .06, z0 + .1), (x1 - .02, y1 - .06, z0 + .1), (x1 - .02, y1 - .06, z1 - .05), (x1 - .02, y0 + .08, z1 - .05)], SK)
    ob.append(g.done())
    # výložník: lomený nosník od čepu (0,0) k (−B_NAS, 0); místní osy: dopředu −Y
    v = Obj("Bagr_vyloznik")
    profil(v, [(.16, -.16), (.16, .16), (-.55, .42), (-1.75, .86), (-2.15, .84), (-B_NAS - .10, .12), (-B_NAS - .10, -.12), (-2.1, .40), (-1.7, .42), (-.5, .02)], -.135, .135, ZLU, ZLU2)
    v.cyl((-.20, 0, 0), (.20, 0, 0), .10, .10, OCEL, 10).cyl((-.19, -B_NAS, 0), (.19, -B_NAS, 0), .09, .09, OCEL, 10)
    v.box((0, -1.93, .98), (.20, .46, .14), ZLU2)
    v.box((0, -1.15, .73), (.24, 1.0, .07), SN1, rx=-20)
    v.cyl((.19, -1.70, .60), (.19, -1.80, .55), .07, .08, CER, 8).cyl((.19, -1.79, .555), (.19, -1.815, .54), .062, .062, SV_B, 8)
    ob.append(srovnej(v.done(.008)))
    # násada: čep v počátku, dopředu −Y ke lžíci, dozadu páka pro válec
    n_ = Obj("Bagr_nasada")
    profil(n_, [(.62, .10), (.62, .30), (.05, .30), (-.55, .20), (-B_LZI - .07, .09), (-B_LZI - .07, -.09), (-.4, -.16), (.1, -.14)], -.11, .11, ZLU, ZLU2)
    n_.cyl((-.16, -B_LZI, 0), (.16, -B_LZI, 0), .07, .07, OCEL, 8).cyl((-.15, .55, .2), (.15, .55, .2), .06, .06, OCEL, 8).cyl((-.15, -.35, .27), (.15, -.35, .27), .05, .05, OCEL, 8)
    ob.append(srovnej(n_.done(.006)))
    # lžíce: čep v počátku, otevřená k −Y (zuby míří dolů a dopředu)
    l = Obj("Bagr_lzice")
    pr = [(.02, .10), (.24, .02), (.40, -.24), (.36, -.56), (.14, -.80), (-.16, -.90), (-.62, -.86)]
    S_ = .46
    for i in range(len(pr) - 1):
        (a, b), (c, d) = pr[i], pr[i + 1]
        dl_ = math.hypot(c - a, d - b)
        l.box((0, (a + c) / 2, (b + d) / 2), (2 * S_, dl_ + .02, .045), CER if i < 5 else OCEL, rx=math.degrees(math.atan2(d - b, c - a)))
    bk = pr + [(-.34, -.20), (-.12, .06)]
    for x in (-S_, S_):
        profil(l, bk, x - .02, x + .02, CER)
    for i in range(5):
        l.box((-.38 + i * .19, -.72, -.862), (.09, .24, .055), OCEL, rx=4)
    l.box((-.10, .0, .06), (.05, .26, .24), OCEL).box((.10, .0, .06), (.05, .26, .24), OCEL)
    l = l.done(.006)
    s = Obj("Bagr_naklad")                                     # sníh ve lžíci
    for q, r_ in (((0, -.10, -.42), (.43, .40, .40)), ((.12, -.24, -.30), (.30, .28, .28)), ((-.18, -.22, -.26), (.26, .24, .26)), ((.02, -.06, -.12), (.28, .22, .22))):
        s.ball(q, r_, SN1 if q[0] >= 0 else SN2, 2)
    s = s.done()
    for w in s.data.vertices:
        w.co += V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * .018
    for q in (l, s):                                           # podkopová lžíce je otevřená ke stroji
        for w in q.data.vertices:
            w.co.y *= -1
        ob.append(srovnej(q))
    for i, (n__, l_, r_) in enumerate((("vyl0", 1.05, .065), ("vyl1", 1.05, .065), ("nas", 1.0, .06), ("lzi", .85, .05))):       # hydraulické válce: počátek v čepu, míří k +Z
        ob.append(Obj(f"Bagr_valec_{n__}").cyl((0, 0, 0), (0, 0, l_), r_, r_, ZLU2 if i < 2 else CER, 8).cyl((0, 0, l_ - .05), (0, 0, l_ + .03), r_ * 1.15, r_ * 1.15, CER, 8).done())
        ob.append(Obj(f"Bagr_pist_{n__}").cyl((0, 0, 0), (0, 0, l_ + .1), r_ * .5, r_ * .5, OCEL, 8).done())
    for o in ob:
        if not o.name.startswith(("Bagr_skla", "Bagr_naklad", "Bagr_pist")):
            obrys(o, .010)
    ob.append(napis("Bagr_napis", "ARNY 160", .20, (-1.137, .95, 1.62), CER, (90, 0, -90)))
    ob.append(napis("Bagr_napis2", "ARNY 160", .20, (1.137, 1.12, 1.80), CER, (90, 0, 90)))
    uloz("Bagr", ob)


def sklo_modre():
    m = bpy.data.materials.get("st_sklo") or bpy.data.materials.new("st_sklo")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tr, gl, mx, fr, out = (nt.nodes.new("ShaderNode" + n) for n in ("BsdfTransparent", "BsdfGlossy", "MixShader", "Fresnel", "OutputMaterial"))
    tr.inputs[0].default_value = srgb("#D8ECF5")
    gl.inputs[0].default_value, gl.inputs["Roughness"].default_value = (1, 1, 1, 1), .03
    fr.inputs[0].default_value = 1.35
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


# ============================================================================ věžový jeřáb
def jerab():
    """Příhradová věž, otočný výložník s protizávažím, táhla, kočka s hákem. Věž 24 m, výložník 21 m k −Y."""
    CE, CE2 = mat("jer_cervena", "#D2452F"), mat("jer_bila", "#E6E3E0")
    v = Obj("Jerab_vez")
    a = .75
    v.box((0, 0, .3), (4.2, 4.2, .6), mat("st_beton", "#8D94A3")).box((0, 0, .64), (4.3, 4.3, .12), SN1)
    for j in range(12):
        z0, z1, m = .6 + j * 2, .6 + (j + 1) * 2, CE if j % 4 != 3 else CE2
        for x in (-a, a):
            for y in (-a, a):
                v.box((x, y, (z0 + z1) / 2), (.15, .15, 2), m)
        for i, (p, q) in enumerate((((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a)))):
            v.cyl((*p, z0), (*q, z0), .05, .05, m, 4).cyl((*(p if (j + i) % 2 else q), z0), (*(q if (j + i) % 2 else p), z1), .05, .05, m, 4)
    z = 24.6
    o = Obj("Jerab_vyloznik")                                  # počátek v ose otáčení, výška 0 = otoč
    o.cyl((0, 0, -.1), (0, 0, .3), 1.05, 1.05, CER, 14).box((0, 0, .5), (1.7, 1.7, .4), CE)
    for x in (-.5, .5):
        o.cyl((x, .5, .6), (0, .1, 5.2), .08, .06, CE, 4).cyl((x, -.5, .6), (0, .1, 5.2), .08, .06, CE, 4)
    o.box((1.35, -.35, 1.15), (1.15, 1.5, 1.5), CE2).box((1.35, -1.105, 1.35), (.95, .03, .8), mat("jer_okno", "#FFD98C", em=1.6)).box((1.93, -.35, 1.35), (.03, 1.1, .8), mat("jer_okno", "#FFD98C", em=1.6)).box((1.35, -.35, 1.98), (1.25, 1.6, .16), SN1)
    L_, w, h_ = 21., .55, 1.15
    n_ = 14
    for i in range(n_):
        y0, y1 = -.8 - (L_ - .8) * i / n_, -.8 - (L_ - .8) * (i + 1) / n_
        ym, m = (y0 + y1) / 2, CE if i % 4 != 3 else CE2
        o.cyl((0, y0, .7 + h_), (0, y1, .7 + h_), .06, .06, m, 4)
        for x in (-w, w):
            o.cyl((x, y0, .7), (x, y1, .7), .06, .06, m, 4).cyl((x, y0, .7), (0, ym, .7 + h_), .035, .035, m, 4).cyl((0, ym, .7 + h_), (x, y1, .7), .035, .035, m, 4)
        o.cyl((-w, y0, .7), (w, y0, .7), .035, .035, m, 4)
    for i in range(4):                                         # protivýložník
        y0, y1 = .8 + 1.6 * i, .8 + 1.6 * (i + 1)
        for x in (-w, w):
            o.cyl((x, y0, .7), (x, y1, .7), .08, .08, CE, 4)
        o.cyl((-w, y0, .7), (w, y1, .7), .04, .04, CE, 4).box((0, (y0 + y1) / 2, .76), (.9, 1.5, .04), CER)
    for i in range(3):
        o.box((0, 5.2 + i * .62, .15), (1.25, .54, 1.7), mat("st_beton", "#8D94A3"))
    for y, zz in ((-8.5, .7 + h_), (-16.5, .7 + h_), (6.6, .8)):
        o.cyl((0, .1, 5.2), (0, y, zz), .03, .03, CER, 4)
    for p in ((0, .1, 5.32), (0, -L_ - .05, .7 + h_ + .05), (0, 7.2, 1.1)):
        o.ball(p, (.17, .17, .17), SV_C, 1)
    for i in range(0, 10):                                     # světelný řetěz podél výložníku
        o.ball((0, -2.2 - i * 2, .60), (.075, .075, .075), SV_B, 1)
    o.box((0, -9.7, .62), (.9, .8, .16), CER)
    o = o.done()
    o.location.z = z
    h = Obj("Jerab_hak").cyl((-.12, 0, 0), (-.12, 0, -9), .018, .018, CER, 4).cyl((.12, 0, 0), (.12, 0, -9), .018, .018, CER, 4).box((0, 0, -9.2), (.34, .22, .5), ZLU).cyl((0, 0, -9.45), (0, 0, -9.7), .05, .05, OCEL, 6)
    for sx in (-.55, .55):
        for sy in (-.45, .45):
            h.cyl((0, 0, -9.7), (sx, sy, -10.9), .014, .014, CER, 4)
    h.box((0, 0, -11.0), (1.3, 1.1, .12), mat("st_paleta", "#A9805A"))
    for i in range(4):
        h.box((0, 0, -11.35 + .22 * i - .22), (1.15, .95, .20), mat(f"st_cihla{i % 2}", ("#B5573C", "#9C4632")[i % 2]))
    h.box((0, 0, -10.62), (1.2, 1.0, .10), SN1)
    h = h.done()
    h.location = (0, -9.7, z + .55)
    uloz("Jerab", [v.done(), o, h])


# ============================================================================ popelářské auto
def popelar():
    """Kabina, lisovací nástavba se zkosenou zádí, násypka, stupačky, majáky; podle modelu Garbage Truck z Objaverse a pražských vozů."""
    OR, OR2, KAB = mat("pop_oranz", "#F0751C", rough=.45), mat("pop_oranz_tm", "#B9500F", rough=.5), mat("pop_kabina", "#F4F1EA", rough=.4)
    ob = []
    a = Obj("Popelar")
    a.box((0, .3, .78), (.9, 6.4, .26), CER)
    profil(a, [(-3.55, .55), (-3.60, 1.35), (-3.40, 2.55), (-3.2, 2.68), (-2.05, 2.68), (-2.0, .55)], -1.16, 1.16, KAB)
    a.box((0, -3.56, .62), (2.36, .18, .34), CER).box((0, -3.63, 1.10), (1.5, .05, .22), CER)
    a.poly([(-1.02, -3.598, 1.45), (1.02, -3.598, 1.45), (1.02, -3.415, 2.46), (-1.02, -3.415, 2.46)], SKLOT)
    for sg in (1, -1):
        a.box((sg * 1.165, -2.85, 1.95), (.03, .78, .72), SKLOT).box((sg * 1.165, -2.85, 1.30), (.02, .9, .06), OR).box((sg * 1.42, -3.45, 1.95), (.08, .10, .46), CER).box((sg * 1.27, -3.45, 2.12), (.28, .04, .04), CER)
        a.cyl((sg * .92, -3.63, .86), (sg * .92, -3.66, .86), .13, .13, SV_B, 10)
    profil(a, [(-1.85, .98), (-1.85, 2.82), (-1.6, 2.95), (2.15, 2.95), (2.15, .98)], -1.2, 1.2, OR)             # nástavba
    for y in (-1.3, -.55, .2, .95, 1.7):
        for sg in (1, -1):
            a.box((sg * 1.215, y, 1.95), (.05, .09, 1.86), OR2)
    for sg in (1, -1):
        a.box((sg * 1.222, .15, 1.42), (.03, 3.9, .20), REF)
    a.box((0, .15, 3.02), (2.2, 3.6, .14), SN1)
    # záď: zkosená, dole násypka
    zad = [(2.15, .62), (2.15, 2.98), (2.62, 2.92), (3.30, 2.28), (3.42, 1.72), (3.42, 1.60), (2.85, 1.60), (2.62, 1.30), (2.70, .98), (3.42, 1.02), (3.46, .90), (3.30, .62)]
    for sg in (1, -1):
        profil(a, zad[:5] + [(3.42, 1.02), (3.46, .90), (3.30, .62)], sg * 1.24 - .06, sg * 1.24 + .06, OR)                  # bočnice
    for (y0, z0), (y1, z1) in (((2.15, 2.98), (2.62, 2.92)), ((2.62, 2.92), (3.30, 2.28)), ((3.30, 2.28), (3.42, 1.70))):
        d = math.hypot(y1 - y0, z1 - z0)
        a.box((0, (y0 + y1) / 2, (z0 + z1) / 2), (2.4, d + .03, .07), OR, rx=math.degrees(math.atan2(z1 - z0, y1 - y0)))
    a.box((0, 2.35, 1.6), (2.36, .06, 2.2), SKLOT).box((0, 2.9, .72), (2.36, 1.1, .12), CER).box((0, 2.62, .9), (2.3, .6, .3), SKLOT)        # vnitřek násypky
    a.box((0, 3.44, .84), (2.46, .10, .40), CER)
    for i in range(13):                                        # černo-žluté pruhy na nárazníku
        a.box((-1.14 + i * .19, 3.50, .84), (.085, .02, .40), ZLU, ry=25)
    a.box((0, 3.45, 1.07), (2.4, .14, .06), OCEL)
    for i in range(9):                                         # hřeben vyklápěče
        a.box((-.96 + i * .24, 3.56, 1.10), (.05, .12, .12), OCEL)
    for sg in (1, -1):
        a.box((sg * 1.0, 3.66, .50), (.50, .34, .05), OCEL).box((sg * 1.0, 3.66, .46), (.42, .28, .04), CER)                # stupačky
        for x in (.80, 1.20):
            a.box((sg * x, 3.50, .62), (.05, .06, .30), CER)
        a.cyl((sg * 1.34, 3.40, 1.25), (sg * 1.34, 3.40, 1.95), .022, .022, ZLU, 6)
        for zz, m in ((1.98, SV_C), (1.80, SV_O), (2.40, SV_C)):
            y = 3.42 if zz < 2 else 3.25
            a.box((sg * 1.06, y + .05, zz), (.20, .05, .13), m)
        a.cyl((sg * .95, 2.42, 2.98), (sg * .95, 2.42, 3.05), .11, .11, CER, 10).cyl((sg * .95, 2.42, 3.05), (sg * .95, 2.42, 3.26), .095, .075, SV_O, 10)
        a.cyl((sg * .95, -2.7, 2.68), (sg * .95, -2.7, 2.75), .11, .11, CER, 10).cyl((sg * .95, -2.7, 2.75), (sg * .95, -2.7, 2.95), .095, .075, SV_O, 10)
        for y, dv in ((-2.75, 0), (1.05, .17), (2.0, .17)):
            a.cyl((sg * (.92 - dv), y, .50), (sg * 1.18, y, .50), .50, .50, GUMA, 14).cyl((sg * 1.18, y, .50), (sg * 1.20, y, .50), .27, .24, OCEL, 10)
            a.box((sg * 1.05, y, 1.06), (.34, 1.14, .05), CER)
    for i, (x, zz, r_) in enumerate(((-.72, 1.02, .30), (.05, 1.05, .34), (.75, 1.0, .29), (-.35, 1.36, .26), (.45, 1.40, .25))):        # pytle v násypce
        a.ball((x, 2.95, zz + .10), (r_, r_ * .8, r_ * .85), mat(f"pop_pytel{i % 2}", ("#2A2D37", "#39404F")[i % 2], rough=.35), 2)
        a.cyl((x, 2.98, zz + .10 + r_ * .78), (x + .03, 2.98, zz + .10 + r_ * 1.15), .035, .07, mat(f"pop_pytel{i % 2}", "#2A2D37", rough=.35), 6)
    ob.append(srovnej(a.done(.006)))
    k_ = Obj("Popelar_klapka")                                 # lisovací deska: vyjíždí a zajíždí v násypce
    k_.box((0, 0, 0), (2.28, .10, .62), OCEL).box((0, .06, -.24), (2.28, .05, .12), ZLU)
    k_ = k_.done(.006)
    k_.location = (0, 3.10, 1.92)
    ob.append(k_)
    for o in ob:
        obrys(o, .012)
    for n_, txt, v_, loc, rot, m in (("Popelar_n1", "SVOZ ODPADU", .235, (0, 3.02, 2.62), (43.5, 0, 180), BILA_), ("Popelar_n2", "ODPAD", .62, (1.245, .2, 2.12), (90, 0, 90), BILA_),
                                     ("Popelar_n3", "ODPAD", .62, (-1.245, .2, 2.12), (90, 0, -90), BILA_), ("Popelar_n4", "CO JEEEE", .205, (.0, 3.535, .60), (90, 0, 180), mat("spz_pismo", "#14161C"))):
        ob.append(napis(n_, txt, v_, loc, m, rot))
    z = Obj("Popelar_znacka").box((0, 3.505, .60), (1.24, .03, .29), CER).box((0, 3.515, .60), (1.19, .03, .245), mat("spz_bila", "#F3F5F9", em=.25)).box((.555, 3.518, .60), (.08, .03, .245), mat("spz_modra", "#1F4FB0", em=.2)).done()          # česká SPZ s modrým proužkem
    ob.append(z)
    pt = Obj("Pytel").ball((0, 0, 0), (.34, .30, .32), mat("pop_pytel0", "#2A2D37", rough=.35), 2).cyl((0, 0, .27), (.03, 0, .42), .04, .09, mat("pop_pytel0", "#2A2D37", rough=.35), 7).done()
    for w in pt.data.vertices:
        w.co *= 1 + random.uniform(-.06, .06)
    obrys(pt, .010)
    ob.append(pt)
    uloz("Popelar", ob)


if __name__ == "__main__":
    co = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["jardamodl", "pepamodl", "kocour_vystroj", "bagr", "jerab", "popelar"]
    for j_ in co:
        for o_ in list(bpy.data.objects):
            bpy.data.objects.remove(o_)
        for c_ in list(bpy.data.collections):
            bpy.data.collections.remove(c_)
        if j_ in ("bagr", "jerab", "popelar"):
            obrys_material()
        globals()[j_]()
        print("HOTOVO", j_, flush=True)
