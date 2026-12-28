"""
„Kočka v letadle“, díl 2 (YouTube Short 9:16, 60 s): jak se letadlo řídí. Výškovka, křidélka, směrovka – a proč letadlo bez rychlosti spadne.

Spuštění:  blender -b --factory-startup -P letadla_dil2.py -- render 0 4
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56  SPP=3
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from letadla_rezie import *          # noqa: E402,F403
from mathutils.bvhtree import BVHTree          # noqa: E402

ZAC = [.30, 2.95, 6.00, 8.28, 9.80, 11.05, 14.40, 17.00, 21.90, 22.88, 25.45, 28.70, 31.65, 34.95, 36.90, 39.05, 43.70, 45.15]
priprav_dil(2, ZAC)
KX, JX, Y0 = -.40, .62, -.2                                    # kde stojí Kubmod a Jarpos na ploše
OTOC = lambda a, o="X": Matrix.Rotation(rad(a), 4, o)

# ============================================================================ moře mraků, štít s kamzíkem, drobné rekvizity
MORE = bpy.data.collections.new("More_mraku")
sc.collection.children.link(MORE)
MR2 = MRAK.copy()
MR2.name = "lz_mrak_more"
mlz(MR2)


def more_mraku(z0=64.):
    """Moře mraků: šest kusů rozmístěných jako instance v kruzích, čím dál, tím větší."""
    rr = random.Random(23)
    kusy = []
    for i in range(6):
        g = Obj(f"Mrak_kus{i}")
        chuch(g, (0, 0, 0), 1., rr.randint(5, 8), rr, rr.uniform(.50, .72), 2)
        o = g.done()
        o.data.materials.clear()
        o.data.materials.append(MR2)
        kusy.append((o.data, max(q.co.z for q in o.data.vertices)))
        bpy.data.objects.remove(o)
    r_ = 0.
    while r_ < 640:
        kr = 18 + .075 * r_
        n = max(1, int(2 * math.pi * r_ / (kr * 1.05)))
        for i in range(n):
            a, R_ = 2 * math.pi * (i + rr.random() * .7) / n, kr * rr.uniform(.95, 1.45)
            me, h = rr.choice(kusy)
            z, vy = z0 + rr.uniform(-3., 3.), R_ * rr.uniform(.7, 1.15)
            if r_ < 340:                                       # tam, kde se létá, žádný mrak nesahá do letové hladiny
                vy = min(vy, (rr.uniform(74, 82) - z) / h)
            o = bpy.data.objects.new("Mrak_i", me)
            o.matrix_world = T(r_ * math.cos(a), 40 + r_ * math.sin(a), z) @ R4(rr.uniform(0, 360)) @ Z4((R_, R_, vy))
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            MORE.objects.link(o)
        r_ += kr * .9


more_mraku()
SP = V((60, 64, 104))                                          # vrchol štítu


def stit():
    """Skalní štít s hřebeny a vrcholovým křížem."""
    g = Obj("Stit")
    n, m = 38, 13
    rr = random.Random(5)
    P_ = []
    for j in range(1, m + 1):
        u = (j / m) ** 1.15
        R = []
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (j % 2)) / n
            hr = 1 + .55 * abs(math.cos(1.5 * a + .4)) ** 5
            r_ = 42 * u ** .95 * hr * (1 + .20 * noise.noise(V((math.cos(a) * 2.2, math.sin(a) * 2.2, u * 3))))
            R.append(g.bm.verts.new((SP.x + r_ * math.cos(a), SP.y + r_ * math.sin(a), SP.z - 54 * u ** .80 + 3.4 * u * noise.noise(V((a * 2.3, u * 6, 2))))))
        P_.append(R)
    v0 = g.bm.verts.new(SP)
    for i in range(n):
        g.bm.faces.new((v0, P_[0][i], P_[0][(i + 1) % n]))
    for j, (A_, B_) in enumerate(zip(P_, P_[1:])):
        for i in range(n):
            q = (i + 1) % n
            for t_ in (((A_[i], B_[i], B_[q]), (A_[i], B_[q], A_[q])) if j % 2 else ((A_[i], B_[i], A_[q]), (A_[q], B_[i], B_[q]))):
                g.bm.faces.new(t_)
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces)
    for f in g.bm.faces:
        c = f.calc_center_median()
        sn = f.normal.z > .50 + .16 * noise.noise(c * .16) or c.z > SP.z - 4
        f.material_index = mix(g, rr.choice((HSN, HSN, HSN2)) if sn else rr.choice((SKA, SKA2, SKA3)))
    o = g.done()
    kr = Obj("Stit_kriz").box((SP.x, SP.y, SP.z + 1.1), (.16, .16, 2.8), VDR).box((SP.x, SP.y, SP.z + 1.75), (.14, 1.3, .16), VDR).box((SP.x, SP.y, SP.z + 2.55), (.24, .24, .10), SNIH).box((SP.x, SP.y, SP.z + 1.86), (.18, 1.2, .06), SNIH).done()
    return o, kr


STIT = [*stit()]
STIT_B = BVHTree.FromObject(STIT[0], bpy.context.evaluated_depsgraph_get())


def na_stitu(x, y):
    """Výška povrchu štítu v bodě."""
    return STIT_B.ray_cast(V((x, y, 200)), V((0, 0, -1)))[0].z


def kamzik():
    """Kamzík s růžky háčkem dozadu; hlava zvlášť, aby se mohla otáčet. Čelem k −Y."""
    HN, SV, TM = mat("kz_hneda", "#8A5A3A", .85), mat("kz_svetla", "#EBD9BE", .85), mat("kz_tmava", "#2C2226", .7)
    g = Obj("Kamzik_telo").ball((0, 0, .66), (.17, .36, .20), HN, 2).ball((0, -.24, .70), (.15, .16, .18), HN, 2).cyl((0, -.28, .74), (0, -.42, 1.00), .10, .075, HN, 9).ball((0, .02, .54), (.13, .28, .11), SV, 1).cyl((0, .34, .72), (0, .42, .66), .035, .02, TM, 6)
    for x in (-.10, .10):
        for y in (-.24, .22):
            g.cyl((x, y, .58), (x * 1.15, y + (.03 if y > 0 else -.02), .28), .055, .035, HN, 7).cyl((x * 1.15, y + (.03 if y > 0 else -.02), .28), (x * 1.2, y - .01, .03), .034, .030, TM, 7).box((x * 1.2, y - .025, .02), (.06, .08, .05), TM)
    t = obrys(g.done(), .010)
    g = Obj("Kamzik_hlava").ball((0, -.03, .05), (.085, .11, .09), SV, 2).cyl((0, -.08, .03), (0, -.23, -.02), .062, .042, SV, 9).ball((0, -.232, -.02), (.044, .03, .036), TM, 1)
    for sg in (-1, 1):
        g.cyl((sg * .056, .0, .07), (sg * .040, -.20, .0), .022, .012, TM, 5)      # tmavý pruh přes oko
        g.ball((sg * .062, -.065, .072), (.030, .030, .034), mat("kz_oko", "#FFFFFF", .4), 2).ball((sg * .072, -.090, .074), (.015, .012, .018), TM, 1)
        g.cyl((sg * .075, .03, .09), (sg * .175, .05, .135), .032, .006, HN, 6)
        trubka(g, [(sg * .035, -.02, .12), (sg * .042, -.035, .24), (sg * .046, -.01, .32), (sg * .048, .045, .325), (sg * .048, .065, .275)], .015, TM, 6)
    h = obrys(g.done(), .007)
    s = Obj("Kamzik_snih").ball((0, .02, .84), (.20, .42, .09), SNIH, 1).ball((0, -.42, 1.16), (.13, .15, .09), SNIH, 1).done()
    do_svetla(t, h, s)
    return t, h, s


KAMZ = kamzik()


def dej_kamzika(x, y, yaw, hlava=(0, 0, 0), snih_=False, z=None):
    X = T(x, y, na_stitu(x, y) if z is None else z) @ R4(yaw) @ Z4(1.15)
    KAMZ[0].matrix_world = KAMZ[2].matrix_world = X
    KAMZ[1].matrix_world = X @ T(0, -.44, 1.04) @ R4(*hlava)
    for o, on in zip(KAMZ, (True, True, snih_)):
        o.hide_render = not on


g_ = Obj("Ryba").ball((0, 0, 0), (.016, .062, .024), mat("rk_ryba", "#8FC7E8", .35, metal=.2), 2).ball((0, -.004, -.008), (.013, .050, .016), mat("rk_ryba_b", "#F2F5FA", .4), 1)
g_.poly([(0, .055, 0), (0, .098, .030), (0, .085, 0), (0, .098, -.030)], mat("rk_ryba_o", "#5B93C4", .5)).poly([(.001, .098, -.030), (.001, .085, 0), (.001, .098, .030), (.001, .055, 0)], mat("rk_ryba_o", "#5B93C4", .5))
for sg_ in (-1, 1):
    g_.ball((sg_ * .013, -.042, .006), (.005, .006, .007), TMA_, 1)
RYBA = vec("ryba", g_, 0, .003)


def skvrna():
    """Kávová skvrna přesně na povrchu Marmodliny uniformy (jede s hrudníkem)."""
    te = max(LIDE[M], key=lambda o: len(o.data.polygons))
    bm = bmesh.new()
    bm.from_mesh(te.data)
    B = BVHTree.FromBMesh(bm)
    bm.free()
    g = Obj("Skvrna")
    def bod(x, z):
        h = B.ray_cast(V((x, -1, z)), V((0, 1, 0)))[0]
        return V((x, h.y - .0035, z))
    c = (.035, 1.255)
    P_ = [bod(c[0] + r_ * math.cos(a), c[1] + r_ * 1.1 * math.sin(a)) for i in range(16) for a, r_ in [(2 * math.pi * i / 16, (.072, .050, .082, .058)[i % 4] * (1.15 if 9 < i < 14 else 1))]]
    C_ = [bod(c[0] + .5 * (q.x - c[0]), c[1] + .5 * (q.z - c[1])) for q in P_]
    s = bod(*c)
    for i in range(16):
        j = (i + 1) % 16
        g.poly([P_[i], C_[i], C_[j], P_[j]], KAV), g.poly([C_[i], s, C_[j]], KAV)
    for x, z, d in ((.02, 1.18, .07), (.062, 1.19, .045), (-.018, 1.20, .035)):      # stružky
        a, b = bod(x - .008, z), bod(x + .008, z)
        e = bod(x, z - d)
        g.poly([a, e, b], KAV)
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces)
    o = g.done()
    do_svetla(o)
    return o


SKVRNA = skvrna()


def barevna(jm, hexcol):
    m = mat("rk_" + jm, hexcol, .45, em=.30)
    m.cycles.emission_sampling = "NONE"
    return m


BKR, BVY, BSM = barevna("kridelka", "#FFC02E"), barevna("vyskovka", "#39D98A"), barevna("smerovka", "#35C3F3")
for s_ in (L, RC):                                              # v tomhle díle mají kormidla barvy: křidélka žlutá, výškovka zelená, směrovka modrá
    for n_, m_ in (("kridelko_L", BKR), ("kridelko_P", BKR), ("vyskovka", BVY), ("smerovka", BSM)):
        for i_, q_ in enumerate(s_.d[n_].data.materials):
            if q_ and q_.name.startswith("lt_") and "krem" in q_.name.lower():
                s_.d[n_].data.materials[i_] = m_

DOPLNKY += [SKVRNA, *KAMZ]


# ============================================================================ společné pomůcky dílu
def jev(kdo=(), co=(), hejno=0, auto_=False, nad=False, stit_=False):
    """Scéna; nad = nad mraky (letiště pod nimi není vidět)."""
    scena(kdo, co, hejno, auto_)
    MORE.hide_render = not nad
    for o in STIT:
        o.hide_render = not stit_
    for sk, v in SVET.items():
        if sk not in ("hory", "mraky"):
            for o in v:
                o.hide_render = nad


def kam_v(X, pos, cil, fov, svet=0., roll=0., ruka_=0., t=0.):
    """Kamera připevněná ke stroji s maticí X: nahoře je strop kabiny; svet 1 = překlopí se podle skutečného obzoru."""
    p, c = X @ V(pos), X @ V(cil)
    if ruka_:
        c = c + V((math.sin(t * 1.7), math.sin(t * 1.3 + 1), math.sin(t * 2.1 + 2))) * ruka_
    f = (c - p).normalized()
    n, z = X.to_3x3() @ V((0, 0, 1)), V((0, 0, 1))
    n, z = (n - f * n.dot(f)).normalized(), (z - f * z.dot(f)).normalized()
    a = math.degrees(math.atan2(n.cross(z).dot(f), n.dot(z)))      # o kolik je stroj nakloněný (vzhůru nohama vždy kladně)
    a = a % 360 if abs(a) > 120 else a
    n = Matrix.Rotation(rad(a * svet + roll), 3, f) @ n
    kam.location, kam.rotation_euler, kam.data.angle_y = p, Matrix((f.cross(n), n, -f)).transposed().to_euler(), rad(fov)


def holub_vedle(o, yaw, u, **kw):
    """Holub letí vedle letadla: o = místo v prostoru letadla, ale tělo má vždycky správně nohama dolů."""
    H.poza(L.M @ V(o), yaw, let=1, mav=let_mav(u * 6.6), nohy=(70, 70), **{**dict(mer=1.2, vicka=.5), **kw})


def holub_v(R, kde, **kw):
    """Holub v bodě kde natočený libovolnou maticí R."""
    H.poza(kde, math.degrees(math.atan2(-R[0][1], R[1][1])), math.degrees(math.asin(max(-1, min(1, R[2][1])))), math.degrees(math.atan2(-R[2][0], R[2][2])), **{**dict(mer=1.2), **kw})


def na_stroji(o, rel=0., **kw):
    """Holub stojí na letadle v bodě o, pootočený o rel vůči přídi (drží se i při náklonu)."""
    holub_v(L.M.to_3x3().normalized() @ Rz(rel), L.M @ V(o), **kw)


def rybu(kde, osa=(0, 1, 0), otoc=0., mer=1.):
    RYBA.matrix_world = T(kde) @ (V(osa).to_track_quat("Y", "Z").to_matrix() @ Ry(otoc)).to_4x4() @ Z4(mer)
    RYBA.hide_render = False


def zobak(d=.0):
    """Špička holubího zobáku ve světě."""
    return H.HL @ V((0, -.098 - d, .030))


# ============================================================================ N1 a N14) kabina vzhůru nohama – první a poslední záběr na sebe navazují
SEDI = (.235, .12, .435)                                         # kde holub sedí na trupu
VEDLE = (.44, .10, 1.40)                                      # kde letí, když je letadlo vzhůru nohama


def hlavou(u, t):
    """u = čas od začátku dílu (na konci dílu záporný). Kamera je přišroubovaná k letadlu, takže se nepřeklopí kocour, ale svět."""
    jev((A,), ("L", "H", "ryba"), nad=True)
    pre = float(k(u, (-6.45, 0.), (-5.35, 1.)))
    L.poza((95 + 24 * u, 50, 89 + .5 * math.sin(u * 1.3)), 90 + 3 * math.sin(u * .9), 2 + 2 * math.sin(u * 1.7), 180 * pre + 5 * math.sin(u * 1.9), kridelka=24 * puls(u, -6.55, .12, .85, .25) + 6 * math.cos(u * 1.9), vyskovka=5 * math.sin(u * 2.2), vrtule=u * 2100, plyn=.8)
    # --- holub: sedí, pokrčí křídly, skočí na knipl, letí vedle, chytí rybu
    yaw = L.uhly[0]
    if u < -6.86:
        pk = puls(u, -7.35, .10, .16, .14)
        na_stroji(SEDI, 8, hlava=(k(u, (-8.0, 40), (-7.6, 40), (-7.5, -58, "o"), (-7.0, -58)), 0, 10 * pk), vicka=k(u, (-8.6, .5), (-8.5, .2), (-7.6, .5)), let=1 if pk > .05 else 0, mav=(-50 + 74 * pk, -20 + 50 * pk))
    elif u < -5.42:
        v = min(1, (u + 6.86) / .34)
        a, b = V(SEDI), V((.03, -.07, .455))
        na_stroji(a.lerp(b, ease(v)) + V((.10 * math.sin(math.pi * v), 0, .34 * 4 * v * (1 - v))), 8 + 150 * ease(v), let=1 if v < 1 else 0, mav=let_mav((u + 6.86) * 8), nohy=(60, 60) if v < .9 else (0, 0), hlava=(-14, 0, 14 * w(u, -6.3, 99)), vicka=.35)
    else:
        v = float(k(u, (-5.42, 0.), (-4.80, 1.)))
        lovi = puls(u, -4.30, .10, .06, .22)                   # chňapne po rybě
        # pustí se kniplu, vyletí a ve vzduchu se srovná nohama k zemi; počítá se ze středu těla, aby nepropadl kabinou
        A3, B3, st = L.M.to_3x3().normalized() @ Rz(158), Rz(yaw + 6 * math.sin(u * 1.1)), V((0, 0, .20))
        R = A3.to_quaternion().slerp(B3.to_quaternion(), v).to_matrix()
        c0, c1 = L.M @ (V((.03, -.07, .455)) + st), L.M @ (V(VEDLE) + V((.03 * math.sin(u * 2.1), .05 * math.sin(u * 1.3), -.10 * lovi + .03 * math.sin(u * 2.7)))) + st
        c = c0.lerp(c1, v) + L.M.to_3x3() @ V((0, 0, .42 * math.sin(math.pi * v)))
        holub_v(R, c - R @ st, let=1, mav=let_mav(u * 6.6), nohy=(70, 70), hlava=(k(u, (-5.4, 70), (-4.4, 70), (-4.2, 30), (-3.3, 30), (-3.1, 82, "o"), (0, 82), (1.0, 82), (1.2, 74)), -20 * lovi - 14 * puls(u, .85, .12, .05, .2), 0), vicka=k(u, (-3.0, .5), (-2.8, .72), (0, .72), (1.25, .45)))
    # --- ryba: vyjede z kabiny a „spadne nahoru“; pak jí holubovi kouká ze zobáku ocas
    if u < -4.98:
        rybu(L.M @ V((-.10, -.29, .505)), L.M.to_3x3() @ V((1, .25, 0)))
    elif u < -4.16:
        v = (u + 4.98) / .82
        q = (L.M @ (V((-.10, -.29, .505)) + V((-.06, 0, .12)) * math.sin(math.pi * v))).lerp(zobak(-.012), v ** 1.2)
        rybu(q, Rz(v * 200) @ V((1, .25, .5)), v * 300)
    elif u < .92:
        rybu(zobak(-.012 - .045 * k(u, (.70, 0.), (.92, 1.))), H.HL.to_3x3() @ V((0, -1, -.35)), mer=.85)
    else:
        RYBA.hide_render = True
    # --- kocour: nejdřív se natáhne po rybě, pak máchá tlapkou po holubovi
    tl, ma = None, w(u, -3.75, -1.30, .16, .2)
    if -4.95 < u < -4.05 or ma > .02:
        g = L.d["knipl"].matrix_world @ L.klid["knipl"].inverted() @ V((0, -.055, .405))
        C = (T(L.M @ V((0, .20, .37))) @ R4(*L.uhly)).inverted()
        g = C @ g
        if ma > .02:
            sw = math.sin(u * 14)
            tl = {"P.L": smer((g.x + .035, g.y + .02, g.z), (.22 + .07 * sw, -.12, .43 + .05 * sw), ma), "P.R": (g.x - .035, g.y + .02, g.z)}
        else:
            f, h = C @ RYBA.matrix_world.translation, w(u, -4.92, -4.12, .12, .12)
            f = V((max(-.20, min(.26, f.x)), max(-.30, min(-.06, f.y)), max(.10, min(.50, f.z))))
            tl = {q: smer((g.x + sg * .035, g.y + .02, g.z), (f.x + sg * .05, f.y, f.z), h) for q, sg in (("P.L", 1), ("P.R", -1))}
    pta = puls(u, -8.75, .08, .42, .16)                        # „Mňau?“
    pohl = k(u, (-9.8, 0), (-9.1, 0), (-8.95, -8), (-7.95, -8), (-7.75, 42, "o"), (-6.9, 42), (-6.5, 14, "o"), (-5.3, 6), (-4.75, 6), (-4.5, 26), (-2.6, 34), (-2.3, -6), (0, -6), (.95, -6), (1.10, 30, "o"), (1.7, 34), (1.86, 2, "o"))
    nah = k(u, (-6.2, 0), (-5.6, -14), (-4.7, 6), (-4.45, -26, "o"), (-3.9, -20), (-2.6, -10), (-2.3, 0), (1.80, 0), (1.95, -30, "o"), (2.3, -30), (2.45, -4))
    arny_v(u, hl=(pohl, nah, 12 * pta + 5 * math.sin(u * 2.3) * (u < -9.1)), Mnau=.8 * pta,
           Usmev=k(u, (-9.8, 1.), (-9.2, 1.), (-9.0, 0), (-1.5, 0), (-1.1, .9), (0, .9), (.35, .9), (.5, .2), (1.9, 0)),
           Udiv=k(u, (-9.2, .1), (-9.0, .9, "o"), (-6.6, .4), (-6.2, 1.), (-4.4, 1.), (-3.6, 0), (0, 0), (.4, .3), (1.9, .5), (2.15, 1., "o")),
           Privrene=k(u, (-9.8, .6), (-9.15, .6), (-9.05, 0), (-3.7, 0), (-3.5, .75), (-2.4, .75), (-2.2, .2), (0, .2), (.35, 0)), Zornice=k(u, (-9, .4), (-6, 1.), (-3.7, 1.), (-3.5, .2), (.3, .3), (1.9, 1.)),
           Mrk=max(mrkani(u + 60, 1.3) if u > -9 else 0, mrk(u, -8.05, -1.9, .22)), usi=12 + 9 * math.sin(u * 31) + 20 * puls(u, -9.1, .08, .3, .2) + 18 * w(u, 1.9, 99), **({} if tl is None else dict(tlapky=tl)))
    # --- kamera
    od = float(k(u, (1.52, 0.), (2.16, 1.)))                   # překlopí se podle světa…
    zp = float(k(u, (1.62, 0.), (2.75, 1.)))                   # …a couvne
    kam_v(L.M, smer((-.42, -2.20, 1.10), (-1.35, -4.9, 2.2), zp), smer((.08, .10, .98), (.0, .1, .42), zp), k(u, (-9.8, 38), (-6.9, 38), (-6.3, 42), (0, 42), (1.6, 42), (2.75, 54)), svet=od)
    svetla(1.25, 1.5, -1)
    snih(u, .4, rych=(24, 0, 0), pad=1.4, blizko=2.4)


def N1(t):
    hlavou(t, t)


# ============================================================================ N2) „Rychle, naučíme ho to!“
def N2(t):
    jev((J, K, P, A), ("L", "H", "rc_vys", "vys", "lopata"))
    pr = 4.28                                                  # přeletí jim nad hlavami
    y = Y0 + 31. * (pr - t)
    z = float(k(t, (2.75, 11.), (3.75, 3.9, "o"), (4.6, 3.35)))
    if t < 4.75:
        L.poza((.06 + .5 * math.sin(t * 3), y, z), 0, -3, 180 + 9 * math.sin(t * 6), kridelka=12 * math.cos(t * 6), vrtule=t * 2100, plyn=.9)
        arny_v(t, Udiv=1., Mnau=.7, Zornice=1.)
        holub_vedle((-.95, .3, .9), 0, t, hlava=(-60, 0, 0))
    else:
        L.ukaz(False), L.poza()
        H.ukaz(False), H.poza()
        for o in LIDE[A]:
            o.hide_render = True
    dk = puls(t, pr - .30, .16, .34, .24)                      # skrčí se
    b, n = prostor(KX, Y0, 6)
    ke = w(t, 4.95, 99, .2)
    d = {**stuj(K, KX, Y0, 6, bend=4 + 30 * dk), **drzi_vys(K, KX, Y0, 6, vys=MIRY[K][0] + .20 - .20 * dk)}
    d["hip"] = (*d["hip"][:2], d["hip"][2] - .17 * dk)
    d.update(hlava=(k(t, (2.75, 46), (3.7, 46), (3.9, 8), (4.7, 8), (4.95, 48, "o")), k(t, (2.75, -26), (3.7, -26), (3.95, -10), (4.6, 0), (4.95, -28), (5.45, -28), (5.55, -14), (5.65, -28))), **tvar(t, "K", .1, OboNahoru=1., Udiv=.35 + .5 * dk, Mrk=max(.9 * dk * (t > 4.15), mrkani(t))))
    hraj(K, d)
    vz = w(t, 4.42, 99, .20)                                   # vysílačka k puse
    pk = w(t, 5.05, 5.7, .12, .15)
    e = poj(J, JX, .10, -8, bend=3 + 30 * dk, L=smer((.30, -.06, .93), (.20, -.10, 1.70), dk), Ld=smer((0, 0, -1), (-.8, .1, .6), dk), Lp=smer((-1, 0, 0), (-.3, .4, -.9), dk), pest=(24 - 10 * dk, 24 + 34 * vz))
    q = poj(J, JX, .10, -8, R=smer((-.27, -.02, 1.02), (-.13, -.27, 1.47), vz), Rd=smer((.5, .1, -.8), (.62, -.30, .70), vz), Rp=smer((.6, .5, .4), (.45, .80, -.10), vz), Rpole=(-.9, .1, -.5))
    e.update({a: q[a] for a in ("R", "Rd", "Rp", "Rpole")})
    e["hip"] = (*e["hip"][:2], e["hip"][2] - .22 * dk)
    e.update(hlava=(k(t, (2.75, -30), (3.7, -30), (3.9, 0), (4.6, 0), (4.8, -6), (5.0, -26 + 0), (5.6, -20)), k(t, (2.75, 8), (3.7, 8), (3.9, -4), (4.6, 4))), tilt=5 * pk)
    e.update(tvar(t, "J", 0., OboNahoru=k(t, (2.75, .1), (4.1, .1), (4.35, 1.)), Soustredeni=.7 * vz * (1 - dk), Mrk=max(k(t, (2.75, .30), (3.75, .30), (3.85, 0)), .8 * dk * (t > 4.2), mrkani(t, 1.7))))
    hraj(J, e)
    b, n = prostor(JX, .10, -8)
    if vz < .05:
        VYSR.hide_render = True
    else:
        drz(VYSR, V(ruka(J, "R")) + V(n(.012, -.030, -.055)), n(.08, .10, 1), 172)
    if t < pr - .42:
        pd, _ = pepa_lopata(t, .02, 5.0, 200)
        hraj(P, pd)
    else:                                                      # Pepa padne za hromadu
        v = float(k(t, (pr - .42, 0.), (pr - .12, 1., "i")))
        q = poj(P, .02, 5.0, 160, bend=6 + 44 * v, L=smer((.35, -.2, 1.0), (.14, -.24, 1.24), v), R=smer((-.35, -.2, 1.0), (-.14, -.24, 1.24), v), Ld=(-.5, .4, .7), Rd=(.5, .4, .7), prekvapeni=1., pest=(10, 10))
        q["hip"] = (*q["hip"][:2], q["hip"][2] - .50 * v)
        hraj(P, q)
        s = min(1, (t - pr + .42) / .5)
        LOPATA.matrix_world = T(-.55 - .5 * s, 4.6, .06 + 1.1 * (1 - s) ** 2) @ R4(0, 90 * s + 10, 60)
    dej_hromadu(.98, 5.9, 1.0)
    ot = .05 * puls(t, pr, .05, .1, .4)
    kamera((k(t, (2.75, -.05), (5.85, .08)), k(t, (2.75, -4.3), (4.2, -4.1, "l"), (4.8, -3.7), (5.85, -3.3)), k(t, (2.75, 1.15), (4.2, 1.10), (4.8, 1.30), (5.85, 1.36))), (.10, 0, k(t, (2.75, 1.42), (4.2, 1.52), (4.75, 1.30), (5.85, 1.36))), k(t, (2.75, 50), (4.3, 54), (5.85, 44)), roll=k(t, (pr - .1, 0), (pr + .05, -6, "o"), (pr + .45, 0)), ruka=.006 + ot, t=t * 9)
    if t > pr - .5:
        PR1.fuk(t, pr - .20, pr + .35, (.2, 2.4, 1.6), (0, -1, -.25), 13, .9, .8, .022, 2., 1.2)
    svetla(1.45, 1.3)
    snih(t, .2)


# ============================================================================ N3) věž, kafe a výškovka
def N3a(t):
    """„Letí na věž! Letí na mě!“ – v okně roste vrtule."""
    jev((M, A), ("L", "H", "hrnek"))
    d_ = 44 * math.exp(-1.08 * (t - 5.85))                      # roste stále stejně rychle, takže se řítí
    p = V((VEZ.x - 3.2 - d_, VEZ.y + .95 + .085 * d_, VEZ.z + 1.95 + .3 * math.sin(t * 3) * min(1, d_ / 20)))
    L.poza(p, 85, 1, 9 * math.sin(t * 4.2) * min(1, d_ / 26), kridelka=9 * math.cos(t * 4.2), vrtule=t * 2100, plyn=.9)
    arny_v(t, Udiv=1., Mnau=.6 * w(t, 7.2, 99), Zornice=1.)
    H.poza(L.M @ V((.02, .80, .44)), 85, mer=1.2, vicka=.2)
    ot = float(k(t, (7.02, 0.), (7.34, 1.)))
    x, y = VEZ.x + .10, VEZ.y + .02
    yaw = -112 + 178 * ot
    uk = w(t, 6.28, 6.98, .16, .12)                            # ukazuje na okno
    rk = w(t, 7.30, 99, .14)                                   # ruce nahoru
    e = poj(M, x, y, yaw, VEZ.z, bend=2 - 5 * ot, L=smer(smer((.25, -.05, .88), (.38, -.42, 1.49), uk), (.33, -.22, 1.50), rk), Ld=smer(smer((0, 0, -1), (.35, -.95, .08), uk), (.35, -.35, .85), rk), Lp=smer(smer((-1, 0, 0), (0, 0, -1), uk), (-.1, -.9, .3), rk),
            R=smer((-.17, -.30, 1.13), (-.33, -.24, 1.36), rk), Rd=(.75, -.45, .25), Rp=(.45, .3, -.2), pest=(24 + 8 * uk - 18 * rk, 52), prst=("L", uk), hlava=(k(t, (5.85, -6), (6.9, 0), (7.1, 24), (7.34, 0)), -4))
    kr = max(usta(t, "M"), .6 * w(t, 7.95, 99, .1))
    e.update(tvar(t, "M", 0., OboNahoru=.6 + .4 * ot, Udiv=max(.3, kr), Mrk=0))
    hraj(M, e)
    drz(HRNEK, ruka(M, "R") + V((.01, .02, -.05)), (.06 * math.sin(t * 40) * rk, .05 * math.sin(t * 33) * rk, 1), 80 + yaw)
    kamera((k(t, (5.85, VEZ.x + 2.50), (8.22, VEZ.x + 2.28)), VEZ.y + .34, 14.86), (VEZ.x - 1, VEZ.y + .31, 14.78), k(t, (5.85, 52), (7.1, 50), (7.35, 46, "o"), (8.22, 45)), ruka=.004 + .012 * rk, t=t * 7)
    svetla(1.5, 1.2, body=[((VEZ.x + 1.2, VEZ.y - .6, 16.1), 34, "#FFD9A0")])
    snih(t, .15, bez=bez_kabiny)


def k_vezi(t):
    """Dráha letadla k věži a těsně přes střechu."""
    return V((VEZ.x - 27.5 + 24 * (t - 8.22), VEZ.y + .3, 15.1 + 5.0 * float(k(t, (8.72, 0.), (9.32, 1.)))))


def N3b(t):
    """„Páku k sobě!“ – zelené kormidlo na ocase jde nahoru, příď se zvedá a věž mizí pod letadlem."""
    jev((A,), ("L", "H"))
    v = float(k(t, (8.62, 0.), (8.86, 1., "o")))
    st = float(k(t, (8.66, 0.), (9.0, 27.), (9.35, 30.), (9.55, 24.)))
    L.poza(k_vezi(t), 90, st, 3 * math.sin(t * 7), vyskovka=27 * v, vrtule=t * 2100, plyn=1.)
    y, p, n = L.uhly
    arny_v(t, pitch=p - 12 * v, usi=20 + 20 * v, hl=(6 * math.sin(t * 9), 10 * v, 0))
    H.poza(L.M @ V((.02, .80, .44)), 90, pitch=p, hlava=(0, -20 * v, 0), let=0, mer=1.2, vicka=.1)
    X = T(L.M.translation) @ R4(90, -.45 * st)
    kam_v(X, k(t, (8.22, (.95, 4.15, 1.25)), (9.55, (.62, 3.75, .80))), k(t, (8.22, (-.10, -3., .75)), (8.7, (-.10, -3., .70)), (9.55, (0, -2.5, .10))), 58, svet=1, ruka_=.02, t=t * 9)
    sp = pop(t, 8.80)
    dej_sipku(SIPH[0], L.M @ V((.50, 1.95, .26)), L.M.to_3x3() @ V((0, -.3, 1)), .46 * sp, .42 * sp)
    svetla(1.2, 1.4)
    snih(t, .45, rych=(24, 0, 0), blizko=2.4)
    if t > 9.12:
        PR1.fuk(t, 9.16, 9.6, (VEZ.x - 2.2, VEZ.y + .2, 18.2), (.4, .2, 1), 5, 1.4, .8, .06, 4., 2.5)


def N3c(t):
    """„Moje kafe!“"""
    jev((M,), ("hrnek",))
    x, y = VEZ.x + .10, VEZ.y + .12
    ra = 9.62                                                  # letadlo přeletí, věž se otřese, kafe je na uniformě
    s = w(t, ra, 99, .08)
    ot = .05 * puls(t, 9.55, .03, .12, .35)
    kl = w(t, 9.98, 99, .25)                                   # podívá se na sebe
    zp = w(t, 10.42, 99, .2)
    e = poj(M, x, y, 88, VEZ.z, bend=2 + 5 * kl * (1 - zp), L=smer((.33, -.22, 1.50), (.26, -.24, 1.14), kl), Ld=smer((.35, -.35, .85), (.65, -.65, .25), kl), Lp=smer((-.1, -.9, .3), (0, -.3, .95), kl), R=smer((-.33, -.24, 1.36), (-.20, -.30, 1.06), kl), Rd=(.55, -.70, .1), Rp=(.45, .3, -.2), pest=(8, 52),
            hlava=(0, k(t, (9.55, -8), (9.95, -8), (10.1, 26, "o"), (10.38, 26), (10.55, -4, "o"))), tilt=8 * zp)
    e.update(tvar(t, "M", -.0, OboNahoru=k(t, (9.55, 1.), (10.0, .2), (10.4, .2), (10.6, .9)), Udiv=max(.75 * (1 - w(t, 9.9, 99, .15)), usta(t, "M")), Mrk=max(.95 * puls(t, ra - .03, .05, .12, .12), mrk(t, 10.75))))
    hraj(M, e)
    na_kost(SKVRNA, M, "chest")
    SKVRNA.hide_render = t < ra + .02
    drz(HRNEK, ruka(M, "R") + V((.01, .02, -.05)), smer((0, 0, 1), (.75, -.05, .15), w(t, 9.55, 99, .12)), 170)
    c = V(ruka(M, "R"))
    KAPKY.fuk(t, 9.56, ra + .04, (x + .30, y - .04, VEZ.z + 1.42), (-.6, .1, .15), 2.6, .7, .55, .012, 9., .05, zem=VEZ.z + .02)
    if t > 10.3:                                               # poslední kapka
        KAPKY.fuk(t, 10.42, 10.44, c + V((.07, 0, -.02)), (0, 0, -1), .3, .05, .5, .016, 9., .0, zem=VEZ.z + .02)
    PR2.fuk(t, 9.4, 10.5, (VEZ.x - 5.0, VEZ.y + .6, 17.6), (0, 0, -1), 2.5, .10, 1.3, .07, 6., 1.0, zem=10.)      # sníh ze střechy za oknem
    kamera((VEZ.x + 2.28, VEZ.y + .34, 14.86 + ot * math.sin(t * 70)), (VEZ.x - 1, VEZ.y + .20 + ot * math.sin(t * 57), 14.72 + ot * math.cos(t * 63)), k(t, (9.55, 45), (10.0, 45), (11.0, 40)), roll=20 * ot * math.sin(t * 40), ruka=.003, t=t * 3)
    svetla(1.5, 1.2, body=[((VEZ.x + 1.2, VEZ.y - .6, 16.1), 34, "#FFD9A0")])
    snih(t, .15, bez=bez_kabiny)


# ============================================================================ N4) výškovka: odkud a kam
def N4a(t):
    """„To je výškovka.“ Holub si na ní sedí… až ho vystřelí."""
    jev((A,), ("L", "H"), nad=True)
    st = 11.66
    v = float(k(t, (11.0, 0), (11.34, 0), (11.50, -10), (st, -10), (st + .09, 27, "i"), (12.0, 22), (12.33, 10)))
    L.poza((-90 + 24 * (t - 11), 30 + 8 * (t - 11), 88), 110, 3 + 5 * w(t, st, 99, .4), 4 * math.sin(t * 3), vyskovka=v, vrtule=t * 2100, plyn=.8)
    arny_v(t, hl=(0, 0, 0))
    y, p, n = L.uhly
    sed_ = V((.43, 1.86, .215))
    if t < st + .03:
        H.poza(L.M @ (sed_ + V((0, 0, .11 * math.sin(rad(v))))), 110 - 70, pitch=0, roll=0, hlava=(24 * math.sin(t * 2.2), 0, 0), vicka=.62, mer=1.2)
    else:
        s = t - st - .03
        q = L.M @ (sed_ + V((.10 * s, .25 * s, .08)))
        q.z += 3.4 * s - 4.6 * s * s
        H.poza(q, 110 - 70 + 420 * s, pitch=-20 + 260 * s * (s < .45), let=1, mav=let_mav(s * 9 + .2, 1.2), nohy=(-40, 50), hlava=(0, 0, 0), vicka=0, mer=1.2)
    kam_v(L.M, k(t, (11.0, (1.75, 3.55, .95)), (12.33, (1.55, 3.35, 1.0))), (.12, 1.55, .36), k(t, (11.0, 44), (st, 42), (12.33, 50)), svet=1, ruka_=.008, t=t * 4)
    svetla(1.35, 1.4)
    snih(t, .35, rych=(24, 8, 0), blizko=2.4)


def N4b(t):
    """„K sobě nahoru, od sebe dolů.“ Trup v řezu: tlapy, knipl i ocas najednou."""
    jev((A,), ("L", "H"), nad=True)
    v = float(k(t, (12.33, 4.), (12.40, 0.), (12.60, 27., "o"), (13.12, 27.), (13.42, -27., "o"), (14.0, -27.), (14.3, -12.)))
    st = float(k(t, (12.33, 0.), (12.50, 0.), (12.95, 17.), (13.30, 15.), (13.75, -19.), (14.3, -17.)))
    dz = float(k(t, (12.33, -.5), (12.6, -.5), (13.35, 1.0), (13.6, .95), (14.3, -1.5)))
    x0, y0 = -40, 120 - 24 * (t - 12.33)
    L.poza((x0, y0, 88 + dz), 0, st, 0, vyskovka=v, vrtule=t * 2100, plyn=.8, rez=True)
    lev = .10 * w(t, 13.48, 99, .22)                           # při klesání se vznáší nad sedadlem
    arny_v(t, sed=.37 + lev, usi=10 + 30 * w(t, 12.6, 13.3) - 26 * w(t, 13.45, 99), telo=(0, 0, -.03 * w(t, 12.6, 13.3), 0), hl=(0, 8 * w(t, 12.6, 13.3) - 8 * w(t, 13.45, 99), 0), Udiv=.4 + .6 * w(t, 13.45, 99), Zornice=.8, Privrene=.6 * w(t, 12.6, 13.3), mavni=(14, t * 12))
    H.poza(L.M @ V((.0, .92, .42 + 1.5 * lev)), 0, pitch=L.uhly[1], hlava=(30, 0, 0), let=1 if lev > .02 else 0, mav=(20 + 30 * math.sin(t * 40), 10), vicka=.1 if lev > .02 else .6, mer=1.2)
    kamera((x0 + 8.4, y0 - .10, 88.7), (x0, y0 + .16, 88.15), 46, ruka=.006, t=t * 3)
    X = L.M.to_3x3()
    p1, p2 = pop(t, 12.52, 13.18), pop(t, 13.34)
    dej_sipku(SIPH[0], V((x0 + .3, y0 - .75, 88.95 + dz)), (0, 0, 1), 1.05 * p1, .90 * p1)
    dej_sipku(SIPD[0], V((x0 + .9, y0 + .75, 87.45 + dz)), (0, 0, -1), 1.05 * p2, .90 * p2)
    dej_sipku(SIPH[1], L.M @ V((.55, 1.95, .28)), X @ V((0, -.35, 1)), .42 * p1, .40 * p1)
    dej_sipku(SIPD[1], L.M @ V((.55, 1.95, .10)), X @ V((0, -.35, -1)), .42 * p2, .40 * p2)
    svetla(1.45, 1.3)
    snih(t, .3, rych=(0, -24, 0), blizko=4.)


# ============================================================================ N5–N6) hora a křidélka
CESTA = [(-32 + 27 * .35 * i, 60, 90 + .19 * i) for i in range(8)] + [(41.0, 59.4, 91.6), (49.6, 56.6, 92.2), (55.6, 50.0, 92.8), (58.4, 41.4, 93.2), (58.8, 32.0, 93.4)]


def let_k_hore(q):
    return krivka(CESTA, q / .35)


def cas_letu(t):
    """Čas na dráze: při výkladu křidélek svět skoro zamrzne, pak se rozjede zpomaleně."""
    return t - 14.3 if t < 16.95 else 2.65 + .030 * (min(t, 19.95) - 16.95) + .60 * max(0, t - 19.95)


def k_hore(t, **kw):
    q = cas_letu(t)
    p, yaw, st, _ = po_draze(let_k_hore, q)
    na = 6 * math.sin(q * 3) if t < 16.95 else 6 * math.sin(2.65 * 3) + float(k(t, (19.95, 0.), (20.55, 58.), (21.75, 66.)))
    a = float(k(t, (15.75, 0.), (15.95, 26., "o"), (16.95, 26.)))
    return L.poza(p, yaw, st * .8 + 2, na, **{**dict(kridelka=a, vrtule=q * 2100 + 200, plyn=.9), **kw})


KZ = (50.9, 57.2)                                              # kde stojí kamzík


def N5a(t):
    """Kocour a holub si hledí do očí… a z mraků před nimi roste hora."""
    jev((A,), ("L", "H"), nad=True, stit_=True)
    k_hore(t)
    ob = w(t, 14.98, 99, .14)
    arny_v(t, hl=(0, 12 * (1 - ob) - 10 * ob, 0), krk=(0, 10 * (1 - ob), 0), usi=6 + 24 * ob)
    na_stroji((.03, -.33, .665), 180, hlava=(k(t, (15.0, 0), (15.16, 176, "o")), 0, k(t, (14.3, 0), (14.6, 14), (14.9, -10), (15.0, 0))), vicka=k(t, (15.1, .55), (15.2, 0)), mer=1.2)
    dej_kamzika(*KZ, -52, hlava=(0, 0, 0))
    kam_v(L.M, k(t, (14.3, (-.34, 1.95, 1.38)), (15.65, (-.28, 1.60, 1.32))), (.10, -6, .55), k(t, (14.3, 58), (14.98, 54), (15.65, 44)), svet=.8, ruka_=.010, t=t * 5)
    svetla(1.2, 1.3)
    snih(t, .35, rych=(27, 0, 0), blizko=2.4)


def N5b(t):
    """Dva vyděšené obličeje. „Páku doprava!“"""
    jev((A,), ("L", "H"), nad=True)
    k_hore(t)
    y, p, n = L.uhly
    v = float(k(t, (15.75, 0.), (15.95, 1., "o")))
    kr = w(t, 15.62, 99, .1)
    arny_v(t, hl=(4 * math.sin(t * 50), -6, -10 * v), Mnau=.95 * kr, Udiv=1., Zornice=1., usi=36 + 8 * math.sin(t * 45), roll=n + 13 * v)
    H.poza(L.M @ V((.20, -.33, .655)), y, pitch=p, roll=n, let=1, mav=(38 + 16 * math.sin(t * 46), 30), hlava=(0, -8, 8 * math.sin(t * 40)), vicka=0, predkrk=.5, mer=1.2)
    kam_v(L.M, k(t, (15.65, (-.30, -2.15, 1.10)), (16.95, (-.10, -1.62, 1.10))), k(t, (15.65, (.06, .1, .72)), (16.95, (.03, .1, .74))), 45, svet=.6, roll=k(t, (15.65, 5), (16.95, -3)), ruka_=.012, t=t * 12)
    svetla(1.35, 1.6, -1)
    snih(t, .45, rych=(27, 0, 0), blizko=2.4)


def N6a(t):
    """Svět zamrzne: kamera obletí letadlo a křidélka ukážou, co umějí."""
    jev((A,), ("L", "H"), nad=True, stit_=True)
    k_hore(t, kridelka=0)
    y, p, n = L.uhly
    a, b = (float(k(t, (z_, 0.), (z_ + .22, 1., "o"))) for z_ in (18.14, 19.12))
    L.dej("kridelko_P", OTOC(27 * a)), L.dej("kridelko_L", OTOC(-27 * b))
    L.dej("knipl", OTOC(-27 * .6 * max(a, .7), "Y"), Z4((1, 1, 1.25)))
    arny_v(16.9, hl=(0, -6, -10), Mnau=.95, Udiv=1., Zornice=1., usi=36, roll=n + 13, Mrk=0)
    H.poza(L.M @ V((.20, -.33, .655)), y, pitch=p, roll=n, let=1, mav=(44, 30), hlava=(k(t, (17.3, 0), (17.6, -150), (19.3, -150), (19.6, 0)), -8, 0), vicka=k(t, (17.6, 0), (17.7, .5), (18.6, .5), (18.7, 1.), (18.85, .5)), predkrk=.5, mer=1.2)
    dej_kamzika(*KZ, -52, hlava=(k(t, (16.95, 0), (17.6, -20)), -14, 0))
    u = float(k(t, (16.95, 0.), (19.95, 1., "s")))
    uh = rad(-34 + 66 * u)                                     # oblet zezadu zprava doleva
    R_ = k(t, (16.95, 4.2), (17.7, 7.9), (19.95, 7.6))
    kam_v(L.M, (R_ * math.sin(uh), R_ * math.cos(uh), k(t, (16.95, 1.6), (17.7, 3.5), (19.95, 3.0))), (0, -.35, .05), k(t, (16.95, 46), (17.6, 50), (19.95, 52)), svet=1, roll=k(t, (16.95, 0), (17.7, 7), (19.95, -7)))
    X = L.M.to_3x3()
    pa, pb = pop(t, 18.22), pop(t, 19.20)
    dej_sipku(SIPH[0], L.M @ V((-1.70, .22, .16)), X @ V((0, 0, 1)), .95 * pa, .85 * pa)
    dej_sipku(SIPD[0], L.M @ V((1.70, .22, -.42)), X @ V((0, 0, -1)), .95 * pb, .85 * pb)
    svetla(1.2, 1.3)
    snih(14.3 + cas_letu(t), .6, vel=1.5)


def N6b(t):
    """„…nakloní do zatáčky.“ Křídlo škrtne o štít, sníh spadne na kamzíka."""
    jev((A,), ("L", "H"), nad=True, stit_=True)
    k_hore(t, kridelka=float(k(t, (19.95, 27.), (20.5, 22.), (20.9, 0.))))
    L.dej("kridelko_L", OTOC(-27 * float(k(t, (19.95, 1.), (20.5, 1.), (20.9, 0.)))))
    y, p, n = L.uhly
    arny_v(t, Mnau=.9, Udiv=1., Zornice=1., usi=36, hl=(0, -6, 0))
    H.poza(L.M @ V((.02, .80, .44)), y, pitch=p, roll=n, vicka=0, mer=1.2)
    kz = V((*KZ, na_stitu(*KZ)))
    za = 20.95
    zas = t > za + .22
    dej_kamzika(*KZ, -52, hlava=(k(t, (19.95, -34), (20.5, -20), (20.95, 30), (21.2, 0)), k(t, (19.95, -24), (20.9, -34), (21.1, 10), (21.5, 0)), 8 * puls(t, 21.45, .08, .1, .1)), snih_=zas)
    PR1.fuk(t, za - .35, za + .30, kz + V((1.6, 1.2, 3.1)), (-.5, -.6, .1), 6., 1.0, .9, .075, 7., 2.0, zem=kz.z - 1.5)
    PR2.fuk(t, za, za + .35, kz + V((.1, .1, 1.7)), (0, 0, -1), 1.5, 1.2, .7, .06, 6., .6, zem=kz.z - .5)
    ot = .10 * puls(t, za - .1, .05, .2, .4)
    d_ = V((-.66, -.75, 0))
    kamera(kz + d_ * 4.6 + V((0, 0, 1.25)), kz + V((k(t, (19.95, -1.0), (20.8, .2), (21.75, .1)), k(t, (19.95, .8), (20.8, 0)), k(t, (19.95, 1.9), (20.8, 1.7), (21.3, 1.15)))), k(t, (19.95, 56), (20.9, 54), (21.35, 38, "o"), (21.75, 36)), roll=k(t, (19.95, 6), (20.9, -5), (21.3, 0)), ruka=.004 + ot, t=t * 14)
    svetla(1.4, 1.3)
    snih(14.3 + cas_letu(t), .5)


# ============================================================================ N7) pedály
def N7a(t):
    """Na modelu v tátově ruce: modré kormidlo otáčí nosem."""
    jev((J, K, P), ("RC", "rc_vys", "hulka0", "hulka1"))
    sm_ = float(k(t, (22.95, 0.), (23.15, 24., "o"), (23.55, 24.), (23.75, 0.), (24.05, 26., "o"), (24.55, 26.), (24.8, -26.), (25.4, -26.)))
    ot = float(k(t, (23.9, 0.), (24.45, 30.), (24.7, 30.), (25.25, -30.)))
    cx, cy, cz = .12, -.86, 1.42
    RC.poza((cx, cy, cz + .012 * math.sin(t * 5)), 180 - ot, 4, -ot * .2, smerovka=sm_, vrtule=20, rychle=False)
    kx, jx = -.40, .48
    uk = w(t, 21.92, 22.85, .14, .2)                           # „A pedály?“ – ukáže na směrovku
    d = {**poj(K, kx, -.52, 14, bend=4), **drzi_vys(K, kx, -.52, 14, l=(-sm_ * .8, 0))}
    q = poj(K, kx, -.52, 14, R=smer((-.2, -.2, .75), (-.02, -.34, 1.12), uk), Rd=(.5, -.8, .25), Rp=(0, 0, -1), Rpole=(-.8, .2, -.6))
    if uk > .02:
        for a in ("R", "Rd", "Rp"):
            d[a] = smer(d[a], q[a], uk)
        d["pest"], d["prst"] = (46, 46), ("R", uk)
    d.update(look=(cx, cy + .2, cz + .02), hlava=(0, -4), **tvar(t, "K", .4, OboNahoru=.8, Udiv=max(.12, usta(t, "K"))))
    hraj(K, d)
    b, n = prostor(jx, -.10, -18)
    e = poj(J, jx, -.10, -18, bend=14, pest=(18, 14), look=(cx, cy + .1, cz + .05))
    e.update(R=(cx + .10, cy + .20, cz - .125), Rd=(-.55, -.80, .12), Rp=(0, 0, 1), Rpole=n(-.6, .2, -.9), L=smer(b(.30, -.06, .93), (cx + .22, cy - .02, cz + .13), w(t, 22.9, 23.75, .15, .2)), Ld=smer((0, 0, -1), (-.72, -.50, -.05), w(t, 22.9, 23.75, .15, .2)), prst=("L", w(t, 22.9, 23.75, .15, .2)))
    e.update(tvar(t, "J", .5, OboNahoru=.5))
    hraj(J, e)
    hraj(P, pepa_hulky(t, .10, 6.2, 0, radost=.8, bend=6 * math.sin(t * 3), hlava=(20 * math.sin(t * 1.5), 0)))      # v pozadí mává hůlkami na nikoho
    dej_hulky()
    kamera(k(t, (21.75, (.34, -3.15, 1.74)), (25.4, (-.10, -2.95, 1.66), "l")), k(t, (21.75, (-.03, -.6, 1.30)), (25.4, (.0, -.6, 1.30))), k(t, (21.75, 45), (25.4, 41)), ruka=.004, t=t * 3)
    svetla(1.5, 1.2)
    snih(t, .2)


def N7b(t):
    """„Na ty nedosáhne!“ Řez kabinou: krátké nohy, dlouhá cesta dolů."""
    jev((A,), ("L", "H"), nad=True)
    sj = float(k(t, (26.95, 0.), (27.42, 1., "i")))            # sklouzne dolů
    se = 27.62                                                 # šlápne na pedál
    pe = float(k(t, (se, 0.), (se + .10, 1., "o"), (28.0, 1.), (28.12, -.7), (28.6, -.2)))
    pl = float(k(t, (28.10, .85), (28.20, 0., "i")))           # zadkem stáhne plyn
    yaw = 0 - 16 * float(k(t, (se + .05, 0.), (28.05, 1.), (28.6, .1)))
    x0, y0 = -40, 110 - 22 * (t - 25.4)
    L.poza((x0, y0, 88), yaw, 1, 3 * math.sin(t * 2.4) - 8 * pe, smerovka=24 * pe, pedaly=1.2 * pe, vrtule=min(t, 28.2) * 2100, rychle=t < 28.3, plyn=pl, rez=True)
    y, p, n = L.uhly
    na = w(t, 25.75, 26.95, .3, .12)                           # natahuje se
    ky = na * (.5 + .5 * math.sin(t * 17))
    q0, q1 = V((0, .20 - .10 * na, .37 - .06 * na)), V((.03, -.28, -.06))
    kde = q0.lerp(q1, sj)
    tl = {"P.L": (.10, -.20 - .06 * ky, .02 - .16 * na - .04 * ky, 60 * na), "P.R": (-.05, -.15, .05)} if sj < .02 else None
    A.poza(kde=L.M @ kde, yaw=y, pitch=p + 10 * na + 66 * sj, roll=n + 5 * math.sin(t * 20) * (sj > .9), scale=1., akce=("Sed", 60) if sj < .5 else ("Jump", 12), tlapky=tl, krk=(0, 26 * na, 0), hl=(8 * na, 14 * na, 0), usi=10 + 16 * na, Udiv=.5, Zornice=.9, Mrk=mrk(t, 25.6), mavni=(16 + 16 * sj, t * (14 + 10 * sj)), telo=(0, 0, 0, 0))
    H.poza(L.M @ V((.0, .60, .455)), y, pitch=p, roll=n, hlava=(k(t, (25.4, 20), (26.0, 0)), k(t, (26.0, 0), (26.3, 24), (28.0, 24), (28.3, -10)), 6 * math.sin(t * 2)), vicka=k(t, (27.4, .55), (27.7, .55), (28.2, .1)), predkrk=k(t, (26.0, 0), (26.4, 1.2), (28.0, 1.2), (28.3, 0)), mer=1.2)
    kam_v(T(L.M.translation) @ R4(0), k(t, (25.4, (3.7, -.42, .42)), (27.3, (3.3, -.40, .30)), (27.8, (3.7, -.1, .42)), (28.6, (3.9, -.1, .45))), k(t, (25.4, (0, -.22, .30)), (27.3, (0, -.28, .22)), (28.6, (0, -.24, .28))), 42, svet=1, ruka_=.005, t=t * 3)
    svetla(1.5, 1.2, body=[(L.M @ V((.9, -.5, .3)), 3.0, "#FFE3BC")])
    snih(t, .3, rych=(0, -22, 0), blizko=2.6)


# ============================================================================ N8–N9) ticho a pád
def N8(t):
    """Vrtule stojí. Z kabiny pomalu vylezou dvě uši."""
    jev((A,), ("L", "H"), nad=True)
    x0, y0 = -40, 60 - 20 * (t - 28.6)
    L.poza((x0, y0, 88 - .25 * (t - 28.6)), 0, 3 + 2.4 * (t - 28.6), 3 * math.sin(t * 1.3), vrtule=24 + 26 * math.exp(-5 * (t - 28.6)) * math.cos((t - 28.6) * 16), rychle=False, plyn=0.)
    y, p, n = L.uhly
    vy = float(k(t, (28.6, 0.), (29.55, 0.), (29.95, .42), (30.35, .42), (30.75, 1.)))      # napřed uši, pak oči
    A.poza(kde=L.M @ V((0, .16, -.10 + .47 * vy)), yaw=y, pitch=p, roll=n, akce=("Sed", 60), hl=(0, k(t, (30.8, 0), (31.0, 8)), 9 * w(t, 31.05, 99, .2)), usi=k(t, (29.9, 0), (30.1, 22), (30.3, -8), (30.7, 6)) + 0., Udiv=.6 + .4 * w(t, 30.9, 99), Zornice=1., Mrk=mrk(t, 30.95, 31.15), tlapky={"P.L": (.13, -.17, .11), "P.R": (-.13, -.17, .11)} if vy > .9 else None, mavni=(4, t))
    ko = w(t, 30.95, 31.5, .15, .15)
    H.poza(L.M @ V((.16, .60, .47)), y + 6, pitch=p, roll=n, hlava=(k(t, (28.6, 0), (30.95, 0), (31.12, -34, "o"), (31.5, -34)), k(t, (28.6, 8), (30.9, 8), (31.1, 0)), 10 * math.sin(t * 1.4)), vicka=k(t, (29.0, .1), (29.4, .5), (30.0, 1.), (30.12, .5)), mer=1.2)
    kam_v(L.M, k(t, (28.6, (-.62, -3.95, .72)), (31.6, (-.42, -3.25, .86), "l")), k(t, (28.6, (.02, -.8, .28)), (31.6, (.04, -.6, .44))), k(t, (28.6, 46), (31.6, 40)), svet=1, ruka_=.004, t=t * 1.5)
    svetla(1.35, 1.4, -1)
    snih(t, .35, rych=(0, -16, 0), blizko=2.4)


def N9(t):
    """„Křídlo ho neudrží!“ – oranžové šipky pod křídly slábnou, až letadlo propadne."""
    jev((A,), ("L", "H"), nad=True)
    u = t - 31.6
    pr = float(k(t, (33.25, 0.), (34.9, 1., "i")))             # propad
    tr = w(t, 32.0, 99, 1.2)
    x0, y0 = -40, 10 - 15 * u
    dz = -4.2 * pr
    na = 5 * math.sin(t * 9) * tr + 26 * float(k(t, (33.2, 0.), (33.9, 1.), (34.9, .5)))
    st = float(k(t, (31.6, 11.), (33.1, 19.), (33.6, 15.), (34.9, 4.)))
    L.poza((x0 + .03 * math.sin(t * 34) * tr, y0, 87 + dz + .03 * math.sin(t * 41) * tr), 0, st + 1.2 * math.sin(t * 13) * tr, na, vrtule=24, rychle=False, vyskovka=14, plyn=0.)
    y, p, n = L.uhly
    arny_v(t, hl=(k(t, (31.6, 0), (32.8, 0), (33.0, 34), (33.6, -30), (34.2, 0)), k(t, (33.2, 0), (33.5, 20)), 0), Udiv=1., Zornice=1., usi=20 + 10 * math.sin(t * 40), Mnau=.8 * w(t, 33.45, 99, .1))
    H.poza(L.M @ V((.02, .80, .44)), y, pitch=p, roll=n, hlava=(40, 0, 0), vicka=.1, let=1 if t > 33.5 else 0, mav=(40 + 20 * math.sin(t * 44), 20), mer=1.2)
    kamera((x0 + 4.9, y0 - 5.4, 86.2 + dz * .55), (x0, y0 - .1, 87.0 + dz * .72), k(t, (31.6, 44), (34.9, 48)), roll=k(t, (31.6, -5), (34.9, 6)), ruka=.012 + .03 * tr, t=t * 8)
    si = float(k(t, (31.75, 0.), (31.95, 1., "o"), (32.4, .92), (33.05, .34), (33.40, 0.)))
    bl = .82 + .18 * math.sin(t * (18 + 14 * tr))
    for o, sg in zip(SIPH, (-1, 1)):
        dej_sipku(o, L.M @ V((sg * 1.45, -.1, -.40 - .95 * si)), (0, 0, 1), 1.0 * si * bl, .85 * si * bl ** .5)
    if t > 33.3:
        d_ = pop(t, 33.42)
        dej_sipku(SIPD[0], V((x0 + 1.9, y0 - 1.2, 87.5 + dz)), (0, 0, -1), 1.25 * d_, 1.0 * d_)
    svetla(1.4, 1.4)
    snih(t, .35, rych=(0, -15, -4 * pr), blizko=3.)


# ============================================================================ N10) „Dolů? Vždyť padá!“
def N10a(t):
    jev((J, K, P), ("vys", "lopata"))
    b, n = prostor(KX, Y0, 34)
    tah = math.sin(t * 15) * w(t, 35.7, 36.6, .1, .1)
    d = {**poj(K, KX, Y0, 34, bend=-4, L=(.34, -.32, .96 + .03 * tah), Ld=(.55, -.80, .2), Lp=(-.5, .3, -.6), R=(-.22, -.30, 1.30), Rd=(-.25, -.45, .85), Rp=(.2, -.9, .3), pest=(56, 20), twist=6 * tah), **tvar(t, "K", -.0, OboNahoru=1., Udiv=max(.30, usta(t, "K")))}
    d["look"] = (JX - .06, -.12, 1.72)
    uk = w(t, 35.80, 36.7, .12, .2)                            # ukáže nahoru
    if uk > 0:
        d["R"], d["Rd"], d["Rp"], d["prst"] = smer(d["R"], b(-.24, -.10, 1.44), uk), smer(d["Rd"], n(-.2, .1, 1), uk), smer(d["Rp"], n(0, -1, 0), uk), ("R", uk)
        d["pest"] = (56, 20 + 30 * uk)
    hraj(K, d)
    e = poj(J, JX, Y0 + .1, -26, bend=6, L=(.30, -.06, .93), R=(-.16, -.28, 1.42), Rd=(.62, -.30, .70), Rp=(.45, .80, -.10), Rpole=(-.9, .1, -.5), pest=(24, 58), side=2.5 * tah)
    e.update(look=(KX, Y0, 1.10), **tvar(t, "J", .1, Soustredeni=.6, OboNahoru=.3))
    hraj(J, e)
    b, n = prostor(JX, Y0 + .1, -26)
    drz(VYSR, V(ruka(J, "R")) + V(n(.012, -.030, -.055)), n(.08, .10, 1), 154)
    pd, _ = pepa_lopata(t, .10, 5.2, 200, tempo=1.25)
    hraj(P, pd)
    dej_hromadu(1.06, 6.1, .95)
    kamera(k(t, (34.9, (-.16, -3.35, 1.12)), (36.85, (-.06, -3.05, 1.14), "l")), (k(t, (34.9, .08), (36.85, .10)), 0, 1.32), 45, roll=k(t, (34.9, 4), (36.85, 0)), ruka=.006, t=t * 4)
    svetla(1.5, 1.3)
    snih(t, .25)


def N10b(t):
    """„Právě! Potřebuje rychlost!“ – střemhlav do mraků, vrtule se roztočí."""
    jev((A,), ("L", "H"), nad=True)
    u = t - 36.85
    st = -float(k(t, (36.85, 24.), (37.3, 58.), (38.85, 62.)))
    s = 20 * u + 6. * u * u
    p = V((-40, 40 - s * .5, 143 - s * .86))
    naskok = 38.12
    vr = 24 + 60 * max(0, t - 37.0) ** 2.2 * 6 + (2600 * max(0, t - naskok))
    L.poza(p, 0, st, 5 * math.sin(t * 5), vyskovka=-24 * w(t, 36.9, 38.4, .15), vrtule=vr, rychle=t > naskok + .10, plyn=k(t, (naskok - .2, 0.), (naskok - .06, 1.)))
    y, pi_, n = L.uhly
    arny_v(t, sed=.40, usi=48 + 8 * math.sin(t * 50), Privrene=.35, Udiv=.7, Zornice=.8, Mnau=.7 * w(t, 38.2, 99), hl=(0, -26, 0), mavni=(10, t * 30))
    H.poza(L.M @ V((.03, .74, .46)), y, pitch=pi_ + 6, roll=n, hlava=(0, -20, 6 * math.sin(t * 40)), let=1, mav=(52 + 12 * math.sin(t * 50), 60), vicka=0, predkrk=1.4, nohy=(-20, -20), mer=1.2)
    kam_v(T(L.M.translation) @ R4(0, 34), k(t, (36.85, (1.5, -3.6, 1.30)), (38.85, (.95, -3.3, 1.05))), (0, -.15, .38), k(t, (36.85, 48), (38.0, 52), (38.85, 60)), svet=1, roll=k(t, (36.85, -8), (38.85, 10)), ruka_=.03, t=t * 13)
    svetla(1.4, 1.5, -1)
    snih(t, .9, rych=(0, -(20 + 12 * u) * .5, -(20 + 12 * u) * .86), vel=1.1)


# ============================================================================ N11) K zemi! Hangárem!
def prulet(t):
    """Dráha nízko nad plochou na západ, skrz hangár a do oblohy; v 39,50 je nad Jarposem."""
    x = .3 - 36. * (t - 39.50)
    z = float(k(t, (38.85, 7.5), (39.35, 2.75, "o"), (40.2, 3.25), (40.9, 3.4)))
    return V((x, -1.0, z))


def N11a(t):
    jev((J, K, P, A), ("L", "H", "vys"))
    L.poza(prulet(t), -90, k(t, (38.85, -14), (39.4, 5, "o"), (39.75, 2)), 7 * math.sin(t * 9), vrtule=t * 2100, plyn=1.)
    arny_v(t, Udiv=1., Mnau=.8, Zornice=1., usi=40)
    H.poza(L.M @ V((.02, .80, .44)), -90, vicka=0, mer=1.2)
    v = float(k(t, (38.98, 0.), (39.30, 1., "i")))
    dl = 16 * v
    d = poj(K, KX, Y0, 10, bend=4 + 54 * v, L=smer((.215, -.05, .53), (.10, -.13, .66), v), R=smer((-.215, -.05, .53), (-.10, -.13, .66), v), Ld=smer((0, 0, -1), (-.55, .55, .6), v), Rd=smer((0, 0, -1), (.55, .55, .6), v), Lp=smer((-1, 0, 0), (-.3, .4, -.8), v), Rp=smer((1, 0, 0), (.3, .4, -.8), v), pest=(10, 10), hlava=(30 * (1 - v), 10 * v))
    d["hip"] = (*d["hip"][:2], d["hip"][2] - .24 * v)
    d.update(tvar(t, "K", 0., Udiv=.6, Mrk=.9 * w(t, 39.25, 99, .1)))
    hraj(K, d)
    e = poj(J, JX - .22 * v, Y0 + .06, -20, bend=4 + 48 * v, L=smer((.30, -.06, .93), (.16, -.22, .98), v), R=smer((-.16, -.28, 1.42), (-.52, -.26, .74), v), Ld=smer((0, 0, -1), (-.5, .5, .7), v), Rd=smer((.62, -.3, .7), (-.7, -.4, -.3), v), Lp=smer((-1, 0, 0), (-.3, .4, -.8), v), Rp=smer((.45, .8, -.1), (0, -.2, -1), v), pest=(10, 58 - 48 * v), hlava=(-14, 8 * v))
    e["hip"] = (*e["hip"][:2], e["hip"][2] - .42 * v)
    e.update(tvar(t, "J", 0., OboNahoru=.9, Udiv=max(.3, usta(t, "J")), Mrk=.9 * w(t, 39.42, 99, .1)))
    hraj(J, e)
    if v < .3:
        b, n = prostor(JX, Y0 + .06, -20)
        drz(VYSR, V(ruka(J, "R")) + V(n(.012, -.030, -.055)), n(.08, .10, 1), 160)
    else:
        VYSR.matrix_world = T(JX + .35, -.75, .03) @ R4(40, 90)
    q = poj(P, .9, 5.4, 60, radost=0, prekvapeni=w(t, 39.35, 99, .1), hlava=(20, -10), bend=3)
    hraj(P, q)
    kamera((.05, k(t, (38.85, -3.9), (39.75, -3.7)), .72), (k(t, (38.85, .30), (39.3, .20), (39.75, -.15)), 0, k(t, (38.85, 1.62), (39.45, 1.60))), k(t, (38.85, 56), (39.75, 60)), roll=k(t, (38.85, -5), (39.5, 6)), ruka=.02 + .06 * puls(t, 39.45, .06, .1, .2), t=t * 14)
    PR1.fuk(t, 39.36, 39.8, (2.5, -.9, 1.5), (-1, 0, -.3), 16, .8, .7, .026, 2., 1.4)
    svetla(1.45, 1.3)
    snih(t, .25)


PX = -40.2                                                     # kde Pepa v hangáru zametá


def N11b(t):
    """Pepa má sluchátka a uklizeno. Měl."""
    jev((P, A), ("L", "H", "koste"))
    L.poza(prulet(t), -90, 1, 5 * math.sin(t * 8), vrtule=t * 2100, plyn=1.)
    arny_v(t, Udiv=1., Mnau=.9, Zornice=1., usi=40)
    H.poza(L.M @ V((.02, .80, .44)), -90, vicka=0, mer=1.2)
    ra = 40.62                                                 # letadlo je nad ním
    x, y = PX, -2.2
    b, n = prostor(x, y, -90)
    f = float(k(t, (ra - .03, 0.), (ra + .12, 1., "o")))
    if t < ra:
        me = math.sin(t * 8.5)
        a, c = V(b(.06 + .10 * me, -.42, .86)), V(b(-.10 - .04 * me, -.16, 1.18))
        mezi_rukama(KOSTE, a, c, .80)
        o_ = (c - a).normalized()
        q = poj(P, x, y, -90, bend=13, twist=8 * me, radost=1., zavrene_oci=k(t, (39.75, .85), (40.3, .85)), hlava=(10 * me, 8), tilt=8 * math.sin(t * 4.2))
        q.update(L=tuple(a), R=tuple(c), Ld=n(-.7, -.5, -.1), Rd=n(.6, -.6, -.2), Lp=tuple(-o_.cross(V(n(1, 0, 0)))), pest=(62, 62))
        hraj(P, q)
        dej_hromadu(x - .95, y + .10, .36, vlajka=False, z=.01)
    else:
        SN[P, True].hide_render = False
        ot = k(t, (41.05, 0), (41.25, -44, "o"), (41.45, -44), (41.62, 0))
        q = poj(P, x, y, -90, bend=-6 * (1 - w(t, 40.9, 99, .3)), L=(.36, -.34, 1.02), R=(-.30, -.34, 1.18), Ld=(.1, -.9, .3), Rd=(-.1, -.9, .3), Lp=(-1, 0, 0), Rp=(1, 0, 0), pest=(44, 44), prekvapeni=1., hlava=(ot, -4))
        hraj(P, q)
        s = t - ra                                             # koště odletí za letadlem
        KOSTE.matrix_world = T(x - 1.2 - 20 * s, y + .3, 1.2 + 3. * s) @ R4(0, 300 * s, 500 * s)
        PR1.fuk(t, ra - .06, ra + .35, (x + 1.6, y, .6), (-1, 0, .25), 9, .8, .9, .030, 3., 1.0)
        PR2.fuk(t, ra, ra + .9, (x, y, 3.2), (0, 0, -1), .8, 1.2, 1.1, .018, 1.6, 1.0)
    ot = .10 * puls(t, 40.55, .08, .15, .35)
    kamera(k(t, (39.75, (x - 3.7, y - .55, 1.10)), (40.6, (x - 3.4, y - .50, 1.12), "l"), (41.7, (x - 2.7, y - .35, 1.42))), k(t, (39.75, (x, y + .05, 1.42)), (40.4, (x, y + .05, 1.55)), (40.75, (x, y + .05, 1.55)), (41.7, (x, y + .05, 1.50))), k(t, (39.75, 52), (40.55, 58), (41.7, 40)), ruka=.004 + ot, t=t * 15)
    svetla(1.5, 1.0, body=[((x - 1.5, y - 1.5, 3.6), 26, "#FFE6C8")])
    snih(t, .2, bez=bez_kabiny)


def premet(t):
    """Radostný přemet před zapadajícím sluncem; vrací polohu, stoupání a náklon."""
    u = float(k(t, (41.7, 0.), (43.75, 1., "l")))
    a = 360 * u ** .95
    R_ = 5.4
    return V((-22 - 9 * u - R_ * math.sin(rad(a)), 3.6 + 1.5 * u, 6.6 + R_ * (1 - math.cos(rad(a))))), a


def N11c(t):
    """Zvednou hlavy: nad hangárem krouží přemet proti slunci."""
    jev((J, K, A), ("L", "H"))
    p, a = premet(t)
    if t < 43.75:
        L.M = T(p) @ R4(-90) @ Rx(-a).to_4x4()
        L.uhly = (-90, -a, 0)
        L.poza(p, -90, a, 0, vyskovka=16, vrtule=t * 2100, plyn=1.)
    else:
        L.poza(p + V((-22 * (t - 43.75), 0, 0)), -90, 0, 0, vrtule=t * 2100)
    arny_v(t, Usmev=1., Mnau=.5, usi=10)
    H.poza(L.M @ V((.02, .80, .44)), -90, pitch=L.uhly[1], vicka=.1, mer=1.2)
    vs = float(k(t, (41.85, 0.), (42.7, 1.)))
    d = poj(K, KX + .1, Y0 + .32, -96, bend=40 * (1 - vs) - 6 * vs, L=smer((.10, -.13, .66), (.20, -.12, 1.0), vs), R=smer((-.10, -.13, .66), (-.215, -.05, .53), vs), Ld=smer((-.5, .5, .6), (-.4, -.2, .8), vs), Rd=(0, 0, -1), Lp=(0, .8, 0), pest=(10, 24), look=tuple(p))
    d["hip"] = (*d["hip"][:2], d["hip"][2] - .20 * (1 - vs))
    d.update(tvar(t, "K", .6, OboNahoru=.9, Udiv=.5))
    hraj(K, d)
    e = poj(J, KX + .75, Y0 - .55, -88, bend=34 * (1 - vs), L=(.30, -.06, .93 - .3 * (1 - vs)), R=smer((-.2, -.3, .8), (-.12, -.20, 1.72), vs), Rd=smer((0, 0, -1), (.75, -.2, .5), vs), Rp=smer((1, 0, 0), (0, .4, -.9), vs), pest=(24, 10), look=tuple(p))
    e["hip"] = (*e["hip"][:2], e["hip"][2] - .36 * (1 - vs))
    e.update(tvar(t, "J", .4, OboNahoru=.8, Udiv=.4))
    hraj(J, e)
    kamera((2.55, -.20, k(t, (41.7, 1.05), (43.6, 1.30))), (-8, .0, k(t, (41.7, 2.6), (43.6, 4.0))), 50, ruka=.006, t=t * 2)
    svetla(1.1, 1.8)
    snih(t, .3)


def N12a(t):
    """„On to umí!“ """
    jev((J, K, P))
    sk = abs(math.sin((t - 43.6) * 7.4)) * .13
    d = poj(K, KX, Y0, 8, 0, bend=-6, L=(.24, -.10, 1.16), R=(-.24, -.10, 1.16), Ld=(.25, -.1, 1), Rd=(-.25, -.1, 1), Lp=(0, -1, 0), Rp=(0, -1, 0), pest=(60, 60), hlava=(0, -8))
    for a in ("hip", "L", "R", "fL", "fR"):
        d[a] = (*d[a][:2], d[a][2] + sk, *d[a][3:])
    d.update(tvar(t, "K", 1., OboNahoru=1., Udiv=max(.25, usta(t, "K"))))
    hraj(K, d)
    ot = w(t, 44.0, 99, .25)
    b, n = prostor(JX, Y0, -8)
    e = poj(J, JX, Y0, -8, bend=2, L=(.30, -.06, .93), R=(-.10, -.20, 1.74), Rd=(.9, -.1, .25), Rp=(0, .5, -.8), Rpole=(-.9, -.2, -.3), pest=(24, 12), hlava=(-22 * ot, -4))
    e["R"] = b(-.02 - .12 * math.sin((t - 43.6) * 5), -.20, 1.74)      # otře si čelo
    e.update(tvar(t, "J", 1., OboNahoru=.7, Mrk=max(.6 * (1 - ot), mrk(t, 44.5))))
    hraj(J, e)
    hraj(P, poj(P, -1.35, 6.8, 80, prekvapeni=.5, hlava=(0, -10)))
    SN[P, True].hide_render = False
    kamera(k(t, (43.6, (-.04, -3.45, 1.16)), (44.95, (.02, -3.2, 1.20), "l")), (.10, 0, 1.32), 45, roll=k(t, (43.6, -4), (44.95, 2)), ruka=.006, t=t * 4)
    svetla(1.5, 1.4)
    snih(t, .3)


# ============================================================================ N12b–N13) „A umí taky přistát?“
def N12b(t):
    jev((M,), ("hrnek", "dalekohled"))
    x, y = VEZ.x + .10, VEZ.y + .12
    da = 1 - w(t, 45.62, 99, .22)                              # dalekohled od očí
    ot = w(t, 45.80, 99, .28)
    yaw = -60 + 150 * ot
    e = poj(M, x, y, yaw, VEZ.z, bend=3, L=smer((.24, -.26, 1.10), (.10, -.24, 1.585), da), R=smer((-.17, -.30, 1.13), (-.10, -.24, 1.585), da), Ld=smer((-.5, -.6, .35), (-.55, -.35, .75), da), Rd=smer((.6, -.6, .3), (.55, -.35, .75), da), Lp=(-.6, .6, 0), Rp=(.6, .6, 0), pest=(48, 48), hlava=(-8 * ot, -4), tilt=k(t, (46.35, 0), (46.6, 10)))
    e.update(tvar(t, "M", .8, OboNahoru=k(t, (45.6, .3), (46.8, .9)), Mrk=max(.95 * da, mrk(t, 46.2, 47.2))))
    hraj(M, e)
    na_kost(SKVRNA, M, "chest")
    SKVRNA.hide_render = False
    HRNEK.hide_render = True
    b, n = prostor(x, y, yaw, VEZ.z)
    c = (V(ruka(M, "L")) + V(ruka(M, "R"))) / 2
    drz(DALEK, c + V(n(0, .05, .02 * da)), n(0, 0, 1) if da > .5 else n(0, .25, 1), yaw)
    kamera((k(t, (44.95, VEZ.x + 2.35), (47.5, VEZ.x + 2.15)), VEZ.y + .34, 14.88), (VEZ.x - 1, VEZ.y + .22, 14.78), 44, ruka=.003, t=t * 2)
    svetla(1.5, 1.2, body=[((VEZ.x + 1.2, VEZ.y - .6, 16.1), 34, "#FFD9A0")])
    snih(t, .15, bez=bez_kabiny)


def N13(t):
    """Úsměvy ztuhnou. Z nebe spadne koště."""
    jev((J, K, P), ("koste",))
    zh = w(t, 47.95, 99, .35)                                  # úsměv zhasne
    po = float(k(t, (48.30, 0.), (48.62, 1.)))                 # podívají se na sebe
    pa = 49.02                                                 # koště dopadne
    le = puls(t, pa, .04, .10, .18)
    for q, x, yaw, sg in ((K, KX, 8, 1), (J, JX, -8, -1)):
        d = stuj(q, x, Y0, yaw, bend=2)
        c = "K" if q is K else "J"
        d["hip"] = (*d["hip"][:2], d["hip"][2] + .03 * le)
        d.update(tvar(t, c, 1 - zh, OboNahoru=k(t, (47.9, .9), (48.3, .1), (48.7, .7)), Udiv=.55 * zh * (1 - .4 * po) + .3 * le, Mrk=max(mrk(t, 48.95 if q is K else 49.62), .8 * le)), hlava=(sg * 48 * po * (1 - .8 * w(t, 49.75, 99, .2)), (-16 if q is K else 12) * po - 24 * w(t, 49.75, 99, .2)), pest=(14, 14))
        hraj(q, d)
    s = min(0, t - pa)
    od = max(0, t - pa)
    KOSTE.matrix_world = T(.10, 1.15, .05 + .5 * 9.8 * s * s + .22 * abs(math.sin(od * 9)) * math.exp(-5 * od)) @ R4(24, 78 + 12 * min(1, od * 5), -200 * s)
    KOSTE.hide_render = False
    hraj(P, chuze(P, max(0, t - 48.55) * 1.15, lambda d: (-1.95 + d, 1.95, 86), smutek=.7, hlava=(0, 14)))
    SN[P, True].hide_render = False
    kamera(k(t, (47.5, (.10, -3.55, 1.22)), (50.2, (.10, -3.15, 1.26), "l")), (.10, 0, 1.24), 45, ruka=.003, t=t * 2)
    svetla(1.5, 1.3)
    snih(t, .3)


def N14(t):
    hlavou(t - 60., t - 60.)


nastav = zabery([(0, 2.75, N1), (2.75, 5.85, N2), (5.85, 8.22, N3a), (8.22, 9.55, N3b), (9.55, 11., N3c), (11., 12.33, N4a), (12.33, 14.3, N4b), (14.3, 15.65, N5a), (15.65, 16.95, N5b), (16.95, 19.95, N6a), (19.95, 21.75, N6b), (21.75, 25.4, N7a), (25.4, 28.6, N7b), (28.6, 31.6, N8), (31.6, 34.9, N9),
                 (34.9, 36.85, N10a), (36.85, 38.85, N10b), (38.85, 39.75, N11a), (39.75, 41.7, N11b), (41.7, 43.6, N11c), (43.6, 44.95, N12a), (44.95, 47.5, N12b), (47.5, 50.2, N13), (50.2, 60., N14)])

if __name__ == "__main__" and "render" in sys.argv:
    renderuj(nastav, *map(int, sys.argv[sys.argv.index("render") + 1:][:2]))
