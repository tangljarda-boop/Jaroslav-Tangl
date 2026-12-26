"""
Stroj na dlouhé video 16:9: v každém záběru se vykreslí jen to, co se hýbe, a každý stav jen jednou.
  deska  = čistý obraz scény bez pohyblivých věcí (hodně vzorků)          výřez = okolí pohyblivých věcí v jednom stavu
  hlava  = malý výřez hlavy (kývnutí, pusa, oči) nad stejným postojem     obrazovka = klíčovaná plocha, obsah kreslí až skládání (rady_sloz.py)
Pohyb kamery uvnitř záběru dělá skládání; záběr s plna=True má skutečný pohyb 3D kamery a vykresluje se celý.
"""
import hashlib
import json
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jadro3d import *            # noqa: E402,F403
from rady_cas import *           # noqa: E402,F403
import rady_cas as CAS           # noqa: E402

W_, H_ = int(os.environ.get("RW", 1280)), int(os.environ.get("RH", 720))
SPP_D, SPP_V = int(os.environ.get("SPPD", 24)), int(os.environ.get("SPPV", 4))
VYSTUP = os.environ.get("RADY_VYSTUP") or os.path.join(HERE, "rady_out")
MODELY = os.path.join(HERE, "rady_modely")
r.resolution_x, r.resolution_y, r.resolution_percentage = W_, H_, 100
r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.compression = "PNG", "RGB", 15
kam.data.sensor_fit = "VERTICAL"
T, Z4 = Matrix.Translation, Matrix.Identity(4)
KON = ("ukazovak", "prostrednik", "prstenik", "malik")
ot = lambda x: hashlib.md5(repr(x).encode()).hexdigest()[:12]
zakl = lambda n: re.sub(r"\.\d{3}", "", n)                       # jméno bez přípony .001: ta záleží na pořadí stavění scén a do otisku nepatří
zaok = lambda x, n=3: tuple(sorted((a, zaok(y, n)) for a, y in x.items())) if isinstance(x, dict) else tuple(zaok(y, n) for y in x) if hasattr(x, "__len__") and not isinstance(x, str) else round(float(x), n) if isinstance(x, (int, float)) else x


cela = lambda v: v if isinstance(v, int) else tuple(cela(x) for x in v) if isinstance(v, (tuple, list)) else {n: cela(x) for n, x in v.items()} if isinstance(v, dict) else zaok(v)      # jako zaok, ale celá čísla nechá celá


def zv(*s):
    return Matrix.Diagonal((*(s if len(s) == 3 else s * 3), 1))


def R4(rz=0, rx=0, ry=0):
    return (Rz(rz) @ Rx(rx) @ Ry(ry)).to_4x4()


def w(t, t0, t1=1e9, a=.22, b=.26):
    """0 → 1 mezi t0 a t0+a, zpět od t1 (t1 před t0 = nikdy)."""
    t1 = 1e9 if t1 <= t0 else t1
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def pop(t, t0, t1=1e9):
    """Vyskočení věci s malým přeskokem."""
    return float(k(t, (t0, 0.), (t0 + .14, 1.14, "o"), (t0 + .24, 1.), (t1, 1.), (t1 + .09, 0., "i")))


# ============================================================================ živé věci v záběru
PUVODNI = {}                                       # světla, která některý záběr změnil: (lampa, síla, barva)
ZIVE, SCENA, REKV, NUCENE = {}, {}, {}, {}      # skupina → [objekty, otisk, hlava]; světla a materiály; rekvizity; vynucený stav hlavy


def zapis(jm, objs, *stav):
    """Věc je v tomhle snímku vidět a má tenhle stav."""
    g = ZIVE.setdefault(jm, [[], [], None])
    g[0] += [o for o in objs if o not in g[0]]
    g[1].append(stav)


def dej(o, *M):
    """Postaví rekvizitu (nebo její díl) maticí a zapíše ji jako živou."""
    m = M[0] if M else Z4
    for x in M[1:]:
        m = m @ x
    o.matrix_world = m
    zapis(o.name, [o], [zaok(q) for q in m])
    return m


def svetlo(o, e=None, barva=None):
    """Změna světla mění celý obraz (nová deska); nastav() ji před dalším snímkem vrátí."""
    PUVODNI.setdefault(o.name, (o, o.data.energy, tuple(o.data.color)))
    if e is not None:
        o.data.energy = e
    if barva:
        o.data.color = srgb(barva)[:3]
    SCENA[o.name] = (round(o.data.energy, 2), zaok(o.data.color))


def latka(m, vstup, hodnota, jm=None):
    """Změna vstupu materiálu; jm = rekvizita, které se týká (jinak celý obraz)."""
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    v = srgb(hodnota) if isinstance(hodnota, str) else hodnota
    b.inputs[vstup].default_value = v
    if jm:
        zapis(jm, [], m.name, vstup, zaok(v))
    else:
        SCENA[m.name + vstup] = zaok(v)


# ============================================================================ knihovna stažených modelů
_KN = {}


def model(jm):
    """Objekty stažené rekvizity (vzor, nezařazený do scény)."""
    if jm not in _KN:
        with bpy.data.libraries.load(os.path.join(MODELY, jm + ".blend")) as (a, b):
            b.collections = [jm]
        _KN[jm] = list(b.collections[0].objects)
        for m in {m for o in _KN[jm] for m in o.data.materials if m and m.name[:6] in ("r_mat.", "r_svit", "r_sklo")}:
            z = bpy.data.materials.get(m.name.split(".")[0])
            if z and z != m:
                for o in _KN[jm]:
                    for i, x in enumerate(o.data.materials):
                        if x == m:
                            o.data.materials[i] = z
    return _KN[jm]


