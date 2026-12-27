"""
Stavby a rekvizity pro „Switzerland, 1930“: alpská chalupa, kostel, smrky, hory, statek v řezu, chlívek, ulička, sál.
Tvary podle prohlédnutých předloh (Objaverse: Alpine Chalet, Croft Barn, kráva, prase, petrolejka, kosa), všechno je postavené znovu z plošek.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kresba3d import *          # noqa: E402,F403
from kresba3d import MIRY, Matrix, Muz, Obj, Rx, Ry, Rz, V, bmesh, bpy, dilky, k, kamera, lampa, mat, math, nacti, np, rad, random, rot, sc, stoj, tel      # noqa: E402

O = bpy.data.objects
M = {}


def ma(jm, hexcol="#777777", *d, **kw):
    """Materiál podle jména; d = parametry dílků (typ, a, b)."""
    if jm not in M:
        em = kw.pop("em", 0)
        M[jm] = mat("sv_" + jm, hexcol, em=em)
        if d:
            dilky(M[jm], *d, **kw)
    return M[jm]


def paleta():
    ma("tramy", "#5C4029", "lezate", .23, barva=.13), ma("prkna", "#5A4530", "svisle", .19, barva=.15), ma("tmava", "#2E2219"), ma("tram", "#3F2D1E"), ma("svetle", "#7A6040")
    ma("omitka", "#A0957D"), ma("kamen", "#77715F", "kamen", .26, .40, barva=.14), ma("sindel", "#4C4136", "sindel", .20, .26, barva=.16), ma("tasky", "#6B4334", "sindel", .22, .20, barva=.12)
    ma("dlazba", "#6C675A", "dlazba", .34, .38, barva=.12), ma("snih", "#B4BCBA"), ma("snih2", "#97A3A4"), ma("trava", "#4A5236"), ma("hlina", "#4E3E2D"), ma("bila", "#C9BFA6")
    ma("okno", "#EFA94C", em=2.2), ma("okno_tma", "#20282A"), ma("okenice", "#4E5B42"), ma("okenice2", "#74382C"), ma("ram", "#B0A68E"), ma("zelezo", "#33333A"), ma("plech", "#7E8280"), ma("mosaz", "#8F7438")
    ma("smrk", "#263A2E"), ma("smrk2", "#304636"), ma("skala", "#59625F"), ma("skala2", "#454E4E"), ma("snih_hora", "#AEB9B9"), ma("seno", "#8F7B57"), ma("seno2", "#6F5B3B"), ma("plamen", "#FFB24E", em=3.2)
    ma("cihla", "#6E4636", "sindel", .08, .24, barva=.14), ma("papir", "#CDBF9B"), ma("cerna", "#17140F"), ma("latka", "#7B3B30"), ma("satek_", "#A23A2C")


class Dum:
    """Skupina dílů ve společných místních osách, umístěná do světa jako celek (vzory dílků drží s domem)."""
    def __init__(self, x=0, y=0, rz=0, z=0, m=1.):
        self.T = Matrix.Translation((x, y, z)) @ Rz(rz).to_4x4() @ Matrix.Scale(m, 4)
        self.L = []

    def d(self, jm="dil"):
        o = Obj(jm)
        self.L.append(o)
        return o

    def hotovo(self, bevel=0):
        R = []
        for o in self.L:
            if len(o.bm.verts):
                bmesh.ops.recalc_face_normals(o.bm, faces=list(o.bm.faces))
                q = o.done(bevel)
                q.matrix_world = self.T
                R.append(q)
        return R


def okno(o, p, v, s=(.62, .82), sviti=True, okenice="okenice", osa="x", sg=-1, kriz=True):
    """Okno na stěně: osa = kterým směrem běží stěna, sg = strana, kam kouká."""
    X, Y = (lambda a, b, c: (p[0] + a, p[1] + sg * b, p[2] + c)) if osa == "x" else (lambda a, b, c: (p[0] + sg * b, p[1] + a, p[2] + c)), (lambda a, b, c: (a, b, c)) if osa == "x" else (lambda a, b, c: (b, a, c))
    w, h = s
    o.box(X(0, .02, 0), Y(w, .05, h), M["okno" if sviti else "okno_tma"])
    for a in (-1, 1):
        o.box(X(a * w / 2, .05, 0), Y(.07, .09, h + .14), M["ram"]), o.box(X(0, .05, a * h / 2), Y(w + .14, .09, .07), M["ram"])
        if okenice:
            o.box(X(a * (w * .5 + .06 + w * .24), .045, 0), Y(w * .46, .05, h + .06), M[okenice])
            for dz in (-.26, .26):
                o.box(X(a * (w * .5 + .06 + w * .24), .078, dz * h), Y(w * .46, .02, .05), M["tmava"])
    if kriz:
        o.box(X(0, .055, 0), Y(.045, .07, h), M["ram"]), o.box(X(0, .055, .06), Y(w, .07, .045), M["ram"])
    o.box(X(0, .10, -h / 2 - .06), Y(w + .24, .16, .05), M["tram"])


def chalupa(x, y, rz=0, W=7., D=8., h1=2.4, h2=2.2, sk=23, zem="kamen", patro="tramy", balkon=True, sviti=(1, 0, 1, 1, 0, 1), snih=.17, komin=True, drevo=True, dvere=0., okenice="okenice", seed=0):
    """Alpská chalupa štítem dopředu (−Y): kamenné přízemí, roubené patro, balkon, nízká široká střecha se sněhem a kameny."""
    rn = random.Random(seed + 11)
    d = Dum(x, y, rz)
    o = d.d("zdi")
    o.box((0, D / 2, h1 / 2), (W, D, h1), M[zem])
    o.box((0, D / 2, h1 + h2 / 2), (W + .16, D + .16, h2), M[patro])
    t, zs = math.tan(rad(sk)), h1 + h2
    for y_ in (-.08, D + .08):
        o.poly([(-W / 2 - .08, y_, zs), (W / 2 + .08, y_, zs), (0, y_, zs + t * (W / 2 + .08))], M[patro])
    for sg in (-1, 1):                                         # rohy roubení
        for i in range(int(h2 / .23)):
            if i % 2:
                o.box((sg * (W / 2 + .10), -.17, h1 + .12 + i * .23), (.20, .22, .17), M["tram"])
    pr = 1.05
    L_ = (W / 2 + pr) / math.cos(rad(sk))
    s = d.d("strecha")
    for sg in (-1, 1):
        c = (sg * (W / 2 + pr) / 2, D / 2, zs + t * (W / 2 + .08) - t * (W / 2 + pr) / 2 + .10)
        s.box(c, (L_, D + 2 * pr, .13), M["sindel"], ry=sg * sk)
    if snih:
        q = d.d("snih")
        for sg in (-1, 1):
            c = (sg * (W / 2 + pr) / 2 * .99, D / 2, zs + t * (W / 2 + .08) - t * (W / 2 + pr) / 2 + .10 + .07 + snih / 2)
            q.box(c, (L_ * .97, D + 2 * pr - .16, snih), M["snih"], ry=sg * sk)
        for v in q.bm.verts:
            v.co.z += rn.uniform(-.05, .05)
        for i in range(7):                                     # sníh přepadává přes okraj
            sg = rn.choice((-1, 1))
            q.ball((sg * (W / 2 + pr - .02), rn.uniform(-.8, D + .8), zs + t * (.08 - pr) + .22), (.14, rn.uniform(.3, .8), .11), M["snih"], 1)
        for i in range(5):                                     # rampouchy
            xx = rn.uniform(-W / 2, W / 2)
            zz = zs + t * (W / 2 + .08 - abs(xx)) + .02
            q.cyl((xx, -pr - .02, zz), (xx, -pr - .02, zz - rn.uniform(.2, .45)), .035, .004, M["snih2"], 5)
    b = d.d("tramy")
    for i in range(5):                                         # zhlaví vaznic pod přesahem
        xx = -W / 2 + W * i / 4
        b.box((xx, -.55, zs + t * (W / 2 + .08 - abs(xx)) - .10), (.17, .95, .17), M["tram"])
    for sg in (-1, 1):                                         # vyřezávaná okapová prkna štítu
        b.box((sg * (W / 2 + pr) / 2, -pr - .03, zs + t * (W / 2 + .08) - t * (W / 2 + pr) / 2 + .06), (L_, .05, .20), M["tmava"], ry=sg * sk)
    n = max(2, int(W / 2.0))
    ok = d.d("okna")
    P = [(-W / 2 + W * (i + .5) / n) for i in range(n)]
    for i, xx in enumerate(P):
        okno(ok, (xx, -.09, h1 + h2 * .52), 0, (.66, .84), sviti[i % len(sviti)], okenice)
        if abs(xx - dvere * W) > .75:
            okno(ok, (xx, 0, h1 * .55), 0, (.60, .70), sviti[(i + 3) % len(sviti)], okenice)
    okno(ok, (0, -.09, zs + t * W * .20), 0, (.44, .46), sviti[1], None)
    for i in range(3):
        for sg in (-1, 1):
            okno(ok, (sg * (W / 2 + .08), D * (i + .7) / 3.4, h1 + h2 * .52), 0, (.60, .80), sviti[(i + 2) % len(sviti)], okenice, "y", sg)
    b.box((dvere * W, -.03, .98), (.98, .10, 1.96), M["prkna"]), b.box((dvere * W, -.08, 2.0), (1.24, .16, .14), M["tram"])
    for sg in (-1, 1):
        b.box((dvere * W + sg * .56, -.08, 1.0), (.13, .16, 2.0), M["tram"])
    b.box((dvere * W, -.45, .07), (1.5, .8, .14), M["kamen"]), b.box((dvere * W + .34, -.11, 1.0), (.05, .05, .16), M["zelezo"])
    if balkon:
        b.box((0, -.52, h1 + .02), (W + .1, 1.0, .10), M["prkna"])
        m_ = int((W + .1) / .20)
        for i in range(m_):
            xx = -W / 2 + (i + .5) * W / m_
            b.box((xx, -1.0, h1 + .42), (.135, .035, .62), M["svetle" if i % 2 else "tram"])
        b.box((0, -1.0, h1 + .78), (W + .16, .09, .09), M["tram"])
        for i in range(4):
            xx = -W / 2 + .1 + (W - .2) * i / 3
            b.box((xx, -1.0, h1 + 1.05), (.11, .11, 2.2), M["tram"]), b.box((xx, -.45, h1 - .16), (.12, .95, .14), M["tram"], rx=18)
        if snih:
            d.L[2].box((0, -1.0, h1 + .84), (W, .13, .06), M["snih"])
    if komin:
        xx = W * .22
        zz = zs + t * (W / 2 + .08 - xx)
        b.box((xx, D * .55, zz + .5), (.62, .62, 1.5), M["kamen"]), b.box((xx, D * .55, zz + 1.28), (.80, .80, .10), M["tram"])
        if snih:
            d.L[2].box((xx, D * .55, zz + 1.38), (.74, .74, .14), M["snih"])
    if drevo:                                                  # narovnané polínko vedle dveří
        dr = d.d("drevo")
        x0 = -W / 2 + .25 if dvere >= 0 else W / 2 - 1.75
        for j in range(7):
            for i in range(9):
                xx, r_ = x0 + .17 * i + .085 * (j % 2), rn.uniform(.070, .092)
                dr.cyl((xx, -.40, .10 + j * .148), (xx, -.03, .10 + j * .148), r_, r_, M["svetle" if rn.random() < .55 else "tram"], 6)
    return d.hotovo()


def kostel(x, y, rz=0, sviti=True):
    d = Dum(x, y, rz)
    o = d.d("lod")
    o.box((0, 5, 2.4), (6, 10, 4.8), M["omitka"])
    for y_ in (0, 10):
        o.poly([(-3, y_, 4.8), (3, y_, 4.8), (0, y_, 8.2)], M["omitka"])
    s = d.d("strecha")
    for sg in (-1, 1):
        s.box((sg * 1.62, 5, 6.45), (4.75, 10.7, .16), M["sindel"], ry=sg * 48.5), s.box((sg * 1.66, 5, 6.62), (4.4, 10.4, .15), M["snih"], ry=sg * 48.5)
    v = d.d("vez")
    v.box((-4.0, 1.2, 5.2), (2.9, 2.9, 10.4), M["omitka"]), v.box((-4.0, 1.2, 10.5), (3.2, 3.2, .25), M["tram"])
    v.cyl((-4.0, 1.2, 10.6), (-4.0, 1.2, 18.6), 2.3, .04, M["sindel"], 4)
    v.box((-4.0, 1.2, 19.0), (.08, .08, 1.0), M["zelezo"]), v.box((-4.0, 1.2, 19.1), (.46, .08, .08), M["zelezo"])
    for q, (px, py) in enumerate(((-4.0, -.27), (-5.47, 1.2))):
        ax = "x" if q == 0 else "y"
        okno(v, (px, py, 9.1), 0, (.8, 1.3), False, None, ax, -1, False)
        v.cyl((px, py - .02, 7.3) if q == 0 else (px - .02, py, 7.3), (px, py - .10, 7.3) if q == 0 else (px - .10, py, 7.3), .72, .72, M["bila"], 20)
        for w, L_ in ((40, .42), (160, .60)):                  # hodiny
            dx, dz = math.sin(rad(w)) * L_ / 2, math.cos(rad(w)) * L_ / 2
            v.box((px + dx, py - .13, 7.3 + dz) if q == 0 else (px - .13, py + dx, 7.3 + dz), (.06, .03, L_) if q == 0 else (.03, .06, L_), M["cerna"], ry=w if q == 0 else 0, rx=0 if q == 0 else -w)
    for i in range(3):
        okno(o, (-3.0, 2.8 + 2.7 * i, 2.7), 0, (.7, 1.9), sviti and i == 1, None, "y", -1), okno(o, (3.0, 2.8 + 2.7 * i, 2.7), 0, (.7, 1.9), sviti and i != 1, None, "y", 1)
    o.box((0, -.05, 1.4), (1.5, .16, 2.8), M["prkna"]), o.box((0, -.08, 2.9), (1.9, .22, .20), M["kamen"])
    okno(o, (0, -.02, 5.6), 0, (.8, .8), sviti, None)
    return d.hotovo()


_SMRK = {}


def smrk(x, y, v=6., rz=0, z=0, snih=True, seed=0):
    """Smrk ze stupňovitých jehlanů; stejná síť pro celý les."""
    q = (seed % 4, snih)
    if q not in _SMRK:
        rn = random.Random(seed % 4)
        o = Obj("smrk")
        o.cyl((0, 0, 0), (0, 0, .30), .035, .03, M["tram"], 5)
        for i in range(6):
            u = i / 5
            z0, r_ = .10 + .72 * u, .205 * (1 - u) ** .85 + .022
            n0 = len(o.bm.verts)
            o.cyl((0, 0, z0), (0, 0, z0 + .30 - .08 * u), r_, .012, M["smrk" if i % 2 else "smrk2"], 8)
            o.bm.verts.ensure_lookup_table()
            for vv in o.bm.verts[n0:]:
                if vv.co.z < z0 + .01:
                    f = rn.uniform(.80, 1.18)
                    vv.co.x, vv.co.y, vv.co.z = vv.co.x * f, vv.co.y * f, vv.co.z - rn.uniform(0, .05)
            if snih:
                o.cyl((0, 0, z0 + .085), (0, 0, z0 + .30 - .08 * u + .012), r_ * .70, .010, M["snih2" if i % 2 else "snih"], 8)
        _SMRK[q] = o.done()
        _SMRK[q].location = (0, 0, -900)
    o = bpy.data.objects.new("smrk", _SMRK[q].data)
    sc.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, rad(rz)), (v, v, v)
    return o


def hory(y=140, sir=260, vys=70, seed=1, snezna=.42, n=(46, 9), hl=46, x0=0, z0=-6, strmost=1.5, m1="skala", m2="skala2", ms="snih_hora"):
    """Hřeben z plošek: hřbet ze součtu špiček, dolů se rozbíhají žebra, nahoře sníh."""
    rn, rs = random.Random(seed), np.random.default_rng(seed)
    X = np.linspace(-sir / 2, sir / 2, n[0])
    H = np.zeros(n[0])
    for i in range(9):
        c, w, a = rn.uniform(-sir / 2, sir / 2), rn.uniform(sir * .05, sir * .14), rn.uniform(.45, 1)
        H = np.maximum(H, a * np.clip(1 - np.abs(X - c) / w / 1.6, 0, 1) ** 1.15)
    H = vys * (.34 + .66 * H + .07 * rs.random(n[0]))
    o = Obj("hory")
    R = []
    for j in range(n[1]):
        u = j / (n[1] - 1)                                     # 0 hřeben, 1 úpatí
        R.append([o.bm.verts.new((x0 + X[i] + rs.normal() * sir / n[0] * .30 * (0 < j), y - hl * u * (1 + .22 * math.sin(i * 1.9 + seed)) + rs.normal() * 1.2, z0 + H[i] * (1 - u) ** strmost + (rs.normal() * vys * .035 if 0 < j < n[1] - 1 else 0))) for i in range(n[0])])
    ms_ = [M[m1], M[m2], M[ms]]
    o.mats.extend(ms_)
    for j in range(n[1] - 1):
        for i in range(n[0] - 1):
            for tr in ((R[j][i], R[j][i + 1], R[j + 1][i]), (R[j][i + 1], R[j + 1][i + 1], R[j + 1][i])):
                f = o.bm.faces.new(tr)
                zz = f.calc_center_median().z
                f.material_index = 2 if zz > z0 + vys * snezna * rn.uniform(.80, 1.25) else rn.random() < .5
    return o.done()


def bedna(x=0, y=0, rz=0, s=(.95, .86, .60), jm="svetle"):
    d = Dum(x, y, rz)
    b = d.d("bedna")
    for i in range(4):
        b.box((0, -s[1] / 2 + s[1] * (i + .5) / 4, s[2] - .02), (s[0], s[1] / 4 - .02, .04), M[jm])
    for j in range(3):
        for sg in (-1, 1):
            z_ = .02 + (s[2] - .06) * (j + .5) / 3
            b.box((0, sg * (s[1] / 2 - .02), z_), (s[0] - .01, .035, (s[2] - .06) / 3 - .02), M[jm]), b.box((sg * (s[0] / 2 - .02), 0, z_), (.035, s[1] - .07, (s[2] - .06) / 3 - .02), M[jm])
    for a in (-1, 1):
        for c in (-1, 1):
            b.box((a * (s[0] / 2 - .06), c * (s[1] / 2 + .005), s[2] / 2 - .02), (.075, .03, s[2] - .04), M["tram"])
    return d.hotovo(.006)


def petrolejka(p, m=1., sviti=True, W=60, rz=0, zavesena=False, jm="petrolejka"):
    """Petrolejka podle prohlédnutého modelu: nádržka, cylindr s drátky, postranní trubky, čepička, držadlo. Vrací objekt a světlo."""
    o = Obj(jm)
    Z, PL = M["zelezo"], M["plamen"] if sviti else M["okno_tma"]
    rot(o, [(0, 0), (.075, 0), (.080, .02), (.074, .055), (.045, .070), (.040, .085)], Z, 10)
    rot(o, [(.036, .088), (.054, .125), (.056, .165), (.036, .215), (.034, .22)], PL, 10)
    rot(o, [(.040, .215), (.046, .235), (.040, .262), (.058, .268), (.020, .295), (0, .300)], Z, 10)
    for sg in (-1, 1):
        L_ = [(sg * .070, 0, .045), (sg * .082, 0, .10), (sg * .080, 0, .19), (sg * .060, 0, .250)]
        for a, b in zip(L_, L_[1:]):
            o.cyl(a, b, .008, .008, Z, 5)
        o.cyl((sg * .056, -.030, .115), (-sg * .040, -.052, .185), .004, .004, Z, 4)
    for i in range(7):                                         # držadlo
        w0, w1 = math.pi * i / 7, math.pi * (i + 1) / 7
        o.cyl((.076 * math.cos(w0), 0, .25 + .15 * math.sin(w0)), (.076 * math.cos(w1), 0, .25 + .15 * math.sin(w1)), .005, .005, Z, 4)
    o = o.done()
    o.scale, o.location, o.rotation_euler = (m, m, m), p, (0, 0, rad(rz))
    sv = None
    if sviti and W:
        sv = lampa(jm + "_sv", "POINT", (p[0], p[1], p[2] + .17 * m), (0, 0, 0), W, "#FFB566", shadow_soft_size=.05)
        o.visible_shadow = False
    return o, sv


# ============================================================================ zvířata
def loft(o, rady, m, zav=True, viko=True):
    """Plášť natažený přes řady bodů, konce zaslepené."""
    R = [[o.bm.verts.new(p) for p in rd] for rd in rady]
    if m not in o.mats:
        o.mats.append(m)
    ix, n = o.mats.index(m), len(rady[0])
    for A, B in zip(R, R[1:]):
        for i in range(n if zav else n - 1):
            o.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])).material_index = ix
    if viko:
        for q in (R[0][::-1], R[-1]):
            o.bm.faces.new(q).material_index = ix
    return R


def elipsa(c, rx, rz, seg=8, sklon=0.):
    """Prstenec kolmý na osu Y (sklon = o kolik je horní okraj posunutý dopředu)."""
    return [(c[0] + rx * math.cos(w), c[1] - sklon * rz * math.sin(w), c[2] + rz * math.sin(w)) for w in (2 * math.pi * (i + .5) / seg for i in range(seg))]


def _dil(o, x, y, rz, m=1., stred=(0, 0, 0)):
    """Díl zvířete s osou otáčení ve svém kloubu."""
    bmesh.ops.translate(o.bm, vec=-V(stred), verts=list(o.bm.verts))
    bmesh.ops.recalc_face_normals(o.bm, faces=list(o.bm.faces))
    q = o.done()
    q.scale = (m, m, m)
    q.location = V((x, y, 0)) + Rz(rz) @ (V(stred) * m)
    q.rotation_euler = (0, 0, rad(rz))
    q["rz"] = rz
    return q


def krava(x, y, rz=0, m=1., zvonec=True, jm="krava"):
    """Simentálský skot z Bernska: rezavé strakaté tělo, bílá hlava, klopené uši, rohy, zvonec. Vrací (tělo, hlava, ocas); hlava se kývá kolem krku."""
    H, B, T, R, K = ma("krava", "#7C4C33"), ma("krava_sv", "#BDB29C"), ma("krava_tm", "#352A21"), ma("roh", "#BDAE8E"), ma("vemeno", "#A97F6C")
    o = Obj(jm)
    osa = ((-.80, 1.02, .14, .20), (-.62, .99, .26, .36), (-.25, .96, .32, .40), (.25, .94, .36, .43), (.66, .99, .33, .38), (.88, 1.05, .22, .28), (.96, 1.08, .09, .13))
    rn = random.Random(4)
    rady = []
    for i, y_ in enumerate((-.80, -.70, -.60, -.48, -.35, -.22, -.08, .08, .24, .40, .56, .72, .88, .96)):
        z_, rx, rz_ = (np.interp(y_, [q[0] for q in osa], [q[j] for q in osa]) for j in (1, 2, 3))
        rady.append([(q[0], q[1] + (rn.uniform(-.045, .045) if 0 < i < 12 else 0), q[2]) for q in elipsa((0, y_, z_), rx, rz_, 12)])
    loft(o, rady, H)
    o.mats.append(B)
    bmesh.ops.triangulate(o.bm, faces=list(o.bm.faces), quad_method="ALTERNATE")
    for f in o.bm.faces:                                       # bílé fleky po celých ploškách
        c = f.calc_center_median()
        if c.z < .66 or any((c.y - y_) ** 2 / a_ ** 2 + (c.z - z_) ** 2 / b_ ** 2 < 1 for y_, z_, a_, b_ in ((-.50, 1.22, .17, .26), (.02, .80, .20, .24), (.46, 1.24, .22, .22))):
            f.material_index = 1
    for sx, y_ in ((.19, -.56), (-.19, -.56), (.21, .70), (-.21, .70)):
        o.cyl((sx, y_, .80), (sx, y_ + .03, .40), .112, .062, H, 6), o.cyl((sx, y_ + .03, .42), (sx, y_, .08), .060, .048, B, 6), o.cyl((sx, y_ - .01, .10), (sx, y_ - .02, 0), .058, .070, T, 6)
    o.ball((0, .42, .55), (.19, .22, .13), K, 1)
    tl = _dil(o, x, y, rz, m)
    c = Obj(jm + "_ocas")
    c.cyl((0, .93, 1.24), (0, 1.03, 1.02), .035, .028, H, 5), c.cyl((0, 1.03, 1.03), (0, 1.04, .62), .026, .018, H, 5), c.ball((0, 1.04, .52), (.045, .045, .13), B, 1)
    oc = _dil(c, x, y, rz, m, (0, .93, 1.24))
    h = Obj(jm + "_hlava")
    loft(h, [elipsa((0, y_, z_), rx, rz_) for y_, z_, rx, rz_ in ((-.56, 1.02, .215, .33), (-.76, 1.08, .175, .29), (-.98, 1.20, .130, .205))], H)
    loft(h, [elipsa((0, y_, z_), rx, rz_, 6) for y_, z_, rx, rz_ in ((-.56, .74, .055, .10), (-.70, .79, .045, .11), (-.80, .86, .020, .06))], H)      # lalok pod krkem
    loft(h, [elipsa((0, y_, z_), rx, rz_, 8, .5) for y_, z_, rx, rz_ in ((-.93, 1.36, .105, .110), (-1.02, 1.365, .152, .158), (-1.16, 1.30, .140, .160), (-1.30, 1.21, .112, .122))], B)
    loft(h, [elipsa((0, y_, z_), rx, rz_, 8, .5) for y_, z_, rx, rz_ in ((-1.28, 1.215, .112, .120), (-1.37, 1.16, .128, .116), (-1.45, 1.115, .114, .088))], B)
    loft(h, [elipsa((0, y_, z_), rx, rz_, 8, .5) for y_, z_, rx, rz_ in ((-1.43, 1.125, .106, .080), (-1.485, 1.095, .088, .062))], ma("mulec", "#8E6A5F"))
    h.ball((0, -1.03, 1.51), (.095, .075, .050), H, 1)        # čupřina mezi rohy
    for sg in (-1, 1):
        h.ball((sg * .046, -1.492, 1.118), (.020, .014, .017), T, 1)
        h.ball((sg * .138, -1.105, 1.372), (.030, .046, .046), ma("krava_oko", "#17110C"), 1), h.ball((sg * .165, -1.120, 1.392), (.008, .012, .012), ma("lesk", "#E8E0CC"), 1)
        h.ball((sg * .134, -1.095, 1.412), (.034, .058, .022), H, 1)                            # víčko
        z0, z1, zt, z3 = ((sg * a_, b_, c_) for a_, b_, c_ in ((.125, -.985, 1.445), (.235, -.995, 1.325), (.300, -.905, 1.165), (.215, -.875, 1.335)))
        h.poly([z0, z1, zt], B), h.poly([z0, zt, z3], B)      # klopené ucho
        for (p_, q_, r0, r1) in (((.075, -.99, 1.475), (.200, -1.00, 1.535), .040, .033), ((.200, -1.00, 1.535), (.285, -1.09, 1.610), .033, .022)):
            h.cyl((sg * p_[0], *p_[1:]), (sg * q_[0], *q_[1:]), r0, r1, R, 6)
        h.cyl((sg * .285, -1.09, 1.610), (sg * .270, -1.18, 1.715), .022, .004, T, 6)
    if zvonec:
        loft(h, [elipsa((0, -.80, 1.105), .170 + d, .277 + d) for d in (0, .012)] + [elipsa((0, -.87, 1.142), .156 + d, .252 + d) for d in (.012, 0)], ma("remen_k", "#4A2E1C"), viko=False)
        h.cyl((0, -.85, .87), (0, -.86, .69), .052, .090, M["mosaz"], 8)
    hl = _dil(h, x, y, rz, m, (0, -.62, 1.08))
    return tl, hl, oc


def prase(x, y, rz=0, m=1., barva="#A67F6C", jm="prase"):
    """Prase: soudek na krátkých nohách, rypák, klopené uši. Vrací (tělo, hlava)."""
    H, T = ma("prase" + barva, barva), ma("prase_tm", "#5E4338")
    o = Obj(jm)
    loft(o, [elipsa((0, y_, z_), rx, rz_) for y_, z_, rx, rz_ in ((-.44, .46, .14, .17), (-.30, .44, .20, .23), (0, .42, .235, .255), (.30, .43, .225, .245), (.47, .46, .13, .16), (.52, .47, .05, .06))], H)
    for sx, y_ in ((.13, -.28), (-.13, -.28), (.14, .32), (-.14, .32)):
        o.cyl((sx, y_, .34), (sx, y_, .07), .070, .042, H, 6), o.cyl((sx, y_, .08), (sx, y_ - .01, 0), .042, .048, T, 6)
    for i in range(6):                                         # zakroucený ocásek
        w0, w1 = i * 1.15, (i + 1) * 1.15
        o.cyl((.035 * math.cos(w0), .52 + .018 * i, .52 + .035 * math.sin(w0)), (.035 * math.cos(w1), .52 + .018 * (i + 1), .52 + .035 * math.sin(w1)), .012, .011, H, 4)
    tl = _dil(o, x, y, rz, m)
    h = Obj(jm + "_hlava")
    loft(h, [elipsa((0, y_, z_), rx, rz_) for y_, z_, rx, rz_ in ((-.36, .47, .17, .20), (-.52, .50, .155, .17), (-.66, .46, .105, .115), (-.76, .42, .072, .072), (-.82, .41, .066, .064))], H)
    h.cyl((0, -.815, .41), (0, -.845, .41), .074, .072, ma("rypak", "#8F6353"), 8)
    for sg in (-1, 1):
        h.ball((sg * .026, -.848, .412), (.012, .008, .017), T, 1)
        h.ball((sg * .108, -.625, .535), (.017, .020, .022), ma("krava_oko", "#17110C"), 1), h.ball((sg * .122, -.634, .546), (.006, .007, .007), ma("lesk", "#E8E0CC"), 1)
        h.poly([(sg * .05, -.50, .655), (sg * .15, -.48, .640), (sg * .17, -.66, .60), (sg * .13, -.72, .555)], H), h.poly([(sg * .05, -.50, .650), (sg * .13, -.72, .552), (sg * .07, -.62, .610)], H)
    hl = _dil(h, x, y, rz, m, (0, -.38, .48))
    return tl, hl


def natoc(o, rx=0, ry=0, rz=0):
    """Otočení dílu zvířete kolem jeho kloubu, ve vlastních osách zvířete."""
    o.rotation_euler = (Rz(o["rz"] + rz) @ Rx(rx) @ Ry(ry)).to_euler()


# ============================================================================ nábytek a nářadí
def stul(x, y, rz=0, s=(1.5, .85, .76), jm="svetle"):
    d = Dum(x, y, rz)
    o = d.d("stul")
    n = 4
    for i in range(n):
        o.box((0, -s[1] / 2 + s[1] * (i + .5) / n, s[2] - .025), (s[0], s[1] / n - .008, .05), M[jm])
    for a in (-1, 1):
        for c in (-1, 1):
            o.box((a * (s[0] / 2 - .10), c * (s[1] / 2 - .08), s[2] / 2 - .03), (.085, .085, s[2] - .05), M["tram"])
        o.box((a * (s[0] / 2 - .10), 0, s[2] - .11), (.05, s[1] - .2, .10), M["tram"])
    for c in (-1, 1):
        o.box((0, c * (s[1] / 2 - .08), s[2] - .11), (s[0] - .2, .04, .10), M["tram"])
    return d.hotovo(.004)


def lavice(x, y, rz=0, s=(1.3, .30, .44), jm="tram"):
    d = Dum(x, y, rz)
    o = d.d("lavice")
    o.box((0, 0, s[2] - .025), (s[0], s[1], .05), M["svetle"])
    for a in (-1, 1):
        for c in (-1, 1):
            o.cyl((a * (s[0] / 2 - .14), c * .09, s[2] - .04), (a * (s[0] / 2 - .08), c * .13, 0), .028, .022, M[jm], 6)
    return d.hotovo()


def zidle(x, y, rz=0, jm="tram", sedak="svetle", z=0, m=1.):
    d = Dum(x, y, rz, z, m)
    o = d.d("zidle")
    o.box((0, 0, .45), (.42, .42, .045), M[sedak])
    for a in (-1, 1):
        o.box((a * .18, -.18, .22), (.045, .045, .44), M[jm]), o.box((a * .18, .19, .48), (.045, .045, .96), M[jm])
    for z_ in (.68, .82, .94):
        o.box((0, .19, z_), (.36, .03, .075), M[jm])
    for y_ in (-.18, .19):
        o.box((0, y_, .20), (.34, .03, .03), M[jm])
    return d.hotovo()


def miska(p, r_=.085, m="plech", obsah=None, naklon=0):
    o = rot(Obj("miska"), [(0, 0), (r_ * .55, 0), (r_ * .92, .035), (r_, .058), (r_ * 1.06, .060), (r_ * .90, .050), (r_ * .5, .012), (0, .010)], M[m], 10)
    if obsah:
        o.cyl((0, 0, .030), (0, 0, .040), r_ * .86, r_ * .86, M[obsah] if obsah in M else obsah, 10)
    q = o.done()
    q.location, q.rotation_euler = p, (rad(naklon), 0, 0)
    return q


def svicka(p, h=.12, W=22):
    o = Obj("svicka")
    o.cyl((0, 0, 0), (0, 0, .015), .055, .050, M["plech"], 10), o.cyl((0, 0, .015), (0, 0, h), .020, .017, M["bila"], 8), o.cyl((0, 0, h), (0, 0, h + .015), .003, .003, M["cerna"], 4)
    o = o.done()
    o.location = p
    f = Obj("plamen")
    rot(f, [(0, 0), (.014, .016), (.010, .038), (0, .070)], M["plamen"], 6)
    f = f.done()
    f.location, f.visible_shadow = (p[0], p[1], p[2] + h + .008), False
    return o, f, lampa("svicka_sv", "POINT", (p[0], p[1], p[2] + h + .06), (0, 0, 0), W, "#FFAE5C", shadow_soft_size=.035)


def zaves_lampa(p, strop, W=70, barva="#FFB968"):
    """Petrolejová lampa se stínidlem nad stolem."""
    o = Obj("zaves")
    rot(o, [(.03, .16), (.06, .14), (.20, .02), (.215, .0), (.20, .01), (.05, .125), (.02, .14)], ma("stinidlo", "#5A6A55"), 12)
    o.cyl((0, 0, .15), (0, 0, strop - p[2]), .008, .008, M["zelezo"], 5)
    rot(o, [(0, -.11), (.06, -.10), (.07, -.06), (.03, -.03), (0, -.03)], M["mosaz"], 10)
    rot(o, [(.022, -.03), (.034, .0), (.030, .05), (.018, .10)], M["plamen"], 8)
    o = o.done()
    o.location, o.visible_shadow = p, False
    return o, lampa("zaves_sv", "POINT", (p[0], p[1], p[2] - .02), (0, 0, 0), W, barva, shadow_soft_size=.06)


def kamna(x, y, rz=0, sviti=True):
    """Kachlová kamna se sedátkem."""
    ma("kachle", "#5E7265", "sindel", .22, .22, barva=.16)
    d = Dum(x, y, rz)
    o = d.d("kamna")
    o.box((0, 0, .10), (1.0, .86, .20), M["kamen"]), o.box((0, 0, .75), (.92, .78, 1.1), M["kachle"]), o.box((0, 0, 1.33), (1.0, .86, .07), M["kamen"]), o.box((0, .08, 1.62), (.70, .55, .50), M["kachle"]), o.box((0, .08, 1.90), (.78, .62, .06), M["kamen"])
    o.box((0, -.40, .55), (.34, .04, .30), M["zelezo"]), o.box((0, -.425, .55), (.24, .02, .18), M["plamen" if sviti else "cerna"])
    for i in range(3):
        o.box((-.08 + .08 * i, -.44, .55), (.018, .02, .20), M["zelezo"])
    return d.hotovo(.008)


def konev(p, m=1., rz=0):
    """Konev na mléko."""
    o = Obj("konev")
    rot(o, [(0, 0), (.15, 0), (.16, .02), (.16, .34), (.145, .37), (.075, .46), (.075, .52), (.095, .535), (.095, .56), (.05, .58), (0, .58)], M["plech"], 12)
    for sg in (-1, 1):
        L_ = [(sg * .078, 0, .51), (sg * .15, 0, .53), (sg * .17, 0, .45), (sg * .14, 0, .38)]
        for a, b in zip(L_, L_[1:]):
            o.cyl(a, b, .010, .010, M["zelezo"], 5)
    q = o.done()
    q.location, q.scale, q.rotation_euler = p, (m, m, m), (0, 0, rad(rz))
    return q


def kbelik(p, m=1., jm="svetle", dnem=False):
    o = Obj("kbelik")
    rot(o, [(0, .02), (.115, .02), (.115, 0), (.125, 0), (.155, .27), (.140, .27), (.112, .05), (0, .05)], M[jm], 12)
    for z_, r_ in ((.07, .134), (.22, .152)):
        rot(o, [(r_ - .004, z_ - .014), (r_ + .003, z_ - .014), (r_ + .005, z_ + .014), (r_ - .002, z_ + .014)], M["zelezo"], 12)
    q = o.done()
    q.location, q.scale = (p[0], p[1], p[2] + (.27 * m if dnem else 0)), (m, m, m)
    q.rotation_euler = (math.pi if dnem else 0, 0, 0)
    return q


def koryto(x, y, rz=0, L=1.7, obsah=True):
    d = Dum(x, y, rz)
    o = d.d("koryto")
    for sg in (-1, 1):
        o.box((0, sg * .17, .21), (L, .035, .30), M["svetle"], rx=-sg * 16), o.box((sg * L / 2, 0, .20), (.045, .42, .34), M["tram"]), o.box((sg * L * .34, 0, .05), (.09, .50, .10), M["tram"])
    o.box((0, 0, .085), (L, .22, .03), M["svetle"])
    if obsah:
        rn = random.Random(4)
        o.box((0, 0, .19), (L - .05, .30, .10), ma("pomyje", "#5E4E33"))
        for i in range(26):
            o.ball((rn.uniform(-L * .46, L * .46), rn.uniform(-.11, .11), .245 + rn.uniform(-.01, .02)), (rn.uniform(.030, .050), rn.uniform(.028, .042), .026), ma("brambora", "#93774C") if rn.random() < .6 else ma("slupka", "#6E5A38"), 1)
    return d.hotovo()


def stebla(o, bod_, n, rn, delka=(.10, .26), A="seno", B="seno2"):
    """Stébla: většina leží na povrchu (kresba sena), část trčí ven. bod_() → (místo, směr ven)."""
    for i in range(n):
        q, ven = bod_()
        t = ven.cross(V((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-1, 1)))).normalized()
        if i % 4:
            d = t * rn.uniform(*delka) * 1.25
            o.cyl(q - d / 2 + ven * .010, q + d / 2 + ven * rn.uniform(.012, .035), .0065, .0045, M[A if i % 3 else B], 3)
        else:
            d = (ven * .8 + t).normalized() * rn.uniform(*delka)
            o.cyl(q * .985, q + d, .006, .002, M[A if i % 8 else B], 3)


def seno(x, y, z, sx, sy, sz, seed=0, n=90, jm="seno"):
    """Hromada sena: hrbol z plošek a stébla na povrchu i trčící."""
    rn = random.Random(seed)
    o = Obj("seno")
    o.ball((0, 0, 0), (sx, sy, sz), M[jm], 3)
    for v in o.bm.verts:
        v.co *= 1 + rn.uniform(-.10, .10)
        v.co.z = max(v.co.z, -.02)

    def bod_():
        w, u = rn.uniform(0, 6.28), rn.uniform(0, 1) ** .6
        q = V((math.cos(w) * sx * u, math.sin(w) * sy * u, sz * math.sqrt(max(0, 1 - u * u))))
        return q, V((q.x / sx ** 2, q.y / sy ** 2, q.z / sz ** 2 + .05)).normalized()
    stebla(o, bod_, n * 3, rn, jm != "seno" and (.1, .26) or (.10, .26), jm)
    q = o.done()
    q.location = (x, y, z)
    return q


def otep(m=1.):
    """Obrovská otep sena svázaná provazy (nosila se na zádech); popruhy vedou přes ramena."""
    L_ = ma("provaz", "#4E3B26")
    rn = random.Random(3)
    o = Obj("otep")
    o.ball((0, 0, 0), (.62, .54, .50), M["seno"], 3)
    for v in o.bm.verts:
        w = math.atan2(v.co.y, v.co.x)
        v.co *= 1 + .06 * math.sin(4 * w + v.co.z * 5) + rn.uniform(-.05, .05)

    def bod_():
        q = V((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized()
        return V((q.x * .62, q.y * .54, q.z * .50)), q
    stebla(o, bod_, 620, rn, (.14, .34))
    for a, x in ((0, 0), (90, -.20), (90, .22)):
        for i in range(20):
            w0, w1 = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
            q = (lambda w: V((.665 * math.cos(w), 0, .545 * math.sin(w)))) if a == 0 else (lambda w: V((x, .565 * math.cos(w), .53 * math.sin(w))))
            o.cyl(q(w0), q(w1), .017, .017, L_, 5)
    q = o.done()
    q.scale = (m, m, m)
    return q


def plot(x0, y0, x1, y1, h=.95, mez=.0, jm="tram"):
    """Tyčkový plot mezi dvěma body."""
    L_ = math.hypot(x1 - x0, y1 - y0)
    d = Dum(x0, y0, math.degrees(math.atan2(y1 - y0, x1 - x0)))
    o = d.d("plot")
    rn = random.Random(int(abs(x0 * 7 + y1 * 13)))
    n = max(2, int(L_ / 1.5) + 1)
    for i in range(n):
        o.cyl((L_ * i / (n - 1), 0, -.1), (L_ * i / (n - 1) + rn.uniform(-.03, .03), rn.uniform(-.03, .03), h), .050, .042, M[jm], 6)
    for z_ in (.35, .62, .86):
        o.cyl((-.1, .04, z_ * h + rn.uniform(-.03, .03)), (L_ + .1, .04, z_ * h + rn.uniform(-.03, .03)), .034, .030, M["svetle"], 5)
    return d.hotovo()


# ============================================================================ herci
CEPICE = ("plstak", "burinka", "bekovka", "maska0", "maska1", "maska2")


class Herec(Muz):
    """Postava připravená pro kresbu: bez obrysového pláště (linky kreslí kresba.py), s vybranou čepicí, volitelně jako přebarvený dvojník."""
    N_ = {}

    def __init__(self, jm, cepice=(), barvy=None, jmeno=None):
        poradi = Herec.N_.get(jm, 0)
        Herec.N_[jm] = poradi + 1
        if not poradi:
            nacti(jm)
            for m in {m for o in bpy.data.collections[jm].objects if o.type == "MESH" for m in o.data.materials if m}:
                z = m.name.split(".")[0]                       # lemy ztmavit do barvy oděvu, duhovky mužů ztlumit
                if z.startswith("lem_") and bpy.data.materials.get("svetr_" + z[4:]):
                    c = next(q for q in bpy.data.materials["svetr_" + z[4:]].node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value
                    next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*[q * .62 for q in c[:3]], 1)
                elif z == "muz_duhovka":
                    next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = kresba_srgb("#5E6E5C")
        kusy = [o for o in bpy.data.collections[jm].objects if o.type == "MESH" and o.name not in (jm, jm + "_Oblicej")]
        super().__init__(jm, None if not poradi else str(poradi))
        self.kusy = kusy
        if poradi:
            self.kusy = []
            for o in kusy:
                q = o.copy()
                sc.collection.objects.link(q)
                q["zaklad"] = o.name
                q.parent = self.arm
                next(m for m in q.modifiers if m.type == "ARMATURE").object = self.arm
                self.kusy.append(q)
        cepice = (cepice,) if isinstance(cepice, str) else cepice
        for o in self.kusy:
            z = o.get("zaklad", o.name).rsplit("_", 1)[-1]
            o.hide_render = z in CEPICE and z not in cepice
        for o in (self.body, self.face, *self.kusy):
            for m in o.modifiers:
                if m.type == "SOLIDIFY":
                    m.show_render = False
        if barvy:
            for o in (self.body, self.face, *self.kusy):
                hit = [(i, m) for i, m in enumerate(o.data.materials) if m and any(m.name.split(".")[0].split("_#")[0].endswith(b) for b in barvy)]
                if hit:
                    o.data = o.data.copy()
                    for i, m in hit:
                        b = next(b for b in barvy if m.name.split(".")[0].split("_#")[0].endswith(b))
                        o.data.materials[i] = mat(f"{m.name}_{barvy[b]}", barvy[b])
        self.klic = f"{jm}#{poradi}"
        v = self.hd["hips"].z
        MIRY[self.klic] = (v, self.hd["foot.L"].z, v * .80, .16 if v < .7 else .27 if jm != "Sedlak" else .33)
        self.vys = v / .95

    def _kde(self, x, y, yaw, z, d, kw):
        """Doplní do pózy d změny kw; l, r, ld, rd, lp, rp, lpole, rpole, kol = totéž jako velká písmena, ale v prostoru těla."""
        self.b = lambda p: tuple(tel(x, y, yaw, (p[0], p[1], p[2] + z)))
        self.n = lambda v: tuple(Rz(yaw) @ V(v))
        for n, v in kw.items():
            if n in ("l", "r"):
                d[n.upper()] = self.b(v)
            elif n in ("ld", "rd", "lp", "rp", "lpole", "rpole"):
                d[n[0].upper() + n[1:]] = self.n(v)
            elif n == "kol":
                d["kolena"] = self.n(v)
            else:
                d[n] = v(d[n]) if callable(v) else v
        self.poza(**d)
        return d

    def stoj(self, x, y, yaw, z=0, **kw):
        d = stoj(self.klic, x, y, yaw)
        if z:
            for n in ("hip", "L", "R"):
                d[n] = (*d[n][:2], d[n][2] + z)
            for n in ("fL", "fR"):
                d[n] = (*d[n][:2], d[n][2] + z, *d[n][3:])
        return self._kde(x, y, yaw, z, d, kw)

    def jdi(self, d, draha, z=0, **kw):
        """Chůze po dráze draha(d) → (x, y, yaw); krok úměrný výšce."""
        m = self.vys
        o = jdi(self.klic, d, draha, delka=kw.pop("delka", .95 * m), zdvih=kw.pop("zdvih", .05 * m), houp=.015 * m, mach=kw.pop("mach", .16 * m), sire=.11 * m)
        x, y, yaw = draha(d)
        zz = z if callable(z) else (lambda x_, y_: z)
        for n in ("L", "R"):
            o[n] = (*o[n][:2], o[n][2] + zz(x, y))
        o["hip"] = (*o["hip"][:2], o["hip"][2] + zz(x, y))
        for n in ("fL", "fR"):
            o[n] = (*o[n][:2], o[n][2] + zz(o[n][0], o[n][1]), *o[n][3:])
        return self._kde(x, y, yaw, zz(x, y), o, kw)

    def sed(self, x, y, yaw, vys=.47, dop=.40, z=0, **kw):
        """Sedí na lavici ve výšce vys; dop = jak daleko před tělem jsou chodidla."""
        m = self.vys
        b = lambda *p: tuple(tel(x, y, yaw, p))
        n = lambda v: tuple(Rz(yaw) @ V(v))
        hz = z + vys + .10 * m
        d = dict(hip=(x, y, hz), yaw=yaw, pitch=0, bend=4, hlava=(0, 0), L=b(.17 * m, -.30 * m, hz + .02), R=b(-.17 * m, -.30 * m, hz + .02), Ld=n((-.3, -1, -.1)), Rd=n((.3, -1, -.1)),
                 fL=(*b(.11 * m, -dop * m, z + self.hd["foot.L"].z), yaw + 6, 0), fR=(*b(-.11 * m, -dop * m, z + self.hd["foot.L"].z), yaw - 6, 0), kolena=n((0, -1, .25)), pest=(30, 30))
        return self._kde(x, y, yaw, z, d, kw)

    def prsty(self, s, uhly):
        """Jednotlivé prsty: uhly = {kost: ohnutí ve stupních} přes pěst."""
        for b in self.P:
            for n, a in uhly.items():
                if b.name.startswith(n) and b.name.endswith(s):
                    b.rotation_mode = "XYZ"
                    b.rotation_euler = (rad(a), 0, 0)


def klin(x, y, yaw, body, jm="ty"):
    """Sukně a zástěra splývající vsedě přes kolena k botám. body = (dopředu, výška, půlka šířky, převis krajů) od pasu k lemu."""
    m = {n: next(q for q in bpy.data.materials if q.name.split(".")[0] == n) for n in (jm + "_sukne", jm + "_zastera", "zaplata")}
    o = Obj("klin")
    for n, uzsi, dz, rad_, zah in ((jm + "_sukne", 1., 0, body, .016), (jm + "_zastera", .66, .014, body[:-1], .008)):
        loft(o, [[(u * uzsi * hw, y_ - dz - (zah * (j % 2) if i > 2 else 0), z_ + dz - pad * u * u) for j, u in enumerate(np.linspace(-1, 1, 9))] for i, (y_, z_, hw, pad) in enumerate(rad_)], m[n], zav=False, viko=False)
    (y0, z0, *_), (y1, z1, *_) = body[3:5]
    o.box((.055, (y0 + y1) / 2 - .034, z0 * .3 + z1 * .7), (.075, .012, .075), m["zaplata"])
    o = o.done()
    o.location, o.rotation_euler = (x, y, 0), (0, 0, rad(yaw))
    return o


def bez(o, *mat_):
    """Odstraní z objektu plošky s danými materiály (třeba šálu)."""
    import bmesh
    o.data = o.data.copy()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    ix = {i for i, m in enumerate(o.data.materials) if m and m.name.split(".")[0] in mat_}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ix], context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def kam_yaw(x, y, tx=0., ty=0.):
    """Natočení postavy stojící v (x, y), která se dívá na (tx, ty)."""
    return math.degrees(math.atan2(tx - x, y - ty))


def obloha(barva="#2F3B40", sila=.35):
    w = bpy.data.worlds.get("nebe") or bpy.data.worlds.new("nebe")
    sc.world, w.use_nodes = w, True
    q = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND")
    q.inputs[0].default_value, q.inputs[1].default_value = kresba_srgb(barva), sila


def kresba_srgb(h):
    from jadro3d import srgb
    return srgb(h)
