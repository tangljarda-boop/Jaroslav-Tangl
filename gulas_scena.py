"""
„Guláš od Ježíška“ – YouTube Short 9:16, 60 s, 24 sn./s. Kubmod (kluk), Marmodl (máma a vypravěčka), Jar (táta), Arnymod v misce na kolečkách, vánoční kapr a brambora Franta.

Spuštění:  blender -b --factory-startup -P gulas_scena.py -- render 0 4       vyrenderuje každý 4. snímek od 0. (díly lze pustit souběžně)
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56 (procenta z 1080×1920)
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gulas_svet import *          # noqa: E402,F403 – prosklený byt, město, herci, rekvizity
from mathutils.bvhtree import BVHTree      # noqa: E402

# začátky vět; M = Marmodl (vypravěčka), K = Kubmod, J = Jar (i dopis)
ZAC = [.12, 5.45, 7.75, 11.2, 13.15, 14.25, 15.6, 16.75, 19.1, 20.55, 26.2, 33.5, 39.3, 42.0, 47.5, 52.55, 55.35]
KDO = "MMKMKKKMKMJMKMMKJ"
MLUVI = {"K": (2, 4, 5, 6, 8, 12, 15), "M": (14,), "J": (16,)}     # komu se při které větě hýbe pusa
C2, C3, C3B, C3C, C4, C4B, C4C, C4D, C4E, C5, C5B = 3.25, 5.45, 8.70, 9.72, 11.15, 13.02, 14.12, 14.92, 15.52, 16.65, 18.32
C6, C6B, C7, C7B, C7C, C7D, C8, C8B, C8C, C9, C9B = 20.45, 22.35, 26.08, 27.35, 30.35, 31.22, 33.35, 36.40, 38.20, 39.22, 40.34
C10, C10B, C11, C11B, C12, C13, C14 = 42.0, 44.32, 47.4, 49.2, 52.3, 55.1, 57.55
T_TEL, T_TELX, T_ROB, T_ROBX, T_GUL1 = 1.70, 2.06, 2.46, 2.84, 3.97      # telefon a robot v bublině a kdy z ní letí ven; první guláš
T_LOM, T_NEON, T_CELO, T_CAK = 10.34, 14.88, 18.62, 20.10      # zlomená tuha; neon hospody; samolepka na čelo; hvězda letí do objektivu


def nacti_usta():
    u = {c: np.zeros(int(KONEC * FPS) + 2) for c in "KMJ"}
    for c, vety in MLUVI.items():
        for i in vety:
            a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/gulas_hlas/L{i:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
            e = np.sqrt(np.convolve(a ** 2, np.ones(120) / 120, "same"))[::100]
            n0 = round(ZAC[i] * FPS)
            e = np.minimum(1, e / max(np.sort(e)[int(.9 * len(e))], 1e-6))
            u[c][n0:n0 + len(e)] = np.maximum(u[c][n0:n0 + len(e)], e[:len(u[c]) - n0])
    return u


USTA = nacti_usta()
MIRY.update({J: (.94, .12, .93, .31), M: (.89, .12, .90, .31), K: (.546, .069, .525, .225)})
BAM = {J: Bambule(CEP_J), M: Bambule(CEP_M)}
SANT = Bambule(SANTA)


# ============================================================================ pomůcky
def usta(t, c):
    return float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))


def w(t, t0, t1, a=.22, b=.26):
    """Náběh a doznění: 0 → 1 mezi t0 a t0+a, zpět od t1."""
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def tvar(t, c, usm=.6, **kw):
    """Obličej: pusa podle hlasu, úsměv ustupuje slabikám."""
    u = usta(t, c)
    d = dict(Usmev=usm * (1 - .5 * u), Udiv=.8 * u, OboNahoru=.2 + .35 * u)
    d.update(kw)
    return d


def pop(t, t0, t1=1e9):
    """Vyskočení věci: 0 → 1 s malým přeskokem v t0, v t1 zase zmizí."""
    return float(k(t, (t0, 0.), (t0 + .14, 1.14, "o"), (t0 + .24, 1.), (t1, 1.), (t1 + .09, 0., "i")))


def zv(*s):
    return Matrix.Diagonal((*(s if len(s) == 3 else s * 3), 1))


def R4(rz=0, rx=0, ry=0):
    return (Rz(rz) @ Rx(rx) @ Ry(ry)).to_4x4()


def prostor(x, y, yaw):
    """Bod a směr v prostoru těla → svět."""
    return lambda *p: tuple(tel(x, y, yaw, p)), lambda *v: tuple(Rz(yaw) @ V(v))


def na_tvar(poz, cil, e, barva="#FFCB96"):
    L_TVAR.location, L_TVAR.data.energy, L_TVAR.data.color = poz, e, srgb(barva)[:3]
    L_TVAR.rotation_euler = (V(cil) - V(poz)).to_track_quat("-Z", "Y").to_euler()


def zlata(poz, e):
    L_ZLATA.location, L_ZLATA.data.energy = poz, e


def ukazovacek(q, s, u):
    """u=1 nechá ukazováček natažený, i když je ruka v pěst."""
    for i, v in ((1, .8), (2, .9), (3, .55)):
        q.P[f"ukazovak{i}.{s}"].constraints[0].influence = v * (1 - u)


def hraj(q, poza, t):
    """Postava v čase t: poza(t) vrací slovník; bambule čepice dobíhá za hlavou."""
    def p(t):
        d = dict(poza(t))
        pr = d.pop("prst", ("L", 0))
        for s in "LR":
            ukazovacek(q, s, pr[1] if s == pr[0] else 0)
        q.poza(**d)
    c = BAM.get(q)
    if c:
        p(t - .10)
        w0 = q.bod("head", c.q)
        p(t)
        c.set(q.G["head"].transposed() @ (w0 - q.bod("head", c.q)) * 1.15)
    else:
        p(t)


def kocour(poza, t):
    a, b = poza(t - .10), poza(t)
    A.poza(**b)
    SANT.set(A.M.transposed() @ (V(a["kde"]) - V(b["kde"])) * .5)


def cici(kde, yaw, t, **kw):
    """Sedící kocour, klidný ocas."""
    d = dict(kde=kde, yaw=yaw, akce=("Sed", 60), mavni=(7, t * 3), Zornice=.6, Usmev=.5)
    d.update(kw)
    return d


def kluk(x, y, yaw=0, z=0., **kw):
    """Kubmod stojí (z = výška podložky)."""
    b, n = prostor(x, y, yaw)
    d = stoj(K, x, y, yaw, hip=(x, y, .540 + z), L=b(.215, -.05, .530 + z), R=b(-.215, -.05, .530 + z), fL=(*b(.085, -.012, .069 + z), yaw + 10, 0), fR=(*b(-.085, .012, .069 + z), yaw - 10, 0))
    d.update(kw)
    return d


def sedi(q, x, t, y=.13, zz=None, **kw):
    """Dospělý sedí na gauči, ruce na stehnech."""
    zz = SED + .088 if zz is None else zz
    d = dict(hip=(x, y, zz), yaw=0, pitch=-3, bend=5 + .5 * math.sin(t * 1.9 + x * 5), twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=(x + .15, y - .30, zz + .115), R=(x - .15, y - .30, zz + .115), Ld=(-.25, -.9, -.25), Rd=(.25, -.9, -.25),
             Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=(.8, .3, -.6), Rpole=(-.8, .3, -.6), pest=(20, 20), fL=(x + .12, y - .50, .12, 9, 0), fR=(x - .12, y - .48, .12, -9, 0))
    d.update(kw)
    return d


def na_kosti(q, b="head"):
    """Klidové souřadnice kostry → svět, pro věci nasazené na kost."""
    return T(*q.pos[b]) @ q.G[b].to_4x4() @ T(*(-q.hd[b]))


def na_kocce(b="head"):
    bpy.context.view_layer.update()
    return A.arm.matrix_world @ A.P[b].matrix @ A.arm.data.bones[b].matrix_local.inverted()


def telo_bvh(*objs):
    vs, fs = [], []
    for o in objs:
        n = len(vs)
        vs += [v.co.copy() for v in o.data.vertices]
        fs += [[i + n for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)


def nalep(bvh, x, z, otoc=0, y0=-1.):
    """Matice samolepky (líc −Y) přilepené na povrch v klidové póze, paprskem zepředu."""
    h, n, *_ = bvh.ray_cast(V((x, y0, z)), V((0, 1, 0)))
    n = n if n.y < 0 else -n
    return T(*(h + n * .004)) @ V((0, -1, 0)).rotation_difference(n).to_matrix().to_4x4() @ Ry(otoc).to_4x4()


B_J, B_K, B_A = telo_bvh(J.body, J.face), telo_bvh(K.body, K.face), telo_bvh(A.body, A.face)
KLON = {}


def klon(o, i):
    """Další kus téže rekvizity (vytvoří se jednou a dál se jen umisťuje)."""
    if (o.name, i) not in KLON:
        d = o.copy()
        sc.collection.objects.link(d)
        KLON[o.name, i] = d
        REKV.append(d)
    return KLON[o.name, i]


def bublina(kde, t, u, obsah=(), mer=1., zare_=0., nit=((.15, -.42), (.20, -.53)), tecky=0.):
    """Bílá myšlenková bublina otočená ke kameře (volat po kamera()); obsah = [(objekt, měřítko, (x, z), náklon ke kameře, natočení)]."""
    d = kam.location - V(kde)
    B = T(*kde) @ Rz(math.degrees(math.atan2(d.x, -d.y))).to_4x4() @ zv(max(u, 1e-3) * mer)
    BUB.matrix_world = B @ T(0, 0, .008 * math.sin(t * 2.3)) @ zv(1 + .010 * math.sin(t * 3.1), 1, 1 - .010 * math.sin(t * 3.1))
    out = [BUB, *BUBK]
    for o, (x, zz) in zip(BUBK, nit):
        o.matrix_world = B @ T(x, .05, zz + .006 * math.sin(t * 2.3 + x * 20))
    if zare_ > .01:
        PAPR.matrix_world = B @ T(0, .070, .01) @ Ry(t * 22).to_4x4() @ zv(zare_)
        out.append(PAPR)
    for o, m, (x, zz), kl, ot in obsah:
        if m > .01:
            o.matrix_world = B @ T(x, -.10, zz) @ R4(ot, kl) @ zv(m)
            out.append(o)
    if tecky > .01:
        for i, o in enumerate(TECKY):
            f = max(0, math.sin(t * 7 - i * .9))
            o.matrix_world = B @ T(-.11 + .11 * i, .03, .03 * f) @ zv(tecky * (.8 + .5 * f))
        out += TECKY
    return out


def gulas_v_bubline(t, m, x=0., zz=-.06):
    """Hrnec s párou do bubliny."""
    return [(HRNEC, 1.28 * m, (x, zz - .07), 27, 8 * math.sin(t * 1.3))] + [(o, (.9 + .25 * math.sin(t * 2.4 + 2 * i)) * m, (x - .07 + .07 * i, zz + .10), 0, 40 * i) for i, o in enumerate(PARA_S)]


def jiskry(t, t0, kde, n=40, v=1.2, dol=.8, r_=.010, g=-2., i0=0):
    """Rozprsk zlatých jisker: vrací (body, poloměry)."""
    q = j0[i0:i0 + n]
    u = t - t0
    if not 0 <= u < dol * 1.3:
        return np.zeros((0, 3)), np.zeros(0)
    a, e = q[:, 0] * 6.283, (q[:, 1] - .3) * 2.2
    s = v * (.35 + .65 * q[:, 2])
    P_ = np.stack([np.cos(a) * np.cos(e) * s, np.sin(a) * np.cos(e) * s, np.sin(e) * s], 1) * (1 - np.exp(-2.2 * u)) / 2.2 + np.array(kde)
    P_[:, 2] += .5 * g * u * u
    return P_, r_ * (.5 + q[:, 3]) * np.clip(1 - u / (dol * (.6 + .7 * q[:, 4])), 0, 1)


def dej_jiskry(*L_):
    """Složí skupiny jisker do jednoho roje."""
    JISK.set(np.concatenate([a for a, _ in L_]) if L_ else np.zeros((0, 3)), np.concatenate([b for _, b in L_]) if L_ else np.zeros(0))
    return [JISK]


def blik(t, t0):
    """Rozsvícení neonu: zabliká a chytne."""
    return float(k(t, (t0, 0.), (t0 + .02, 1., "h"), (t0 + .02, 1.), (t0 + .08, .15, "l"), (t0 + .13, 1., "l"), (t0 + .19, .3, "l"), (t0 + .25, 1.1, "l"), (t0 + .6, 1.)))


def okoli(t):
    """Co žije pořád: sníh venku, neony, plamínky."""
    snezi(t)
    g = blik(t, T_NEON)
    S_GUL.default_value, Z_GUL[1].default_value = .012 + 1.15 * g, .34 * g
    bsdf(OKNA_G).inputs["Emission Strength"].default_value = 1.8 * g
    S_HV.default_value, S_OC.default_value, S_ZHV.default_value = 1.9, 1.8 + .15 * math.sin(t * 5), .22
    a, b = blik(t, 47.68), blik(t, 48.50)
    S_ST.default_value, S_VE.default_value, S_ZST.default_value = .03 + 1.7 * a, .03 + 1.25 * b, .24 * a
    D_ST[0].default_value, D_ST[1].default_value = 2.6 * a, 2.2 * b
    for v, kolik, zdroj in ODRAZY:
        v.default_value = zdroj.default_value * kolik
    KAUST_W.default_value = t * .35


def zavoj(z_, kde, r_, sila, W_=0.):
    """Umístí závoj (pára, záře, mlha) čelem ke kameře."""
    o, s, wv = z_
    d = kam.location - V(kde)
    o.matrix_world = T(*kde) @ Rz(math.degrees(math.atan2(d.x, -d.y))).to_4x4() @ zv(*(r_ if isinstance(r_, tuple) else (r_, 1, r_)))
    s.default_value, wv.default_value = sila, W_
    o.hide_render = sila < .003


# rozestavění gauče se občas odklidí kameře z cesty
GAUC = [O[n] for n in ("O_gauc", "O_sedaky", "O_polstare")]


def odklid(*jmena):
    strom()
    for o in BYT:
        o.hide_render = False
    for n in jmena:
        for o in (GAUC if n == "gauc" else [O[n]]):
            o.hide_render = True


# ============================================================================ 1) telefon ani robota
def Z1(t):
    jeviste((K, A))
    odklid("O_stolek", "K_stolicka")
    zona("O")
    x, y = -.40, -1.55
    kamera(k(t, (-.1, (-.50, -4.42, 1.08)), (C2, (-.22, -4.10, 1.12), "l")), k(t, (0, (-.06, -1.55, 1.16)), (C2, (-.10, -1.55, 1.18))), 52, ruka=.003, t=t)
    ne = w(t, T_TEL + .22, T_TEL + .75, .10, .14) + w(t, T_ROB + .16, C2, .10, .14)

    def poza(t):
        b, n = prostor(x, y, -4)
        d = kluk(x, y, -4, KOB)
        m1, m2 = w(t, T_TEL + .20, T_TELX + .30, .14, .22), w(t, T_ROB + .12, C2, .12, .2)
        kyv = math.sin(t * 17)
        d["R"], d["Rd"], d["Rp"] = tuple(V(b(-.215, -.05, .53 + KOB)).lerp(V(b(-.30 + .05 * kyv * m1, -.17, .92 + KOB)), m1)), tuple(V((0, 0, -1)).lerp(V(n(.25 * kyv, -.2, 1)), m1)), n(.2, -1, 0) if m1 > .3 else None
        d["L"], d["Ld"], d["Lp"] = tuple(V(b(.215, -.05, .53 + KOB)).lerp(V(b(.30 + .05 * kyv * m2, -.17, .92 + KOB)), m2)), tuple(V((0, 0, -1)).lerp(V(n(.25 * kyv, -.2, 1)), m2)), n(-.2, -1, 0) if m2 > .3 else None
        d["pest"] = (24 - 22 * m2, 24 - 22 * m1)
        d["hlava"] = (12 * w(t, -1, T_TEL + .1) + 15 * math.sin(t * 14) * ne, float(k(t, (0, -16.), (T_TEL + .1, -16.), (T_TEL + .3, -4.), (T_ROB, -12.), (T_ROB + .25, -3.))))
        d["bend"] = 2 - 4 * ne
        d.update(Usmev=.7 - 1.1 * ne, OboNahoru=.8 * (1 - ne), OboDolu=.8 * ne, Soustredeni=.35 * ne, Udiv=.10, Mrk=mrk(t, .9, 2.35), PohledL=0)
        return d
    hraj(K, poza, t)
    # telefon padne Arnymu do misky, robot letí do objektivu
    ax = float(k(t, (-.2, .95), (.95, .25, "o"), (2.60, .25), (3.3, .48, "o")))
    rek = miska((ax, -1.86, KOB), -90, -(ax - 1.1) * 1.)
    dop = w(t, 2.60, 2.75, .05, .3)
    kocour(lambda t: cici((ax, -1.86, KOB + .108 - .012 * dop), -28, t, krk=(-14, float(k(t, (0, -22.), (T_TELX, -24.), (2.55, -10.), (2.72, 26.), (3.2, 10.))), 0), usi=22 * dop, Zornice=.75 + .25 * dop, Usmev=.6 * (1 - dop), Udiv=.9 * dop), t)
    kb = V((x + .20, y - .02, 1.83))
    b1, b2 = pop(t, T_TEL, T_TELX), pop(t, T_ROB, T_ROBX)
    nad = puls(t, T_TELX - .10, .10, 0, .16) + puls(t, T_ROBX - .10, .10, 0, .16)
    ob = [(TEL, 1.75 * b1 * (t < T_TELX), (0, .0), 0, 12 * math.sin(t * 3)), (ROB, 1.95 * b2 * (t < T_ROBX), (0, -.02), 0, 20 * math.sin(t * 2.4))]
    kr = pop(t, T_TEL + .24) * (t < T_TELX) + pop(t, T_ROB + .24) * (t < T_ROBX)
    rek += bublina(kb, t, float(k(t, (-.2, .2), (.16, 1.08, "o"), (.30, 1.))) * (1 + .10 * nad), ob, 1.06, nit=((-.10, -.42), (-.14, -.53)), tecky=w(t, .20, T_TEL - .12, .12, .10) + w(t, T_TELX + .10, T_ROB - .14, .08, .08))
    if kr > .01:
        KRIZ.matrix_world = BUB.matrix_world @ T(0, -.30, .0) @ zv(kr * .95)
        rek.append(KRIZ)
    if T_TELX <= t:
        p0 = kb + V((.05, -.12, .05))
        if t < 2.60:
            TEL.matrix_world = T(*oblouk(t, T_TELX, 2.60, p0, (ax + .06, -2.00, .40))) @ R4(20, (t - T_TELX) * 560) @ zv(1.25)
        else:
            TEL.matrix_world = T(ax + .10, -2.01, .375 + .05 * abs(math.sin((t - 2.6) * 11)) * math.exp(-5 * (t - 2.6))) @ R4(24, 0, 24) @ zv(1.25)
        rek.append(TEL)
    if T_ROBX <= t:
        u = min(1, (t - T_ROBX) / (C2 - T_ROBX))
        ROB.matrix_world = T(*(kb + V((0, -.12, 0))).lerp(kam.location + V((.02, .34, -.03)), u ** 1.6)) @ R4(300 * u, 200 * u) @ zv(1.9 - .5 * u)
        rek.append(ROB)
    ukaz(rek)
    na_tvar((-.75, -3.2, 1.35), (x, y, .98), 9)


def kamera_list(pos, X, bod, fov):
    """Kamera nad papírem: horní okraj listu je v obraze nahoře."""
    c = X @ V(bod)
    zz = (V(pos) - c).normalized()
    y = X.to_3x3().normalized().col[1]
    y = (y - zz * y.dot(zz)).normalized()
    kam.location, kam.rotation_euler = V(pos), Matrix((y.cross(zz), y, zz)).transposed().to_euler()
    kam.data.angle_y = rad(fov)


def ukaz(L_):
    for o in L_:
        getattr(o, "o", o).hide_render = False                 # roj jisker či konfet: jeho síť


# ============================================================================ 2) přál si… guláš
def Z2(t):
    jeviste((K,))
    odklid("O_stolek", "K_stolicka")
    zona("O", VYPLN=30)
    x, y = -.30, -1.55
    g = pop(t, T_GUL1)
    kamera(k(t, (C2, (-.36, -3.75, 1.30)), (T_GUL1, (-.33, -3.45, 1.36), "l"), (T_GUL1 + .35, (-.31, -3.38, 1.40), "o"), (C3, (-.29, -3.18, 1.42), "l")), k(t, (C2, (-.29, y, 1.36)), (T_GUL1 + .3, (-.29, y, 1.43))), 46, ruka=.002, t=t)

    def poza(t):
        b, n = prostor(x, y, 0)
        u = w(t, 3.5, 9, .4)
        v = w(t, T_GUL1, 9, .18)
        d = kluk(x, y, 0, KOB, bend=2 - 5 * v, tilt=7 * u - 3 * v, hlava=(0, -5 - 13 * v))
        d["L"], d["R"] = tuple(V(b(.215, -.05, .53 + KOB)).lerp(V(b(.032, -.19, .845 + KOB)), u)), tuple(V(b(-.215, -.05, .53 + KOB)).lerp(V(b(-.032, -.19, .845 + KOB)), u))
        d["Ld"], d["Rd"] = tuple(V((0, 0, -1)).lerp(V(n(-.12, -.1, 1)), u)), tuple(V((0, 0, -1)).lerp(V(n(.12, -.1, 1)), u))
        if u > .3:
            d.update(Lp=n(-1, 0, 0), Rp=n(1, 0, 0), pest=(6, 6))
        d.update(Usmev=.45 + .55 * v, Mrk=max(.95 * w(t, 3.35, T_GUL1 - .12, .16, .10), mrk(t, 4.9)), OboNahoru=.4 + .5 * v, Udiv=.42 * puls(t, T_GUL1, .1, .3, .5) + .10 * v)
        return d
    hraj(K, poza, t)
    kb = V((x - .02, y - .02, 1.76))
    rek = bublina(kb, t, 1 + .10 * puls(t, T_GUL1 - .04, .08, .02, .2), gulas_v_bubline(t, g), 1.02, zare_=1.05 * g, tecky=w(t, C2, T_GUL1 - .12, .02, .08))
    rek += dej_jiskry(jiskry(t, T_GUL1, kb + V((0, -.2, 0)), 70, 1.5, .9, .011))
    ukaz(rek)
    na_tvar((-.65, -2.9, 1.25), (x, y, .98), 5 + 2 * g)
    zlata(kb + V((0, -.45, -.12)), 9 * g + 14 * puls(t, T_GUL1, .05, .03, .4))


# ============================================================================ 3) diktát pro Ježíška
XJ, XK3 = -1.04, -.36                                          # táta a kluk na gauči
LIST_C, LIST_A = V((XJ + .02, -.27, .80)), 38
PODL_O = obrys(Obj("R_podlozka").box((0, 0, -.008), (.40, .52, .012), DR2).box((0, .245, .004), (.12, .035, .014), CHR).done(.002), .003)
REKV.append(PODL_O)
RAD_X = (.62, .40, .46, .60, .56, .68)                         # délky řádků na dopise


def napsano(t):
    """Kolik řádků dopisu už stojí na papíře."""
    return float(k(t, (6.3, 1.0), (7.0, 2.0, "l"), (7.95, 2.0), (8.60, 3.0, "l"), (8.86, 3.0), (9.56, 4.0, "l"), (10.18, 4.0), (T_LOM, 4.40, "l"), (16.5, 5.0, "h"), (16.92, 5.0), (17.95, 6.0, "l")))


def hrot(rad, w_=.36, h_=.48):
    """Místo na papíře, kde se právě píše (rad = napsané řádky)."""
    i = min(5, int(rad))
    u = min(1., rad - i)
    return V((-w_ / 2 + .045 + u * RAD_X[i] * w_ * .92, h_ / 2 - (i + .74) * h_ / 6 + .016 * math.sin(u * 38), 0))


def dopis_matice():
    return T(*LIST_C) @ R4(180, LIST_A) @ zv(.86)


def tuzka_na(X, bod, smer=(.42, -.38, .82), delka=.86):
    """Tužka hrotem na papíře; vrací úchop a směr."""
    a = (X.to_3x3().normalized() @ V(smer)).normalized()
    p = X @ bod
    TUZKA.matrix_world = SPICKA.matrix_world = T(*p) @ a.to_track_quat("Z", "Y").to_matrix().to_4x4() @ zv(delka)
    return p + a * .125 * delka, a


def tata_pise(t, **kw):
    """Táta na gauči píše na podložku; hodnoty kw mají přednost."""
    X = dopis_matice()
    Xr = X.to_3x3().normalized()
    g, a = tuzka_na(X, hrot(napsano(t)) if t < T_LOM + .02 or t >= C5 else hrot(4.40) + V((0, 0, .03 * w(t, T_LOM, 99, .1))))
    zap = g + V((-.045, .075, -.045))
    d = sedi(J, XJ, t, bend=13, hlava=(0, 0), R=tuple(zap), Rd=tuple((g - zap).normalized()), Rp=(.75, .1, -.65), Rpole=(-.9, .25, -.5), L=tuple(X @ V((-.300, -.10, -.085))), Ld=tuple(Xr @ V((1, .12, -.02))), Lp=tuple(Xr @ V((0, 0, 1))), Lpole=(.9, .25, -.6), pest=(2, 58), look=tuple(X @ V((0, .30, 0))))
    d.update(OboNahoru=.25, Usmev=.35, Mrk=mrk(t, 6.0, 8.1, 9.95))
    d.update(kw)
    return d


def dikt(t):
    """Kluk stojí na gauči jako ředitel zeměkoule."""
    x, y, z_ = XK3, .05, SED - .012
    b, n = prostor(x, y, -26)
    ho = max(0, math.sin((t - 6.2) * 5.2)) * w(t, 6.2, 7.5, .1, .1)      # pohupuje se na špičkách
    d = kluk(x, y, -26, z_, hip=(x, y, .540 + z_ + .028 * ho))
    d["fL"], d["fR"] = (*b(.085, -.012, .069 + z_ + .028 * ho), -16, 22 * ho), (*b(-.085, .012, .069 + z_ + .028 * ho), -36, 22 * ho)
    zad = w(t, 5.9, 7.45, .22, .16)                            # ruce za zády
    pe = w(t, 5.45, 5.75, .10, .16)                            # odkašle si do pěsti
    pr = max(w(t, 7.70, 8.75, .12, .2), .0)                    # vztyčený prst
    vel = w(t, 9.78, 11.2, .30)                                # rozmáchlé „A guláš!“
    L0, R0 = V(b(.215, -.05, .53 + z_)), V(b(-.215, -.05, .53 + z_))
    L_ = L0.lerp(V(b(.06, .17, .60 + z_)), zad).lerp(V(b(.36, -.13, 1.02 + z_)), vel)
    R_ = R0.lerp(V(b(-.06, .17, .60 + z_)), zad).lerp(V(b(-.03, -.20, .86 + z_)), pe).lerp(V(b(-.20, -.17, 1.10 + z_)), pr).lerp(V(b(-.36, -.13, 1.02 + z_)), vel)
    d["L"], d["R"] = tuple(L_), tuple(R_)
    d["Ld"] = tuple(V((0, 0, -1)).lerp(V(n(.5, -.35, .8)), vel))
    d["Rd"] = tuple(V((0, 0, -1)).lerp(V(n(.75, -.1, .6)), pe).lerp(V(n(.05, -.12, 1)), pr).lerp(V(n(-.5, -.35, .8)), vel))
    if vel > .4:
        d.update(Lp=n(0, -.5, 1), Rp=n(0, -.5, 1))
    elif pr > .4:
        d.update(Rp=n(.6, -.8, 0))
    d["Rpole"], d["Lpole"] = n(-.6, .5, -.6), n(.6, .5, -.6)
    d["pest"], d["prst"] = (24 - 20 * vel, 24 + 34 * max(pe, pr) - 20 * vel), ("R", pr)
    d["bend"], d["hlava"] = 2 - 6 * vel - 3 * zad, (float(k(t, (7.6, 14.), (7.8, 24.), (9.6, 10.), (9.9, 26.))), -6 - 12 * vel - 6 * zad)
    d.update(tvar(t, "K", .45 + .5 * vel, Mrk=mrk(t, 6.6, 8.5), OboNahoru=.55 + .4 * vel, OboDolu=.35 * zad))
    return d


def Z3(t):
    if C3B <= t < C3C:
        return Z3_dopis(t)
    jeviste((K, J, A))
    odklid("O_stolek", "K_stolicka")
    zona("O")
    kon = t >= C3C
    if kon:
        kamera(k(t, (C3C, (-.42, -2.35, 1.26)), (T_LOM, (-.46, -2.02, 1.30), "l"), (T_LOM + .12, (-.50, -1.98, 1.30)), (C4, (-.62, -1.88, 1.30), "l")), k(t, (C3C, (-.66, .05, 1.42)), (T_LOM + .1, (-.66, .05, 1.42)), (T_LOM + .5, (-.76, .05, 1.36)), (C4, (-.78, .05, 1.36))), 52, roll=dozniva(t, T_LOM, 1.2, 8, 9), ruka=.002, t=t)
    else:
        kamera(k(t, (C3, (-.30, -3.10, 1.18)), (C3B, (-.46, -2.72, 1.24), "l")), k(t, (C3, (-.66, .05, 1.22)), (C3B, (-.66, .05, 1.28))), 47, ruka=.003, t=t)
    hraj(K, dikt, t)
    ohl = w(t, 10.70, 99, .30)                                 # pomalé otočení ke klukovi a pak do kamery
    ka = w(t, 10.90, 99, .16)

    def tata(t):
        kou = V(K.bod("head", (0, -.1, 1.0)))
        cil = (dopis_matice() @ V((0, .30, 0))).lerp(kou, w(t, 7.62, 7.95, .14, .2) + ohl * (1 - ka)).lerp(kam.location, ka)
        cil = cil.lerp(V((-.55, -.9, .9)), puls(t, T_LOM + .06, .10, .12, .18))
        return tata_pise(t, look=tuple(cil), Usmev=.35 * (1 - ohl) - .15 * ohl, Udiv=.35 * puls(t, T_LOM, .05, .2, .2), OboNahoru=.25 + .6 * ohl, Mrk=max(mrk(t, 6.0, 8.1, 9.95), .35 * ohl))
    hraj(J, tata, t)
    X = dopis_matice()
    PODL_O.matrix_world, DOP_K.matrix_world = X, X @ T(0, 0, .003)
    PIS_K.default_value = napsano(t)
    prohni(DOP_K, .48, .004)
    rek = [PODL_O, DOP_K, TUZKA]
    if t < T_LOM:
        rek.append(SPICKA)
    elif t < T_LOM + .75:
        SPICKA.matrix_world = T(*oblouk(t, T_LOM, T_LOM + .75, X @ hrot(4.4), (-.10, -1.10, .30))) @ R4(0, 900 * (t - T_LOM)) @ zv(1.5)
        rek.append(SPICKA)
    kocour(lambda t: cici((-.70, .62, .868), -4, t, krk=(float(k(t, (5.4, -30.), (6.2, 24.), (7.7, 24.), (8., -30.), (9.8, 26.), (T_LOM, 26.), (T_LOM + .2, -24.))), 14, 0), mavni=(9, t * 2.6)), t)
    if kon:
        g = pop(t, 10.20)
        rek += bublina((XK3 - .20, .10, 2.06), t, pop(t, 9.80), gulas_v_bubline(t, g), .72, zare_=1.05 * g, nit=((.13, -.42), (.18, -.53)))
        zlata((XK3, -.45, 1.95), 7 * g)
    elif t > 7.6:
        rek += bublina((XK3 - .06, .10, 2.12), t, pop(t, 7.66), [(PECIVO, 1.75 * pop(t, 7.80), (0, 0), 16, 6 * math.sin(t * 2))], .84, nit=((.02, -.42), (.04, -.53)))
    ukaz(rek)
    na_tvar((-.10, -1.9, 1.55), (-.70, .05, 1.30), 12)


def Z3_dopis(t):
    """Tátovýma očima: tužka píše BRAMBORY."""
    jeviste((K, J))
    odklid("O_stolek", "K_stolicka")
    zona("O")
    hraj(K, dikt, t)
    hraj(J, lambda t: tata_pise(t), t)
    X = dopis_matice()
    PODL_O.matrix_world, DOP_K.matrix_world = X, X @ T(0, 0, .003)
    PIS_K.default_value = napsano(t)
    prohni(DOP_K, .48, .004)
    kamera_list(k(t, (C3B, (XJ + .20, -.08, 1.38)), (C3C, (XJ + .18, -.11, 1.33), "l")), X, k(t, (C3B, (.0, .02, 0)), (C3C, (.0, -.01, 0))), 47)
    ukaz([PODL_O, DOP_K, TUZKA, SPICKA])
    na_tvar((-.4, -.75, 1.5), tuple(LIST_C), 6)


# ============================================================================ 4) říkal to úplně všem
def pochod(t):
    """Ušlá dráha kluka podél skla."""
    return .95 * (t - C4) + .15


def Z4(t):
    jeviste((K, A))
    odklid("gauc", "O_stolek", "O_lampa", "K_stolicka")
    zona("O", KLIC=60, VYPLN=60, LAMPA=0, NEON=80)
    x0, y0 = 1.10, 1.45
    d = pochod(t)
    kx = x0 - d
    kamera((k(t, (C4, .62), (C4B, -.38, "l")), -.95, 1.02), (kx + .06 + .04 * (t - C4), y0, 1.22), 55, ruka=.003, t=t)
    dr = lambda s: (x0 - s, y0, -90.)
    hraj(K, lambda t: jdi(K, pochod(t), dr, delka=.60, opora=.55, zdvih=.14, houp=.014, mach=.17, sire=.06, bend=-4, hlava=(42, -8), pest=(50, 50), Usmev=1., OboNahoru=.6, Mrk=mrk(t, 12.0)), t)
    for s in "LR":
        ukazovacek(K, s, 0)
    kocour(lambda t: dict(kde=(kx + .50, y0 - .04, 0), yaw=-90, akce=("Walk", 1 + (pochod(t) / .34 * 24) % 24), krk=(30, -16, 0), mavni=(10, t * 6), Usmev=.8, Zornice=.5), t)
    g = 1.
    rek = bublina((kx + .02, y0, 1.74 + .012 * math.sin(d / .30 * 2 * math.pi)), t, 1, gulas_v_bubline(t, g), .92, zare_=1.05, nit=((.03, -.41), (.05, -.50)))
    ukaz(rek)
    na_tvar((kx - .9, -.2, 1.35), (kx, y0, 1.0), 24)
    zlata((kx, y0 - .5, 1.6), 5)


def Z4_kapr(t):
    """„Guláš.“ – kaprovi spadne kámen ze srdce."""
    jeviste((K,))
    odklid("gauc", "O_stolek", "O_lampa", "K_stolicka")
    zona("O", KLIC=50, VYPLN=60, LAMPA=0, NEON=70, STROM=30)
    vx, vy = .10, 1.32
    kamera(k(t, (C4B, (.02, -.62, 1.06)), (C4C, (.06, -.36, 1.02), "l")), (.12, 1.55, .86), 47, ruka=.002, t=t)
    VANA.matrix_world = VODA.matrix_world = T(vx, vy, 0)
    ul = w(t, 13.55, 99, .22)

    def poza(t):
        x, y = vx + .30, vy + .60
        b, n = prostor(x, y, -24)
        d = kluk(x, y, -24, .0, hip=(x - .02, y - .05, .53), bend=17, hlava=(-20, -9), L=(vx + .44, vy + .42, .66), R=(vx + .08, vy + .43, .66), Ld=(-.1, -.9, -.2), Rd=(.1, -.9, -.2), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=n(.8, .5, .2), Rpole=n(-.8, .5, .2), pest=(38, 38))
        d.update(tvar(t, "K", .8, Mrk=mrk(t, 13.75), OboNahoru=.7))
        return d
    hraj(K, poza, t)
    s_ = 1.75
    KAPR.poza(T(vx - .24, vy - .04, .545 - .312 * s_ + .05 * (1 - ul) + .012 * math.sin(t * 3)) @ R4(26, 0, 0) @ zv(s_), hlava=(20 * (1 - ul), 14 + 10 * (1 - ul) - 14 * ul, 8 * ul), telo=86, ohyb=8, faze=t * 6, pusa=.25 + .6 * puls(t, 13.5, .15, .2, .3), usmev=ul, look=(18 * (1 - ul), 10 * (1 - ul)), vicko=float(k(t, (13.35, .02), (13.62, .9), (13.95, .35))), oci=1.12 - .1 * ul, mav=.9 * puls(t, 13.6, .2, .3, .2), cepice=True)
    q = j0[:40]
    u = np.clip((t - 13.5) / .55, 0, 1)
    CAKY.set(np.stack([vx - .24 + .30 * np.cos(q[:, 0] * 6.28) * u * (.4 + q[:, 1]), vy - .04 + .20 * np.sin(q[:, 0] * 6.28) * u * (.4 + q[:, 1]), .55 + (.9 + .7 * q[:, 2]) * u * .55 - 4.9 * (u * .55) ** 2], 1), .010 * (.4 + q[:, 3]) * (0 < u < 1))
    ukaz([VANA, VODA, CAKY])
    KAUST.data.energy = 15                                     # 08 kaustiky: vlnky z vody běhají po klukovi, kaprovi i vaně
    KAUST.location = (vx + .16, vy - .50, 1.02)
    na_tvar((-.5, .1, 1.45), (.15, 1.6, .9), 9)


XS = -.62                                                      # okenní tabule, ve které kluk křičí


def Z4_sklo(t):
    """Zvenku přes sněžení: přitisknutý na sklo volá „Guláš!“ do celého města."""
    jeviste((K,))
    odklid("O_stolek", "K_stolicka", "gauc")
    strom(.38, -.55)
    g = blik(t, T_NEON)
    zona("O", KLIC=120, VYPLN=120, NEON=20, MESTO=26, STROM=0, LAMPA=30, STROP=90)
    y = 2.30
    kamera(k(t, (C4C, (XS + .10, 4.25, 1.10)), (C4D, (XS + .02, 3.80, 1.06), "l")), (XS, y, .93), 42, ruka=.003, t=t)

    def poza(t):
        b, n = prostor(XS, y, 180)
        v = w(t, 14.18, 99, .14)
        d = kluk(XS, y, 180, 0, bend=8 * v, hlava=(0, -8 * v))
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = tuple(V(b(sg * .215, -.05, .53)).lerp(V(b(sg * .125, -.185, .875)), v))
            d[s + "d"], d[s + "p"], d[s + "pole"] = n(-sg * .12, -.55, .8), n(-sg * 1, -.15, .0), n(sg * .9, .1, -.5)
        d["pest"] = (10, 10)
        u = usta(t, "K")
        d.update(Udiv=max(1. * u, .25 * v), Usmev=.25 * (1 - u), OboNahoru=.8, Mrk=.55 * w(t, 14.36, 14.95, .08, .1))
        return d
    hraj(K, poza, t)
    zavoj(DYCH, (XS, YG + .07, .955), .05 + .06 * w(t, 14.35, 99, .4), .26 * w(t, 14.35, 99, .3), t * .3)
    na_tvar((XS + .35, YG + 1.1, 1.35), (XS, y, .95), 24 + 16 * g, "#FFC9A0" if g < .2 else "#FF6A3C")


def Z4_neon(t):
    """Naproti se rozsvítí hospoda."""
    jeviste((K,))
    odklid("gauc", "O_stolek", "O_lampa", "K_stolicka")
    zona("O", KLIC=70, VYPLN=16, LAMPA=0, NEON=60)
    v = w(t, 15.02, 99, .14)
    kamera(k(t, (C4D, (-.70, .10, 1.60)), (C4E, (-.68, .34, 1.62), "l")), (-.40, HY, 1.3), 47, ruka=.003, t=t)

    def poza(t):
        b, n = prostor(XS, 2.15, 178)
        d = kluk(XS, 2.15, 178, 0, bend=-4 * v)
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = tuple(V(b(sg * .12, -.18, .87)).lerp(V(b(sg * .24, -.06, 1.20)), v))
            d[s + "d"], d[s + "p"], d[s + "pole"] = tuple(V(n(-sg * .1, -.4, .9)).lerp(V((0, 0, 1)), v)), n(0, -1, 0), n(sg * .9, .2, -.5)
        d["pest"] = (10 + 50 * v,) * 2
        d["hlava"] = (0, -8)
        return d
    hraj(K, poza, t)
    na_tvar((-.2, 1.0, 1.9), (XS, 2.1, 1.0), 6, "#FF8A50")


def Z4_sepot(t):
    """Šeptá to i Arnymu."""
    jeviste((K, A))
    odklid("gauc", "O_stolek", "O_lampa", "K_stolicka")
    zona("O", KLIC=22, VYPLN=40, LAMPA=0, NEON=110, STROP=30, MESTO=40)
    kamera(k(t, (C4E, (-.26, -.22, .62)), (C5, (-.22, -.04, .60), "l")), (-.20, 1.45, .585), 43, ruka=.002, t=t)
    leva = w(t, 15.55, 16.55, .14, .2)
    pr = w(t, 16.02, 99, .10)

    def poza(t):
        x, y = -.56, 1.52
        b, n = prostor(x, y, 62)
        d = kluk(x, y, 62, 0, hip=(x, y, .255), bend=20, side=-4, hlava=(4 - 10 * (1 - leva), 2), fL=(*b(.10, -.06, .069), 72, 0), fR=(*b(-.10, .10, .069), 52, 20), kolena=n(0, -1, .35), R=b(-.20, -.18, .24), Rd=n(.2, -.8, -.3))
        d["L"], d["Ld"], d["Lp"], d["Lpole"], d["pest"] = b(.115, -.21, .60), n(-.12, -.62, .75), n(-1, .1, 0), n(.8, .2, -.6), (8, 24)
        d.update(tvar(t, "K", .7, Mrk=mrk(t, 16.45), PohledP=.5, OboNahoru=.7))
        return d
    hraj(K, poza, t)
    rek = miska((-.02, 1.42, 0), -20)
    kocour(lambda t: cici((-.02, 1.42, .108), -14, t, krk=(8, -2 - 6 * pr, -8 + 8 * pr), usi=0, Zornice=.35 + .65 * pr, Udiv=.9 * puls(t, 16.02, .1, .25, .2), Usmev=.4 + .6 * w(t, 16.4, 99, .1)), t)
    ukaz(rek)
    na_tvar((-.55, .35, .95), (-.28, 1.45, .6), 5, "#FFB0A0")


# ============================================================================ 5) a samolepky
def Z5_dopis(t):
    """Tátovýma očima: další řádek na dopis a kluk ho hned oblepí."""
    jeviste((K, J))
    odklid("O_stolek", "K_stolicka")
    zona("O")
    X = dopis_matice()
    PODL_O.matrix_world, DOP_K.matrix_world = X, X @ T(0, 0, .003)
    PIS_K.default_value = napsano(t)
    prohni(DOP_K, .48, .004)
    hraj(J, lambda t: tata_pise(t, R=tuple(X @ V((.30, -.20, .10))), Rd=(.2, -.8, -.3)) if t > 18.0 else tata_pise(t), t)
    rek = [PODL_O, DOP_K] + ([TUZKA, SPICKA] if t <= 18.0 else [])
    nal = ((18.02, "hvezda", (.118, .118), 14), (18.12, "srdce", (.128, .030), -12), (18.21, "smajl", (.142, -.128), 10))

    def poza(t):
        x, y, zz = XJ + .40, -.02, SED - .012
        d = kluk(x, y, 0, zz, hip=(x, y + .02, .30 + zz), bend=24, side=-16, hlava=(-10, 20), fL=(x + .10, y + .26, .09 + zz, 6, 60), fR=(x - .10, y + .26, .09 + zz, -6, 60), kolena=(0, -1, -.5))
        lv = V((x - .10, y - .24, .62 + zz))
        for t0, _, (px, py), _ in nal:                         # ťap, ťap, ťap
            q = X @ V((px - .10, py + .02, .045))
            u = float(k(t, (t0 - .08, 0.), (t0, 1., "i"), (t0 + .03, 1.), (t0 + .08, 0.)))
            lv = lv.lerp(q, u)
        d.update(R=tuple(lv), Rd=(-.95, -.15, -.12), Rp=(0, -.3, -1), Rpole=(-.2, .5, .8), pest=(20, 6))
        return d
    hraj(K, poza, t)
    kamera_list(k(t, (C5, (XJ - .22, -.10, 1.38)), (17.95, (XJ - .21, -.12, 1.34), "l"), (18.24, (XJ - .20, -.13, 1.31), "o"), (C5B, (XJ - .20, -.13, 1.31))), X, k(t, (C5, (.0, -.02, 0)), (C5B, (.01, -.03, 0))), 47)
    for t0, n_, (px, py), ot in nal:
        if t >= t0:
            NAL[n_].matrix_world = X @ T(px, py, .009) @ R4(0, -90) @ Ry(ot).to_4x4() @ zv(1.0 + .35 * puls(t, t0, .01, .02, .10))
            rek.append(NAL[n_])
    ukaz(rek)
    na_tvar((-.4, -.75, 1.5), tuple(LIST_C), 6)


XK5 = -.60
CELO, LICE = nalep(B_J, .004, 1.738, 8), nalep(B_J, .078, 1.640, -14)
NA_SVETRU = [nalep(B_J, x_, z_, o_) for x_, z_, o_ in ((-.10, 1.34, 12), (.09, 1.18, -10), (.12, 1.40, 20))]
KOC_C = nalep(B_A, 0., .432, 0)


def Z5(t):
    """Hvězda na tátovo čelo, pak samolepky úplně všude a jedna do objektivu."""
    jeviste((K, J, A))
    odklid("O_stolek", "K_stolicka")
    zona("O")
    ex = w(t, 19.06, 99, .16)
    kamera(k(t, (C5B, (-.52, -2.02, 1.34)), (T_CELO, (-.62, -1.72, 1.36), "l"), (T_CELO + .10, (-.63, -1.66, 1.36), "o"), (19.06, (-.64, -1.64, 1.36), "l"), (19.32, (-.56, -2.42, 1.34), "o"), (C6, (-.50, -2.62, 1.34), "l")), k(t, (C5B, (-.82, .05, 1.36)), (19.06, (-.82, .05, 1.36)), (19.32, (-.76, .05, 1.36), "o")), 47, roll=dozniva(t, T_CELO, 1.5, 9, 10), ruka=.003, t=t)
    z_ = SED - .012
    skok = abs(math.sin((t - 19.10) * 5.4)) * w(t, 19.10, 20.35, .06, .1)

    def poza(t):
        x, y = XK5, .06
        b, n = prostor(x, y, -20)
        zz = z_ + .13 * skok
        pl = float(k(t, (C5B, 0.), (T_CELO - .16, -.35), (T_CELO, 1., "i"), (T_CELO + .10, 1.), (T_CELO + .36, 0.)))
        d = kluk(x, y, -20, zz, bend=2 + 6 * max(0, pl) - 5 * ex, hlava=(18 - 6 * ex, -4 - 8 * ex))
        cel = J.bod("head", (.02, -.205, 1.72))
        R_ = V(b(-.20, -.19, .82 + zz)).lerp(V(b(-.10, -.10, 1.05 + zz)), max(0, -pl)).lerp(cel + V((.075, -.045, -.035)), max(0, pl)).lerp(V(b(-.27, -.10, 1.18 + zz)), ex)
        L_ = V(b(.16, -.20, .78 + zz)).lerp(V(b(.27, -.10, 1.18 + zz)), ex)
        d.update(R=tuple(R_), L=tuple(L_), Rd=tuple(V(n(-.5, -.5, .5)).lerp(V((-.9, .25, .25)), max(0, pl)).lerp(V(n(-.2, 0, 1)), ex)), Ld=tuple(V(n(-.2, -.6, .5)).lerp(V(n(.2, 0, 1)), ex)), Rp=tuple(V((0, 1, 0))) if pl > .3 else n(.3, -1, 0), Lp=n(-.3, -1, 0), pest=(16, 10), Rpole=n(-.8, .3, -.5), Lpole=n(.8, .3, -.5))
        d.update(tvar(t, "K", 1., Mrk=mrk(t, 19.02), OboNahoru=.5 + .4 * ex, Soustredeni=.6 * w(t, C5B, T_CELO, .02, .1)))
        return d
    rana = puls(t, T_CELO, .03, .02, .22)
    hraj(J, lambda t: sedi(J, XJ, t, pitch=-3 - 5 * rana, bend=5, hlava=(float(k(t, (T_CELO, 0.), (T_CELO + .9, 0.), (T_CELO + 1.4, 12.), (19.9, 12.), (20.1, 0.))), -9 * rana - 2), Usmev=-.25, OboNahoru=.15 + .5 * w(t, 18.9, 99, .2), Mrk=max(puls(t, T_CELO - .02, .04, .10, .10), mrk(t, 19.55), .28)), t)
    hraj(K, poza, t)
    H, H2 = na_kosti(J, "head"), na_kosti(J, "chest")
    rek = []

    def dej(i, n_, X, t0, m=1.):
        if t >= t0:
            o = klon(NAL[n_], i)
            o.matrix_world = X @ zv(m * (1 + .5 * puls(t, t0, .01, .02, .12)))
            rek.append(o)
    dej(0, "hvezda", H @ CELO @ T(0, -.012, 0), T_CELO, 1.35)
    dej(0, "srdce", H @ LICE, 19.42, .85)
    for i, (n_, X_, t0) in enumerate(zip(("smajl", "hvezda2", "srdce2"), NA_SVETRU, (19.30, 19.52, 19.66))):
        dej(1, n_, H2 @ X_, t0, 1.35)
    kocour(lambda t: cici((-.20, .62, .868), -12, t, krk=(-20 * (1 - ex), 12 - 14 * w(t, 19.62, 99, .06), 0), Mrk=max(.45 * w(t, 19.8, 99, .15), mrk(t, 19.60)), Usmev=.3 * (1 - ex), usi=26 * puls(t, 19.60, .04, .1, .3), Zornice=.5), t)
    dej(2, "srdce", na_kocce() @ KOC_C, 19.58, .75)
    # letící samolepky
    for i in range(14):
        q, t0 = j0[60 + i], 19.12 + .06 * i
        if t0 <= t < t0 + 1.0:
            o = klon(NAL[("hvezda", "srdce", "smajl", "hvezda2", "srdce2", "hvezda3", "smajl2")[i % 7]], 10 + i)
            a = V((XK5 + .10 * (q[0] - .5), -.10, 1.72))
            o.matrix_world = T(*oblouk(t, t0, t0 + 1.0, a, a + V((2.2 * (q[1] - .5), -.75 - .5 * q[2], -.55 + .5 * q[3])))) @ R4(260 * (t - t0) * (q[4] - .5) * 2, 300 * (t - t0) * (q[5] - .5), 200 * (t - t0)) @ zv(1.15)
            rek.append(o)
    if t >= T_CAK:                                             # hvězda letí do objektivu a splyne se špičkou stromku
        u = min(1, (t - T_CAK) / (C6 - 1 / FPS - T_CAK))
        c = T(*kam.location) @ kam.rotation_euler.to_matrix().to_4x4()
        a, b = c.inverted() @ V((XK5 + .15, -.2, 1.75)), V((0, .08, -.93)) * (.90 / .93)
        LET.matrix_world = c @ T(*a.lerp(b, u ** 1.5)) @ R4(0, 90) @ Ry(-360 * (1 - u)).to_4x4() @ zv(.35 + .65 * u)
        rek.append(LET)
    ukaz(rek)
    na_tvar((-.40, -1.75, 1.7), (-.82, .05, 1.35), 13 * (1 - .93 * w(t, T_CAK, 99, .18)))


# ============================================================================ 6) pod stromečkem krabička
KX0, KY0 = 1.08, -1.52                                         # místo krabičky pod stromkem


def krabice(X, viko=True, masle=1., visacka=True):
    """Krabička s víkem a mašlí; X = spodek. Vrací seznam objektů."""
    KRAB.matrix_world = VLNA.matrix_world = X
    out = [KRAB, VLNA]
    if viko:
        VIKO.matrix_world = X @ T(0, 0, KH - .024)
        out.append(VIKO)
        if masle:
            MASLE.matrix_world = X @ T(0, 0, KH + .016) @ zv(masle)
            out.append(MASLE)
    if visacka:
        VISAC.matrix_world = X @ T(-.105, -KD / 2 - .034, .150) @ R4(0, -12, 7)
        out += [VISAC, VISAC_T]
    return out


def Z6(t):
    jeviste((A,))
    odklid("O_stolek", "K_stolicka")
    zona("O", STROM=34, VYPLN=30)
    kamera(k(t, (C6, (SX, SY - .93, 2.62)), (C6 + .22, (SX, SY - 1.02, 2.62), "l"), (21.62, (1.02, -3.55, .92)), (C6B, (1.04, -3.05, .74), "l")), k(t, (C6, (SX, SY, 2.70)), (C6 + .22, (SX, SY, 2.70)), (21.62, (1.12, -1.45, .66)), (C6B, (1.10, -1.50, .42))), 50, ruka=.002, t=t)
    p_ = pop(t, 21.80)
    rek = krabice(T(KX0, KY0, 0) @ R4(-8) @ zv(1, 1, 1 - .10 * puls(t, 21.76, .05, .01, .10)), masle=1 + .5 * puls(t, 21.80, .06, .02, .2))
    kocour(lambda t: cici((KX0 + .62, KY0 - .02, 0), -58, t, krk=(-20, 14, 0), Zornice=.8), t)
    rek += dej_jiskry(jiskry(t, 21.80, (KX0, KY0, .30), 50, 1.1, .9, .011))
    ukaz(rek)
    zlata((KX0, KY0 - .30, .55), 5 * p_)
    na_tvar((KX0 - .6, KY0 - 1.4, 1.2), (KX0, KY0, .15), 8)


OBSAH = [(POT[0], 22.90, (-.125, .070, .118), (20, 0)), (POT[1], 22.98, (-.040, .092, .120), (70, 20)), (POT[2], 23.05, (-.150, -.040, .120), (-30, 0)), (POT[3], 23.12, (-.052, -.002, .124), (10, 40)), (POT[4], 23.20, (-.095, -.105, .118), (50, 0)), (POT[5], 23.28, (-.092, .030, .168), (110, 0)),
         (CIB[0], 23.68, (.070, .072, .140), (0, 28)), (CIB[1], 23.82, (.158, .030, .138), (40, -30)), (KOR, 24.36, (.085, -.078, .128), (62, 84))]
T_KYCH, T_DOP = 24.72, 25.22                                   # Arny kýchne z koření; dopis dopadne


def obsah(X, t=99., bez=()):
    """Suroviny v krabičce: napadají jedna po druhé shora; vrací seznam objektů."""
    out = []
    for i, (o, t0, p, (rz, rx)) in enumerate(OBSAH):
        u = (t - t0 + .34) / .34
        if o in bez or u <= 0:
            continue
        q = V(p)
        if u < 1:
            q = q + V((.16 * math.sin(i * 2.4), .14 * math.cos(i * 2.4) - .05, 1.55)) * (1 - u * u)
        else:
            q.z += .05 * abs(math.sin((t - t0) * 13)) * math.exp(-7 * (t - t0))
        o.matrix_world = X @ T(*q) @ R4(rz + 240 * max(0, 1 - u), rx + 420 * max(0, 1 - u))
        out.append(o)
    return out


def Z6_shora(t):
    """Pohled shora: do krabičky padají suroviny a nakonec dopis."""
    jeviste((A,))
    odklid("O_stolek", "K_stolicka")
    zona("O", KLIC=150, VYPLN=60)
    X = T(KX0, KY0, 0)
    na = w(t, 25.62, 99, .42)
    kamera(k(t, (C6B, (KX0 + .01, KY0 - .26, 1.42)), (25.6, (KX0, KY0 - .20, 1.28), "l"), (C7, (KX0, KY0 - .12, .98), "i")), (KX0, KY0 - .055, .10), 46, roll=dozniva(t, T_KYCH, 1.0, 9, 10), ruka=.002, t=t)
    rek = krabice(X, viko=False, visacka=False) + obsah(X, t)
    v = (t - T_DOP + .55) / .55                                # dopis se snese jako list
    if v > 0:
        u = min(1, v)
        p = V((.02, -.005, .205)) + V((.10 * math.sin(u * 7) * (1 - u), .05 * math.cos(u * 6) * (1 - u), 1.05 * (1 - u) ** 1.3))
        OBAL.matrix_world = X @ T(*p) @ T(0, -.085 * na, .50 * na ** 2) @ R4(-9 * (1 - na), 5 + 26 * math.sin(u * 8) * (1 - u), 22 * math.cos(u * 7) * (1 - u)) @ zv(1.18)
        rek.append(OBAL)
    ky = puls(t, T_KYCH, .05, .04, .22)
    nad = w(t, T_KYCH - .30, T_KYCH, .26, .05)                 # nadechne se
    pr = w(t, 23.25, 99, .35)
    kocour(lambda t: dict(kde=(KX0 + .13, KY0 - .50 - .16 * (1 - w(t, 23.25, 99, .35)) + .05 * ky, .02), yaw=172, akce=("Idle", 1), krk=(0, 20 - 24 * nad + 26 * ky, 0), hl=(0, 12 - 14 * nad + 14 * ky, 0), telo=(0, 0, .035, -7), usi=26 * ky, mavni=(8, t * 4)), t)
    sk = [jiskry(t, o[1], X @ V(o[2]), 12, .55, .5, .006, i0=12 * i) for i, o in enumerate(OBSAH)] + [jiskry(t, T_DOP, X @ V((0, 0, .22)), 40, .8, .8, .007, i0=120)]
    rek += dej_jiskry(*sk)
    ukaz(rek)
    zlata((KX0, KY0 - .02, .42), 1.6 + 3 * puls(t, T_DOP, .1, .1, .5) + 8 * na)


# ============================================================================ 7) Ježíšek odepisuje
RAD_J = (.92, .78, .80, .94, .82, .54)


def napsano_j(t):
    return float(k(t, (26.18, 0.), (27.22, 1., "l"), (31.2, 4., "h"), (31.30, 4.), (32.12, 5., "l"), (32.50, 5.), (33.06, 6., "l")))


def Z7_dopis(t):
    """Zlatý dopis, který se píše sám; v C7D jeho konec s podpisem."""
    jeviste(())
    odklid("O_stolek", "K_stolicka")
    zona("O", KLIC=60, VYPLN=30)
    dole = t >= C7D
    rad = napsano_j(t)
    c = V((1.50, -1.85, 1.30))
    X = T(*c) @ R4(2 * math.sin(t * 1.4), 90 - 4, 1.2 * math.sin(t * 1.9))
    if dole:
        kamera(k(t, (C7D, (1.42, -2.94, 1.22)), (C8, (1.47, -2.76, 1.19), "l")), k(t, (C7D, (1.50, -1.85, 1.25)), (C8, (1.50, -1.85, 1.22))), 39, roll=k(t, (C7D, -4.), (C8, 2.)), ruka=.002, t=t)
    else:
        kamera(k(t, (C7, (1.50, -2.56, 1.40)), (C7 + .30, (1.50, -2.78, 1.36), "o"), (C7B, (1.50, -2.88, 1.33), "l")), k(t, (C7, (1.50, -1.85, 1.36)), (C7B, (1.50, -1.85, 1.31), "l")), 42, ruka=.002, t=t)
    DOP_J.matrix_world = X
    PIS_J.default_value = rad
    prohni(DOP_J, .48, .012)
    i = min(5, int(rad))
    p = X @ V((-.18 + .024 + min(1, rad - i) * RAD_J[i] * .33, .24 - (i + .72) * .08 + .012 * math.sin(rad * 60), .012))
    pise = rad % 1 > 0
    q = j0[:120]
    stari = (t * 1.9 + q[:, 0]) % 1
    B_ = np.array(p) + np.stack([(q[:, 1] - .5) * .10 * stari - .06 * stari, -.01 - .05 * q[:, 2] * stari, (q[:, 3] - .5) * .06 * stari - .10 * stari ** 2], 1)
    L_ = [(B_, .0042 * (1 - stari) * (.4 + q[:, 4]) * pise)]
    vzd = np.array(c) + np.stack([(j0[120:200, 1] - .5) * .8, .18 + .4 * j0[120:200, 2], ((j0[120:200, 3] + t * .10 * (.5 + j0[120:200, 0])) % 1 - .5) * 1.1], 1)
    L_.append((vzd, .0055 * (.4 + .6 * np.abs(np.sin(t * 3 + 9 * j0[120:200, 4])))))
    rek = [DOP_J] + dej_jiskry(*L_)
    ukaz(rek)
    zavoj(ZLATO, c + V((0, .25, 0)), (.62, 1, .72), .55, t * .2)
    zlata(tuple(p + V((0, -.10, .02))), .55 if pise else .15)
    na_tvar((c.x - .4, -2.75, 1.8), tuple(c), 2.4)


T_BLE, T_PUF = 28.70, 30.02                                    # guláš se zkazí; kouzlem je z něj krabička


def kometa_draha(t):
    """Hvězda přiletí zleva, zavěsí se před okno, uskočí od smradu a zakouzlí."""
    p = V(k(t, (C7B - .1, (-3.0, 5.3, 4.9)), (28.35, (-.42, 5.3, 3.86), "o"), (T_BLE, (-.30, 5.3, 3.82)), (T_BLE + .22, (-.72, 5.3, 4.10), "o"), (29.6, (-.62, 5.3, 4.00)), (T_PUF, (-.60, 5.3, 3.92)), (C7C, (-.52, 5.3, 4.3))))
    return p + V((0, 0, .05 * math.sin(t * 3.4)))


def Z7_kometa(t):
    """Přes město letí hvězda s hrncem na stuze; cestou se guláš zkazí."""
    jeviste((A,))
    odklid("O_stolek", "K_stolicka", "O_lampa", "N_hvezda", "N_ocas", "N_hvezda.001", "N_ocas.001", "N_hv_zar")
    zona("O", KLIC=40, VYPLN=24, LAMPA=0, STROP=20, NEON=40)
    p = kometa_draha(t)
    kamera(k(t, (C7B, (-.30, -1.85, 1.30)), (C7C, (-.24, -1.45, 1.34), "l")), k(t, (C7B, (-1.05, 5.3, 3.05)), (28.35, (-.36, 5.3, 2.82)), (T_BLE, (-.34, 5.3, 2.84)), (T_BLE + .14, (-.62, 5.3, 3.40), "o"), (T_PUF - .1, (-.60, 5.3, 3.34)), (C7C, (-.50, 5.3, 3.10))), k(t, (T_BLE, 45.), (T_BLE + .14, 27., "o"), (T_PUF - .1, 25.5, "l"), (T_PUF + .12, 34., "o"), (C7C, 35.)), ruka=.003, t=t)
    ble, puf = t >= T_BLE, t >= T_PUF
    tr = .05 * math.sin(t * 38) * puls(t, T_BLE, .03, .25, .3)
    KOM.matrix_world = T(*p) @ T(tr, 0, 0) @ Ry(26 * math.sin(t * 2.1) + 720 * w(t, 29.62, 99, .42)).to_4x4() @ zv(2.0 + .5 * puls(t, T_PUF - .06, .06, .03, .2))
    KOM_Z.matrix_world, S_KOM.default_value, W_KOM.default_value = T(p.x, p.y + .2, p.z) @ zv(1.25, 1, 1.25), 1.3 + 2.5 * puls(t, T_PUF - .05, .06, .02, .25), t * .3
    q = j0[:170]                                               # ohon: jiskry zůstávají po dráze
    st = (t * 1.1 + q[:, 0]) % 1
    O_ = np.array([tuple(kometa_draha(t - .75 * s)) for s in st])
    O_ += np.stack([(q[:, 1] - .5) * .5 * st, .1 * q[:, 2], (q[:, 3] - .5) * .5 * st - .35 * st ** 2], 1)
    L_ = [(O_, .040 * (1 - st) * (.35 + q[:, 4]))]
    ky = 9 * math.sin((t - C7B) * 3.0) * math.exp(-.5 * (t - C7B)) + dozniva(t, T_BLE, 16, 1.5, 1.6)
    konec = p + Ry(ky) @ V((0, 0, -1.02))
    rek = [KOM, KOM_Z]
    if not puf:
        h = HRNEC_Z if ble else HRNEC
        h.matrix_world = T(*konec) @ R4(20 * math.sin(t * 1.2), 9 + 27 * w(t, T_BLE, 99, .12), ky) @ zv(3.1 * (1 + .14 * puls(t, T_BLE, .05, .02, .15)))
        rek.append(h)
        uch = konec + V((0, 0, .42))
        STUHA.matrix_world = T(*uch) @ (p - uch).to_track_quat("Z", "Y").to_matrix().to_4x4() @ zv(2.6, 2.6, (p - uch).length)
        rek.append(STUHA)
        for i, o in enumerate(PARA_S):
            if not ble:
                o.matrix_world = T(*konec) @ T(-.18 + .18 * i, -.1, .40) @ zv(2.9 + .5 * math.sin(t * 2.4 + 2 * i))
                rek.append(o)
    else:
        u = t - T_PUF
        X = T(*(p + V((0, 0, -1.10 - .6 * 9.81 * max(0, u - .10) ** 2)))) @ R4(-16, 8, 5 * math.sin(u * 9)) @ zv(2.2 * pop(t, T_PUF))
        rek += krabice(X)
        L_.append(jiskry(t, T_PUF, p + V((0, -.3, -1.0)), 90, 3.2, .55, .034, i0=170))
    rek += dej_jiskry(*L_)
    ukaz(rek)
    if ble and t < T_PUF + .3:
        a_ = w(t, T_BLE, T_PUF, .25, .2)
        for i, zz in enumerate(SMRAD):
            f = (t * .55 + i / 3) % 1
            zavoj(zz, konec + V((.34 * (i - 1) + .18 * math.sin(t * 2 + i), -.5, .42 + .75 * f)), .34 + .30 * f, .95 * a_ * math.sin(math.pi * f) ** .6, t * .4 + i)
        MOUCHY.set(np.array([(konec.x + .55 * math.cos(t * (5 + i) + i * 2), konec.y - .6 + .2 * math.sin(t * 6 + i), konec.z + .55 + .22 * math.sin(t * (7 + i) + i)) for i in range(6)]), np.full(6, .020) * a_)
        ukaz([MOUCHY])
    yw = math.degrees(math.atan2(p.x + .55, 5.3 - .62))
    kocour(lambda t: cici((-.55, .62, .868), 180, t, krk=(-yw * 1.4 - 8, -26, 0), usi=24 * w(t, T_BLE, 29.7, .1, .3), mavni=(12, t * 3)), t)
    zlata((p.x - .5, 4.25, p.z - .55), 95)


def Z7_dopad(t):
    """Krabička ze surovinami přistane pod stromkem."""
    jeviste((A,))
    odklid("O_stolek", "K_stolicka")
    zona("O", STROM=30, VYPLN=34)
    t0 = C7C + .24
    kamera(k(t, (C7C, (.52, -3.45, .66)), (C7D, (.66, -3.10, .60), "l")), (1.16, -1.46, .58), 48, roll=dozniva(t, t0, .9, 8, 10), ruka=.002, t=t)
    u = min(1, (t - C7C) / .24)
    zz = 1.75 * (1 - u * u) + .16 * abs(math.sin((t - t0) * 9.5)) * math.exp(-6.5 * (t - t0)) * (t > t0)
    sp = puls(t, t0 - .01, .03, .01, .14)
    rek = krabice(T(KX0, KY0, zz) @ R4(-8 + 30 * (1 - u)) @ zv(1 + .10 * sp, 1 + .10 * sp, 1 - .20 * sp), masle=1 + .4 * puls(t, t0, .05, .03, .25))
    s_ = np.linspace(0, 1, 90)                                 # zlatá spirála kolem dopadu
    f = (t - C7C) * 1.2
    P_ = np.stack([KX0 + .42 * np.cos(s_ * 12 + t * 7) * (.6 + .4 * s_), KY0 + .42 * np.sin(s_ * 12 + t * 7) * (.6 + .4 * s_), .04 + 1.15 * s_], 1)
    rek += dej_jiskry((P_, .011 * np.clip(f * 2 - s_, 0, 1) * np.clip(2.1 - f * 1.4 - s_ * .5, 0, 1)), jiskry(t, t0, (KX0, KY0, .1), 60, 1.6, .7, .012, i0=100))
    ukaz(rek)
    kocour(lambda t: cici((KX0 + .60, KY0 + .06, 0), -52, t, krk=(-16, float(k(t, (C7C, -30.), (t0, 16.))), 0), usi=22 * puls(t, t0, .04, .1, .3), Zornice=1.), t)
    zlata((KX0, KY0 - .32, .55), 9 * (1 - .5 * w(t, t0, 99, .7)))
    na_tvar((KX0 - .6, KY0 - 1.4, 1.2), (KX0, KY0, .15), 6)


# ============================================================================ 8) měla jsem z toho obavy
BX, BY, XO = -.36, -1.38, -.36                                 # krabička na koberci, kluk za ní
T_MAS, T_VIK, T_HRN = 35.28, 38.34, 37.42                      # mašle letí; víko jde nahoru; tátovi sjede hrnec


def klek(x, y, yaw=0, z_=KOB, **kw):
    """Kubmod klečí."""
    b, n = prostor(x, y, yaw)
    d = kluk(x, y, yaw, z_, hip=(x, y, .285 + z_), bend=8, fL=(*b(.085, .10, .070 + z_), yaw + 6, 58), fR=(*b(-.085, .10, .070 + z_), yaw - 6, 58), kolena=n(0, -1, -.5), L=b(.20, -.18, .36 + z_), R=b(-.20, -.18, .36 + z_), Ld=n(-.2, -.9, -.3), Rd=n(.2, -.9, -.3), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=n(.9, .3, -.4), Rpole=n(-.9, .3, -.4), pest=(20, 20))
    d.update(kw)
    return d


def za_gaucem(q, x, t, zz, **kw):
    """Schovaný rodič: ruce na opěradle, zz = výška boků."""
    d = dict(hip=(x, 1.04, zz), yaw=0, pitch=0, bend=6, hlava=(0, 0), L=(x + .17, .73, .915), R=(x - .17, .73, .915), Ld=(-.05, -.95, -.25), Rd=(.05, -.95, -.25), Lp=(0, -.2, -1), Rp=(0, -.2, -1), Lpole=(.7, .4, -.6), Rpole=(-.7, .4, -.6), pest=(34, 34),
             fL=(x + .13, 1.16, .12, 8, 0), fR=(x - .13, 1.18, .12, -8, 0), kolena=(0, -1, .5))
    d.update(kw)
    return d


def prilby(t, sjede=0.):
    """Hrnec tátovi, cedník mámě; sjede = hrnec přes oči."""
    PRIL_J.matrix_world = na_kosti(J) @ T(0, .012 - .038 * min(1, 4 * sjede), -.125 * sjede) @ R4(160, 0) @ T(0, -.012, 0)
    PRIL_M.matrix_world = na_kosti(M)
    return [PRIL_J, PRIL_M]


XTA, XMA = -.98, .16


def Z8(t):
    """Kluk před krabičkou, za gaučem vykukují dvě přilby."""
    jeviste((K, J, M, A), (), False)
    odklid("O_stolek", "K_stolicka")
    zona("O")
    kamera(k(t, (C8, (-.26, -3.90, 1.34)), (C8B, (-.32, -3.42, 1.28), "l")), k(t, (C8, (-.36, -.90, .74)), (C8B, (-.38, -.90, .76))), 43, ruka=.003, t=t)
    sk = puls(t, T_MAS + .02, .06, .25, .35)                   # leknou se letící mašle

    def poza(t):
        cte = w(t, C8 - .3, 34.55, .1, .3)
        tah = float(k(t, (34.70, 0.), (34.95, .35), (T_MAS - .08, .35), (T_MAS, 1., "i"), (T_MAS + .35, 1.), (35.95, 0.)))
        vik = w(t, 35.85, 99, .3)
        d = klek(XO, -.96, 0, bend=9 + 9 * cte + 3 * vik, hlava=(6 * cte, -5 + 2 * cte - 8 * tah - 2 * vik))
        z0 = V((BX + .10, BY + .02, KH + KOB + .075))
        z1 = V((BX + .36, -1.10, .74))
        lid = lambda sg: V((BX + sg * .205, BY + .10, KH + KOB + .030))
        d["L"] = tuple(V((XO + .20, -1.12, .42)).lerp(z0, min(1, w(t, 34.60, 99, .22))).lerp(z1, max(0, (tah - .35) / .65)).lerp(lid(1), vik))
        d["R"] = tuple(V((BX - .16, BY + .06, .42)).lerp(lid(-1), max(vik, w(t, 34.5, 99, .3))))
        d["Ld"], d["Rd"] = (-.35, -.85, -.2), (.35, -.85, -.2)
        d["pest"] = (20 + 36 * w(t, 34.75, 35.8, .1, .1), 20)
        d.update(Usmev=.55, OboNahoru=.5 + .3 * tah, Mrk=mrk(t, 33.9, 35.6), Udiv=.25 * tah)
        return d
    hraj(K, poza, t)
    zv_ = lambda a: float(k(t, (33.75 + a, -.06), (34.25 + a, .20), (34.75 + a, .20), (35.10 + a, .35)))
    tr = .0035 * math.sin(t * 60)
    hraj(J, lambda t: za_gaucem(J, XTA, t, zv_(0) - .22 * sk + tr, look=(BX, BY, .3), Udiv=.25 + .5 * sk, OboNahoru=1., Usmev=-.3, Mrk=mrk(t, 34.9)), t)
    hraj(M, lambda t: za_gaucem(M, XMA, t, zv_(.18) + .035 - .22 * sk - tr, look=(BX, BY, .3), Udiv=.25 + .5 * sk, OboNahoru=1., Usmev=-.3, Mrk=mrk(t, 35.2)), t)
    X = T(BX, BY, KOB)
    rek = krabice(X, masle=0 if t >= T_MAS else 1 + .12 * math.sin(t * 40) * w(t, 34.95, T_MAS, .05, .02)) + prilby(t)
    if t >= T_MAS:
        MASLE.matrix_world = T(*oblouk(t, T_MAS, T_MAS + .85, (BX, BY, KH + KOB + .02), (BX + .95, -2.0, .10))) @ R4(500 * (t - T_MAS), 300 * (t - T_MAS))
        rek += [MASLE] if t < T_MAS + .85 else []
    rek += miska((.50, -1.22, KOB), 42)
    kocour(lambda t: cici((.50, -1.22, KOB + .108), 34, t, krk=(-26 + 30 * puls(t, T_MAS, .12, .1, .5), 10 - 30 * puls(t, T_MAS, .12, .1, .5), 0), Zornice=.9), t)
    ukaz(rek)
    na_tvar((-.95, -3.0, 1.5), (-.36, -.95, .85), 12)


def Z8_obavy(t):
    """Detail rodičů: třesou se, hrnec sjede přes oči."""
    jeviste((J, M), (), False)
    odklid("O_stolek", "K_stolicka")
    zona("O", KLIC=90)
    xj, xm = -.66, -.06
    kamera(k(t, (C8B, (-.34, -1.22, 1.17)), (T_HRN, (-.36, -1.00, 1.15), "l"), (T_HRN + .12, (-.37, -.90, 1.15), "o"), (C8C, (-.37, -.84, 1.15), "l")), (-.36, 1.0, 1.10), 45, roll=dozniva(t, T_HRN, 1.0, 8, 10), ruka=.002, t=t)
    tr = lambda f, a: (.0040 * math.sin(t * 58 + f), 0, .0045 * math.sin(t * 71 + a))
    sj = float(k(t, (T_HRN, 0.), (T_HRN + .09, 1., "i"), (37.86, 1.), (38.02, .1, "o")))
    zdv = w(t, 37.74, 99, .12)

    def tata(t):
        a = tr(0, 1)
        d = za_gaucem(J, xj + a[0], t, .355 + a[2], look=(-.36, -1.6, .75), Udiv=.35 * (1 - sj), OboNahoru=1., Usmev=-.55, Mrk=max(mrk(t, 36.75), .0))
        d["R"] = tuple(V(d["R"]).lerp(V((xj - .13, .80, 1.17)), zdv))
        if zdv > .3:
            d.update(Rd=(.35, -.1, .95), Rp=(.4, .9, 0), prst=("R", 1.), pest=(34, 62))
        return d
    hraj(J, tata, t)

    def mama(t):
        a = tr(2, 3)
        kou = w(t, T_HRN + .16, 37.95, .10, .2)                # úkosem na tátu
        d = za_gaucem(M, xm + a[0], t, .375 + a[2], look=tuple(V((-.36, -1.6, .75)).lerp(V((xj, .7, 1.12)), kou)), Udiv=.30, OboNahoru=1. - .6 * kou, OboDolu=.5 * kou, Usmev=-.5, Mrk=mrk(t, 37.0))
        d["R"], d["Rd"], d["Rp"], d["pest"] = (xm - .20, .74, .925), (.35, -.9, -.1), (0, -.3, -1), (34, 44)
        return d
    hraj(M, mama, t)
    rek = prilby(t, sj)
    for i, (x_, t0) in enumerate(((.115, 36.55), (-.105, 36.95), (.085, 37.3))):      # pot stéká po čele
        u = (t - t0) / .8
        if 0 < u < 1:
            q = J if i != 1 else M
            o = klon(KAPKA, i)
            o.matrix_world = na_kosti(q) @ T(x_ * (1 if i != 1 else .85), -.125 if i != 1 else -.105, (1.80 if i != 1 else 1.66) - .16 * u * u) @ zv(1.5)
            rek.append(o)
    ukaz(rek)
    na_tvar((-.6, -1.3, 1.5), (-.36, 1.0, 1.05), 15)


def Z8_viko(t):
    """Víko nahoru, zlaté světlo, kamenná tvář. Ticho."""
    jeviste((K,))
    odklid("O_stolek", "K_stolicka")
    zona("O", KLIC=60, VYPLN=24, STROP=30, STROM=10)
    u = w(t, T_VIK, 99, .42)
    kamera(k(t, (C8C, (-.32, -2.72, .74)), (C9, (-.35, -2.40, .74), "l")), (XO, -1.0, .72), 40, ruka=.002, t=t)

    def poza(t):
        d = klek(XO, -.96, 0, bend=14 + 5 * u, hlava=(0, -12 - 3 * u))
        v = V((BX, BY + .10, KH + KOB + .02))
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = tuple(v + V((sg * .215, 0, .01)) + V((sg * .02, .06, .185)) * u)
            d[s + "d"], d[s + "p"] = (-sg * .35, -.85, .1 + .5 * u), (-sg * .8, 0, .5)      # prsty leží na víku, ne skrz něj
        d.update(Usmev=.0, OboNahoru=.10, OboDolu=0., Udiv=0., Soustredeni=0., Mrk=mrk(t, 38.95))
        return d
    hraj(K, poza, t)
    X = T(BX, BY, KOB)
    rek = krabice(X, viko=False) + obsah(X)
    VIKO.matrix_world = X @ T(0, .04 * u, KH - .024 + .20 * u) @ R4(0, -34 * u)
    rek.append(VIKO)
    ukaz(rek)
    zlata((BX, BY + .02, KOB + .30), 5.5 * u)
    na_tvar((-.6, -2.3, 1.1), (XO, -.96, .85), 7)


# ============================================================================ 9) Jéééé, brambory!
def Z9(t):
    """Zevnitř krabičky nahoru na kluka."""
    jeviste((K,))
    odklid("O_stolek", "K_stolicka")
    zona("O", KLIC=70, VYPLN=30, STROP=40)
    kamera(k(t, (C9, (BX + .02, BY - .02, .090)), (C9B, (BX + .02, BY - .04, .125), "l")), (XO, -1.06, .74), 66, roll=k(t, (C9, -5.), (C9B, 4.)), ruka=.003, t=t)
    u = w(t, C9, 99, .16)

    def poza(t):
        x = klek(XO, -.90, 0, bend=30 + 6 * u, hip=(XO, -.90, .33), hlava=(0, 22))
        for s, sg in (("L", 1), ("R", -1)):
            x[s] = (BX + sg * .23, BY + .15, KH + KOB + .035)
            x[s + "d"], x[s + "p"] = (-sg * .3, -.9, -.3), (0, 0, -1)
        x.update(tvar(t, "K", 1., OboNahoru=1., Mrk=0, Udiv=max(.45, usta(t, "K"))))
        return x
    hraj(K, poza, t)
    X = T(BX, BY, KOB)
    rek = krabice(X, viko=False, visacka=False)
    rek.remove(VLNA)
    for o, p, r_ in ((POT[0], (-.150, .030, .190), 20), (POT[1], (.155, .100, .165), 80), (POT[2], (-.105, .125, .150), 50), (CIB[0], (.165, -.030, .205), 0)):
        o.matrix_world = X @ T(*p) @ R4(r_, r_ * .5)
        rek.append(o)
    rek += dej_jiskry(jiskry(t, C9 + .05, (BX, BY + .1, .32), 50, .5, 1.1, .0035, g=.1))
    ukaz(rek)
    zlata((BX, BY + .05, KOB + .24), 1.5)
    na_tvar((BX - .25, BY - .45, .62), (XO, -1.0, .84), 4.2, "#FFE2C2")


T_TRO = 40.42                                                  # brambora nad hlavu


def Z9_slava(t):
    """Brambora jako pohár pro vítěze; rodičům spadne kámen ze srdce."""
    jeviste((K, J, M, A), (), False)
    xta = XTA - .14                                            # aby bramboru neměl před obličejem
    odklid("O_stolek", "K_stolicka")
    zona("O", KLIC=170)
    kamera(k(t, (C9B, (-.72, -3.05, .62)), (T_TRO + .15, (-.60, -2.86, .60), "o"), (C10, (-.10, -2.98, .66), "l")), k(t, (C9B, (-.38, -.95, .92)), (T_TRO + .15, (-.40, -.95, 1.02)), (C10, (-.36, -.95, 1.02))), 51, roll=dozniva(t, T_TRO + .06, 1., 8, 9), ruka=.003, t=t)
    u = float(k(t, (C9B, 0.), (T_TRO - .02, -.12), (T_TRO + .12, 1., "o")))
    skok = max(0, math.sin((t - T_TRO) * 7.2)) * w(t, T_TRO, 41.75, .05, .1)

    def poza(t):
        x, y = XO, -.92
        b, n = prostor(x, y, 0)
        zz = KOB + .10 * skok
        d = kluk(x, y, 0, zz, bend=2 - 7 * u, hlava=(-14 * u, -12 * u))
        d["R"] = tuple(V(b(-.10, -.20, .80 + zz)).lerp(V(b(-.235, -.12, 1.055 + zz)), u))
        d["L"] = tuple(V(b(.10, -.20, .80 + zz)).lerp(V(b(.27, -.06, .99 + zz)), u))
        d["Rd"], d["Rp"], d["Rpole"] = n(-.15, -.25, .95), n(.25, -.95, .1), n(-.9, .3, -.4)
        d["Ld"], d["Lpole"], d["pest"] = tuple(V(n(-.3, -.6, .6)).lerp(V(n(.4, 0, 1)), u)), n(.9, .3, -.4), (55, 44)
        d.update(tvar(t, "K", 1., OboNahoru=1., Mrk=mrk(t, 41.45)))
        return d
    hraj(K, poza, t)
    p = K.dlan(".R")
    X = T(BX, BY - .04, KOB)
    rek = krabice(X, viko=False) + obsah(X, bez=(POT[5],))
    POT[5].matrix_world = T(*(p + V((-.005, -.03, .055)))) @ R4(24, 66) @ zv(1.75)
    rek.append(POT[5])
    # rodiče: vyskočí, přilby letí, táta se úlevou sesune
    hop = w(t, 40.62, 99, .16)
    pad = float(k(t, (41.22, 0.), (41.62, 1., "i")))
    vz = lambda q, sg: (J.bod if q is J else M.bod)("head", (0, 0, 1.95))

    def tata(t):
        d = za_gaucem(J, xta, t, float(k(t, (40.60, .355), (40.78, .95, "o"), (41.22, .93), (41.62, .10, "i"))), hlava=(0, -8 * hop + 0 * pad), Usmev=1. * hop, Udiv=.5 * hop * (1 - pad), OboNahoru=1., Mrk=pad, tilt=16 * pad, bend=6 - 12 * hop)
        for s, sg in (("L", 1), ("R", -1)):
            d[s] = tuple(V(d[s]).lerp(V((xta + sg * .34, 1.0, 1.78 - .6 * pad)), hop))
            d[s + "d"] = tuple(V(d[s + "d"]).lerp(V((sg * .3, -.1, 1)), hop))
        return d
    hraj(J, tata, t)

    def mama(t):
        d = za_gaucem(M, XMA, t, float(k(t, (40.66, .375), (40.86, .89, "o"))), hlava=(-24 * w(t, 41.3, 99, .2), 10 * w(t, 41.3, 99, .2)), Usmev=1. * hop, Udiv=.3 * hop * (1 - pad), OboNahoru=.9, bend=6 - 8 * hop, Mrk=mrk(t, 41.1))
        cel = V((XMA + .03, .84, 1.60))
        d["R"] = tuple(V(d["R"]).lerp(V((XMA - .30, .95, 1.62)), hop * (1 - pad)).lerp(cel, w(t, 41.25, 99, .22)))
        d["L"] = tuple(V(d["L"]).lerp(V((XMA + .30, .95, 1.62)), hop * (1 - pad)).lerp(V((XMA + .20, .82, 1.08)), pad))
        d["Rd"] = tuple(V(d["Rd"]).lerp(V((-.3, -.1, 1)), hop).lerp(V((.95, 0, .2)), w(t, 41.25, 99, .22)))
        d["Ld"] = tuple(V(d["Ld"]).lerp(V((.3, -.1, 1)), hop))
        return d
    hraj(M, mama, t)
    pr = prilby(t)
    for o, t0, dx in ((PRIL_J, 40.78, -.35), (PRIL_M, 40.86, .30)):      # setrvačnost: přilby letí dál
        if t > t0:
            o.matrix_world = T(*oblouk(t, t0, t0 + .95, (0, 0, .02), (dx, .25, -1.0))) @ o.matrix_world @ T(0, 0, 1.9) @ R4(0, 260 * (t - t0), 190 * (t - t0)) @ T(0, 0, -1.9)
    rek += pr if t < 41.75 else []
    rek += miska(((ax := float(k(t, (40.9, 1.15), (42.0, .16, "o")))), -1.78, KOB), -90, -(ax - 1.15), pitch=0)
    kocour(lambda t: cici((ax, -1.78, KOB + .108), -34, t, krk=(-30, -18, 0), Usmev=1., Zornice=.9, mavni=(16, t * 8)), t)
    PAPR.matrix_world = T(XO - .06, 1.95, 1.42) @ Ry(t * 26).to_4x4() @ zv(9.5 * pop(t, T_TRO + .04))
    rek.append(PAPR)
    for j, o in enumerate(KONF):
        q, s_ = c0[j], t - T_TRO - .06
        P_ = np.stack([XO - .1 + (q[:, 0] - .5) * 2.4 + .1 * np.sin(t * 5 + 9 * q[:, 1]), -1.0 + (q[:, 2] - .5) * 1.0, 1.0 + (1.3 + 1.0 * q[:, 3]) * (1 - math.exp(-3 * max(0, s_))) - (.55 + .35 * q[:, 4]) * max(0, s_) ** 1.25], 1)
        o.set(P_, .013 * (.6 + .6 * q[:, 5]) * (s_ > 0))
        rek.append(o)
    rek += dej_jiskry(jiskry(t, T_TRO + .06, tuple(p), 80, 1.6, .9, .012))
    ukaz(rek)
    zlata(tuple(p + V((.05, -.25, .05))), 6 * u if u > 0 else 0)
    na_tvar((-.75, -2.6, 1.1), (XO, -.92, 1.0), 9)


# ============================================================================ 10) vaříme a rodí se Franta
CKX, CKY = KX + .42, KY + .02                                  # varná deska
T_OKO1, T_OKO2, T_CEP = 45.10, 45.46, 46.02                    # kluk lepí bramboře oči a nasadí čepičku


def para_nad(t, kde, r_=.26, sila=.5, n=4):
    """10 mlha zjednodušená na závoje: pára stoupá z hrnce."""
    for i, zz in enumerate(PARY[:n]):
        f = (t * .42 + i / n) % 1
        zavoj(zz, V(kde) + V((.07 * math.sin(t * 1.3 + i * 2) + .05 * (i - 1.5), -.02 * i, .10 + .62 * f)), r_ * (.55 + .8 * f), sila * math.sin(math.pi * f) ** .8, t * .35 + i * 3)


def Z10(t):
    """Celá rodina za ostrůvkem: kluk míchá, táta pláče nad cibulí, máma koření."""
    jeviste((K, J, M, A))
    odklid("O_stolek", "O_lampa")
    zona("K")
    kamera(k(t, (C10, (KX + .02, -2.05, 1.95)), (C10B, (KX + .10, -1.76, 1.88), "l")), k(t, (C10, (KX - .04, .85, 1.25)), (C10B, (KX + .01, .85, 1.26))), 49, ruka=.003, t=t)
    STOLICKA.matrix_world = T(CKX, KY + .60, 0)
    HRNEC_V.matrix_world = T(CKX, CKY, KZ + .006) @ zv(1.40)
    um = t * 4.6                                               # míchání dokola
    lz = V((CKX + .085 * math.cos(um), CKY + .085 * math.sin(um), KZ + .13))
    vrch = V((CKX + .25 + .05 * math.cos(um), KY + .46 + .03 * math.sin(um), 1.42))
    a = (vrch - lz).normalized()
    NAB.matrix_world = T(*lz) @ Quaternion((0, 0, 1), 0).to_matrix().to_4x4() @ (V((.150, 0, .92)).normalized().rotation_difference(a)).to_matrix().to_4x4() @ zv(.64)

    def poza(t):
        x, y, zz = CKX - .02, KY + .59, .325
        b, n = prostor(x, y, 0)
        u = lz + a * .34
        d = kluk(x, y, 0, zz, bend=7, hlava=(-8 + 5 * math.sin(um), 4), side=2 * math.cos(um))
        d["L"], d["R"] = tuple(u + V((.045, .045, 0))), (x - .17, KY + .37, KZ + .035)
        d.update(Ld=(-.55, -.8, .1), Rd=(.1, -1, -.05), Lp=(-.7, .5, 0), Rp=(0, 0, -1), Lpole=n(.9, .2, -.4), Rpole=n(-.9, .2, -.4), pest=(58, 16), Usmev=1., OboNahoru=.75, Mrk=mrk(t, 42.9, 44.0), Udiv=.25 * w(t, 42.0, 42.6, .1, .2))
        return d
    hraj(K, poza, t)
    se = abs(math.sin((t - C10) * 7.5))                        # krájení
    xj = KX - .50
    PUL = V((KX - .42, KY - .06, KZ + .026))

    def tata(t):
        x, y = xj, KY + .66
        vz = w(t, 43.30, 43.85, .14, .16)                      # vzlykne ke stropu
        d = stoj(J, x, y, 8, hip=(x, y, .915), bend=9 - 8 * vz, hlava=(6, 14 - 30 * vz), R=(PUL.x + .005, PUL.y + .27, KZ + .105 + .070 * se * (1 - vz)), Rd=(0, -.95, -.2), Rp=(.85, 0, -.5), L=(PUL.x + .15, PUL.y + .17, KZ + .080), Ld=(-.45, -.85, -.30), Lp=(-.2, 0, -1), Lpole=(.9, .4, -.5), Rpole=(-.9, .4, -.5), pest=(26, 56))
        d.update(Usmev=-.7, OboNahoru=1., Mrk=max(.45, .95 * vz), Udiv=.55 * vz)
        return d
    hraj(J, tata, t)
    r_ = J.dlan(".R")
    NUZ.matrix_world = T(*(r_ + V((.0, -.02, .005)))) @ R4(0, 98) @ T(0, 0, .02)
    PULKA[0].matrix_world, PULKA[1].matrix_world = T(PUL.x + .05, PUL.y - .02, KZ + .026) @ zv(1.15), T(PUL.x - .10, PUL.y - .05, KZ + .026) @ zv(1.15)

    def mama(t):                                               # směje se, ruka na srdci, druhá na klukově rameni
        x, y = KX - .02, KY + 1.00
        sm = w(t, 42.02, 42.62, .10, .2)
        d = stoj(M, x, y, -4, bend=5 - 4 * sm, hlava=(14 * (1 - sm), 2 - 12 * sm), tilt=5, Usmev=1., OboNahoru=.45, Udiv=.25 * sm, Mrk=max(.9 * sm, mrk(t, 43.5)))
        d.update(R=(x - .04, y - .20, 1.30 + .008 * math.sin(t * 22) * sm), Rd=(.85, -.15, .45), Rp=(0, 1, 0), L=(CKX - .15, KY + .74, 1.255), Ld=(.75, -.5, -.35), Lp=(.2, .1, -1), pest=(14, 14))
        return d
    hraj(M, mama, t)
    # kocour kouká do kamery a tlapkou šoupe koření přes hranu
    T_SOUP, T_PADA = 42.95, 43.42
    ty = float(k(t, (T_SOUP, 0.), (43.12, .3), (T_PADA, 1., "i"), (43.75, 1.), (44.0, 0.)))
    ax, ay = KX - .06, KY - .13
    kocour(lambda t: cici((ax, ay, KZ + .002), -4, t, krk=(6, -8 + 14 * w(t, 43.45, 43.9, .12, .2), 0), Zornice=.7, Usmev=.35, Mrk=mrk(t, 42.6, 44.1), mavni=(12, t * 3), tlapky={"P.L": (.048, -.115 - .185 * ty, .020 + .055 * math.sin(math.pi * min(1, ty * 1.6)) + .02 * ty)}), t)
    pos = max(0, t - T_PADA)
    KOR.matrix_world = T(ax + .055, KY - .335 - .115 * w(t, 43.14, 99, T_PADA - 43.14) - .35 * pos, KZ + .004 - 4.9 * pos ** 2) @ R4(24, 420 * pos)
    rek = [HRNEC_V, NAB, NUZ, KOR, *PULKA]
    for i, (sg, t0) in enumerate(((-1, 42.3), (1, 42.55), (-1, 42.95), (1, 43.35), (-1, 43.6), (1, 43.9))):       # slzy jako hrachy
        u = (t - t0) / .55
        if 0 < u < 1:
            o = klon(KAPKA, 10 + i)
            o.matrix_world = T(*(J.bod("head", (sg * .062, -.165, 1.665)) + V((sg * .10 * u, -.10 * u, .10 * u - .62 * u * u)))) @ zv(1.5)
            rek.append(o)
    ukaz(rek)
    para_nad(t, (CKX + .16, CKY + .34, KZ + .26), .24, .20)
    na_tvar((KX - .2, -1.5, 1.9), (KX + .1, KY + .8, 1.3), 12)


FRX = (nalep(telo_bvh(FRANTA), -.026, .108, 6), nalep(telo_bvh(FRANTA), .025, .112, -8))


def franta(X, u1=1., u2=1., cep=1., pohled=(0., 0.), zor=1., zidle=True, cz=0.):
    """Brambora se samolepkovýma očima; X = spodek; pohled = posun zorniček, zor = jejich velikost, cz = nadskočení čepičky."""
    F = X @ T(0, -.004, .069) if zidle else X
    FRANTA.matrix_world = F
    out = [FRANTA]
    if zidle:
        ZIDL.matrix_world = X
        out.append(ZIDL)
    for (b, zo), P_, u, vpred in zip(FR_OK, FRX, (u1, u2), (.028, 0)):
        if u > .01:
            y = -vpred * max(0, u - 1)                        # vykulené oči se překrývají: levé jde před pravé, aby se neprotnuly
            b.matrix_world = F @ P_ @ T(0, y - .003, 0) @ zv(u)
            zo.matrix_world = F @ P_ @ T(pohled[0] * .010, y - .0036, pohled[1] * .010) @ zv(u * zor, 1, u * zor)
            out += [b, zo]
    if cep > .01:
        FR_CEP.matrix_world = F @ T(.006, .004, .158 + cz) @ R4(0, -6, 12) @ zv(.95 * cep)
        out.append(FR_CEP)
    return out


def Z10_franta(t):
    """„Je to opravdu skromný chlapec“ – jedné bramboře dá oči, čepičku a jméno."""
    jeviste((K, A))
    odklid("O_stolek", "O_lampa", "K_na_ostruvku")
    zona("K", KUCH=120)
    x, y, zz = KX - .10, KY + .70, .325
    STOLICKA.matrix_world = T(x, y, 0)
    fx, fy = KX - .10, KY + .12
    kamera(k(t, (C10B, (KX + .22, -.92, 1.60)), (45.9, (KX + .06, -.72, 1.54), "l"), (46.2, (KX + .02, -.66, 1.52)), (C11, (KX - .02, -.58, 1.52), "l")), k(t, (C10B, (KX - .08, KY + .6, 1.16)), (C11, (KX - .10, KY + .6, 1.15))), 43, ruka=.002, t=t)
    m = 1.45
    X = T(fx, fy, KZ + .004) @ R4(5 * math.sin((t - T_CEP) * 9) * math.exp(-3 * max(0, t - T_CEP)) * (t > T_CEP)) @ zv(m, m, m * (1 - .10 * puls(t, T_CEP, .03, .02, .18)))
    lep = [(T_OKO1, FRX[0], -1), (T_OKO2, FRX[1], 1)]
    po = (.6 * math.sin(max(0, t - 46.3) * 5) * (46.3 < t < 47.0), .55 * w(t, 46.2, 99, .15))
    rek = franta(X, float(t >= T_OKO1) * (1 + .4 * puls(t, T_OKO1, .01, .02, .12)), float(t >= T_OKO2) * (1 + .4 * puls(t, T_OKO2, .01, .02, .12)), 1. if t >= T_CEP else 0., po, zidle=False)

    def poza(t):
        b, n = prostor(x, y, 0)
        d = kluk(x, y, 0, zz, bend=11, hlava=(4 * math.sin(t * 1.6), -1 - 5 * w(t, 46.3, 99, .2)), tilt=6 * w(t, 46.3, 99, .25))
        r0, l0 = V((fx - .17, fy + .14, KZ + .09)), V((fx + .17, fy + .14, KZ + .09))
        rr, ll = r0, l0
        for t0, P_, sg in lep:                                 # pravačka přitiskne oko a couvne
            q = X @ P_ @ V((-.035, -.065, .010)) + V((-.055, .035, .02))
            rr = rr.lerp(q, float(k(t, (t0 - .16, 0.), (t0, 1., "i"), (t0 + .06, 1.), (t0 + .18, 0.))))
        cv = float(k(t, (T_CEP - .34, 0.), (T_CEP - .14, 1.), (T_CEP, 1.), (T_CEP + .22, 0.)))
        dol = float(k(t, (T_CEP - .14, .14), (T_CEP, 0., "i")))
        ll = ll.lerp(X @ V((.055, .06, .170)) + V((.045, .04, dol + .02)), cv)
        hl = w(t, 46.45, 99, .2)                               # pohladí ji
        rr = rr.lerp(X @ V((-.075, .05, .10)) + V((-.05, .05, .02 * math.sin(t * 7))), hl)
        d.update(R=tuple(rr), L=tuple(ll), Rd=(.6, -.75, -.1), Ld=(-.6, -.75, -.1), Rp=(.75, .3, -.5), Lp=(-.75, .3, -.5), Rpole=n(-.9, .3, -.4), Lpole=n(.9, .3, -.4), pest=(26, 30))
        d.update(Usmev=.55 + .45 * w(t, T_CEP, 99, .1), OboNahoru=.55 + .3 * w(t, T_CEP, 99, .1), Soustredeni=.35 * (1 - w(t, T_CEP, 99, .1)), Mrk=mrk(t, 44.7, 46.75))
        return d
    hraj(K, poza, t)
    if T_CEP - .34 < t < T_CEP:
        FR_CEP.matrix_world = T(*(K.dlan(".L") + V((-.05, -.05, -.035)))) @ R4(0, -6, 12) @ zv(m * .95)
        rek.append(FR_CEP)
    kocour(lambda t: cici((KX + .46, KY + .10, KZ + .002), -40, t, krk=(-26, 12, 0), Zornice=.55 + .4 * w(t, T_OKO2, 99, .1), Udiv=.7 * puls(t, T_OKO2 + .05, .08, .25, .2)), t)
    rek += dej_jiskry(jiskry(t, T_CEP, X @ V((0, 0, .15)), 30, .7, .7, .006))
    ukaz(rek)
    na_tvar((KX - .5, -.5, 1.65), (KX - .1, KY + .6, 1.2), 7)


# ============================================================================ 11) tak šťastný a veselý
V_JIDELNE = ("O_stolek", "K_stolicka", "O_lampa", "J_svicen", "N_gulas", "N_gul_zar", "M_cedule")      # co u stolu překáží kameře nebo nápisu
LAV = .48                                                      # sedák lavice
XM, XK, XJJ = DX - .52, DX + .02, DX + .56                     # máma, kluk, táta u stolu


def u_stolu(q, x, t, **kw):
    """Sedí za stolem na lavici čelem k nám."""
    y = DY + .84
    d = dict(hip=(x, y, LAV + .092), yaw=0, pitch=-2, bend=5 + .5 * math.sin(t * 1.9 + x * 5), hlava=(0, 0), L=(x + .20, DY + .36, DZ + .05), R=(x - .20, DY + .36, DZ + .05), Ld=(-.3, -.95, 0), Rd=(.3, -.95, 0), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=(.8, .3, -.6), Rpole=(-.8, .3, -.6), pest=(22, 22),
             fL=(x + .12, y - .42, .12, 8, 0), fR=(x - .12, y - .42, .12, -8, 0))
    d.update(kw)
    return d


def kluk_stul(t, x=None, **kw):
    """Kubmod klečí na lavici, aby viděl přes stůl."""
    y, zz, x = DY + .80, LAV, XK if x is None else x
    d = klek(x, y, 0, zz, L=(x + .16, DY + .36, DZ + .05), R=(x - .16, DY + .36, DZ + .05), Ld=(-.3, -.95, 0), Rd=(.3, -.95, 0))
    d.update(kw)
    return d


FRP = V((DX + .02, DY - .06, DZ + .006))                       # Frantovo místo u stolu
TALIRE = ((XM, DY + .17), (XK - .30, DY - .20), (XJJ - .02, DY + .17), (DX + .02, DY - .28))


def prostreno(t, bez_svicnu=False):
    """Talíře s gulášem, svíčky a hrnec na stole."""
    out = []
    for o, (x, y) in zip(TAL, TALIRE):
        o.matrix_world = T(x, y, DZ + .006) @ R4(40 * x)
        out.append(o)
    HRNEC_V.matrix_world = T(DX + .74, DY - .22, DZ + .006) @ zv(1.0)
    out.append(HRNEC_V)
    return out


def Z11(t):
    """Neon Šťastný a veselý se rozsvítí, kamera sjede k rodině u stolu; máma se ptá diváků."""
    jeviste((K, J, M, A))
    odklid(*V_JIDELNE)
    zona("J", NEON2=20 + 52 * blik(t, 47.68))
    if t < C11B:
        kamera(k(t, (C11, (DX - .04, -1.05, 1.80)), (48.60, (DX - .02, -1.35, 1.78), "l"), (C11B, (DX + .02, -2.20, 1.54), "i")), k(t, (C11, (DX, YG, 2.22)), (48.50, (DX, YG, 2.18)), (C11B, (DX + .02, .85, 1.30))), 51, ruka=.002, t=t)
    else:
        kamera(k(t, (C11B, (DX + .02, -2.20, 1.54)), (C12, (DX - .22, -1.70, 1.50), "l")), k(t, (C11B, (DX + .02, .85, 1.30)), (50.2, (DX - .10, .85, 1.26)), (C12, (DX - .27, .85, 1.23))), 51, ruka=.003, t=t)
    hr = w(t, 49.2, 49.95, .16, .2)                            # „A co vy?“ rukou k divákům
    ot = w(t, 50.0, 51.9, .2, .2)

    def mama(t):
        d = u_stolu(M, XM, t, hlava=(5 * math.sin(t * 1.4) + 6, -2), tilt=5 * ot, bend=5 + 3 * ot)
        d["L"] = tuple(V(d["L"]).lerp(V((XM + .30, DY + .22, 1.16)), hr).lerp(V((XM + .05, DY + .60, .99)), ot))
        d["Ld"] = tuple(V((-.3, -.95, 0)).lerp(V((.35, -.9, .2)), hr).lerp(V((-.85, -.15, .45)), ot))
        d["Lp"] = tuple(V((0, 0, -1)).lerp(V((-.1, .2, 1)), hr).lerp(V((0, 1, 0)), ot))
        d.update(tvar(t, "M", .85, Mrk=mrk(t, 49.15, 50.4, 51.9), OboNahoru=.45 + .4 * max(hr, ot)))
        return d
    hraj(M, mama, t)
    cy = (t * .75) % 1                                         # táta jí

    def tata(t):
        n_ = float(k(cy, (0, 0.), (.40, 1.), (.55, 1.), (1, 0.)))
        d = u_stolu(J, XJJ, t, hlava=(4, 6 - 4 * n_), bend=7 + 3 * n_)
        d["R"] = tuple(V((XJJ - .12, DY + .32, DZ + .20)).lerp(V((XJJ - .11, DY + .50, 1.115)), n_))
        d.update(Rd=(.45, -.65, .25), Rp=(.5, .5, -.6), pest=(22, 52), Usmev=.7, OboNahoru=.5, Udiv=.55 * puls(cy, .30, .10, .12, .1), Mrk=mrk(t, 49.6, 51.2))
        return d
    hraj(J, tata, t)
    p = J.dlan(".R")
    LZ[0].matrix_world = T(*(p + V((.035, -.04, .0)))) @ V((-.35, .30, -.10)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ T(0, 0, -.075)

    def dite(t):
        d = kluk_stul(t, hlava=(-6, 14 - 10 * w(t, 50.6, 99, .3)), Usmev=1., OboNahoru=.7, Mrk=mrk(t, 48.9, 51.0))
        kr = .5 + .5 * math.sin(t * 5)                         # krmí Frantu
        d["R"], d["Rd"], d["pest"] = (XK - .13, DY + .26 - .03 * kr, DZ + .13 + .03 * kr), (.5, -.85, .05), (22, 54)
        return d
    hraj(K, dite, t)
    p = K.dlan(".R")
    LZ[1].matrix_world = T(*(p + V((.03, -.045, .005)))) @ V((-.5, .55, .15)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ T(0, 0, -.075) @ zv(.8)
    rek = prostreno(t) + [LZ[0], LZ[1]] + franta(T(*FRP) @ zv(1.12), pohled=(0, .3), cz=0)
    # Arny si mezitím tlapkou přitáhne kousek masa a dělá, že nic
    q0, q1 = V((TALIRE[1][0] - .075, TALIRE[1][1] + .02, DZ + .050)), V((DX - .575, DY - .165, DZ + .300))
    dos = float(k(t, (50.25, 0.), (50.62, 1., "o"), (50.80, 1.), (51.12, 0.)))
    u = w(t, 50.80, 99, .32)
    zvyk = math.sin((t - 51.1) * 15) * w(t, 51.1, 51.75, .1, .2)
    kocour(lambda t: cici((DX - .66, DY - .17, DZ + .008), 86, t, krk=(-20 - 52 * w(t, 51.35, 99, .18), 6 + 14 * w(t, 49.9, 51.1, .3, .2) + 3 * zvyk, 0), Zornice=.8 + .2 * w(t, 51.35, 99, .2), Usmev=.3 + .5 * w(t, 51.3, 99, .2), Mrk=mrk(t, 51.62), tlapky={"P.R": (-.046, -.115 - .165 * dos, .020 + .050 * math.sin(math.pi * dos) + .035 * dos)}), t)
    if t < 51.14:
        MASO.matrix_world = T(*(q0.lerp(q1, u) + V((0, 0, .05 * math.sin(math.pi * u))))) @ R4(30 + 120 * u, 200 * u)
        rek.append(MASO)
    ukaz(rek)
    para_nad(t, (DX + .74, DY - .22, DZ + .14), .20, .22, 3)
    na_tvar((DX - .5, -1.6, 1.75), (DX - .1, .9, 1.2), 11)


# ============================================================================ 12)–14) Franta
def Z12(t):
    """„Tohle je Franta. Toho nejíme!“"""
    jeviste((K,))
    odklid(*V_JIDELNE, "N_stastny", "N_vesely", "N_stastny.001", "N_vesely.001")
    zona("J")
    x, fx, fy = XK - .13, XK + .15, DY + .16                   # kluk vlevo, Franta vedle něj
    kamera(k(t, (C12, (XK + .09, -1.12, 1.17)), (53.70, (XK + .07, -1.00, 1.15), "l"), (53.88, (XK + .05, -.90, 1.13), "o"), (C13, (XK + .04, -.82, 1.13), "l")), (XK + .035, .70, k(t, (C12, 1.05), (C13, 1.06))), 42, ruka=.002, t=t)
    uk, ne = w(t, 52.70, 53.55, .16, .2), w(t, 53.72, 99, .16)
    kyv = math.sin((t - 53.8) * 15) * ne * (1 - w(t, 54.55, 99, .15))
    X = T(fx, fy, DZ + .006) @ R4(-8 + 4 * kyv) @ zv(1.40 * (1 + .06 * uk))

    def poza(t):
        d = kluk_stul(t, x, bend=8, side=4, hlava=(16 * uk + 9 * kyv - 4 * ne, -8 - 2 * ne), tilt=-5 * uk)
        d["L"] = tuple(X @ V((-.095, .085, .105)))             # levačku má kolem Franty
        d["Ld"], d["Lp"], d["Lpole"] = (.75, -.62, -.05), (.55, .1, -.8), (.7, .5, -.5)
        ukaz_, nej = V((x + .06, DY + .22, 1.03)), V((x - .10, DY + .32, 1.11))
        d["R"] = tuple(V((x - .17, DY + .32, DZ + .06)).lerp(ukaz_, uk).lerp(nej, ne))
        d["Rd"] = tuple(V((.3, -.95, 0)).lerp(V((.95, -.25, -.12)), uk).lerp(V((.05 + .35 * kyv, -.25, 1)), ne))
        d["Rp"] = tuple(V((0, 0, -1)).lerp(V((0, -.3, -1)), uk).lerp(V((.2, -1, 0)), ne))
        d["pest"], d["prst"] = (26, 22 + 36 * max(uk, ne)), ("R", max(uk, ne))
        d.update(tvar(t, "K", .95 - .75 * ne, Mrk=mrk(t, 53.5, 54.8), OboNahoru=.7 * (1 - ne), OboDolu=.85 * ne, Soustredeni=.35 * ne))
        return d
    hraj(K, poza, t)
    rek = franta(X, pohled=(-.25 + .35 * math.sin(t * 2.2) * (1 - ne), .15 + .3 * ne), cz=.016 * puls(t, 52.95, .06, .02, .12))
    HRNEC_V.matrix_world = T(DX + .74, DY - .22, DZ + .006)
    ukaz(rek + [HRNEC_V])
    na_tvar((XK - .5, -.75, 1.5), (XK, .85, 1.1), 6.5)
    svice(t)


def svice(t):
    L_SVICE.location = (DX - .30, DY - .35, DZ + .45)


T_OTOC = 56.20                                                 # táta se podívá, co má na vidličce


def Z13(t):
    """„A koho jsem teda snědl já?“ – z vidličky na něj kouká jedno oko."""
    jeviste((J,))
    odklid(*V_JIDELNE, "N_stastny", "N_vesely", "N_stastny.001", "N_vesely.001")
    zona("J")
    kamera(k(t, (C13, (XJJ - .12, -.95, 1.30)), (56.4, (XJJ - .10, -.80, 1.29), "l"), (56.6, (XJJ - .11, -.66, 1.27)), (C14, (XJJ - .11, -.58, 1.27), "l")), (XJJ - .07, .85, 1.24), 41, ruka=.002, t=t)
    zv_ = w(t, 55.6, 56.05, .3, 9)
    ohl = w(t, T_OTOC, 99, .30)
    pr = w(t, 56.86, 99, .12)                                  # došlo mu to

    def poza(t):
        d = u_stolu(J, XJJ, t, bend=4 - 3 * pr)
        d["R"] = tuple(V((XJJ - .27, DY + .30, DZ + .12)).lerp(V((XJJ - .335, DY + .34, .925)), zv_))
        d.update(Rd=(.30, -.35, .85), Rp=(.8, .5, 0), pest=(22, 56), Rpole=(-.9, .3, -.5))
        d["hlava"] = (-4 - 20 * ohl + 6 * pr, 3 + 2 * ohl - 6 * pr)
        d.update(tvar(t, "J", .10 - .4 * pr, Mrk=max(mrk(t, 55.5, 56.15), 0), OboNahoru=.35 + .65 * pr, PohledP=.55 * ohl, Udiv=max(.75 * usta(t, "J"), .10 + .12 * math.sin(t * 15) * (t < 55.4), .65 * w(t, 57.18, 99, .08))))
        return d
    hraj(J, poza, t)
    p = J.dlan(".R")
    F = T(*(p + V((.030, -.030, .030)))) @ R4(-10, -8, 6) @ T(0, 0, .225) @ R4(0, 180)      # hroty vzhůru
    VID.matrix_world = F
    K_ = F @ T(0, 0, .008) @ R4(0, 180)
    KOUS.matrix_world = K_ @ zv(1.35)
    oc = K_ @ T(.006, -.044, .024) @ R4(8)
    OKO1.matrix_world = oc @ zv(1.45)
    ZOR1.matrix_world = oc @ T(-.006 * (1 - ohl) + .008 * ohl, -.0008, .003) @ zv(1.45)
    rek = prostreno(t) + [VID, KOUS, OKO1, ZOR1]
    ukaz(rek)
    para_nad(t, (XJJ - .02, DY + .17, DZ + .06), .13, .20, 2)
    na_tvar((XJJ - .55, -.65, 1.5), (XJJ - .05, .8, 1.22), 6.5)
    svice(t)


T_SOK = 58.62                                                  # Franta pochopí


def Z14(t):
    """Franta zírá do guláše; z guláše zírá oko na Frantu."""
    jeviste((A,))
    odklid(*V_JIDELNE)
    zona("J", JID=70)
    fx, fy = DX + .02, DY + .10
    sok = w(t, T_SOK, 99, .06)
    kamera(k(t, (C14, (fx + .16, fy - .86, DZ + .36)), (T_SOK, (fx + .08, fy - .74, DZ + .29), "l"), (T_SOK + .12, (fx + .02, fy - .56, DZ + .23), "o"), (KONEC, (fx + .01, fy - .50, DZ + .22), "l")), k(t, (C14, (fx, fy - .10, DZ + .10)), (T_SOK, (fx, fy - .04, DZ + .145)), (T_SOK + .12, (fx, fy, DZ + .195), "o")), 45, roll=dozniva(t, T_SOK, 1.2, 9, 8), ruka=.0015, t=t)
    dol = float(k(t, (C14, 0.), (57.95, 0.), (58.15, 1.), (T_SOK - .10, 1.), (T_SOK + .02, .25)))
    tr = .0012 * math.sin(t * 75) * sok
    X = T(fx + tr, fy, DZ + .006) @ R4(0, 5 * dol - 9 * sok) @ zv(1.55)
    rek = franta(X, 1 + .28 * sok, 1 + .28 * sok, pohled=(.15 * math.sin(t * 3) * (1 - dol), .35 - 1.05 * dol - .1 * sok), zor=1 - .55 * sok, cz=.05 * puls(t, T_SOK, .08, .02, .16))
    P0 = V((fx, fy - .30, DZ + .006))
    TAL[3].matrix_world = T(*P0) @ R4(20) @ zv(1.25)
    a = t * .35
    oc = T(*(P0 + V((.028 * math.sin(a * 2), -.045 + .010 * math.cos(a * 2), .071 + .003 * math.sin(t * 2.6))))) @ R4(0, -52, 6 * math.sin(t * 1.8))
    OKO2.matrix_world, ZOR2.matrix_world = oc @ zv(1.35), oc @ T(.002, -.0008, .0095) @ zv(1.35)
    HRNEC_V.matrix_world = T(DX + .74, DY - .22, DZ + .006)
    rek += [TAL[3], OKO2, ZOR2, HRNEC_V]
    kocour(lambda t: cici((fx - .36, fy + .34, DZ + .008), 24, t, krk=(-10, 6 + 14 * dol, 0), Zornice=.5 + .5 * sok, Usmev=.9), t)
    ukaz(rek)
    para_nad(t, (fx, fy - .30, DZ + .05), .10, .16, 2)
    na_tvar((fx - .35, fy - .75, DZ + .60), (fx, fy, DZ + .15), 2.6)
    svice(t)


ZABERY = [(-1, C2, Z1), (C2, C3, Z2), (C3, C4, Z3), (C4, C4B, Z4), (C4B, C4C, Z4_kapr), (C4C, C4D, Z4_sklo), (C4D, C4E, Z4_neon), (C4E, C5, Z4_sepot), (C5, C5B, Z5_dopis), (C5B, C6, Z5),
          (C6, C6B, Z6), (C6B, C7, Z6_shora), (C7, C7B, Z7_dopis), (C7B, C7C, Z7_kometa), (C7C, C7D, Z7_dopad), (C7D, C8, Z7_dopis), (C8, C8B, Z8), (C8B, C8C, Z8_obavy), (C8C, C9, Z8_viko), (C9, C9B, Z9), (C9B, C10, Z9_slava),
          (C10, C10B, Z10), (C10B, C11, Z10_franta), (C11, C12, Z11), (C12, C13, Z12), (C13, C14, Z13), (C14, KONEC + 1, Z14)]


def nastav(t):
    okoli(t)
    next(f for a, b, f in ZABERY if a <= t < b)(t)
    L_SVICE.data.energy *= 1 + .10 * math.sin(t * 11) + .07 * math.sin(t * 17.3 + 1)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv and argv[0] == "render":
        renderuj(nastav, int(argv[1]), int(argv[2]))