def rekv(jm, i=0, obarvi=None):
    """Kus stažené rekvizity na hraní; vrací objekt, nebo slovník dílů {"": hlavní, "kolo1": …}."""
    kl = f"{jm}#{i}"
    if kl not in REKV:
        d = {}
        for o in model(jm):
            c = o.copy()
            c.name = f"{o.name}#{i}"
            if obarvi:
                c.data = o.data.copy()
                obarvi(c.data)
            sc.collection.objects.link(c)
            d[o.name.split(".")[0][len(jm) + 1:]] = c
        REKV[kl] = d if len(d) > 1 else next(iter(d.values()))
    return REKV[kl]


def vlastni(o, *dalsi):
    """Vlastní model zařadí mezi rekvizity (mimo záběr schované)."""
    for x in (o, *dalsi):
        REKV[x.name] = x
    return o


def nabarvi(hexcol, syt=1.):
    """Přebarví model: zachová světlé a tmavé plošky, změní odstín."""
    c = np.array(srgb(hexcol)[:3])

    def f(me):
        a = me.color_attributes["Barva"]
        d = np.empty(len(a.data) * 4, np.float32)
        a.data.foreach_get("color", d)
        d = d.reshape(-1, 4)
        g = d[:, :3] @ (.2126, .7152, .0722)
        g = g / max(np.percentile(g, 85), 1e-3)
        d[:, :3] = np.clip(d[:, :3] * (1 - syt) + syt * c * np.clip(g, .12, 1.25)[:, None], 0, 1)
        a.data.foreach_set("color", d.ravel())
    return f


SADA = {}      # jméno sady → kolekce se stálými věcmi


def sada(jm):
    if jm not in SADA:
        SADA[jm] = bpy.data.collections.new("Sada_" + jm)
        sc.collection.children.link(SADA[jm])
    return SADA[jm]


def do_sady(jm, *objs):
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        sada(jm).objects.link(o)
    return objs[0]


def poloz(jm_sady, jm, x, y, z=0., yaw=0., m=1., rx=0., ry=0., obarvi=None):
    """Postaví stažený model natrvalo do sady."""
    M, out = T((x, y, z)) @ R4(yaw, rx, ry) @ (zv(m) if not hasattr(m, "__len__") else zv(*m)), []
    for o in model(jm):
        c = o.copy()
        if obarvi:
            c.data = o.data.copy()
            obarvi(c.data)
        sada(jm_sady).objects.link(c)
        c.matrix_world = M
        out.append(c)
    return out[0] if len(out) == 1 else out


# ============================================================================ herci
nacti("Jarpos"), nacti("Marmodl"), nacti("Arnymod")
for _n in ("Studio",):
    for _c in [c for c in bpy.data.collections if c.name.startswith(_n)]:
        bpy.data.collections.remove(_c)
J, M, A = Muz("Jarpos"), Muz("Marmodl"), Kocour()
D = Muz("Jarpos", "Dan")
MIRY.update({J: (.94, .12, .93, .31), M: (.89, .12, .90, .31), D: (.94, .12, .93, .31)})
JMENO, KDO = {J: "J", M: "M", D: "D", A: "A"}, {J: "J", M: "M"}
for _q in (J, M, D, A):                                             # plošky zblízka stejně hladké jako na předlohách
    for _o in (_q.body, _q.face):
        _o.hide_render = _o.hide_viewport = True
_HL = {}


def body_hlavy(q):
    """Vrcholy, které hýbe hlava (i vlasy)."""
    if q not in _HL:
        jm = {g.index for g in q.body.vertex_groups if g.name in ("head", "krk2", "neck", "ucho.L", "ucho.R", "masle.L", "masle.R", "_hlava") or g.name.startswith("vlasy")}
        _HL[q] = np.array([v.index for v in q.body.data.vertices if sum(e.weight for e in v.groups if e.group in jm) > .25])
    return _HL[q]


TVARE = ("Mrk", "Soustredeni", "PohledL", "PohledP", "OboNahoru", "OboDolu", "Usmev", "Udiv", "Privrene", "Zornice", "Mnau")
KROK = dict(Mrk=2, Udiv=6, Mnau=4, Usmev=4, PohledL=3, PohledP=3)      # na kolik stupňů se výraz zaokrouhlí


def hraj(q, d):
    """Zahraje pózu (slovník z stoj/sed/jdi…); hlavu a výraz odděluje, aby šly vykreslit zvlášť."""
    d = dict(d)
    pr = d.pop("prst", ("L", 0))
    tv = {n: round(max(-1., min(1., d.pop(n))) * KROK.get(n, 4)) / KROK.get(n, 4) for n in TVARE if n in d}
    if q is A:
        hl = {n: zaok(d.pop(n), 1) for n in ("krk", "hl") if n in d}
        hl["usi"] = round(d.pop("usi", 0))
    else:
        lk = d.pop("look", None)
        if lk is not None:                                          # pohled převést na úhly, ať je hlava samostatná
            x, y, z = d["hip"]
            v = Rz(-d.get("yaw", 0) - d.get("twist", 0)) @ (V(lk) - V((x, y, z + .66)))
            a, b = d.get("hlava", (0, 0))
            d["hlava"] = (a + max(-75, min(75, math.degrees(math.atan2(v.x, -v.y)))), b + max(-40, min(40, math.degrees(math.atan2(-v.z, math.hypot(v.x, v.y))))) - d.get("bend", 0) * .7)
        hl = {n: zaok(d.pop(n), 0) for n in ("hlava", "tilt") if n in d}
    telo = {n: zaok(v) for n, v in d.items() if v is not None}
    hs = (tuple(sorted(hl.items())), tuple(sorted(tv.items())))
    if JMENO[q] in NUCENE:
        hs = NUCENE[JMENO[q]]
        hl, tv = dict(map(tuple, hs[0])), dict(map(tuple, hs[1]))
    if q is not A:
        for s in "LR":
            for i, v in ((1, .8), (2, .9), (3, .55)):
                q.P[f"ukazovak{i}.{s}"].constraints[0].influence = v * (1 - (pr[1] if s == pr[0] else 0))
    q.poza(**d, **hl, **tv)
    for o in (q.body, q.face):
        o.hide_render = o.hide_viewport = False
    zapis(JMENO[q], [q.body, q.face], tuple(sorted(telo.items())), pr)
    ZIVE[JMENO[q]][2] = hs


