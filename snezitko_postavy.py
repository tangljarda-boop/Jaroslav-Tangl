"""
Kroje do sněžítek („Silvestr ve světě“). Španělsko: Marmodl ve flamenkových šatech s puntíky a volány, Jarpos v bílé košili s vestičkou, rudou šerpou
a cordobským kloboukem (pod kalhotami má červené trenky), Kubmod v rudé vestičce. Šije se na stávající low-poly postavy.
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P snezitko_postavy.py -- jméno …
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus_postavy import *          # noqa: E402,F403 – celé dosavadní šití
from bus_postavy import BEZ_J, BEZ_M, DOLE_J, DOLE_M, HLADKA, KRK_J, KRK_M, PAZE_J, PAZE_M, TRUP_J, TRUP_M, M_, Kroj, bez_masle, elipsa, kluk, kus, motylek, nalady, plat, svetr, trup, trup_m, ucesat, uloz          # noqa: E402
from salat_modely import PUNTIKY          # noqa: E402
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
    H_ = lambda r_, w, y: V((r_ * math.sin(w), y + .10 * (r_ * math.cos(w)), 1.775 + r_ * 1.06 * math.cos(w)))      # peineta: zlatý hřeben za temenem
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


if __name__ == "__main__":
    obrys_material()
    for q_ in sys.argv[sys.argv.index("--") + 1:]:
        globals()[q_]()
