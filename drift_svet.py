"""
Svět filmu „Bokem na Ještěd“: zasněžený noční kopec s vracečkami, smrkový les, zamrzlý potok s tůní, neonové šipky, ohně v sudech,
sněhuláci jako diváci, plošina s Ještědem, světla města v údolí, noční obloha a ohňostroj.
Osy: do kopce +Y, trať z drift_cas; auta jedou k −Y svého prostoru.
Zkouška:  blender -b --factory-startup -P drift_svet.py -- výstup.png x,y,z cx,cy,cz fov
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus_domy import *            # noqa: E402,F403 – jadro3d, stavebnice, mlha, PBR povrchy
import drift_cas as DC          # noqa: E402
from drift_cas import JESTED, R_VRCH, SIRKA, VRCH, VYSKA, draha          # noqa: E402

RR = random.Random(67)
bpy.context.preferences.filepaths.save_version = 0
# ============================================================================ 6 mlha: barvu bere z oblohy, u Ještědu fialová, popředí čisté
SEVER = V((.0, 1, .10)).normalized()
for n_, i_, v_ in (("dosah", 1, 165.), ("barva", 6, srgb("#2A3F7E")), ("barva", 7, srgb("#7A4FA8")), ("svit", 1, .62)):
    MLHA.nodes[n_].inputs[i_].default_value = v_
for n_ in MLHA.nodes:
    if n_.type == "VECT_MATH":
        n_.inputs[1].default_value = -SEVER
    if n_.type == "MAP_RANGE" and n_.inputs[2].default_value == 15.:
        n_.inputs[1].default_value, n_.inputs[2].default_value = 30., 110.

# ============================================================================ 2–5 povrchy: ujetý sníh matný, led a mokrý asfalt lesklé
SNI, SNI2 = pbr("dr_snih", "#DCE6FA", "snih", 2.8, .9, (.5, .95), .1, kon=.45), pbr("dr_snih2", "#BECCEB", "snih", 1.9, 1.3, (.35, .85), .1, kon=.7)
LED_ = pbr("dr_led", "#7F9CD6", "snih", 1.3, 1.0, (.10, .38), .1, kon=.8)
ASFA = pbr("dr_asfalt", "#2C3450", "asfalt", 1.9, 1.7, (.22, .55), .12, kaluze=(.5, .45, .56))
KURA, SKAL = pbr("dr_kura", "#5E4A44", "kura", 1.1, 1.4, (.7, 1.), .35), pbr("dr_skala", "#5D6480", "kamen", 1.9, 1.4, (.55, .95), .2)
JEHL, JEHL2, JEHL3 = sm("dr_jehlici", "#1D4A48", .85), sm("dr_jehlici2", "#28605A", .85), sm("dr_jehlici3", "#16393E", .9)
for m_ in (JEHL, JEHL2, JEHL3):                                # 9 světlo prosvítá větvemi
    bsdf(m_).inputs["Transmission Weight"].default_value = 0
CER, BIL, ORZ, CRV, KOV_, DRV = sm("dr_cerna", "#12141F", .5), sm("dr_bila", "#F2F4FC", .6), sm("dr_oranz", "#F0702A", .55), sm("dr_cervena", "#D8323A", .5), sm("dr_kov", "#8D97B0", .35, .7), pbr("dr_drevo", "#8A6242", "prkna", 1.1, 1., (.5, .9), .35)
N_RU, N_AZ, N_FI, N_OR = (sm("dr_neon_" + j, c, em=e) for j, c, e in (("ruz", "#FF3FA8", 6.), ("azur", "#27DDFF", 5.), ("fial", "#9B5CFF", 5.5), ("oranz", "#FF8A2E", 6.)))
ODR, OKNO, OHNE = sm("dr_odraz", "#FF9A3C", em=1.6), sm("dr_okno", "#FFCE86", em=2.6), sm("dr_ohen", "#FF9A38", em=7.)
VODA = mat("dr_voda", "#0B1734", .03)
vl_ = uzel(VODA.node_tree, "ShaderNodeTexNoise", Scale=1.6, Detail=2.)
bu_ = VODA.node_tree.nodes.new("ShaderNodeBump")
bu_.inputs["Strength"].default_value, bu_.inputs["Distance"].default_value = .16, .05
VODA.node_tree.links.new(vl_.outputs[0], bu_.inputs["Height"]), VODA.node_tree.links.new(bu_.outputs[0], bsdf(VODA).inputs["Normal"])
mlz(VODA)

# ============================================================================ terén: mezi vracečkami se plynule prolíná výška nejbližších úseků
TUNE = (30., 178., 11.5, 6.5, 24.6)                            # tůň pod třetím úsekem: střed, poloosy, hladina
_krok = 8
_P = np.concatenate([np.stack([DC.RX, DC.RY, DC.RZ_], 1)[::_krok], [(VRCH[0] + r_ * math.cos(a), VRCH[1] + r_ * math.sin(a), VYSKA) for r_ in (0, 9, 18, 24) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)],
                     [(JESTED[0] + dx, JESTED[1] + dy, VYSKA + 5) for dx in (-16, 0, 16) for dy in (-14, 0, 14)], [(x, -45, -4) for x in range(-90, 140, 15)], [(x, 380, VYSKA - 6) for x in range(-110, 130, 15)],
                     [(-120, y, max(-3, .13 * y - 4)) for y in range(-40, 380, 20)], [(170, y, max(-3, .13 * y - 4)) for y in range(-40, 380, 20)]])
_sum = [(RR.uniform(0, 6.28), RR.uniform(0, 6.28), a, f) for a, f in ((1.3, .055), (.7, .13), (.30, .31), (.12, .8))]


def teren(X, Y):
    """Výška terénu a vzdálenost od silnice nebo plošiny (pole i čísla)."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    sh = X.shape
    q = np.stack([X.ravel(), Y.ravel()], 1)
    z, d = np.empty(len(q)), np.empty(len(q))
    for i in range(0, len(q), 4000):
        D2 = ((q[i:i + 4000, None] - _P[None, :, :2]) ** 2).sum(2)
        w = 1 / (D2 + 2.) ** 2.2
        z[i:i + 4000] = (w * _P[:, 2]).sum(1) / w.sum(1)
        d[i:i + 4000] = np.sqrt(((q[i:i + 4000, None] - np.stack([DC.RX, DC.RY], 1)[None, ::4]) ** 2).sum(2).min(1))
    dv = np.hypot(q[:, 0] - VRCH[0], q[:, 1] - VRCH[1])
    d = np.minimum(d, np.maximum(0, dv - R_VRCH + SIRKA))
    dale = np.clip((d - 6) / 16, 0, 1)
    for a, b, v, f in _sum:
        z += dale * v * np.sin(q[:, 0] * f + a + 1.3 * np.sin(q[:, 1] * f * .7 + b)) * np.cos(q[:, 1] * f * .9 + b)
    z += .62 * np.exp(-((d - 5.6) / 1.05) ** 2) * (.75 + .45 * np.sin(q[:, 0] * 1.1 + 2 * np.sin(q[:, 1] * .9)))      # mantinel z odhrnutého sněhu
    tx, ty, ta, tb_, th = TUNE
    e = np.hypot((q[:, 0] - tx) / ta, (q[:, 1] - ty) / tb_)
    k_ = np.clip((1.55 - e) / .5, 0, 1)
    k_ = k_ * k_ * (3 - 2 * k_) * np.clip((d - 4.6) / 2, 0, 1)
    z = z * (1 - k_) + (th - .9) * k_
    return z.reshape(sh), d.reshape(sh)


vyska = lambda x, y: float(teren([x], [y])[0][0])


