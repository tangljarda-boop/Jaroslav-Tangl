"""
„Převlíkám postel. A taky mám kocoura.“ – YouTube Short 9:16, 60 s, 24 sn./s. Hrají Jarpos a Arnymod.

Spuštění:  blender -b -P postel_scena.py -- sim              spočítá látky (uloží se do postel_out)
           blender -b -P postel_scena.py -- render 0 2       vyrenderuje každý 2. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20  (jen náhledy v daných sekundách)  SCALE=60 (procenta z 1080×1920)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from postel_jadro import *          # noqa: E402,F403
from postel_latka import Latka      # noqa: E402

OUT = os.environ.get("POSTEL_OUT", os.path.join(HERE, "postel_out"))
os.makedirs(OUT + "/snimky", exist_ok=True)
FPS, KONEC = 24, 60.0
J, A = Muz(), Kocour()
# začátky a konce vět vypravěče [s]
VETY = [(.35, 4.63), (5.5, 7.22), (8.3, 10.42), (12.0, 13.8), (15.4, 18.33), (19.3, 25.83), (28.2, 34.47), (37.55, 39.27), (41.3, 43.57), (45.4, 49.68), (54.1, 58.07)]
ZED_J = (-1.2, .0)


# ---------------------------------------------------------------------------- drobní pomocníci
def tel(x, y, yaw, p):
    """Bod v prostoru těla (vpravo/vlevo, dopředu záporně, výška) → svět."""
    q = Rz(yaw) @ V((p[0], p[1], 0))
    return V((x + q.x, y + q.y, p[2]))


def mrk(t, *kdy):
    return max([0.] + [puls(t, a, .06, .04, .08) for a in kdy])


def mluv(t, a, b):
    """Pusa při mluvení: slabiky ~5 za sekundu."""
    if not a < t < b:
        return {}
    s = abs(math.sin((t - a) * 15.5)) * (.55 + .45 * math.sin((t - a) * 6.1 + 1))
    return {"Udiv": .75 * max(0, s)}


def sum_(d1, **d2):
    d = dict(d1)
    for a, v in d2.items():
        d[a] = max(d.get(a, 0), v)
    return d


# ---------------------------------------------------------------------------- látky
def prisvit(kde, cil, e):
    L_vypln.location, L_vypln.data.energy = kde, e
    L_vypln.rotation_euler = (V(cil) - V(kde)).to_track_quat("-Z", "Y").to_euler()


class Plachta:
    def __init__(self, name, nx, ny, sx, sy, m1, m2, pruh, lem=None):
        self.L = Latka(nx, ny, sx, sy)
        me = bpy.data.meshes.new(name)
        me.from_pydata([(*q, 0) for q in self.L.uv], [], self.L.faces)
        me.materials.append(m1)
        me.materials.append(m2)
        for i, f in enumerate(me.polygons):
            c, r_ = i % (nx - 1), i // (nx - 1)
            f.material_index = int(r_ % pruh == pruh - 1 or bool(lem) and (r_ < 1 or r_ >= ny - 2))
        self.o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(self.o)
        s = self.o.modifiers.new("Tloustka", "SOLIDIFY")
        s.thickness, s.offset = .007, 0
        tr = self.o.modifiers.new("Plosky", "TRIANGULATE")
        tr.quad_method = "SHORTEST_DIAGONAL"

    def set(self, x):
        self.o.hide_render = self.o.hide_viewport = x is None
        if x is not None:
            self.o.data.vertices.foreach_set("co", np.asarray(x, np.float32).ravel())
            self.o.data.update()


STARE = Plachta("Prosteradlo_stare", 30, 34, 1.78, 1.9, BEZO, OCE, 4)
# při předělu letí staré prostěradlo těsně u výplňového světla a přepálilo by obraz: to ho vynechá a svítí na něj jen slabá kopie
BEZ_STARE, JEN_STARE = (bpy.data.collections.new(n) for n in ("Bez_stareho", "Jen_stare"))
for c_, st_ in ((BEZ_STARE, "EXCLUDE"), (JEN_STARE, "INCLUDE")):
    c_.objects.link(STARE.o)
    c_.collection_objects[0].light_linking.link_state = st_
L_predel = lampa("Predel_sv", "AREA", (.9, -3.9, 2.3), (-.2, 0, .9), 0, "#FFD9AE", size=1.8)
L_predel.light_linking.receiver_collection = JEN_STARE
NOVE = Plachta("Prosteradlo_nove", 34, 38, 1.8, 2.16, ZLU, BILA, 99, True)
rng = np.random.default_rng(2)
VLN = [(rng.uniform(4, 13), rng.uniform(4, 13), rng.uniform(0, 6)) for _ in range(5)]


def na_posteli(P, dx=0., dy=0., vrasky=.006, hrby=()):
    """Prostěradlo položené na matraci; přes hranu visí. hrby = [(x, y, výška, poloměr x, y)]."""
    u, v = P.L.uv[:, 0] + dx, P.L.uv[:, 1] + dy
    X, Y = np.clip(u, -.722, .722), np.clip(v, -1.022, 1.0)
    z = TOP + .012 + vrasky * sum(np.sin(a * u + b * v + c) for a, b, c in VLN) * .5
    for hx, hy, h, rx, ry in hrby:
        d = ((u - hx) / rx) ** 2 + ((v - hy) / ry) ** 2
        z = np.maximum(z, TOP + .012 + h * np.exp(-d ** 1.5))
    z = np.where(np.abs(u) > .722, TOP - (np.abs(u) - .722) * .97, z)
    z = np.where(v < -1.022, np.minimum(z, TOP + (v + 1.022) * .97), z)
    X = X + np.where(np.abs(u) > .722, np.sign(u) * (.012 + .008 * np.sin(v * 17)), 0)
    return np.stack([X, Y, z], 1)


# překážky pro látku: postel, podlaha, levá zeď i se závěsy, zadní zeď, parapet, květináč a taburet
POSTEL = [("box", (0, 0, .27), (.712, 1.012, .258)), ("rov", (0, 0, 1), .012), ("rov", (1, 0, 0), ZX0 + .17), ("rov", (0, -1, 0), .06 - ZY),
          ("box", (ZX0 + .1, OKY, .965), (.15, .73, .05)), ("cap", (-2.08, .98, .1), (-2.08, .98, .25), .21), ("box", (TAB.x, TAB.y, .18), (.25, .25, .19))]


def polstar(name, m1, m2, nx=15, ny=11):
    """Polštář / povlak: dvě mřížky spojené po obvodu; tvar určuje funkce buchta()."""
    me = bpy.data.meshes.new(name)
    fs = []
    for q in (0, 1):
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = q * nx * ny + j * nx + i
                f = (a, a + 1, a + nx + 1, a + nx)
                fs.append(f[::-1] if q else f)
    me.from_pydata([(0, 0, 0)] * (2 * nx * ny), [], fs)
    me.materials.append(m1)
    me.materials.append(m2)
    for i, f in enumerate(me.polygons):
        f.material_index = int((i % (nx - 1)) % 4 == 3)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"
    tr = o.modifiers.new("Plosky", "TRIANGULATE")
    o["n"] = (nx, ny)
    return o


def buchta(o, sx, sy, h, kde, rot=I3, ohyb=0., hrb=None, crumple=0., videt=True):
    """Vycpaný tvar sx × sy s výškou h; ohyb = prohnutí, hrb = (x, y, výška, poloměr), crumple = pomačkání."""
    o.hide_render = o.hide_viewport = not videt
    if not videt:
        return
    nx, ny = o["n"]
    u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    pl = np.clip((1 - np.abs(u) ** 2.6) * (1 - np.abs(v) ** 2.6), 0, 1) ** .55
    k_ = 1 - .07 * (1 - np.abs(v)) * np.abs(u) ** 3
    X, Y = u * sx / 2 * k_, v * sy / 2 * (1 - .07 * (1 - np.abs(u)) * np.abs(v) ** 3)
    zmac = crumple * (np.sin(u * 7 + v * 3) + np.sin(v * 9 - u * 4 + 1)) * .5
    hr = 0
    if hrb:
        hr = hrb[2] * np.exp(-(((X - hrb[0]) ** 2 + (Y - hrb[1]) ** 2) / hrb[3] ** 2) ** 1.4)
    up = h * pl + hr + zmac
    dn = -h * .35 * pl
    oh = ohyb * (u ** 2)
    P = np.concatenate([np.stack([X, Y, np.maximum(up, dn + .004) + oh], -1).reshape(-1, 3), np.stack([X, Y, dn + oh], -1).reshape(-1, 3)])
    o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
    o.data.update()
    o.location, o.rotation_quaternion = V(kde), rot.to_quaternion()


POLSTAR, POVLAK = polstar("Polstar", BILA, BEZO), polstar("Povlak", OCE, BILA)
mat("povlak2", "#5B7A90")


def rukav(name, m1, m2, n=10, seg=9):
    """Povlak natažený na ruce nebo na hlavu: rukáv ze segmentů kolem osy, dole otevřený."""
    me = bpy.data.meshes.new(name)
    fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(seg - 1) for i in range(n)]
    fs.append(tuple(range((seg - 1) * n, seg * n)))
    me.from_pydata([(0, 0, 0)] * (n * seg), [], fs)
    me.materials.append(m1)
    me.materials.append(m2)
    for i, f in enumerate(me.polygons):
        f.material_index = int((i // n) % 4 == 1)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o["n"] = (n, seg)
    o.modifiers.new("Plosky", "TRIANGULATE")
    return o


def rukav_tvar(o, body, rx, ry, vln=.012, faze=0.):
    n, seg = o["n"]
    P = []
    osa = (V(body[-1][1]) - V(body[0][1])).normalized()
    ex = V((1, 0, 0))
    ex = (ex - osa * ex.dot(osa)).normalized()
    ey = osa.cross(ex)
    for j in range(seg):
        u = j / (seg - 1)
        c = k(u, *[(a, b, "l") for a, b in body])
        w = float(k(u, (0, 1.0), (.75, .97), (1, .86)))
        for i in range(n):
            a = 2 * math.pi * i / n
            q = 1 + vln / rx * math.sin(3 * a + j * 1.3 + faze) * (1.3 - u)
            P.append(V(c) + ex * (math.cos(a) * rx * w * q) + ey * (math.sin(a) * ry * w * q) + osa * (.02 * math.sin(2 * a + faze) * (1 - u)))
    o.data.vertices.foreach_set("co", np.array(P, np.float32).ravel())
    o.data.update()


RUKAV = rukav("Povlak_natazeny", OCE, BILA)
DEKA = Plachta("Deka", 26, 26, 1.6, 1.62, OCE, BILA, 5)
drapy = Obj("Drapky")                                         # 6 drápků – ukazují se jen při držení
for sg in (-1, 1):
    for i_ in (-1, 0, 1):
        drapy.cyl((-.028, sg * .046 + i_ * .014, .02), (-.05, sg * .046 + i_ * .015, -.004), .0055, .0008, mat("drap", "#FFF6E8", .4), 5)
drapy = drapy.done()
hvezda = Obj("Hvezda")
for i_ in range(7):
    a_ = i_ * 2 * math.pi / 7
    hvezda.poly([(math.sin(a_ - .32) * .05, 0, math.cos(a_ - .32) * .05), (math.sin(a_) * .15, 0, math.cos(a_) * .15), (math.sin(a_ + .32) * .05, 0, math.cos(a_ + .32) * .05), (0, 0, 0)], mat("hvezda_uder", "#FFE27A", em=2.2))
hvezda = hvezda.done()
kapky = [Obj(f"Kapka{i_}").ball((0, 0, 0), (.014, .014, .02), mat("pot", "#A9DCF5", .2, em=.4), 1).done() for i_ in range(5)]
for o in (hvezda, *kapky):
    o.visible_shadow = False
STATICKE = (drapy, hvezda, *kapky, RUKAV)


# ---------------------------------------------------------------------------- póza kocoura při držení prostěradla
def drzi(kx, ky, tah=0., hlava_dolu=0., **kw):
    """Kocour zapřený na pravém kraji postele čelem k Jarposovi; tah = 0..1 záklon dozadu."""
    d = dict(kde=(kx, ky, TOP + .014), yaw=-90, akce=("Idle", 1), telo=(0, .06 + .05 * tah, -.045 - .02 * tah, 17 + 5 * tah), krk=(0, -10 + hlava_dolu, 0), hl=(0, 4, 0),
             tlapky={"P.L": (.046, -.285, .15), "P.R": (-.046, -.285, .15), "Z.L": (.058, .10, .004), "Z.R": (-.058, .10, .004)}, usi=38, ocas=(-25, 0))
    d.update(kw)
    A.poza(**d)


def visi(kde, yaw, houpani=0., **kw):
    """Kocour držený v podpaží: tělo svisle, zadní nohy a ocas visí."""
    d = dict(kde=kde, yaw=yaw, pitch=-74 + houpani, akce=("Idle", 1), krk=(0, 38, 0), hl=(0, 32, 0),
             tlapky={"Z.L": (.05, .27, .13, 70), "Z.R": (-.05, .285, .12, 70), "P.L": (.062, -.13, .055, -30), "P.R": (-.062, -.13, .055, -30)}, ocas=(-55, 0))
    d.update(kw)
    A.poza(**d)


def ruce_kocour(kde, yaw):
    """Zápěstí a směry rukou, které drží visícího kocoura za hrudník."""
    M_ = Rz(yaw) @ Rx(-74)
    c = V(kde) + M_ @ V((0, -.075, .235))
    s, f = Rz(yaw) @ V((1, 0, 0)), Rz(yaw) @ V((0, -1, 0))
    return dict(L=c + s * .088 - f * .085, R=c - s * .088 - f * .085, Ld=f - s * .12, Rd=f + s * .12, Lp=-s, Rp=s, pest=(28, 28))


# ============================================================================ CHOREOGRAFIE
# Každá část: funkce(t) nastaví postavy, látky, kameru i světlo – jen z času t, bez paměti.
T_PUST = 38.72                                                # okamžik, kdy kocour pustí


def hrb_draha(t):
    return k(t, (0, (.28, .55)), (.5, (.42, .1)), (.95, (-.32, -.1)), (1.35, (-.25, .5)), (1.9, (.35, .35)), (2.35, (.3, -.2)), (2.7, (.1, .25)), (3.35, (0, -.62), "o"))


def A1(t):
    svetlo("vecer")
    h = hrb_draha(t)
    v = np.linalg.norm(hrb_draha(t + .04) - h) / .04
    STARE.set(na_posteli(STARE, dy=.08, hrby=[(*h, .2 + .02 * math.sin(t * 22) * min(1, v), .17, .2)]))
    x, y, ya = -1.17, .0, 52
    kam_oci = k(t, (1.75, 0.), (2.0, 1.))
    cil = V((*h, .7)) * (1 - kam_oci) + V((.45, -3.4, 1.45)) * kam_oci
    J.poza(hip=(x, y, .945), yaw=ya, look=cil, L=tel(x, y, ya, (.235, .02, 1.03)), R=tel(x, y, ya, (-.235, .02, 1.03)), Ld=Rz(ya) @ V((-.75, -.6, -.25)), Rd=Rz(ya) @ V((.75, -.6, -.25)),
           Lpole=Rz(ya) @ V((1, .5, 0)), Rpole=Rz(ya) @ V((-1, .5, 0)), pest=(25, 25), bend=3, OboDolu=.35, Soustredeni=.35 * (1 - kam_oci), Mrk=max(mrk(t, 2.3), .28 * kam_oci))
    A.poza(videt=False)
    kamera(k(t, (0, (.55, -3.95, 1.75)), (2.7, (.3, -3.45, 1.45), "l")), (-.42, 0, 1.0), 55, ruka=.003, t=t)


def A2(t):
    svetlo("vecer")
    h = hrb_draha(t)
    ven_ = k(t, (3.72, 0.), (3.86, 1., "o"))
    STARE.set(na_posteli(STARE, dy=.08, hrby=[(0, h[1] - .06 * ven_, .2 + .07 * ven_, .17 - .015 * ven_, .2)]))
    A.poza(kde=(0, -.55 - .25 * ven_, TOP - .255 + .02 * ven_), yaw=19, hlava_jen=True, videt=t > 3.72, usi=k(t, (3.8, 62.), (4.0, -6., "o"), (4.12, 0.)), krk=(k(t, (4.55, 0.), (4.7, 14.)), 2, k(t, (4.55, 0.), (4.7, 9.))),
           Zornice=1, Udiv=.4 * puls(t, 3.8, .08, .3, .2), Mrk=mrk(t, 4.3), Usmev=k(t, (4.5, 0.), (4.7, .8)))
    x, y, ya = -.95, .42, 25
    dl = k(t, (4.0, 0.), (4.35, 1.))
    J.poza(hip=(x, y, .945), yaw=ya, look=(0, -.75, .75), hlava=(0, 14 * dl), bend=3 + 6 * dl, R=k(t, (3.98, tel(x, y, ya, (-.3, -.1, .92))), (4.3, tel(x, y, ya, (-.09, -.27, 1.43)))), Rd=V((.12, .1, 1)) if dl > .3 else None, Rp=Rz(ya) @ V((.2, 1, 0)) if dl > .3 else None,
           pest=(18, 12), Mrk=max(dl, mrk(t, 3.0)), OboDolu=.5)
    kamera(k(t, (2.7, (.72, -2.6, 1.12)), (5.2, (.55, -2.25, 1.0), "l")), k(t, (2.7, (-.25, -.35, 1.0)), (5.2, (-.24, -.45, .96), "l")), 52, ruka=.003, t=t)


# --- B: sundávám
def tah_B(t):
    return float(k(t, (5.6, 0.), (5.85, .05), (6.55, .50, "o"), (6.75, .52)))


def Jarpos_B(t):
    d = tah_B(t)
    zp = k(t, (5.2, 0.), (5.6, 1.), (6.6, 1.), (7.1, .35))
    hx = -1.13 - .16 * d / .5
    return dict(hip=(hx, -.12, .945 - .05 * zp), yaw=90, pitch=k(t, (5.2, 22.), (5.6, 30.), (6.4, 2.), (7.0, 10.)), bend=k(t, (5.2, 22.), (5.6, 28.), (6.4, 6.), (7.0, 12.)),
                L=V((-.86 - d * .72, .1, .62 + .22 * d)), R=V((-.86 - d * .72, -.34, .62 + .22 * d)), Ld=(1, 0, -.25), Rd=(1, 0, -.25), Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(88, 88),
                fL=(-1.13, .02, .12, 90, 0), fR=(-1.3, -.27, .12, 82, 0))


def B1(t):
    svetlo("vecer")
    d = tah_B(t)
    J.poza(**Jarpos_B(t), look=(.12 - d * 1.05, -.15, .92), Soustredeni=k(t, (5.6, 0.), (5.8, .8), (6.6, .8), (6.75, 0.)), Udiv=k(t, (6.7, 0.), (6.85, .55)), OboNahoru=k(t, (6.7, 0.), (6.85, 1.)), Mrk=mrk(t, 7.2, 7.45))
    c = k(t, (6.75, 0.), (7.1, 1.))
    A.poza(kde=(.12 - d, -.15, TOP + .016), yaw=-18 - 40 * c, akce=("Sed", 49), krk=(-28 * c, -30 * c, 0), usi=0, Privrene=.35 * (1 - c), Mrk=mrk(t, 6.1, 7.6))
    STARE.set(SIM["B"][snim(t, 5.2, "B")])
    kamera(k(t, (5.2, (.7, -3.15, 1.5)), (8.0, (.35, -2.75, 1.4), "l")), k(t, (5.2, (-.55, -.05, .95)), (8.0, (-.72, -.1, .98))), 54, ruka=.003, t=t)


NAD_TAB = V((TAB.x, TAB.y + .06, TAB.z))


def odloz(t, t0, drz, t1, t2):
    """Společné odkládání: t0 zvednout, drz = konec držení, t1 položeno, t2 Jarpos se vrací."""
    x, y = -1.05, -.72
    ya = k(t, (t0, 62.), (t0 + .7, 6.), (t2, 6.), (t2 + .55, 75.))
    dol = k(t, (drz, 0.), (t1, 1.), (t1 + .15, 1.), (t2, 0.))
    # poloha kocoura: z postele do výše prsou, pak na taburet
    a = k(t, (t0, (-.66, -.56, .74)), (t0 + .35, (-.68, -.76, .98)), (t0 + .75, (-1.08, -1.13, 1.02)), (drz, (-1.09, -1.14, 1.02)), (t1, (NAD_TAB.x, NAD_TAB.y + .12, TAB.z + .19)))
    yk = k(t, (t0, 40.), (t0 + .75, 0.), (drz, 0.))
    return x, y, ya, dol, a, yk


def zaber_odloz(t, t0, drz, t1, t2, tvare, kocici, pohled):
    x, y, ya, dol, a, yk = odloz(t, t0, drz, t1, t2)
    drzim = t < t1
    kw = {}
    if drzim or t < t1 + .12:
        kw = ruce_kocour(a, yk)
    else:
        for s, sg in (("L", 1), ("R", -1)):
            kw[s] = k(t, (t1 + .12, ruce_kocour(a, yk)[s]), (t2 + .1, tel(x, y, 6, (sg * .24, -.12, .95))), (t2 + .5, tel(x, y, 75, (sg * .24, -.12, .95))))
        kw["pest"] = (20, 20)
    J.poza(hip=(x, y - .05 * dol, .945 - .22 * dol), yaw=ya, pitch=30 * dol, bend=34 * dol + 3, stoj=(x, y), look=pohled, **kw, **tvare)
    if drzim:
        visi(a, yk, 5 * math.sin((t - t0) * 6) * math.exp(-(t - t0) * 1.1), mavni=(6, t * 4), **kocici)
    else:
        u = k(t, (t1, 0.), (t1 + .2, 1.))
        A.poza(kde=V(a).lerp(V((NAD_TAB.x, NAD_TAB.y, TAB.z)), u), pitch=-74 * (1 - u), akce=("Sed", 49), krk=(0, 25 * (1 - u), 0), **kocici)


def B2(t):
    svetlo("vecer")
    zaber_odloz(t, 8.0, 9.2, 9.95, 10.25, dict(OboDolu=.3, Mrk=mrk(t, 8.9)), dict(Privrene=.45, Mrk=mrk(t, 9.0, 10.5)), (-1.1, -1.5, .7) if t < 10.3 else (.1, .1, .6))
    STARE.set(SIM["B"][-1] if t < 11.0 else mavnuti(t))
    kamera(k(t, (8.0, (-.35, -3.75, 1.35)), (11.3, (-.62, -3.3, 1.02), "l")), k(t, (8.0, (-.85, -.9, 1.05)), (11.3, (-.98, -1.3, .8))), 50, ruka=.003, t=t)


def mavnuti(t, c=11.3):
    """Staré prostěradlo proletí těsně před kamerou – předěl mezi záběry."""
    u, v = STARE.L.uv[:, 0], STARE.L.uv[:, 1]
    p, q = V(k(c, (0, (0, 0, 0)))), None
    s = (t - c) / .3
    pos, cil = (V((-.62, -3.3, 1.02)), V((-.98, -1.3, .8))) if t < c else (V((.75, -3.9, 1.55)), V((-.38, 0, 1.05)))
    d = (cil - pos).normalized()
    pr = d.cross(V((0, 0, 1))).normalized()
    up = pr.cross(d)
    a = u * .95 + s * 1.35
    hl = .62 + .07 * np.sin(u * 9 + t * 25) + .05 * np.sin(v * 6 + u * 5)
    b = v * .95 + .06 * np.sin(u * 7 + t * 18)
    return np.array(pos)[None] + a[:, None] * np.array(pr) + b[:, None] * np.array(up) + hl[:, None] * np.array(d)


# --- C: nandávám
def Jarpos_C(t):
    z_ = float(k(t, (11.3, .92), (11.75, .80), (12.2, 1.72, "o"), (12.45, 1.74), (13.15, .74), (13.6, .7), (14.0, .8)))
    xr = float(k(t, (11.3, -.95), (11.75, -1.02), (12.2, -.78, "o"), (12.45, -.78), (13.15, -.84), (13.6, -.86), (14.0, -.9)))
    nk = float(k(t, (11.3, 4.), (11.75, 14.), (12.2, -7., "o"), (12.45, -5.), (13.15, 16.), (13.7, 16.), (14.1, 4.)))
    return dict(hip=(-1.2, -.02, .945 - .05 * puls(t, 11.45, .3, .05, .25)), yaw=90, pitch=nk * .7, bend=nk, L=V((xr, .34, z_)), R=V((xr, -.38, z_)), Ld=(1, 0, .25), Rd=(1, 0, .25), Lp=(0, 0, -1), Rp=(0, 0, -1),
                pest=(k(t, (13.5, 88.), (13.75, 15.)),) * 2)


KOC_C = V((.05, -.12, TOP + .014))


def C1(t):
    svetlo("noc")
    J.poza(**Jarpos_C(t), look=k(t, (11.3, (.2, -.1, 1.0)), (12.2, (.2, -.1, 1.9)), (13.3, tuple(KOC_C + V((0, 0, .4)))), (14.3, tuple(KOC_C + V((0, 0, .4)))), (14.55, (.9, -3.6, 1.5))), Usmev=k(t, (12.2, 0.), (12.5, .8), (13.5, .8), (13.75, 0.)),
           OboNahoru=k(t, (13.7, 0.), (13.9, 1.), (14.4, 1.), (14.6, 0.)), OboDolu=k(t, (14.4, 0.), (14.6, .7)), Mrk=max(mrk(t, 12.0, 14.1), k(t, (14.5, 0.), (14.7, .35))))
    A.poza(videt=False)
    NOVE.set(SIM["C"][snim(t, 11.3, "C")])
    STARE.set(mavnuti(t) if t < 11.62 else None)
    L_vypln.light_linking.receiver_collection = BEZ_STARE if t < 11.62 else None
    L_predel.data.energy = 13 if t < 11.62 else 0
    kamera(k(t, (11.3, (.75, -3.9, 1.55)), (13.4, (.55, -3.7, 1.55), "l"), (15.0, (.3, -3.0, 1.35))), k(t, (11.3, (-.38, 0, 1.05)), (13.4, (-.38, 0, 1.02)), (15.0, (-.52, -.05, .98))), 56, ruka=.003, t=t)


def C2(t):
    svetlo("noc")
    NOVE.set(SIM["C2"])
    if t < 18.0:
        zaber_odloz(t, 14.4, 16.95, 17.5, 17.65, dict(OboDolu=.9, Soustredeni=.55, Mrk=max(mrk(t, 15.7), .2)), dict(Privrene=.3, Mrk=max(mrk(t, 16.0), puls(t, 16.4, .25, .15, .25))), a_pohled(t))
    else:
        zaber_odloz(t, 14.4, 16.95, 17.5, 17.65, dict(OboDolu=.5, Mrk=.15), {}, (.1, .1, .6))
        f = (t - 18.0) * 24
        sk_ = k(t, (18.0, 0.), (18.14, 1.))
        let = min(1, max(0, (f - 12) / 12))
        ce = V((-.42, -.72, TOP))
        kon = ce - NAD_TAB
        yk = 158 * sk_
        smer = Rz(yk) @ V((0, -1, 0))
        A.poza(kde=NAD_TAB + (kon - smer * .86) * let + V((0, 0, .12 * 4 * let * (1 - let))), yaw=yk, akce=("Sed", 49), mix=("Jump", min(54, 5 + f), sk_), Zornice=1)
    kamera(k(t, (15.0, (-.55, -3.55, 1.45)), (16.6, (-.75, -2.95, 1.35)), (17.0, (-.72, -3.2, 1.2)), (18.9, (-.5, -3.45, 1.15))), k(t, (15.0, (-1.0, -.95, 1.2)), (16.8, (-1.05, -.95, 1.22)), (17.5, (-.98, -1.2, .98)), (18.9, (-.8, -1.0, .98))), 50, ruka=.003, t=t)


def a_pohled(t):
    return (-1.09, -1.2, 1.32) if t < 16.95 else (-1.12, -1.6, .6) if t < 17.7 else (.1, .1, .6)


# --- D–F: přetahovaná
def tahy(t):
    """(posun Jarposa, posun kocoura): + = směrem k Jarposovi (−X)."""
    j = k(t, (18.9, -.1), (19.6, -.1), (20.05, .0), (20.12, .015), (20.6, -.05), (20.95, .03), (21.5, .02), (25.9, -.02), (26.4, .13, "o"), (26.65, .13), (26.95, -.13, "o"), (27.25, -.13), (27.75, .16, "o"), (28.2, .1), (28.7, -.02),
          (34.4, -.02), (35.2, -.05), (35.7, -.06), (36.2, .0), (36.8, .1), (T_PUST, .14))
    c = k(t, (18.9, 0.), (24.0, 0.), (25.9, .0), (26.4, .13, "o"), (26.65, .13), (26.95, -.10, "o"), (27.25, -.10), (27.75, .15, "o"), (28.2, .1), (28.7, 0.), (34.9, 0.), (35.2, -.04), (35.7, -.05), (36.2, .0), (36.8, .06), (T_PUST, .08))
    return float(j), float(c)


def smes(a, b, w):
    """Plynulý přechod mezi dvěma pózami (slovníky čísel a trojic)."""
    m = lambda p, q: tuple(m(x, y) for x, y in zip(p, q)) if hasattr(q, "__len__") else p * (1 - w) + q * w
    return {n: m(a[n], b[n]) if n in a else b[n] for n in b}


def Jarpos_D(t):
    if 28.3 < t < 28.95:                                      # kleká si
        return smes(Jarpos_Dx(28.3), Jarpos_Dx(28.95), k(t, (28.3, 0.), (28.95, 1.)))
    if 35.2 < t < 35.92:                                      # vstává (za střihem na kocoura)
        return smes(Jarpos_Dx(35.2), Jarpos_Dx(35.92), k(t, (35.2, 0.), (35.92, 1.)))
    return Jarpos_Dx(t)


def Jarpos_Dx(t):
    j, _ = tahy(t)
    if t < 28.45:                                             # stojí a tahá
        zv = k(t, (18.9, 0.), (19.1, 0.), (19.6, 1.))         # nejdřív se pro okraj sehne, pak ho zvedne
        s = k(t, (18.9, 0.), (19.6, .0), (20.05, .75), (20.6, .35), (20.95, 1.), (21.5, .5), (25.9, .4), (26.4, 1.), (26.65, 1.), (26.95, -.9, "o"), (27.25, -.8), (27.75, 1.15), (28.2, .6))
        tr = .004 * math.sin(t * 60) * max(0, s)
        return dict(hip=(-1.22 - .10 * s, -.05, .93 - .07 * abs(s) + tr), yaw=90, pitch=-20 * s + 8 + 16 * (1 - zv), bend=(8 - 10 * s if s > 0 else 8 - 30 * s) + 22 * (1 - zv), L=(-.86 - j, .10, .56 + .30 * zv + .1 * s), R=(-.86 - j, -.24, .56 + .30 * zv + .1 * s), Ld=(1, 0, -.12), Rd=(1, 0, -.12),
                    Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(90, 90), fL=(-1.0, .08, .12, 92, 0), fR=(-1.28, -.24, .12, 80, 0))
    if t < 35.9:                                              # klečí u postele a přemlouvá
        g = k(t, (28.45, (-.95, -.42, .86)), (29.2, (-.62, -.42, .92)), (30.35, (-.62, -.40, .86)), (30.6, (-.50, -.34, .98)), (31.0, (-.55, -.38, .92)), (31.45, (-.48, -.33, .99)), (32.2, (-.55, -.38, .92)),
              (32.5, (-.60, -.34, .84)), (32.75, (-.56, -.34, .78)), (33.3, (-.58, -.34, .80)), (33.55, (-.52, -.34, .87)), (33.8, (-.54, -.34, .79)), (34.05, (-.52, -.34, .86)), (34.4, (-.56, -.34, .80)))
        return dict(hip=(-1.18, -.03, .52), yaw=90, pitch=k(t, (28.45, 5.), (29.2, 14.), (32.3, 14.), (32.8, 20.), (34.6, 20.), (35.4, 6.)), bend=k(t, (28.45, 4.), (29.2, 14.), (32.3, 14.), (32.8, 20.), (35.4, 4.)), L=(-.86 - j, .12, .72), Ld=(1, 0, -.1), Lp=(0, 0, -1), R=g,
                    Rd=(.8, .1, .35), Rp=(0., .3, 1.), pest=(90, 12), Rpole=(-.2, -.5, -1), fL=(-1.52, .09, .11, 90, 62), fR=(-1.55, -.17, .11, 90, 62), kolena=(1, 0, -.9))
    # zapřená noha a plná váha dozadu
    s = float(k(t, (35.9, .2), (36.5, 1.), (37.6, 1.12), (T_PUST, 1.2)))
    tr = .006 * math.sin(t * 70)
    if t < T_PUST:
        return dict(hip=(-1.30 - .10 * s, -.05, .88 - .10 * s + tr), yaw=90, pitch=-26 * s, bend=-4 * s, L=(-.90 - j, .10, .90 + tr), R=(-.90 - j, -.24, .90 - tr), Ld=(1, 0, -.12), Rd=(1, 0, -.12), Lp=(0, 0, -1), Rp=(0, 0, -1), pest=(92, 92),
                    fL=(-.93, .10, .30, 90, -28), fR=(-1.22, -.25, .12, 82, 0))
    # pád: ruce vyletí k puse, let dozadu, dopad na zadek, záda o zeď
    u = t - T_PUST
    T_D = .46
    x0, z0 = -1.42, .76
    f = min(1, u / T_D)
    hz = z0 + .55 * f * T_D - (.5 * 9.81 * 1.0) * (f * T_D) ** 2 if u < T_D else 0
    zem = .13
    hz = max(hz, zem) if u < T_D else zem + .05 * math.sin(min(1, (u - T_D) / .17) * math.pi)
    hx = x0 - .52 * f
    p_ = float(k(u, (0, -31.), (.3, -48.), (T_D, -38.), (T_D + .12, -20.), (.9, -14.)))
    zz = k(u, (0, 0.), (.10, 1., "o"), (.4, .7), (T_D, .5), (1.0, 0.))
    ust = V((hx, -.05, hz)) + Rz(90) @ Rx(p_) @ V((0, -.20, .66))      # místo před pusou
    L0, R0 = V((-1.04, .10, .90)), V((-1.04, -.24, .90))
    klid_L, klid_R = V((-1.62, .30, .22)), V((-1.62, -.36, .24))
    ruka = lambda a, kl, sg: V(k(u, (0, tuple(a)), (.10, tuple(ust + V((.03, sg * .05, -.06))), "o"), (.22, tuple(ust + V((.05, sg * .07, -.04)))), (T_D + .1, tuple(V((hx + .35, sg * .38, hz + .45)))), (1.0, tuple(kl))))
    osah = float(k(t, (41.0, 0.), (41.45, 1.), (43.0, 1.), (43.4, .3)))
    R_ = ruka(R0, klid_R, -1).lerp(ust + V((.05, -.10, -.09)), osah)
    nohy = float(k(u, (0, 0.), (.25, 1.), (T_D, .8), (T_D + .2, 0.)))
    return dict(hip=(hx, -.05, hz), yaw=90, pitch=p_, bend=float(k(u, (0, -5.), (.3, 22.), (T_D, 10.), (T_D + .1, 34.), (.95, 12.))), L=ruka(L0, klid_L, 1), R=R_, Ld=(.3, -.2, .8) if u < .35 else (.8, .2, -.3), Rd=(.2, .45, .75) if u < .35 or osah > .3 else (.8, -.2, -.3),
                Lp=None, Rp=(-1, .2, .1) if osah > .3 else None, pest=(k(u, (0, 92.), (.3, 60.), (.7, 20.)), k(u, (0, 92.), (.3, 60.), (.7, 20.)) + 20 * osah),
                fL=(*k(u, (0, (-.93, .10, .30)), (.25, (-1.0, .12, .62)), (T_D, (-1.12, .14, .36)), (T_D + .22, (-1.10, .16, .10), "i")), 95, -28 - 25 * nohy), fR=(*k(u, (0, (-1.22, -.25, .12)), (.25, (-1.12, -.22, .52)), (T_D, (-1.14, -.26, .42)), (T_D + .28, (-1.12, -.30, .10), "i")), 78, -28 - 25 * nohy), kolena=(.3, 0, 1))


def tvar_D(t):
    s = k(t, (19.6, 0.), (19.9, .9), (20.3, .9), (20.5, .2), (20.8, .9), (21.3, .1), (25.9, .8), (28.2, .8), (28.5, 0.), (35.9, 0.), (36.3, 1.), (T_PUST, 1.), (T_PUST + .05, 0.))
    d = dict(Soustredeni=s, OboDolu=s * .8, Mrk=mrk(t, 21.0, 29.0, 31.3, 33.1, 34.9))
    d["OboNahoru"] = max(k(t, (21.1, 0.), (21.35, .9), (21.6, .9), (25.8, 0.)), k(t, (29.0, 0.), (29.4, .6), (32.2, .6), (32.5, 1.), (34.6, 1.), (35.9, 0.)), k(t, (T_PUST, 0.), (T_PUST + .05, 1.), (44, 1.)))
    d["Usmev"] = max(k(t, (29.2, 0.), (29.5, .75), (32.0, .75), (32.3, 0.)), k(t, (41.7, 0.), (41.85, .85), (42.7, .85), (42.9, 0.)))
    d["Udiv"] = k(t, (T_PUST, 0.), (T_PUST + .06, 1.), (T_PUST + .5, 1.), (40.2, .3), (41.4, .3), (41.7, 0.), (42.9, 0.), (43.1, .5))
    if 28.2 < t < 34.6:
        for a, b in ((29.84, 30.3), (30.58, 31.0), (31.66, 32.2), (32.62, 33.32), (33.6, 34.14)):
            d = sum_(d, **mluv(t, a, b))
    return d


def Kocour_D(t):
    _, c = tahy(t)
    if t < T_PUST + .1:
        zkrut = 5 * math.sin(t * 24) * (puls(t, 23.9, .1, .9, .2) + puls(t, 26.6, .1, .5, .2) + .6 * puls(t, 35.0, .1, .5, .2))
        u = k(t, (T_PUST - .36, 0.), (T_PUST - .08, 1.))
        pohl = k(t, (28.6, 0.), (29.2, 1.), (34.6, 1.), (35.0, 0.), (37.5, 0.), (37.9, 1.))
        drzi(.50 - c, -.08, tah=float(k(t, (19.8, .2), (20.0, .8), (26.65, .2), (26.95, 1.), (27.3, .3), (28.5, .2), (35.2, .9), (36.5, .9), (T_PUST, .8))), krk=(zkrut, -8 - 6 * pohl, zkrut * 1.4), usi=float(k(t, (28.2, 40.), (29.0, 14.), (34.8, 14.), (35.1, 48.), (37.6, 48.), (38.0, 0.))),
             Privrene=float(k(t, (18.9, .55), (28.6, .5), (29.3, 0.), (32.5, 0.), (34.2, .75), (37.5, .6), (37.9, .15))), Zornice=float(k(t, (22, .8), (28.5, .3), (30, 0.))), Mrk=max(mrk(t, 22.6, 30.9), puls(t, 34.45, .3, .15, .3), mrk(t, 38.1)), Mnau=u, mavni=(9, t * 7))
        return
    # pustil: sedne si a jde se podívat přes okraj
    u = t - T_PUST
    jde = k(t, (40.4, 0.), (41.3, 1., "l"))
    x = .42 - .90 * jde
    f = 1 + ((t - 40.4) * 24) % 24
    if t < 40.4:
        w_ = k(u, (.1, 0.), (.5, 1.))
        A.poza(kde=(.42, -.08, TOP), yaw=-90, akce=("Idle", 1), mix=("Sed", 49, w_), krk=(0, -8, 0), Udiv=.5 * puls(u, .1, .1, .5, .3), Mrk=mrk(t, 39.6), mavni=(6, t * 3))
    elif t < 41.3:
        A.poza(kde=(x, -.08, TOP), yaw=-90, akce=("Walk", f), mavni=(6, t * 3))
    else:
        w_ = k(t, (41.3, 0.), (41.5, 1.))
        zved = k(t, (42.88, 0.), (43.08, 1.), (43.5, 1.), (43.75, .5))    # zvedne hlavu, ať je při „mňau“ vidět tlamička
        A.poza(kde=(x, -.08, TOP), yaw=-90, akce=("Walk", f if t < 41.3 else 1 + (.9 * 24) % 24), mix=("Idle", 1, w_), telo=(0, -.02 * w_, -.02 * w_, 10 * w_), krk=(0, 34 * w_ - 30 * zved, 0), hl=(0, 12 * w_ - 16 * zved, k(t, (42.3, 0.), (42.6, 14.))), Mrk=mrk(t, 42.0, 43.75), Mnau=.8 * puls(t, 43.05, .12, .22, .22), Usmev=k(t, (43.5, 0.), (43.7, 1.)), mavni=(8, t * 3))


def kap(t, a, b, zdroj):
    for i, o in enumerate(kapky):
        o.hide_render = not a < t < b
        if a < t < b:
            u = ((t - a) * 1.6 + i * .2) % 1
            sm = V((-.4 + .2 * i, -.25 + .1 * (i % 3), 0))
            o.location = V(zdroj) + sm * u * .7 + V((0, 0, .12 + .5 * u - 1.1 * u * u))


def D(t):
    svetlo("noc" if t < 28.2 else "pozde")
    J.poza(**Jarpos_D(t), look=pohled_D(t), hlava=(0, 0) if t < T_PUST else (0, k(t - T_PUST, (0, 0.), (.12, -22., "o"), (.5, 12.), (.9, 0.))), **tvar_D(t))
    Kocour_D(t)
    NOVE.set(SIM["D"][snim(t, 18.9, "D")])
    drapy.hide_render = not t < T_PUST - .05
    drapy.location = (.50 - tahy(t)[1] - .285, -.08, TOP + .17)
    hl = J.pos["head"] + V((0, 0, .15))
    kap(t, *((26.0, 28.2) if t < 30 else (36.3, 38.7)), hl)
    s = t - T_PUST
    hvezda.hide_render = not .08 < s < .25
    if not hvezda.hide_render:
        hvezda.location = J.bod("head", (0, -.25, 1.60)) + V((.12, -.55, .02))        # před látkou, ať je úder vidět
        hvezda.rotation_euler, hvezda.scale = (0, rad(s * 300), rad(15)), (1 + 5 * (s - .08),) * 3
    if t < 21.6:
        kamera(k(t, (18.9, (.35, -2.75, 1.45)), (21.0, (.15, -2.35, 1.38), "l"), (21.6, (.35, -2.2, 1.25))), k(t, (18.9, (-.85, -.05, 1.0)), (21.0, (-.85, -.05, 1.02)), (21.6, (-.2, -.05, .8))), 50, ruka=.003, t=t)
    elif t < 23.6:
        kamera(k(t, (21.6, (.35, -2.2, 1.25)), (22.2, (.12, -1.55, .98), "o"), (23.6, (.05, -1.35, .92), "l")), k(t, (21.6, (-.2, -.05, .8)), (22.2, (.42, -.08, .72), "o"), (23.6, (.42, -.08, .72))), k(t, (21.6, 50.), (22.2, 46.)), ruka=.003, t=t)
    elif t < 25.9:
        prisvit((-.7, -1.1, 1.5), (.3, -.08, .75), 9)
        kamera(k(t, (23.6, (-.30, -.78, .95)), (24.7, (-.24, -.72, .93), "l"), (25.0, (-.10, -.60, 1.0)), (25.9, (-.07, -.56, .97), "l")), k(t, (23.6, (.30, -.08, .80)), (24.7, (.30, -.08, .80)), (25.0, (.22, -.08, .67)), (25.9, (.22, -.08, .67))), k(t, (24.7, 40.), (25.0, 34.)), roll=k(t, (23.6, -4.), (25.9, 3.)), ruka=.004, t=t)
    elif t < 28.2:
        kamera(k(t, (25.9, (-.1, -4.1, 1.35)), (28.2, (-.25, -3.75, 1.25), "l")), (-.45, -.03, .92), 56, roll=k(t, (25.9, 2.), (28.2, -3.)), ruka=.006, t=t)
    elif t < 30.3:
        kamera(k(t, (28.2, (.25, -3.3, 1.3)), (30.3, (.1, -2.95, 1.2), "l")), (-.45, -.05, .88), 53, ruka=.003, t=t)
    elif t < 32.25:
        prisvit((.2, -1.4, 1.7), (-.8, -.05, 1.0), 14)
        kamera(k(t, (30.3, (1.2, -.50, 1.28)), (32.25, (1.08, -.44, 1.24), "l")), (-.6, .0, .93), 47, ruka=.003, t=t)
    elif t < 34.4:
        prisvit((.2, -1.2, 1.5), (-.8, -.05, 1.05), 11)
        kamera(k(t, (32.25, (.22, -.75, .98)), (34.4, (.05, -.62, 1.0), "l")), (-.84, -.05, 1.05), 47, ruka=.003, t=t)
    elif t < 36.0:
        prisvit((-.7, -1.1, 1.5), (.3, -.08, .75), 9)
        kamera(k(t, (34.4, (-.46, -.78, .95)), (36.0, (-.34, -.68, .93), "l")), (.30, -.08, .82), 38, ruka=.003, t=t)
    elif t < 37.6:
        kamera(k(t, (36.0, (-.15, -3.4, .75)), (37.6, (-.35, -3.05, .78), "l")), (-1.06, -.03, .85), 56, roll=-5, ruka=.008, t=t)
    elif t < T_PUST + .06:                                   # tlama povolí a látka z ní vystřelí
        prisvit((-.7, -1.1, 1.5), (.3, -.08, .75), 9)
        kamera(k(t, (37.6, (-.58, -.50, 1.16)), (T_PUST, (-.36, -.40, 1.08), "l")), (.27, -.08, .83), 38, ruka=.003, t=t)
    elif t < 41.2:
        kamera(k(t, (T_PUST, (.30, -3.0, 1.15)), (41.2, (-.1, -2.75, .95))), k(t, (T_PUST, (-1.1, -.05, .85)), (T_PUST + .5, (-1.35, -.05, .62)), (41.2, (-1.3, -.05, .62))), 56, ruka=.003 + .05 * math.exp(-abs(t - T_PUST - .48) * 14), t=t * 6)
    elif t < 42.85:                                           # přes rameno kocoura dolů na Jarpose
        prisvit((-.6, -1.5, 1.7), (-1.8, -.05, .6), 14)
        kamera(k(t, (41.2, (.42, -.52, 1.32)), (42.85, (.28, -.46, 1.26), "l")), (-1.75, -.02, .62), 50, ruka=.003, t=t)
    else:                                                     # Jarposův pohled nahoru na kocoura
        prisvit((-1.6, -1.0, 1.3), (-.6, -.08, .8), 9)
        kamera(k(t, (42.85, (-1.62, -.42, .60)), (44.0, (-1.48, -.36, .62), "l")), (-.62, -.08, .82), 42, ruka=.003, t=t)


def pohled_D(t):
    if t < 20.9:
        return (-.2, -.08, .7)
    if t < 21.6:
        return (.5, -.08, .75)
    if t < T_PUST:
        return (.4, -.08, .85)
    return tuple(k(t, (T_PUST, (.4, -.1, .9)), (39.6, (-.6, -.3, .9)), (41.2, (-.6, -.8, .75)), (43.0, (-.6, -.8, .75)), (43.3, (-.5, -.1, .9))))


# --- G: souboj s povlakem
def G(t):
    svetlo("pozde", .85)
    NOVE.set(na_posteli(NOVE, dy=.06, vrasky=.004))
    A.poza(videt=False)
    x, y = -.1, -1.72
    z_ = (-.1, 0, 0)
    if t < 45.2:                                              # cpe polštář do povlaku, ten se vzpouzí
        u = abs(math.sin((t - 44.0) * 8.5))
        h_ = .10 * u
        c = V((x, y - .36, .93))
        J.poza(hip=(x, y, .93 - .03 * u), yaw=6, bend=12 + 6 * u, L=c + V((.24, .02, .10 - h_)), R=c + V((-.24, .02, .10 - h_)), Ld=(-.2, -1, -.3), Rd=(.2, -1, -.3), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(55, 55), look=(x + .1, y - 1.2, 1.22), Soustredeni=1, OboDolu=1, Usmev=.35)
        buchta(POLSTAR, .50, .40, .11, c + V((0, -.01, .20 - h_)), Rx(82) @ Rz(90 + 5 * math.sin(t * 17)), ohyb=.05)
        buchta(POVLAK, .56, .46, .13 - .04 * u, c + V((0, 0, -.12 - .4 * h_)), Rx(84) @ Rz(90 - 4 * math.sin(t * 17)), crumple=.02)
        RUKAV.hide_render = True
        cam = ((.25, -4.0, 1.4), (-.1, y, 1.18), 45, -3)
    elif t < 46.4:                                            # obě ruce uvízly uvnitř a povlak s ním cloumá
        a = math.sin((t - 45.2) * 13)
        b_ = math.sin((t - 45.2) * 8 + 1)
        kon = V((x + .34 * a, y - .50, 1.22 + .22 * b_))
        zac = V((x + .12 * a, y - .30, 1.14 + .05 * b_))
        J.poza(hip=(x - .05 * a, y, .92), yaw=6 + 10 * a, bend=8, twist=14 * a, side=5 * b_, L=zac.lerp(kon, .45) + V((.05, 0, 0)), R=zac.lerp(kon, .45) + V((-.05, 0, 0)), Ld=kon - zac, Rd=kon - zac, pest=(40, 40), look=kon, stoj=(x, y), sire=.17, Soustredeni=.7, Udiv=.6, OboNahoru=.5)
        buchta(POLSTAR, .56, .40, .12, (x + .55, y - .25, .09), Rz(25), videt=True)
        POVLAK.hide_render = True
        RUKAV.hide_render = False
        rukav_tvar(RUKAV, [(0, tuple(zac)), (.5, tuple(zac.lerp(kon, .55) + V((-.06 * a, 0, .03)))), (1, tuple(kon + V((.10 * a, -.05, .10 * b_))))], .15, .13, .02, t * 9)
        cam = ((-.35, -3.8, 1.35), (-.08, y, 1.12), 46, 4)
    else:                                                     # povlak na hlavě, poslepu
        a = math.sin((t - 46.4) * 6.5)
        J.poza(hip=(x + .06 * a, y, .92), yaw=10 * a, side=6 * a, bend=5, stoj=(x, y), sire=.18, L=(x + .42 + .1 * a, y - .30, 1.28 + .16 * a), R=(x - .42 + .1 * a, y - .30, 1.28 - .16 * a), Ld=(.3, -1, .1), Rd=(-.3, -1, .1), pest=(5, 5))
        hl = J.pos["head"]
        buchta(POLSTAR, .56, .40, .12, (x + .55, y - .25, .09), Rz(25))
        POVLAK.hide_render = True
        RUKAV.hide_render = False
        G_ = J.G["head"]
        pn = hl + G_ @ V((0, .0, -.24))
        rukav_tvar(RUKAV, [(0, tuple(pn)), (.5, tuple(hl + G_ @ V((0, -.01, .08)))), (1, tuple(hl + G_ @ V((0, -.01, .40))))], .25, .27, .016, 1.0)
        cam = ((.2, -4.0, 1.5), (-.1, y, 1.2), 50, -2)
    p_, c_, f_, r_ = cam
    kamera(V(p_).lerp(V(c_), .05 * ((t - 44.0) % 1.2)), c_, f_, r_, ruka=.006, t=t * 2)


PV = V((.38, -.62, TOP + .035))                               # povlak ležící na posteli vedle Jarpose


def G4(t):
    svetlo("pozde", .8)
    RUKAV.hide_render = True
    NOVE.set(na_posteli(NOVE, dy=.06, vrasky=.004))
    x, y = -.26, -.86
    sk_ = k(t, (47.6, 0.), (48.3, 1.), )
    ob = k(t, (51.0, 0.), (51.25, 1.))
    J.poza(hip=(x, y, .60), yaw=4, pitch=6 + 6 * sk_, bend=10 + 26 * sk_, look=None if not ob else (.9, -2.1, 1.0), hlava=(0, -4 - 20 * sk_) if not ob else (0, 0), L=tel(x, y, 4, (.17, -.45, .62)), R=tel(x, y, 4, (-.17, -.45, .62)), Ld=(-.25, -.6, -.8), Rd=(.25, -.6, -.8), pest=(22, 22),
           fL=(x + .15, y - .56, .12, 10, 0), fR=(x - .15, y - .54, .12, -6, 0), kolena=(0, -1, .5), Mrk=max(.38 * sk_, mrk(t, 48.6, 50.2)), OboNahoru=.5 * sk_, OboDolu=0)
    buchta(POLSTAR, .56, .40, .12, (.72, -1.75, .09), Rz(25))
    vl = k(t, (50.05, 0.), (50.75, 1.))                       # kocour vlézá dovnitř
    hy = k(t, (50.05, .26), (50.75, -.04))
    buchta(POVLAK, .52, .46, .012 + .10 * vl, PV, Rz(8), crumple=.014 * (1 - vl * .7), hrb=(0, hy, .12 * vl * (1 - .4 * k(t, (50.9, 0.), (51.2, 1.))), .17))
    if t < 50.45:                                             # přijde po posteli zezadu
        s = (t - 48.7) * .30
        ky = min(PV.y + .92, .75) - s
        A.poza(kde=(PV.x + .02, ky, TOP + .014), yaw=3, videt=t > 48.7, akce=("Walk", 1 + ((t - 48.7) * 40) % 24), telo=(0, 0, -.05 * vl, 0), krk=(0, 12 + 20 * vl, 0), mavni=(5, t * 4))
    else:
        v2 = k(t, (50.95, 0.), (51.1, 1., "o"))
        A.poza(kde=(PV.x, PV.y - .02 - .16 * v2, TOP - .24 + .015 * v2), yaw=5, videt=t > 50.95, hlava_jen=True, usi=k(t, (51.0, 60.), (51.2, 0., "o")), Usmev=1, Mrk=mrk(t, 51.4), krk=(k(t, (51.2, 0.), (51.4, -16.)), 0, 0))
    kamera(k(t, (47.6, (.35, -3.35, 1.25)), (51.6, (.16, -2.9, 1.12), "l")), (.03, -.75, .88), 53, ruka=.002, t=t)


# --- H: kocour místo polštáře
PK = V((.0, .70, TOP + .05))                                  # polštář s kocourem


def deka(zdvih=0.):
    u, v = DEKA.L.uv[:, 0], DEKA.L.uv[:, 1]
    y = v - .60
    telo = (.25 + .13 * np.exp(-((y + .95) / .13) ** 2)) * np.exp(-(np.abs(u + .02) / .29) ** 4) * np.clip((y + 1.08) / .06, 0, 1) ** .5
    z = TOP + .05 + telo + .008 * np.sin(u * 11 + v * 5) + .006 * np.sin(v * 13)
    X = np.clip(u, -.75, .75)
    z = np.where(np.abs(u) > .75, TOP + .03 - (np.abs(u) - .75), z)
    y2 = np.maximum(y, -1.12)
    z = np.where(y < -1.12, TOP + .02 + (y + 1.12), z)
    return np.stack([X, y2, z], 1)


def H(t):
    lam = 1. if t < 59.0 else 0.
    svetlo("rano", 0, 1.7 * lam)
    L_mesic.data.energy = 3
    prisvit((.5, -1.3, 2.1), (-.15, .4, .7), 20 if lam else 5)
    NOVE.set(na_posteli(NOVE, dy=.06, vrasky=.003))
    DEKA.set(deka())
    lez = float(k(t, (53.0, 0.), (54.0, .0), (56.35, 0.), (57.2, 1.)))     # 0 = opřený o loket nad polštářem, 1 = hlava leží
    dech = math.sin((t - 52) * 2.1)
    J.poza(hip=(.03, -.17, TOP + .13), yaw=0, pitch=-86, bend=float(26 * (1 - lez) + 5), hlava=(-10 * (1 - lez), 14 * (1 - lez) + 4 * lez), L=(.17, .03, TOP + .35 + .006 * dech), R=(-.20, -.02, TOP + .35 + .006 * dech), Ld=(-1, -.25, -.05), Rd=(1, -.25, -.05), Lp=(0, 0, -1), Rp=(0, 0, -1),
           Lpole=(1, -.4, -.3), Rpole=(-1, -.4, -.3), fL=(.08, -.95, TOP + .12, 0, -60), fR=(-.12, -.95, TOP + .12, 0, -60), kolena=(0, 0, -1),
           Mrk=max(float(k(t, (57.0, .25), (57.8, 1.))), mrk(t, 52.8, 55.2)), OboNahoru=k(t, (52, 0.), (55.0, .3)), Usmev=k(t, (57.4, 0.), (58.0, .55)))
    vr = .004 * math.sin(t * 24 * 2 * math.pi / 3.1) * k(t, (56.9, 0.), (57.3, 1.))      # předení
    buchta(POVLAK, .66, .42, .135 + vr - .02 * lez, PK, Rz(0), hrb=(-.24, -.02, .055, .13), crumple=.006)
    RUKAV.hide_render = False                                  # otvor povlaku kolem kočičího krku
    rukav_tvar(RUKAV, [(0, (-.395, .555, TOP + .115 + vr)), (1, (-.12, .66, TOP + .10 + vr))], .135, .125, .012, .6)
    buchta(POLSTAR, .56, .40, .12, (.72, -1.75, .09), Rz(25), videt=False)
    otv = 1. if t >= 59.35 else 0.
    A.poza(kde=(-.42, .61, TOP - .19 + vr), yaw=float(k(t, (51.6, -14.), (54.3, -14.), (55.0, 4.))), roll=0, hlava_jen=True, krk=(0, -6, float(k(t, (56.9, 0.), (57.4, 16.)))), Mrk=float(k(t, (55.6, 0.), (56.0, 1.), (56.2, 1.), (56.35, 0.), (57.2, 0.), (57.7, 1.), (59.33, 1.), (59.38, 0.))),
           Usmev=k(t, (54.6, 0.), (55.0, 1.)), Privrene=.35 * lam, Zornice=1. - lam)
    b = next(n for n in bpy.data.materials["kocka_oko"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = srgb("#FFC21E"), 2.2 * otv
    if t < 54.0:
        kamera(k(t, (51.6, (.55, -1.75, 2.35)), (54.0, (.25, -1.05, 2.1), "l")), k(t, (51.6, (-.05, .25, .75)), (54.0, (-.1, .42, .68))), 56, ruka=.002, t=t)
    elif t < 56.4:
        kamera(k(t, (54.0, (-.92, -.36, 1.26)), (56.4, (-.80, -.20, 1.17), "l")), (-.33, .53, .69), 45, ruka=.002, t=t)
    else:
        kamera(k(t, (56.4, (-.28, -.45, 2.05)), (60.0, (-.27, -.25, 1.9), "l")), k(t, (56.4, (-.18, .42, .68)), (60, (-.20, .47, .68))), 46, ruka=.002, t=t)


ZABERY = [(0, 2.7, A1), (2.7, 5.2, A2), (5.2, 8.0, B1), (8.0, 11.3, B2), (11.3, 15.0, C1), (15.0, 18.9, C2), (18.9, 44.0, D), (44.0, 47.6, G), (47.6, 51.6, G4), (51.6, 60.01, H)]
SIM, SIM_T = {}, {"B": (5.2, 2.8), "C": (11.3, 3.7), "D": (18.9, 25.1)}


def snim(t, t0, n):
    return min(len(SIM[n]) - 1, max(0, int(round((t - t0) * FPS))))


def nastav(t):
    """Celý stav scény v čase t."""
    for o in (STARE, NOVE, DEKA):
        o.set(None)
    for o in (POLSTAR, POVLAK, *STATICKE):
        o.hide_render = True
    prisvit((.9, -3.9, 2.3), (-.2, 0, .9), 0)
    f = next(f for a, b, f in ZABERY if a <= t < b)
    f(t)


# ============================================================================ simulace látek
def lin(P, t0, t):
    """Lineární mezipolohy mezi snímky (P = [snímek, bod, 3])."""
    f = max(0, min(len(P) - 1.001, (t - t0) * FPS))
    i = int(f)
    return P[i] * (1 - (f - i)) + P[i + 1] * (f - i)


def simuluj(jen=None):
    if not jen or "B" in jen:
        t0, d = SIM_T["B"]
        n = int(d * FPS)
        L = STARE.L
        x0 = na_posteli(STARE, dy=.08, vrasky=.003)
        rada = [int(np.argmin((x0[:, 1] - y) ** 2 + (L.uv[:, 0] + .89) ** 2)) for y in (.10, .02, -.26, -.34)]
        koc = np.nonzero((L.uv[:, 0] - .12) ** 2 + (x0[:, 1] + .15) ** 2 < .10 ** 2)[0]
        H_, K_ = [], []
        for f in range(n + 1):
            J.poza(**Jarpos_B(t0 + f / FPS))
            a, b = J.dlan(".L"), J.dlan(".R")
            H_.append([a + V((0, .04, 0)), a - V((0, .04, 0)), b + V((0, .04, 0)), b - V((0, .04, 0))])
            K_.append(x0[koc] - np.array([tah_B(t0 + f / FPS), 0, 0]) + np.array([0, 0, 0]))
        H_, K_ = np.array(H_), np.array(K_)
        naj = lambda t: min(1, max(0, (t - t0) / .35))
        vrz = lambda t: (np.r_[rada, koc], np.r_[x0[rada] * (1 - naj(t)) + lin(H_, t0, t) * naj(t), lin(K_, t0, t)])
        X = L.sim(x0, t0, n, vrz, lambda t: POSTEL, drag=3, mu=.25)
        np.save(OUT + "/sim_B.npy", X)
    if not jen or "C" in jen:
        t0, d = SIM_T["C"]
        n = int(d * FPS)
        L = NOVE.L
        u, v = (L.uv[:, 0] + .9) / 1.8, L.uv[:, 1]
        H_ = []
        for f in range(n + 1):
            J.poza(**Jarpos_C(t0 + f / FPS))
            a, b = J.dlan(".L"), J.dlan(".R")
            H_.append([a + V((0, .05, 0)), a - V((0, .05, 0)), b + V((0, .05, 0)), b - V((0, .05, 0))])
        H_ = np.array(H_)
        x0 = np.stack([H_[0][0][0] + .10 * u + .11 * np.abs(((u * 7) % 2) - 1), v * .8, H_[0][0][2] - .02 - .42 * u ** .8 + .02 * np.sin(v * 9)], 1)
        blizko = [int(np.argmin((L.uv[:, 0] + .9) ** 2 + (L.uv[:, 1] - y) ** 2)) for y in (.39, .29, -.33, -.43)]
        daleko = np.nonzero((u > .999) & (np.abs(np.abs(v) - .9) < .19))[0]
        Dp = x0[daleko]

        def pin(t):
            q = lin(H_, t0, t)
            if t < 12.62:                                     # švih: vzdálený lem letí obloukem přes postel, pak už jen padá
                w = k(t, (11.72, 0.), (12.62, 1.))
                ce = np.stack([np.full(len(daleko), .93), v[daleko] * 1.0, np.full(len(daleko), 1.38)], 1)
                p_ = Dp * (1 - w) + ce * w
                p_[:, 2] += .95 * 4 * w * (1 - w) * .55
                return np.r_[blizko, daleko], np.r_[q, p_]
            if t < 13.55:
                return np.array(blizko), q
            return np.array([], int), np.zeros((0, 3))
        K = KOC_C
        koule = [("sph", K + V((0, .03, .13)), .125), ("sph", K + V((0, -.03, .24)), .10), ("sph", K + V((0, -.06, .37)), .125), ("cap", K + V((.07, -.05, .45)), K + V((.115, -.05, .60)), .036), ("cap", K + V((-.07, -.05, .45)), K + V((-.115, -.05, .60)), .036)]
        X = L.sim(x0, t0, n, pin, lambda t: POSTEL + koule, drag=7, mu=.5)
        np.save(OUT + "/sim_C.npy", X)
        # po zvednutí kocoura si látka lehne na matraci
        y = L.sim(X[-1], 0, 30, lambda t: (np.array([], int), np.zeros((0, 3))), lambda t: POSTEL, drag=5, mu=.6)
        np.save(OUT + "/sim_C2.npy", y[-1])
    if not jen or "D" in jen:
        t0, d = SIM_T["D"]
        n = int(d * FPS)
        L = NOVE.L
        x0 = na_posteli(NOVE, dx=-.35, dy=.0, vrasky=.003)
        H_, K_, C_ = [], [], []
        for f in range(n + 1):
            t = t0 + f / FPS
            J.poza(**Jarpos_D(t))
            a, b = J.dlan(".L"), J.dlan(".R")
            b = V(b).lerp(V(a) - V((0, .13, 0)), k(t, (28.2, 0.), (28.5, 1.), (35.0, 1.), (35.85, 0.)))      # když pravá gestikuluje, látku drží levá
            H_.append([a + V((0, .05, 0)), a - V((0, .05, 0)), b + V((0, .05, 0)), b - V((0, .05, 0))])
            Kocour_D(min(t, T_PUST))
            bpy.context.view_layer.update()
            hm = A.arm.matrix_world @ A.P["head"].matrix @ A.rest_inv @ V((0, -.222, .352))
            px = .50 - tahy(t)[1] - .30
            K_.append([hm + V((0, .03, 0)), hm, hm - V((0, .03, 0)), V((px, -.08 + .046, TOP + .15)), V((px, -.08 - .046, TOP + .15))])
            C_.append([J.pos["hips"], J.pos["neck"], J.bod("head", (0, .02, 1.68)), J.pos["thigh.L"], J.pos["shin.L"], J.pos["foot.L"], J.pos["thigh.R"], J.pos["shin.R"], J.pos["foot.R"]])
        H_, K_, C_ = np.array(H_), np.array(K_), np.array(C_)
        u, v = L.uv[:, 0], L.uv[:, 1]
        ruk = [int(np.argmin((u + .44) ** 2 + (v - y) ** 2)) for y in (.14, .06, -.20, -.28)]
        # kde na látce drží kocour: podle délky mezi rukama a tlamou, aby byla napnutá, ale ne přetržená
        kus = [int(np.argmin((u - .86) ** 2 + (v + .08 - y) ** 2)) for y in (.06, 0, -.06)] + [int(np.argmin((u - .70) ** 2 + (v + .08 - y) ** 2)) for y in (.05, -.05)]
        print("LATKA delka", float(u[kus[1]] - u[ruk[0]]), "tlama-tlapky", float(np.linalg.norm(K_[60][1] - K_[60][3])), "vzdalenost ruce-tlama", [round(float(np.linalg.norm(K_[i][1] - H_[i][:].mean(0))), 2) for i in range(0, n, 40)])

        def pin(t):
            naj = min(1, (t - t0) / .2)
            na2 = min(1, (t - t0) / .5)
            q = lin(H_, t0, t)
            idx, pos = list(ruk), [x0[ruk] * (1 - naj) + q * naj]
            if t > T_PUST + .25:
                idx, pos = ruk[:2], [q[:2]]
            if t > T_PUST + .75:
                idx, pos = [], [np.zeros((0, 3))]
            if t < T_PUST:
                idx = idx + kus
                pos.append(x0[kus] * (1 - na2) + lin(K_, t0, t) * na2)
            return np.array(idx, int), np.concatenate(pos)

        def kol(t):
            c = lin(C_, t0, t)
            z = [("cap", c[0], c[1], .15), ("sph", c[2], .165), ("cap", c[3], c[4], .085), ("cap", c[4], c[5], .07), ("cap", c[6], c[7], .085), ("cap", c[7], c[8], .07)]
            return POSTEL + z
        X = L.sim(x0, t0, n, pin, kol, drag=3.2, mu=.4, it=5, zahrat=6)
        np.save(OUT + "/sim_D.npy", X)


A.rest_inv = A.arm.data.bones["head"].matrix_local.inverted()


def renderuj(nastav, part, parts):
    """Vyrenderuje každý parts-tý snímek od part; hotové snímky přeskočí."""
    r.resolution_percentage = int(os.environ.get("SCALE", 60))
    sc.cycles.samples = int(os.environ.get("SPP", sc.cycles.samples))
    st = os.environ.get("ST")
    cas = [float(x) for x in st.split(",")] if st else [f / FPS for f in range(int(KONEC * FPS))]
    for i, t in list(enumerate(cas))[part::parts]:
        r.filepath = f"{OUT}/st_{t:06.2f}.png" if st else f"{OUT}/snimky/{i:04d}.png"
        if st or not os.path.exists(r.filepath):
            nastav(t)
            bpy.context.view_layer.update()
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["nic"]
    if argv[0] == "sim":
        simuluj(argv[1:])
    elif argv[0] == "render":
        for n in ("B", "C", "C2", "D"):
            SIM[n] = np.load(f"{OUT}/sim_{n}.npy")
        renderuj(nastav, int(argv[1]), int(argv[2]))