# ============================================================================ hraní: gesta a mluva
def prostor(x, y, yaw):
    return lambda *p: tuple(tel(x, y, yaw, p)), lambda *v: tuple(Rz(yaw) @ V(v))


def gesto(q, x, y, yaw, g, **kw):
    """Póza v těle postavy: ruce před tělem, v bok, ukazuje… (kw = úpravy)."""
    b, n = prostor(x, y, yaw)
    h = MIRY[q][0] - .94
    c = lambda a, f, z: b(a, f, z + h)
    d = stoj(q, x, y, yaw)
    s = kw.pop("strana", "R")                                       # hlavní ruka
    e = 1 if s == "L" else -1
    o = "L" if s == "R" else "R"

    def ruka(st, p, smer, dlan=None, loket=None, pe=None):
        d[st], d[st + "d"] = p, n(*smer)
        if dlan:
            d[st + "p"] = n(*dlan)
        if loket:
            d[st + "pole"] = n(*loket)
        if pe is not None:
            a = list(d["pest"])
            a["LR".index(st)] = pe
            d["pest"] = tuple(a)
    if g == "klid":
        pass
    elif g == "bok":
        for st, u in (("L", 1), ("R", -1)):
            ruka(st, c(u * .225, -.03, 1.02), (-u * .55, -.55, -.45), None, (u, .35, 0), 40)
    elif g == "vyklad":                                             # obě ruce před tělem, dlaně nahoru
        for st, u in (("L", 1), ("R", -1)):
            ruka(st, c(u * .27, -.33, 1.14), (u * .35, -.9, .15), (-u * .15, -.1, 1), (u * .6, .5, -.6), 14)
        d["bend"] = 4
    elif g == "siroko":
        for st, u in (("L", 1), ("R", -1)):
            ruka(st, c(u * .50, -.26, 1.20), (u * .8, -.5, .2), (-u * .1, -.35, 1), (u * .5, .5, -.6), 10)
    elif g == "krc":                                                # pokrčení ramen
        for st, u in (("L", 1), ("R", -1)):
            ruka(st, c(u * .37, -.20, 1.12), (u * .85, -.45, .1), (0, -.1, 1), (u * .2, .7, -.8), 12)
        d["ramena"], d["tilt"] = 14, 8
    elif g == "prst":                                               # zdvižený ukazováček
        ruka(s, c(e * .27, -.27, 1.42), (-e * .06, -.12, 1), (e * -.2, -1, 0), (e * .7, .3, -.7), 62)
        ruka(o, c(-e * .23, -.12, 1.02), (e * .55, -.6, -.3), None, (-e, .35, 0), 40)
        d["prst"] = (s, 1)
    elif g == "ukaz":                                               # ukazuje na bod ve světě
        cil = V(kw.pop("na"))
        r0 = V(c(e * .19, 0, 1.38))
        v = (cil - r0).normalized()
        ruka(s, tuple(r0 + v * .50 + V((0, 0, -.02))), (0, 0, 0), None, (e * .5, .5, -.6), 62)
        d[s + "d"] = tuple(v)
        d["prst"] = (s, 1)
    elif g == "sem":                                                # palcem / dlaní na sebe
        ruka(s, c(e * .10, -.20, 1.24), (-e * .8, .1, .2), (0, 1, 0), (e * .9, -.1, -.6), 30)
    elif g == "stop":
        ruka(s, c(e * .16, -.52, 1.34), (0, -.1, 1), (0, -1, 0), (e * .7, .3, -.6), 4)
    elif g == "brada":                                              # přemýšlí
        ruka(s, c(e * .07, -.185, 1.41), (-e * .25, .25, 1), (0, 1, .2), (e * .55, -.3, -.8), 48)
        ruka(o, c(e * .10, -.23, 1.10), (e * .9, -.1, .1), (0, 1, 0), (-e * .8, 0, -.6), 30)
    elif g == "celo":                                               # ruka na čele
        ruka(s, c(e * .10, -.17, 1.60), (-e * .7, .25, .5), (0, 1, 0), (e * .8, -.4, -.3), 16)
        d["bend"], d["hlava"] = 12, (0, 14)
    elif g == "zkriz":
        ruka("L", c(-.10, -.23, 1.17), (-.95, .10, .12), None, (.9, -.1, -.5), 30)
        ruka("R", c(.11, -.27, 1.12), (.95, .10, .12), None, (-.9, -.1, -.5), 30)
    elif g == "jasot":
        for st, u in (("L", 1), ("R", -1)):
            ruka(st, c(u * .34, -.06, 1.82), (u * .15, -.05, 1), (0, -1, 0), (u, .1, -.2), 52)
        d["bend"] = -4
    elif g == "maluj":                                              # „jen tak tak“: dlaň dolů, kývá
        ruka(s, c(e * .30, -.42, 1.20), (e * .1, -1, 0), (0, 0, -1), (e * .7, .4, -.5), 6)
    elif g == "mavni":
        ruka(s, c(e * .33, -.20, 1.58), (e * .1, -.1, 1), (0, -1, 0), (e * .8, .2, -.6), 4)
    elif g == "drz":                                                # drží věc oběma rukama před sebou
        s_ = kw.pop("sirka", .17)
        v_ = kw.pop("vys", 1.12)
        f_ = kw.pop("pred", .36)
        for st, u in (("L", 1), ("R", -1)):
            ruka(st, c(u * s_, -f_, v_), (-u * .15, -1, .05), (-u, 0, .1), (u * .8, .3, -.6), 26)
    elif g == "telefon":                                            # telefon v jedné ruce před obličejem
        ruka(s, c(e * .10, -.36, 1.33), (-e * .1, -.35, .9), (0, 1, .3), (e * .6, .3, -.8), 34)
    elif g == "bez":
        pass
    for a, v in kw.items():
        d[a] = v
    return d


