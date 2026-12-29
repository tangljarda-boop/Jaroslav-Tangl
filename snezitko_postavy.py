"""
Kroje do sněžítek („Silvestr ve světě“). Španělsko: Marmodl ve flamenkových šatech s puntíky a volány, Jarpos v bílé košili s vestičkou, rudou šerpou
a cordobským kloboukem (pod kalhotami má červené trenky), Kubmod v rudé vestičce. Japonsko: Marmodl v kimonu s pásem obi, Jarpos v indigovém samue
s čelenkou, Kubmod v modrém happi, mnich od zvonu. Šije se na stávající low-poly postavy.
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P snezitko_postavy.py -- jméno …
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus_postavy import *          # noqa: E402,F403 – celé dosavadní šití
from bus_postavy import BEZ_J, BEZ_M, DOLE_J, DOLE_M, HLADKA, KRK_J, KRK_M, PAZE_J, PAZE_M, TRUP_J, TRUP_M, M_, Kroj, bez_masle, elipsa, kluk, kus, motylek, nalady, plat, svetr, trup, trup_m, ucesat, uloz          # noqa: E402
from salat_modely import PUNTIKY, sukne          # noqa: E402
from mathutils.bvhtree import BVHTree          # noqa: E402
from svycarsko_modely import prstence          # noqa: E402

ZLATO = lambda: mat("kroj_zlato", "#F2B93B", .32, metal=.55)
RUDA = lambda: mat("kroj_ruda", "#D0142C", .75)


def volan(s, R, m, vaha, n=24, kroky=None):
    """Volán: prstence (poloosa x, y, výška, zvlnění); liché body se vlní ven, sudé dovnitř."""
    s.prsten([[((rx * (1 + a * (-1) ** i)) * math.sin(w), .006 - (ry * (1 + a * (-1) ** i)) * math.cos(w), z + .22 * a * (-1) ** i * rx) for i, w in ((i, 2 * math.pi * (i + .5) / n) for i in range(n))] for rx, ry, z, a in R], m, vaha)


def puntiky(s, rx, ry, z, r_, n, m, vaha, faze=0., sklon=0.):
    """Řada puntíků nalepených na zvon sukně; sklon = o kolik je dole širší (na metr)."""
    for i in range(n):
        w = 2 * math.pi * (i + faze) / n
        N = V((math.sin(w) / rx, -math.cos(w) / ry, 0)).normalized()
        c, e = V((rx * math.sin(w), .006 - ry * math.cos(w), z)) + N * .004, V((-N.y, N.x, 0))
        h = (V((0, 0, 1)) - N * sklon).normalized()
        s.prsten([[c + (e * math.cos(q) + h * math.sin(q)) * r_ for q in (2 * math.pi * j / 6 for j in range(6))]], m, vaha, c)


def zvon(z0, z1):
    """Váhy dlouhé sukně: vepředu a po stranách stehna, vzadu víc pánev."""
    def f(q):
        u = max(0, min(1, (z0 - q.z) / (z0 - z1)))
        w_ = u * (.90 if q.y < .006 else .62)
        s_ = min(1, max(0, .5 + q.x / .20))
        return {"hips": 1 - w_, "thigh.L": w_ * s_, "thigh.R": w_ * (1 - s_)}
    return f


# ============================================================================ Španělsko
def Marmodl_es():
    N, n = "Marmodl_es", "marmodl_es"
    a, b, f = svetr("Marmodl", N, ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.07, .10), None, "#CE1230", "#FFF3E0", KRK_M, DOLE_M, PUNTIKY + PUNTIKY)
    SAT, BI, RU, LI, ZL, PUN, BOT = M_["svetr_" + n], mat(n + "_bila", "#FFF6E8", .9), RUDA(), mat(n + "_list", "#2F8F5B", .8), ZLATO(), mat(n + "_puncochy", "#2A1A22", .8), mat(n + "_boty", "#B80F28", .35)
    TM = mat(n + "_tmava", "#8E0A20", .85)
    s = Kroj(b, [SAT, BI, RU, LI, ZL, PUN, BOT, TM])
    bez_masle(f)
    s.barva(lambda q, c: q.startswith("lem_"), BI)
    s.barva(lambda q, c: q in ("zena_dzinsy", "zena_dzinsy_manzeta"), PUN)
    s.barva(lambda q, c: q in ("zena_ruzova_svetla", "zena_magenta", "zena_bila") and c.z < .3, BOT)
    va = zvon(.955, .10)
    volan(s, [(.196, .152, .960, 0), (.232, .186, .80, 0), (.250, .206, .62, 0), (.262, .220, .52, 0)], RU, va)      # přiléhavá sukně, pod ní tři volány
    for z0, z1, r0, r1, m in ((.60, .40, .252, .335, RU), (.45, .24, .285, .400, TM), (.28, .065, .320, .470, RU)):
        volan(s, [(r0, r0 * .86, z0, 0), (r0 + (r1 - r0) * .45, (r0 + (r1 - r0) * .45) * .88, z0 - (z0 - z1) * .45, .035), (r1, r1 * .90, z1, .075)], m, va)
        volan(s, [(r1 * 1.012, r1 * .912, z1 + .026, .066), (r1 * 1.02, r1 * .92, z1 - .004, .078), (r1 * .985, r1 * .885, z1 - .004, .078)], BI, va)
    for z, rx, ry, n_, fa in ((.87, .218, .172, 9, 0), (.76, .240, .196, 9, .5), (.66, .250, .204, 10, 0)):
        puntiky(s, rx, ry, z, .021, n_, BI, va, fa, .12)
    volan(s, [(.128, .106, 1.352, 0), (.188, .150, 1.318, .03), (.246, .196, 1.262, .070)], RU, "chest")      # volán kolem ramen
    volan(s, [(.249, .199, 1.276, .064), (.254, .204, 1.254, .072), (.243, .193, 1.254, .072)], BI, "chest")
    P0, P1 = V(PAZE_M[1]), V(PAZE_M[2])                           # rozšířené volány na zápěstích
    o_ = (P1 - P0).normalized()
    e1, e2 = o_.cross(V((0, 1, 0))).normalized(), V((0, 1, 0))
    for sg, st in ((1, ".L"), (-1, ".R")):
        for u0, u1, r0, r1, m in ((.42, .78, .052, .098, RU), (.62, .99, .058, .118, BI)):
            R = []
            for u, r_, am in ((u0, r0, 0), ((u0 + u1) / 2, (r0 + r1) / 2, .04), (u1, r1, .09)):
                c = P0.lerp(P1, u)
                R.append([(sg * q.x, q.y, q.z) for q in (c + (e1 * math.cos(w) + e2 * math.sin(w)) * r_ * (1 + am * (-1) ** i) for i, w in ((i, 2 * math.pi * i / 16) for i in range(16)))])
            s.prsten(R, m, "forearm" + st)
    c = V((.135, -.045, 1.735))                                   # karafiát ve vlasech
    X = V((.80, -.52, .28)).normalized()
    A = X.cross(V((0, 0, 1))).normalized()
    B = X.cross(A)
    for r_, h, k_, m, fa in ((.078, .000, 7, RU, 0), (.060, .020, 6, RU, .5), (.040, .036, 5, TM, .2), (.022, .048, 4, RU, .6)):
        for i in range(k_):
            w = 2 * math.pi * (i + fa) / k_
            d, e = A * math.cos(w) + B * math.sin(w), -A * math.sin(w) + B * math.cos(w)
            s.prsten([[c + X * h, c + X * (h + .012) + d * r_ * .62 + e * r_ * .42, c + X * (h + .026) + d * r_, c + X * (h + .012) + d * r_ * .62 - e * r_ * .42]], m, "head", c + X * (h + .004) + d * r_ * .55)
    for w in (-.5, 2.4):
        d = A * math.cos(w) + B * math.sin(w)
        s.prsten([[c, c + d * .07 + X * .008, c + d * .115, c + d * .07 - X * .012]], LI, "head", c + d * .06)
    H_ = lambda r_, w, y: V((r_ * math.sin(w), y + .10 * (r_ * math.cos(w)), 1.732 + r_ * 1.06 * math.cos(w)))      # peineta: zlatý hřeben za temenem
    plat(s, [H_(.150 if i % 2 else .166, math.radians(-82 + 164 * i / 16), .078) for i in range(17)][::-1], ZL, "head", .014)
    for i in range(6):
        w = math.radians(-65 + 26 * i)
        plat(s, [H_(r_, w + d, .073) for r_, d in ((.095, 0), (.118, .11), (.140, 0), (.118, -.11))], RU, "head", .006)
    for sg in (-1, 1):                                            # velké kruhy v uších
        s.koule((sg * .146, -.012, 1.592), (.011,) * 3, ZL, "head")
        s.tor((sg * .152, -.012, 1.548), (0, .034, 0), (0, 0, .034), .0065, ZL, {"head": 1}, 12, 5)
    s.hotovo()
    uloz(N, [a, b, f])


def vesta(s, m, le, y, z0, z1, sir, kost, trup_f, x0=.052, rozev=.040):
    """Rozepnutá vestička: dva přední díly, zlatý lem a knoflíky."""
    for sg in (-1, 1):
        plat(s, [(sg * x0, y + .012, z0), (sg * (x0 + rozev), y - .004, (z0 + z1) / 2), (sg * (x0 + rozev * 1.3), y + .002, z1), (sg * sir, y + .070, z1 + .010), (sg * sir, y + .074, (z0 + z1) / 2), (sg * sir * .78, y + .046, z0 + .004)][::-sg], m, kost, .034)
        for i in range(5):
            u = .10 + .20 * i
            s.koule((sg * (x0 + rozev * 1.25 * u + .022), y - .006 + .006 * abs(u - .5), z0 + (z1 - z0) * u), (.0095, .007, .0095), le, kost)
        plat(s, [(sg * (x0 - .010), y + .006, z0), (sg * (x0 + rozev - .010), y - .010, (z0 + z1) / 2), (sg * (x0 + rozev * 1.3 - .010), y - .004, z1 - .004), (sg * (x0 + rozev * 1.3 + .004), y - .006, z1 - .004), (sg * (x0 + rozev + .004), y - .012, (z0 + z1) / 2), (sg * (x0 + .004), y + .004, z0)][::-sg], le, kost, .010)


def serpa(s, m, m2, z, rx, ry, konec=True, k_=1.):
    """Šerpa kolem pasu ve třech záhybech, na boku visí konec s třásněmi."""
    for i in range(3):
        s.prsten([elipsa(rx + d, ry + d, z + .036 * k_ * i + dz, .006, 16) for d, dz in ((-.004, -.022 * k_), (.012, -.010 * k_), (.010, .010 * k_), (-.004, .020 * k_))], m, "hips")
    if konec:
        for x, d in ((rx * .86, 5), (rx * .66, -4)):
            va = lambda q: {"hips": .5, "thigh.L": .5}
            s.kvadr((x, -ry * .62, z - .125 * k_), (.062 * k_, .016, .230 * k_), m, va, ry=d, rz=34)
            for j in range(4):
                s.kvadr((x + (.021 - .014 * j) * k_ + .02 * math.sin(math.radians(-d)), -ry * .62 - .006 * (j - 1.5), z - .262 * k_), (.007, .008, .050 * k_), m2, va, ry=d, rz=34)


def Jarpos_es():
    N, n = "Jarpos_es", "jarpos_es"
    a, b, f = svetr("Jarpos", N, ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.07, .10), None, "#FBF6EA", "#FBF6EA", KRK_J, DOLE_J, HLADKA + HLADKA)
    KOS, VES, ZL, RU, KAL, BOT, TRE, PON, PU = M_["svetr_" + n], mat(n + "_vesta", "#23253B", .8), ZLATO(), RUDA(), mat(n + "_kalhoty", "#2B2C40", .85), mat(n + "_boty", "#15151C", .25), mat(n + "_trenky", "#E3142F", .8), mat(n + "_ponozky", "#F5F1E8", .95), mat(n + "_puntik", "#FFF3E0", .9)
    s = Kroj(b, [KOS, VES, ZL, RU, KAL, BOT, TRE, PON, PU])
    s.smaz(lambda q, c: q == "muz_vlasy" and c.z > 1.865)
    s.barva(lambda q, c: q == "muz_kalhoty", KAL)
    s.barva(lambda q, c: q == "muz_bila" and c.z < .3, BOT)
    s.barva(lambda q, c: q.startswith("svetr") and c.z > 1.09 and c.y > .02 and abs(c.x) < .176, VES)
    s.barva(lambda q, c: q.startswith("lem_") and 1.0 > c.z, KOS)
    vesta(s, VES, ZL, -.166, 1.430, 1.075, .200, "chest", trup)
    serpa(s, RU, ZL, .915, .206, .150)
    plat(s, [(-.062, -.108, 1.474), (0, -.176, 1.352), (.062, -.108, 1.474)], RU, "chest", .012)      # rudý šátek u krku
    s.koule((0, -.150, 1.448), (.024, .018, .022), RU, "chest")
    TR, KU = s.bm.faces.layers.int.new("trenky"), s.jm.index("muz_kuze")      # druhé obarvení nohou: až kalhoty spadnou
    for q in s.bm.faces:
        c = q.calc_center_median()
        q[TR] = q.material_index + 1 if s.n(q) != n + "_kalhoty" and q.material_index != s.ix[KAL] else (s.ix[TRE] if c.z > .56 else s.ix[PON] if c.z < .25 else KU) + 1
    s.hotovo()
    k_ = f.data.shape_keys.key_blocks                             # f = obličej; nohy štíhlejší, než byly v kalhotách
    assert "Usmev" in k_
    b.shape_key_add(name="Basis", from_mix=False)
    kb = b.shape_key_add(name="Nohy", from_mix=False)
    vg = {g.index: g.name for g in b.vertex_groups}
    for v in b.data.vertices:
        g = max(v.groups, key=lambda e: e.weight, default=None)
        if g and vg[g.group].startswith(("thigh", "shin")) and v.co.z < .57:
            ox = math.copysign(float(np.interp(v.co.z, (.12, .46, .92), (.13, .11, .09))), v.co.x)
            u = .74 if v.co.z < .50 else .90
            kb.data[v.index].co = V((ox + (v.co.x - ox) * u, v.co.y * u, v.co.z))

    def dynko(o):                                                 # cordobský klobouk: rovná široká krempa, nízké rovné dýnko
        z, rx, ry, cy = 1.822, .158, .178, .012
        CK, CS = mat(n + "_klobouk", "#1D1E2E", .7), RUDA()
        prstence(o, [elipsa(rx - .02, ry - .02, z, cy, 18, .012), elipsa(rx * 1.86, ry * 1.72, z + .002, cy, 18, .016), elipsa(rx * 1.88, ry * 1.74, z + .018, cy, 18, .016), elipsa(rx * 1.02, ry * 1.02, z + .022, cy, 18, .012)], CK)
        prstence(o, [elipsa(rx * 1.045, ry * 1.045, z + .018, cy, 18, .012), elipsa(rx * 1.040, ry * 1.040, z + .052, cy, 18, .012)], CS)
        prstence(o, [elipsa(rx * 1.01, ry * 1.01, z + .02, cy, 18, .012), elipsa(rx * 1.00, ry * 1.00, z + .118, cy, 18, .006), elipsa(rx * .93, ry * .93, z + .130, cy, 18, .004)], CK, (0, cy, z + .126))
    uloz(N, [a, b, f, kus(N, "klobouk", a, "head", dynko)])


def Kubmod_es():
    N, n = "Kubmod_es", "kubmod_es"

    def navic(b, f, pr):
        ucesat(b, f, pr, N=n, boty="#1B1B24")
        nalady(f)
        VES, ZL, RU, BI = mat(n + "_vesta", "#C9132B", .75), ZLATO(), mat(n + "_serpa", "#F2A81E", .8), mat(n + "_puntik", "#FFF6E8", .9)
        SA = mat(n + "_satek", "#1E5FC8", .85)
        s = Kroj(b, [VES, ZL, RU, BI, SA])
        s.barva(lambda q, c: q.startswith("svetr") and c.z > 1.09 and c.y > .02 and abs(c.x) < .176, VES)
        vesta(s, VES, ZL, -.176, 1.430, 1.055, .208, "chest", trup)
        serpa(s, RU, BI, .915, .214, .162)
        va = "chest"                                              # modrý šátek s puntíky
        s.prsten([elipsa(rx, ry, z, .006, 14, sklon=.010) for rx, ry, z in ((.098, .096, 1.462), (.116, .118, 1.474), (.112, .114, 1.500), (.094, .092, 1.506))], SA, va)
        plat(s, [(-.080, -.112, 1.480), (0, -.186, 1.335), (.080, -.112, 1.480)], SA, va, .012)
        for x, z in ((0, 1.385), (-.030, 1.432), (.030, 1.432)):
            s.koule((x, -.164 + (1.385 - z) * -.36, z), (.009, .005, .009), BI, va)
        s.hotovo()
    kluk(N, None, "#FBF6EA", "#FBF6EA", "#DDB063", "#B07F3C", "#2B2C40", (1.24, 1.30), santa=False, pihy=False, navic=navic, rady=HLADKA + HLADKA)


# ============================================================================ Japonsko
def pasek(s, P, w, m, vaha, zada=False, dy=.008, tl=.012, n=9):
    """Pruh látky přitisknutý k tělu: P = lomená čára (x, z) při pohledu zepředu, w = šířka."""
    s.bm.verts.ensure_lookup_table(), s.bm.verts.index_update()
    te = BVHTree.FromPolygons([v.co[:] for v in s.bm.verts], [[v.index for v in q.verts] for q in s.bm.faces if s.n(q)[:4] in ("", "svet", "lem_")])
    sg, P, d, R, y = (1 if zada else -1), [V((x, 0, z)) for x, z in P], [0.], [], {}
    for a, b in zip(P, P[1:]):
        d.append(d[-1] + (b - a).length)
    bod = lambda u: next(a.lerp(b, (u - i) / (j - i)) for a, b, i, j in zip(P, P[1:], d, d[1:]) if u <= j + 1e-9)
    for i in range(n + 1):
        u = d[-1] * i / n
        t = (bod(min(u + .004, d[-1])) - bod(max(u - .004, 0))).normalized()
        e, q = V((-t.z, 0, t.x)) * w / 2, bod(u)
        for k_, c in ((0, q - e), (1, q + e)):
            h = te.ray_cast(V((c.x, sg, c.z)), V((0, -sg, 0)))[0]
            y[k_] = h.y if h else y.get(k_, sg * .12)
        a, b = q - e, q + e
        R.append([(a.x, y[0] + sg * dy, a.z), (b.x, y[1] + sg * dy, b.z), (b.x, y[1] + sg * (dy - tl), b.z), (a.x, y[0] + sg * (dy - tl), a.z)])
    s.prsten(R, m, vaha)


def kvet(s, c, X, r_, m, m2, kost, n=5, faze=0.):
    """Kvítek švestky: n okvětních lístků a zlatý střed; X = kam kouká."""
    c, X = V(c), V(X).normalized()
    A = X.cross(V((0, 0, 1)) if abs(X.z) < .9 else V((1, 0, 0))).normalized()
    B = X.cross(A)
    for i in range(n):
        w = 2 * math.pi * (i + faze) / n
        d, e = A * math.cos(w) + B * math.sin(w), -A * math.sin(w) + B * math.cos(w)
        s.prsten([[c, c + X * r_ * .10 + d * r_ * .55 + e * r_ * .50, c + X * r_ * .24 + d * r_, c + X * r_ * .10 + d * r_ * .55 - e * r_ * .50]], m, kost, c + X * r_ * .06 + d * r_ * .55)
    s.prsten([[c + X * r_ * .16 + (A * math.cos(w) + B * math.sin(w)) * r_ * .26 for w in (2 * math.pi * i / 6 for i in range(6))]], m2, kost, c + X * r_ * .34)


def na_sukni(s, rx, ry, z, w):
    """Místo a směr ven na zvonu sukně pod úhlem w (stupně, 0 = vepředu)."""
    w = math.radians(w)
    N = V((math.sin(w) / rx, -math.cos(w) / ry, 0)).normalized()
    return V((rx * math.sin(w), .006 - ry * math.cos(w), z)) + N * .004, N


def rukavy_kimona(s, paze, m, podsivka, r0=.058, r1=.128, u0=.06, visi=.045):
    """Široké rukávy: od lokte se rozevírají a dole mají kapsu; uvnitř světlá podšívka."""
    P0, P1 = V(paze[1]), V(paze[2])
    o_ = (P1 - P0).normalized()
    e1, e2 = o_.cross(V((0, 1, 0))).normalized(), V((0, 1, 0))
    if e1.z < 0:
        e1 = -e1
    for sg, st in ((1, ".L"), (-1, ".R")):
        def kruh(u, r_, v):
            c = P0.lerp(P1, u)
            return [(sg * q.x, q.y, q.z) for q in (c + e1 * (r_ * math.cos(w) - v * (1 - math.cos(w)) * .8) + e2 * r_ * .62 * math.sin(w) for w in (2 * math.pi * i / 12 for i in range(12)))]
        s.prsten([kruh(u0, r0, 0), kruh((u0 + 1) / 2, (r0 + r1) / 2, visi * .7), kruh(.97, r1, visi)], m, "forearm" + st)
        s.prsten([kruh(.97, r1, visi), kruh(.985, r1 * .93, visi * .95), kruh(.62, r0 * 1.15, visi * .5)], podsivka, "forearm" + st)


def znak(s, txt, c, r_, m, m2, kost):
    """Kruhový znak s písmenem na zádech: kotouč i obrysy písma dosednou na látku."""
    s.bm.verts.ensure_lookup_table(), s.bm.verts.index_update()
    te = BVHTree.FromPolygons([v.co[:] for v in s.bm.verts], [[v.index for v in q.verts] for q in s.bm.faces if s.n(q)[:4] in ("", "svet", "lem_")])
    y = lambda x, z, d: (lambda h: (h.y if h else .15) + d)(te.ray_cast(V((x, 1, z)), V((0, -1, 0)))[0])
    K = [[V((c[0] + r_ * u * math.cos(w), 0, c[1] + r_ * u * math.sin(w))) for w in (2 * math.pi * i / 20 for i in range(20))] for u in (1., 1., .6, .25)]
    s.prsten([[(q.x, y(q.x, q.z, d), q.z) for q in R] for R, d in zip(K, (-.004, .008, .008, .008))], m, kost, (c[0], y(*c, .008), c[1]))
    cu = bpy.data.curves.new("znak", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.resolution_u = txt, r_ * 1.42, "CENTER", "CENTER", 1
    cu.font = bpy.data.fonts.load("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", check_existing=True)
    o = bpy.data.objects.new("znak", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    vs = [s.bm.verts.new((c[0] - v.co.x, y(c[0] - v.co.x, c[1] + v.co.y, .013), c[1] + v.co.y)) for v in me.vertices]
    for v in vs:
        v[s.dl][s.vg[kost]] = 1
    for q in me.polygons:
        s.bm.faces.new([vs[i] for i in q.vertices]).material_index = s.ix[m2]
    bpy.data.objects.remove(o)


KASURI = ["".join("G" if (r_ % 10, q) in ((1, 1), (0, 1), (2, 1), (1, 0), (1, 2)) else "." for q in ((c + 4 * (r_ // 10 % 2)) % 8 for c in range(16))) for r_ in range(40)]      # drobné křížky


def zori(s, m, m2, x=.130, dl=.30, y=-.032):
    """Slaměné sandály s červeným řemínkem."""
    for sg, st in ((1, ".L"), (-1, ".R")):
        s.kvadr((sg * x, y, .012), (.122, dl, .026), m, "foot" + st)
        for a in (-1, 1):
            s.kvadr((sg * x + a * .030, y - .045, .108), (.016, .105, .014), m2, "foot" + st, rz=a * 26, rx=24)


def Marmodl_jp():
    N, n = "Marmodl_jp", "marmodl_jp"
    a, b, f = svetr("Marmodl", N, ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.07, .10), None, "#DE3F26", "#F6C667", KRK_M, DOLE_M, PUNTIKY + PUNTIKY)
    KIM, BI, KR2, OBI, OBI2, ZL, RUZ, LI, VL = M_["svetr_" + n], mat(n + "_bila", "#FBF4E4", .9), mat(n + "_kimono", "#DE3F26", .85), mat(n + "_obi", "#F0B23A", .55), mat(n + "_obi2", "#23356F", .7), ZLATO(), mat(n + "_kvet", "#FFC3D2", .8), mat(n + "_lem", "#A92A1C", .85), M_["zena_vlasy"]
    s = Kroj(b, [KIM, BI, KR2, OBI, OBI2, ZL, RUZ, LI, VL])
    bez_masle(f)
    s.barva(lambda q, c: q.startswith("lem_"), BI)
    s.barva(lambda q, c: q in ("zena_dzinsy", "zena_dzinsy_manzeta"), BI)
    s.barva(lambda q, c: q in ("zena_ruzova_svetla", "zena_magenta", "zena_bila") and c.z < .3, BI)
    va = zvon(.955, .10)
    Z_K = [(.196, .152, .975, 0), (.216, .174, .82, 0), (.216, .180, .60, 0), (.210, .178, .36, 0), (.212, .180, .085, 0)]      # úzká rovná sukně kimona
    volan(s, Z_K, KR2, va), volan(s, [(.210, .178, .092, 0), (.196, .164, .080, 0), (.188, .156, .110, 0)], BI, va)
    volan(s, [(.2155, .1835, .215, 0), (.2165, .1845, .205, 0), (.2165, .1845, .190, 0), (.2155, .1835, .180, 0)], ZL, va), volan(s, [(.2150, .1830, .172, 0), (.2170, .1850, .165, 0), (.2170, .1850, .090, 0), (.2140, .1820, .083, 0)], OBI2, va)
    pasek(s, [(-.015, .960), (-.055, .55), (-.075, .095)], .016, LI, va)
    for i, (w, z, r_, m) in enumerate(((22, .30, .050, RUZ), (50, .42, .038, BI), (-34, .31, .042, BI), (74, .27, .046, RUZ), (100, .39, .036, BI), (128, .29, .048, RUZ), (158, .40, .040, BI), (-170, .28, .046, RUZ), (-140, .38, .038, BI), (-112, .29, .048, RUZ), (-80, .41, .040, RUZ), (36, .60, .034, RUZ), (-62, .60, .032, BI), (8, .74, .028, BI))):
        c, X = na_sukni(s, .216, .182, z, w)
        kvet(s, c, X, r_, m, ZL, va, faze=i * .37)
    pasek(s, [(-.066, 1.395), (.028, 1.235)], .038, BI, "chest", dy=.010), pasek(s, [(.066, 1.395), (-.060, 1.180)], .038, BI, "chest", dy=.013)
    pasek(s, [(-.086, 1.380), (.020, 1.190)], .030, OBI2, "chest", dy=.015), pasek(s, [(.090, 1.385), (-.060, 1.130)], .034, OBI2, "chest", dy=.018)
    for z0, z1, rx, ry, m in ((.985, 1.168, .206, .172, OBI), (1.160, 1.186, .200, .166, RUZ), (1.066, 1.090, .213, .179, OBI2)):      # široký pás obi, šátek a šňůrka
        volan(s, [(rx - .014, ry - .014, z0 - .004, 0), (rx, ry, z0 + .004, 0), (rx, ry, z1 - .004, 0), (rx - .014, ry - .014, z1 + .004, 0)], m, trup_m)
    kvet(s, (0, -.178, 1.078), (0, -1, 0), .030, ZL, BI, "spine")
    s.kvadr((0, .218, 1.080), (.230, .095, .205), OBI, trup_m), s.kvadr((0, .218, 1.080), (.236, .101, .030), OBI2, trup_m), s.kvadr((0, .206, 1.196), (.200, .080, .040), RUZ, trup_m), s.kvadr((0, .196, .930), (.150, .024, .130), OBI, "hips", rx=8)
    rukavy_kimona(s, PAZE_M, KR2, BI)
    for sg in (1, -1):
        c0, c1 = V(PAZE_M[1]), V(PAZE_M[2])
        for u, r_, m in ((.55, .034, RUZ), (.82, .028, BI)):
            q = c0.lerp(c1, u) + V((0, -.064 - .012 * u, -.055))
            kvet(s, (sg * q.x, q.y, q.z), (0, -1, -.05), r_, m, ZL, "forearm" + (".L" if sg > 0 else ".R"))
    s.koule((0, .085, 1.765), (.074, .066, .062), VL, "head", 1), s.koule((.046, .090, 1.735), (.050, .050, .046), VL, "head", 1), s.koule((-.046, .090, 1.735), (.050, .050, .046), VL, "head", 1)      # drdůlek s jehlicemi
    s.kvadr((0, .085, 1.782), (.310, .010, .010), ZL, "head", ry=14, rz=10), s.kvadr((0, .085, 1.768), (.280, .009, .009), ZL, "head", ry=-16, rz=-8)
    for sg in (1, -1):
        s.koule((sg * .156, .085 + sg * .027, 1.782 - sg * .038), (.013,) * 3, OBI2, "head")
    for c, r_, m, fa in (((.128, -.082, 1.668), .060, RUZ, 0.), ((.104, -.108, 1.722), .044, BI, .4), ((.142, -.030, 1.712), .042, KR2, .7)):      # květy ve vlasech se zlatými třásněmi
        kvet(s, c, (.80, -.55, .20), r_, m, ZL, "head", faze=fa)
    for i in range(3):
        for j in range(3):
            s.kvadr((.146 + .004 * i, -.096 + .024 * i, 1.612 - .026 * j), (.010, .012, .018), (ZL, RUZ, ZL)[j], "head", ry=6)
    s.hotovo()
    uloz(N, [a, b, f])


def celenka(s, z, rx, ry, m, cer, cy=.012, uzel=True):
    """Bílá čelenka hačimaki s červeným sluncem, vzadu uzel."""
    s.prsten([elipsa(rx - .010, ry - .010, z - .024, cy, 16, .012), elipsa(rx, ry, z - .020, cy, 16, .012), elipsa(rx, ry, z + .020, cy, 16, .012), elipsa(rx - .010, ry - .010, z + .024, cy, 16, .012)], m, "head")
    s.prsten([[(.021 * math.cos(w), cy - ry - .006, z - .012 + .021 * math.sin(w)) for w in (2 * math.pi * i / 10 for i in range(10))]], cer, "head", (0, cy - ry - .009, z - .012))
    if uzel:
        s.koule((0, cy + ry + .012, z + .010), (.026, .018, .024), m, "head")
        for sg in (-1, 1):
            s.kvadr((sg * .040, cy + ry + .030, z - .050), (.030, .010, .120), m, "head", ry=-sg * 24, rx=-10)


def Jarpos_jp():
    N, n = "Jarpos_jp", "jarpos_jp"
    a, b, f = svetr("Jarpos", N, ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.09, .12), None, "#34508F", "#6F8FD8", KRK_J, DOLE_J, KASURI + KASURI)
    SAM, SA2, BI, KAL, SLA, CER, ZL = M_["svetr_" + n], mat(n + "_lem", "#1D2B57", .85), mat(n + "_bila", "#FBF4E4", .9), mat(n + "_kalhoty", "#24366B", .85), mat(n + "_slama", "#D9B978", .9), mat(n + "_cervena", "#D8321F", .7), ZLATO()
    s = Kroj(b, [SAM, SA2, BI, KAL, SLA, CER, ZL])
    s.barva(lambda q, c: q == "muz_kalhoty", KAL)
    s.barva(lambda q, c: q.startswith("lem_"), SA2)
    s.barva(lambda q, c: q.startswith("lem_") and c.z > 1.40 and abs(c.x) < .2, BI)
    sukne(s, .965, .775, .212, .170, 1.10, SAM, SA2)
    plat(s, [(-.060, -.112, 1.462), (0, -.170, 1.340), (.060, -.112, 1.462)], BI, "chest", .010)
    pasek(s, [(-.082, 1.455), (.022, 1.270)], .044, SA2, trup, dy=.010), pasek(s, [(.082, 1.455), (-.080, 1.160), (-.105, .790)], .046, SA2, trup, dy=.016, n=14)
    for P in ([(-.100, 1.050), (-.172, 1.085)], [(-.100, 1.050), (-.160, .992)], [(-.100, 1.050), (-.112, .975)]):      # zavázané tkaničky na boku
        pasek(s, P, .020, BI, trup, dy=.024, n=3)
    pasek(s, [(-.086, 1.050), (-.114, 1.050)], .030, BI, trup, dy=.032, n=1)
    for sg, st in ((1, ".L"), (-1, ".R")):                        # stažené nohavice
        s.prsten([[(sg * .130 + r_ * math.cos(w), .004 + r_ * 1.08 * math.sin(w), z) for w in (2 * math.pi * i / 12 for i in range(12))] for r_, z in ((.066, .150), (.086, .165), (.086, .200), (.070, .215))], SA2, "shin" + st)
    zori(s, SLA, CER)
    celenka(s, 1.832, .160, .182, BI, CER)
    s.hotovo()
    uloz(N, [a, b, f])


def Kubmod_jp():
    N, n = "Kubmod_jp", "kubmod_jp"

    def navic(b, f, pr):
        ucesat(b, f, pr, N=n, boty="#F7F1E2")
        nalady(f)
        HAP, TM, BI, CE, SLA = M_["svetr_" + n], mat(n + "_limec", "#152654", .85), mat(n + "_bila", "#FBF4E4", .9), mat(n + "_cervena", "#DB3322", .75), mat(n + "_slama", "#D9B978", .9)
        s = Kroj(b, [HAP, TM, BI, CE, SLA])
        s.barva(lambda q, c: q.startswith("lem_") and c.z > 1.40 and abs(c.x) < .2, BI)
        s.barva(lambda q, c: q.startswith("lem_") and not (c.z > 1.40 and abs(c.x) < .2), BI)
        sukne(s, .965, .740, .218, .180, 1.12, HAP, BI)
        zv = lambda q: {"hips": .3, "thigh.L": .7 * min(1, max(0, .5 + q.x / .16)), "thigh.R": .7 * (1 - min(1, max(0, .5 + q.x / .16)))}
        A = [(.2475 * math.sin(w), .006 - .2045 * math.cos(w)) for w in (2 * math.pi * i / 32 for i in range(32))]
        s.prsten([[(x, y, z0 + (z1 - z0) * (i % 2)) for i, (x, y) in enumerate(A)] for z0, z1 in ((.745, .745), (.800, .868))], BI, zv)      # bílé zuby na lemu jako mají happi
        for x in (-.030, .030):                                   # bílé triko pod rozepnutým happi
            pasek(s, [(x, 1.470), (x, .960)], .061, BI, trup, dy=.011, n=9)
        for sg in (1, -1):                                        # tmavý límec po celé délce
            pasek(s, [(sg * .092, 1.462), (sg * .058, 1.25), (sg * .044, .960)], .050, TM, trup, dy=.016, n=10), pasek(s, [(sg * .050, .945), (sg * .070, .752)], .050, TM, zv, dy=.014, n=4)
        serpa(s, CE, BI, .955, .222, .186, konec=False, k_=.8)
        zori(s, SLA, CE)
        znak(s, "祭", (0, 1.245), .115, BI, CE, "chest")            # velký znak „slavnost“ na zádech
        z, rx, ry, cy = 1.826, .184, .204, .012                   # točená červenobílá čelenka
        for i in range(18):
            w = 2 * math.pi * (i + .5) / 18
            s.kvadr((rx * math.sin(w), cy - ry * math.cos(w), z), (.066, .034, .034), (CE, BI)[i % 2], "head", rz=math.degrees(math.atan2(ry * math.sin(w), rx * math.cos(w))), ry=20)
        for sg in (-1, 1):
            s.kvadr((sg * .034 + .06, cy + ry + .006, z + .034), (.024, .016, .090), (CE, BI)[sg > 0], "head", ry=sg * 38)
        s.hotovo()
    kluk(N, None, "#2F7BE0", "#2F7BE0", "#DDB063", "#B07F3C", "#EFE6D2", (1.24, 1.30), santa=False, pihy=False, navic=navic, rady=HLADKA + HLADKA)


def Mnich_jp():
    """Mnich od zvonu: vyholená hlava, tmavé roucho, okrová kesa přes rameno a korálky."""
    N, n = "Mnich_jp", "mnich_jp"
    a, b, f = svetr("Jarpos", N, ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.10, .16), None, "#3A3646", "#3A3646", KRK_J, DOLE_J, HLADKA + HLADKA)
    ROU, KES, KE2, BI, KOR, KUZ, SLA = M_["svetr_" + n], mat(n + "_kesa", "#D98E22", .85), mat(n + "_kesa2", "#A8651A", .85), mat(n + "_bila", "#F3EBDA", .9), mat(n + "_koralky", "#7A3E22", .5), M_["muz_kuze"], mat(n + "_slama", "#C9AC72", .9)
    RO2 = mat(n + "_roucho", "#3A3646", .9)
    s = Kroj(b, [ROU, KES, KE2, BI, KOR, KUZ, SLA, RO2])
    s.smaz(lambda q, c: q == "muz_vousy")
    s.barva(lambda q, c: q == "muz_vlasy", KUZ), s.barva(lambda q, c: q == "muz_kalhoty", RO2), s.barva(lambda q, c: q.startswith("lem_"), BI)
    va = zvon(.955, .10)
    volan(s, [(.212, .172, .985, 0), (.236, .196, .80, 0), (.250, .210, .45, .012), (.262, .222, .085, .020)], RO2, va)
    volan(s, [(.232, .196, 1.075, 0), (.246, .212, 1.062, 0), (.246, .212, 1.00, 0), (.252, .212, .72, .010), (.262, .222, .36, .016), (.254, .214, .355, .016)], KES, lambda q: trup(q) if q.z > .96 else va(q)), volan(s, [(.264, .224, .392, .016), (.267, .227, .385, .016), (.267, .227, .355, .016), (.262, .222, .350, .016)], KE2, va)
    pasek(s, [(-.064, 1.450), (.020, 1.300)], .036, BI, "chest", dy=.012), pasek(s, [(.066, 1.450), (-.030, 1.290)], .036, BI, "chest", dy=.016)
    pasek(s, [(.128, 1.470), (.030, 1.220), (-.070, 1.040)], .150, KES, trup, dy=.024, n=10), pasek(s, [(.128, 1.470), (.050, 1.220), (-.050, 1.040)], .150, KES, trup, True, .020, n=10)
    s.kvadr((.128, .0, 1.482), (.150, .260, .026), KES, "chest", ry=12)
    pasek(s, [(.068, 1.440), (-.030, 1.215), (-.110, 1.060)], .014, KE2, trup, dy=.030, n=10)
    rukavy_kimona(s, PAZE_J, RO2, BI, .072, .150, .02, .05)
    for i in range(17):                                           # korálky džuzu
        w = math.radians(-150 + 300 * i / 16)
        s.koule((.118 * math.sin(w), -.128 - .062 * math.cos(w) + .02, 1.330 - .130 * math.cos(w)), (.015,) * 3, KOR, "chest")
    zori(s, SLA, KE2)
    s.hotovo()
    uloz(N, [a, b, f])


if __name__ == "__main__":
    obrys_material()
    for q_ in sys.argv[sys.argv.index("--") + 1:]:
        globals()[q_]()
