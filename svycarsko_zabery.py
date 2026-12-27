"""
Záběry filmu „Switzerland, 1930“: každá funkce z01…z22 postaví scénu a vrátí (pózy(t), kamera(t)); čas t je čas celého filmu.
blender -b --factory-startup -P svycarsko_zabery.py -- složka záběr [část dílů]        vykreslí kresby záběru (12 za vteřinu)
blender -b --factory-startup -P svycarsko_zabery.py -- složka záběr ukazka t1,t2,…     jen vybrané časy
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svycarsko_svet import *          # noqa: E402,F403
from svycarsko_svet import O, bez, Dum, Herec, M, Muz, Obj, V, bedna, bpy, chalupa, dilky, ease, hory, k, kam, kam_yaw, kamera, kostel, krava, kresli, lampa, ma, mat, math, obloha, okno, paleta, petrolejka, plot, prase, pruchody, puls, rad, random, rot, sc, smrk, stul, lavice, zidle, miska, svicka, zaves_lampa, kamna, konev, kbelik, koryto, seno, otep, natoc, tel, Rx, Ry, Rz, Matrix      # noqa: E402,E501
from svycarsko_rezie import KRESEB, SIR, VYS, ZAB      # noqa: E402

PARA, PAPRSKY, STYL = [], [], {}                               # co má kreslič domalovat do právě vznikající kresby
kle = lambda t, *a: k(t, *a)
dech = lambda t, f=.27, fa=0.: math.sin(2 * math.pi * f * t + fa)
mrk = lambda t, *kdy: max([0.] + [puls(t, a, .05, .06, .07) for a in kdy])
cis = lambda x: float(x)


def para_z_pusy(h, t, perioda=1.9, fa=0., m=1.):
    """Dech v mrazu: obláček se objeví vedle tváře a odplouvá do strany (přes obličej by vypadal jako skvrna)."""
    a = ((t + fa) / perioda) % 1
    if a > .75:
        return []
    a /= .75
    n, z = h.G["head"] @ V((.94, -.34, -.02)), h.hd["head"].z
    n.normalize()
    p = V(h.bod("head", (0, -.150 * h.vys * 1.55, z + .050 * h.vys * 1.6)))
    s_ = .105 * h.vys * 1.55                                   # poloviční šířka tváře
    sila = min(1, a / .18) * (1 - a) ** .9
    return [(*(p + n * (s_ + (.02 + .075 * i + .13 * a) * m) + V((0, .02 * i, (.02 + .06 * a * (i + 1) / 3 + .012 * math.sin(i * 2.6 + t * 3)) * m))), (.020 + .012 * i + .030 * a) * m, .95 * sila * (1 - .18 * i), 1) for i in range(4)]


def ruka_ty(t, h, drzi=1.):
    """Holčička svírá konec šály oběma rukama."""
    return dict(l=(.042, -.165, .640), r=(-.030, -.170, .610), ld=(-.75, -.35, .55), rd=(.75, -.35, .55), pest=(70, 70))


# ============================================================================ náves
MUZI = {                                                       # kdo je v davu: postava, čepice, barvy
    "sedlak": ("Sedlak", "plstak", None),
    "urednik": ("Uradnik", "burinka", None),
    "A": ("Tata", "bekovka", {"svetr_tata": "#5E5A48", "kalhoty": "#37322B"}),
    "B": ("Sedlak", "plstak", {"vesta": "#3D4438", "kosile": "#8A8268", "kalhoty": "#2F2B27", "vlasy": "#6E5C46", "vousy": "#6E5C46", "knir": "#6E5C46", "oboci": "#54452F", "plstak": "#39332A"}),
    "C": ("Uradnik", "plstak", {"svetr_uradnik": "#4C3C2D", "kalhoty": "#3A332B", "vlasy": "#7B7468", "knir": "#8B8474", "oboci": "#6E675A", "plstak": "#2C2824"}),
    "D": ("Stary", (), {"svetr_stary": "#4B4538"}),
    "E": ("Sedlak", "bekovka", {"vesta": "#5C4932", "kosile": "#767059", "vlasy": "#1F1A16", "vousy": "#1F1A16", "knir": "#1F1A16", "oboci": "#1F1A16"}),
    "F": ("Tata", "bekovka", {"svetr_tata": "#454C45", "kalhoty": "#2E2C2A", "vlasy": "#8A7450", "vousy": "#8A7450", "oboci": "#7A6540"}),
}


def muzi(*kdo):
    return {q: Herec(MUZI[q[0] if len(q) == 1 else q.rstrip("0123456789")][0], MUZI[q.rstrip("0123456789")][1], MUZI[q.rstrip("0123456789")][2]) for q in kdo}


def naves(moderni=False, zadni=True):
    """Alpská náves: dlažba, chalupy, kostel, kašna, smrky, hory kolem dokola; moderní verze má asfalt, lampu a auto."""
    paleta()
    Obj("zem").box((0, 0, -.1), (90, 90, .2), M["dlazba"] if not moderni else ma("asfalt", "#6C716F")).done()
    ma("louka", "#5A6250" if not moderni else "#6E7A55")
    o = Obj("uboci")                                           # bílé stráně za vsí
    rn = random.Random(6)
    for sg in (1, -1) if zadni else (1,):
        R = []
        for j, (y, z) in enumerate(((24, -.2), (34, 1.8), (50, 7), (72, 17), (100, 30))):
            R.append([o.bm.verts.new((x, sg * (y + rn.uniform(-2, 2)), z * rn.uniform(.8, 1.2) - (.3 if j == 0 else 0))) for x in range(-90, 91, 15)])
        o.mats[:] = [M["snih"], M["snih2"], M["louka"]] if not moderni else [M["louka"], ma("louka2", "#7F8A62"), M["louka"]]
        for A, B in zip(R, R[1:]):
            for i in range(len(A) - 1):
                for tr in ((A[i], A[i + 1], B[i]), (A[i + 1], B[i + 1], B[i])):
                    o.bm.faces.new(tr).material_index = rn.random() < .45
    o.done()
    sn = .17 if not moderni else 0
    den = dict(sviti=(0,) * 6) if moderni else {}
    chalupa(-7.4, 5.4, 16, seed=1, snih=sn, **den), chalupa(7.5, 6.2, -17, W=6.4, seed=2, okenice="okenice2", snih=sn, **(den or dict(sviti=(1, 1, 0, 0, 1, 1))))
    kostel(2.6, 19, -5, not moderni)
    chalupa(-12.5, 17, 24, W=6, seed=3, snih=sn, drevo=False, **den), chalupa(13.5, 19, -30, W=6.6, seed=4, snih=sn, drevo=False, **(den or dict(sviti=(0, 1, 1, 0, 1, 0))))
    hory(150, 330, 96, 3, .34)
    if zadni:
        chalupa(-5.6, -10.5, 162, seed=5, W=6.6, okenice="okenice2", sviti=(1, 0, 1, 1, 1, 0), snih=sn), chalupa(4.4, -12.5, 186, seed=6, sviti=(0, 1, 1, 0, 1, 1), snih=sn), chalupa(12, -9, 220, seed=7, W=6, snih=sn)
        q = hory(150, 330, 88, 9, .36)
        q.rotation_euler = (0, 0, math.pi)
    for i in range(34):
        w = rn.uniform(0, 2 * math.pi)
        r_ = rn.uniform(27, 52)
        x, y = r_ * math.cos(w), r_ * math.sin(w)
        if zadni or y > 0:
            smrk(x, y, rn.uniform(6, 11), rn.uniform(0, 360), max(0, (abs(y) - 26) * .20), not moderni, i)
    if not moderni:                                            # ušlapaný sníh u zdí a v koutech
        q = Obj("snih_u_zdi")
        for x, y, a, b in ((-6.6, 4.0, 3.4, .8), (7.0, 4.7, 3.2, .8), (1.5, 17.6, 5, 1.2), (-3.2, 9.5, 1.5, .8), (4.4, 10.5, 1.8, .8), (-5.2, -8.9, 3.0, .8), (4.4, -11, 3.4, .9)):
            q.ball((x, y, -.02), (a, b, .16), M["snih"], 2)
        for v in q.bm.verts:
            v.co += V((rn.uniform(-.12, .12), rn.uniform(-.12, .12), rn.uniform(-.03, .03)))
        q.done()
    d = Dum(-4.2, 3.0, 30)                                     # kašna s dřevěným žlabem
    q = d.d("kasna")
    q.box((0, 0, .32), (1.9, .75, .64), M["kamen"]), q.box((0, 0, .645), (1.66, .52, .03), ma("voda", "#2E4146")), q.box((-1.05, 0, .75), (.22, .22, 1.5), M["tram"]), q.box((-.80, 0, 1.12), (.42, .08, .07), M["zelezo"])
    if not moderni:
        q.box((0, 0, .66), (1.9, .75, .07), M["snih"]), q.box((-1.05, 0, 1.53), (.28, .28, .09), M["snih"])
    d.hotovo()


def stojan(x, y, rz=0, W=120, h=2.62, rameno=.62):
    """Dřevěný sloup s ramenem a petrolejkou."""
    d = Dum(x, y, rz)
    o = d.d("stojan")
    o.box((0, 0, h / 2 + .1), (.11, .11, h + .2), M["tram"]), o.box((rameno / 2, 0, h), (rameno + .1, .08, .09), M["tram"]), o.box((.19, 0, h - .19), (.44, .06, .07), M["tram"], ry=45)
    o.cyl((rameno - .04, 0, h - .04), (rameno - .04, 0, h - .16), .010, .010, M["zelezo"], 5), o.box((0, 0, .04), (.34, .34, .08), M["kamen"])
    d.hotovo()
    q = tel(x, y, rz, (rameno - .04, 0, h - .16 - .40 * 1.15))
    return petrolejka(tuple(q), 1.15, W=W)


def dav(m, t, mista, zveda=()):
    """Rozestaví muže: mista = {jméno: (x, y[, natočení navíc])}; zveda = {jméno: (kdy, strana)} zvednutá ruka."""
    for i, (q, p) in enumerate(mista.items()):
        h = m[q]
        yaw = kam_yaw(p[0], p[1]) + (p[2] if len(p) > 2 else 0)
        kw = dict(hlava=(3 * math.sin(t * .8 + i * 2.1), 3 + 2 * math.sin(t * .6 + i)), bend=3 + 1.0 * dech(t, .25, i), Mrk=mrk(t, *[(.7 + i * .83 + 2.9 * j) for j in range(-1, 21)]), Zlost=.45 if i % 2 else .2, side=1.2 * math.sin(t * .5 + i * 1.7))
        if q in zveda:
            kdy, s = zveda[q]
            u = float(k(t, (kdy, 0.), (kdy + .30, 1.1, "o"), (kdy + .45, 1.)))
            sg = 1 if s == "L" else -1
            a, b = V((sg * .27 * h.vys, -.06, .80 * h.hd["hips"].z)), V((sg * .30, -.26, 1.86 * h.vys))
            c = a.lerp(b, u) + V((sg * .12, -.22, 0)) * math.sin(math.pi * min(1, max(0, u)))
            kw.update({s.lower(): tuple(c), s.lower() + "d": (sg * .1 * u, -.15 * u, 1.2 * u - 1 * (1 - u)), s.lower() + "p": (0, -1, 0) if u > .5 else (-sg, 0, 0), "pest": (6, 24) if s == "L" else (24, 6), "ramena": 5 * u})
        h.stoj(p[0], p[1], yaw, **kw)


def z01():
    """Dražba: mezi zády mužů v kloboucích prosvítá malá holčička na bedně pod lucernou."""
    naves(zadni=False), obloha("#3C484A", .62)
    bedna(0, 0, 3)
    pe, sv = stojan(-1.02, .55, -8, 150)
    g, m = Herec("Ty"), muzi("urednik", "A", "B", "C", "D", "sedlak", "F", "E")
    lampa("mesic", "SUN", (-6, 5, 8), (0, 0, 0), .9, "#7F98A8", angle=.08)
    lampa("dopln", "AREA", (-.9, -2.2, 2.7), (0, 0, 1.3), 62, "#FFCB92", size=.8)
    kde = {"A": (-.80, -3.30, -4), "sedlak": (.86, -3.45, 6), "B": (-2.05, -1.75), "C": (2.15, -1.55), "D": (-2.35, -.15), "F": (2.45, .15), "E": (1.75, 1.75)}
    pap = Obj("papir").box((0, 0, 0), (.20, .006, .28), M["papir"]).done()

    def pozy(t):
        g.stoj(0, 0, 3 + 3 * math.sin(t * .7), z=.60, Smutek=1., OboNahoru=.25, Mrk=mrk(t, .9, 2.2), hlava=(0, cis(k(t, (0, 16), (1.5, 16), (2.2, -2)))), bend=5 + dech(t), ramena=4, PohledL=puls(t, 2.4, .1, .4, .1), **ruka_ty(t, g))
        u = m["urednik"]
        mach = math.sin(t * 5.2) * .05
        u.stoj(.98, .62, kam_yaw(.98, .62, .1, -3), hlava=(-6 + 5 * math.sin(t * 1.4), -4), bend=2, Zlost=.5, l=(.20, -.36, 1.18), ld=(-.3, -.8, .5), lp=(-.6, .4, .6), pest=(40, 10), r=(-.42, -.34, 1.52 + mach), rd=(-.2, -.8, .45 + mach * 3), rp=(.4, -.2, -1),
               HW=.0)
        pap.matrix_world = Matrix.Translation(V(u.dlan(".L")) + V((0, -.03, .09))) @ (Rz(kam_yaw(.98, .62, .1, -3)) @ Rx(-24)).to_4x4()
        dav(m, t, kde, {"sedlak": (1.75, "R"), "B": (2.55, "L")})
        sv.data.energy = 150 * (1 + .06 * math.sin(t * 9) + .04 * math.sin(t * 23))
        PARA[:] = para_z_pusy(g, t)

    def kam_(t):
        u = cis(k(t, (-.1, 0.), (3.4, 1., "o")))
        return (.10 - .05 * u, -7.4 + 2.75 * u, 1.50 + .02 * u), (.02, 0, 1.86 - .30 * u), 50 - 3 * u
    return pozy, kam_, (0, 0, 1.4)


def z02():
    """Zblízka zdola: holčička uhýbá očima, nad ní vyvolávač, kolem ruce zájemců."""
    naves(zadni=False), obloha("#3C484A", .62)
    bedna(0, 0, 3)
    pe, sv = stojan(-1.02, .55, -8, 150)
    g, m = Herec("Ty"), muzi("urednik", "A", "B", "E")
    lampa("mesic", "SUN", (-6, 5, 8), (0, 0, 0), .9, "#7F98A8", angle=.08)
    lampa("dopln", "AREA", (-.80, -.98, 1.86), (0, 0, 1.52), 9.5, "#FFCB92", size=.45)
    pap = Obj("papir").box((0, 0, 0), (.20, .006, .28), M["papir"]).done()

    def pozy(t):
        pl, pp = max(puls(t, 3.45, .08, .45, .08), puls(t, 4.75, .08, .35, .08)), puls(t, 4.10, .08, .52, .08)
        g.stoj(0, 0, 0, z=.60, Smutek=1., OboNahoru=.35, PohledL=pl, PohledP=pp, Udiv=.35 * puls(t, 5.2, .1, .6, .1), Mrk=mrk(t, 4.04, 5.15), hlava=(9 * (pl - pp), 4 - 6 * puls(t, 5.2, .1, .8, .1)), bend=4 + dech(t), ramena=6, **ruka_ty(t, g))
        u = m["urednik"]
        v = cis(k(t, (3.3, 0.), (3.9, 1.), (4.95, 1.), (5.12, 0., "I"), (6, 0.)))          # ruka nahoře a úder na „auction“
        a, b = V((-.50, -.56, 1.40)), V((-.42, -.20, 2.02))
        u.stoj(.72, .50, kam_yaw(.72, .5, .15, -3), hlava=(-10, 2 - 6 * v), bend=5 + 4 * (1 - v), Zlost=.8, Soustredeni=.2, l=(.16, -.36, 1.22), ld=(-.3, -.8, .5), lp=(-.6, .4, .6), pest=(40, 30), r=tuple(a.lerp(b, v)), rd=(-.55, -.75, -.1 + .9 * v), rp=(.2, 0, -1))
        u.prsty(".R", {"ukazovak1": -26, "ukazovak2": -20})
        pap.matrix_world = Matrix.Translation(V(u.dlan(".L")) + V((0, -.03, .09))) @ (Rz(kam_yaw(.72, .5, .15, -3)) @ Rx(-24)).to_4x4()
        dav(m, t, {"E": (-1.65, .35)}, {"E": (4.75, "L")})
        for h, x, y, s, X, Z, kdy in ((m["A"], -.70, -1.30, "R", -.215, 1.46, 4.36), (m["B"], .84, -1.22, "L", .315, 1.58, 5.02)):      # ruce zájemců u krajů obrazu
            v = float(k(t, (kdy, 0.), (kdy + .26, 1.07, "o"), (kdy + .40, 1.)))
            h.stoj(x, y, kam_yaw(x, y), bend=3, pest=(8, 8), **{s: (X, y + .27, .66 + (Z - .66) * v), s + "d": (0, .15, 1), s + "p": (0, 1, 0)})
        sv.data.energy = 150 * (1 + .06 * math.sin(t * 9) + .04 * math.sin(t * 23))

    def kam_(t):
        u = cis(k(t, (3.2, 0.), (5.9, 1.)))
        return (.24 - .20 * u, -2.75 + .55 * u, 1.10 + .10 * u), (.03, 0, 1.60 - .02 * u), 46
    return pozy, kam_, (0, 0, 1.5)


def z05():
    """Pohled přes její rameno: půlkruh mužů, všichni se dívají na vás."""
    naves(), obloha("#3C484A", .62)
    bedna(0, 0, 3)
    pe, sv = stojan(-1.05, .30, 176, 150)
    g, m = Herec("Ty"), muzi("urednik", "A", "B", "C", "D", "sedlak", "F", "E")
    lampa("mesic", "SUN", (6, 5, 8), (0, 0, 0), .8, "#7F98A8", angle=.08)
    lampa("dopln", "AREA", (.3, .9, 2.9), (0, -2.6, 1.4), 95, "#FFCB92", size=.7)
    kde = {"A": (-.98, -2.25), "sedlak": (.02, -2.85), "C": (.98, -2.35), "B": (-.58, -3.75), "D": (.62, -3.80), "F": (1.95, -1.50), "E": (-1.95, -1.50)}

    def pozy(t):
        g.stoj(0, 0, 0, z=.60, Smutek=1., hlava=(cis(k(t, (11.1, -16), (12.0, 14), (13.0, 10), (13.8, -8))), 2), bend=5 + dech(t), ramena=6, **ruka_ty(t, g))
        u = m["urednik"]
        y_ = kam_yaw(.95, -.55, -.4, -3)
        u.stoj(.98, -.35, y_, hlava=(8 * math.sin(t * 1.6), 0), bend=3, Zlost=.5, l=(.30, -.44, 1.40 + .05 * math.sin(t * 4)), ld=(.1, -.9, .3), lp=(0, .3, 1), pest=(12, 40))
        dav(m, t, kde, {"C": (12.6, "R"), "A": (13.1, "L")})
        sv.data.energy = 150 * (1 + .06 * math.sin(t * 9) + .04 * math.sin(t * 23))

    def kam_(t):
        u = cis(k(t, (11.0, 0.), (14.0, 1.)))
        return (-.40 + .34 * u, 1.42 - .22 * u, 2.08 - .05 * u), (.05, -2.6, 1.36), 52
    return pozy, kam_, (0, -1.6, 1.5)


def z06():
    """Obrácená dražba: pět prstů, tři prsty, a sedlák s jedním – kamera jede od ruky k ruce."""
    naves(), obloha("#3C484A", .62)
    m = muzi("A", "C", "sedlak", "D", "F", "B")
    lampa("mesic", "SUN", (6, 5, 8), (0, 0, 0), .8, "#7F98A8", angle=.08)
    sv = lampa("lucerna", "POINT", (-.2, -.2, 2.35), (0, 0, 0), 85, "#FFB566", shadow_soft_size=.06)
    lampa("dopln", "AREA", (.6, .2, 1.6), (0, -2.4, 1.6), 24, "#FFCB92", size=.5)
    X = {"A": -1.62, "C": -.28, "sedlak": 1.10}

    def zvedni(h, x, kdy, prsty, t, **kw):
        u = float(k(t, (kdy, 0.), (kdy + .26, 1.08, "o"), (kdy + .40, 1.)))
        a, b = V((-.27, -.06, .80 * h.hd["hips"].z)), V((-.36, -.34, 1.60 * h.vys))
        c = a.lerp(b, u) + V((-.12, -.24, 0)) * math.sin(math.pi * min(1, max(0, u)))
        h.stoj(x, -2.45, 180 + kw.pop("yaw", 0), r=tuple(c), rd=(-.02, -.1 * u, u * 1.2 - (1 - u)), rp=(0, -1, 0) if u > .4 else (1, 0, 0), pest=(24, 4), bend=2 + dech(t, .25, x), **kw)
        z = {"ukazovak": 1, "prostrednik": 1, "prstenik": 1, "malik": 1}
        for q in prsty:
            z.pop(q, None)
        h.prsty(".R", {n + str(i): a for n in z for i, a in ((1, 78), (2, 88), (3, 60))})
        if "palec" not in prsty:
            h.prsty(".R", {"palec1": 34, "palec2": 40})

    def pozy(t):
        zvedni(m["A"], X["A"], 13.2, ("ukazovak", "prostrednik", "prstenik", "malik", "palec"), t, hlava=(-6, 0), Zlost=.2, Mrk=mrk(t, 14.2))
        zvedni(m["C"], X["C"], 14.34, ("ukazovak", "prostrednik", "palec"), t, hlava=(cis(k(t, (14.3, 14), (14.7, 0))), 0), Zlost=.4, Mrk=mrk(t, 15.0))
        zvedni(m["sedlak"], X["sedlak"], 15.55, ("ukazovak",), t, hlava=(cis(k(t, (15.2, 12), (15.6, 0))), cis(k(t, (15.4, 6), (16.0, -2)))), Zlost=.55, Usmev=cis(k(t, (15.9, 0.), (16.3, .9))), Mrk=mrk(t, 15.35))
        dav(m, t, {"D": (-.95, -3.55), "F": (.45, -3.7), "B": (2.1, -3.45)})
        sv.data.energy = 85 * (1 + .06 * math.sin(t * 9) + .04 * math.sin(t * 23))

    def kam_(t):
        x = cis(k(t, (13.8, X["A"]), (14.10, X["A"] + .04), (14.45, X["C"] - .03, "s"), (15.05, X["C"] + .04), (15.50, X["sedlak"] - .04, "s"), (17.2, X["sedlak"] + .02)))
        u = cis(k(t, (15.5, 0.), (17.2, 1.)))
        return (x + .16, -.62 - .34 * u, 1.72), (x + .13, -2.45, 1.70 + .02 * u), 47
    return pozy, kam_, None


def z07():
    """Na „gets you“ jí na rameno dopadne těžká ruka."""
    naves(zadni=False), obloha("#3C484A", .62)
    bedna(0, 0, 3)
    pe, sv = stojan(-1.02, .55, -8, 130)
    g, m = Herec("Ty"), muzi("sedlak")
    lampa("mesic", "SUN", (-6, 5, 8), (0, 0, 0), .9, "#7F98A8", angle=.08)
    lampa("dopln", "AREA", (-1.0, -1.8, 2.1), (0, 0, 1.4), 26, "#FFCB92", size=.6)

    def pozy(t):
        d = 17.27                                              # dopad
        u = cis(k(t, (17.0, 0.), (d, 1., "I"), (19, 1.)))
        sk = .028 * math.exp(-7 * max(0, t - d)) * (t >= d) + .012 * (t >= d)
        g.stoj(0, 0, 0, z=.60 - sk, Smutek=1. if t < d else .7, Udiv=0 if t < d else .8 * math.exp(-2.2 * (t - d)) + .1, Mrk=puls(t, d - .02, .03, .07, .08), hlava=(cis(k(t, (d, 0.), (d + .35, 16.))), cis(k(t, (d, 6.), (d + .06, 12.), (d + .45, -10.)))), PohledL=cis(k(t, (d + .1, 0.), (d + .3, 1.))), OboNahoru=.4, bend=5 + 5 * (t >= d) * math.exp(-4 * (t - d)), side=-3 * (t >= d), ramena=8, **ruka_ty(t, g))
        s = m["sedlak"]
        a, b = V((.20, .28, 1.95)), V((.150, .035, 1.475 - sk))
        s.stoj(.47, .62, -14, z=.10, bend=10, hlava=(-14, 16), Zlost=.7, Usmev=.35, R=tuple(a.lerp(b, u)), Rd=(-.35, -.80, -.42), Rp=(-.1, .3, -1), pest=(20, 16 + 16 * (t >= d)))
        sv.data.energy = 130 * (1 + .06 * math.sin(t * 9))

    def kam_(t):
        d = 17.27
        o = .035 * math.exp(-9 * max(0, t - d)) * math.sin(60 * (t - d)) * (t >= d)
        u = cis(k(t, (17.1, 0.), (18.2, 1.)))
        return (-.10, -1.72 + .16 * u, 1.46), (.06, 0, 1.52 + o), 44
    return pozy, kam_, (0, 0, 1.45)


# ============================================================================ chudá světnice
def svetnice(dvere=0.):
    """Roubená místnost chudé rodiny; dveře v zadní stěně otevřené o úhel dvere."""
    paleta()
    ma("stena_ch", "#6A5239", "lezate", .25, barva=.12), ma("podlaha", "#5B4733", "delka", .24, osa=0, barva=.15), ma("omit_ch", "#857A63")
    Obj("podlaha").box((0, 0, -.05), (4.4, 4.6, .1), M["podlaha"]).done()
    o = Obj("steny")
    for x in (-2.15, 2.15):
        o.box((x, 0, 1.25), (.1, 4.6, 2.5), M["stena_ch"])
    X0, X1, Y = .52, 1.46, 2.2                                 # otvor dveří
    o.box(((-2.2 + X0) / 2, Y, 1.25), (X0 + 2.2, .14, 2.5), M["stena_ch"]), o.box(((X1 + 2.2) / 2, Y, 1.25), (2.2 - X1, .14, 2.5), M["stena_ch"]), o.box(((X0 + X1) / 2, Y, 2.27), (X1 - X0, .14, .46), M["stena_ch"])
    for x in (X0 - .05, X1 + .05):
        o.box((x, Y - .05, 1.02), (.12, .20, 2.04), M["tram"])
    o.box(((X0 + X1) / 2, Y - .05, 2.09), (X1 - X0 + .22, .20, .13), M["tram"])
    for i in range(5):
        o.box((-2 + i, 0, 2.42), (.18, 4.6, .20), M["tram"])
    o.box((0, 0, 2.56), (4.5, 4.7, .08), M["prkna"])
    okno(o, (-.62, Y - .07, 1.50), 0, (.50, .58), False, None)
    o.box((-.62, Y - .11, 1.50), (.44, .012, .52), ma("okno_mraz", "#53707C", em=.35))
    o.box((-.10, Y - .09, 1.86), (.045, .03, .30), M["tmava"]), o.box((-.10, Y - .09, 1.92), (.17, .03, .045), M["tmava"])      # křížek
    o.done()
    d = Dum(X1, Y - .02, -dvere)
    q = d.d("dvere")
    q.box((-(X1 - X0) / 2, 0, 1.01), (X1 - X0 - .02, .06, 2.0), M["prkna"])
    for z in (.45, 1.55):
        q.box((-(X1 - X0) / 2, -.045, z), (X1 - X0 - .10, .03, .13), M["tram"])
    q.box((-(X1 - X0) + .10, -.06, 1.0), (.05, .06, .15), M["zelezo"])
    dv = d.hotovo()
    d = Dum(-1.62, 1.55, 0)                                    # studený sporák, hrnec, polička s jedním hrnkem
    q = d.d("sporak")
    q.box((0, 0, .40), (.80, .70, .80), M["cihla"]), q.box((0, 0, .82), (.86, .76, .05), M["zelezo"]), q.box((.0, -.36, .45), (.32, .03, .26), M["zelezo"]), q.cyl((-.2, .2, .84), (-.2, .2, 2.5), .075, .075, M["zelezo"], 8)
    rot(q, [(0, .845), (.13, .845), (.145, .98), (.155, .985), (.13, .98), (.12, .87), (0, .87)], M["plech"], 10, (.14, -.05, 0))
    d.hotovo()
    p = Obj("police")
    p.box((-1.98, -.2, 1.45), (.24, 1.1, .04), M["svetle"]), p.cyl((-1.98, 0, 1.47), (-1.98, 0, 1.57), .045, .05, M["plech"], 8)
    p.box((1.98, .4, 1.62), (.05, .9, .06), M["tram"])
    for i in (0, 1):
        p.box((1.93, .15 + .45 * i, 1.30), (.05, .30, .62), ma("hadr" + str(i), ("#5B5648", "#6B4C3C")[i]), rx=3 - 6 * i)
    p.done()
    return dv


def z03():
    """„Rodiče jsou jen chudí“: svíčka, prázdné misky, táta vysype z měšce jedinou minci."""
    svetnice(), obloha("#4A5860", .75)
    stul(0, .15, 0, (1.45, .80, .74)), lavice(0, .98, 0, (1.75, .32, .42))
    miska((-.50, .36, .74), .10), miska((.02, .34, .74), .10), miska((.34, .42, .74), .10)
    _, pl, sv = svicka((-.21, .10, .74), .10, 34)
    lampa("dopln", "AREA", (-.2, -1.5, 2.0), (0, .8, .9), 34, "#FFC58A", size=1.0)
    lampa("okno", "AREA", (-.62, 1.9, 1.6), (-.3, 0, .8), 10, "#8FB2C4", size=.5)
    g, ma_, ta = Herec("Ty"), Herec("Mama"), Herec("Tata", "bekovka")
    mes = Obj("mesec")                                         # měšec dnem vzhůru
    rot(mes, [(0, .12), (.045, .10), (.055, .05), (.030, .0), (.040, -.02)], ma("kuze_m", "#4E3423"), 9)
    mes = mes.done()
    mi = Obj("mince").cyl((0, 0, -.003), (0, 0, .003), .030, .030, ma("mince", "#B9A66A"), 14).done()

    def pozy(t):
        g.sed(0, .96, 0, .46, .30, hlava=(cis(k(t, (5.8, 0), (7.0, 0), (7.4, -20))), cis(k(t, (5.8, 6), (6.3, -3), (7.2, -2), (7.6, 14)))), Smutek=1., OboNahoru=.3, Mrk=mrk(t, 6.6, 8.1), bend=6 + dech(t), l=(.16, -.26, .80), r=(-.16, -.26, .80), ld=(-.5, -1, -.1), rd=(.5, -1, -.1), lp=(0, 0, -1), rp=(0, 0, -1), pest=(12, 12))
        ma_.sed(-.53, .98, 14, .45, .34, hlava=(cis(k(t, (5.8, 20), (7.0, 20), (7.5, 6))), 12), tilt=8, Smutek=1., bend=8 + dech(t, .22), l=(.33, -.10, 1.02), ld=(.6, -.5, -.6), lp=(.2, .4, -1), r=(-.10, -.40, .83), rd=(.7, -.7, 0), rp=(0, 0, -1), pest=(14, 14), Mrk=mrk(t, 7.1))
        u = cis(k(t, (6.9, 0.), (7.35, 1.)))
        kl = math.sin(t * 22) * .012 * puls(t, 7.3, .1, .35, .1)
        T = V((.36, .16, .74 + .17 + .07 * u + kl))
        ta.sed(.56, 1.00, -10, .45, .34, hlava=(-4, 20), Smutek=1., bend=9 + dech(t, .22, 1.), R=tuple(T + V((.03, .13, .09))), Rd=(-.15, -.85, -.5), Rp=(-.1, .3, -1), Rpole=(-.6, .1, -.4), l=(.12, -.44, .83), ld=(-.6, -.8, 0), lp=(0, 0, -1), pest=(14, 40), Mrk=mrk(t, 6.4, 8.2))
        mes.matrix_world = Matrix.Translation(T + V((0, 0, .02))) @ (Rx(-150 * u + kl * 300) @ Ry(8)).to_4x4()
        z0 = .745                                              # mince: vypadne, odrazí se, dotočí se a lehne
        td = 7.62
        if t < 7.45:
            mi.location, mi.hide_render = (0, 0, -9), True
        else:
            mi.hide_render = False
            q = t - 7.45
            zz = max(z0, .90 - 4.9 * q * q) if t < td + .02 else z0 + .035 * abs(math.sin((t - td) * 16)) * math.exp(-7 * (t - td))
            na = 90 * math.exp(-2.6 * max(0, t - td)) if t < 8.35 else 0
            mi.matrix_world = Matrix.Translation((.36 - .16 * min(1, q * 1.4), .14 - .16 * min(1, q), zz + .030 * math.sin(rad(na)))) @ (Rz(t * 900 * math.exp(-1.2 * q)) @ Rx(na)).to_4x4()
        bl = 1 + .10 * math.sin(t * 11) + .06 * math.sin(t * 27)
        sv.data.energy, pl.scale = 30 * bl, (1, 1, .9 + .16 * math.sin(t * 13))
        pl.rotation_euler = (0, .12 * math.sin(t * 7), 0)

    def kam_(t):
        u = cis(k(t, (5.7, 0.), (7.0, .35), (8.6, 1.)))
        return (-.04 + .12 * u, -2.72 + .66 * u, 1.50 - .02 * u), (.01 + .11 * u, .5, 1.06 - .15 * u), 47
    return pozy, kam_, (0, .5, .9)


def z04():
    """Dveře se rozletí: dva úředníci proti studenému ránu, stíny přes celou světnici."""
    dv = svetnice(0), obloha("#54656E", .95)
    Obj("venku").box((1, 8, -.16), (30, 11.4, .1), M["snih"]).done()
    for i, (x, y, v) in enumerate(((-1.6, 10, 5), (.6, 13, 7), (2.4, 11, 6), (4.2, 9, 5), (3.2, 15, 8))):
        smrk(x, y, v, i * 50, -.1, True, i)
    stul(-.72, .05, 12, (1.15, .75, .74))
    miska((-.95, .05, .74), .10), miska((-.45, .2, .74), .10)
    _, pl, sv = svicka((-.72, .0, .74), .08, 12)
    lampa("rano", "AREA", (1.45, 5.6, 2.9), (.45, -.6, .3), 900, "#B9D3DE", size=.35)
    lampa("dopln", "AREA", (-1.7, -1.7, 2.0), (-.2, .4, .9), 34, "#B9B4A4", size=1.0)
    g, ma_, u1, u2 = Herec("Ty"), Herec("Mama"), Herec("Uradnik", "burinka"), Herec("Uradnik", "plstak", {"svetr_uradnik": "#3A3026", "vlasy": "#6E675C", "knir": "#7B7468", "oboci": "#5E574C", "plstak": "#25211D"})
    ax = V((1.46, 2.18, 0))
    K0 = [q.matrix_world.copy() for q in dv[0]]
    pap = Obj("papir").box((0, 0, 0), (.21, .006, .29), M["papir"]).done()

    def pozy(t):
        w = cis(k(t, (8.86, 0.), (9.12, -98., "O"), (9.3, -92.), (12, -92.)))
        for q, m0 in zip(dv[0], K0):
            q.matrix_world = Matrix.Translation(ax) @ Rz(w).to_4x4() @ Matrix.Translation(-ax) @ m0
        c = cis(k(t, (8.9, 0.), (10.6, 1.)))
        u1.jdi(max(0, .62 * c), lambda d: (1.30, 3.10 - d, -8), hlava=(-8, 6), Zlost=.7, Soustredeni=.3, r=(-.20, -.42, 1.24), rd=(.2, -.8, .4), rp=(.5, .3, .5), pest=(24, 40))
        pap.matrix_world = Matrix.Translation(V(u1.dlan(".R")) + V((0, -.03, .10))) @ (Rz(-8) @ Rx(-20)).to_4x4()
        u2.stoj(1.00, 3.95 - .40 * c, 2, hlava=(-6, 4), Zlost=.5)
        s = cis(k(t, (8.95, 0.), (9.15, 1., "o")))
        o = cis(k(t, (9.3, 0.), (9.9, 1.)))
        ma_.stoj(-.62, .78, 150 - 28 * s, hlava=(6, 2), Udiv=.8 * s * (1 - o), Smutek=.4 + .6 * o, bend=8 * o, L=(-.23 + .04 * (1 - o), .36, 1.02), R=(-.22, .18, .92), Ld=(.7, -.6, -.2), Rd=(.8, -.2, -.1), Lp=(-.2, -.4, -1), Rp=(0, -.2, -1), pest=(14, 14))
        g.stoj(-.10, .18 + .12 * o, 172 - 14 * o, hlava=(cis(k(t, (9, 0), (9.2, -14))), -8), Udiv=.9 * s, Smutek=.5, bend=3 + dech(t), ramena=5, **ruka_ty(t, g))
        sv.data.energy = 12 * (1 + .1 * math.sin(t * 11)) * (1 if t < 9.02 else .0)
        pl.hide_render = t > 9.02                              # průvan zhasne svíčku
        if t > 9.0:
            PAPRSKY.append(([(.55, 2.2, 2.0), (1.45, 2.2, 2.0), (1.30, .1, .02), (.05, .1, .02)], .085 * s, (.72, .86, .92)))
        if 9.02 < t < 10.2:
            a = (t - 9.02) / 1.2
            PARA.extend([(-.72 - .10 * a + .02 * math.sin(6 * a + i), .0 - .05 * a, .86 + .20 * a + .07 * i * (1 + a), .018 + .03 * a + .006 * i, .75 * (1 - a)) for i in range(4)])

    def kam_(t):
        u = cis(k(t, (8.4, 0.), (11.2, 1.)))
        o = .012 * math.exp(-6 * max(0, t - 9.12)) * math.sin(50 * (t - 9.12)) * (t > 9.12)
        return (-.78 + .16 * u, -2.10 + .34 * u, 1.30 - .05 * u), (.50 + .14 * u, 2.2, 1.24 + o), 44
    return pozy, kam_, (.6, 1.2, 1.1)


# ============================================================================ cesta na statek
def svah(sir=60, hl=90, stoupani=.16, sn=("snih", "snih2"), cesta=True, seed=2, x0=0.):
    """Zasněžený svah stoupající od kamery (+Y), uprostřed ušlapaná cesta. Vrací funkci výšky."""
    rn = random.Random(seed)
    H = lambda x, y: stoupani * max(0, y) + .55 * math.sin(x * .16 + 1) * min(1, max(0, y) / 12) + .22 * math.sin(y * .33 + x * .21) + .0022 * x * x * min(1, max(0, y) / 10)
    osa = lambda y: x0 + 1.6 * math.sin(y * .10) + .02 * y
    X = [-sir / 2, -20, -13, -8, -5.2, -3.4, -2.2, -1.45, -.85, -.62, 0, .62, .85, 1.45, 2.2, 3.4, 5.2, 8, 13, 20, sir / 2]
    Y = [-8, -5, -3, -1.6, -.4, .8, 2, 3.3, 4.7, 6.3, 8, 10, 12.4, 15, 18, 22, 27, 33, 40, 50, 64, hl]
    o = Obj("svah")
    o.mats[:] = [M[sn[0]], M[sn[1]], ma("cesta", "#7F7A6B")]
    R = []
    for y in Y:
        rd = []
        for x in X:
            stred = abs(x) < .63 and cesta
            jit = 0 if abs(x) < 1 else .25
            xx = x + (osa(y) if abs(x) < 13 else 0) + rn.uniform(-jit, jit)
            rd.append(o.bm.verts.new((xx, y, H(xx, y) - (.07 if stred else 0) + rn.uniform(-.04, .04) * (abs(x) > .7))))
        R.append(rd)
    for j in range(len(Y) - 1):
        for i in range(len(X) - 1):
            A, B, C, D = R[j][i], R[j][i + 1], R[j + 1][i + 1], R[j + 1][i]
            ce = cesta and X[i] >= -.63 and X[i + 1] <= .63
            for tr in ((A, B, C), (A, C, D)):
                o.bm.faces.new(tr).material_index = 2 if ce else rn.random() < .38
    o.done()
    return H, osa


def z08():
    """Vzhůru na cizí statek: sedlák s lucernou napřed, za ním holčička s uzlíkem; kamera stoupá a ukáže, jak daleko to je."""
    paleta(), obloha("#6E706A", 1.15)
    H, osa = svah()
    hory(170, 360, 74, 5, .30, z0=2), hory(100, 260, 30, 8, .30, z0=8, m1="skala2", m2="skala")
    st = chalupa(5.6, 30, -14, W=8, D=9, seed=11, sviti=(1, 0, 0, 1, 0, 0))
    for o in st:
        o.location.z += H(5.6, 34) - .3
    rn = random.Random(5)
    for i in range(60):
        y = rn.uniform(9, 62)
        x = rn.choice((-1, 1)) * rn.uniform(4.5 + y * .10, 9 + y * .5)
        if not (0 < x < 13 and 24 < y < 44):
            smrk(x, y, rn.uniform(4.5, 9), rn.uniform(0, 360), H(x, y) - .2, True, i)
    for i in range(7):                                         # tyče podél cesty
        y = 2.2 + 3.1 * i
        o = Obj("tyc").cyl((0, 0, -.2), (.04, 0, 1.25), .032, .024, M["tram"], 6).done()
        o.location = (osa(y) + 1.05, y, H(osa(y) + 1.05, y))
    lampa("slunce", "SUN", (-8, 10, 6), (0, 0, 0), 3.0, "#E8AE72", angle=.06)
    lampa("dopln", "AREA", (-2.5, -3.5, 4.5), (0, 2, .8), 260, "#B9BDB4", size=2.5)
    g, s = Herec("Ty"), Herec("Sedlak", "plstak")
    pe, sv = petrolejka((0, 0, 0), .95, W=26)
    uz = Obj("uzel")                                           # uzlík s věcmi
    uz.ball((0, 0, 0), (.115, .10, .10), ma("uzlik", "#7C6A50"), 2)
    for sg in (-1, 1):
        uz.poly([(0, 0, .085), (sg * .10, .02, .17), (sg * .05, -.03, .10)], M["uzlik"])
    uz = uz.done()

    def pozy(t):
        d = .92 * (t - 18.0)
        zem = lambda x, y: H(x, y) - .07
        dr = lambda y0, dx: (lambda q: (osa(y0 + q) + dx, y0 + q, 180 + math.degrees(math.atan2(osa(y0 + q + .3) - osa(y0 + q - .3), .6)) * -1))
        s.jdi(d, dr(2.35, .40), zem, hlava=(4 * math.sin(t), 4), bend=9, r=(-.34, -.14, .80), rd=(0, 0, -1), pest=(24, 80))
        R = V(s.dlan(".R"))
        pe.location = R + V((0, 0, -.40 * .95)) + V((.02 * math.sin(t * 5), 0, 0))
        pe.rotation_euler = (0, .10 * math.sin(t * 5), 0)
        sv.location, sv.data.energy = pe.location + V((0, 0, .16)), 26 * (1 + .06 * math.sin(t * 9))
        g.jdi(d * 1.0, dr(1.05, -.34), zem, delka=.62, hlava=(cis(k(t, (18.1, 30), (18.9, 34), (19.6, 0))), cis(k(t, (18.1, -4), (19.6, 10)))), bend=11, Smutek=1., r=(-.10, -.20, .60), rd=(.6, -.7, -.2), rp=(.2, .3, 1), l=(.10, -.20, .60), ld=(-.6, -.7, -.2), lp=(-.2, .3, 1), pest=(50, 50))
        uz.location = g.bod("chest", (0, -.225, .66))

    def kam_(t):
        u, v = cis(k(t, (18.0, 0.), (21.2, 1.))), cis(k(t, (18.9, 0.), (21.3, 1.)))
        return (-.55 - .25 * u, -2.15 + .75 * u, 1.05 + 1.75 * v), (.25 + .55 * v, 3.0 + 3 * v, 1.35 + 1.05 * v), 50 + 3 * v
    return pozy, kam_, (0, 2, 1.2)


# ============================================================================ statek v řezu: vlevo teplá kuchyň, vpravo tmavý chlév
def rez():
    """Dům jako rozříznutý: kuchyň (x −3…0), zeď, chlév (x .3…3.6), nad tím seník a střecha pod sněhem."""
    paleta()
    ma("podlaha", "#6A5239", "delka", .22, osa=0, barva=.14), ma("rez_zdi", "#3A2E24"), ma("stena_k", "#8A7048", "lezate", .28, barva=.08), ma("zed_ch", "#5E594C", "kamen", .24, .34, barva=.14), ma("slama", "#8E7744")
    ma("hlina_rez", "#2B221A")
    HL, V1 = 3.1, 2.32
    o = Obj("rez")
    o.box((0, HL / 2, -.9), (14, HL + .4, 1.8), M["hlina_rez"])                             # země v řezu
    o.box((-1.55, HL / 2, .02), (3.1, HL, .06), M["podlaha"]), o.box((1.95, HL / 2, .02), (3.3, HL, .06), M["hlina"])
    o.box((-1.55, HL, V1 / 2), (3.1, .12, V1), M["stena_k"]), o.box((1.95, HL, V1 / 2), (3.3, .16, V1), M["zed_ch"])
    for x, w in ((-3.2, .26), (.15, .30), (3.72, .30)):
        o.box((x, HL / 2, V1 / 2), (w, HL + .1, V1), M["zed_ch"] if x > 0 else M["stena_k"]), o.box((x, -.06, V1 / 2), (w, .06, V1 + .02), M["rez_zdi"])
    o.box((.25, HL / 2, V1 + .08), (7.5, HL + .1, .12), M["prkna"]), o.box((.25, -.06, V1 + .08), (7.5, .06, .18), M["rez_zdi"])
    for i in range(9):
        o.box((-3.0 + .82 * i, HL / 2, V1 - .06), (.13, HL, .15), M["tram"])
    t = math.tan(rad(27))                                      # střecha
    L_ = 4.75 / math.cos(rad(27))
    for sg in (-1, 1):
        c = (.25 + sg * 2.35, HL / 2, V1 + .15 + t * 2.4)
        o.box(c, (L_, HL + .5, .14), M["sindel"], ry=sg * 27), o.box((c[0], c[1], c[2] + .17), (L_, HL + .5, .20), M["snih"], ry=sg * 27), o.box((c[0], -.30, c[2]), (L_, .06, .20), M["tmava"], ry=sg * 27)
    for x in (-1.2, .25, 1.7):
        o.box((x, .2, V1 + 1.0), (.13, .13, 2.0 + (.5 if x == .25 else 0)), M["tram"])
    o.box((.25, .2, V1 + 1.05), (4.6, .12, .14), M["tram"]), o.box((.25, HL - .1, V1 + 1.2), (5.2, .1, 2.4), M["prkna"])
    o.done()
    seno(-1.4, 1.7, V1 + .12, 1.3, .9, .85, 1, 110), seno(1.9, 1.8, V1 + .12, 1.5, .9, .75, 2, 110)
    d = Obj("chlev")                                           # sláma, žebřík s vidlemi, jesle, dveře
    rn = random.Random(7)
    for i in range(170):
        x, y = rn.uniform(.45, 3.4), rn.uniform(.1, 2.9)
        w = rn.uniform(0, 3.14)
        d.cyl((x, y, .06), (x + .17 * math.cos(w), y + .17 * math.sin(w), .065 + rn.uniform(0, .04)), .007, .006, M["slama"] if i % 3 else M["seno2"], 3)
    d.box((3.05, 1.5, .62), (.55, 1.5, .10), M["tram"]), d.box((2.80, 1.5, .78), (.06, 1.5, .34), M["svetle"])
    for y in (.8, 1.5, 2.2):
        d.box((2.86, y, .30), (.09, .09, .6), M["tram"])
    d.cyl((.62, 2.7, .05), (.80, 2.95, 1.75), .018, .016, M["svetle"], 6)
    for sg in (-1, 0, 1):
        d.cyl((.80 + sg * .06, 2.95, 1.72), (.80 + sg * .07, 2.95, 1.98), .008, .004, M["zelezo"], 4)
    d.done()
    k_ = Obj("kuchyn")                                         # police s talíři, hrnce, kříž, hodiny
    k_.box((-1.9, HL - .14, 1.62), (1.5, .2, .04), M["tram"]), k_.box((-1.9, HL - .14, 1.92), (1.5, .2, .04), M["tram"])
    for i in range(5):
        k_.cyl((-2.5 + .3 * i, HL - .15, 1.79), (-2.5 + .3 * i, HL - .12, 1.79), .115, .115, M["bila"], 12), k_.cyl((-2.45 + .29 * i, HL - .14, 1.94), (-2.45 + .29 * i, HL - .14, 2.06), .05, .055, M["plech" if i % 2 else "mosaz"], 8)
    okno(k_, (-.62, HL - .07, 1.45), 0, (.52, .62), False, None)
    k_.done()


def z09():
    """Jedna jízda skrz zeď: u stolu teplo a polévka, za zdí ve tmě vy s plechovou miskou vedle krávy."""
    rez(), obloha("#3E4C54", .55)
    kamna(-2.55, 2.45)
    stul(-1.55, 1.25, 0, (1.15, .80, .74)), lavice(-1.55, 1.98, 0, (1.2, .3, .44))
    za, zs = zaves_lampa((-1.55, 1.2, 1.62), 2.3, 85)
    for x, y in ((-1.95, 1.18), (-1.15, 1.18), (-1.55, 1.50)):
        miska((x, y, .74), .105, "bila", ma("polevka", "#9B7038"))
    hr = Obj("hrnec")
    rot(hr, [(0, 0), (.14, 0), (.155, .03), (.155, .17), (.165, .18), (.145, .18), (.140, .05), (0, .05)], M["zelezo"], 12), hr.cyl((0, 0, .13), (0, 0, .14), .143, .143, ma("polevka", "#9B7038"), 12)
    hr = hr.done()
    hr.location = (-1.52, 1.12, .74)
    ch = Obj("chleb").ball((0, 0, 0), (.14, .10, .075), ma("chleb", "#8A5C2F"), 2).done()
    ch.location = (-1.32, 1.36, .80)
    zidle(-2.32, 1.22, 90), zidle(-.78, 1.22, -90)
    kr, hl_, oc = krava(2.42, 1.98, -72, 1.0)
    kbelik((1.08, 1.08, .05), .95, dnem=True), konev((.62, 2.1, .05), .85), kbelik((3.2, .5, .05), .9)
    lampa("mesic", "AREA", (2.4, -1.9, 2.3), (1.3, 1.2, .7), 290, "#93B2C2", size=.5)
    lampa("dopln", "AREA", (-1.4, -2.0, 2.2), (-1.5, 1.4, .9), 24, "#FFC58A", size=1.0)
    sk = lampa("skvira", "SPOT", (.36, 1.30, 1.9), (1.2, 1.05, .5), 45, "#FFB968", spot_size=rad(40), shadow_soft_size=.02)
    g, s, sy, se = Herec("Ty"), Herec("Sedlak"), Herec("Syn"), Herec("Selka")
    mi = miska((0, 0, 0), .085, "plech", ma("kase", "#6E6048"))
    klin(1.08, 1.10, -14, ((-.085, .545, .125, .05), (-.200, .505, .165, .07), (-.300, .475, .195, .07), (-.362, .415, .205, .04), (-.385, .300, .210, .01), (-.380, .175, .220, 0)))
    lz = [Obj("lzice").cyl((0, 0, 0), (0, -.15, .015), .006, .005, M["plech"], 5).ball((0, -.17, .015), (.022, .032, .010), M["plech"], 1).done() for _ in range(3)]

    def jez(h, t, per, fa, tal, usta, s):
        """Lžíce mezi talířem a pusou."""
        a = ((t + fa) / per) % 1
        u = cis(k(a, (0, 0.), (.25, 0.), (.45, 1.), (.60, 1.), (.85, 0.), (1, 0.)))
        return V(tal).lerp(V(usta), u) + V((0, 0, .05 * math.sin(math.pi * u))), u

    def pozy(t):
        a, u = jez(s, t, 1.7, .3, (-2.02, 1.10, .84), (-2.08, 1.06, 1.17), 1)
        s.sed(-2.30, 1.22, 84, .47, .34, hlava=(-6, 12 - 6 * u), bend=8, L=tuple(a), Ld=(.8, -.1, .1), Lp=(0, .5, -.8), r=(-.22, -.38, .80), rd=(.4, -.9, 0), rp=(0, 0, -1), pest=(60, 14), Mrk=mrk(t, 21.9, 23.4), Zlost=.2)
        a2, u2 = jez(sy, t, 1.5, .9, (-1.12, 1.12, .82), (-1.08, 1.10, .99), 1)
        sy.sed(-.84, 1.22, -84, .47, .30, hlava=(4, 8 - 8 * u2), bend=8, R=tuple(a2), Rd=(-.8, -.1, .1), Rp=(0, .5, -.8), l=(.10, -.24, .80), ld=(-.4, -.9, 0), lp=(0, 0, -1), pest=(14, 60), Usmev=.8, Mrk=mrk(t, 22.3))
        a3, u3 = jez(se, t, 2.0, 1.3, (-1.62, 1.44, .86), (-1.58, 1.62, 1.14), 1)
        se.sed(-1.55, 1.98, 0, .47, .30, hlava=(cis(k(t, (21, 14), (22.2, -14))), 8 - 5 * u3), bend=8, R=tuple(a3), Rd=(.2, -.9, 0), Rp=(.4, .2, -.8), l=(.16, -.36, .80), ld=(-.5, -.8, 0), lp=(0, 0, -1), pest=(14, 60), Usmev=.4, Mrk=mrk(t, 21.6, 23.0))
        for q, h, st_ in zip(lz, (s, sy, se), (".L", ".R", ".R")):
            q.matrix_world = Matrix.Translation(h.dlan(st_)) @ (V(h.dlan(st_)) - h.pos["hand" + st_]).to_track_quat("-Y", "Z").to_matrix().to_4x4()
        # vy v chlévě
        d_ = 2 * math.sin(t * .9)
        v = cis(k(t, (23.2, 0.), (23.7, 1.), (24.5, 1.), (24.9, 0.)))
        g.sed(1.08, 1.10, -14, .30, .26, z=.05, hlava=(cis(k(t, (22.6, 34), (23.6, 34), (24.2, -4))), 6 - 6 * v), bend=12 + dech(t), Smutek=1., OboNahoru=.3, l=(.10, -.20, .60), r=(-.07, -.21, .585 + .0 * v), ld=(-.7, -.6, .1), rd=(.7, -.6, .1), lp=(-.3, .1, 1), rp=(.3, .1, 1), pest=(30, 30), ramena=6, Mrk=mrk(t, 23.4, 24.7))
        mi.location = (V(g.dlan(".L")) + V(g.dlan(".R"))) / 2 + V((0, -.01, .02))
        natoc(hl_, 6 + 5 * math.sin(t * 1.1), 0, -12 + 8 * math.sin(t * .7)), natoc(oc, 0, 10 * math.sin(t * 2.2))
        PARA.extend(para_z_pusy(g, t))
        PARA.extend([(-1.52 + .03 * math.sin(t * 2 + i), 1.12, .93 + .050 * i + .04 * ((t * .8) % 1), .024 + .007 * i, .40 * (1 - i / 5)) for i in range(4)])
        zs.data.energy = 85 * (1 + .03 * math.sin(t * 8))

    def kam_(t):
        u = cis(k(t, (21.1, 0.), (22.62, .06), (23.75, .97, "s"), (25.1, 1.)))
        v = cis(k(t, (23.7, 0.), (25.1, 1.)))
        return (-1.55 + 2.85 * u, -3.55 + .30 * v, 1.36 - .10 * v), (-1.55 + 2.85 * u, 1.2, 1.24 - .13 * v), 50
    return pozy, kam_, None


# ============================================================================ prasata
def z10():
    """Noc v chlívku: holčička loví z koryta bramboru, prasata na ni koukají, za ní se mihne světlo."""
    paleta(), obloha("#46555C", .8)
    ma("zed_p", "#66604F", "kamen", .26, .38, barva=.14)
    Obj("zem").box((0, 1, -.05), (6, 6, .1), M["hlina"]).done()
    o = Obj("zdi")
    o.box((0, 2.35, 1.2), (5, .2, 2.4), M["zed_p"]), o.box((-1.75, .6, 1.2), (.2, 4, 2.4), M["prkna"]), o.box((1.75, .6, 1.2), (.2, 4, 2.4), M["prkna"])
    for i in range(4):
        o.box((0, -.4 + .9 * i, 2.30), (3.6, .15, .17), M["tram"])
    o.box((0, 1.2, 2.42), (3.8, 4, .06), M["prkna"])
    okno(o, (.62, 2.24, 1.62), 0, (.42, .42), False, None)
    o.done()
    rn = random.Random(3)
    d = Obj("slama")
    for i in range(260):
        x, y, w = rn.uniform(-1.6, 1.6), rn.uniform(-1.3, 2.1), rn.uniform(0, 3.14)
        d.cyl((x, y, .01), (x + .18 * math.cos(w), y + .18 * math.sin(w), .015 + rn.uniform(0, .05)), .007, .006, M["seno"] if i % 3 else M["seno2"], 3)
    d.done()
    koryto(0, -.62, 0, 1.55)
    p1, p2, p3 = prase(-.92, .52, 34, 1.0), prase(.98, .42, -36, 1.05, "#94705F"), prase(1.05, 1.62, 70, .9, "#A67F6C")
    pe, sv = petrolejka((-1.18, 1.95, 1.42), 1.15, W=62)
    Obj("hak").box((-1.18, 2.12, 1.90), (.05, .30, .05), M["zelezo"]).done()
    lampa("dopln", "AREA", (.5, -2.2, 1.05), (0, 0, .75), 62, "#F0C197", size=.7)
    mihne = lampa("mihne", "SPOT", (1.4, 5, 1.6), (.3, 1.0, .6), 0, "#FFC47A", spot_size=rad(30))
    g = Herec("Ty")
    br = Obj("brambora").ball((0, 0, 0), (.046, .040, .036), M["brambora"], 1).done()

    def pozy(t):
        u = cis(k(t, (25.1, 0.), (25.7, 1.), (26.25, 1.), (26.75, 2.), (28, 2.)))           # sahá, bere, tiskne k sobě
        poh = cis(k(t, (26.3, 0.), (26.55, 1.), (27.2, 1.), (27.4, 0.)))                    # ohlédne se
        A, B, C = V((-.14, -.30, .52)), V((-.06, -.52, .30)), V((-.03, -.20, .50))
        T = A.lerp(B, min(1, u)) if u <= 1 else B.lerp(C, u - 1) + V((0, 0, .06 * math.sin(math.pi * (u - 1))))
        # klečí za korytem
        g.poza(hip=(.02, .02, .36), yaw=-4, bend=16 + 8 * min(1, u) - 14 * max(0, u - 1), hlava=(cis(-34 * poh + 5), 2 - 12 * poh), Smutek=.7, Udiv=.45 * poh, PohledL=.9 * poh, OboDolu=.0, OboNahoru=.4, ramena=6, Mrk=mrk(t, 25.4, 27.3),
               R=tuple(T), Rd=(.12, -.6, -.75) if u < 1.3 else (.7, -.4, .3), Rp=(.2, .6, -.6) if u < 1.3 else (0, .4, 1), L=(.17, -.36, .44) if u < 1.5 else (.06, -.22, .47), Ld=(-.2, -.9, -.2) if u < 1.5 else (-.7, -.4, .3), Lp=(0, 0, -1) if u < 1.5 else (0, .4, 1), pest=(30, 24 + 26 * min(1, u)),
               fL=(.10, .30, .07, 0, 60), fR=(-.08, .30, .07, 0, 60), kolena=(0, -1, -.4))
        br.location = V(g.dlan(".R")) + V((0, -.01, .012)) if u > .98 else (-.06, -.56, .27)
        for (tl, hl_), f in zip((p1, p2, p3), (0., 2., 4.)):
            natoc(hl_, 10 + 8 * math.sin(t * 2.6 + f) * (1 - poh), 0, 6 * math.sin(t * 1.3 + f))
        sv.data.energy = 62 * (1 + .07 * math.sin(t * 9) + .04 * math.sin(t * 21))
        mihne.data.energy = 420 * puls(t, 26.25, .15, .4, .3)
        mihne.location.x = 2.2 - 2.2 * cis(k(t, (26.2, 0.), (27.0, 1.)))

    def kam_(t):
        u = cis(k(t, (25.0, 0.), (27.7, 1.)))
        return (.36 - .34 * u, -2.62 + .42 * u, 1.18 - .06 * u), (.02, .1, .66 + .02 * u), 47
    return pozy, kam_, (0, 0, .7)


# ============================================================================ práce
def z11():
    """Proti zapadajícímu slunci: malá postava vleče do stráně otep sena větší než ona sama; nahoře sedí sedlák s dýmkou."""
    paleta(), obloha("#77706A", 1.0)
    ST = .50                                                    # sklon stráně zleva doprava nahoru
    H = lambda x, y=0: ST * x + .10 * math.sin(x * 1.3) + .06 * math.sin(y * 1.1 + x)
    ma("louka", "#5B5436"), ma("louka2", "#6B6140")
    rn = random.Random(4)
    o = Obj("stran")
    X, Y = [-14 + .8 * i for i in range(38)], [-6, -4, -2.6, -1.4, -.4, .6, 1.8, 3.4, 5.5, 8.5]
    R = [[o.bm.verts.new((x + rn.uniform(-.2, .2), y + rn.uniform(-.2, .2), H(x, y) - .012 * max(0, y - 1) ** 2 - .55 * max(0, y - 3.4) + rn.uniform(-.03, .03))) for x in X] for y in Y]
    o.mats[:] = [M["louka"], M["louka2"]]
    for A, B in zip(R, R[1:]):
        for i in range(len(A) - 1):
            for tr in ((A[i], A[i + 1], B[i + 1]), (A[i], B[i + 1], B[i])):
                o.bm.faces.new(tr).material_index = rn.random() < .4
    tr_ = Obj("trava")
    for i in range(1500):
        x, y = rn.uniform(-3.5, 4.5), rn.uniform(-2.8, 1.6)
        w = rn.uniform(-.10, .10)
        tr_.cyl((x, y, H(x, y) - .02), (x + w, y + rn.uniform(-.05, .05), H(x, y) + rn.uniform(.06, .20)), .007, .002, M["seno" if i % 4 else "louka2"], 3)
    o.done(), tr_.done()
    hory(120, 300, 34, 12, .5, z0=-16, m1="skala2", m2="skala"), hory(170, 380, 62, 4, .42, z0=-14)
    for i, (x, y, v) in enumerate(((-6.5, 5.5, 6), (-8.6, 7, 7.5), (-4.6, 7.8, 5), (6.6, 6.5, 5.5))):
        smrk(x, y, v, i * 40, H(x, y) - 2.6, False, i)
    lampa("slunce", "SUN", (5, 9, 3.4), (0, 0, 0), 3.6, "#F0A95E", angle=.05)
    lampa("dopln", "AREA", (-.6, -4.4, 2.3), (0, 0, 1), 330, "#D9BE9C", size=1.4)
    g, s = Herec("Ty"), Herec("Sedlak", "plstak")
    ot = otep(.98)
    lavice(0, 0, 0)
    bpy.data.objects["lavice"].matrix_world = Matrix.Translation((1.36, 2.75, H(1.36, 2.75) + .02)) @ Rz(-14).to_4x4()
    dy = Obj("dymka").cyl((0, 0, -.025), (0, 0, .030), .020, .024, M["tmava"], 8).cyl((0, .01, -.01), (.07, .10, .035), .007, .005, M["tmava"], 5).done()

    def pozy(t):
        d = .33 * (t - 27.4)
        x = -.62 + d
        zem = lambda x_, y_: H(x_, 0)
        dr = lambda q: (-.62 + q, 0, 90)                       # jde doprava
        kr = .5 + .5 * math.sin(2 * math.pi * d / .44)
        g.jdi(d, dr, zem, delka=.44, hlava=(-46, -14), bend=26, pitch=6, Smutek=.8, Soustredeni=.6, Mrk=mrk(t, 28.3), ramena=8, Zlost=.1, l=(.10, -.10, .73), ld=(-.2, .1, 1), r=(-.10, -.10, .73), rd=(.2, .1, 1), pest=(76, 76))
        C = V(g.pos["chest"]) + V((-.50, .10, .52 + .016 * kr))
        ot.matrix_world = Matrix.Translation(C) @ (Ry(24 + 2.5 * math.sin(2 * math.pi * d / .44)) @ Rz(20)).to_4x4() @ Matrix.Scale(.98, 4)
        s.sed(1.36, 2.70, -30, .44, .42, z=H(1.36, 2.75) + .02, hlava=(18, 4), bend=-4, R=None, l=(.22, -.44, .62), ld=(0, -1, 0), lp=(0, 0, -1), r=(-.13, -.34, 1.02), rd=(.55, -.35, .55), rp=(.3, .8, -.2), pest=(20, 62), Usmev=.4)
        dy.matrix_world = Matrix.Translation(V(s.dlan(".R")) + V((.01, -.02, .035))) @ Rz(-30).to_4x4()
        for j in range(5):
            a = ((t * .5 + j / 5) % 1)
            q = V(s.dlan(".R")) + V((-.02 - .26 * a + .05 * math.sin(6 * a + j), -.06, .10 + .62 * a))
            PARA.append((*q, .045 + .11 * a, .75 * (1 - a)))

    def kam_(t):
        u = cis(k(t, (27.4, 0.), (29.9, 1.)))
        x = -.40 + .72 * u
        return (x - .10, -4.55 + .20 * u, H(x) + .78 + .06 * u), (x - .02, 0, H(x) + .95), 47
    return pozy, kam_, None


# ============================================================================ stodola
def stodola(vrata=False):
    """Studená stodola: prkenné stěny se škvírami, seno, trámy; vrata v zadní stěně."""
    paleta()
    ma("prk_st", "#6B5843", "svisle", .21, barva=.17), ma("podlaha", "#5E4C39", "delka", .24, osa=0, barva=.15)
    Obj("podlaha").box((0, 0, -.05), (6, 6.4, .1), M["podlaha"]).done()
    rn = random.Random(12)
    o = Obj("steny")
    def stena(x0, x1, osa, kde, h, dira=None):
        x = x0
        while x < x1:
            w = rn.uniform(.17, .25)
            if not (dira and dira[0] < x + w / 2 < dira[1]):
                c, s_ = ((x + w / 2, kde, h / 2), (w - .022, .04, h)) if osa == "x" else ((kde, x + w / 2, h / 2), (.04, w - .022, h))
                o.box(c, s_, M["prk_st"])
            elif dira:
                o.box((x + w / 2, kde, h / 2 + 1.06), (w - .022, .04, h - 2.12), M["prk_st"])
            x += w
    D = (.35, 1.65) if vrata else None
    stena(-3, 3, "x", 3.0, 3.4, D), stena(-3, 3, "y", -2.9, 3.4), stena(-3, 3, "y", 2.9, 3.4)
    for x in (-2.8, -.9, *((.27, 1.73) if vrata else (1.0,)), 2.8):
        o.box((x, 2.92, 1.7), (.17, .17, 3.4), M["tram"])
    for z in (.9, 2.2) if not vrata else (2.2,):
        o.box((0, 2.9, z), (6, .12, .15), M["tram"])
    for i in range(4):
        o.box((-2.4 + 1.6 * i, 0, 2.95), (.18, 6.4, .20), M["tram"])
    o.box((0, 0, 3.10), (6, 6.4, .06), M["prkna"])
    o.done()
    return D


def z12():
    """Mráz ve stodole: schoulená v seně, měsíc prosvítá škvírami, od pusy jde pára, prosívá sníh."""
    stodola(), obloha("#5F7C8C", .60)
    seno(.05, .95, 0, 1.55, 1.05, 1.02, 5, 330), seno(-1.9, 1.6, 0, 1.3, 1.2, 1.35, 6, 220), seno(2.1, 1.7, 0, 1.2, 1.2, 1.5, 7, 220), seno(0, -.15, 0, 1.25, .75, .13, 8, 260)
    lampa("mesic", "SUN", (3.2, 6.5, 5.2), (0, 0, 0), 5.2, "#A9C6D4", angle=.012)
    lampa("dopln", "AREA", (1.5, -1.9, 2.3), (0, 0, .5), 74, "#A9C0CA", size=.7)
    lampa("tvar", "AREA", (-.7, -1.6, .9), (0, -.2, .5), 9, "#D8C9AE", size=.4)
    g = Herec("Ty")
    sn = Obj("navat")
    for x, y, a, b in ((-1.2, 2.75, 1.2, .35), (2.5, .2, .5, 1.3), (-2.6, -.3, .4, 1.2), (.9, -1.15, .55, .28)):
        sn.ball((x, y, 0), (a, b, .13), M["snih"], 2)
    for v in sn.bm.verts:
        v.co += V((0, 0, .02 * math.sin(v.co.x * 7) * math.cos(v.co.y * 6)))
    sn.done()
    d_ = Obj("vidle").cyl((-1.05, -.05, 0), (-1.30, .55, 1.75), .018, .016, M["svetle"], 6)
    for sg in (-1, 0, 1):
        d_.cyl((-1.30 + sg * .06, .55, 1.73), (-1.33 + sg * .075, .63, 2.0), .008, .004, M["zelezo"], 4)
    d_.done()
    petrolejka((.98, -.30, 0), 1.0, sviti=False)
    kl = klin(-.02, -.05, 10, ((-.050, .345, .120, .04), (-.150, .405, .155, .06), (-.240, .448, .180, .07), (-.312, .405, .190, .04), (-.326, .270, .200, .01), (-.322, .080, .210, 0)))

    def pozy(t):
        tr = .0035 * math.sin(t * 47) * (.4 + .6 * max(0, math.sin(t * 2.1)))               # třese se zimou
        g.sed(-.02 + tr, -.05, 10, .13, .27, z=.03, hlava=(-8, -10 + 3 * math.sin(t * .9)), tilt=13, bend=25 + 2 * dech(t, .3), Smutek=.9, OboNahoru=.3, Mrk=cis(k(t, (29.7, .35), (30.2, .45), (30.7, 1.), (31.2, 1.), (31.45, .35), (32.4, .5))),
              l=(-.005, -.268, .512), r=(.020, -.292, .480), ld=(-.9, -.35, -.12), rd=(.9, -.35, -.12), lp=(0, -.1, -1), rp=(0, -.1, -1), lpole=(.9, .1, .1), rpole=(-.9, .1, .1), pest=(26, 26), ramena=9)
        kl.location.x = -.02 + tr
        PARA.extend(para_z_pusy(g, t, 1.7, .2, 1.25))
        for i, x in enumerate((-1.75, -.80, .10, 1.0, 1.9)):   # měsíční pruhy
            PAPRSKY.append(([(x, 2.95, 2.85), (x + .10, 2.95, 2.85), (x - 1.05, .1, .35), (x - 1.40, .1, .35)], .085 + .02 * math.sin(t * .7 + i), (.70, .86, .95)))

    def kam_(t):
        u = cis(k(t, (29.6, 0.), (32.5, 1.)))
        return (.42 - .16 * u, -2.72 + .60 * u, 1.05 - .12 * u), (.02 - .02 * u, .1, .80 - .10 * u), 47
    return pozy, kam_, (0, -.1, .5)


def z17():
    """Sedlák bez masky: silueta s lucernou ve vratech, ona v popředí v seně."""
    D = stodola(True)
    obloha("#5F7C8C", .50)
    Obj("venku").box((0, 9, -.16), (30, 12, .1), M["snih"]).done()
    for i, (x, y, v) in enumerate(((-1.6, 10, 5), (.6, 13, 7), (2.4, 11, 6), (4.2, 9, 5), (3.2, 15, 8))):
        smrk(x, y, v, i * 50, -.1, True, i)
    seno(-.40, -.75, 0, 1.05, .8, .42, 5, 260), seno(-1.9, 1.7, 0, 1.2, 1.1, .95, 6, 200), seno(2.6, .6, 0, .9, 1.2, .8, 7, 160)
    lampa("mesic", "AREA", (1.6, 6.2, 3.6), (.7, 0, .2), 520, "#A9C6D4", size=.5)
    lampa("dopln", "AREA", (-1.5, -2.1, 1.9), (-.4, -.6, .7), 60, "#C3B79F", size=.8)
    pe, sv = petrolejka((0, 0, 0), 1.0, W=46)
    g, s = Herec("Ty"), Herec("Sedlak", "plstak")
    for sg, x in ((-1, .30), (1, 1.70)):                       # rozevřená vrata
        d = Dum(x, 3.05, sg * -108 if sg < 0 else 108)
        q = d.d("vrata")
        q.box((-sg * .33, 0, 1.05), (.64, .05, 2.08), M["prk_st"])
        d.hotovo()

    def pozy(t):
        u = cis(k(t, (42.7, 0.), (43.5, .75, "o"), (45.2, 1.)))
        s.jdi(.75 * u, lambda d: (1.0, 3.95 - d, -6), hlava=(-6, 10), Zlost=1., bend=6, r=(-.42, -.36, 1.30), rd=(0, -.7, -.7), rp=(1, 0, 0), pest=(40, 84), l=(.36, .02, .78), Mrk=mrk(t, 44.0))
        R = V(s.dlan(".R"))
        pe.location = R + V((.012 * math.sin(t * 4), 0, -.40))
        sv.location = pe.location + V((0, 0, .17))
        sv.data.energy = 46 * (1 + .06 * math.sin(t * 9))
        v = cis(k(t, (43.3, 0.), (43.6, 1., "o")))
        z = .40
        g.poza(hip=(-.33, -.62 - .03 * v, z - .02), yaw=150, bend=22 - 6 * v, hlava=(18, -2 - 12 * v), Udiv=.8, L=(-.45, -.40, z + .22), R=(-.21, -.38, z + .20), Ld=(.6, .3, .3), Rd=(-.6, .3, .3), pest=(70, 70), ramena=6 + 6 * v,
               fL=(-.49, -.30, z - .06, 150, 0), fR=(-.27, -.24, z - .06, 150, 0), kolena=(.1, .6, 1.))
        PARA.extend(para_z_pusy(g, t, 1.5, .1))
        PARA.extend(para_z_pusy(s, t, 2.3, 1.0, 1.5))
        PAPRSKY.append(([(.40, 3.0, 2.0), (1.60, 3.0, 2.0), (1.1, -.6, .05), (-.6, -.6, .05)], .05, (.70, .86, .95)))

    def kam_(t):
        u = cis(k(t, (42.6, 0.), (45.2, 1.)))
        return (-.62 + .22 * u, -2.75 + .85 * u, 1.06 + .04 * u), (.62 + .26 * u, 3.0, 1.34 + .08 * u), 46 - 5 * u
    return pozy, kam_, (1.0, 3.0, 1.4)


# ============================================================================ Lötschental: masky
def ulicka():
    """Noční ulička ztemnělých dřevěných domů ve sněhu (Wallis); vede podél osy +Y."""
    paleta(), obloha("#4A6170", .62)
    rn = random.Random(21)
    o = Obj("zem")
    X, Y = [-9, -5, -3.2, -2.2, -1.5, -.8, 0, .8, 1.5, 2.2, 3.2, 5, 9], [-14 + 1.15 * i for i in range(46)]
    R = [[o.bm.verts.new((x + rn.uniform(-.15, .15), y + rn.uniform(-.2, .2), .30 * max(0, abs(x) - 1.5) ** 1.2 * (abs(x) < 4) + .5 * (abs(x) >= 4) + rn.uniform(-.03, .035))) for x in X] for y in Y]
    o.mats[:] = [M["snih"], M["snih2"]]
    for A, B in zip(R, R[1:]):
        for i in range(len(A) - 1):
            for tr in ((A[i], A[i + 1], B[i + 1]), (A[i], B[i + 1], B[i])):
                o.bm.faces.new(tr).material_index = rn.random() < .4
    o.done()
    for i, (y, W, h) in enumerate(((-4.5, 6.4, 2.5), (3.6, 6.2, 2.7), (11.4, 6.6, 2.4), (19.5, 6.4, 2.6))):
        chalupa(-3.05 - .25 * (i % 2), y, 90 + (-4, 3, -2, 4)[i], W=W, D=6.5, seed=31 + i, snih=.24, drevo=False, sviti=(0, 0, i == 1, 0, 0, i == 2))
        chalupa(3.05 + .25 * (i % 2), y + 1.4, -90 + (3, -4, 3, -3)[i], W=W, D=6.5, seed=41 + i, snih=.24, drevo=False, okenice="okenice2", sviti=(i == 0, 0, 0, i == 2, 0, 0))
    hory(70, 200, 46, 14, .34)
    lampa("mesic", "SUN", (5, 14, 11), (0, 0, 0), 2.3, "#9DBCCB", angle=.03)


def maskari(n=3):
    return [Herec("Strasak", f"maska{i}") for i in range(n)]


def z13():
    """Ulička ve vánici: holčička stojí zády k nám, z mlhy se vynoří tři chlupaté postavy."""
    ulicka()
    lampa("zezadu", "AREA", (.6, 17, 5.5), (0, 0, 1), 1500, "#A6C2CE", size=2.0)
    lampa("dopln", "AREA", (-1.0, -6.4, 3.0), (0, 0, 1), 90, "#9FB4BD", size=1.4)
    g, S = Herec("Ty"), maskari()

    def pozy(t):
        v = cis(k(t, (33.55, 0.), (33.75, 1., "o")))
        g.stoj(-.46, -2.55 - .10 * v, 172, hlava=(6 * math.sin(t), -4 - 8 * v), bend=2 - 5 * v, ramena=4 + 8 * v, l=(.20, -.02, .50), r=(-.20, -.02, .50), pest=(60, 60))
        for i, (h, x, y0, f) in enumerate(zip(S, (.28, -.62, 1.22), (5.4, 7.0, 6.6), (0, .6, 1.2))):
            d = .95 * max(0, t - 32.2) + .12 * math.sin(t * 3.1 + f)
            sw = math.sin(t * 5.2 + f * 2)
            h.jdi(d, lambda q, x=x, y0=y0: (x + .10 * math.sin(q * 3 + f), y0 - q, 4 * math.sin(q * 3)), bend=16, roll=5 * sw, hlava=(10 * sw, 6), tilt=12 * sw, l=(.52, -.24, .92 + .06 * sw), r=(-.52, -.24, .92 - .06 * sw), ld=(.1, -.5, -.9), rd=(-.1, -.5, -.9), pest=(24, 24))

    def kam_(t):
        u = cis(k(t, (32.1, 0.), (34.4, 1.)))
        return (-.32 + .04 * u, -6.05 + .75 * u, .98 - .06 * u), (.16 - .10 * u, 4, 1.52 + .05 * u), 43
    return pozy, kam_, (0, 4, 1.2)


def z14():
    """Hon: děti běží na nás, za nimi rohaté chlupaté masky se zvednutými rukama; kamera couvá."""
    ulicka()
    lampa("zezadu", "AREA", (.8, 14, 5.0), (0, -4, 1), 1300, "#A6C2CE", size=1.6)
    pred = lampa("dopln", "AREA", (-.9, -9, 2.2), (0, -4, 1.35), 330, "#E3C592", size=.6)
    g, b_, c_, S = Herec("Ty"), Herec("Syn"), Herec("Ty", (), {"vlasy": "#7A6239", "vlasy_sv": "#947A4B", "satek": "#4F5F58", "satek_trasne": "#647267", "svetr_ty": "#5B4A3A", "sukne": "#4A4F4A"}), maskari()
    v0, t0 = 1.95, 34.0

    def pozy(t):
        s = v0 * (t - t0)
        for h, x, y0, f, vyr in ((g, -.10, 3.0, 0., dict(Udiv=.9, OboNahoru=.4)), (b_, .56, 3.55, .35, dict(Udiv=.5, Usmev=.0, Zlost=.0)), (c_, -.74, 3.75, .2, dict(Udiv=1.))):
            q = s + f
            oh = cis(k(t, (35.2 + f, 0.), (35.45 + f, 1.), (36.0 + f, 1.), (36.25 + f, 0.))) if h is not b_ else 0.
            ml, mr = (math.sin(2 * math.pi * (q / .92 + f0 - .06)) for f0 in (0., .5))
            h.jdi(q, lambda d, x=x, y0=y0, f=f: (x + .05 * math.sin(d * 2 + f), y0 - (d - f), 0), delka=.92, zdvih=.17, houp=.040, bend=21, l=(.150, -.13 + .17 * ml, .66 - .10 * ml), r=(-.150, -.13 + .17 * mr, .66 - .10 * mr), ld=(-.25, -.8, .5), rd=(.25, -.8, .5), lp=(-1, 0, 0), rp=(1, 0, 0), hlava=(58 * oh * (1 if x < 0 else -1), -8), Mrk=mrk(t, 35.0 + f, 36.6 + f), pest=(70, 70), **vyr)
        for i, (h, x, y0) in enumerate(zip(S, (.14, -.98, 1.10), (4.9, 5.6, 5.5))):
            q = (v0 + .27) * (t - t0)
            m_ = math.sin(t * 6 + i * 2)
            z = .16 * (.5 + .5 * m_)
            h.jdi(q, lambda d, x=x, y0=y0, i=i: (x + .16 * math.sin(d * 1.7 + i * 2), y0 - d, 5 * math.sin(d * 1.7 + i)), delka=1.25, zdvih=.13, houp=.045, bend=18, roll=4 * m_, tilt=9 * m_, hlava=(8 * m_, 4),
                  l=(.44, -.52, 1.70 + z), r=(-.44, -.52, 1.86 - z), ld=(-.1, -.8, .6), rd=(.1, -.8, .6), lp=(-.2, -.6, -.8), rp=(.2, -.6, -.8), pest=(34, 34))
        for h, f in ((g, 0), (b_, .3), (c_, .6)):              # sníh od bot
            for j in range(3):
                a = ((t * 2.1 + f + j / 3) % 1)
                p = V(h.pos["foot.L" if j % 2 else "foot.R"])
                PARA.append((p.x + .06 * (j - 1), p.y + .25 + .5 * a, .05 + .16 * a, .05 + .11 * a, .55 * (1 - a)))
        pred.location.y = 3.0 - s - 3.6

    def kam_(t):
        s = v0 * (t - t0)
        u = cis(k(t, (34.2, 0.), (37.9, 1.)))
        return (.30 - .28 * u + .02 * math.sin(t * 7), 3.0 - s - 3.15 + .30 * u, .98 + .02 * math.sin(t * 9.3)), (.02, 3.0 - s + 1.5, 1.22 + .06 * u), 50
    return pozy, kam_, lambda t: (0, 3.0 - v0 * (t - t0), 1.)


def z15():
    """Zuby zvířat v dřevěné tlamě, zblízka."""
    ulicka()
    lampa("zezadu", "AREA", (1.6, 5, 3.6), (0, 0, 1.6), 420, "#A6C2CE", size=.8)
    sv = lampa("ohen", "AREA", (-.62, -1.35, 1.10), (0, -.25, 1.6), 20, "#FFB468", size=.22)
    lampa("dopln", "AREA", (1.2, -1.6, 2.0), (0, -.2, 1.6), 9, "#A9C0CA", size=.5)
    h, d2 = Herec("Strasak", "maska0"), Herec("Strasak", "maska1")

    def pozy(t):
        m_ = math.sin(t * 1.5)
        h.stoj(0, 0, -8, hlava=(6 * m_, 2 + 3 * math.sin(t * 1.1)), tilt=cis(k(t, (37.8, -4), (39.0, 9), (40.2, 12))), bend=9 + 1.5 * dech(t, .4))
        d2.stoj(1.25, 3.2, 12, bend=14, tilt=-8 * m_, roll=3 * m_)
        sv.data.energy = 20 * (1 + .14 * math.sin(t * 11) + .08 * math.sin(t * 27))

    def kam_(t):
        u = cis(k(t, (37.8, 0.), (38.35, .10), (39.25, .92, "s"), (40.2, 1.)))
        return (.16 - .10 * u, -1.42 + .40 * u, 1.70 - .16 * u), (.0, -.22, 1.66 - .13 * u), 42 - 5 * u
    return pozy, kam_, (0, -.3, 1.6)


def z16():
    """Maska dolů: pod ní obyčejný usměvavý chlap. Děti se smějí, holčička pozoruje."""
    ulicka()
    lampa("zezadu", "AREA", (1.4, 6, 4.0), (0, 0, 1.4), 520, "#A6C2CE", size=1.0)
    lampa("okno", "AREA", (-1.7, -1.6, 2.1), (0, 0, 1.4), 78, "#FFC27A", size=.7)
    lampa("dopln", "AREA", (1.6, -2.4, 2.2), (0, 0, 1.3), 34, "#C9C4B0", size=.9)
    h, a1, a2 = maskari()
    b_, g = Herec("Syn"), Herec("Ty")
    mk = next(o for o in h.kusy if o.name.endswith("maska0"))
    q_ = mk.copy()
    sc.collection.objects.link(q_)
    q_.parent = None
    for m in list(q_.modifiers):
        if m.type == "ARMATURE":
            q_.modifiers.remove(m)
    mk.hide_render = True

    def pozy(t):
        u = cis(k(t, (40.95, 0.), (41.45, 1., "s")))           # nadzvedne
        v = cis(k(t, (41.45, 0.), (42.05, 1., "s")))           # sundá k pasu
        T = V((0, -.13 * u - .27 * v, .10 * u + .06 * math.sin(math.pi * v) - .62 * v))
        ry = -16 * u - 14 * v
        pm = V((0, -.18, 1.56))                                # střed masky v klidové poloze
        c_ = lambda p: pm + Rx(ry) @ (V(p) - pm) + T           # maska v prostoru hlavy
        zv_ = cis(k(t, (40.12, 0.), (40.75, 1.)))
        kwa = dict(hlava=(3 * math.sin(t * 1.3), 6 * (1 - v) - 5 * v), bend=6 - 3 * v, Usmev=v, Privrene=.0, Mrk=mrk(t, 42.4))
        h.stoj(0, 0, 0, **kwa)
        Gh, P0 = h.G["head"], h.bod("head", (0, 0, 0))
        w = lambda p: V(P0) + Gh @ c_(p)
        A = {s_: (V((sg * .40, -.10, .95)).lerp(V(w((sg * .235, -.20, 1.52))), zv_)) for s_, sg in (("L", 1), ("R", -1))}
        h.stoj(0, 0, 0, L=tuple(A["L"]), R=tuple(A["R"]), Ld=tuple(Gh @ V((-.35, -.55, .55))) if zv_ > .3 else (0, -.3, -1), Rd=tuple(Gh @ V((.35, -.55, .55))) if zv_ > .3 else (0, -.3, -1), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(26, 26), **kwa)
        q_.matrix_world = Matrix.Translation(V(P0)) @ Gh.to_4x4() @ Matrix.Translation(pm + T) @ Rx(ry).to_4x4() @ Matrix.Translation(-pm)
        for i, (o, x, y) in enumerate(((a1, -1.15, 2.4), (a2, 1.30, 2.9))):
            m_ = math.sin(t * 2.2 + i * 2)
            o.stoj(x, y, kam_yaw(x, y, 0, -2), bend=8, tilt=7 * m_, roll=3 * m_, l=(.40, -.22, .92), r=(-.40, -.22, .92))
        sm = abs(math.sin(t * 9))
        b_.stoj(.54, -.66, kam_yaw(.54, -.66, .1, -.05) * .42, hlava=(-14, -16), Usmev=cis(k(t, (41.4, 0.), (41.8, 1.))), Udiv=1 - cis(k(t, (41.3, 0.), (41.6, 1.))), bend=-3 + 2 * sm * (t > 41.7), Mrk=mrk(t, 41.0))
        g.stoj(-.52, -.74, kam_yaw(-.52, -.74, 0, -.1) * .42, hlava=(16, -18), Udiv=.6 * (1 - v), Usmev=.55 * cis(k(t, (41.7, 0.), (42.2, 1.))), OboNahoru=.4, ramena=6, bend=2, **ruka_ty(t, g))
        if v > .9:
            PARA.extend([(*p[:4], p[4] * .5, 1) for p in para_z_pusy(h, t, 1.5, .3, 1.4)])

    def kam_(t):
        u = cis(k(t, (40.0, 0.), (42.8, 1.)))
        return (-.08 + .08 * u, -3.55 + .30 * u, 1.30 + .04 * u), (.02, 0, 1.27 + .04 * u), 45
    return pozy, kam_, (0, 0, 1.4)


# ============================================================================ děti jako vy
def odlitek(jm, casti):
    """Z postavených postav udělá jeden nehybný model (pro zástupy)."""
    dg = bpy.context.evaluated_depsgraph_get()
    L = []
    for o in casti:
        if not o.hide_render:
            q = bpy.data.objects.new(jm, bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg))
            q.matrix_world = o.matrix_world.copy()
            sc.collection.objects.link(q)
            L.append(q)
    with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L):
        bpy.ops.object.join()
    return L[0]


DETI = [("Ty", {"vlasy": "#6B5334", "vlasy_sv": "#836843", "satek": "#4F5B52", "satek_trasne": "#647065", "svetr_ty": "#5A4B3C", "sukne": "#4A4D49"}), ("Syn", {"svetr_syn": "#5C5444", "vlasy": "#4C3A28", "vlasy_sv": "#5E4A34"}),
        ("Ty", {"vlasy": "#2E241C", "vlasy_sv": "#3E3126", "satek": "#6A5F48", "satek_trasne": "#7C7159", "svetr_ty": "#4B5750", "sukne": "#5B4B3E"}), ("Syn", {"svetr_syn": "#48525A", "vlasy": "#8A6F45", "vlasy_sv": "#A08655", "kalhoty": "#3F3A34"}),
        ("Ty", {"vlasy": "#8A7046", "vlasy_sv": "#A2875A", "satek": "#57534A", "satek_trasne": "#6C685C", "svetr_ty": "#665541", "sukne": "#3F4640"}), ("Syn", {"svetr_syn": "#6A5A46", "vlasy": "#37291E", "vlasy_sv": "#4A382A", "kalhoty": "#4B4235"})]


def zastup():
    """Šest různých dětí jako nehybné modely; vrací jejich sítě."""
    H = []
    for i, (jm, b) in enumerate(DETI):
        h = Herec(jm, (), b)
        h.stoj(0, 0, 0, Smutek=.9, OboNahoru=.35, hlava=((-6, 5, 9, -4, 0, 7)[i], (4, 8, -2, 3, 10, 0)[i]), bend=3 + i % 3, tilt=(4, -5, 0, 6, -3, 2)[i], Mrk=(0, 0, .3, 0, 0, .35)[i], pest=(40, 40))
        H.append(h)
    bpy.context.view_layer.update()
    S = []
    for i, h in enumerate(H):
        q = odlitek(f"dite{i}", (h.body, h.face, *h.kusy))
        S.append(q.data)
        bpy.data.objects.remove(q)
        for o in (h.body, h.face, *h.kusy):
            o.hide_render = True
    return S


def z18():
    """Zasněžené kopce plné dětí až k obzoru; kamera sjede dolů k jejímu obličeji."""
    paleta(), obloha("#65757A", 1.0)
    rn = random.Random(5)
    H = lambda x, y: 1.55 * math.sin(max(0, y - 2) * .105 - .25) * min(1, max(0, y - 1) / 9) + .55 * math.sin(x * .17 + y * .05) * min(1, max(0, y - 1) / 8) + .055 * max(0, y - 14) + .0007 * max(0, y - 20) ** 2
    o = Obj("kopce")
    X, Y = [-70 + 4 * i for i in range(36)], [-14, -9, -5, -2, 0, 2, 4, 6, 8, 10.5, 13, 16, 19, 22, 26, 30, 35, 41, 48, 56, 66, 80, 100]
    R = [[o.bm.verts.new((x + rn.uniform(-.8, .8), y, H(x, y) + rn.uniform(-.05, .05))) for x in X] for y in Y]
    o.mats[:] = [M["snih"], M["snih2"]]
    for A, B in zip(R, R[1:]):
        for i in range(len(A) - 1):
            for tr in ((A[i], A[i + 1], B[i + 1]), (A[i], B[i + 1], B[i])):
                o.bm.faces.new(tr).material_index = rn.random() < .4
    o.done()
    hory(110, 300, 60, 17, .36), hory(180, 400, 96, 18, .34)
    g = Herec("Ty")
    S = zastup()
    y, n = 1.05, 0
    while y < 74:
        sirka = 1.9 + y * .46
        kr = .60 + y * .018
        x = -sirka + rn.uniform(0, kr)
        while x < sirka:
            xx, yy = x + rn.uniform(-.13, .13), y + rn.uniform(-.17, .17)
            if not (yy < 2.2 and abs(xx) < .30):
                q = bpy.data.objects.new("dite", S[rn.randrange(6)])
                q.matrix_world = Matrix.Translation((xx, yy, H(xx, yy) - .02)) @ Rz(rn.uniform(-9, 9)).to_4x4() @ Matrix.Scale(rn.uniform(.86, 1.08), 4)
                sc.collection.objects.link(q)
                n += 1
            x += kr
        y += .66 + y * .026
    print("DETI", n)
    lampa("slunce", "SUN", (-6, 5, 7), (0, 0, 0), 1.7, "#C4CFCB", angle=.12)
    lampa("dopln", "AREA", (1.2, -3.2, 2.4), (0, 0, .95), 70, "#D8C6A6", size=.9)

    def pozy(t):
        g.stoj(0, 0, 0, Smutek=.95, OboNahoru=.35, hlava=(0, cis(k(t, (45.1, -8), (47.2, -6), (48.1, 0)))), bend=2 + .6 * dech(t), Mrk=mrk(t, 46.2, 47.35), **ruka_ty(t, g))
        PARA.extend(para_z_pusy(g, t, 2.1, .4, .8) if t < 47.3 else [])

    def kam_(t):
        u = cis(k(t, (45.0, 0.), (45.9, .10), (47.75, .97, "s"), (48.3, 1.)))
        z = 4.6 * (1 - u) ** 1.35 + 1.005 * u
        return (.55 * (1 - u), -5.6 * (1 - u) - .98 * u, z), (0, 7.5 * (1 - u) ** 2, .35 * (1 - u) + .985 * u), 50 - 12 * u
    return pozy, kam_, lambda t: (0, 4 * (1 - cis(k(t, (45, 0.), (47.7, 1.)))), 1.)


# ============================================================================ kuchyň po letech
def napis_3d(jm, tx, vel, m, x, y, z, rz=0):
    cu = bpy.data.curves.new(jm, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = tx, vel, "CENTER", "CENTER", .001
    cu.materials.append(m)
    o = bpy.data.objects.new(jm, cu)
    sc.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((x, y, z)) @ (Rz(rz) @ Rx(90)).to_4x4()
    return o


def z19():
    """Z obličeje dítěte se stane obličej ženy: kuchyň o třicet let později, rudá šála schovaná v plechové krabici."""
    paleta(), obloha("#6E7C80", .85)
    ma("stena_h", "#7E7A64"), ma("obklad", "#5F7168", "sindel", .16, .22, barva=.08), ma("lino", "#6B5A47", "dlazba", .30, .30, barva=.16), ma("ubrus", "#8E8B78"), ma("smalt", "#B3AE9C"), ma("zeleny_n", "#5C6E5E"), ma("orech", "#5B3A25")
    Obj("podlaha").box((0, .6, -.05), (5, 5, .1), M["lino"]).done()
    o = Obj("steny")
    o.box((0, 2.6, 1.95), (5, .12, 1.7), M["stena_h"]), o.box((0, 2.59, .55), (5, .14, 1.12), M["obklad"]), o.box((0, 2.52, 1.13), (5, .05, .06), M["bila"])
    for sg in (-1, 1):
        o.box((sg * 2.1, .6, 1.4), (.12, 4.2, 2.8), M["stena_h"])
    o.box((0, .6, 2.82), (5, 4.4, .08), M["omitka"])
    okno(o, (-.98, 2.54, 1.78), 0, (.78, .92), False, None)
    o.box((-.98, 2.485, 1.78), (.72, .01, .86), ma("okno_modre", "#6E8C98", em=.55))
    for sg in (-1, 1):                                         # záclony
        for i in range(4):
            o.box((-.98 + sg * (.46 - .055 * i), 2.42 - .02 * (i % 2), 1.76), (.06, .03, 1.16 - .03 * i), M["bila"], rz=20 * (-1) ** i)
    o.cyl((-1.55, 2.42, 2.36), (-.40, 2.42, 2.36), .016, .016, M["mosaz"], 6)
    o.box((1.14, 2.56, 1.02), (.98, .16, 2.08), M["bila"]), o.box((1.14, 2.50, 1.0), (.80, .10, 1.98), M["zeleny_n"])      # dveře
    o.done()
    kr = Obj("kredenc")                                        # kredenc s rádiem
    kr.box((-.98, 2.22, .42), (1.35, .50, .84), M["zeleny_n"]), kr.box((-.98, 2.22, .86), (1.42, .56, .05), M["smalt"])
    for i in (-1, 0, 1):
        kr.box((-.98 + i * .44, 1.965, .42), (.38, .02, .66), M["smalt"]), kr.ball((-.98 + i * .44 + .13, 1.945, .46), (.02, .02, .02), M["mosaz"], 1)
    kr.box((-.72, 2.22, 1.06), (.58, .24, .34), M["orech"]), kr.box((-.80, 2.095, 1.08), (.30, .02, .24), M["mosaz"]), kr.box((-.55, 2.095, 1.12), (.15, .02, .12), ma("stupnice", "#E5B565", em=1.1))
    for i in range(6):
        kr.box((-.80, 2.08, .99 + .035 * i), (.29, .012, .010), M["orech"])
    kr.cyl((-.59, 2.10, 1.00), (-.59, 2.07, 1.00), .022, .022, M["bila"], 8), kr.cyl((-.51, 2.10, 1.00), (-.51, 2.07, 1.00), .022, .022, M["bila"], 8)
    rot(kr, [(0, 0), (.09, 0), (.115, .07), (.10, .15), (.055, .19), (.05, .21), (0, .22)], M["smalt"], 12, (-1.38, 2.18, .885))
    kr.done()
    ka = Obj("kalendar").box((.36, 2.515, 1.72), (.30, .012, .40), M["papir"]).box((.36, 2.505, 1.86), (.30, .012, .12), M["latka"]).done()
    napis_3d("rok", "1961", .115, M["cerna"], .36, 2.497, 1.70)
    ho = Obj("hodiny")
    ho.cyl((.36, 2.54, 2.24), (.36, 2.48, 2.24), .15, .15, M["smalt"], 16), ho.box((.36, 2.47, 2.28), (.012, .01, .09), M["cerna"]), ho.box((.39, 2.47, 2.24), (.07, .01, .014), M["cerna"])
    ho.done()
    stul(0, .02, 0, (1.35, .72, .74))
    u = Obj("ubrus")
    u.box((0, .02, .748), (1.40, .77, .014), M["ubrus"])
    for i in range(7):
        u.box((-.60 + .20 * i, .02, .756), (.012, .77, .002), M["zeleny_n"])
    for i in range(4):
        u.box((0, -.28 + .20 * i, .756), (1.40, .012, .002), M["zeleny_n"])
    u.box((0, -.365, .68), (1.40, .012, .13), M["ubrus"])
    u.done()
    ma("krabice", "#6A7A74"), ma("krabice2", "#A58B4F")
    b = Obj("krabice")                                         # plechová krabice
    for dx, dy, sx, sy in ((0, -.105, .34, .008), (0, .105, .34, .008), (-.17, 0, .008, .21), (.17, 0, .008, .21)):
        b.box((dx, dy, .05), (sx, sy, .10), M["krabice"])
    b.box((0, 0, .004), (.34, .21, .008), M["krabice"]), b.box((0, -.110, .05), (.20, .004, .055), M["krabice2"])
    b = b.done()
    b.location = (0, -.12, .757)
    vi = Obj("viko")
    vi.box((0, -.11, .012), (.35, .225, .010), M["krabice"]), vi.box((0, -.221, .002), (.35, .006, .030), M["krabice"]), vi.box((0, -.11, .019), (.20, .12, .004), M["krabice2"])
    vi = vi.done()
    s = Obj("sala_v")                                          # složená červená šála
    for i in range(3):
        s.box((.006 * i, .004 * i, .018 + .026 * i), (.27 - .02 * i, .155, .024), bpy.data.materials.get("satek") or ma("sala", "#A5352A"), rz=(-3, 4, -2)[i])
    sm_ = bpy.data.materials.get("satek") or M["sala"]
    s.box((.055, -.098, .086), (.085, .10, .014), sm_, rx=-8), s.box((.057, -.153, .045), (.085, .012, .088), sm_, rx=6)      # konec přes hranu, s třásněmi
    for i in range(5):
        s.box((.023 + .017 * i, -.160, -.004 + .004 * (i % 2)), (.010, .008, .030), sm_)
    s = s.done(.004)
    s.location = (0, -.12, .757)
    zv, sv = zaves_lampa((0, .10, 1.86), 2.78, 95)
    lampa("dopln", "AREA", (-.6, -2.2, 1.9), (0, .7, 1.1), 44, "#D9C6A4", size=.9)
    lampa("okno", "AREA", (-.9, 2.3, 1.9), (0, .4, 1.0), 22, "#A3BECB", size=.6), lampa("tvar", "AREA", (.45, -1.5, 1.0), (0, .5, 1.12), 13, "#EBCFA6", size=.6)
    zidle(0, .78, 180)
    w, d_ = Herec("Dospela"), Herec("Ty", (), {"vlasy": "#4A3526", "vlasy_sv": "#5E4634", "satek": "#8E8B78", "satek_trasne": "#8E8B78", "svetr_ty": "#7C8069", "sukne": "#6C5A48", "zastera": "#8B8468"})
    bez(w.body, "satek", "satek_trasne"), bez(d_.body, "satek", "satek_trasne")

    def pozy(t):
        z_ = cis(k(t, (50.10, 0.), (50.62, 1., "s")))          # zavře víko na „tell no one“
        o_ = cis(k(t, (49.62, 0.), (49.85, 1.), (50.5, 1.), (50.8, 0.)))          # ohlédne se po dítěti
        vik = 112 * (1 - z_)
        vi.matrix_world = Matrix.Translation((0, -.12 + .110, .757 + .102)) @ Rx(-vik).to_4x4()
        P = vi.matrix_world @ V((.12, -.215, .02))
        w.sed(0, .60, 0, .47, .34, hlava=(cis(k(t, (48.1, 0), (49.0, 0), (49.5, -3))) - 20 * o_, cis(k(t, (48.1, 0), (48.7, 0), (49.4, 14), (49.7, 6), (50.6, 6), (51.0, 2)))), bend=6 + dech(t, .25) + 3 * z_, Smutek=.85 - .5 * o_, OboNahoru=.3, Usmev=.35 * cis(k(t, (50.4, 0.), (50.7, 1.), (51.2, .0))), PohledP=.0, PohledL=.8 * o_, Mrk=mrk(t, 48.95, 50.62),
              L=tuple(P + V((0, .02, .015))), Ld=(-.25, -.95, -.10 - .3 * z_), Lp=(0, -.3, -1), r=(-.215, -.60, .800), rd=(.45, -.85, 0), rp=(0, 0, -1), pest=(12, 18))
        a = max(0, t - 49.35)
        d_.jdi(min(.60, .80 * a), lambda q: (1.02 - .62 * q, 1.95 - q, -32), hlava=(-14, -4), Usmev=.8, Mrk=mrk(t, 50.2))
        sv.data.energy = 95

    def kam_(t):
        u = cis(k(t, (48.1, 0.), (48.62, .02), (49.75, .93, "s"), (51.5, 1.)))
        o = w.vys
        return (.06 * u, -.66 * (1 - u) - 2.36 * u, 1.225 * (1 - u) + 1.84 * u), (.10 * u, .45, 1.20 * (1 - u) + 1.06 * u), 38 + 9 * u
    return pozy, kam_, lambda t: (0, .4, 1.1)


# ============================================================================ 2013
def auto(x, y, rz, barva="#6F3A32"):
    """Malý hatchback."""
    d = Dum(x, y, rz)
    K, S, C = ma("auto" + barva, barva), ma("autosklo", "#33444A"), ma("guma", "#1B1A19")
    o = d.d("auto")
    P = [(-1.95, .42), (-1.98, .72), (-1.80, .88), (-1.02, .98), (-.42, 1.42), (.85, 1.46), (1.62, 1.02), (1.92, .96), (1.98, .48), (1.80, .30), (-1.80, .30)]
    for sg in (-1, 1):
        o.poly([(sg * .80, y_, z_) for y_, z_ in (P if sg > 0 else P[::-1])], K)
    for a, b in zip(P, P[1:] + P[:1]):
        o.poly([(-.80, a[0], a[1]), (.80, a[0], a[1]), (.80, b[0], b[1]), (-.80, b[0], b[1])], K)
    o.poly([(-.70, -.98, 1.02), (.70, -.98, 1.02), (.64, -.47, 1.40), (-.64, -.47, 1.40)], S), o.poly([(-.66, .92, 1.44), (.66, .92, 1.44), (.70, 1.56, 1.07), (-.70, 1.56, 1.07)], S)
    for sg in (-1, 1):
        o.poly([(sg * .81, -.86, 1.02), (sg * .81, -.40, 1.37), (sg * .81, .20, 1.40), (sg * .81, .20, 1.02)], S), o.poly([(sg * .81, .28, 1.02), (sg * .81, .28, 1.40), (sg * .81, .82, 1.40), (sg * .81, 1.38, 1.06)], S)
        for y_ in (-1.22, 1.22):
            o.cyl((sg * .70, y_, .32), (sg * .84, y_, .32), .32, .32, C, 14), o.cyl((sg * .84, y_, .32), (sg * .855, y_, .32), .19, .17, M["plech"], 10)
        o.box((sg * .56, -1.99, .70), (.30, .05, .13), ma("svetlomet", "#D8D2BC")), o.box((sg * .62, 1.97, .80), (.24, .05, .16), M["latka"]), o.box((sg * .92, -.72, 1.05), (.16, .10, .12), K)
    o.box((0, -2.0, .46), (1.5, .06, .10), C), o.box((0, -2.02, .56), (.46, .03, .10), M["bila"])
    d.hotovo()


def z20():
    """Totéž místo jako na začátku, ale rok 2013: auto, lampa, satelit – a na místě bedny stará žena s rudou šálou."""
    naves(True, False), obloha("#8E9A98", 1.15)
    lampa("slunce", "SUN", (-6, -5, 8), (0, 0, 0), 2.0, "#F0E2C4", angle=.10)
    lampa("tvar", "AREA", (-.55, -2.3, 1.55), (0, 0, 1.50), 62, "#F2E0C2", size=.9)      # skloněná tvář nesmí zůstat ve stínu vlasů
    auto(2.7, 3.6, 62), auto(-3.9, 6.6, -28, "#4F6167")
    o = Obj("lampa")                                           # pouliční lampa stojí tam, kde visela lucerna
    o.cyl((-1.22, 1.6, 0), (-1.22, 1.6, 4.3), .065, .045, M["zelezo"], 8), o.cyl((-1.22, 1.6, 4.28), (-.55, 1.45, 4.50), .035, .03, M["zelezo"], 6), o.box((-.40, 1.42, 4.50), (.46, .17, .09), M["plech"], rz=-12), o.cyl((-1.22, 1.6, 0), (-1.22, 1.6, .5), .10, .09, M["zelezo"], 8)
    o.done()
    z = Obj("znacka")                                          # parkoviště, koš, satelit, květináče
    z.cyl((1.95, 5.6, 0), (1.95, 5.6, 2.35), .03, .03, M["plech"], 6), z.box((1.95, 5.56, 2.15), (.46, .03, .46), ma("modra_z", "#31527A"))
    z.cyl((-2.35, 2.5, 0), (-2.35, 2.5, .78), .19, .22, ma("kos", "#51604F"), 10), z.cyl((-2.35, 2.5, .78), (-2.35, 2.5, .84), .235, .20, M["zelezo"], 10)
    for q, r_ in (((-5.35, 4.25, 4.15), 25), ((5.55, 5.15, 4.2), -30)):
        z.cyl(q, tuple(V(q) + Rz(r_) @ V((0, -.10, .03))), .34, .40, M["smalt"] if "smalt" in M else ma("smalt", "#B3AE9C"), 14), z.cyl(tuple(V(q) + Rz(r_) @ V((0, -.10, .02))), tuple(V(q) + Rz(r_) @ V((0, -.44, .10))), .012, .010, M["zelezo"], 5)
    z.done()
    napis_3d("P", "P", .40, M["bila"], 1.95, 5.535, 2.14)
    rn = random.Random(2)
    kv = Obj("kvety")
    for i in range(3):
        x = -5.9 + 1.4 * i
        kv.box((x, 3.92 + .30 * i, 2.62), (1.1, .22, .18), M["tram"])
        for j in range(16):
            kv.ball((x + rn.uniform(-.5, .5), 3.86 + .30 * i + rn.uniform(-.1, .1), 2.78 + rn.uniform(-.03, .09)), (.055, .055, .05), ma("muskat", "#A5483B") if j % 3 else ma("listi", "#4F6B3F"), 1)
    kv.done()
    b = Herec("Babka")

    def pozy(t):
        b.stoj(0, 0, 3, hlava=(cis(k(t, (51.4, -20), (52.3, -16), (53.0, 0))), cis(k(t, (51.4, 14), (52.3, 12), (53.0, 0)))), bend=9 + .6 * dech(t), Smutek=.55, OboNahoru=.3, Mrk=mrk(t, 52.7), l=(.06, -.24, .86), r=(-.05, -.25, .84), ld=(-.8, -.4, .1), rd=(.8, -.4, .1), pest=(44, 44))

    def kam_(t):
        u = cis(k(t, (51.35, 0.), (53.6, 1., "o")))
        return (.10 - .05 * u, -7.2 + 2.6 * u, 1.50 + .02 * u), (.02, 0, 1.84 - .34 * u), 50 - 3 * u
    return pozy, kam_, (0, 0, 1.2)


SAL = [("Stary", {"vlasy": "#A79F90", "knir": "#A79F90"}), ("Dospela", {"vlasy": "#5E5348", "svetr_dospela": "#4E5A60", "sukne": "#4A4A48", "zastera": "#4E5A60"}), ("Tata", {"vlasy": "#6E675C", "vousy": "#6E675C", "oboci": "#5E584E", "svetr_tata": "#54503F"}), ("Babka", {"vlasy": "#857C6E", "satek": "#6A6A5C", "satek_trasne": "#7C7B6C", "svetr_babka": "#5B4A4A", "sukne": "#454545"}),
       ("Uradnik", {"vlasy": "#50483F", "knir": "#50483F", "oboci": "#463F37", "svetr_uradnik": "#4A5058"}), ("Selka", {"vlasy": "#74695B", "svetr_selka": "#6B5140", "sukne": "#4B4B48", "zastera": "#6B5140"})]


def sal():
    """Sál v Bernu 2013: dřevěné obložení, vysoká okna, pódium s řečništěm, švýcarská vlajka."""
    paleta(), obloha("#9AA5A5", .95)
    ma("oblozeni", "#7A5C3E", "svisle", .42, barva=.07), ma("koberec", "#5A3A34"), ma("strop", "#A79F8B"), ma("sloup", "#998F78"), ma("cervena", "#A8322A"), ma("plast", "#2C2D2F"), ma("zidle_s", "#5F4A36")
    Obj("podlaha").box((0, 2, -.05), (11, 16, .1), M["koberec"]).done()


def zidle_s(o, x, y):
    o.box((x, y, .45), (.46, .44, .05), M["zidle_s"]), o.box((x, y + .22, .74), (.44, .04, .44), M["zidle_s"])
    for sx in (-1, 1):
        o.box((x + sx * .20, y + .21, .48), (.035, .035, .96), M["plast"]), o.box((x + sx * .20, y - .19, .22), (.035, .035, .44), M["plast"])


def z21():
    """Zády k nám řady starých lidí, vpředu řečniště s mikrofony; postava za ním skloní hlavu."""
    sal()
    o = Obj("steny")
    Y = 7.2
    o.box((0, Y, 1.35), (9, .16, 2.7), M["oblozeni"]), o.box((0, Y, 3.9), (9, .16, 2.4), M["strop"]), o.box((0, Y - .10, 2.74), (9, .10, .12), M["tram"])
    for sg in (-1, 1):
        o.box((sg * 3.6, 2.5, 2.6), (.2, 11, 5.2), M["strop"]), o.box((sg * 3.5, 2.5, .6), (.12, 11, 1.2), M["oblozeni"])
        for i in range(4):
            y = 5.9 - 2.4 * i
            o.box((sg * 3.48, y, 2.75), (.05, 1.15, 2.7), ma("okno_den", "#C9D2CC", em=1.15))
            for dz in (-.45, .45, 1.32, -1.32):
                o.box((sg * 3.43, y, 2.75 + dz), (.05, 1.2, .05), M["bila"])
            for dy in (-.58, 0, .58):
                o.box((sg * 3.43, y + dy, 2.75), (.05, .055, 2.7), M["bila"])
    o.box((0, 2.5, 5.05), (7.4, 11, .12), M["strop"])
    for i in range(5):
        o.box((0, 6.4 - 2.2 * i, 4.90), (7.2, .22, .22), M["sloup"])
    o.box((0, 6.2, .16), (5.6, 2.0, .32), M["oblozeni"])
    o.box((0, 5.55, .92), (.78, .46, 1.24), M["tram"]), o.box((0, 5.50, 1.56), (.92, .60, .07), M["tram"], rx=12), o.box((0, 5.31, .95), (.40, .02, .40), M["cervena"]), o.box((0, 5.295, .95), (.09, .02, .27), M["bila"]), o.box((0, 5.295, .95), (.27, .02, .09), M["bila"])
    for x in (-.12, .10):
        o.cyl((x * 2.2, 5.50, 1.58), (x * 1.9, 5.44, 1.74), .007, .007, M["plast"], 5), o.ball((x * 1.9, 5.45, 1.752), (.020, .020, .030), M["plast"], 1)
    for x in (-3.0, -1.75, 1.75, 3.0):                         # pilastry a vysoká okna nad obložením
        o.box((x, Y - .12, 3.75), (.30, .12, 2.1), M["sloup"]), o.box((x, Y - .14, 4.72), (.42, .16, .12), M["sloup"]), o.box((x, Y - .14, 2.84), (.40, .16, .10), M["sloup"])
    o.box((0, Y - .12, 4.62), (9, .10, .10), M["sloup"])
    for x in (-2.38, 2.38):
        o.box((x, Y - .09, 3.72), (.62, .03, 1.45), M["okno_den"])
        for dz in (-.36, .0, .36):
            o.box((x, Y - .11, 3.72 + dz), (.66, .03, .035), M["bila"])
        o.box((x, Y - .11, 3.72), (.035, .03, 1.5), M["bila"])
    o.cyl((1.55, 6.55, .3), (1.55, 6.55, 3.0), .025, .02, M["mosaz"], 8), o.ball((1.55, 6.55, 3.03), (.05, .05, .05), M["mosaz"], 1)
    for i in range(5):                                         # vlajka v záhybech
        o.box((1.42 - .13 * i, 6.52 - .05 * (i % 2), 2.32 - .03 * i), (.15, .03, 1.15), M["cervena"], rz=24 * (-1) ** i)
    o.box((1.16, 6.44, 2.32), (.13, .02, .46), M["bila"]), o.box((1.16, 6.435, 2.32), (.42, .02, .14), M["bila"])
    o.done()
    kridla = Obj("lustr")
    for i in range(8):
        w = 2 * math.pi * i / 8
        kridla.cyl((0, 3.4, 4.0), (.55 * math.cos(w), 3.4 + .55 * math.sin(w), 3.86), .015, .012, M["mosaz"], 5), kridla.ball((.55 * math.cos(w), 3.4 + .55 * math.sin(w), 3.95), (.07, .07, .09), ma("zarovka", "#F1D9A0", em=2.4), 1)
    kridla.cyl((0, 3.4, 4.9), (0, 3.4, 3.95), .014, .014, M["mosaz"], 6), kridla.ball((0, 3.4, 3.94), (.10, .10, .10), M["mosaz"], 1)
    kridla.done()
    zi = Obj("zidle")
    L = []
    rn = random.Random(3)
    for j, y in enumerate((-.35, .80, 1.95, 3.10)):
        for i in range(-3, 4):
            x = i * .66 + (.33 if j % 2 else 0)
            if abs(x) < 2.3:
                zidle_s(zi, x, y - 0.0)
                L.append((x, y))
    zi.done()
    lampa("na_recnici", "SPOT", (-1.2, 3.2, 3.6), (0, 6.0, 1.7), 260, "#FFE7C2", spot_size=rad(26), shadow_soft_size=.08)
    b, m = Herec("Babka"), Herec("Selka", (), {"vlasy": "#3B2F27", "svetr_selka": "#2F3338", "sukne": "#2F3338", "zastera": "#2F3338"})
    Ha, S = [], []
    for jm, bv in SAL:
        h = Herec(jm, (), bv)
        h.sed(0, 0, 180, .47, .36, hlava=(0, 4), bend=5)
        Ha.append(h)
    bpy.context.view_layer.update()
    for i, h in enumerate(Ha):
        q = odlitek(f"stary{i}", (h.body, h.face, *h.kusy))
        S.append(q.data)
        bpy.data.objects.remove(q)
        for o in (h.body, h.face, *h.kusy):
            o.hide_render = True
    MI = (0, .80)
    for n, (x, y) in enumerate(L):
        if (abs(x - .33) < .05 and abs(y - .80) < .1):
            MI = (x, y)
            continue
        if y > 0 or abs(x) > .5:
            q = bpy.data.objects.new("stary", S[(n * 5 + 2) % 6])
            q.matrix_world = Matrix.Translation((x, y - .02, 0)) @ Rz(rn.uniform(-9, 9)).to_4x4() @ Matrix.Scale(rn.uniform(.94, 1.04), 4)
            sc.collection.objects.link(q)
    lampa("slunce", "SUN", (9, 1, 8), (0, 0, 0), 1.7, "#EFE3C8", angle=.05)
    lampa("lustr_s", "POINT", (0, 3.4, 3.7), (0, 0, 0), 150, "#FFDDA8", shadow_soft_size=.3)
    lampa("dopln", "AREA", (-1.5, -3.5, 3.4), (0, 3, 1), 105, "#F0CF9C", size=2)

    def pozy(t):
        b.sed(MI[0], MI[1] - .02, 180, .47, .36, hlava=(3 * math.sin(t * .8), cis(k(t, (53.5, 4), (55.4, 0)))), bend=6 + .6 * dech(t))
        u = cis(k(t, (54.05, 0.), (54.75, 1., "s")))           # na „apologised“ skloní hlavu
        m.stoj(0, 6.05, 0, z=.32, hlava=(0, 2 + 26 * u), bend=2 + 20 * u, Smutek=.7, l=(.24, -.42, 1.24), r=(-.24, -.42, 1.24), ld=(-.2, -1, -.1), rd=(.2, -1, -.1), lp=(0, 0, -1), rp=(0, 0, -1), Mrk=u * .9)

    def kam_(t):
        u = cis(k(t, (53.45, 0.), (56.6, 1.)))
        return (-.42 + .30 * u, -2.75 + .95 * u, 1.92 - .10 * u), (.10, 5.5, 1.62 + .02 * u), 45
    return pozy, kam_, (0, 3, 1.4)


def z22():
    """Její obličej mezi starými lidmi; stíny na stěně za nimi nejsou stíny starých lidí, ale dětí."""
    sal()
    Y = 3.35
    o = Obj("steny")
    o.box((0, Y, 2.4), (9, .16, 5.0), M["strop"]), o.box((0, Y - .08, .52), (9, .06, 1.04), M["oblozeni"]), o.box((0, Y - .10, 1.06), (9, .08, .07), M["tram"])
    o.done()
    zi = Obj("zidle")
    Ha = []
    mista = [(-1.42, .78, 0), (-.74, .84, 4), (.70, .82, 2), (1.40, .76, 5), (-1.08, 1.72, 1), (-.36, 1.78, 5), (.36, 1.74, 0), (1.06, 1.78, 3)]
    for x, y, i in mista + [(0, .62, 3)]:
        zidle_s(zi, x, y)
    zi.done()
    b = Herec("Babka")
    for x, y, i in mista:
        h = Herec(SAL[i][0], (), SAL[i][1])
        Ha.append((h, x, y))
    D = zastup()
    deti = []
    for n, (x, y, i) in enumerate(mista + [(0, .62, 0)]):      # děti viditelné jen jako stíny
        q = bpy.data.objects.new("stin", D[(n * 5 + 1) % 6 if n < 8 else 0])
        q.matrix_world = Matrix.Translation((x * 1.02, .95 if n < 4 or n == 8 else 1.9, .42 if n < 4 or n == 8 else .62)) @ Matrix.Scale(1.0, 4)
        sc.collection.objects.link(q)
        q.visible_camera = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False
        deti.append(q)
    lampa("jeviste", "SPOT", (.10, -2.7, .42), (0, 1.4, 1.55), 620, "#F6D9A6", spot_size=rad(96), shadow_soft_size=.03)
    lampa("dopln", "AREA", (-1.6, -2.4, 2.6), (0, .6, 1.2), 34, "#C9CFC8", size=1.0)
    lide = [q for h, *_ in [*Ha, (b,)] for q in (h.body, h.face, *h.kusy)]

    def pozy(t):
        for j, (h, x, y) in enumerate(Ha):
            h.sed(x, y, -4 * x, .47, .36, hlava=(3 * math.sin(t * .5 + j), 2 + 2 * math.sin(t * .4 + 2 * j)), bend=6 + .5 * dech(t, .2, j), Smutek=.5, Mrk=mrk(t, 56.9 + .4 * j, 59.2 - .2 * j))
        b.sed(0, .62, 0, .47, .36, hlava=(cis(k(t, (56.5, -7), (57.6, -3), (58.6, 0))), cis(k(t, (56.5, 7), (58.6, -1)))), bend=6 + .6 * dech(t, .2), Smutek=.75, OboNahoru=.35, Mrk=mrk(t, 57.35, 58.45), l=(.05, -.30, .66), r=(-.06, -.31, .66), ld=(-.8, -.5, 0), rd=(.8, -.5, 0), pest=(46, 46))
        # stíny: nejdřív obyčejné, na „still alive“ se světlo zachvěje a jsou to děti
        d = t > 58.02 or 57.60 < t <= 57.69 or 57.77 < t <= 57.86
        for q in lide:
            q.visible_shadow = not d
        for q in deti:
            q.hide_render = not d
        O["jeviste"].data.energy = 620 * (.55 if 57.58 < t < 58.1 and int(t * 12) % 2 else 1)

    def kam_(t):
        u = cis(k(t, (56.4, 0.), (60.1, 1.)))
        return (.26 - .20 * u, -2.62 + .66 * u, 1.46 - .02 * u), (.0, .62, 1.60 - .10 * u), 46 - 4 * u
    return pozy, kam_, (0, .6, 1.2)


# ============================================================================ běh
def stav(kam_, t):
    kamera(*kam_(t)), bpy.context.view_layer.update()
    return {"kam": [list(q) for q in kam.matrix_world.to_3x3()], "poz": list(kam.location), "fov": kam.data.angle_y}


if __name__ == "__main__":
    a_ = sys.argv[sys.argv.index("--") + 1:]
    out, zab = a_[0], a_[1]
    pozy, kam_, ohn = globals()["z" + zab]()
    od, do = ZAB[zab][:2]
    n = math.ceil((do - od) * KRESEB - 1e-6) + (KRESEB // 2 if ZAB[zab][2].get("presah") else 0)
    if os.environ.get("MALE"):                                 # rychlá zkouška pohybu
        SIR, VYS = SIR // 2, VYS // 2
    if a_[2:] == ["hloubka"]:                                  # jen dopočítat hloubku k už hotovým kresbám
        CAS = [(i, od + i / KRESEB) for i in range(n) if not any(os.path.exists(f"{out}/{zab}/{i:04d}_{q}") for q in ("z.png", "h.exr"))]
    elif len(a_) > 3 and a_[2] == "ukazka":
        CAS = [(i, float(t)) for i, t in enumerate(a_[3].split(","))]
    else:
        c, d = (int(a_[2]), int(a_[3])) if len(a_) > 3 else (0, 1)
        CAS = [(i, od + i / KRESEB) for i in range(n)][c * n // d:(c + 1) * n // d]
    pruchody()
    os.makedirs(f"{out}/{zab}", exist_ok=True)
    if a_[2:] == ["hloubka"]:
        for i, t in CAS:
            pozy(t), stav(kam_, t), hloubka(f"{out}/{zab}/{i:04d}", SIR, VYS)
        sys.exit()
    for i, t in CAS:
        c = f"{out}/{zab}/{i:04d}"
        if os.path.exists(c + "_k.json"):
            continue
        PARA.clear(), PAPRSKY.clear(), STYL.clear()
        pozy(t)
        dal = stav(kam_, t + .5 / KRESEB)
        ted = stav(kam_, t)
        kresli(c, SIR, VYS, int(os.environ.get("SPP", 7)), float(os.environ.get("MENSI", .42)), navic={**ted, "dal": dal, "ohn": list(ohn(t) if callable(ohn) else ohn or ()), "t": t, "i": i, "zab": zab, "para": PARA, "paprsky": PAPRSKY, "styl": STYL})
        print("KRESBA", zab, i, flush=True)