def mluv(q, t, x, y, yaw=0, G=((-9, "klid", {}),), pohled=None, kyv=1., nalada=.5, tvar=None, **vse):
    """Postoj s gesty [(čas, gesto, úpravy), …]: před pohybem malý nápřah, pak držení; pusa a kývání podle hlasu."""
    G = [(g + ({},))[:3] for g in G]
    i = max([0] + [n for n, g in enumerate(G) if g[0] - .12 <= t])
    d = gesto(q, x, y, yaw, G[i][1], **dict(G[i][2]))
    if i and t < G[i][0] + .30:
        a = gesto(q, x, y, yaw, G[i - 1][1], **dict(G[i - 1][2]))
        u = float(k(t, (G[i][0] - .12, 0.), (G[i][0], -.09, "s"), (G[i][0] + .26, 1., "o")))
        pr = [z.pop("prst", None) for z in (a, d)]
        d = smes({**{n: v for n, v in d.items() if n not in a}, **a}, {**{n: v for n, v in a.items() if n not in d}, **d}, u)
        p = pr[1] if u > .5 else pr[0]
        if p:
            d["prst"] = p
    d.update(vse)
    if pohled is not None:
        p = pohled(t) if callable(pohled) else pohled
        if p == "kam":
            p = tuple(kam.location)
        d["look"] = p
    c = KDO.get(q)
    u = CAS.usta(t, c) / 3 if c else 0
    kv = max([0.] + [puls(t, z - .05, .10, .04, .18) for z in _DURAZ.get(c, ())]) * kyv
    a, b = d.get("hlava", (0, 0))
    d["hlava"] = (a, b + 5 * kv)
    f = dict(Usmev=nalada * (1 - .5 * (u > 0)), Udiv=.85 * u, OboNahoru=.25 + .5 * kv, Mrk=mrk_pravidelne(t, JMENO[q]))
    f.update(tvar or {})
    for n, v in f.items():
        d[n] = v(t) if callable(v) else v
    return d


_DURAZ = {c: [z for z in CAS.durazy(c)] for c in "JM"}


def mrk_pravidelne(t, kdo):
    """Mrknutí asi po třech vteřinách, u každé postavy jindy."""
    f = {"J": .4, "M": 1.7, "D": 2.3, "A": 1.1}[kdo]
    u = (t + f) % 3.17
    return 1. if u < .085 else .5 if u < .17 else 0.


def sed(q, x, y, yaw=0, z=.50, **kw):
    """Sedí na židli s výškou sedáku z."""
    b, n = prostor(x, y, yaw)
    d = dict(hip=(x, y, z + .10), yaw=yaw, pitch=-3, bend=6, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=b(.16, -.32, z + .20), R=b(-.16, -.32, z + .20), Ld=n(-.2, -.95, -.2), Rd=n(.2, -.95, -.2), Lp=(0, 0, -1), Rp=(0, 0, -1),
             Lpole=n(.8, .3, -.6), Rpole=n(-.8, .3, -.6), pest=(18, 18), fL=(*b(.13, -.50, .12), yaw + 8, 0), fR=(*b(-.13, -.48, .12), yaw - 8, 0), kolena=n(0, -1, .3))
    d.update(kw)
    return d


def cici(t, kde, yaw=0, **kw):
    """Sedící kocour, ocas se líně vlní po osminách vteřiny."""
    t4 = math.floor(t * 8) / 8
    d = dict(kde=kde, yaw=yaw, akce=("Sed", 60), mavni=(7, t4 * 2.4), Zornice=.6, Usmev=.5, Mrk=mrk_pravidelne(t, "A"))
    d.update(kw)
    return d


def v_ruce(o, q, s="R", *M):
    """Věc v dlani: osa Z = směr prstů, −Y = ven z dlaně."""
    hd = q.hd
    prst = (hd[q.PROSTREDNIK + "." + s] - hd["hand." + s]).normalized()
    sg = 1 if s == "L" else -1
    dl = V((sg * q.DLAN[0], *q.DLAN[1:]))
    x_ = (-dl).cross(prst).normalized()
    B = Matrix((x_, -dl, prst)).transposed().to_4x4()
    m = T(q.pos["hand." + s]) @ q.G["hand." + s].to_4x4() @ T((hd[q.PROSTREDNIK + "." + s] - hd["hand." + s]) * .8) @ B
    for x in M:
        m = m @ x
    return dej(o, m)


# ============================================================================ záběry
ZABERY, SADY = [], {}


def kulisa(jm):
    """Označí funkci, která postaví sadu."""
    def f(fn):
        SADY[jm] = fn
        return fn
    return f


