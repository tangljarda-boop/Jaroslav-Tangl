"""
Postavy pro „What if you were born in Switzerland, 1930?“ – dobové oblečení na stálých postavách.
Uloží postavy/<jméno>/<jméno>.blend a .glb.       Spuštění:  blender -b --factory-startup -P svycarsko_modely.py -- ty | syn | sedlak | uradnik | tata | stary | mama | selka | dospela | babka | strasak
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gulas_modely import *          # noqa: E402,F403
from gulas_modely import kluk, ucesat, zmensi       # noqa: E402
from salat_modely import (BEZ_J, BEZ_M, DOLE_J, DOLE_M, HLADKA, KRK_J, KRK_M, PAZE_J, PAZE_M, TRUP_J, TRUP_M, Kroj, bez_masle, elipsa, predek, sala, sukne)      # noqa: E402

SATEK = "#A23A2C"                                              # vybledlá červená šála = podle ní se „ty“ pozná v celém filmu


def nalady(f):
    """Dva výrazy navíc: Smutek (vnitřní konce obočí nahoru, koutky dolů) a Zlost (naopak)."""
    jm = [m.name.split(".")[0] for m in f.data.materials]
    ob = {i for q in f.data.polygons if jm[q.material_index].endswith("oboci") for i in q.vertices}
    pu = {i for q in f.data.polygons if jm[q.material_index] in ("muz_pusa", "muz_zuby", "zena_rty_v") for i in q.vertices}
    B = f.data.shape_keys.key_blocks["Basis"].data
    zp = min(B[i].co.z for i in pu)
    pu = {i for i in pu if B[i].co.z < zp + .06}
    xm = max(abs(B[i].co.x) for i in pu)
    for n, sk, pos, kou in (("Smutek", -.52, .006, -.020), ("Zlost", .50, -.010, -.010)):
        kb = f.shape_key_add(name=n, from_mix=False)
        for sg in (1, -1):
            K_ = [i for i in ob if B[i].co.x * sg > 0]
            cx = sum(B[i].co.x for i in K_) / len(K_)
            for i in K_:
                c = B[i].co
                kb.data[i].co = V((c.x - (sg * .006 if n == "Zlost" else 0), c.y - .003, c.z + pos + (c.x - cx) * sg * sk))
        for i in pu:
            c = B[i].co
            kb.data[i].co = V((c.x * .94, c.y, c.z + kou * (abs(c.x) / xm) ** 1.6 - kou * .35))


def kus(N, jm, arm, kost, delej, uhlazeni=False):
    """Samostatný kousek (klobouk, maska…) pevně na jedné kosti."""
    o = Obj(jm)
    delej(o)
    bmesh.ops.recalc_face_normals(o.bm, faces=list(o.bm.faces))
    o = o.done()
    o.name = f"{N}_{jm}"
    o.vertex_groups.new(name=kost).add(range(len(o.data.vertices)), 1, "REPLACE")
    o.parent = arm
    o.modifiers.new("Armature", "ARMATURE").object = arm
    return o


def prstence(o, rady, m, zav=None):
    R = [[o.bm.verts.new(q) for q in rd] for rd in rady]
    if m not in o.mats:
        o.mats.append(m)
    for A, B in zip(R, R[1:]):
        for i in range(len(A)):
            o.bm.faces.new((A[i], A[(i + 1) % len(A)], B[(i + 1) % len(A)], B[i])).material_index = o.mats.index(m)
    if zav:
        t = o.bm.verts.new(zav)
        for i in range(len(R[-1])):
            o.bm.faces.new((R[-1][i], R[-1][(i + 1) % len(R[-1])], t)).material_index = o.mats.index(m)


def klobouk(typ, z, rx, ry, m, pas, cy=.012):
    def f(o):
        if typ == "plstak":                                    # selský plstěný klobouk: široká krempa, promáčklé dýnko
            prstence(o, [elipsa(rx - .02, ry - .02, z, cy, 14, .02), elipsa(rx * 1.62, ry * 1.52, z - .014, cy, 14, .05), elipsa(rx * 1.60, ry * 1.50, z + .008, cy, 14, .05), elipsa(rx * 1.02, ry * 1.02, z + .022, cy, 14, .02)], m)
            prstence(o, [elipsa(rx * 1.05, ry * 1.05, z + .014, cy, 14, .02), elipsa(rx * 1.03, ry * 1.03, z + .056, cy, 14, .02)], pas)
            prstence(o, [elipsa(rx * 1.01, ry * 1.01, z + .02, cy, 14, .02), elipsa(rx * .96, ry * .96, z + .12, cy, 14, .01), elipsa(rx * .74, ry * .76, z + .165, cy, 14)], m, (0, cy, z + .130))
        elif typ == "burinka":                                 # tvrdý kulatý klobouk úředníka
            prstence(o, [elipsa(rx - .02, ry - .02, z, cy, 14, .02), elipsa(rx * 1.34, ry * 1.30, z + .012, cy, 14, .035), elipsa(rx * 1.36, ry * 1.32, z + .030, cy, 14, .035), elipsa(rx * 1.02, ry * 1.02, z + .020, cy, 14, .02)], m)
            prstence(o, [elipsa(rx * 1.05, ry * 1.05, z + .014, cy, 14, .02), elipsa(rx * 1.04, ry * 1.04, z + .050, cy, 14, .02)], pas)
            prstence(o, [elipsa(rx * 1.02, ry * 1.02, z + .02, cy, 14, .02), elipsa(rx * 1.02, ry * 1.02, z + .09, cy, 14, .01), elipsa(rx * .84, ry * .84, z + .155, cy, 14), elipsa(rx * .45, ry * .45, z + .190, cy, 14)], m, (0, cy, z + .198))
        else:                                                  # bekovka
            prstence(o, [elipsa(rx, ry, z - .005, cy, 14, .02), elipsa(rx * 1.16, ry * 1.14, z + .045, cy - .012, 14, .01), elipsa(rx * 1.02, ry * 1.02, z + .085, cy, 14), elipsa(rx * .5, ry * .5, z + .105, cy, 14)], m, (0, cy, z + .110))
            o.box((0, cy - ry - .040, z + .012), (rx * 1.35, .110, .016), pas, rx=12)
    return f


def knir(s, y, z, sir, m, kost="head"):
    """Mohutný knír: dva prohnuté cípy."""
    for sg in (-1, 1):
        for i, (dx, dz, v, w) in enumerate(((.018, .004, .034, .040), (.050, -.004, .030, .040), (.078, -.020, .022, .034))):
            s.kvadr((sg * dx * sir, y + .006 * i, z + dz), (w * sir, .024, v), m, kost, ry=sg * (8 + 16 * i))


def boty(s, jm, m, z=.30):
    s.barva(lambda n, c: n in jm and c.z < z, m)


# ============================================================================ děti
# hladké vlasy s pěšinkou uprostřed: kořen, střed, špička, šířka (v mírách Jarpose, zrcadlí se)
def na_hlave(p, k_=1.0):
    """Bod posunutý na povrch lebky (elipsoid), ať vlasy leží na hlavě."""
    c, r_ = V((0, .012, 1.745)), (.142, .163, .158)
    d = V(p) - c
    return tuple(c + d * k_ / math.sqrt(sum((d[i] / r_[i]) ** 2 for i in range(3))))


PESINKA = []
for sg in (1, -1):
    for y0, sp, w in ((-.115, (.139, -.108, 1.752), .080), (-.065, (.151, -.062, 1.728), .086), (-.005, (.153, .000, 1.712), .090), (.060, (.146, .062, 1.700), .092), (.110, (.112, .128, 1.690), .096), (.150, (.046, .170, 1.668), .096)):
        ko, sp = na_hlave((sg * .010, y0, 1.90), 1.02), (sg * sp[0], sp[1], sp[2])
        PESINKA.append((ko, na_hlave([(a + b) / 2 for a, b in zip(ko, sp)], 1.09), sp, w))


def copanky(s, m, m2, stuha):
    """Dva copy zpoza uší dopředu přes ramena, na konci stužka."""
    for sg in (1, -1):
        for i in range(7):
            u = i / 6
            p = (sg * (.150 + .020 * math.sin(u * 3)), .050 - .185 * ease(min(1, u * 1.5)), 1.655 - .042 * i)
            vahy = (lambda q, u=u: {"head": 1 - u, "chest": u})
            r_ = .034 - .010 * u
            s.prsten([[(p[0] + (r_ * k_ * (1.15 if i % 2 else .95)) * math.cos(w), p[1] + r_ * k_ * math.sin(w), p[2] + dz) for w in (2 * math.pi * j / 6 for j in range(6))] for k_, dz in ((.62, .034), (1.12, .006), (.66, -.034))], m2 if i % 2 else m, vahy)
        s.kvadr((sg * .152, -.140, 1.382), (.052, .030, .016), stuha, "chest"), s.kvadr((sg * .152, -.138, 1.352), (.026, .024, .050), m, "chest")


def dite(N, svetrik, vl, duh, kalh, puncochy, divka=False, zastera="#8C8268"):
    """Dítě ze 30. let: pletené punčochy, těžké boty; holčička má sukni, zástěrku, copánky a červenou šálu."""
    def navic(b, f, pr):
        n_ = N.lower()
        ucesat(b, f, pr, n_, vl, duh, "#2E241D", PESINKA if divka else None)
        nalady(f)
        P, Z = mat(n_ + "_puncochy", puncochy), mat("zaplata", "#8A6F4E")
        s = Kroj(b, (P, Z, mat("satek", SATEK), mat("satek_trasne", "#7E2C22"), mat(n_ + "_sukne", kalh), mat(n_ + "_zastera", zastera), mat(n_ + "_vlasy", vl[0]), mat(n_ + "_vlasy_sv", vl[1])))
        M_ = bpy.data.materials
        s.barva(lambda n, c: n == n_ + "_kalhoty" and (divka or c.z < .50), P)
        if divka:
            sukne(s, .965, .44, .190, .142, 1.62, M_[n_ + "_sukne"], M_[n_ + "_sukne"])
            R = [[(x * (.120 + .070 * i / 5), -.158 - .092 * i / 5 + .034 * abs(x) ** 2, .985 - .47 * i / 5) for x in (-1, -.5, 0, .5, 1)] for i in range(6)]
            vh = lambda q: {"hips": 1 - .92 * min(1, max(0, (.965 - q.z) / .525)), "thigh.L": .46 * min(1, max(0, (.965 - q.z) / .525)), "thigh.R": .46 * min(1, max(0, (.965 - q.z) / .525))}
            s.prsten([rd + [(q[0], q[1] + .012, q[2]) for q in rd[::-1]] for rd in R], M_[n_ + "_zastera"], vh)
            s.prsten([elipsa(.206 + d, .152 + d, z, .004, 16) for d, z in ((-.004, .965), (.008, .970), (.008, 1.005), (-.004, 1.010))], M_[n_ + "_zastera"], "hips")
            s.kvadr((.070, -.222, .70), (.085, .016, .085), Z, lambda q: {"hips": .5, "thigh.L": .5}, rz=6, rx=-10)      # záplata
            for a_, b_, m_ in ((96, 180, "_vlasy"), (180, 264, "_vlasy")):      # vlasy i na zátylku
                plocha(s, [[(rx * math.sin(w), .012 - ry * math.cos(w), z_) for w in (math.radians(a_ + (b_ - a_) * i / 5) for i in range(6))] for z_, rx, ry in ((1.735, .147, .168), (1.670, .143, .166), (1.605, .122, .150), (1.550, .100, .128), (1.520, .080, .104))], M_[n_ + m_], "head")
            copanky(s, M_[n_ + "_vlasy"], M_[n_ + "_vlasy_sv"], M_["satek_trasne"])
            sala(s, 1.480, .108, M_["satek"], M_["satek_trasne"], -.166)
        else:
            s.kvadr((.135, -.098, .60), (.085, .02, .10), Z, "thigh.L")
            for sg in (-1, 1):                                 # kšandy
                s.kvadr((sg * .075, -.153, 1.17), (.026, .016, .46), P, lambda q: {"chest": 1} if q.z > 1.2 else {"spine": 1} if q.z > 1.05 else {"hips": 1}, ry=-sg * 3)
        s.hotovo()
    kluk(N, None, svetrik, svetrik, vl[0], "#4A3222" if divka else vl[0], kalh, (1.30, 1.38), santa=False, pihy=False, navic=navic, rady=HLADKA + HLADKA)


# ============================================================================ dospělí
def muz(N, kosile, vesta=None, kalhoty="#3A3028", boty_="#241C17", vlasy="#4A3626", vousy=None, plast=None, sirka=1., vyska=1., knir_=None, vrasky=False, satek=False, limec=False, hlava=1., cepice_=()):
    """Jarpos převlečený do 30. let. vesta/plast = barva, vousy None = bez vousů."""
    a, b, f = svetr("Jarpos", N, ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.06, .08), None, plast or kosile, plast or kosile, KRK_J, DOLE_J, HLADKA + HLADKA)
    n_ = N.lower()
    KA, BO, VE, LE, KN = mat(n_ + "_kalhoty", kalhoty), mat(n_ + "_boty", boty_), mat(n_ + "_vesta", vesta or kosile), mat(n_ + "_kosile", kosile if plast else "#C9BDA2"), mat(n_ + "_knoflik", "#1E1814")
    s = Kroj(b, [KA, BO, VE, LE, KN, mat(n_ + "_knir", knir_ or vlasy), mat("satek", SATEK), mat("satek_trasne", "#7E2C22"), mat(n_ + "_vlasy", vlasy), *([bpy.data.materials["svetr_" + n_]] if plast else [])])
    # vlasy na zátylku – bez nich vypadá hlava zezadu jako prázdná maska
    plocha(s, [[(rx * k_ * math.sin(w), .012 - ry * k_ * math.cos(w), z_) for w, k_ in ((math.radians(102 + 156 * i / 16), 1 + .016 * (-1) ** i) for i in range(17))] for z_, rx, ry in ((1.790, .148, .172), (1.735, .148, .169), (1.675, .141, .160), (1.620, .128, .144), (1.578, .112, .122), (1.552, .098, .098))], bpy.data.materials[n_ + "_vlasy"], "head")
    KNI = bpy.data.materials[n_ + "_knir"]
    s.barva(lambda n, c: n == "muz_kalhoty", KA)
    s.barva(lambda n, c: n == "muz_bila" and c.z < .3, BO)
    s.barva(lambda n, c: n == "muz_kalhoty" and c.z < .33, BO)
    if vesta:                                                  # vesta: přední a zadní díl trupu, vpředu výstřih do V
        IX = bpy.data.materials["svetr_" + n_]
        i_ = s.ix.get(IX, [m.name for m in b.data.materials].index(IX.name))
        for q in s.bm.faces:
            c = q.calc_center_median()
            if q.material_index == i_ and abs(c.x) < .175 and .93 < c.z < 1.47 and not (c.y < 0 and c.z > 1.30 and abs(c.x) < .06):
                q.material_index = s.ix[VE]
        for z_ in (1.24, 1.14, 1.04):
            s.koule((0, -.158, z_), (.011, .008, .011), KN, "chest" if z_ > 1.2 else "spine")
    if plast:                                                  # dlouhý kabát s límcem
        P_ = bpy.data.materials["svetr_" + n_]
        sukne(s, .955, .44, .222, .176, 1.24, P_, P_)
        predek(s, KN, 1.36, .60, -.156, -.212, .010)
        for sg in (-1, 1):
            s.kvadr((sg * .060, -.150, 1.36), (.062, .022, .20), KN, "chest", ry=sg * 20, rx=-3)
        for z_ in (1.18, 1.06, .94):
            s.koule((.045, -.172 - .05 * (z_ < 1), z_), (.013, .009, .013), KN, "chest" if z_ > 1.14 else "hips")
    if limec:                                                  # bílý límeček a kravata
        s.prsten([elipsa(.094, .090, 1.462, .002), elipsa(.090, .086, 1.505, .002)], LE, "neck")
        s.kvadr((0, -.128, 1.38), (.040, .016, .15), KN, "chest", rx=-6)
    if satek:
        sala(s, 1.480, .112, bpy.data.materials["satek"], bpy.data.materials["satek_trasne"], -.166)
    if knir_:
        knir(s, -.158, 1.612, 1.0, KNI)
    if vrasky:                                                 # stařec: vrásky na čele a váčky pod očima
        VR = bpy.data.materials["muz_kuze"]
        s.me.materials.append(VR)
        s.ix[VR] = len(s.me.materials) - 1
        for i, z_ in enumerate((1.775, 1.795, 1.812)):
            s.kvadr((0, -.150 + .008 * i, z_), (.13 - .02 * i, .008, .005), VR, "head")
        for sg in (-1, 1):
            s.kvadr((sg * .056, -.142, 1.668), (.050, .008, .005), VR, "head", ry=sg * 10), s.kvadr((sg * .050, -.146, 1.612), (.006, .008, .062), VR, "head", ry=sg * 22)
    if vousy is None:
        s.smaz(lambda n, c: n == "muz_vousy")
    s.hotovo()
    for i, m in enumerate(b.data.materials):
        n = m.name.split(".")[0]
        if n in ("muz_vlasy", "muz_vousy", "muz_tetovani"):
            b.data.materials[i] = {"muz_vlasy": mat(n_ + "_vlasy", vlasy), "muz_vousy": mat(n_ + "_vousy", vousy or vlasy), "muz_tetovani": next(q for q in b.data.materials if q.name.startswith("muz_kuze"))}[n]
    for i, m in enumerate(f.data.materials):
        if m.name.split(".")[0] == "muz_oboci":
            f.data.materials[i] = mat(n_ + "_oboci", vlasy)
    nalady(f)
    K_ = [kus(N, jm, a, "head", klobouk(typ, 1.815, .150, .172, mat(f"{n_}_{jm}", ba), mat(f"{n_}_{jm}_pas", pa))) for jm, typ, ba, pa in cepice_]
    if sirka != 1 or vyska != 1 or hlava != 1:
        zmensi(a, [b, f, *K_], vyska, sirka, hlava, sirka ** .8, 1.50, 1.385)
    uloz(N, [a, b, f, *K_])


def plocha(s, rady, m, vaha):
    """Otevřený pás plošek z řad bodů."""
    R = [[s.bm.verts.new(q) for q in rd] for rd in rady]
    for rd in R:
        for v in rd:
            v[s.dl][s.vg[vaha]] = 1
    for A, B in zip(R, R[1:]):
        for i in range(len(A) - 1):
            s.bm.faces.new((A[i], A[i + 1], B[i + 1], B[i])).material_index = s.ix[m]


def zena(N, halenka, sukne_, zastera=None, satek_=None, vlasy="#4A3224", drdol=False, sala_=False, vrasky=False, delka_=1.56, vyska=1., bryle=False):
    a, b, f = svetr("Marmodl", N, ("zena_halenka",), BEZ_M, PAZE_M, TRUP_M, (.10, .14), None, halenka, halenka, KRK_M, DOLE_M, HLADKA + HLADKA)
    n_ = N.lower()
    SU, ZA, SA, BO, VL, VR, BR = mat(n_ + "_sukne", sukne_), mat(n_ + "_zastera", zastera or sukne_), mat(n_ + "_satek", satek_ or "#6A5A4A"), mat(n_ + "_boty", "#2A211B"), mat(n_ + "_vlasy", vlasy), bpy.data.materials["zena_kuze"], mat("bryle_drat", "#2A2622")
    s = Kroj(b, [SU, ZA, SA, BO, VL, VR, BR, mat("satek", SATEK), mat("satek_trasne", "#7E2C22")])
    bez_masle(f)
    s.barva(lambda n, c: n in ("zena_ruzova_svetla", "zena_magenta", "zena_bila", "zena_dzinsy_manzeta") and c.z < .3 or n == "zena_dzinsy", BO)
    s.smaz(lambda n, c: n == "zena_vlasy" and (c.z < (1.585 if satek_ or drdol else delka_ - .14) or drdol and c.y > .03))      # dlouhé vlasy pryč: šátek, drdol nebo mikádo
    sukne(s, .985, .16, .186, .150, 1.62, SU, SU, n=8)
    if zastera:                                                # zástěra: přední díl sukně o chlup výš, tkalouny v pase
        R = [[(x * (.120 + .085 * i / 6), -.170 - .108 * i / 6 - .010 + .030 * (abs(x) ** 2), .985 - .70 * i / 6) for x in (-1, -.5, 0, .5, 1)] for i in range(7)]
        vh = lambda q: {"hips": 1 - .9 * min(1, max(0, (.985 - q.z) / .8)), "thigh.L": .45 * min(1, max(0, (.985 - q.z) / .8)), "thigh.R": .45 * min(1, max(0, (.985 - q.z) / .8))}
        s.prsten([rd + [(q[0], q[1] + .012, q[2]) for q in rd[::-1]] for rd in R], ZA, vh)
        s.prsten([elipsa(.176 + d, .142 + d, z, .006, 16) for d, z in ((-.004, .965), (.010, .970), (.010, 1.010), (-.004, 1.015))], ZA, "hips")
    if satek_:                                                 # šátek uvázaný pod bradou, obličej volný
        rd = []
        for z_, rx, ry, cy, ot in ((1.415, .090, .092, .030, 46), (1.470, .122, .128, .036, 58), (1.540, .146, .160, .034, 62), (1.610, .156, .176, .028, 60), (1.668, .156, .180, .024, 52), (1.715, .146, .168, .024, 0), (1.755, .110, .130, .026, 0), (1.782, .050, .060, .030, 0), (1.790, .004, .005, .030, 0)):
            W = [math.radians(ot + (360 - 2 * ot) * i / 18) for i in range(19)]
            rd.append([(rx * math.sin(w), cy - ry * math.cos(w), z_ + (.020 * math.cos(w) if ot else 0)) for w in W])
        plocha(s, rd, SA, "head")
        s.koule((0, -.090, 1.418), (.028, .020, .022), SA, "neck")
        for sg in (-1, 1):
            s.kvadr((sg * .034, -.112, 1.375), (.032, .012, .080), SA, "chest", ry=-sg * 24)
    if drdol:
        A_, R = math.radians(-11), []                          # vlasy sčesané dozadu: prameny se sbíhají do stočeného drdolu
        for u in (.10, .30, .55, .80, 1.):
            R.append([])
            for i in range(29):
                w = 2 * math.pi * i / 28
                c = math.cos(w)
                th = math.radians((90 + 6 * c if c >= 0 else 90 - 42 * (-c) ** 1.5) * u)
                k_ = 1 + .026 * (-1) ** i * min(1, 3 * u) * (.4 if u == 1 else 1)
                R[-1].append((.146 * k_ * math.sin(th) * math.sin(w), .018 + .156 * k_ * (math.cos(th) * math.cos(A_) - math.sin(th) * c * math.sin(A_)), 1.626 + .140 * k_ * (math.cos(th) * math.sin(A_) + math.sin(th) * c * math.cos(A_))))
        plocha(s, R, VL, "head")
        s.prsten([[(r_ * math.cos(w) + .004 * math.cos(2.1 * j), .160 + y_, 1.602 + r_ * .94 * math.sin(w) + .004 * math.sin(2.1 * j)) for w in (2 * math.pi * i / 14 for i in range(14))] for j, (r_, y_) in enumerate(((.050, 0), (.068, .020), (.064, .042), (.052, .056), (.046, .046), (.036, .064), (.025, .070), (.020, .060), (.009, .073)))], VL, "head", (0, .234, 1.602))
    if sala_:
        sala(s, 1.372, .112, bpy.data.materials["satek"], bpy.data.materials["satek_trasne"], -.168)
    if vrasky:
        for i, z_ in enumerate((1.652, 1.668)):
            s.kvadr((0, -.128 + .010 * i, z_), (.10 - .02 * i, .008, .004), VR, "head")
        for sg in (-1, 1):
            s.kvadr((sg * .056, -.112, 1.555), (.044, .010, .004), VR, "head", ry=sg * 12), s.kvadr((sg * .044, -.118, 1.505), (.005, .010, .050), VR, "head", ry=sg * 24)
    s.hotovo()
    for i, m in enumerate(b.data.materials):
        if m.name.split(".")[0] == "zena_vlasy":
            b.data.materials[i] = VL
    for i, m in enumerate(f.data.materials):
        if m.name.split(".")[0] == "zena_oboci" and (vrasky or drdol):
            f.data.materials[i] = mat(n_ + "_oboci", vlasy if not vrasky else "#A9A296")
    nalady(f)
    if vyska != 1:
        zmensi(a, [b, f], vyska, 1.02, 1., 1., 1.39, 1.16)
    uloz(N, [a, b, f])


# ============================================================================ Tschäggättä: vyřezávaná maska, kožešiny, zvonec
def chuchvalec(o, p, smer, delka, r_, m, rn):
    """Pramen srsti: protáhlý jehlan."""
    d = V(smer).normalized()
    p = V(p)
    o.cyl(p, p + d * delka + V((rn.uniform(-.02, .02), rn.uniform(-.02, .02), 0)), r_, r_ * .12, m, 4)


def maska(o, seed=0, drevo="#5A3A22", c=(0, -.105, 1.700)):
    """Maska podle fotky z Lötschentalu: žebrovaný nos, těžké obočí, vypoulené oči s dírou, křivá pusa s řídkými zuby, dlouhé kozí chlupy."""
    rn = random.Random(40 + seed)
    D1, D2, OKO_, DIR, ZUB, HU = mat("maska_drevo" + str(seed), drevo), mat("maska_tmava" + str(seed), "#33200F"), mat("maska_oko", "#D9B768"), mat("maska_dira", "#080605"), mat("maska_zub", "#E9DFC4"), mat("maska_ret" + str(seed), ("#6E3420", "#4A2A1A", "#7A4A28")[seed % 3])
    C = lambda x, y, z: (c[0] + x, c[1] + y, c[2] + z)
    kr = rn.uniform(-.018, .018)
    o.ball(C(0, .03, -.01), (.190, .110, .262), D1, 2)
    o.ball(C(0, -.03, -.20), (.110, .080, .075), D1, 2)
    for sg in (-1, 1):
        o.ball(C(sg * .112, -.045, -.045), (.066, .060, .080), D1, 2)      # lícní kosti
        for j in range(3):                                     # obočí a vrásky na čele
            for i in range(4):
                x = .030 + i * .042
                o.box(C(sg * x, -.092 + .012 * i + .006 * j, .098 + j * .038 + .020 * math.sin(i * 1.1 + seed) + sg * kr), (.052, .040, .024 + .008 * (j == 0)), D2 if j == 1 else D1, ry=sg * (14 - 14 * i) * (1 if seed % 2 else -1), rx=-14)
        ex, ez = sg * .076, .048 + sg * kr
        for i in range(10):                                    # val kolem oka
            w = 2 * math.pi * i / 10
            o.ball(C(ex + .056 * math.cos(w), -.088, ez + .044 * math.sin(w)), (.017, .020, .017), D2, 1)
        o.ball(C(ex, -.080, ez), (.046, .030, .036), OKO_, 2)
        o.ball(C(ex - sg * .006, -.106, ez + .002), (.015, .012, .016), DIR, 1)
        for i in range(4):                                     # rýhy na tvářích
            o.box(C(sg * (.098 + .014 * i), -.096 + .016 * i, -.090 - .012 * i), (.010, .016, .090), D2, ry=sg * (24 - 6 * i))
    for i in range(6):                                         # nos z prstenců, dolů tlustší
        u = i / 5
        o.ball(C(kr * .6 * u, -.100 - .070 * u ** .8, .080 - .030 * i), (.026 + .040 * u, .036 + .022 * u, .021), D1 if i % 2 else D2, 2)
    for sg in (-1, 1):
        o.ball(C(sg * .045, -.136, -.080), (.024, .026, .020), D1, 1)
    sk, sir_ = rn.uniform(-.25, .25), .098 + .02 * (seed % 2)  # pusa: tmavá díra, tlusté rty, řídké zuby
    o.ball(C(0, -.066, -.158), (sir_, .040, .038), DIR, 2)
    P = [C(sir_ * 1.06 * math.cos(w), -.088 + .030 * abs(math.cos(w)), -.158 + .046 * math.sin(w) + sk * .06 * math.cos(w)) for w in (2 * math.pi * i / 16 for i in range(16))]
    for i in range(16):
        o.cyl(P[i], P[(i + 1) % 16], .020, .020, HU, 6)
    for i in range(7):
        x = -sir_ * .74 + i * sir_ * 1.48 / 6
        dz = sk * .06 * x / sir_
        o.cyl(C(x, -.104, -.128 + dz), C(x + rn.uniform(-.004, .004), -.110, -.150 - rn.uniform(0, .008) + dz), .0105, .0065, ZUB, 4)
        o.cyl(C(x + .010, -.106, -.190 + dz), C(x + .010, -.112, -.168 + rn.uniform(0, .008) + dz), .0100, .0065, ZUB, 4)
    SR = [mat("srst_svetla", "#B9A88A"), mat("srst_hneda", "#5F4632"), mat("srst_cerna", "#241C17")]
    for i in range(46):                                        # kozí chlupy kolem masky
        w = -.55 + 4.25 * i / 45
        x, z_ = .180 * math.cos(w), .215 * math.sin(w)
        celo = z_ > .12                                        # nahoře padají dopředu přes čelo, po stranách visí
        d = (x * 1.6 + rn.uniform(-.25, .25), -.62, -.55) if celo and i % 2 else (x * 1.5, .25, -.9) if celo else (x * .9, -.15, -1)
        chuchvalec(o, C(x, -.010 + rn.uniform(-.02, .04), z_ + .02 * celo), d, rn.uniform(.16, .26) if celo else rn.uniform(.24, .46), rn.uniform(.018, .030), SR[(i * 7 + seed) % 3 if i % 4 else (seed + 1) % 3], rn)


def strasak():
    a, b, f = svetr("Jarpos", "Strasak", ("muz_tricko",), BEZ_J, PAZE_J, TRUP_J, (.16, .22), None, "#4A3828", "#4A3828", KRK_J, DOLE_J, HLADKA + HLADKA)
    PY, BO, RU, KOV, REM = mat("strasak_pytel", "#6E5C42"), mat("strasak_boty", "#2A2019"), mat("strasak_rukavice", "#5A4A38"), mat("zvonec", "#8A7038"), mat("remen", "#3A2618")
    SR = [mat("srst_svetla", "#B9A88A"), mat("srst_hneda", "#5F4632"), mat("srst_cerna", "#241C17")]
    s = Kroj(b, [PY, BO, RU, KOV, REM, *SR])
    s.smaz(lambda n, c: n == "muz_vousy")
    s.barva(lambda n, c: n == "muz_kalhoty", PY)
    s.barva(lambda n, c: n == "muz_bila" and c.z < .3, BO)
    s.barva(lambda n, c: n == "muz_kuze" and abs(c.x) > .655, RU)
    rn = random.Random(3)

    def pramen(p, d, L_, r_, m, vahy):
        vaha = lambda q: vahy if isinstance(vahy, dict) else {vahy: 1}
        d, p = V(d).normalized(), V(p)
        n = d.orthogonal().normalized()
        t = d.cross(n)
        s.prsten([[p + (n * math.cos(w) + t * math.sin(w)) * r_ for w in (0, 1.571, 3.142, 4.712)]], m, vaha)
        R = [p + (n * math.cos(w) + t * math.sin(w)) * r_ for w in (0, 1.571, 3.142, 4.712)]
        s.prsten([R, [q * .5 + (p + d * L_) * .5 for q in R]], m, vaha, p + d * L_)
    for j in range(8):                                         # kožešina na trupu: osm řad přes sebe
        z = 1.47 - j * .098
        rx, ry = .215 + .012 * j, .165 + .012 * j
        ko = {"chest": 1.} if z > 1.24 else {"spine": 1.} if z > 1.05 else {"hips": 1.}
        for i in range(17):
            w = 2 * math.pi * (i + .5 * (j % 2)) / 17
            p = (rx * math.sin(w), .012 - ry * math.cos(w), z + rn.uniform(-.02, .02))
            m = SR[0] if (i * 5 + j * 3) % 11 < 4 else SR[1] if (i + j) % 3 else SR[2]
            pramen(p, (math.sin(w) * .34, -math.cos(w) * .34, -1), rn.uniform(.17, .25), .036, m, ko)
    P0, P1, P2 = (V(q) for q in PAZE_J)
    for sg, st in ((1, ".L"), (-1, ".R")):                     # rukávy
        for j in range(7):
            u = j / 7
            q = P0.lerp(P2, u + .03)
            ko = "upper_arm" + st if q.x < P1.x else "forearm" + st
            for i in range(7):
                w = 2 * math.pi * (i + .5 * (j % 2)) / 7
                p = V((sg * q.x, q.y - .066 * math.cos(w), q.z + .066 * math.sin(w)))
                pramen(p, (sg * .75, -math.cos(w) * .55, math.sin(w) * .55 - .35), rn.uniform(.10, .15), .030, SR[(i + 2 * j) % 3], ko)
    s.prsten([elipsa(.262 + d, .216 + d, z, .012, 16) for d, z in ((-.01, .90), (.012, .905), (.012, .955), (-.01, .96))], REM, "hips")
    s.prsten([[(.02 + r_ * math.sin(w), -.262 - r_ * .55 * math.cos(w), z) for w in (2 * math.pi * i / 10 for i in range(10))] for r_, z in ((.060, .900), (.078, .86), (.092, .72), (.104, .700), (.096, .700))], KOV, "hips")
    s.hotovo()
    M_ = [kus("Strasak", "maska" + str(i), a, "head", lambda o, i=i: maska(o, i, ("#5A3A22", "#6E4A2A", "#3E2A1C")[i])) for i in range(3)]
    zmensi(a, [b, f, *M_], 1.0, 1.10, 1.06, 1.12, 1.50, 1.385)
    uloz("Strasak", [a, b, f, *M_])


CEP = (("plstak", "plstak", "#3E3226", "#1E1814"), ("burinka", "burinka", "#1C1A1C", "#0E0D0F"), ("bekovka", "bekovka", "#5A4E3E", "#3A3228"))
KDO = {
    "ty": lambda: dite("Ty", "#6B6048", ("#5A3B26", "#74502F"), "#5B4A22", "#4E4A3E", "#55524A", divka=True),
    "syn": lambda: dite("Syn", "#4F5A4C", ("#9A7C46", "#BFA064"), "#4C6A70", "#3C3A34", "#6A6052"),
    "sedlak": lambda: muz("Sedlak", "#A89A7C", "#4A3524", "#33291F", vlasy="#3E2A1C", vousy="#3E2A1C", knir_="#3E2A1C", sirka=1.26, vyska=1.03, hlava=1.04, cepice_=CEP),
    "uradnik": lambda: muz("Uradnik", "#D8CDB4", None, "#26242A", vlasy="#2A2320", plast="#25262B", knir_="#2A2320", limec=True, sirka=1.02, vyska=1.05, cepice_=CEP),
    "tata": lambda: muz("Tata", "#6E6654", None, "#3A332A", vlasy="#4A3220", vousy="#4A3220", sirka=.96, vyska=1.0, cepice_=CEP[2:]),
    "stary": lambda: muz("Stary", "#4C5450", None, "#33353A", vlasy="#C9C3B4", vrasky=True, sirka=1.08, vyska=.94, knir_="#D9D4C8"),
    "mama": lambda: zena("Mama", "#7E7462", "#4A4238", "#A79A82", "#6A5A4A"),
    "selka": lambda: zena("Selka", "#6E3A32", "#2E2E2A", "#C9BDA2", None, "#5A3A24", drdol=True),
    "dospela": lambda: zena("Dospela", "#5E6A5E", "#3A3A36", None, None, "#5A3B26", sala_=True),
    "babka": lambda: zena("Babka", "#5A6464", "#3A3A40", None, None, "#CFC9BC", drdol=True, sala_=True, vrasky=True, vyska=.94),
    "strasak": strasak}
if __name__ == "__main__":
    for q in sys.argv[sys.argv.index("--") + 1:]:
        KDO[q]()