def sit(jm, X, Y, Zz, vyber, mm=(SNI, SNI2)):
    """Low-poly síť z mřížky bodů; vyber(i střed plošek) → číslo materiálu, −1 = vynechat."""
    n, m = X.shape
    v = np.stack([X, Y, Zz], 2).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j).ravel()
    F = np.stack([a, a + m, a + m + 1, a + 1], 1)
    c = v[F].mean(1)
    k_ = vyber(c)
    F, k_ = F[k_ >= 0], k_[k_ >= 0]
    me = bpy.data.meshes.new(jm)
    me.from_pydata(v.tolist(), [], F.tolist())
    for x in mm:
        me.materials.append(x)
    me.polygons.foreach_set("material_index", k_.astype(np.int32))
    me.update()
    o = bpy.data.objects.new(jm, me)
    sc.collection.objects.link(o)
    if len(me.polygons) and me.polygons[0].normal.z < 0:
        me.flip_normals()
    return uvm(o)


def zeme():
    x, y = np.concatenate([np.arange(-118, -34, 6), np.arange(-34, 98, 1.5), np.arange(98, 170, 6)]), np.concatenate([np.arange(-44, 0, 3), np.arange(0, 372, 1.5)])
    Y, X = np.meshgrid(y, x)
    q = np.random.default_rng(3)
    X, Y = X + q.uniform(-.35, .35, X.shape), Y + q.uniform(-.35, .35, X.shape)
    Zz, d = teren(X, Y)
    Zz = Zz - .30 * (d < 6.4)
    sit("Zeme", X, Y, Zz, lambda c: (np.sin(c[:, 0] * .31 + 2 * np.sin(c[:, 1] * .23)) > .55).astype(int))
    # ---- silnice: pruh se zubatými kraji; uprostřed led a holý asfalt v kolejích, po stranách ujetý sníh a mantinely
    s = np.arange(-14, DC.DELKA + 4, .55)
    b = np.concatenate([[-7.0, -6.2, -5.4, -4.7], np.arange(-4.05, 4.1, .45), [4.7, 5.4, 6.2, 7.0]])
    vl = lambda si: b + (np.abs(b) < 5) * .34 * np.sin(si * .16 + 1.9 * np.arange(len(b)) + .8 * np.sin(si * .07))      # pruhy se vlní jako stopy po driftu
    A = np.array([[draha(si, bi)[:3] for bi in vl(si)] for si in s])
    h = teren(A[..., 0], A[..., 1])[0]
    kr = np.clip((np.abs(b) - 3.9) / 1.2, 0, 1)[None]
    Zr = A[..., 2] * (1 - kr) + (h + .04) * kr - .26 * (np.abs(b)[None] > 6.9)
    Zr += q.uniform(-.022, .022, Zr.shape) * (np.abs(b)[None] < 5) - .035 * (np.abs(np.abs(b) - 1.3) < .6)[None] * (.6 + .4 * np.sin(s * .7))[:, None]
    bb = np.repeat(((b[1:] + b[:-1]) / 2)[None], len(s) - 1, 0).ravel()
    ss = np.repeat(((s[1:] + s[:-1]) / 2)[:, None], len(b) - 1, 1).ravel()
    dv = np.hypot(A[:-1, 13, 0] - VRCH[0], A[:-1, 13, 1] - VRCH[1])
    pl = np.repeat((dv < R_VRCH - 1)[:, None], len(b) - 1, 1).ravel()

    def vyber(c):
        n = np.sin(ss * .085 + bb * 4.1) + .7 * np.sin(ss * .19 + bb * 7.7) + .25 * np.sin(ss * .9 + bb * 3)
        kol = np.exp(-((np.abs(bb) - 1.7) / .55) ** 2)
        k_ = np.where(n + 1.5 * kol > 1.2, 2, np.where(n > .1, 1, 0))
        k_ = np.where((k_ == 2) & (n > 1.15), 3, k_)
        k_ = np.where(np.abs(bb) > 3.9 + .35 * np.sin(ss * .9), np.where(q.random(len(ss)) < .25, 1, 0), k_)
        return np.where(pl, -1, k_)
    sit("Silnice", A[..., 0], A[..., 1], Zr, vyber, (SNI, SNI2, LED_, ASFA))
    # ---- plošina nahoře: ujetý sníh v soustředných kruzích
    r_, a = np.concatenate([np.arange(0, R_VRCH + 1.5, .9), [R_VRCH + 2.6]]), np.linspace(0, 2 * math.pi, 97)
    Ra, An = np.meshgrid(r_, a, indexing="ij")
    X, Y = VRCH[0] + Ra * np.cos(An), VRCH[1] + Ra * np.sin(An)
    Zp = np.where(Ra > R_VRCH + 2, VYSKA - .5, VYSKA + .012 + q.uniform(-.012, .012, X.shape))
    sit("Plosina", X, Y, Zp, lambda c: np.where(np.sin(np.hypot(c[:, 0] - VRCH[0], c[:, 1] - VRCH[1]) * 1.1 + np.sin(c[:, 0] * .5)) > .5, 1, 0))
    n = 40
    o = Obj("Tune")
    o.poly([(TUNE[0] + TUNE[2] * 1.5 * math.cos(2 * math.pi * i / n), TUNE[1] + TUNE[3] * 1.5 * math.sin(2 * math.pi * i / n), TUNE[4]) for i in range(n)], VODA)
    for i in range(16):                                        # ledové kry a kameny se sněhem
        a, e = RR.uniform(0, 6.28), RR.uniform(.75, 1.2)
        x_, y_, w_ = TUNE[0] + TUNE[2] * e * math.cos(a), TUNE[1] + TUNE[3] * e * math.sin(a), RR.uniform(.35, 1.1)
        if i % 2:
            o.ball((x_, y_, TUNE[4] - .05), (w_ * .8, w_ * .6, w_ * .5), SKAL, 1).ball((x_, y_, TUNE[4] + w_ * .22), (w_ * .66, w_ * .5, w_ * .30), SNI, 1)
        else:
            o.poly([(x_ + w_ * RR.uniform(.7, 1.1) * math.cos(q_), y_ + w_ * RR.uniform(.7, 1.1) * math.sin(q_), TUNE[4] + .02) for q_ in np.linspace(0, 6.28, 7)[:-1]], LED_)
    o.done()


# ============================================================================ les
def smrk(jm, v, sirka, pater, seme):
    """Zasněžený smrk: roztřepená patra větví, na každém čepice sněhu, dole tmavý podrost."""
    q, o = random.Random(seme), Obj(jm)
    o.cyl((0, 0, -.6), (0, 0, v * .5), .035 * v, .022 * v, KURA, 7)
    for i in range(pater):
        u = i / pater
        z0, dz, r_ = v * (.10 + .84 * u), v * (.30 - .10 * u), v * sirka * (1 - u) ** .85 + .02 * v
        n, f = 11 - 4 * (u > .5), q.uniform(0, 6)
        kraj = [(r_ * (1. if j % 2 else .74) * q.uniform(.86, 1.12), f + 2 * math.pi * j / (2 * n), -.10 * v * (1 - u) * (1. if j % 2 else .45) * q.uniform(.7, 1.2)) for j in range(2 * n)]
        T0 = V((q.uniform(-.01, .01) * v, q.uniform(-.01, .01) * v, z0 + dz))
        B = [V((a * math.cos(b), a * math.sin(b), z0 + c)) for a, b, c in kraj]
        for j in range(2 * n):
            a, b = B[j], B[(j + 1) % (2 * n)]
            o.poly([a, b, T0], (JEHL, JEHL2, JEHL)[j % 3]), o.poly([b, a, V((0, 0, z0 + .04 * v))], JEHL3)
            c, d = a.lerp(T0, .30 + .16 * (j % 2)), b.lerp(T0, .30 + .16 * ((j + 1) % 2))
            zd = V((0, 0, .012 * v))
            o.poly([c + zd, d + zd, T0 + zd], SNI), o.poly([a.lerp(T0, .16) + zd * .6, b.lerp(T0, .16) + zd * .6, d + zd, c + zd], SNI2 if j % 3 else JEHL2)
    return o.done()