def zaber(sada_, od, do, kamera_, k2=((1.0, 0, 0), (1.06, 0, 0)), ost=None, bez=(), dvojky=True, plna=False, stin=.30, predni=(), svit=.35, trhni=(), spp=None, efekt=()):
    """Záběr: sada, čas od–do, kamera (poloha, cíl, zorný úhel) nebo funkce t při plna; k2 = (přiblížení, posun x, posun y) na začátku a na konci; ost = (cíl ostření, clona)."""
    def f(fn):
        ZABERY.append(dict(jm=fn.__name__, sada=sada_, od=od, do=do, kam=kamera_, k2=k2, ost=ost, bez=bez, dvojky=dvojky, plna=plna, stin=stin, predni=predni, svit=svit, trhni=trhni, spp=spp, efekt=efekt, fn=fn))
        return fn
    return f


OBRAZOVKY = {}      # jméno → (objekt, rohy v místních souřadnicích)
VYCHOZI = {}        # obsah obrazovky, když si ho záběr neurčí
OBSAH = {}          # co se v tomhle snímku kreslí na které obrazovce: jméno → (funkce v rady_obrazy, parametry)
NADPISY = []        # popisky kreslené při skládání: (funkce, parametry, bod ve světě nebo obrazu)


def obrazovka(jm, o, rohy):
    """rohy = 4 body (vlevo nahoře, vpravo nahoře, vpravo dole, vlevo dole) v místních souřadnicích objektu."""
    OBRAZOVKY[jm] = (o, [V(p) for p in rohy])


def kresli(na, funkce, /, **par):
    OBSAH[na] = (funkce, {n: cela(v) for n, v in par.items()})


def nadpis(funkce, bod=None, /, **par):
    NADPISY.append((funkce, tuple(bod) if bod is not None else None, {n: cela(v) for n, v in par.items()}))


