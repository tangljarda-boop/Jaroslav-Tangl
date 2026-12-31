"""
Projíždějící auta pro film „Ujíždí mi autobus!“: Octavia I, II, III RS, Superb III, BMW E46, E60, E92 a pekařská dodávka. Low-poly, s kostrou.
Tvar karoserie a obrysy světel, oken, masek a dveří (bus_auta.json) jsou naměřené z volných 3D modelů a doladěné podle fotek; síť, kola, vnitřek i materiály jsou vlastní.
Uloží postavy/<jméno>/<jméno>.blend a .glb.     Spuštění:  blender -b --factory-startup -P bus_auta.py -- Auto_e46 …
Osy: jede se k −Y, vpravo je −X, metry. Obrysy jsou v rovinách pohledů: P(ředek) x, z · Z(áď) x, z · B(ok) s, z · S(hora) x, s · N, M = levý přední a zadní roh pod 40°; s = vzdálenost od předku.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus_modely import *            # noqa: E402,F403 – kostra, text, uloz, jadro3d
from bus_modely import sklo, obrys_material          # noqa: E402

DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bus_auta.json")))
C4, S4 = math.cos(rad(40)), math.sin(rad(40))
O_ = dict


# ============================================================================ rovinná geometrie
def uvnitr(P):
    def f(a, b):
        s = False
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            if (y0 > b) != (y1 > b) and a < x0 + (b - y0) * (x1 - x0) / (y1 - y0):
                s = not s
        return s
    return f


def vzdal(P, a, b):
    """Vzdálenost bodu od lomené čáry."""
    m = 9.
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = max(0, min(1, ((a - x0) * dx + (b - y0) * dy) / (dx * dx + dy * dy + 1e-12)))
        m = min(m, math.hypot(a - x0 - t * dx, b - y0 - t * dy))
    return m


def zuz(P, d):
    """Mnohoúhelník zúžený o d (záporné = rozšířený); hrana na ose vozu zůstane na ose."""
    P = [tuple(p) for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]
    sg = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else -1
    H = []
    for a, b in zip(P, P[1:] + P[:1]):
        u = V((b[0] - a[0], b[1] - a[1])).normalized()
        q = 0 if abs(a[0]) < .006 and abs(b[0]) < .006 else d
        H.append((V(a) + V((-u.y, u.x)) * sg * q, u))
    R = []
    for (p, u), (q, w) in zip(H[-1:] + H[:-1], H):
        D = u.x * w.y - u.y * w.x
        t = ((q - p).x * w.y - (q - p).y * w.x) / D if abs(D) > .05 else 0
        R.append(tuple(p + u * t) if abs(D) > .05 else tuple(q))
    return R


def orez(P, a0, a1, b0, b1):
    """Mnohoúhelník oříznutý do obdélníku."""
    for i, m, sg in ((0, a0, 1), (0, a1, -1), (1, b0, 1), (1, b1, -1)):
        R = []
        for p, q in zip(P, P[1:] + P[:1]):
            fp, fq = (p[i] - m) * sg, (q[i] - m) * sg
            if fp >= 0:
                R.append(p)
            if (fp >= 0) != (fq >= 0):
                w = fp / (fp - fq)
                R.append((p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w))
        P = R
    return P


def pruseky(P, p, u):
    """Úseky přímky p + t·u uvnitř mnohoúhelníku."""
    T = []
    for a, b in zip(P, P[1:] + P[:1]):
        fa, fb = ((q[0] - p[0]) * u[1] - (q[1] - p[1]) * u[0] for q in (a, b))
        if (fa > 0) != (fb > 0):
            w = fa / (fa - fb)
            T.append((a[0] + (b[0] - a[0]) * w - p[0]) * u[0] + (a[1] + (b[1] - a[1]) * w - p[1]) * u[1])
    T.sort()
    return list(zip(T[::2], T[1::2]))


# ============================================================================ karoserie: naměřená síť a „nůž“, který do ní vyřezává obrysy
class Karoserie:
    """Levá půlka pláště. Plošky se rozříznou přesně podle obrysu a dostanou číslo dílu; díl se pak dá zapustit, vysunout nebo zasklít."""

    def __init__(k, sit, L, naraznik=None):
        k.L, k.bm, k.jm = L, bmesh.new(), ["lak"]
        k.dil = k.bm.faces.layers.int.new("dil")
        for S in (sit, naraznik or []):
            H = [[k.bm.verts.new((x, y - L / 2, z)) for x, y, z in r_] for r_ in S]
            for a, b in zip(H, H[1:]):
                for i in range(len(a) - 1):
                    q = [a[i], b[i], b[i + 1], a[i + 1]]
                    for t in ((0, 1, 2), (0, 2, 3)) if (q[0].co - q[2].co).length < (q[1].co - q[3].co).length else ((0, 1, 3), (1, 2, 3)):
                        p = [q[j] for j in t]
                        if (p[1].co - p[0].co).cross(p[2].co - p[0].co).length > 2e-6:
                            k.bm.faces.new(p)
        bmesh.ops.remove_doubles(k.bm, verts=k.bm.verts, dist=1e-4)
        k.bm.normal_update()
        k.strom, h = BVHTree.FromBMesh(k.bm), L / 2
        dole = [r_[0] for r_ in sit]                              # body spodního okraje; nad samostatným nárazníkem je místo okraje spára
        if naraznik:
            dole = [p for p in dole if p[1] > naraznik[-1][-1][1] + .002] + [r_[0] for r_ in naraznik] + naraznik[-1]
        k.spodni = {(round(x, 3), round(y - h, 3), round(z, 3)) for x, y, z in dole}
        k.P = {q: tuple(map(V, w)) for q, w in {"P": ((0, -h, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), "Z": ((0, h, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)),
               "B": ((0, -h, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), "S": ((0, -h, 0), (1, 0, 0), (0, 1, 0), (0, 0, -1)),
               "N": ((0, .8 - h, 0), (C4, S4, 0), (0, 0, 1), (-S4, C4, 0)), "M": ((0, h - .8, 0), (C4, -S4, 0), (0, 0, 1), (-S4, -C4, 0))}.items()}

    def bod(k, q, a, b, odsun=0.):
        """Bod povrchu pod souřadnicí (a, b) pohledu q, posunutý o odsun proti pohledu (ven z vozu)."""
        o, ua, ub, d = k.P[q]
        h = k.strom.ray_cast(o + ua * a + ub * b - d * 5, d)
        assert h[0] is not None, (q, a, b)
        return h[0] - d * odsun

    def rezni(k, q, cary, kraj=.003):
        o, ua, ub, d = k.P[q]
        rozs = lambda A: (min(p[0] for p in A), max(p[0] for p in A), min(p[1] for p in A), max(p[1] for p in A))
        mimo = lambda x, y: x[1] < y[0] - kraj or y[1] < x[0] - kraj or x[3] < y[2] - kraj or y[3] < x[2] - kraj
        ram = lambda f: rozs([((v.co - o).dot(ua), (v.co - o).dot(ub)) for v in f.verts])
        W, R = rozs([p for c in cary for p in c]), {}
        for f in k.bm.faces:
            if f.normal.dot(d) < -.04:
                b = ram(f)
                if not mimo(b, W):
                    R[f] = b
        for p0, p1 in cary:
            u = V((p1[0] - p0[0], p1[1] - p0[1]))
            if u.length < 1e-5:
                continue
            F = [f for f, b in R.items() if not mimo(b, rozs([p0, p1]))]
            if not F:
                continue
            g = F + list({e for f in F for e in f.edges}) + list({v for f in F for v in f.verts})
            x = bmesh.ops.bisect_plane(k.bm, geom=g, plane_co=o + ua * p0[0] + ub * p0[1], plane_no=(ua * u.x + ub * u.y).cross(d).normalized(), dist=2e-5)
            for f in x["geom"]:
                if isinstance(f, bmesh.types.BMFace):
                    f.normal_update()
                    R[f] = ram(f)

    def cislo(k, jm):
        if jm not in k.jm:
            k.jm.append(jm)
        return k.jm.index(jm)

    def oznac(k, q, jm, test):
        o, ua, ub, d = k.P[q]
        i, n = k.cislo(jm), 0
        for f in k.bm.faces:
            if f.normal.dot(d) < -.04:
                c = f.calc_center_median()
                if test((c - o).dot(ua), (c - o).dot(ub)):
                    h = k.strom.ray_cast(c - d * 9, d)
                    if h[0] is not None and (h[0] - c).length < .02:
                        f[k.dil] = i
                        n += 1
        assert n, (jm, "obrys nic nevyřízl")

    def vyrez(k, q, P, jm):
        k.rezni(q, list(zip(P, P[1:] + P[:1])))
        k.oznac(q, jm, uvnitr(P))

    def cara(k, q, P, w=.008, jm="spara"):
        """Tenký pásek (spára dveří, hrana kapoty) podél lomené čáry."""
        P, C = [(0., p[1]) if q in "PZS" and abs(p[0]) < .03 else tuple(p) for p in P], []      # spáry přes celý vůz se na ose potkají
        for i, (a, b) in enumerate(zip(P, P[1:])):
            a, b = V(a), V(b)
            u = (b - a).normalized()
            n = V((-u.y, u.x)) * w / 2
            C += [(a + n, b + n), (a - n, b - n)] + [(a + n, a - n)] * (i == 0) + [(b + n, b - n)] * (i == len(P) - 2)
        k.rezni(q, C, .001)
        k.oznac(q, jm, lambda a, b: vzdal(P, a, b) < w / 2)

    def pruh(k, z0, z1, jm, y0, y1):
        """Vodorovný pás laku mezi výškami z0, z1 a polohami y0, y1: lišta nárazníku nebo černý spodek."""
        for o_, n in (((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1)), ((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, 1, 0))):
            F = [f for f in k.bm.faces if min(v.co.z for v in f.verts) < z1 and max(v.co.z for v in f.verts) > z0 and min(v.co.y for v in f.verts) < y1 and max(v.co.y for v in f.verts) > y0]
            bmesh.ops.bisect_plane(k.bm, geom=F + list({e for f in F for e in f.edges}) + list({v for f in F for v in f.verts}), plane_co=o_, plane_no=n, dist=2e-5)
        i, n = k.cislo(jm), 0
        for f in k.bm.faces:
            c = f.calc_center_median()
            if z0 < c.z < z1 and y0 < c.y < y1 and f[k.dil] == 0:
                f[k.dil], n = i, n + 1
        assert n, (jm, "pás nic nenašel")

    def posun(k, jmena, vek, stena, kryt=None):
        """Díly posune o vek (dovnitř = prohlubeň, ven = lišta; může to být i funkce bod → bod) a obvod zavře stěnou; kryt = na původním místě zůstane sklo {díl: kryt}."""
        C, kam = {k.cislo(j) for j in jmena}, vek if callable(vek) else lambda p: p + V(vek)
        F = [f for f in k.bm.faces if f[k.dil] in C]
        assert F, jmena
        W, st, novy = set(F), k.cislo(stena), {}
        for f in F:
            for v in f.verts:
                if v not in novy:
                    novy[v] = k.bm.verts.new(kam(v.co))
        okraj = [(lo.vert, lo.link_loop_next.vert) for f in F for lo in f.loops if sum(g in W for g in lo.edge.link_faces) == 1]
        for f in F:
            g = k.bm.faces.new([novy[v] for v in f.verts])
            g[k.dil] = f[k.dil]
            if kryt:
                f[k.dil] = k.cislo(kryt[k.jm[f[k.dil]]])
        for a, b in okraj:
            if abs(a.co.x) > 2e-4 or abs(b.co.x) > 2e-4:
                k.bm.faces.new([a, b, novy[b], novy[a]])[k.dil] = st
        if not kryt:
            bmesh.ops.delete(k.bm, geom=F, context="FACES")
        k.bm.normal_update()

    def lem(k, cf, Rf, cr, Rr, dovn=.40):
        """Spodní okraj se ohne dovnitř, v podbězích hluboko ke kolu."""
        h, st, pod = k.L / 2, k.cislo("spodek"), k.cislo("podbeh")
        E = [e for e in k.bm.edges if len(e.link_faces) == 1 and all((round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3)) in k.spodni for v in e.verts)]
        novy = {}
        for e in E:
            a, b = e.verts
            y = (a.co.y + b.co.y) / 2 + h
            obl = any(abs(y - c) < R + .006 for c, R in ((cf, Rf), (cr, Rr)))
            for v in (a, b):
                if (v, obl) not in novy:
                    novy[v, obl] = k.bm.verts.new((dovn, v.co.y, v.co.z) if obl else (v.co.x * .90, v.co.y * .985, v.co.z + .004))
            k.bm.faces.new([a, b, novy[b, obl], novy[a, obl]])[k.dil] = pod if obl else st

    def hotovo(k, N, M):
        """Zrcadlí půlku, sešije osu a přiřadí materiály dílům."""
        zrcadli(k.bm)
        me = bpy.data.meshes.new(N)
        pouzite = sorted({f[k.dil] for f in k.bm.faces})
        for i, c in enumerate(pouzite):
            me.materials.append(M[k.jm[c]])
        for f in k.bm.faces:
            f.material_index = pouzite.index(f[k.dil])
        k.bm.to_mesh(me)
        o = bpy.data.objects.new(N, me)
        sc.collection.objects.link(o)
        # tmavý obrys jako u postav: vnější povrch o kousek dál, plošky obrácené dovnitř; okna zůstanou volná
        ven = {k.jm.index(j) for j in k.jm if j in ("lak", "spara", "ram", "ram_chrom", "kryt", "kryt_c", "strecha", "plast", "nika", "klika", "lista", "lista_c", "zdobeni")}
        bmesh.ops.delete(k.bm, geom=[f for f in k.bm.faces if f[k.dil] not in ven], context="FACES")
        k.bm.normal_update()
        for v, n in [(v, v.normal.copy()) for v in k.bm.verts]:
            v.co += n * .006
        bmesh.ops.reverse_faces(k.bm, faces=k.bm.faces)
        for f in k.bm.faces:
            f.material_index = 0
        mo = bpy.data.meshes.new(N + "_obrys")
        mo.materials.append(bpy.data.materials["obrys"])
        k.bm.to_mesh(mo)
        O = bpy.data.objects.new(N + "_obrys", mo)
        sc.collection.objects.link(O)
        return o, O


def zrcadli(bm):
    g = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
    for v in g:
        if isinstance(v, bmesh.types.BMVert):
            v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=[f for f in g if isinstance(f, bmesh.types.BMFace)])
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < 1e-4], dist=1e-4)


# ============================================================================ materiály
def _uzly(m):
    """Zkratky pro stavbu uzlů: n(typ, vstupy…) a matematika."""
    nt = m.node_tree
    L = nt.links.new

    def dej(s, v):
        L(v, s) if isinstance(v, bpy.types.NodeSocket) else setattr(s, "default_value", v)

    def n(typ, *vst, **kw):
        x = nt.nodes.new("ShaderNode" + typ)
        for a, v in kw.items():
            setattr(x, a, v)
        for i, v in enumerate(vst):
            if v is not None:
                dej(x.inputs[i], v)
        return x

    def ma(op, *v):
        return n("Math", *v, operation=op).outputs[0]
    return nt, L, dej, n, ma


def mix_barva(n, dej, f, a, b):
    x = n("Mix", data_type="RGBA")
    S = {s.identifier: s for s in x.inputs}
    dej(S["Factor_Float"], f), dej(S["A_Color"], a), dej(S["B_Color"], b)
    return next(s for s in x.outputs if s.identifier == "Result_Color")


def lak(N, hexc, kov=.40, sul=.6, snih=0.):
    """Metalíza s bezbarvým lakem: barva se láme podle úhlu, dole posypová sůl a cákance, nahoře zbytky sněhu; zevnitř tmavé čalounění."""
    m = mat(N.lower() + "_lak", hexc, .30, metal=kov)
    nt, L, dej, n, ma = _uzly(m)
    b, zakl = bsdf(m), srgb(hexc)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
    b.inputs["Specular IOR Level"].default_value, b.inputs["Coat Roughness"].default_value = .5, .05
    ge, tc = n("NewGeometry"), n("TexCoord").outputs["Object"]
    z = n("SeparateXYZ", tc).outputs[2]
    fl = n("LayerWeight", .45).outputs["Facing"]
    ziv = n("TexNoise", tc, None, 160., 1.).outputs[0]                          # jemné zrno metalízy
    svetla, tmava = [min(1, c * 1.22 + .012) for c in zakl[:3]] + [1], [c * .50 for c in zakl[:3]] + [1]
    barva = mix_barva(n, dej, ma("ADD", ma("MULTIPLY", fl, .85), ma("MULTIPLY", ma("SUBTRACT", ziv, .5), .55)), svetla, tmava)
    tah = n("Mapping", tc)
    tah.inputs["Scale"].default_value = (2.2, 1.1, 3.4)
    su, zr = n("TexNoise", tah.outputs[0], None, 2.2, 4.).outputs[0], n("TexNoise", tc, None, 34., 1.).outputs[0]
    zdola = ma("MULTIPLY", ma("SUBTRACT", ma("ADD", .30, ma("MULTIPLY", su, .46)), z), 4.2)                                      # závoj od prahů nahoru
    cak = ma("MULTIPLY", ma("GREATER_THAN", zr, .64), ma("MULTIPLY", ma("SUBTRACT", .82, z), 1.1))                                # cákance
    f = ma("MULTIPLY", n("Clamp", ma("MAXIMUM", zdola, cak)).outputs[0], sul)
    barva = mix_barva(n, dej, f, barva, srgb("#9B9389"))
    if snih:
        nz = n("SeparateXYZ", ge.outputs["True Normal"]).outputs[2]
        sn = n("Clamp", ma("MULTIPLY", ma("SUBTRACT", ma("ADD", ma("MULTIPLY", nz, .9), ma("MULTIPLY", su, 1.1)), 1.62 - .35 * snih), 9.)).outputs[0]
        sn = ma("MULTIPLY", sn, ma("GREATER_THAN", z, .62))
        barva, f = mix_barva(n, dej, sn, barva, srgb("#EEF3FA")), ma("MAXIMUM", f, sn)
    L(barva, b.inputs["Base Color"])
    zbyt = ma("SUBTRACT", 1., f)
    dej(b.inputs["Roughness"], ma("ADD", .26, ma("MULTIPLY", f, .60))), dej(b.inputs["Metallic"], ma("MULTIPLY", zbyt, kov)), dej(b.inputs["Coat Weight"], ma("MULTIPLY", zbyt, .85))
    mx = n("MixShader", ge.outputs["Backfacing"], b.outputs[0], n("BsdfDiffuse", srgb("#24272E")).outputs[0])
    L(mx.outputs[0], out.inputs[0])
    return m


def sklo_vozu(jm, prusvit, okraj="#7F97BC", sila=.0, lesk=.04):
    m = sklo(jm, okraj, sila, lesk)
    next(x for x in m.node_tree.nodes if x.type == "BSDF_TRANSPARENT").inputs[0].default_value = srgb(prusvit)
    return m


def svit(jm, hexc, sila, okraj=None):
    """Svítící čočka: střed bělejší a silnější než okraj (podle úhlu pohledu)."""
    m = mat(jm, hexc, .2, em=sila)
    nt, L, dej, n, ma = _uzly(m)
    dej(bsdf(m).inputs["Emission Color"], mix_barva(n, dej, n("LayerWeight", .35).outputs["Facing"], srgb(hexc), srgb(okraj or hexc)))
    return m


SPA, CER, PLA_ = mat("auto_spara", "#07080A", .9), mat("auto_cerna", "#101216", .35), povrch(mat("auto_plast2", "#1B1D22", .62), 60, barva=.10, relief=.2)
CHR_, STR = mat("auto_chrom2", "#D8DEE8", .12, metal=.95), mat("auto_stribro", "#A9B1BD", .28, metal=.8)
BEZ, REF = mat("auto_vanicka", "#14171D", .25, metal=.4), mat("auto_odrazka", "#C4CCD8", .10, metal=.9)
OKN = sklo_vozu("auto_okno", "#A9B6C6")
KRY, CKR = sklo_vozu("auto_kryt", "#F4F8FF", "#AFC6EE", .10), sklo_vozu("auto_kryt_cerveny", "#F0372E", "#7A0B10", .30)
XEN, HAL, ANG = svit("auto_xenon", "#F1F6FF", 16, "#9CC2FF"), svit("auto_halogen", "#FFE9BE", 13, "#FFB860"), svit("auto_prsten", "#FFF3DC", 9)
ANGZ = svit("auto_prsten_zluty", "#FFC21A", 11, "#FFA200")
BLK, LED_ = mat("auto_oranz", "#F28A1E", .25, em=.35), svit("auto_led", "#EEF5FF", 11)
ZLED, ZCER, ZBI = svit("auto_zadled", "#FF4A34", 9, "#FF1E14"), mat("auto_zadodraz", "#8E1015", .22, em=.25), mat("auto_couvacka", "#EDE6E2", .2, em=.12)
PLET, MLHO, NADZ = mat("auto_pletivo", "#6E7681", .38, metal=.55), svit("auto_mlhovka", "#FFF0CF", 5, "#FFC46A"), mat("auto_nadznackou", "#FFF1D8", em=5)
PNE, DEZ = povrch(mat("auto_pneu", "#17181B", .88), 40, barva=.16, relief=.25), mat("auto_dezen", "#0D0E10", .95)
KOT, TRM, TRC = mat("auto_kotouc", "#7D848E", .32, metal=.85), mat("auto_trmen", "#3A3F48", .45), mat("auto_trmen_c", "#C22B22", .4)
SED, SED2, PAL = povrch(mat("auto_sedacka", "#2B2F38", .92), 55, barva=.18, relief=.3), mat("auto_sedacka2", "#474E5C", .92), povrch(mat("auto_palubka", "#1D2026", .8), 70, barva=.12, relief=.25)
PRI, KUZ = mat("auto_pristroje", "#7FD6FF", em=1.6), mat("auto_kuze", "#E2A982", .85)
ZNA_, EU_, PIS = mat("auto_spz", "#EDEFEA", .45), mat("auto_spz_eu", "#1C4DA8", .5), mat("auto_spz_pis", "#15171C", .6)


# ============================================================================ kolo, brzda
def rafek(N, R, sir, S):
    """Kolo s osou X, líc je +X. S = rafek (podíl poloměru), n paprsků, par (úhel půlky dvojice u náboje a u ráfku), w (šířky), tah (natočení), x (zapuštění), m (líc), tm (boky)."""
    o, w, rr, n_ = Obj(N), sir / 2, R * S["rafek"], 28
    m, tm = S.get("m", STR), S.get("tm", mat("auto_disk_bok", "#4A505B", .4, metal=.6))
    rot(o, [(rr - .003, -w * .84), (rr + .014, -w * .95), ((R + rr) / 2, -w), (R - .017, -w * .92), (R, -w * .72), (R, -w * .33), (R - .010, -w * .29), (R - .010, -w * .20), (R, -w * .16), (R, w * .16), (R - .010, w * .20), (R - .010, w * .29), (R, w * .33), (R, w * .72),
            (R - .017, w * .92), ((R + rr) / 2 + .006, w), ((R + rr) / 2, w * .985), (rr + .014, w * .96), (rr - .003, w * .84)], [PNE] * 5 + [DEZ] * 3 + [PNE] + [DEZ] * 3 + [PNE] * 6, n_)
    for i in range(n_ * 2):                                       # příčné drážky dezénu
        a = math.pi * i / n_
        for x in (-.52, .52):
            o.box(((R - .0015) * math.cos(a), (R - .0015) * math.sin(a), w * x), (.006, .007, w * .40), DEZ, rz=math.degrees(a))
    rot(o, [(rr + .001, w * .90), (rr - .006, w * .93), (rr - .015, w * .88), (rr - .024, w * .62), (rr - .040, w * .30), (rr - .040, -w * .70), (rr - .003, -w * .86)], [S.get("lem", m)] * 3 + [tm, tm, tm], n_)
    x1, x0, pr = w * .74, w * .74 - S.get("x", .030), S.get("prohnuti", .012)
    r0, r1 = R * .13, rr - .018

    def paprsek(a0, a1, w0, w1):
        H, K = [], 5
        for i in range(K):
            u = i / (K - 1)
            r_, a = r0 + (r1 - r0) * u, a0 + (a1 - a0) * u ** 1.3
            z_, h = x0 + (x1 - x0) * u - pr * math.sin(math.pi * u), (w0 + (w1 - w0) * u) / 2
            e, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
            H.append([e * r_ + t * q + V((0, 0, z_ + d)) for q, d in ((-h, -.040), (-h, -.010), (-h * .55, 0), (h * .55, 0), (h, -.010), (h, -.040))])
        for A, B in zip(H, H[1:]):
            for j in range(5):
                o.poly([A[j], B[j], B[j + 1], A[j + 1]], tm if j in (0, 4) else m if not (S.get("cerny") and j == 2) else tm)
    if S["n"]:
        for i in range(S["n"]):
            a = 2 * math.pi * i / S["n"] + math.pi / 2
            d0, d1 = S.get("par", (0, 0))
            for sg in (-1, 1) if S.get("par") else (0,):
                paprsek(a + sg * d0, a + sg * d1 + S.get("tah", 0), *S["w"])
    else:                                                         # plechový disk s poklicí a otvory
        rot(o, [(rr - .020, w * .60), (R * .56, w * .74), (R * .40, w * .66), (R * .20, w * .80), (0, w * .80)], [m, m, m, m], n_)
        for i in range(12):
            a = 2 * math.pi * i / 12
            o.box((R * .60 * math.cos(a), R * .60 * math.sin(a), w * .70), (.030, .036, .012), SPA, rz=math.degrees(a))
    o.cyl((0, 0, x0 - .045), (0, 0, x0 - .004), R * .19, R * .17, tm, 15).cyl((0, 0, x0 - .006), (0, 0, x0 + .010), R * .085, R * .075, S.get("stred", CER), 12)
    for i in range(5):
        a = 2 * math.pi * (i + .5) / 5
        o.cyl((R * .125 * math.cos(a), R * .125 * math.sin(a), x0 - .01), (R * .125 * math.cos(a), R * .125 * math.sin(a), x0 + .002), .0085, .0075, CHR_, 6)
    bmesh.ops.transform(o.bm, matrix=Ry(90).to_4x4(), verts=o.bm.verts)
    return o.done()


def brzda(N, R, sir, tr, vpred):
    """Kotouč a třmen; netočí se s kolem."""
    o, x = Obj(N), sir * .5 * .30
    o.cyl((x - .012, 0, 0), (x + .012, 0, 0), R * .52, R * .52, KOT, 24).cyl((x, 0, 0), (x + .028, 0, 0), R * .25, R * .22, TRM, 14)
    for i in range(3):
        a = rad(-24 + 24 * i) + (0 if vpred else math.pi)
        o.box((x + .004, R * .46 * math.cos(a), R * .46 * math.sin(a)), (.062, R * .20, R * .21), tr, rx=math.degrees(a))
    return o.done()


# ============================================================================ díly na karoserii (stavějí se vlevo a zrcadlí)
def prstenec(o, c, r0, r1, m, n=20, ven=0.):
    """Mezikruží kolem c v rovině XZ, vnější okraj o ven blíž k pozorovateli vpředu."""
    b = lambda r_, i, y: V(c) + V((r_ * math.cos(2 * math.pi * i / n), y, r_ * math.sin(2 * math.pi * i / n)))
    for i in range(n):
        o.poly([b(r0, i, 0), b(r0, i + 1, 0), b(r1, i + 1, -ven), b(r1, i, -ven)], m)


def cocka(o, k, x, z, r_, druh, hl=.030, q="P"):
    """Lampa ve vaničce světla: xenon, halogen, prsten (kruhové denní svícení), mlhovka, blinkr, zadled, zadodraz, couvacka."""
    sg = -1 if q == "Z" else 1
    c, e, uzka = k.bod(q, x, z, -hl), V((0, sg, 0)), druh in ("xenon", "prsten")
    o.cyl(c + e * .040, c - e * .006, r_ * .70, r_, BEZ if uzka else REF, 18)
    c = c - e * .0070
    if druh in ("prsten", "prsten_z"):                            # „angel eyes“, i žluté
        prstenec(o, c - e * .002, r_ * (.80 if druh == "prsten" else .74), r_, ANG if druh == "prsten" else ANGZ, 20)
    else:
        prstenec(o, c, r_ * .84, r_, CHR_, 18, .005 * sg)
    s_ = .60 if uzka else .82
    o.ball(c + e * .004, (r_ * s_, r_ * .30, r_ * s_), {"xenon": XEN, "prsten": XEN, "prsten_z": HAL, "halogen": HAL, "mlhovka": MLHO, "blinkr": BLK, "zadled": ZLED, "zadodraz": ZCER, "couvacka": ZBI}[druh], 2)


def mrizka(o, k, P, krok, m, hl, uhly, tl=.004, rov=None):
    """Mříž z tenkých tyček ořezaných do mnohoúhelníku (pohled P), hl pod povrchem nebo v rovině y = rov."""
    na = (lambda a, b: k.bod("P", max(.0005, a), b, -hl)) if rov is None else (lambda a, b: V((max(.0, a), rov, b)))
    for w in uhly:
        u = (math.cos(rad(w)), math.sin(rad(w)))
        v = (-u[1], u[0])
        T = [p[0] * v[0] + p[1] * v[1] for p in P]
        a = math.ceil(min(T) / krok) * krok
        while a < max(T):
            p = (v[0] * a, v[1] * a)
            for t0, t1 in pruseky(P, p, u):
                if t1 - t0 > .015:
                    A, B = ((p[0] + u[0] * t, p[1] + u[1] * t) for t in (t0, t1))
                    o.cyl(na(*A), na(*B), tl, tl, m, 4)
            a += krok


def plastev(o, k, P, krok, m, hl, tl=.0045):
    """Mříž ze šestiúhelníků (krok = šířka buňky), ořezaná do obrysu."""
    r_, na = krok / math.sqrt(3), lambda p: k.bod("P", max(.0005, p[0]), p[1], -hl)
    x1, z0, z1 = max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    for j in range(int((z1 - z0) / (1.5 * r_)) + 3):
        for i in range(int(x1 / krok) + 3):
            c = ((i - 1 + (j % 2) / 2) * krok, z0 + (j - 1) * 1.5 * r_)
            v = [(c[0] + r_ * math.sin(rad(60 * q)), c[1] + r_ * math.cos(rad(60 * q))) for q in range(4)]
            for a, b in zip(v, v[1:]):
                d = math.dist(a, b)
                u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
                for t0, t1 in pruseky(P, a, u):
                    t0, t1 = max(0, t0), min(d, t1)
                    if t1 - t0 > .006 and a[0] + u[0] * t1 > -.001:
                        o.cyl(na((a[0] + u[0] * t0, a[1] + u[1] * t0)), na((a[0] + u[0] * t1, a[1] + u[1] * t1)), tl, tl, m, 4)


def lamely(o, k, P, n, m, hl, vod=False, sir=.008, hlb=.030):
    """Lamely masky, svislé nebo vodorovné (vod)."""
    if vod:
        z0, z1 = min(p[1] for p in P), max(p[1] for p in P)
        for z in [z0 + (z1 - z0) * (i + .5) / n for i in range(n)]:
            for a, b in pruseky(P, (0, z + 1e-5), (1, 0)):
                B_ = [k.bod("P", max(.0005, a + (b - .004 - a) * i / 6), z, -hl) for i in range(7)]
                for p, q in zip(B_, B_[1:]):
                    for d in (-.012, .012):
                        o.cyl(p + V((0, 0, d)), q + V((0, 0, d)), .0085, .0085, m, 5)
        return
    x0, x1 = min(p[0] for p in P), max(p[0] for p in P)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        for z0, z1 in pruseky(P, (x + 1e-5, 0), (0, 1)):
            a, b = k.bod("P", max(x, .001), z0 + .004, -hl), k.bod("P", max(x, .001), z1 - .004, -hl)
            c, d = (a + b) / 2, b - a
            o.box(c, (sir, hlb, d.length), m, rx=-math.degrees(math.atan2(d.y, d.z)))


def zrcatko(o, B, m, spod=None, blik=None):
    """Zpětné zrcátko: zakulacená skořápka, vzadu sklo; B = (x0, x1, z0, z1, y0, y1)."""
    x0, x1, z0, z1, y0, y1 = B
    c, r_ = V(((x0 + x1) / 2, (y0 + y1) / 2 + (y1 - y0) * .22, (z0 + z1) / 2)), V(((x1 - x0) / 2 * 1.06, (y1 - y0) * .78, (z1 - z0) / 2 * 1.06))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    for v in bm.verts:                                            # hranatější vejce, vnější konec ustupuje
        p = V([math.copysign(abs(a) ** .72, a) for a in v.co])
        v.co = V((p.x * r_.x, p.y * r_.y + max(0, p.x) * .028, p.z * r_.z * (1 - .16 * max(0, p.x)))) + c
    rov = c.y + r_.y * .30
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, rov, 0), plane_no=(0, 1, 0), clear_outer=True)
    okr = [e for e in bm.edges if len(e.link_faces) == 1]
    for f in bm.faces[:]:
        p = [v.co.copy() for v in f.verts]
        zc = sum(q.z for q in p) / len(p)
        o.poly(p, spod if spod and zc < z0 + (z1 - z0) * .34 else m)
    k_ = {v for e in okr for v in e.verts}
    s = sum((v.co for v in k_), V((0, 0, 0))) / len(k_)
    kruh_ = sorted(k_, key=lambda v: math.atan2(v.co.z - s.z, v.co.x - s.x))
    for a, b in zip(kruh_, kruh_[1:] + kruh_[:1]):
        i = lambda v: s + (v.co - s) * .88 - V((0, .006, 0))
        o.poly([a.co.copy(), b.co.copy(), i(b), i(a)], CER), o.poly([i(a), i(b), s - V((0, .006, 0))], REF)
    bm.free()
    if blik:
        o.box((c.x + r_.x * .30, c.y - r_.y * .86, c.z - r_.z * .10), (r_.x * 1.05, .020, .012), blik, rz=14)
    o.cyl((x0 - .055, c.y + .010, z0 + .004), (x0 + .05, c.y + .004, z0 + .030), .026, .020, PLA_, 6)


def spz(o, k, q, z, nazev, sir=.26, vys=.055, ven=.012):
    """Poznávací značka: rovná tabulka s modrým proužkem před nejvyšším místem povrchu."""
    sg = 1 if q == "P" else -1
    y = min(k.bod(q, x, zz).y * sg for x in (.001, .12, sir) for zz in (z - vys, z, z + vys)) * sg - sg * ven
    b = lambda a, c, d=0: V((a * sg, y - sg * d, z + c))
    o.box((0, y + sg * .004, z), (sir * 2 + .022, .012, vys * 2 + .020), CER)
    o.poly([b(-sir, -vys, .004), b(sir, -vys, .004), b(sir, vys, .004), b(-sir, vys, .004)], ZNA_)
    o.poly([b(-sir, -vys, .006), b(-sir + .040, -vys, .006), b(-sir + .040, vys, .006), b(-sir, vys, .006)], EU_)
    text(o, nazev, vys * 1.66, Matrix.Translation(b(.018, -.002, .007)) @ (Rz(0 if sg > 0 else 180) @ Rx(90)).to_4x4(), PIS)


def znak(o, k, q, a, r_, m, ven=.006):
    """Kulatý znak na ose vozu: stříbrný prstenec a barevný střed (bez loga); leží v rovině plechu."""
    p, _, ub, d = k.P[q]
    h = k.strom.ray_cast(p + V((.001, 0, 0)) + ub * a - d * 5, d)
    e = V((0, h[1].y, h[1].z)).normalized()
    c = V((0, h[0].y, h[0].z)) + e * ven
    o.cyl(c - e * .014, c + e * .002, r_, r_ * .96, CHR_, 20).cyl(c, c + e * .005, r_ * .80, r_ * .76, m, 20)


def vnitrek(o, A, L):
    """Palubka, volant vlevo, sedačky s opěrkami, středový tunel, zpětné zrcátko, řidič."""
    sp, sz, x, zd = A["sedadla"][0], A["sedadla"][1], A.get("sed_x", .36), A.get("sed_z", .47)
    Y = lambda s: s - L / 2
    def sedadlo(xx, s, w, op=True):
        o.box((xx, Y(s), zd), (w, .50, .13), SED, rx=5).box((xx, Y(s) - .02, zd + .055), (w * .52, .42, .05), SED2, rx=5)
        o.box((xx, Y(s + .28), zd + .30), (w, .12, .56), SED, rx=-14).box((xx, Y(s + .245), zd + .30), (w * .52, .10, .50), SED2, rx=-14)
        if op:
            o.box((xx, Y(s + .375), zd + .66), (.25, .08, .15), SED, rx=-10).cyl((xx, Y(s + .355), zd + .52), (xx, Y(s + .37), zd + .62), .012, .012, CHR_, 5)
    for sg in (-1, 1):
        sedadlo(sg * x, sp, .48)
    if sz:
        o.box((0, Y(sz), zd), (1.24, .48, .14), SED, rx=5).box((0, Y(sz + .28), zd + .28), (1.22, .12, .54), SED, rx=-18)
        for xx in (-.38, 0, .38):
            o.box((xx, Y(sz + .37), zd + .58), (.24, .08, .13), SED, rx=-14)
    s0, z0 = A["palubka"]                                          # hrana palubky u řidiče a její výška
    o.box((0, Y(s0 - .22), z0 - .10), (1.36, .46, .20), PAL, rx=-6).box((0, Y(s0 - .02), z0 - .22), (1.34, .12, .24), PAL, rx=14)
    o.box((x, Y(s0 - .06), z0 + .012), (.40, .20, .07), PAL, rx=-10).box((x, Y(s0 + .045), z0 - .035), (.28, .01, .085), PRI, rx=-16)
    o.box((0, Y(s0 + .035), z0 - .07), (.24, .02, .12), CER, rx=-12).box((0, Y(s0 + .048), z0 - .065), (.19, .006, .085), PRI, rx=-12)
    o.box((0, Y(s0 + .55), zd - .02), (.20, 1.1, .22), PAL).cyl((0, Y(s0 + .30), zd + .08), (.0, Y(s0 + .33), zd + .22), .012, .010, CER, 6).ball((0, Y(s0 + .335), zd + .235), (.026, .026, .030), CER, 1)
    M = Matrix.Translation((x, Y(s0 + .185), z0 - .035)) @ Rx(114).to_4x4()         # volant: horní okraj je dál od řidiče
    ve = lambda a, r_: M @ V((r_ * math.cos(a), r_ * math.sin(a), 0))
    for i in range(16):
        o.cyl(ve(2 * math.pi * i / 16, .185), ve(2 * math.pi * (i + 1) / 16, .185), .014, .014, CER, 6)
    for a in (0, math.pi, -math.pi / 2):
        o.cyl(ve(a, .03), ve(a, .18), .018, .012, PAL, 5)
    o.ball(ve(0, 0), (.060, .040, .055), PAL, 1)
    s1, z1 = A["celni_vrch"]
    o.box((0, Y(s1 + .10), z1 - .10), (.22, .02, .065), CER, rx=10).cyl((0, Y(s1 + .10), z1 - .07), (0, Y(s1 + .06), z1 - .01), .010, .010, CER, 5)


def ridic(N, jm, hip, stred, strop):
    """Řidič = jedna z uložených postav. Posadí se za volant (střed = střed věnce), upeče se do pevné sítě a rozdělí na tělo a hlavu, aby se hlava mohla otáčet."""
    nacti(jm)
    q = Muz(jm)
    q.poza(hip=(0, 0, .95), pitch=-9, bend=15)
    bpy.context.view_layer.update()
    dg, kol = bpy.context.evaluated_depsgraph_get(), bpy.data.collections[jm]
    vrch = max((o.matrix_world @ v.co).z for o in kol.objects if o.type == "MESH" and not o.hide_render for v in o.evaluated_get(dg).data.vertices)
    S = min(.88, (strop - hip[2]) / (vrch - .95))                 # i s čepicí se vejde pod strop
    c = V(hip) - V((0, 0, .95)) * S                               # postava je v měřítku S, bod vozu p leží v jejím prostoru na (p − c) / S
    d = {}
    for s_, a in (("L", 24), ("R", 156)):
        ven = Rx(114) @ V((math.cos(rad(a)), math.sin(rad(a)), 0))
        p, n = V((0, -1, .25)).normalized(), -ven
        d[s_], d[s_ + "d"], d[s_ + "p"] = tuple((V(stred) + ven * .185 - c) / S - p * .078 - n * .026), tuple(p), tuple(n)
    q.poza(hip=(0, 0, .95), pitch=-9, bend=15, pest=(58, 58), Lpole=(.6, .4, -.6), Rpole=(-.6, .4, -.6), fL=(.14, -.66, .80, 0, 0), fR=(-.12, -.68, .80, 0, 0), kolena=(0, -.35, 1), Usmev=.5, **d)
    krk = c + q.pos["head"] * S
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    hlavove = {"head"}
    for _ in range(4):
        hlavove |= {b.name for b in q.arm.data.bones if b.parent and b.parent.name in hlavove}
    casti = {"telo": [], "hlava": []}
    for o in [o for o in kol.objects if o.type == "MESH" and not o.hide_render]:
        g = {v.index for v in o.vertex_groups if v.name in hlavove}
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(Matrix.Translation(c) @ Matrix.Diagonal((S, S, S, 1)) @ o.matrix_world)
        vaha = [sum(e.weight for e in v.groups if e.group in g) for v in me.vertices]
        for i, m in enumerate(me.materials):                      # v šeru za sklem je trochu vidět: palubní světlo jako slabý vlastní svit
            if m and m.name != "obrys" and not m.name.startswith("ridic_"):
                n = bpy.data.materials.get("ridic_" + m.name) or m.copy()
                n.name = "ridic_" + m.name
                b = next((x for x in n.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
                if b and b.inputs["Emission Strength"].default_value == 0:
                    zdroj = b.inputs["Base Color"]
                    b.inputs["Emission Strength"].default_value, b.inputs["Emission Color"].default_value = .30, zdroj.default_value
                    if zdroj.is_linked:
                        n.node_tree.links.new(zdroj.links[0].from_socket, b.inputs["Emission Color"])
                me.materials[i] = n
        for co in casti:
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            pryc = [f for f in bm.faces if (sum(vaha[v.index] for v in f.verts) / len(f.verts) > .5) != (co == "hlava") or f.calc_center_median().z < hip[2] - .06]
            bmesh.ops.delete(bm, geom=pryc, context="FACES")
            if bm.faces:
                m2 = bpy.data.meshes.new("_")
                bm.to_mesh(m2)
                for m in me.materials:
                    m2.materials.append(m)
                x = bpy.data.objects.new("_", m2)
                sc.collection.objects.link(x)
                for v in o.vertex_groups:
                    x.vertex_groups.new(name=v.name)
                casti[co].append(x)
            bm.free()
    for o in list(kol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(kol)
    for co, X in casti.items():
        bpy.ops.object.select_all(action="DESELECT")
        for x in X:
            x.select_set(True)
        bpy.context.view_layer.objects.active = X[0]
        if len(X) > 1:
            bpy.ops.object.join()
        x = bpy.context.view_layer.objects.active
        x.name, casti[co] = f"{N}_ridic_{co}", x
        x.vertex_groups.clear()
    return casti["telo"], casti["hlava"], krk


def pekarna(o, k, L):
    """Polep pekařské dodávky na obou bocích: nápis, kocour v kroužku a rohlík; za kabinou přepážka."""
    HN, KR, OR = mat("auto_hneda", "#5B3A22", .5), mat("auto_kremova", "#FFF0D2", .5), mat("auto_rohlik", "#D98A3A", .55)
    o.box((0, 2.12 - L / 2, 1.30), (1.30, .04, 1.55), PAL)
    for sg in (1, -1):
        na = lambda a, b, d=.004: (lambda p: V((sg * p.x, p.y, p.z)))(k.bod("B", a, b, d))     # bod boku v (s, z)
        def deska(s, z):
            u, c = (na(s, z + .2) - na(s, z - .2)).normalized(), na(s, z, .006)
            w = V((0, sg, 0))
            return Matrix.Translation(c) @ Matrix((w, u, w.cross(u))).transposed().to_4x4()
        text(o, "PEKÁRNA", .30, deska(3.66 if sg > 0 else 3.42, 1.76), HN), text(o, "U KOCOURA", .21, deska(3.66 if sg > 0 else 3.42, 1.44), HN)
        M = deska(2.52 if sg > 0 else 4.56, 1.63)
        pl = lambda P, m, d: o.poly([M @ V((a, b, d)) for a, b in P], m)
        kr = lambda r_, n=20, x=0, z=0, f=1: [(x + r_ * math.cos(2 * math.pi * i / n), z + f * r_ * math.sin(2 * math.pi * i / n)) for i in range(n)]
        pl(kr(.255), KR, .001), pl(kr(.150, 14, 0, .035, .86), HN, .003)
        for e in (-1, 1):
            pl([(e * .145, .055), (e * .035, .150), (e * .140, .225)][::e], HN, .003), pl(kr(.026, 8, e * .058, .055), KR, .005), pl(kr(.012, 6, e * .058, .055), HN, .007)
            for d in (0, .028):
                pl([(e * .050, -.012 - d), (e * .200, .004 - d * 1.7), (e * .200, .010 - d * 1.7)][::-e], KR, .006)
        pl([(-.018, .012), (0, -.008), (.018, .012)], mat("auto_cumak", "#E58E86", .5), .006)
        R_ = [((.205 - .052 * math.sin(math.pi * i / 6)) * math.cos(rad(205 + 130 * i / 6)), (.205 - .052 * math.sin(math.pi * i / 6)) * math.sin(rad(205 + 130 * i / 6)) + .03, .205 * math.cos(rad(205 + 130 * i / 6)), .205 * math.sin(rad(205 + 130 * i / 6)) + .005) for i in range(7)]
        for (a, b, c, d), (a1, b1, c1, d1) in zip(R_, R_[1:]):     # rohlík pod kocourem
            pl([(c, d), (c1, d1), (a1, b1), (a, b)], OR, .005)


# ============================================================================ jednotlivá auta (rozměry a rozmístění podle výkresů předloh a fotek)
AUTA = {
    "Auto_e46": O_(barva="#4F6C9A", R=.325, sir=.235, nazev="4U 0046", spz=(.470, .775), ramecek=.018, lamely=(8, CER), mriz=(.026, (42, -42), -.122), vstup=(.015, (0,), .070),
        lampy=[("P", .425, .640, .047, "halogen"), ("P", .570, .640, .050, "xenon"), ("P", .634, .342, .050, "mlhovka")], sviti_vzadu=[("zled", "zad", (-1, 1, .712, .775)), ("zled2", "zad2", (-1, 1, .712, .752))],
        nika=[(0, .690), (.265, .690), (.295, .725), (.295, .850), (0, .850)], listy_z=[((.0, .862), (.275, .862), .014, "lak")], zrcatka=(.775, .940, .915, 1.010, 1.625, 1.790), vyfuky=[(.240, .275, .036), (.330, .275, .036)],
        znak=(.155, .925), znak_m="#5FA4DD", vicko=(3.74, .80, .072), kolo=O_(rafek=.77, n=10, par=(.0, .157), w=(.046, .026), x=.030), trmen=TRM, sedadla=(2.22, 3.00), sed_z=.40, palubka=(1.70, .87), celni_vrch=(2.0, 1.31), ridic="Jaramod", zebra=5),
    "Auto_e60": O_(barva="#83898A", R=.345, sir=.25, nazev="CO JEEEE", spz=(.480, .793), ramecek=.018, lamely=(11, STR), mriz=(.030, None, .050), vstup=(.018, (0,), .070), spz_zad=O_(sir=.24),
        lampy=[("P", .590, .672, .049, "prsten"), ("P", .712, .690, .046, "prsten")], hl=.036, sviti_vzadu=[("zled", "zad", (-1, 1, .782, .806)), ("zled", "zad", (-1, 1, .824, .848)), ("zled", "zad", (-1, 1, .866, .886))],
        nika=[(0, .722), (.262, .722), (.285, .745), (.285, .862), (0, .862)], zrcatka=(.800, 1.030, .965, 1.105, 1.710, 1.870), vyfuky=[(.455, .285, .043), (.557, .285, .043)],
        znak=(.150, .955), znak_m="#4F8FCB", vicko=(4.02, .86, .078), ploutev=3.42, kolo=O_(rafek=.78, n=10, w=(.048, .034), x=.026, prohnuti=.016), trmen=TRM, sedadla=(2.36, 3.28), sed_z=.44, palubka=(1.84, .945), celni_vrch=(2.12, 1.40), ridic="Jardamodl", zebra=2),
    "Auto_e92": O_(barva="#1F3FB4", R=.34, sir=.25, nazev="9P 2200", spz=(.442, .800), ramecek=.012, lamely=(12, CER), maska_ram=CER, mriz=(.036, None, .018), vstup=(0, None, .060),
        lampy=[("P", .545, .628, .046, "prsten"), ("P", .668, .634, .044, "prsten")], hl=.034, sviti_vzadu=[("zled", "zad", (-1, 1, .752, .778)), ("zled", "zad", (-1, 1, .826, .850)), ("zled2", "zad2", (-1, 1, .795, .815)), ("zled2", "zad2", (-1, 1, .842, .862))],
        nika=[(0, .728), (.262, .728), (.290, .755), (.290, .868), (0, .868)], zrcatka=(.800, .990, .920, 1.040, 1.650, 1.780), vyfuky=[(.240, .285, .040), (.340, .285, .040)],
        znak=(.135, .930), znak_m="#5FA4DD", vicko=(3.80, .83, .075), ploutev=3.24, kolo=O_(rafek=.79, n=5, par=(.075, .295), w=(.050, .030), x=.028), trmen=TRC, sedadla=(2.28, 3.02), sed_z=.40, palubka=(1.80, .885), celni_vrch=(2.0, 1.32), ridic="Dospela", zebra=1),
    "Auto_octavia3": O_(barva="#BE231C", kov=.30, R=.335, sir=.235, nazev="3C 2013", spz=(.476, .832), ramecek=.014, lamely=(17, CER), maska_ram=CER, mriz=(.040, None, .020), vstup=(.036, None, .018), stena="cerna",
        lampy=[("P", .640, .688, .043, "xenon")], hl=.030, sviti_vzadu=[("zled", "zad", (-1, 1, .764, .790)), ("zled", "zad", (-1, 1, .902, .928)), ("zled", "zad", (.262, .305, .764, .928))],
        zrcatka=(.840, 1.010, .970, 1.090, 1.540, 1.720), zrc_m=CER, zrc_blik=BLK, vyfuky=[], znak=(.120, .980), znak_m="#20252C", vicko=(3.92, .90, .080), antena=3.42,
        kolo=O_(rafek=.76, n=5, par=(.09, .262), w=(.052, .040), x=.026, cerny=True), trmen=TRC, sedadla=(2.10, 2.92), sed_z=.44, palubka=(1.56, .950), celni_vrch=(1.93, 1.40), ridic="Selka", zebra=0),
    "Auto_octavia2": O_(barva="#A3968A", kov=.45, R=.318, sir=.21, nazev="2B 2005", spz=(.500, .845), ramecek=.020, lamely=(19, CER), mriz=(.034, (0,), .030), stena="cerna", pruhy=[(.505, .545, "lista_c", .13, .50, .006), (.560, .605, "lista_c", 3.92, 4.60, .006), (.503, .545, "lista_c", 1.36, 3.03, .007), (.0, .305, "plast", 0, .60, 0), (.0, .325, "plast", 3.8, 4.6, 0)],
        lampy=[("P", .510, .682, .044, "halogen"), ("P", .632, .692, .048, "halogen"), ("P", .735, .705, .028, "blinkr")], hl=.032, sviti_vzadu=[("zled", "zad", (-1, 1, .925, .990)), ("zled", "zad", (-1, 1, .762, .815))],
        nika=[(0, .765), (.300, .765), (.325, .79), (.335, .905), (.315, .918), (0, .918)], zrcatka=(.800, .965, .985, 1.095, 1.530, 1.680), zrc_m=CER, vyfuky=[], znak=(.762, .985), znak_q="P", znak_m="#2E7D4F", vicko=(3.80, .90, .080), antena=3.30,
        klika=CER, kolo=O_(rafek=.74, n=7, w=(.070, .072), x=.022, prohnuti=.010), trmen=TRM, sedadla=(2.14, 2.92), sed_z=.45, palubka=(1.60, .955), celni_vrch=(2.02, 1.40), ridic="Babka"),
    "Auto_superb3": O_(barva="#B9C0C6", kov=.55, R=.345, sir=.24, nazev="5S 2016", spz=(.500, .872), ramecek=.013, lamely=(17, STR), ram_lem=True, mriz=(.034, None, .024), vstup=(0, None, .014), stena="cerna", pruhy=[(.0, .270, "plast", 0, .60, 0)],
        prouzky=[("led", "N", [(-.040, .641), (.372, .662), (.372, .677), (-.036, .655)]), ("led", "N", [(.372, .662), (.386, .664), (.383, .775), (.366, .773)])], lampy=[("P", .672, .722, .042, "xenon"), ("P", .560, .705, .034, "xenon"), ("P", .670, .470, .024, "mlhovka")], hl=.030,
        sviti_vzadu=[("zled", "zad", (-1, 1, .955, .982)), ("zled", "zad", (.292, .325, .835, .982)), ("zled2", "zad2", (-1, 1, .925, .945))], listy_z=[((.0, .478), (.60, .474), .006, "ram_chrom")], zrcatka=(.865, 1.035, .985, 1.105, 1.620, 1.800), zrc_blik=BLK, vyfuky=[],
        znak=(.125, 1.015), znak_m="#20252C", vicko=(4.10, .90, .080), ploutev=3.45, kolo=O_(rafek=.78, n=10, w=(.030, .044), x=.022, cerny=True), trmen=TRM, sedadla=(2.26, 3.12), sed_z=.44, palubka=(1.68, .955), celni_vrch=(2.05, 1.41), ridic="Uradnik"),
    "Auto_octavia1": O_(barva="#1D2C78", kov=.35, R=.310, sir=.20, nazev="1A 1998", spz_ven=.022, spz=(.475, .805), ramecek=.022, lamely=(17, CER), mriz=(.030, (0,), .030), vstup=(.016, (0,), .030), stena="cerna", pruhy=[(.500, .550, "lista_c", 0, .485, .008), (.520, .575, "lista_c", 3.80, 4.60, .008), (.490, .535, "lista_c", 1.34, 2.96, .008), (.0, .290, "plast", 0, .60, 0)],
        lampy=[("P", .470, .668, .050, "halogen"), ("P", .600, .668, .050, "halogen")], blinkr=mat("auto_blinkr_cely", "#E9A25A", .2, metal=.3), hl=.030, sviti_vzadu=[("zled", "zad", (-1, 1, .862, .935)), ("zled", "zad", (-1, 1, .712, .765))],
        nika=[(0, .735), (.290, .735), (.310, .755), (.310, .862), (.290, .875), (0, .875)], listy_z=[((.0, .888), (.300, .888), .011, "lak")], zrcatka=(.775, .935, .945, 1.050, 1.500, 1.640), vyfuky=[(.420, .255, .024)], znak=(.735, .955), znak_q="P", znak_m="#2E7D4F", vicko=(3.72, .85, .080), antena=3.20,
        klika=CER, kolo=O_(rafek=.72, n=0, m=mat("auto_poklice", "#B4BAC2", .38, metal=.35)), trmen=TRM, sedadla=(2.10, 2.84), sed_z=.43, palubka=(1.58, .930), celni_vrch=(2.0, 1.365), ridic="Stary", navic=[lambda o, k, L: [o.ball((sg * k.bod("B", 1.13, .755).x, 1.13 - L / 2, .755), (.008, .030, .016), BLK, 1) for sg in (-1, 1)]]),
    "Auto_dodavka": O_(barva="#E9ECEF", kov=.05, sul=.9, R=.345, sir=.235, nazev="ROH LIK", spz=(.415, .400), ramecek=.016, lamely=(4, PLA_, True), maska_ram=PLA_, mriz=(.030, (0,), .030), vstup=(.022, (0,), .040), stena="cerna", zdobeni=mat("auto_oranzovy_pruh", "#E8792B", .45),
        pruhy=[(.0, .683, "plast", 0, .545, 0), (.505, .690, "lista_c", 1.27, 3.76, .008), (.505, .690, "lista_c", 4.53, 4.95, .008), (.0, .480, "plast", 4.95, 5.4, 0), (1.115, 1.215, "zdobeni", 2.16, 5.02, 0)],
        lampy=[("P", .640, .905, .062, "halogen"), ("P", .720, .830, .045, "halogen"), ("P", .590, .820, .036, "blinkr")], hl=.034, sviti_vzadu=[("zled", "zad", (-1, 1, 1.02, 1.15)), ("zoranz", "zad", (-1, 1, .955, 1.0))], zrcatka=(.880, 1.100, 1.120, 1.560, 1.130, 1.300), zrc_m=PLA_, vyfuky=[], znak=(.800, 1.255), znak_q="P", znak_r=.062, znak_m="#5B3A22",
        klika=PLA_, kolo=O_(rafek=.66, n=0, m=mat("auto_poklice", "#B4BAC2", .38, metal=.35)), trmen=TRM, sedadla=(1.86, 0), sed_x=.44, sed_z=.86, palubka=(1.27, 1.190), celni_vrch=(1.55, 1.82), ridic="Sedlak", navic=[pekarna]),
}


def auto(N):
    A, D = AUTA[N], DATA[N]
    L, F, (cf, Rf, cr, Rr, _) = D["L"], D["obrysy"], D["kola"]
    R, Y = A["R"], lambda s: s - L / 2
    k, o = Karoserie(D["sit"], L, D.get("naraznik")), Obj(N + "_detaily")
    P = lambda jm: [tuple(p) for p in F[jm]["body"][0]]
    LAK = lak(N, A["barva"], A.get("kov", .40), A.get("sul", .6), A.get("snih", 0.))
    DO = {q: k.P[q][3] for q in k.P}                              # směry dovnitř vozu
    # ---- spáry, okna
    for jm, f in F.items():
        if jm.startswith("s_"):
            for c in f["body"]:
                k.cara(f["q"], c)
    if "strecha" in F:
        k.vyrez("S", P("strecha"), "strecha")
    for jm in ("celni", "zadni"):
        if jm in F:
            k.vyrez("S", zuz(P(jm), -.020), "ram"), k.vyrez("S", P(jm), jm)
    if "ram" in F:
        if A.get("ram_lem"):                                      # tenký chromovaný lem kolem oken
            k.vyrez("B", P("ram"), "ram_chrom")
        k.vyrez("B", zuz(P("ram"), .011) if A.get("ram_lem") else P("ram"), "ram")
    skla = [jm for jm in F if jm.startswith("sklo")]
    for jm in [] if "ram" in F else skla:                         # sloupky v barvě vozu: černé je jen těsnění
        k.vyrez("B", zuz(P(jm), -.013), "ram")
    for jm in skla:
        k.vyrez("B", P(jm), "okno")
    if skla:
        k.posun(["okno"], (-.007, 0, 0), "guma")
    for jm, sg in (("celni", 1), ("zadni", -1)):
        if jm in F:
            k.posun([jm], (0, .003 * sg, -.006), "guma")
    for z0, z1, jm, sa, sb, ven in A.get("pruhy", ()):             # lišty nárazníků a černé spodky
        k.pruh(z0, z1, jm, Y(sa), Y(sb))
        if ven:
            k.posun([jm], lambda p: p + k.strom.find_nearest(p)[1] * ven, jm)
    # ---- světla: vanička, pod sklem lampy a svítící proužky
    for jm in ("svetlo", "blinkr"):
        if jm in F:
            k.vyrez(F[jm]["q"], P(jm), jm)
    for jm, q, body in A.get("prouzky", ()):
        k.vyrez(q, body, jm)
    predni = [j for j in k.jm if j in ("svetlo", "blinkr", "led", "predek_chrom")]
    k.posun(predni, DO[F["svetlo"]["q"]] * .055, "vanicka", {j: "kryt" for j in predni})
    for jm in ("zad", "zad_b", "zad2"):
        if jm in F:
            k.vyrez(F[jm]["q"], P(jm), jm)
    for jm, zdroj, obd in A["sviti_vzadu"]:                       # auta svítí vždy: obrysové světlo uvnitř zadní svítilny
        k.vyrez(F[zdroj]["q"], orez(zuz(P(zdroj), .012), *obd), jm)
    for q, sk in (("M", ("zad", "zad_b", "zled", "zoranz")), ("Z", ("zad2", "zled2", "zbi2"))):
        sk = [j for j in k.jm if j in sk]
        if sk:
            k.posun(sk, DO[q] * .028, "zad_stena", {j: "kryt" if j in ("zad_b", "zoranz", "zbi2") else "kryt_c" for j in sk})
    # ---- masky a vstupy vzduchu
    if "maska" in F:
        vni = zuz(P("maska"), A["ramecek"])
        k.vyrez("P", P("maska"), "maska_ram"), k.vyrez("P", vni, "maska")
        k.posun(["maska_ram"], (0, -.010, 0), "maska_ram"), k.posun(["maska"], (0, .065, 0), "cerna")
        lamely(o, k, vni, A["lamely"][0], A["lamely"][1], .010, len(A["lamely"]) > 2)
    st = A.get("stena", "lak")                                    # stěny otvorů v nárazníku jsou v barvě vozu
    if "mriz" in F:
        krok, uhly, hl = A["mriz"]                                # uhly = směry prutů, None = plástev; hl = hloubka pod povrchem, záporná = svislá rovina v této vzdálenosti od předku
        rov = Y(-hl) if hl < 0 else None
        k.vyrez("P", P("mriz"), "mriz"), k.posun(["mriz"], (lambda p: V((p.x, max(p.y, rov) + .008, p.z))) if rov is not None else (0, hl + .045, 0), st)
        if uhly:
            mrizka(o, k, P("mriz"), krok, PLET, hl, uhly, rov=rov)
        else:
            plastev(o, k, P("mriz"), krok, PLET, hl)
        if rov is not None:                                       # nosná žebra za pletivem
            mrizka(o, k, P("mriz"), .165, PLA_, hl, (90,), .008, rov + .005), mrizka(o, k, P("mriz"), .325, PLA_, hl, (0,), .008, rov + .005)
    if "vstup" in F:
        krok, uhly, hl = A["vstup"]
        k.vyrez("P", P("vstup"), "vstup"), k.posun(["vstup"], (0, hl + .015, 0), A.get("stena2", st))
        if uhly:
            mrizka(o, k, P("vstup"), krok, PLA_, hl, uhly)
        elif krok:
            plastev(o, k, P("vstup"), krok, PLET, hl)
    if "difuzor" in F:
        k.vyrez("Z", P("difuzor"), "plast")
    if "vyfuk" in F:
        k.vyrez("Z", zuz(P("vyfuk"), -.012), "ram_chrom"), k.vyrez("Z", P("vyfuk"), "vyfuk"), k.posun(["ram_chrom"], (0, .012, 0), "ram_chrom"), k.posun(["vyfuk"], (0, -.10, 0), "ram_chrom")
    if A.get("nika"):
        k.vyrez("Z", A["nika"], "nika"), k.posun(["nika"], (0, -.022, 0), "nika")
    # ---- boky: kliky, lišty, žábra
    for jm in F:
        if jm.startswith("klika"):
            k.vyrez("B", P(jm), "klika")
    k.posun(["klika"], (.020, 0, 0), "klika")
    if "lista" in F:
        k.vyrez("B", P("lista"), "lista"), k.posun(["lista"], (.009, 0, 0), "lista")
    if "zabra" in F:
        k.vyrez("B", P("zabra"), "zabra"), k.posun(["zabra"], (-.020, 0, 0), "cerna")
        Pz = P("zabra")
        z0, z1 = min(p[1] for p in Pz), max(p[1] for p in Pz)
        for i in range(A.get("zebra", 0)):
            z = z0 + (z1 - z0) * (i + .5) / A["zebra"]
            for a, b in pruseky(Pz, (0, z), (1, 0)):
                o.cyl(k.bod("B", a + .004, z, -.004), k.bod("B", b - .004, z, -.004), .0045, .0045, STR, 4)
    for f_ in A.get("rez", ()):                                   # vlastní výřezy: kokpit, kruh pro číslo, víka světel
        f_(k, L)
    k.lem(cf, Rf, cr, Rr)
    M = {"lak": LAK, "strecha": CER, "spara": SPA, "ram": CER, "ram_chrom": CHR_, "guma": SPA, "okno": OKN, "celni": OKN, "zadni": OKN, "svetlo": BEZ, "blinkr": A.get("blinkr", REF), "led": LED_, "predek_chrom": REF, "vanicka": BEZ, "kryt": KRY,
         "kryt_c": CKR, "zad": ZCER, "zad_b": ZBI, "zad2": ZCER, "zled": ZLED, "zled2": ZLED, "zoranz": BLK, "zbi2": ZBI, "zad_stena": BEZ, "maska_ram": A.get("maska_ram", CHR_), "maska": SPA, "cerna": SPA, "mriz": SPA, "vstup": SPA, "plast": PLA_, "nika": LAK,
         "klika": A.get("klika", LAK), "lista": A.get("lista", LAK), "zabra": SPA, "podbeh": SPA, "spodek": SPA, "vyfuk": SPA, "lista_c": PLA_, "zadodraz": ZCER, "zdobeni": A.get("zdobeni"), **A.get("dalsi", {})}
    K, O = k.hotovo(N, M)
    # ---- souměrné díly, pak zrcadlo
    for q, x, z, r_, druh in A["lampy"]:
        cocka(o, k, x, z, r_, druh, A.get("hl", .03), q)
    for a, b, w, m in A.get("listy_z", ()):
        B_ = [k.bod("Z", max(a[0] + (b[0] - a[0]) * i / 6, .001), a[1] + (b[1] - a[1]) * i / 6, .004) for i in range(7)]
        for p, q in zip(B_, B_[1:]):
            o.cyl(p, q, w, w, M[m], 6)
    x0, x1, z0, z1, s0, s1 = A["zrcatka"]
    zrcatko(o, (x0, x1, z0, z1, Y(s0), Y(s1)), A.get("zrc_m", LAK), PLA_, A.get("zrc_blik"))
    for x, z, r_ in A["vyfuky"]:
        o.cyl((x, Y(L - .35), z), (x, Y(L - .012), z), r_, r_, CHR_, 14).cyl((x, Y(L - .05), z), (x, Y(L - .010), z), r_ * .84, r_ * .84, SPA, 14)
    zrcadli(o.bm)
    # ---- nesouměrné: značky, znaky, stěrače, víčko nádrže, anténa, vnitřek, podvozek
    spz(o, k, "P", A["spz"][0], A["nazev"], ven=A.get("spz_ven", .012)), spz(o, k, "Z", A["spz"][1], A["nazev"], **A.get("spz_zad", {}))
    for x in (-.10, .10):                                         # světýlka nad zadní značkou
        c = k.bod("Z", abs(x), A["spz"][1] + .078, .004)
        o.box((x, c.y, c.z), (.045, .014, .010), NADZ)
    zm = mat("auto_znak_" + A["znak_m"][1:], A["znak_m"], .3)
    znak(o, k, A.get("znak_q", "S"), A["znak"][0], A.get("znak_r", .037), zm), znak(o, k, "Z", A["znak"][1], A.get("znak_r", .037), zm)
    s0 = min(p[1] for p in P("celni") if p[0] < .3) if "celni" in F else 0
    for xa, xb, dl in ((.46, -.12, .30), (-.10, -.60, .22)) if s0 else ():       # stěrače leží u spodní hrany skla
        a, b = k.bod("S", abs(xa), s0 + .015, .008), k.bod("S", abs(xb), s0 + .06 + dl * .25, .010)
        a.x, b.x = xa, xb
        o.cyl(a, b, .010, .006, CER, 5), o.cyl(b + (a - b) * .55, b + V((-.10, -.012, 0)), .006, .004, SPA, 4)
    if A.get("vicko"):
        s, z, r_ = A["vicko"]
        c = k.bod("B", s, z)
        for x, q, m in ((.0012, r_, SPA), (.0024, r_ - .006, LAK)):
            o.poly([(-c.x - x - .002, c.y + q * math.cos(2 * math.pi * (i + .5) / 8), c.z + q * math.sin(2 * math.pi * (i + .5) / 8)) for i in range(8)], m)
    if A.get("ploutev"):
        s = A["ploutev"]
        c = k.bod("S", .001, s)
        for sg in (-1, 1):
            o.poly([(0, c.y - .10, c.z - .004), (sg * .030, c.y + .05, c.z - .006), (0, c.y + .075, c.z + .058)][::sg], LAK), o.poly([(sg * .030, c.y + .05, c.z - .006), (0, c.y + .09, c.z - .006), (0, c.y + .075, c.z + .058)][::sg], LAK)
    if A.get("antena"):
        c = k.bod("S", .001, A["antena"])
        o.cyl(c, c + V((0, .13, .20)), .007, .003, CER, 5).cyl(c - V((0, 0, .005)), c + V((0, .006, .012)), .018, .014, CER, 8)
    for f_ in A.get("navic", ()):
        f_(o, k, L)
    n0 = len(o.bm.verts)
    A.get("vnitrek", vnitrek)(o, A, L)
    for v in list(o.bm.verts)[n0:]:                               # vnitřek se vejde pod plech a sklo: co by prorazilo ven, zatlačí se 2 cm pod povrch
        q = V((abs(v.co.x), v.co.y, v.co.z))
        h = k.strom.find_nearest(q)
        if not A.get("otevrene") and (q - h[0]).dot(h[1]) > -.02 and v.co.z > .30:
            q = h[0] - h[1] * .02
            v.co = (math.copysign(q.x, v.co.x), q.y, q.z)
    xs, (s0, z0) = A.get("sed_x", .36), A["palubka"]
    sh = A["sedadla"][0] + .04
    if A["ridic"]:
        strop = min(k.bod("S", x, s).z for x in (xs - .1, xs + .1) for s in (sh - .15, sh + .25)) - .045
        R1, R2, krk = ridic(N, A["ridic"], (xs, Y(sh), A.get("sed_z", .47) + .09), (xs, Y(s0 + .185), z0 - .035), strop)
    o.box((0, 0, .235), (1.34, L * A.get("spodek", .88), .05), SPA)
    for c, Rk in ((cf, Rf), (cr, Rr)):
        o.box((0, Y(c), .46), (.82, 2 * Rk + .05, .50), SPA)
    T = o.done()
    # ---- kola, brzdy, kostra
    kola, w0 = {}, rafek(N + "_kolo", R, A["sir"], A["kolo"])
    brz, xk = {}, A.get("rozchod", max(p[0] for r_ in D["sit"] for p in r_[:3])) - A["sir"] / 2 - A.get("zapust", .012)
    for i, (j, sg, c) in enumerate((("PL", 1, cf), ("PP", -1, cf), ("ZL", 1, cr), ("ZP", -1, cr))):
        w = w0 if i == 0 else w0.copy()
        if i:
            sc.collection.objects.link(w)
        b = brzda(f"{N}_brzda_{j}", R, A.get("brzda_sir", A["sir"]), A["trmen"], i > 1)
        for q in (w, b):
            q.location, q.rotation_euler = (sg * xk, Y(c), R), (0, 0, 0 if sg > 0 else math.pi)
        w.name = f"{N}_kolo_{j}"
        kola[j], brz[j] = w, b
    bpy.context.view_layer.update()
    ven = lambda j: tuple(kola[j].location)
    zive = {} if A["ridic"] else {j: d["kost"] for j, d in A.get("pohyblive", {}).items()}            # další pohyblivé díly: volant, vyklápěcí světla
    kosti = {"koren": ((0, 0, 0), (0, 0, .3), None), "karoserie": ((0, 0, .32), (0, .4, 0), "koren"), **({"ridic_hlava": (tuple(krk), (0, 0, .15), "karoserie")} if A["ridic"] else {}), **zive, "natoc_L": (ven("PL"), (0, 0, .2), "koren"), "natoc_P": (ven("PP"), (0, 0, .2), "koren"),
             **{"kolo_" + j: (ven(j), (sg * .2, 0, 0), r_) for j, sg, r_ in (("PL", 1, "natoc_L"), ("PP", -1, "natoc_P"), ("ZL", 1, "koren"), ("ZP", -1, "koren"))}}
    ob = kostra(N, kosti, {"karoserie": [K, T, O] + ([R1] if A["ridic"] else []), **({"ridic_hlava": [R2]} if A["ridic"] else {j: [d["stavba"](N + "_" + j, k, L, M)] for j, d in A.get("pohyblive", {}).items()}), "natoc_L": [brz["PL"]], "natoc_P": [brz["PP"]], "koren": [brz["ZL"], brz["ZP"]], **{"kolo_" + j: [w] for j, w in kola.items()}})
    ob[0]["polomer"], ob[0]["delka"], ob[0]["sirka"] = R, L, 2 * max(p[0] for r_ in D["sit"] for p in r_)
    ob[0]["svetlo"] = list(k.bod("P", A["lampy"][-1 if len(A["lampy"]) < 2 else 1][1], A["lampy"][-1 if len(A["lampy"]) < 2 else 1][2]))
    for jm, X, uhly in (("tělo", R1, (0,)), ("hlava", R2, (-55, -30, 0, 30, 55))) if A["ridic"] else ():     # řidič nikde neprochází karoserií ani sklem, ani když otočí hlavu
        for u in uhly:
            M_ = Matrix.Translation(krk) @ Rz(u).to_4x4() @ Matrix.Translation(-krk)
            d, kde = precuhuje(k, [M_ @ v.co for v in X.data.vertices])
            assert d < 0, (N, "řidič přečuhuje z auta", jm, u, kde)
    zkontroluj(N, ob, ven, A["ridic"])
    print(N, "trojúhelníků", sum(len(p.vertices) - 2 for q in ob if q.type == "MESH" for p in q.data.polygons), flush=True)
    uloz(N, ob)


def precuhuje(k, body, rezerva=.012):
    """O kolik nejvíc některý bod vyčnívá ven z karoserie (záporné = všechno je uvnitř); plášť je levá půlka, proto |x|."""
    nej, kde = -9., None
    for p in body:
        q = V((abs(p.x), p.y, p.z))
        h = k.strom.find_nearest(q)
        d = (q - h[0]).length * (1 if (q - h[0]).dot(h[1]) > 0 else -1) + rezerva
        if d > nej:
            nej, kde = d, tuple(round(c, 2) for c in p)
    return nej, kde


def zkontroluj(N, ob, ven, ridic_):
    """Kostra opravdu hýbe tím, čím má: kolo se točí kolem svého středu, řízení natočí obě přední kola, karoserie zvedne řidiče, a kola zůstanou stát."""
    P, X = ob[0].pose.bones, {o.name[len(N) + 1:]: o for o in ob}
    stred = lambda jm: X[jm].matrix_world @ (sum((V(v.co) for v in X[jm].data.vertices), V((0, 0, 0))) / len(X[jm].data.vertices))
    bpy.context.view_layer.update()
    pred, bod0 = {j: stred(j) for j in X if X[j].type == "MESH" and X[j].data.vertices}, {j: X[j].matrix_world @ X[j].data.vertices[0].co for j in ("kolo_PL", "kolo_PP", "kolo_ZL", "kolo_ZP")}
    def zkus(kost, R=None, posun=None):
        q = ob[0].data.bones[kost].matrix_local.to_3x3()
        P[kost].rotation_mode = "QUATERNION"
        P[kost].rotation_quaternion = (q.transposed() @ (R or Rx(0)) @ q).to_quaternion()
        P[kost].location = q.transposed() @ V(posun or (0, 0, 0))
        bpy.context.view_layer.update()
    for j in bod0:
        zkus("kolo_" + j[-2:], Rx(90))
        assert (stred(j) - pred[j]).length < .004 and (X[j].matrix_world @ X[j].data.vertices[0].co - bod0[j]).length > .05, (N, j, "kolo se netočí kolem osy")
        zkus("kolo_" + j[-2:])
    for j in ("L", "P"):
        zkus("natoc_" + j, Rz(20))
        assert (X["kolo_P" + j].matrix_world @ X["kolo_P" + j].data.vertices[0].co - bod0["kolo_P" + j]).length > .02, (N, "řízení nenatočí kolo", j)
        zkus("natoc_" + j)
    zkus("karoserie", posun=(0, 0, .10))
    assert abs(stred("detaily").z - pred["detaily"].z - .10) < .001, (N, "odpružení")
    if not ridic_:
        zkus("karoserie")
        return
    assert abs(stred("ridic_hlava").z - pred["ridic_hlava"].z - .10) < .001 and abs(stred("ridic_telo").z - pred["ridic_telo"].z - .10) < .001 and abs(stred("kolo_ZL").z - pred["kolo_ZL"].z) < .001, (N, "odpružení")
    zkus("karoserie")
    zkus("ridic_hlava", Rz(50))
    assert (stred("ridic_telo") - pred["ridic_telo"]).length < .001 and (X["ridic_hlava"].matrix_world.to_3x3() - Rx(0)).col[0].length > .3, (N, "hlava řidiče")
    zkus("ridic_hlava")


if __name__ == "__main__":
    obrys_material()
    for N in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else AUTA:
        auto(N)