def les():
    vzory = [smrk("Smrk0", 9.5, .20, 7, 1), smrk("Smrk1", 7.2, .24, 6, 2), smrk("Smrk2", 12.5, .17, 9, 3), smrk("Smrk3", 4.2, .28, 5, 4), smrk("Smrk4", 2.4, .32, 4, 5)]
    for o in vzory:
        o.location = (0, 0, -200)
    q = np.random.default_rng(11)
    P = np.stack([q.uniform(-70, 130, 5200), q.uniform(-34, 372, 5200)], 1)
    z, d = teren(P[:, 0], P[:, 1])
    dj, dt = np.hypot(P[:, 0] - JESTED[0], P[:, 1] - JESTED[1]), np.hypot((P[:, 0] - TUNE[0]) / TUNE[2], (P[:, 1] - TUNE[1]) / TUNE[3])
    ok = (d > 8.2) & (dj > 27) & (np.hypot(P[:, 0] - draha(*DC.PATRIK)[0], P[:, 1] - draha(*DC.PATRIK)[1]) > 3.4) & (dt > 1.7) & ~((np.abs(P[:, 0] - VRCH[0]) < 20) & (P[:, 1] > VRCH[1])) & (q.random(len(P)) < np.clip(1.35 - d / 75, .25, 1))
    vz, n, mriz = 2.9, 0, {}
    for (x, y), zz, dd in zip(P[ok], z[ok], d[ok]):
        kl = (int(x // vz), int(y // vz))
        if any((x - a) ** 2 + (y - b) ** 2 < vz * vz for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in mriz.get((kl[0] + i, kl[1] + j), ())):
            continue
        mriz.setdefault(kl, []).append((x, y))
        i = int(q.integers(0, 5) if dd < 14 else q.integers(0, 3))
        o = bpy.data.objects.new(f"Strom{n}", vzory[i].data)
        sc.collection.objects.link(o)
        m = q.uniform(.8, 1.25)
        o.location, o.rotation_euler, o.scale = (x, y, zz - .1), (0, 0, q.uniform(0, 6.28)), (m, m, m * q.uniform(.92, 1.12))
        n += 1
    print("stromů", n, flush=True)
    return vzory


# ============================================================================ okolí trati: tyče, neonové šipky, sudy s ohněm, sněhuláci, závora
def sipka(o, s, bok, sm_, m):
    """Neonová šipka u vnější strany vracečky."""
    x, y, z, yaw, _ = draha(s, bok)
    z = vyska(x, y)
    n = V((*draha(s, 0)[:2], z)) - V((x, y, z))
    n.z = 0
    n = (n.normalized() * .75 + Rz(yaw + 180) @ V((0, -1, 0)) * .65).normalized()
    u = Z_.cross(n)
    c = V((x, y, z + 1.25))
    kvadr(o, c - n * .05, u * .85, n * .03, Z_ * .48, CER)
    for d in (-.62, .62):
        o.cyl(c + u * d - n * .1 - Z_ * 1.5, c + u * d - n * .1 + Z_ * .4, .035, .035, KOV_, 6)
    for i in (-1, 0, 1):
        a, b, e = c + u * (i * .46 - sm_ * .14) + Z_ * .30, c + u * (i * .46 + sm_ * .16), c + u * (i * .46 - sm_ * .14) - Z_ * .30
        o.cyl(a, b, .040, .040, m, 6).cyl(b, e, .040, .040, m, 6)


def snehulak_(o, x, y, yaw, druh):
    z = vyska(x, y) - .1
    M = lambda dx, dy, h: tuple(tel(x, y, yaw, (dx, dy, 0)) + V((0, 0, z + h)))
    for h, r_ in ((.45, .44), (1.05, .32), (1.52, .235)):
        o.ball(M(0, 0, h), (r_, r_, r_ * .92), SNI)
    o.cyl(M(0, -.20, 1.52), M(0, -.52, 1.49), .038, .004, ORZ, 6)
    for a in (-.085, .085):
        o.ball(M(a, -.21, 1.60), (.030,) * 3, CER, 1)
    bar = (CRV, N_AZ, N_RU, ORZ)[druh % 4]
    o.cyl(M(0, 0, 1.27), M(0, 0, 1.35), .26, .25, (CRV, ORZ, JEHL2, CRV)[druh % 4], 10)
    if druh % 3 == 0:
        o.cyl(M(0, 0, 1.70), M(0, 0, 1.74), .27, .27, CER, 9).cyl(M(0, 0, 1.74), M(0, 0, 2.02), .175, .165, CER, 9)
    else:                                                      # helma nebo čelovka
        o.ball(M(0, .02, 1.60), (.25, .25, .21), ORZ if druh % 2 else CRV, 1)
    for s_ in (-1, 1):
        o.cyl(M(s_ * .28, 0, 1.10), M(s_ * .60, -.10, 1.75), .018, .012, KURA, 5)
    o.cyl(M(.60, -.10, 1.55), M(.60, -.10, 2.0), .028, .028, bar if bar.name.startswith("dr_neon") else N_OR, 6)      # svítící tyčinka


OHNE_M, SUDY = [], []


def okoli():
    o = Obj("Trat")
    for i, s in enumerate(np.arange(2, DC.DELKA - 6, 9.)):
        for sg in (-1, 1):
            x, y, z, *_ = draha(s + 4.5 * (sg > 0), sg * 5.0)
            z = vyska(x, y)
            for k_ in range(5):
                o.cyl((x, y, z - .3 + .42 * k_), (x, y, z - .3 + .42 * (k_ + 1)), .032, .032, ORZ if k_ % 2 else CER, 5)
            o.cyl((x, y, z + 1.55), (x, y, z + 1.68), .036, .036, ODR, 5).ball((x, y, z + 1.80), (.07, .07, .05), SNI, 1)
    for s0, sg, m in ((47, 1, N_AZ), (113, -1, N_RU), (201, 1, N_AZ), (285, -1, N_FI), (363, 1, N_RU)):      # vně zatáčky; sg = na kterou stranu ukazují
        for i in range(4 if s0 not in (47, 363) else 3):
            sipka(o, s0 + i * 7.5, 6.9 * (1 if sg > 0 else -1) * (1), -sg, m)
    for s, bok in ((16, 6.8), (16, -6.8), (124, 7.6), (212, -7.6), (296, 7.6), (262, -6.8), (148, -6.6), (150, 6.8)):      # sudy s ohněm
        x, y, *_ = draha(s, bok)
        z = vyska(x, y)
        o.cyl((x, y, z - .2), (x, y, z + .85), .30, .30, KOV_, 12).cyl((x, y, z + .84), (x, y, z + .86), .27, .27, OHNE, 10)
        for h in (.18, .52):
            o.cyl((x, y, z + h), (x, y, z + h + .03), .315, .315, CER, 12)
        SUDY.append((x, y, z + .9))
    for i, (s, bok) in enumerate(((112, 7.9), (118, 8.4), (133, 8.0), (207, -8.2), (215, -8.6), (222, -8.0), (288, 8.2), (300, 8.5), (306, 8.0), (54, 7.8), (60, 8.2), (144.5, 7.4), (152, 7.6))):
        x, y, _, yaw, _ = draha(s, bok)
        c = draha(s - 5, 0)
        snehulak_(o, x, y, math.degrees(math.atan2(c[0] - x, -(c[1] - y))), i)
    # ---- závora a cedule UZAVŘENO dole pod startem
    x, y, z, yaw, _ = draha(-3)
    for sg in (-1, 1):
        o.cyl((x + sg * 4.6, y, z - .2), (x + sg * 4.6, y, z + 1.3), .09, .09, CRV, 8)
    c = draha(151, 7.1)
    x, y = c[:2]
    z, n = vyska(x, y), (V((draha(146, 0)[0], draha(146, 0)[1], 0)) - V((x, y, 0))).normalized()
    u = Z_.cross(n)
    for d in (-.7, .7):
        o.cyl(V((x, y, z - .3)) + u * d, V((x, y, z + 2.3)) + u * d, .045, .045, DRV, 6)
    kvadr(o, V((x, y, z + 1.75)), u * 1.05, n * .035, Z_ * .52, CRV), kvadr(o, V((x, y, z + 1.75)) + n * .03, u * .98, n * .015, Z_ * .45, BIL), kvadr(o, V((x, y, z + 2.32)), u * 1.08, n * .10, Z_ * .06, SNI)
    Mc = Matrix((u, Z_, n)).transposed().to_4x4()
    for t, v, h, m in (("UZAVŘENO", .30, 1.90, CRV), ("SILVESTROVSKÝ DRIFT", .125, 1.55, CER)):
        napis("Cedule_" + t[:4], t, v, (0, 0, 0), m).matrix_world = T(V((x, y, z + h)) + n * .055) @ Mc
    # ---- světelný řetěz přes start
    a, b = V((*draha(150, 6.4)[:2], draha(150)[2] + 4.6)), V((*draha(150, -6.4)[:2], draha(150)[2] + 4.6))
    for p in (a, b):
        o.cyl(p - Z_ * 5, p + Z_ * .1, .07, .06, DRV, 7)
    pp = a
    for i in range(1, 25):
        q = a.lerp(b, i / 24) - Z_ * 1.0 * math.sin(math.pi * i / 24)
        o.cyl(pp, q, .012, .012, CER, 3).ball(q - Z_ * .09, (.075,) * 3, (N_RU, N_OR, N_AZ)[i % 3], 1)
        pp = q
    o.done()
    me = bpy.data.meshes.new("Plamen")                         # plameny v sudech: tři vrstvy jehlanů, mihotají se
    for i, (x, y, z) in enumerate(SUDY):
        p = Obj(f"Plamen{i}")
        for k_, (r_, h, m) in enumerate(((.24, .85, ORZ_), (.17, .62, OHNE), (.10, .40, ZLU_))):
            for j in range(3):
                w_ = 2.1 * j + k_
                p.cyl((.07 * math.cos(w_), .07 * math.sin(w_), 0), (.05 * math.cos(w_ * 2), .05 * math.sin(w_ * 2), h * (1 - .16 * j)), r_ * .7, .01, m, 5)
        q = p.done()
        q.location, q.visible_shadow = (x, y, z - .05), False
        OHNE_M.append(q)


ORZ_, ZLU_ = sm("dr_plamen0", "#FF5A1E", em=4.), sm("dr_plamen2", "#FFE08A", em=9.)


# ============================================================================ králík Patrik: malinký domeček u krajnice a stánek s kapustičkou
PAT = {}


def patrik_dum():
    s0, bok = DC.PATRIK
    x, y, _, yaw, _ = draha(s0, bok)
    z, c = vyska(x, y) + .05, draha(s0, 0)
    M = T(x, y, z) @ R4(math.degrees(math.atan2(c[0] - x, -(c[1] - y))))       # −Y míří na silnici
    KAP, KAP2, SRS, SRS2, RUZ = sm("dr_kapusta", "#8FD14F", .6), sm("dr_kapusta2", "#5FAE3C", .65), sm("dr_kralik", "#F4EEE6", .95), sm("dr_kralik2", "#D9CFC6", .95), sm("dr_kralik3", "#F0A3AE", .8)
    PRK, ZEL = pbr("dr_domek", "#C2453A", "prkna", .7, 1., (.6, .9), .3), sm("dr_marky", "#2F9E57", .8)
    def kapusta(o, p, r_):
        p = V(p)
        o.ball(p, (r_, r_, r_ * .92), KAP, 2)
        for i in range(6):                                     # vnější listy
            a = i * 1.047 + p.x * 9
            u, n = V((-math.sin(a), math.cos(a), 0)), V((math.cos(a), math.sin(a), 0))
            q = [p + n * r_ * .55 - Z_ * r_ * .85, p + n * r_ * 1.04 + u * r_ * .62 - Z_ * r_ * .1, p + n * r_ * 1.22 + Z_ * r_ * .55, p + n * r_ * 1.04 - u * r_ * .62 - Z_ * r_ * .1]
            o.poly(q, KAP2 if i % 2 else KAP), o.poly(q[::-1], KAP2)
    o = Obj("Patrik_dum")                                      # domeček: prkna, bílé rámy, střecha pod sněhem, komín, svítící okno a dvířka
    hx, hy = .95, .55
    for (a, b) in (((-.55, -.45), (.55, -.45)), ((.55, -.45), (.55, .45)), ((.55, .45), (-.55, .45)), ((-.55, .45), (-.55, -.45))):
        o.poly([(hx + a[0], hy + a[1], -.3), (hx + b[0], hy + b[1], -.3), (hx + b[0], hy + b[1], .82), (hx + a[0], hy + a[1], .82)], PRK)
    for y_ in (-.45, .45):
        q = [(hx - .55, hy + y_, .82), (hx + .55, hy + y_, .82), (hx, hy + y_, 1.38)]
        o.poly(q if y_ < 0 else q[::-1], PRK)
    for sg in (-1, 1):
        for h, m, e in ((0, DRV, 0), (.05, SNI, .02), (.11, SNI, -.01)):
            q = [V((hx + sg * (.72 + e), hy - .60 - e, .64 + h)), V((hx + sg * (.72 + e), hy + .60 + e, .64 + h)), V((hx, hy + .60 + e, 1.42 + h)), V((hx, hy - .60 - e, 1.42 + h))]
            o.poly(q, m), o.poly(q[::-1], m)
        o.cyl((hx + sg * .55, hy - .46, -.2), (hx + sg * .55, hy - .46, .82), .035, .035, BIL, 5)
    o.box((hx - .22, hy - .455, .32), (.34, .03, .66), BIL).box((hx - .22, hy - .47, .31), (.27, .03, .59), JEHL2).ball((hx - .13, hy - .49, .32), (.02,) * 3, ZLU_, 1)
    o.box((hx + .25, hy - .455, .48), (.34, .03, .34), BIL).box((hx + .25, hy - .47, .48), (.27, .02, .27), OKNO).box((hx + .25, hy - .485, .48), (.025, .02, .27), BIL).box((hx + .25, hy - .485, .48), (.27, .02, .025), BIL).box((hx + .25, hy - .50, .30), (.38, .10, .04), SNI)
    o.cyl((hx, hy - .47, 1.05), (hx, hy - .50, 1.05), .11, .11, BIL, 10).box((hx + .30, hy + .15, 1.32), (.15, .15, .36), SKAL).box((hx + .30, hy + .15, 1.53), (.20, .20, .06), SNI)
    # ---- stánek
    for x_ in (-.95, .02):
        o.cyl((x_, -.42, -.3), (x_, -.42, 1.12), .025, .025, DRV, 5).cyl((x_, .10, -.3), (x_, .10, 1.32), .025, .025, DRV, 5)
    for i in range(8):
        a, b = -1.05 + 1.17 * i / 8, -1.05 + 1.17 * (i + 1) / 8
        q = [(a, -.52, 1.08), (b, -.52, 1.08), (b, .16, 1.34), (a, .16, 1.34)]
        o.poly(q, ZEL if i % 2 else BIL), o.poly(q[::-1], BIL), o.poly([(a, -.52, 1.08), ((a + b) / 2, -.525, .98), (b, -.52, 1.08)], ZEL if i % 2 else BIL)
    o.box((-.46, -.34, .36), (1.06, .34, .04), DRV).box((-.46, -.50, .20), (1.06, .03, .34), DRV)
    for i in range(5):
        kapusta(o, (-.88 + .19 * i, -.40, .47), .085)
    for i in range(3):
        kapusta(o, (-.80 + .19 * i, -.27, .47), .085)
    kapusta(o, (-.71, -.34, .60), .08)
    o.cyl((.14, -.40, .92), (.14, -.40, 1.04), .05, .04, OHNE, 6).cyl((.02, -.42, 1.10), (.14, -.42, 1.10), .012, .012, KOV_, 4)
    o = o.done()
    o.matrix_world = M
    c_ = Obj("Patrik_cedule").box((-.46, -.56, 1.27), (.98, .03, .24), BIL).box((-.46, -.55, 1.27), (1.04, .03, .30), DRV).box((-.46, -.55, 1.44), (1.08, .08, .05), SNI).done()
    c_.matrix_world = M
    for jm, t, v, p, m in (("Patrik_n1", "KAPUSTIČKA", .135, (-.46, -.580, 1.275), JEHL2), ("Patrik_n2", "PATRIK", .13, (hx, hy - .53, .93), BIL)):
        n = napis(jm, t, v, (0, 0, 0), m)
        n.matrix_world = M @ T(*p) @ R4(90, "X")
    kr = Obj("Patrik_telo")                                    # králík: zavalité tělo, bílé bříško, packy, šála
    kr.ball((0, 0, .17), (.155, .150, .19), SRS, 2).ball((0, -.055, .15), (.115, .11, .145), BIL, 2).ball((0, .15, .10), (.055,) * 3, BIL, 1)
    for sg in (-1, 1):
        kr.ball((sg * .10, -.10, .03), (.055, .10, .035), SRS2, 1)
    kr.cyl((0, 0, .325), (0, 0, .37), .115, .105, CRV, 10).box((.06, -.115, .27), (.05, .02, .13), CRV, ry=8)
    hl = Obj("Patrik_hlava")                                   # počátek v krku
    hl.ball((0, 0, .12), (.135, .125, .125), SRS, 2).ball((0, -.095, .085), (.070, .055, .050), BIL, 1).ball((0, -.150, .108), (.020, .014, .014), RUZ, 1)
    hl.box((-.011, -.135, .045), (.020, .012, .034), BIL).box((.011, -.135, .045), (.020, .012, .034), BIL)
    for sg in (-1, 1):
        hl.ball((sg * .062, -.105, .148), (.030, .018, .036), CER, 2).ball((sg * .054, -.122, .162), (.010, .006, .011), BIL, 1)
        for j in range(3):
            hl.cyl((sg * .05, -.13, .09), (sg * .17, -.12, .075 + .022 * j), .0022, .001, BIL, 3)
    uc = []
    for sg, jm in ((1, "L"), (-1, "P")):
        e = Obj("Patrik_ucho" + jm)
        e.ball((0, 0, .15), (.042, .022, .16), SRS, 2).ball((0, -.012, .15), (.025, .014, .125), RUZ, 1)
        uc.append(e.done())
    vi = Obj("Patrik_vicka")
    for sg in (-1, 1):
        vi.ball((sg * .062, -.105, .148), (.034, .022, .040), SRS2, 2)
    ru = Obj("Patrik_ruka")                                    # packa s hlávkou: počátek v rameni
    ru.cyl((0, 0, 0), (-.03, -.13, .02), .035, .030, SRS, 7).ball((0, -.14, .02), (.036,) * 3, BIL, 1)
    kapusta(ru, (-.075, -.17, .10), .085)
    dr = Obj("Patrik_ruka2").cyl((0, 0, 0), (0, -.10, -.06), .035, .030, SRS, 7).ball((0, -.105, -.062), (.036,) * 3, BIL, 1)
    ce = Obj("Patrik_snih")                                    # čepice sněhu po projetí aut
    ce.ball((0, .01, .235), (.13, .12, .060), SNI, 2).ball((.03, -.02, .285), (.06, .06, .045), SNI, 1).ball((0, -.115, .185), (.075, .03, .018), SNI, 1)
    PAT.update(M=M @ T(-.36, -.06, .28), telo=kr.done(), hlava=hl.done(), usi=uc, vicka=vi.done(), ruka=ru.done(), ruka2=dr.done(), snih=ce.done())
    PAT["navej"] = Obj("Patrik_navej").ball((-.76, -.40, .545), (.26, .13, .09), SNI, 2).ball((-.20, -.42, .53), (.26, .12, .08), SNI, 2).ball((-.46, -.10, 1.36), (.62, .24, .09), SNI, 2).ball((-.46, -.56, 1.49), (.50, .07, .06), SNI, 1).done()
    PAT["navej"].matrix_world = M
    s = lampa("Sv_patrik", "POINT", (0, 0, 0), (0, 0, -1), 14, "#FFC57A", shadow_soft_size=.08)
    s.matrix_world = M @ T(.14, -.62, 1.0)
    return M


def patrik(t, zasyp=0., nabidka=0., mrk_=0., hlava=(0, 0), M=None, usi=0., pusa=0.):
    """zasyp 0–1 = kolik sněhu na něm leží, nabidka 0–1 = zvednutá kapustička; M = jiné místo ve světě."""
    B = M or PAT["M"]
    dy = 1 + .015 * math.sin(t * 3)
    PAT["telo"].matrix_world = B @ Matrix.Diagonal((1, 1, dy, 1))
    H = B @ T(0, 0, .345 * dy) @ (Rz(hlava[0]) @ Rx(-hlava[1] - 5 * pusa)).to_4x4()
    PAT["hlava"].matrix_world = H
    for o, sg in zip(PAT["usi"], (1, -1)):
        o.matrix_world = H @ T(sg * .055, .02, .205) @ (Ry(sg * (9 + 16 * usi + 3 * math.sin(t * 5 + sg))) @ Rx(-10 - 50 * usi)).to_4x4()
    PAT["vicka"].matrix_world, PAT["vicka"].hide_render = H, mrk_ < .4
    PAT["ruka"].matrix_world = B @ T(-.12, -.05, .27) @ (Rz(-8) @ Rx(-10 - 48 * nabidka)).to_4x4()
    PAT["ruka2"].matrix_world = B @ T(.125, -.05, .25)
    PAT["snih"].hide_render, PAT["snih"].matrix_world = zasyp <= .02, H @ Matrix.Diagonal((1, 1, max(.02, zasyp), 1))
    PAT["navej"].hide_render = zasyp <= .02 or M is not None


# ============================================================================ Ještěd: rotační hyperboloid, dole hotel s pásy oken, nahoře jehla
JV = VYSKA + 4.6
PROFIL = [(17.0, 0), (16.6, 2.2), (15.4, 3.0), (15.2, 6.4), (13.2, 7.4), (12.6, 10.6), (10.4, 12.0), (8.1, 16.0), (6.3, 21.0), (4.9, 27.0), (3.9, 34.0), (3.2, 41.0), (2.7, 48.0), (2.3, 53.0), (1.25, 54.2), (1.05, 62.0), (.55, 68.0), (.12, 76.0)]


def jested():
    PL, PL2 = sm("dr_jested", "#C9D3EC", .38, .35), sm("dr_jested2", "#ACB9DD", .42, .3)
    for m in (PL, PL2):                                        # mlha ho jen lehce zakryje, je vidět od startu
        g = next(n for n in m.node_tree.nodes if n.type == "GROUP")
        ou, bs = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), bsdf(m)
        ms = m.node_tree.nodes.new("ShaderNodeMixShader")
        ms.inputs[0].default_value = .28
        m.node_tree.links.new(bs.outputs[0], ms.inputs[1]), m.node_tree.links.new(g.outputs[0], ms.inputs[2]), m.node_tree.links.new(ms.outputs[0], ou.inputs[0])
    o, n = Obj("Jested"), 28
    b = lambda r_, z, i: (JESTED[0] + r_ * math.cos(2 * math.pi * i / n), JESTED[1] + r_ * math.sin(2 * math.pi * i / n), JV + z)
    for k_, ((r0, z0), (r1, z1)) in enumerate(zip(PROFIL, PROFIL[1:])):
        okna = k_ in (2, 4)
        for i in range(n):
            q = [b(r0, z0, i), b(r0, z0, i + 1), b(r1, z1, i + 1), b(r1, z1, i)]
            o.poly(q, PL if (i + k_) % 2 or k_ > 10 else PL2)
            if okna:
                c = [V(p) for p in q]
                f = lambda u, w: c[0].lerp(c[1], u).lerp(c[3].lerp(c[2], u), w) + (c[0] - V((*JESTED, c[0].z))).normalized() * .06
                o.poly([f(.10, .28), f(.90, .28), f(.90, .80), f(.10, .80)], OKNO)
    for z, r_ in ((13.4, 9.75), (22.6, 5.85), (36.0, 3.72)):      # kruhy oken a ochozy vysílače
        for i in range(0, n, 2):
            o.ball(b(r_, z, i), (.28, .28, .34), OKNO, 1)
    for z in (55.4, 58.6, 61.8):
        o.cyl((*JESTED, JV + z), (*JESTED, JV + z + .35), 1.7, 1.7, PL2, 14)
    o.ball((*JESTED, JV + 76.2), (.42,) * 3, sm("dr_majak", "#FF3B3B", em=12.), 1)
    o.cyl((*JESTED, JV - 3), (*JESTED, JV + .1), 21, 19.5, SKAL, 28).cyl((*JESTED, JV + .08), (*JESTED, JV + .22), 19.4, 19.2, SNI, 28)
    return o.done()


# ============================================================================ dálka: hřebeny, světla Liberce v údolí, obloha
def dalka():
    for j, (R, h, m) in enumerate(((330, 34, "#23386E"), (430, 58, "#2C447F"))):
        o, n, q = Obj(f"Hrebeny{j}"), 60, random.Random(5 + j)
        H = [h * (.45 + .55 * abs(math.sin(i * .31 + j * 2)) * q.uniform(.7, 1.1)) for i in range(n)]
        mm = sm(f"dr_hreben{j}", m, 1., mlh=False)
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p, q_ = (R * math.cos(a), 130 + R * math.sin(a)), (R * math.cos(b), 130 + R * math.sin(b))
            zd = -40
            o.poly([(*p, zd), (*q_, zd), (*q_, H[(i + 1) % n] - 8), (*p, H[i] - 8)][::-1], mm)
        o.done()
    q, o = random.Random(3), Obj("Mesto")
    mm = [sm(f"dr_svetlo{i}", c, em=e, mlh=False) for i, (c, e) in enumerate((("#FFC46A", 3.4), ("#FFE7B8", 3.), ("#8FC4FF", 2.6)))]
    for i in range(900):
        a, r_ = q.gauss(-1.75, .62), 120 + 190 * q.random() ** .8
        x, y = 20 + r_ * math.cos(a), 40 + r_ * math.sin(a)
        if y < -46:
            v = q.uniform(.22, .55)
            o.box((x, y, -14 - .03 * r_), (v, v, v), mm[min(2, int(q.random() * 3.3) % 3)])
    o.poly([(-600, -420, -26), (600, -420, -26), (600, -44, -7), (-600, -44, -7)], sm("dr_udoli", "#1B2C5C", 1., mlh=False))
    o.done()


MESIC = V((-.62, .62, .50)).normalized()


def obloha():
    w_ = bpy.data.worlds.new("Noc")
    sc.world, w_.use_nodes = w_, True
    nt = w_.node_tree
    bg, out = (next(n for n in nt.nodes if n.type == q) for q in ("BACKGROUND", "OUTPUT_WORLD"))
    N = lambda t_, **kw: (lambda n: [setattr(n, a, v) for a, v in kw.items()] and n or n)(nt.nodes.new("ShaderNode" + t_))
    L_ = nt.links.new
    tc, sx, ra, dt, m2, vo, hv, a2, a3, lp, b2, ms = N("TexCoord"), N("SeparateXYZ"), N("ValToRGB"), N("VectorMath", operation="DOT_PRODUCT"), N("MapRange", interpolation_type="SMOOTHERSTEP"), N("TexVoronoi"), N("MapRange"), N("Mix", data_type="RGBA"), N("Mix", data_type="RGBA"), N("LightPath"), N("Background"), N("MixShader")
    L_(tc.outputs["Generated"], sx.inputs[0]), L_(sx.outputs["Z"], ra.inputs[0]), L_(tc.outputs["Generated"], dt.inputs[0]), L_(tc.outputs["Generated"], vo.inputs["Vector"])
    cr = ra.color_ramp
    for p, c in ((0., "#5A4A9A"), (.08, "#463F92"), (.22, "#2A3280"), (.50, "#141F58"), (1., "#0A1238")):
        e = cr.elements[0] if p == 0 else cr.elements[-1] if p == 1 else cr.elements.new(p)
        e.color = srgb(c)
    dt.inputs[1].default_value = MESIC
    m2.inputs[1].default_value, m2.inputs[2].default_value, m2.inputs[4].default_value = math.cos(rad(42)), math.cos(rad(3)), .34
    vo.inputs["Scale"].default_value = 70.
    hv.inputs[1].default_value, hv.inputs[2].default_value, hv.inputs[3].default_value, hv.inputs[4].default_value = .03, .09, 1.2, 0.
    L_(dt.outputs["Value"], m2.inputs[0]), L_(vo.outputs["Distance"], hv.inputs[0])

    # ---- velké mihotavé hvězdy a polární záře: dva závěsy ze svislých pruhů (hranaté jako zbytek světa)
    def F(op, a, b=0., c=0.):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for s, x in zip(n.inputs, (a, b, c)):
            if isinstance(x, (int, float)):
                s.default_value = x
            else:
                L_(x, s)
        return n.outputs[0]

    def sum3(x, y, z_, mer):
        co, n = nt.nodes.new("ShaderNodeCombineXYZ"), nt.nodes.new("ShaderNodeTexNoise")
        for s, v in zip(co.inputs, (x, y, z_)):
            L_(v, s) if not isinstance(v, (int, float)) else setattr(s, "default_value", v)
        L_(co.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = mer, 1.
        return n.outputs[0]
    cas = nt.nodes.new("ShaderNodeValue")
    cas.name = "cas"
    t_, Zz = cas.outputs[0], sx.outputs["Z"]
    v2 = nt.nodes.new("ShaderNodeTexVoronoi")
    v2.inputs["Scale"].default_value = 24.
    L_(tc.outputs["Generated"], v2.inputs["Vector"])
    sb = nt.nodes.new("ShaderNodeSeparateColor")
    L_(v2.outputs["Color"], sb.inputs[0])
    hvz = F("MULTIPLY", F("LESS_THAN", v2.outputs["Distance"], F("MULTIPLY_ADD", sb.outputs[0], .055, .030)), F("MULTIPLY_ADD", F("SINE", F("MULTIPLY_ADD", t_, 3.2, F("MULTIPLY", sb.outputs[1], 40.))), .35, .85))
    az = F("SNAP", F("ARCTAN2", sx.outputs["Y"], sx.outputs["X"]), 2 * math.pi / 220)
    ux, uy, barvy, sila = F("COSINE", az), F("SINE", az), None, None
    for i, (vyska_, vlna, faze, jas) in enumerate(((.17, 3, 0., 1.), (.33, 2, 2.1, .75))):
        dolni = F("ADD", F("MULTIPLY_ADD", F("SINE", F("MULTIPLY_ADD", az, vlna, F("MULTIPLY_ADD", t_, .22, faze))), .055, vyska_ - .11), F("MULTIPLY", sum3(ux, uy, F("MULTIPLY_ADD", t_, .05, 5. * i), 2.6), .22))
        v = F("SUBTRACT", Zz, dolni)
        paprsek = sum3(ux, uy, F("MULTIPLY_ADD", t_, .16, 9. + 7 * i), 17.)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs[1].default_value, mr.inputs[2].default_value = .36, .62
        L_(sum3(ux, uy, F("MULTIPLY_ADD", t_, .03, 20. + i), 1.7), mr.inputs[0])
        I = F("MULTIPLY", F("MULTIPLY", F("SMOOTH_MIN", F("MAXIMUM", F("DIVIDE", v, .022), 0.), 1., .3), F("EXPONENT", F("DIVIDE", F("MAXIMUM", v, 0.), F("MULTIPLY_ADD", paprsek, -.36, .02)))), F("MULTIPLY", F("MULTIPLY_ADD", paprsek, 2.2, -.35), F("MULTIPLY_ADD", mr.outputs[0], jas, .12)))
        cr2 = nt.nodes.new("ShaderNodeValToRGB")
        for p, c in ((0., "#57FFB4"), (.16, "#2FE8C0"), (.45, "#4E7BFF"), (1., "#D24BFF")):
            e = cr2.color_ramp.elements[0] if p == 0 else cr2.color_ramp.elements[-1] if p == 1 else cr2.color_ramp.elements.new(p)
            e.color = srgb(c)
        L_(F("DIVIDE", v, .34), cr2.inputs[0])
        mx = nt.nodes.new("ShaderNodeVectorMath")
        mx.operation = "SCALE"
        L_(cr2.outputs[0], mx.inputs[0]), L_(F("MULTIPLY", F("MAXIMUM", I, 0.), .85), mx.inputs["Scale"])
        if barvy:
            sc_ = nt.nodes.new("ShaderNodeVectorMath")
            L_(barvy, sc_.inputs[0]), L_(mx.outputs[0], sc_.inputs[1])
        barvy = sc_.outputs[0] if barvy else mx.outputs[0]
    a2.inputs[7].default_value, a3.inputs[7].default_value = srgb("#8F9CF0"), srgb("#FFF6E0")
    L_(m2.outputs[0], a2.inputs[0]), L_(ra.outputs[0], a2.inputs[6]), L_(hv.outputs[0], a3.inputs[0]), L_(a2.outputs[2], a3.inputs[6])
    hb, slo = nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeVectorMath")
    hb.operation = "SCALE"
    hb.inputs[0].default_value = srgb("#FFF3DC")[:3]
    slo2 = nt.nodes.new("ShaderNodeVectorMath")
    L_(F("MULTIPLY", hvz, 1.15), hb.inputs["Scale"]), L_(a3.outputs[2], slo.inputs[0]), L_(barvy, slo.inputs[1]), L_(slo.outputs[0], slo2.inputs[0]), L_(hb.outputs[0], slo2.inputs[1]), L_(slo2.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = .9
    b2.inputs[0].default_value, b2.inputs[1].default_value = srgb("#6678D0"), .34
    L_(lp.outputs["Is Camera Ray"], ms.inputs[0]), L_(b2.outputs[0], ms.inputs[1]), L_(bg.outputs[0], ms.inputs[2]), L_(ms.outputs[0], out.inputs[0])
    w_.light_settings.distance = 1.6
    o = Obj("Mesic").poly([(15 * math.cos(2 * math.pi * i / 40), 15 * math.sin(2 * math.pi * i / 40), 0) for i in range(40)], sm("dr_mesic", "#FFF2D0", 1., em=1.25, mlh=False))
    for x, y, r_ in ((-4, 4, 3), (4, 5, 2), (1.5, -4.5, 3.6), (-6, -4, 2)):
        o.poly([(x + r_ * math.cos(2 * math.pi * i / 14), y + r_ * math.sin(2 * math.pi * i / 14), .1) for i in range(14)], sm("dr_mesic2", "#D8C79C", 1., em=.95, mlh=False))
    o = o.done()
    o.matrix_world = T(*(MESIC * 520 + V((20, 130, 0)))) @ (-MESIC).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for a in ("diffuse", "glossy", "shadow"):
        setattr(o, "visible_" + a, False)
    lampa("Mesicni", "SUN", (0, 0, 0), -MESIC, 1.25, "#A9BEFF", angle=.09)
    return b2.inputs[1]


# ============================================================================ ohňostroj (stejná fyzika jisker jako na Silvestra v paneláku)
class Ohen:
    def __init__(self, jm, n, seme):
        q = np.random.default_rng(seme)
        d = q.normal(size=(n, 3))
        self.n, self.d, self.s = n, d / np.linalg.norm(d, axis=1, keepdims=True), q.uniform(.86, 1.1, n)
        self.me = bpy.data.meshes.new(jm)
        self.me.from_pydata([(0, 0, -50)] * (5 * n), [], [[i + 5 * a for i in f] for a in range(n) for f in ((0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3))])
        self.em = []
        for i in range(2):
            m = bpy.data.materials.new(f"{jm}_{i}")
            m.use_nodes = True
            m.node_tree.nodes.clear()
            o_, e_ = m.node_tree.nodes.new("ShaderNodeOutputMaterial"), m.node_tree.nodes.new("ShaderNodeEmission")
            m.node_tree.links.new(e_.outputs[0], o_.inputs[0])
            m.cycles.emission_sampling = "NONE"
            self.me.materials.append(m), self.em.append(e_)
        self.me.polygons.foreach_set("material_index", [0, 0, 0, 1, 1, 1] * n)
        self.o = bpy.data.objects.new(jm, self.me)
        sc.collection.objects.link(self.o)
        self.o.visible_shadow = self.o.visible_diffuse = False

    def set(self, u, kde, R, barva, vrba=False):
        dol = 2.6 if vrba else 1.9
        self.o.hide_render = not 0 <= u < dol
        if self.o.hide_render:
            return 0.
        g, ocas, tl = (.30, .60, .011) if vrba else (.16, .26, .016)
        f = lambda x: (1 - np.exp(-3.4 * x)) / (1 - math.exp(-3.4 * 1.2))
        p = lambda x: np.array(kde) + self.d * self.s[:, None] * R * f(x) - np.array([0, 0, g * R * x * x])
        a, b = p(u), p(max(0., u - ocas * min(1, .35 + u)))
        w_, e = tl * R * max(.12, 1 - (u / dol) ** 2.2), a - b
        L_ = np.linalg.norm(e, axis=1, keepdims=True)
        e = np.where(L_ > 1e-5, e / np.maximum(L_, 1e-5), np.array([0, 0, 1.]))
        s1 = np.cross(e, np.array([.3, .9, .2]))
        s1 /= np.maximum(np.linalg.norm(s1, axis=1, keepdims=True), 1e-5)
        s2, h = np.cross(e, s1), a - e * w_ * 1.6
        self.me.vertices.foreach_set("co", np.stack([b, h + s1 * w_, h + (-.5 * s1 + .87 * s2) * w_, h + (-.5 * s1 - .87 * s2) * w_, a + e * w_ * .6], 1).ravel())
        self.me.update()
        jas, c = 1 - (u / dol) ** 3, srgb(barva)
        for e_, x, bile in zip(self.em, (1.1, 2.4), (.0, .45)):
            e_.inputs[0].default_value, e_.inputs[1].default_value = (*[y * (1 - bile) + bile for y in c[:3]], 1), 3.4 * x * jas + .02
        return jas * (.55 + .9 * math.exp(-6 * u))


PALBA = [Ohen(f"Ohen{i}", 130, i) for i in range(12)]
STOPKY = U.Roj("Rakety", 260, mat("dr_raketa", "#FFD890", em=4.))
_g2 = np.random.default_rng(4).random((260, 4))
SV_PALBA = lampa("Sv_palba", "AREA", (VRCH[0], VRCH[1] + 20, VYSKA + 40), (*VRCH, VYSKA), 0, "#FFFFFF", size=26)
SV_PALBA.visible_glossy = False
_b = ("#FF4FA8", "#38E0FF", "#FFD24A", "#9B6CFF", "#5CFF9A", "#FF6A3C")
_rp = random.Random(27)
VYBUCHY = [(t_, JESTED[0] + x_, JESTED[1] - 6 + _rp.uniform(-10, 14), JV + z_, R_, _b[i % 6], i % 4 == 3) for i, (t_, x_, z_, R_) in enumerate([(53.10, 0, 84, 26), (53.42, -30, 62, 17), (53.60, 30, 66, 18), (54.05, -14, 92, 20), (54.30, 22, 46, 13), (54.62, -36, 80, 20),
    (54.95, 12, 88, 22), (55.30, -24, 54, 15), (55.62, 34, 82, 20), (56.0, -6, 96, 24), (56.32, 28, 58, 16), (56.60, -32, 70, 19), (57.0, 10, 90, 22), (57.36, -18, 60, 16), (57.62, 30, 78, 20), (58.0, -30, 88, 21), (58.28, 4, 96, 25), (58.62, 24, 62, 17), (58.90, -20, 74, 20), (59.2, 14, 90, 23), (59.5, -34, 60, 17)])]

VYBUCHY += [(t_, JESTED[0] + x_, JESTED[1], JV + z_, R_, _b[i % 6], i % 4 == 3) for i, (t_, x_, z_, R_) in enumerate([(59.9, -12, 84, 22), (60.5, 20, 66, 18), (61.1, -26, 74, 20), (61.8, 8, 92, 24), (62.4, 28, 60, 16), (63.0, -16, 86, 22)])]


def palba(t):
    """Ohňostroj za Ještědem; barevně blýská po sněhu. Vrací jas 0–1."""
    P, R_, sv, i = [], [], np.zeros(3), 0
    for t0, x, y, z, R, c, vr in VYBUCHY:
        u = t - t0
        if 0 <= u < (2.6 if vr else 1.9) and i < len(PALBA):
            sv += np.array(srgb(c)[:3]) * PALBA[i].set(u, (x, y, z), R, c, vr) * R / 20
            i += 1
        elif -.9 < u < 0:
            q = 1 + u / .9
            v = np.clip(q - .3 * _g2[:26, 0] * (1 - .4 * q), 0, 1)
            P.append(np.stack([x + 1.2 * np.sin(v * 5 + x) * (1 - v), np.full(26, y), JV + (z - JV) * (1 - (1 - v) ** 1.7) - 2 * _g2[:26, 2] * (q - v)], 1)), R_.append(.30 * (1 - _g2[:26, 0]) + .05)
    for o in PALBA[i:]:
        o.o.hide_render = True
    STOPKY.set(np.concatenate(P)[:260] if P else np.zeros((0, 3)), np.concatenate(R_)[:260] if P else [])
    e = float(sv.max())
    SV_PALBA.data.energy, SV_PALBA.data.color = 26000 * min(1.6, e), tuple(sv / max(e, 1e-6)) if e > 0 else (1, 1, 1)
    return min(1., e)


def jested_blize(k, dz=0.):
    """Zvětší Ještěd kolem paty (dalekohledový trik pro záběry zdola, aby byl vidět nad lesem)."""
    JEST.matrix_world = T(*JESTED, JV + dz) @ Matrix.Scale(k, 4) @ T(-JESTED[0], -JESTED[1], -JV)


def zare_kamery(prah=1.35, sila=.7, vel=.5):
    """7 záře jen kolem světel, neonů a jisker."""
    g = bpy.data.node_groups.new("Zare", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, go = (g.nodes.new(n) for n in ("CompositorNodeRLayers", "CompositorNodeGlare", "NodeGroupOutput"))
    for n, v in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", prah), ("Strength", sila), ("Size", vel), ("Saturation", 1.0)):
        next(i for i in gl.inputs if i.name == n).default_value = v
    g.links.new(rl.outputs["Image"], gl.inputs[0]), g.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group, sc.render.use_compositing, sc.render.compositor_device = g, True, "CPU"


kam.data.clip_end = 1500
sc.cycles.transparent_max_bounces, sc.cycles.use_light_tree, sc.cycles.denoising_prefilter = 12, False, "ACCURATE"
zeme()
SMRKY = les()
okoli(), dalka()
M_PATRIK = patrik_dum()
JEST = jested()
ROZPTYL = obloha()
zare_kamery()
for i_, (x_, y_, c_) in enumerate(((-34, -34, "#5C7CFF"), (34, -34, "#C05CFF"), (0, 40, "#38C8FF"))):      # Ještěd nasvícený barevnými reflektory
    lampa(f"Sv_jested{i_}", "SPOT", (JESTED[0] + x_, JESTED[1] + y_, JV + 1), (*JESTED, JV + 34), 90000, c_, spot_size=rad(74), spot_blend=.8, shadow_soft_size=1.5)

if __name__ == "__main__":
    a_ = sys.argv[sys.argv.index("--") + 1:]
    r.resolution_percentage, r.threads = int(os.environ.get("SCALE", 40)), 4
    if os.environ.get("PAT"):                                  # zkouška Patrika: před a po zasypání
        for i_, (z_, n_) in enumerate(((0, 1), (1, .4))):
            patrik(1., z_, n_)
            kamera(M_PATRIK @ V((-.2, -6.2, 1.1)), M_PATRIK @ V((.22, 0, .95)), 38)
            r.filepath = f"{a_[0]}{i_}.png"
            bpy.ops.render.render(write_still=True)
        sys.exit()
    if len(a_) % 4 == 1:
        palba(float(a_[-1]))
    else:
        palba(0)
    for i_ in range(0, len(a_) // 4 * 4, 4):
        kamera([float(x) for x in a_[i_ + 1].split(",")], [float(x) for x in a_[i_ + 2].split(",")], float(a_[i_ + 3]))
        r.filepath = a_[i_]
        bpy.ops.render.render(write_still=True)