def klic(jm="klic", svit="#8FA8D8", sila=.6):
    """Klíčovací plocha: kamera vidí čistě zelenou, okolí osvětluje barva svit."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    for n in [n for n in nt.nodes if n != out]:
        nt.nodes.remove(n)
    lp, mx, a, b = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeEmission")
    a.inputs[0].default_value, a.inputs[1].default_value = srgb(svit), sila
    b.inputs[0].default_value, b.inputs[1].default_value = (0, 1, 0, 1), 1.
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(a.outputs[0], mx.inputs[1]), nt.links.new(b.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def promitni(P):
    """Body ve světě → (x, y) v pixelech vykreslení a hloubka."""
    P = np.asarray(P, float).reshape(-1, 3)
    M = np.array(kam.matrix_world.inverted())
    q = P @ M[:3, :3].T + M[:3, 3]
    f = H_ / 2 / math.tan(kam.data.angle_y / 2) if hasattr(kam.data, "angle_y") else H_ / 2 / math.tan(kam.data.angle / 2)
    z = np.maximum(-q[:, 2], 1e-3)
    return np.c_[W_ / 2 + q[:, 0] / z * f, H_ / 2 - q[:, 1] / z * f], -q[:, 2]


def odzadu():
    """Obsah obrazovek od nejvzdálenější po nejbližší (bližší při skládání vyhrává)."""
    return dict(sorted(OBSAH.items(), key=lambda q: -float(promitni([OBRAZOVKY[q[0]][0].matrix_world @ p for p in OBRAZOVKY[q[0]][1]])[1].mean())))


def nastav(Zb, t):
    """Postaví snímek: schová všechno živé, zavolá záběr, zapíše, co je vidět."""
    ZIVE.clear(), SCENA.clear(), OBSAH.clear(), NADPISY.clear()
    for o, e, c in PUVODNI.values():
        o.data.energy, o.data.color = e, c
    for q in (J, M, D, A):
        for o in (q.body, q.face):
            o.hide_render = o.hide_viewport = True
    kp = Zb["kam"](t) if callable(Zb["kam"]) else Zb["kam"]
    kamera(*kp[:2], fov=kp[2] if len(kp) > 2 else 34, roll=kp[3] if len(kp) > 3 else 0)
    kam.matrix_world = Matrix.LocRotScale(kam.location, kam.rotation_euler, None)
    if Zb["ost"]:
        c, cl = Zb["ost"]
        c = c(t) if callable(c) else c
        kam.data.dof.use_dof, kam.data.dof.aperture_fstop = True, cl
        kam.data.dof.focus_distance = max(.1, (kam.matrix_world.inverted() @ V(c)).z * -1)
    else:
        kam.data.dof.use_dof = False
    Zb["fn"](t)
    zive = {o for g in ZIVE.values() for o in g[0]}
    for n, (o, _) in OBRAZOVKY.items():                             # obrazovka bez obsahu nesmí zůstat zelená
        if n not in OBSAH and (o in zive or o.name in sada(Zb["sada"]).all_objects):
            OBSAH[n] = VYCHOZI.get(n, ("cerno", {}))
    bpy.context.view_layer.update()


def ukaz(skryt=()):
    """Viditelnost: živé věci ano, ostatní rekvizity ne; skryt = jména skupin navíc schovaných."""
    zive = {o for g, v in ZIVE.items() if g not in skryt for o in v[0]}
    for v in REKV.values():
        for o in (v.values() if isinstance(v, dict) else (v,)):
            o.hide_render = o not in zive
    for q in (J, M, D, A):
        for o in (q.body, q.face):
            o.hide_render = JMENO[q] not in ZIVE or JMENO[q] in skryt


def body_objektu(o, dg):
    e = o.evaluated_get(dg)
    return np.array([e.matrix_world @ V(c) for c in e.bound_box])


def obdelnik(P, okraj=10):
    """2D rámeček bodů (x0, y0, x1, y1) oříznutý na obraz, nebo None."""
    q, z = promitni(P)
    if (z < .05).any():
        return (0, 0, W_, H_)
    x0, y0, x1, y1 = q[:, 0].min() - okraj, q[:, 1].min() - okraj, q[:, 0].max() + okraj, q[:, 1].max() + okraj
    x0, y0, x1, y1 = max(0, math.floor(x0 / 8) * 8), max(0, math.floor(y0 / 8) * 8), min(W_, math.ceil(x1 / 8) * 8), min(H_, math.ceil(y1 / 8) * 8)
    return (int(x0), int(y0), int(x1), int(y1)) if x1 - x0 > 4 and y1 - y0 > 4 else None


def ramecek(g, stin, dg):
    """Rámeček skupiny i s okolím pro stín; u postav i rámeček hlavy."""
    P, hl = [], None
    for o in ZIVE[g][0]:
        if g in "JMDA" and o.type == "MESH":
            me = o.evaluated_get(dg).data
            v = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", v)
            Mw = np.array(o.evaluated_get(dg).matrix_world)
            v = v.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3]
            P.append(v)
            q = {"J": J, "M": M, "D": D, "A": A}[g]
            h = v[body_hlavy(q)[body_hlavy(q) < len(v)]] if o == q.body else v
            hl = h if hl is None else np.r_[hl, h]
        else:
            P.append(body_objektu(o, dg))
    P = np.concatenate(P)
    a, b = P.min(0), P.max(0)
    if stin and a[2] < 1.2:                                         # stín a odraz na zemi okolo
        s = min(stin, .25 + (b[2] - a[2]) * .3)
        P = np.r_[P, [(x, y, max(0, a[2] - .02)) for x in (a[0] - s, b[0] + s) for y in (a[1] - s, b[1] + s)]]
    return obdelnik(P), obdelnik(hl, 7) if hl is not None else None


spoj2 = lambda a, b: (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
kryje = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def vynech(o, bez):
    """Je objekt (nebo jeho díl) mezi věcmi, které v záběru nemají být?"""
    n = o.name.split("#")[0].split(".")[0]
    return n in bez or n.rsplit("_", 1)[0] in bez


def otisk_sady(Zb):
    """Otisk všeho stálého v záběru: sada, světla, kamera, barvy."""
    L = [zaok(kam.matrix_world, 4) if not Zb["plna"] else 0, round(kam.data.angle_y if hasattr(kam.data, "angle_y") else kam.data.angle, 4), zaok(kam.data.dof.focus_distance, 2) if kam.data.dof.use_dof else 0, round(kam.data.dof.aperture_fstop, 2) if kam.data.dof.use_dof else 0, W_, H_]
    for o in sorted(sada(Zb["sada"]).all_objects, key=lambda o: (zakl(o.name), [zaok(x) for x in o.matrix_world])):
        if vynech(o, Zb["bez"]) or o.hide_render or o.name == "st_dvere" and not o.data.energy:              # zhasnuté světlo navíc nemá měnit starší záběry
            continue
        L.append((zakl(o.name), [zaok(x) for x in o.matrix_world], len(o.data.vertices) if o.type == "MESH" else o.data.body if o.type == "FONT" else (round(o.data.energy, 2), zaok(o.data.color)) if o.type == "LIGHT" else 0))
        if o.type == "MESH":
            for m in o.data.materials:
                if m and m.use_nodes:
                    L.append([zaok(i.default_value) for n in m.node_tree.nodes if n.type in ("BSDF_PRINCIPLED", "EMISSION") for i in n.inputs if i.type in ("RGBA", "VALUE")][:14])
    return ot(L)


def postav(jm):
    """Postaví sadu a schová všechny ostatní."""
    if jm not in SADA:
        SADY[jm]()
    for n, c in SADA.items():
        for x in sc.view_layers[0].layer_collection.children:
            if x.collection == c:
                x.exclude = n != jm
    if jm + "_svet" in bpy.data.worlds:
        sc.world = bpy.data.worlds[jm + "_svet"]


def svet(jm, hexcol, sila=.35):
    """Pozadí a rozptýlené světlo sady."""
    q = bpy.data.worlds.new(jm + "_svet")
    q.use_nodes = True
    b = next(n for n in q.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value, b.inputs[1].default_value = srgb(hexcol), sila
    sc.world = q
    return b


def k2_v(Zb, t):
    """2D kamera v čase t: přiblížení, posun, náklon a otřesy."""
    u = (t - Zb["od"]) / max(.01, Zb["do"] - Zb["od"])
    k2 = Zb["k2"]
    if callable(k2):
        z, x, y, *ro = k2(t)
    else:
        u = u * u * (3 - 2 * u) * .5 + u * .5
        a, b = (list(v) + [0] * (4 - len(v)) for v in (k2[0], k2[-1]))
        z, x, y, *ro = (p + (q - p) * u for p, q in zip(a, b))
    for t0, s in Zb["trhni"]:
        if t >= t0:
            e = math.exp(-9 * (t - t0)) * s
            x, y = x + e * math.sin((t - t0) * 61), y + e * math.sin((t - t0) * 47 + 1)
    return [round(v, 5) for v in (z, x, y, ro[0] if ro else 0)]


def snimky(Zb):
    return range(round(Zb["od"] * FPS), round(Zb["do"] * FPS))


def cas_stavu(Zb, f):
    """Čas, ve kterém se snímek hraje (na dvojky = po dvou snímcích)."""
    f0 = round(Zb["od"] * FPS)
    return (f0 + (f - f0) // 2 * 2 if Zb["dvojky"] else f) / FPS


def planuj(Zb):
    """Projde záběr bez vykreslování a sestaví seznam obrázků, které jsou potřeba."""
    postav(Zb["sada"])
    dg = bpy.context.evaluated_depsgraph_get()
    stavy, radky = {}, []
    for f in snimky(Zb):
        t = cas_stavu(Zb, f)
        if t not in stavy:
            nastav(Zb, t)
            dg = bpy.context.evaluated_depsgraph_get()
            if not stavy:
                zaklad = otisk_sady(Zb) + ot(sorted((zakl(n), g[1]) for n, g in ZIVE.items() if n in Zb["predni"]))
            S_ = {}
            for g, (objs, st, hl) in ZIVE.items():
                a, b = ramecek(g, Zb["stin"], dg)
                S_[g] = (ot(st), hl, a, b)
            stavy[t] = (S_, ot(sorted((zakl(n), v) for n, v in SCENA.items())), odzadu(), {n: [[round(float(x), 2) for x in p] for p in promitni([OBRAZOVKY[n][0].matrix_world @ p for p in OBRAZOVKY[n][1]])[0]] for n in OBSAH},
                        [(a, None if b is None else [round(float(x), 1) for x in promitni([b])[0][0]], c) for a, b, c in NADPISY], ot([zaok(x, 4) for x in kam.matrix_world]) if Zb["plna"] else "")
        radky.append((f, t))
    vsech = {g for s in stavy.values() for g in s[0]}
    hyb = {g for g in vsech if len({s[0][g][:2] if g in s[0] else None for s in stavy.values()}) > 1} | ({g for g in vsech if g in "JMDA"} if not Zb["plna"] else set())
    pocty, shluky = {}, {}
    for f, t in radky:
        S_, glob, *_ = stavy[t]
        if t in shluky:
            continue
        L = [[S_[g][2], [g]] for g in sorted(hyb) if g in S_ and S_[g][2]]
        for _ in range(9):                                          # spojit překrývající se rámečky
            zm = False
            for i in range(len(L)):
                for j in range(i + 1, len(L)):
                    if L[i] and L[j] and kryje(L[i][0], L[j][0]):
                        L[i], L[j], zm = [spoj2(L[i][0], L[j][0]), L[i][1] + L[j][1]], None, True
            L = [x for x in L if x]
            if not zm:
                break
        out = []
        for rc, gs in L:
            if (rc[2] - rc[0]) * (rc[3] - rc[1]) > .8 * W_ * H_:
                rc = (0, 0, W_, H_)
            kl = ot((zaklad, glob, rc, sorted((zakl(g), S_[g][0]) for g in gs)))
            hs = tuple((g, S_[g][1]) for g in sorted(gs) if g in "JMDA")
            out.append((kl, rc, gs, hs))
            pocty.setdefault(kl, {}).setdefault(hs, [0, t])[0] += 1
        shluky[t] = out
    ref = {kl: max(d.items(), key=lambda q: q[1][0]) for kl, d in pocty.items()}
    prace, plan = {}, []
    sl = Zb["jm"]
    for f, t in radky:
        S_, glob, obs, rohy, nad, kpl = stavy[t]
        dk = f"{sl}/d_{ot((zaklad, glob, sorted((zakl(g), S_[g][0]) for g in S_ if g not in hyb), kpl))}"
        R = dict(f=f, k2=k2_v(Zb, f / FPS), obr=[[n, *obs[n], rohy[n]] for n in obs], nad=nad)
        if Zb["plna"]:
            dk = f"{sl}/p_{ot((zaklad, glob, kpl, sorted((zakl(g), s[:2]) for g, s in S_.items())))}"
            prace.setdefault(dk, dict(t=t, rc=None, skryt=[], hl={}, spp=Zb["spp"] or SPP_V))
            plan.append(dict(R, d=dk, v=[], h=[]))
            continue
        prace.setdefault(dk, dict(t=t, rc=None, skryt=sorted(hyb), hl={}, spp=SPP_D))
        v, h = [], []
        for kl, rc, gs, hs in shluky[t]:
            hr, (_, tr) = ref[kl]
            jm = f"{sl}/v_{kl}_{ot(hr)}"
            prace.setdefault(jm, dict(t=tr, rc=rc, skryt=[], hl={}, spp=Zb["spp"] or SPP_V))
            v.append([*rc, jm])
            for (g, a), (_, b) in zip(hs, hr):
                if a != b:                                          # jiná hlava než v základním výřezu: malý výřez přes obě polohy
                    rh = stavy[tr][0][g][3]
                    q = spoj2(S_[g][3], rh) if S_[g][3] and rh else S_[g][3] or rh
                    if q is None:
                        continue
                    q = (max(q[0], rc[0]), max(q[1], rc[1]), min(q[2], rc[2]), min(q[3], rc[3]))
                    if q[2] - q[0] < 6 or q[3] - q[1] < 6:
                        continue
                    jh = f"{sl}/h_{kl}_{ot((g, a, q))}"
                    prace.setdefault(jh, dict(t=tr, rc=q, skryt=[], hl={g: a}, spp=Zb["spp"] or SPP_V))
                    h.append([*q, jh])
        plan.append(dict(R, d=dk, v=v, h=h))
    if Zb["predni"]:
        pr = f"{sl}/f_{zaklad}"
        prace[pr] = dict(t=radky[0][1], rc=None, skryt=[], hl={}, spp=SPP_D, predni=True)
        for q in plan:
            q["p"] = pr
    os.makedirs(f"{VYSTUP}/{sl}", exist_ok=True)
    json.dump(dict(jm=sl, sada=Zb["sada"], od=Zb["od"], do=Zb["do"], W=W_, H=H_, svit=Zb["svit"], efekt=Zb["efekt"], snimky=plan), open(f"{VYSTUP}/{sl}/plan.json", "w"))
    json.dump(prace, open(f"{VYSTUP}/{sl}/prace.json", "w"))
    pl = sum((q["rc"][2] - q["rc"][0]) * (q["rc"][3] - q["rc"][1]) / W_ / H_ * q["spp"] if q["rc"] else q["spp"] for q in prace.values())
    print(f"PLAN {sl} {Zb['sada']} {Zb['od']:.2f}–{Zb['do']:.2f} s: {len(plan)} sn., desky {sum('/d_' in n for n in prace)}, výřezy {sum('/v_' in n for n in prace)}, hlavy {sum('/h_' in n for n in prace)}, celé {sum('/p_' in n for n in prace)}, práce {pl / SPP_V:.1f} celých snímků", flush=True)
    return prace


def vyrezy(ks):
    """Vykreslovací okno v pixelech (None = celý obraz)."""
    r.use_border = r.use_crop_to_border = ks is not None
    if ks:
        x0, y0, x1, y1 = ks
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + .02) / W_, (x1 + .02) / W_, (H_ - y1 + .02) / H_, (H_ - y0 + .02) / H_


def udelej(Zb, jm, q):
    """Vykreslí jeden obrázek z plánu."""
    NUCENE.clear()
    NUCENE.update(q["hl"])
    nastav(Zb, q["t"])
    ukaz(q["skryt"])
    kol = sada(Zb["sada"])
    if q.get("predni"):
        zive = {o for n in Zb["predni"] if n in ZIVE for o in ZIVE[n][0]}
        for v in list(REKV.values()):
            for o in (v.values() if isinstance(v, dict) else (v,)):
                o.hide_render = o not in zive
        for a in (J, M, D, A):
            a.body.hide_render = a.face.hide_render = True
        skr = [o for o in kol.all_objects if o.type != "LIGHT" and not o.hide_render]
        for o in skr:
            o.hide_render = True
    else:
        skr = [o for o in kol.all_objects if vynech(o, Zb["bez"]) and not o.hide_render]
        for o in skr:
            o.hide_render = True
        for n in Zb["predni"]:
            for o in (ZIVE[n][0] if n in ZIVE else ()):
                o.hide_render = True
    r.film_transparent, r.image_settings.color_mode = bool(q.get("predni")), "RGBA" if q.get("predni") else "RGB"
    vyrezy(q["rc"])
    sc.cycles.samples = q["spp"]
    c = f"{VYSTUP}/{jm}.png"
    r.filepath = c + f".{os.getpid()}.png"
    bpy.ops.render.render(write_still=True)
    os.replace(r.filepath, c)
    for o in skr:
        o.hide_render = False


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    co, jen = a[0], a[1].split(",") if len(a) > 1 and a[1] != "-" else None
    Zs = [z for z in ZABERY if not jen or z["jm"] in jen or z["sada"] in jen]
    if co == "nahled":                                              # nahled jména [počet snímků na záběr] [díl/dílů]; CAS_OD, CAS_DELKA = jen úsek záběru
        n, (d, dd) = int(a[2]) if len(a) > 2 else 1, map(int, (a[3] if len(a) > 3 else "0/1").split("/"))
        os.makedirs(f"{VYSTUP}/nahled", exist_ok=True)
        for zb in Zs[d::dd]:
            postav(zb["sada"])
            for i in range(n):
                t = zb["od"] + float(os.environ.get("CAS_OD", 0)) + float(os.environ.get("CAS_DELKA", zb["do"] - zb["od"])) * (i + .5) / n
                t = cas_stavu(zb, int(t * FPS))
                NUCENE.clear(), nastav(zb, t), ukaz()
                skr = [o for o in sada(zb["sada"]).all_objects if vynech(o, zb["bez"]) and not o.hide_render]
                for o in skr:
                    o.hide_render = True
                vyrezy(None)
                r.film_transparent, r.image_settings.color_mode, sc.cycles.samples = False, "RGB", SPP_V
                r.filepath = f"{VYSTUP}/nahled/{zb['jm']}_{i}.png"
                bpy.ops.render.render(write_still=True)
                json.dump(dict(k2=k2_v(zb, t), t=t, svit=zb["svit"], obr=[[x, *OBSAH[x], [[float(v) for v in p] for p in promitni([OBRAZOVKY[x][0].matrix_world @ p for p in OBRAZOVKY[x][1]])[0]]] for x in odzadu()],
                               nad=[(x, None if b is None else [float(v) for v in promitni([b])[0][0]], c) for x, b, c in NADPISY]), open(f"{VYSTUP}/nahled/{zb['jm']}_{i}.json", "w"))
                for o in skr:
                    o.hide_render = False
        return
    if co == "plan":
        d, dd = map(int, (a[2] if len(a) > 2 else "0/1").split("/"))
        for zb in Zs[d::dd]:
            planuj(zb)
        return
    if co == "kresli":                                              # vezme práci, kterou ještě nikdo nedělá; po LIMIT obrázcích skončí (čerstvý proces)
        limit, n, t0 = int(os.environ.get("LIMIT", 400)), 0, time.time()
        for zb in Zs:
            f = f"{VYSTUP}/{zb['jm']}/prace.json"
            if not os.path.exists(f):
                continue
            prace = json.load(open(f))
            ceka = [(x, q) for x, q in prace.items() if not os.path.exists(f"{VYSTUP}/{x}.png")]
            if not ceka:
                continue
            postav(zb["sada"])
            for x, q in sorted(ceka, key=lambda p: (p[0].split("/")[1][0] != "d", p[1]["t"], p[0])):
                c = f"{VYSTUP}/{x}.png"
                if os.path.exists(c):
                    continue
                try:
                    os.close(os.open(c + ".zamek", os.O_CREAT | os.O_EXCL))
                except FileExistsError:
                    continue
                try:
                    udelej(zb, x, q)
                    n += 1
                finally:
                    os.remove(c + ".zamek")
                if n >= limit:
                    print("LIMIT", n, round(time.time() - t0), "s", flush=True)
                    os._exit(3)
        print("DOKRESLENO", n, round(time.time() - t0), "s", flush=True)
