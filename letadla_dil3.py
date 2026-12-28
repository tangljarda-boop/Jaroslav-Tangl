"""
„Kočka v letadle“, díl 3 (YouTube Short 9:16, 60 s): jak letadlo přistane. Klapky podle holuba, winglety, obraceč tahu – ve vánici a modrém soumraku.

Spuštění:  blender -b --factory-startup -P letadla_dil3.py -- render 0 4
Proměnné:  POSTEL_OUT=složka  ST=1.5,20 (jen náhledy)  SCALE=56  SPP=3
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from letadla_rezie import *          # noqa: E402,F403

ZAC = [.30, 3.75, 7.35, 8.55, 9.50, 13.50, 15.35, 16.45, 20.45, 23.20, 25.95, 30.35, 33.35, 37.35, 41.20, 45.75, 48.75]
priprav_dil(3, ZAC)
KX, JX, Y0 = -.40, .62, -.2
VX, VY0 = 6., 19.55                                            # kde se u dráhy čeká na Arnyho


# ============================================================================ světlomety, minidráha, tabule, pírko
def paprsek(jm, r0, r1, d, sila):
    """Kužel světla viditelný ve vánici: slábne s délkou a k okrajům."""
    m = bpy.data.materials.new("lz_paprsek_" + jm)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    tc, sep, mr, lw, mu, em, tr, ad, ou = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
    l.new(tc.outputs["Object"], sep.inputs[0]), l.new(sep.outputs["Y"], mr.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = -d, 0, 0, sila
    lw.inputs[0].default_value = .35
    inv = n.new("ShaderNodeMath")
    inv.operation, mu.operation = "SUBTRACT", "MULTIPLY"
    inv.inputs[0].default_value = 1
    l.new(lw.outputs["Facing"], inv.inputs[1]), l.new(mr.outputs[0], mu.inputs[0]), l.new(inv.outputs[0], mu.inputs[1])
    l.new(mu.outputs[0], em.inputs["Strength"]), l.new(em.outputs[0], ad.inputs[0]), l.new(tr.outputs[0], ad.inputs[1]), l.new(ad.outputs[0], ou.inputs[0])
    em.inputs[0].default_value = srgb("#FFE9B8")
    m.cycles.emission_sampling = "NONE"
    g = Obj("Paprsek_" + jm).cyl((0, 0, 0), (0, -d, -d * .04), r0, r1, m, 18)
    o = g.done()
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def zarovka(jm, r, barva, em):
    m = mat("rk_" + jm, barva, .3, em=em)
    m.cycles.emission_sampling = "NONE"
    return Obj("Zar_" + jm).ball((0, 0, 0), (r, r, r), m, 2).done()


SV_L = [(zarovka(f"sl{i}", .075, "#FFF1CC", 14.), paprsek(f"l{i}", .06, 1.15, 9., .30), V((sg * .80, -.70, -.20))) for i, sg in enumerate((1, -1))]
SV_J = [(zarovka(f"sj{i}", .20, "#FFF6DC", 16.), paprsek(f"j{i}", .16, 3.4, 30., .22), V(p)) for i, p in enumerate(((2.15, -4.35, -.95), (-2.15, -4.35, -.95), (0, -8.75, -1.30)))]
POZ = [(zarovka("pc", .05, "#FF3B36", 9.), 1), (zarovka("pz", .05, "#2BFF8A", 9.), -1)]      # poziční světla: vlevo červené, vpravo zelené
REFL = lampa("Reflektor", "SPOT", (0, 0, 0), (1, 0, 0), 0, "#FFE2AE", spot_size=rad(46), spot_blend=.8, shadow_soft_size=.05)
SVETLA_ = [x for q in SV_L + SV_J for x in q[:2]] + [q[0] for q in POZ]
DOPLNKY += SVETLA_


def rozsvit(s, sila=1., kuzel=1., refl=0.):
    """Světla stroje (L nebo JET): žárovky, kužele a poziční světla; refl = skutečné světlo, které vrhá stíny."""
    M_ = s.M
    for z, p, o in (SV_J if s is JET else SV_L):
        X = M_ @ T(o)
        z.matrix_world, p.matrix_world = X @ Z4(max(.01, sila)), X @ Z4(max(.01, kuzel))
        z.hide_render, p.hide_render = sila < .02, kuzel < .02
    for z, sg in POZ:
        z.matrix_world = M_ @ T((sg * 12.25, 2.95, 1.62) if s is JET else (sg * 2.42, -.18, -.02)) @ Z4(1.7 if s is JET else 1.)
        z.hide_render = False
    REFL.data.energy, REFL.hide_render = refl, refl <= 0
    if refl > 0:
        a, b = M_ @ V((0, -1.7, -.1)), M_ @ V((0, -12, -1.6))
        REFL.location, REFL.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()


for m_ in list(L.d["klapka_L"].data.materials) and [barva_ for barva_ in [mat("rk_klapky", "#FFB92E", .45, em=.35)]]:      # klapky mají stejnou barvu jako jejich páka
    m_.cycles.emission_sampling = "NONE"
    for s_ in (L, RC):
        for n_ in ("klapka_L", "klapka_P"):
            for i_, q_ in enumerate(s_.d[n_].data.materials):
                if q_ and "krem" in q_.name:
                    s_.d[n_].data.materials[i_] = m_

MX0, MX1, MY = -16.6, -12.0, 6.2                               # Kubmodovo minilētiště končí u sněhuláka


def minidraha():
    g = Obj("Mini")
    g.box(((MX0 + MX1) / 2, MY, .02), (MX1 - MX0 + .5, 1.24, .07), SNIH).box(((MX0 + MX1) / 2, MY, .058), (MX1 - MX0, .66, .02), ASF)
    for i in range(12):
        x = MX0 + .25 + i * .385
        g.box((x, MY, .070), (.20, .035, .006), CARA)
    for sg in (-1, 1):
        for i in range(12):
            x = MX0 + .1 + i * .40
            g.cyl((x, MY + sg * .40, .05), (x, MY + sg * .40, .12), .014, .012, VZL, 5).ball((x, MY + sg * .40, .135), (.026, .026, .030), SVB if 0 < i < 10 else SVJ, 1)
        hrudka(g, MX0 - .3, MY + sg * .5, .22, .14), hrudka(g, MX0 + 2.2, MY + sg * .72, .24, .13), hrudka(g, MX1 - .5, MY + sg * .74, .20, .12)
    for j in range(5):
        g.ball((MX1 + .02, MY - .28 + .14 * j, .085), (.022, .022, .026), SVC, 1).ball((MX0 - .04, MY - .28 + .14 * j, .085), (.022, .022, .026), SVZ, 1)
    x, y = MX0 + 1.25, MY - .86                                # cedule stojí nízko před dráhou, ať nikoho nezakrývá
    g.box((x - .36, y + .03, .12), (.05, .04, .30), KME).box((x + .36, y + .03, .12), (.05, .04, .30), KME).box((x, y, .27), (1.06, .04, .34), VDR, ry=-3)
    hot("mini", g)
    pis("mini", "KUBMODOVO", .125, (x, y - .025, .335), VBI, (90, 3, 0), .004), pis("mini", "LETIŠTĚ", .125, (x, y - .025, .205), VBI, (90, 3, 0), .004)


def tabule():
    """Značky za dráhou: kdo nedosedne v první třetině, musí to zkusit znovu."""
    for i, (txt, m) in enumerate((("1. TŘETINA", VZL), ("2. TŘETINA", VOR), ("KONEC", VCE))):
        x = (-17., -3., 11.)[i]
        g = Obj(f"Tabule{i}").box((x, 47.9, 6.1), (6.4, .14, 2.1), VBI).box((x, 47.82, 6.1), (6.15, .06, 1.85), m)
        for sg in (-1, 1):
            g.cyl((x + sg * 2.2, 47.95, -.1), (x + sg * 2.2, 47.95, 5.2), .10, .10, VZL, 6)
        g.box((x, 47.9, 7.2), (6.45, .26, .14), SNIH)
        hot("tabule", g), pis("tabule", txt, .98 if i < 2 else 1.35, (x, 47.76, 6.08), VBI if i else TMA_, (90, 0, 0), .01)


minidraha(), tabule()
SNEHULAK = SVET["snehulak"][0]

g_ = Obj("Pirko")
for sg_ in (-1, 1):                                            # holubí pero: brk a dva praporce
    P_ = [(0, 0, 0), (sg_ * .020, 0, .05), (sg_ * .026, 0, .12), (sg_ * .020, 0, .18), (0, 0, .215)]
    g_.poly(P_, mat("rk_pero", "#8E9BB5", .8)).poly([V(q) + V((0, .002, 0)) for q in P_[::-1]], mat("rk_pero", "#8E9BB5", .8))
g_.cyl((0, .001, -.05), (0, .001, .20), .004, .002, mat("rk_brk", "#EDE6DA", .6), 5)
PIRKO = vec("pirko", g_, 0, .002)

SVETLO3 = lambda k_=1.35, l_=1.6, **kw: svetla(k_, l_, **kw)


def jev(kdo=(), co=(), hejno=0, auto_=False, mini=False, tab=False):
    scena(kdo, co, hejno, auto_)
    REFL.hide_render = True
    for n, on in (("mini", mini), ("tabule", tab)):
        for o in SVET[n]:
            o.hide_render = not on
    SNEHULAK.matrix_world = Matrix.Identity(4)


def spust(X, w_):
    """Kamera připevněná k rovnoběžnému prostoru stroje (jen poloha a směr letu)."""
    return X @ V(w_)


def kam_u(X, pos, cil, fov, roll=0., ruka_=0., t=0.):
    kamera(X @ V(pos), X @ V(cil), fov, roll=roll, ruka=ruka_, t=t)


def prostor_letu(M_, yaw, stoup=0.):
    return T(M_.translation) @ R4(yaw, -stoup)


# ============================================================================ O1 a O20) Pepa zametá dráhu a za ním roste světlo; konec dílu navazuje na začátek
ZPET = [(-6.0, (4, 34, 4.6)), (-5.2, (-16, 34, 7.6)), (-4.4, (-35, 34.5, 10.6)), (-3.6, (-53, 37, 13.4)), (-3.0, (-66, 41.5, 15.0)), (-2.4, (-78, 45.5, 15.4)), (-1.8, (-87, 45, 14.2)), (-1.2, (-85, 38.5, 11.8)), (-.6, (-70, 35, 9.7)), (0., (-54, 34, 8.2))]


def let_nazpet(u):
    """Holub odletí na západ, otočí to a vrací se – přesně na místo, kde díl začíná."""
    i = max(0, min(len(ZPET) - 2, next((j for j in range(len(ZPET) - 1) if u < ZPET[j + 1][0]), 99)))
    f = (u - ZPET[i][0]) / (ZPET[i + 1][0] - ZPET[i][0])
    return krivka([q[1] for q in ZPET], i + f)


def na_drahu(u):
    """Přílet: kymácející se světlo z vánice, v čase 3,30 je Pepovi nad hlavou."""
    kl = max(0., 1 - u / 3.3)
    return V((-54 + 16.36 * u, 34 + 1.5 * math.sin(u * 2.7) * kl, 2.55 + 5.65 * kl ** 1.25 + .4 * math.sin(u * 4.) * kl * min(1, u)))


def draha(u, t):
    jev((P, A), ("L", "H", "koste"), hejno=9 if u < -2.6 else 0)
    if u < 0:
        p, yaw, st, na = po_draze(let_nazpet, u - .001)
        L.poza(p, yaw, st * .6, na * .6 + 360 * float(k(u, (-5.05, 0.), (-3.95, 1.))), vrtule=u * 2100, plyn=1.)      # výkrut z radosti
    else:
        kl = max(0., 1 - u / 3.3)
        L.poza(na_drahu(u), 90, -2 + 3 * math.sin(u * 4), 13 * math.sin(u * 2.7 + 1) * kl, vrtule=u * 2100, plyn=.9)
    if u < -.5:                                                # v závěru sedí za kniplem holub a Arny za ním běží po dráze
        s_ = u + 5.6
        x_ = 4.6 - 7.5 * s_ - .55 * s_ * s_
        A.poza(kde=(x_, 34.75 + .25 * math.sin(s_ * 1.3), .10 * abs(math.sin(u * 15))), yaw=-90, pitch=5 * math.sin(u * 15), akce=("Walk", 1 + (u * 76) % 24), usi=24, Udiv=1., Mnau=.7 * (.5 + .5 * math.sin(u * 7)), hl=(0, -22, 0), mavni=(26, u * 22))
        PR2.fuk(u, -5.6, -.9, (x_ + .3, 34.75, .04), (1, 0, .8), 2.4, .8, .5, .030, 5., 1.5)
    else:
        arny_v(u, Udiv=1., Mnau=.8 * w(u, 2.5, 99), Zornice=1., usi=20 + 12 * math.sin(u * 40))
    na_stroji3((0, .10, .40) if u < -.5 else (.02, .80, .44), 0, vicka=0, bryle=u < -.5)
    for i in range(9 if u < -2.6 else 0):                      # holubí letka doprovází svého pilota
        r_ = (i // 2 + 1) * 1.7
        HJ.let(i, L.M.translation + V((3.2 + r_ * 1.1, (1 if i % 2 else -1) * r_ * .95, .3 * math.sin(u * 3 + i))), L.uhly[0], 2, 0, u * 6.2 + i * .37, mer=1.25)
    rozsvit(L, 1.25 + 1.1 * max(0, -L.M.translation.x - 12) / 42, 1., refl=2600 * min(1, max(0, u + 1.2)) if -1.2 < u < 3.6 else 0)
    # --- Pepa má sluchátka a zametá; na „kočka“ mu dojde, že má před sebou podezřele dlouhý stín
    x, y = .35, 33.55
    kk = w(u, 2.68, 99, .10)                                   # vyvalí oči
    ot = w(u, 2.78, 99, .14)                                   # ohlédne se
    sk = float(k(u, (3.02, 0.), (3.26, 1., "i")))              # a letí k zemi
    me = math.sin(u * 8.5) * (1 - kk)
    b, n = prostor(x, y, 90)
    a, c = V(b(.06 + .10 * me, -.42, .86)), V(b(-.10 - .04 * me, -.16, 1.18))
    o_ = (c - a).normalized()
    q = poj(P, x, y, 90, bend=13 * (1 - kk) + 58 * sk, twist=8 * me, radost=1 - kk, prekvapeni=kk, zavrene_oci=.85 * (1 - kk), hlava=(10 * me + 78 * ot * (1 - sk), 8 * (1 - ot)), tilt=8 * math.sin(u * 4.2) * (1 - kk))
    q.update(L=smer(tuple(a), b(.42, -.62, .42), sk), R=smer(tuple(c), b(-.42, -.62, .42), sk), Ld=smer(n(-.7, -.5, -.1), n(.3, -.9, -.2), sk), Rd=smer(n(.6, -.6, -.2), n(-.3, -.9, -.2), sk), Lp=tuple(-o_.cross(V(n(1, 0, 0)))), pest=(62 * (1 - sk), 62 * (1 - sk)))
    q["hip"] = (q["hip"][0] + .25 * sk, q["hip"][1] - .30 * sk, q["hip"][2] - .60 * sk)
    hraj(P, q)
    if sk < .05:
        mezi_rukama(KOSTE, a, c, .80)
    else:
        KOSTE.matrix_world = T(x + .25 - .5 * sk, y + .62, .95 - .85 * sk) @ R4(20, 80 * sk, 60 * sk)
    if u < -4.2:                                               # vítr od letadla mu zametené místo zase zasněží
        PR1.fuk(u, -6.2, -5.1, (5.2, 34.2, .8), (-1, -.05, -.02), 13, .30, 1.0, .030, 1.2, 1.0)
    if u > 2.9:
        PR1.fuk(u, 3.12, 3.7, (-1.6, 34, 1.4), (1, 0, -.15), 15, .9, .8, .030, 2., 1.2)
    ot_ = .07 * puls(u, 3.25, .12, .1, .25)
    kamera((k(u, (-6, 6.1), (0, 5.55), (3.0, 5.15), (3.6, 5.3)), 34.35, k(u, (-6, 1.35), (0, 1.12), (3., 1.0), (3.6, .85))), (-30, 34.0, k(u, (-6, 4.6), (0, 3.4), (2.8, 3.2), (3.35, 6.5), (3.6, 9.5))), k(u, (-6, 46), (2.6, 46), (3.3, 58)), roll=k(u, (3.1, 0), (3.4, -6)), ruka=.004 + ot_, t=u * 9)
    SVETLO3(1.25, 1.5)
    snih(u, .95, vitr=(2.2, .3))


def O1(t):
    draha(t, t)


# ============================================================================ O2) pokus s modelem: pomalu spadne, rychle nezabrzdí
def rc_let(x, z, st, na=0., mer=.20, **kw):
    RC.poza((x, MY, z), 90, st, na, mer=mer, **kw)


def O2a(t):
    """„Když zpomalí, spadne.“"""
    jev((J, K), ("RC", "rc_vys"), mini=True)
    pa = 4.60                                                  # vzdá to
    s = max(0, t - pa)
    zz = 1.34 - 4.9 * s * s
    dn = .115                                                  # leží na dráze
    u = t - 3.6
    x = -16.85 + 1.75 * u + min(s, .43) * -.35
    if zz > dn:
        rc_let(-16.95 + 1.50 * min(u, 1.0) + .10 * min(s, .50), zz + .03 * math.sin(t * 7) * (s == 0), k(t, (3.6, 6), (4.45, 24), (pa, 26), (pa + .48, -62)), 8 * math.sin(t * 9), vrtule=60 * max(0, 4.5 - t) ** 2 * 9, rychle=False)
    else:
        rc_let(-15.40, .30, -66 + 6 * math.exp(-6 * (s - .50)) * math.sin((s - .50) * 40), 8, vrtule=20, rychle=False)
    kx, jx, y = -15.85, -14.75, 7.75
    po = w(t, pa + .10, 99, .2)
    p = RC.M.translation
    d = {**poj(K, kx, y, 6, bend=6 * po), **drzi_vys(K, kx, y, 6), "look": tuple(p), **tvar(t, "K", .5 - .9 * po, Udiv=.7 * po, OboNahoru=.7)}
    hraj(K, d)
    e = poj(J, jx, y, -14, bend=2, L=(.30, -.06, .93), R=(-.26, -.32, 1.15), Rd=(.1, -.85, .35), Rp=(.3, .2, 1), pest=(24, 12))
    e.update(look=tuple(p), **tvar(t, "J", .15, Soustredeni=.5))
    hraj(J, e)
    PR2.fuk(t, pa + .49, pa + .56, (-15.37, MY, .12), (.1, .3, 1), 2.0, 1.2, .7, .020, 7., 1.)
    kamera((k(t, (3.6, -15.45), (5.3, -15.25)), 2.40, .78), (k(t, (3.6, -15.45), (5.3, -15.27)), MY, k(t, (3.6, .98), (4.6, .94), (5.3, .84))), k(t, (3.6, 47), (5.3, 43)), ruka=.004, t=t * 3)
    SVETLO3(1.45, 1.4)
    snih(t, .55)


def O2b(t):
    """„Když nezpomalí, nezabrzdí.“ Konečná: sněhulák."""
    jev((J, K), ("RC", "rc_vys"), mini=True)
    na_ = 6.62                                                 # náraz
    xs = -11.72                                                # břicho sněhuláka
    s = t - na_
    if s < 0:
        x = xs - .18 + 3.6 * s
        dos = 5.90                                             # dosedne
        z = .19 + (.55 * float(k(t, (5.3, 1.), (dos, 0., "l"))) if t < dos else .16 * abs(math.sin((t - dos) * 9.5)) * math.exp(-3.2 * (t - dos)))
        rc_let(x, z, k(t, (5.3, -6), (dos, 3)), 4 * math.sin(t * 22), vrtule=t * 2100, rychle=True, kola=t * 1800)
        SNEHULAK.matrix_world = Matrix.Identity(4)
    else:
        kyv = 11 * math.exp(-3.4 * s) * math.sin(s * 13 + .35)
        C_ = V((-11.2, 6.2, 0))
        X = T(C_) @ R4(0, 0, kyv) @ T(-C_)
        SNEHULAK.matrix_world = X
        rc_let(xs + .06, .74, 12, 10, vrtule=30, rychle=False)
        for n_ in RC.d:
            RC.d[n_].matrix_world = X @ RC.d[n_].matrix_world
        PR2.fuk(t, na_, na_ + .08, (xs - .05, MY, .74), (-.8, .2, .7), 2.6, 1.0, .7, .020, 7., 1.2)
    if t < na_:
        PR1.fuk(t, 5.92, na_, (RC.M.translation.x - .1, MY, .08), (-1, .1, .30), 2.0, .45, .4, .010, 5., 2.)
    p = RC.M.translation
    kx, jx, y = -13.20, -12.36, 7.75
    au = w(t, na_ + .04, 99, .10)
    d = {**poj(K, kx, y, 6, bend=8 * au), **drzi_vys(K, kx, y, 6, l=(0, .6)), "look": tuple(p), **tvar(t, "K", .2 - .8 * au, Udiv=.9 * au, OboNahoru=.8, Mrk=.95 * puls(t, na_ + .02, .04, .10, .12))}
    hraj(K, d)
    e = poj(J, jx, y, -14, bend=2 + 5 * au, L=(.30, -.06, .93), R=smer((-.26, -.32, 1.15), (-.10, -.20, 1.72), au), Rd=smer((.1, -.85, .35), (.9, -.1, .3), au), Rp=smer((.3, .2, 1), (0, .5, -.8), au), pest=(24, 10))
    e.update(look=tuple(p), **tvar(t, "J", .1, Soustredeni=.4 * (1 - au), Mrk=.6 * au))
    hraj(J, e)
    xk = float(k(t, (5.3, -15.7), (na_, -12.12, "l"), (7.25, -12.02)))        # kamera jede s modelem
    kamera((xk, 1.55, .80), (xk + .06, MY, .94), k(t, (5.3, 47), (na_, 46), (7.25, 43)), ruka=.004 + .05 * puls(t, na_, .03, .05, .2), t=t * 12)
    SVETLO3(1.45, 1.4)
    snih(t, .55)


# ============================================================================ O3) „Tak co teď?!“ „Koukej na holuba!“
def O3(t):
    jev((J, K, P, A), ("L", "H", "lopata"))
    x = 13 - 26 * (t - 7.62)
    L.poza((x, 33, 5.6 + .8 * math.sin(t * 5)), -90, 3, 12 * math.sin(t * 5), vrtule=t * 2100)
    arny_v(t, Udiv=1., Zornice=1., Mnau=.6)
    rozsvit(L, 1.2, 1.)
    uk = w(t, 8.42, 99, .16)
    z = float(k(t, (8.25, 0.), (9.42, 1., "l")))                # holub proplachtí mezi nimi do dálky
    H.poza((-1.6 + 2.0 * z, -2.2 + 5.4 * z, 1.95 + .55 * z), 190, pitch=-6, roll=-14 + 10 * math.sin(t * 5), let=1, mav=let_mav(t * 5.2, .8), nohy=(80, 80), vicka=.5, hlava=(0, 0, 0))
    v = w(t, 7.42, 8.42, .14, .2)                              # ruce na hlavu
    d = poj(K, KX, Y0, 10, bend=-3, L=smer((.215, -.05, .53), (.15, -.12, 1.16), v), R=smer((-.215, -.05, .53), (-.15, -.12, 1.16), v), Ld=smer((0, 0, -1), (-.6, .1, .7), v), Rd=smer((0, 0, -1), (.6, .1, .7), v), Lp=smer((-1, 0, 0), (-.2, .9, -.2), v), Rp=smer((1, 0, 0), (.2, .9, -.2), v), pest=(10, 10))
    lo = w(t, 8.70, 99, .2)
    p = H.M.translation
    d.update(hlava=(k(t, (7.25, 42), (8.2, 42), (8.6, 30)), k(t, (7.25, -20), (8.6, -14))), **tvar(t, "K", 0., OboNahoru=1., Udiv=max(.35, usta(t, "K"))))
    if lo > .5:
        d.pop("hlava"), d.update(look=tuple(p))
    hraj(K, d)
    b, n = prostor(JX, Y0, -10)
    e = poj(J, JX, Y0, -10, bend=2, R=(-.30, -.06, .93), L=smer((.30, -.06, .93), (.10, -.44, 1.62), uk), Ld=smer((0, 0, -1), (-.35, -.8, .35), uk), Lp=smer((-1, 0, 0), (0, 0, -1), uk), pest=(24 + 10 * uk, 24), prst=("L", uk))
    e.update(tvar(t, "J", .2 + .5 * uk, OboNahoru=.8, Udiv=.25 * uk))
    if uk > .5:
        e["look"] = tuple(p)
    else:
        e["hlava"] = (k(t, (7.25, -26), (7.9, -26), (8.2, 10)), k(t, (7.25, 6), (7.9, 2), (8.2, -16)))
    hraj(J, e)
    pd, _ = pepa_lopata(t, 1.5, 5.6, 170, tempo=1.4)
    hraj(P, pd)
    kamera(k(t, (7.25, (.06, -4.15, 1.18)), (9.42, (.10, -3.80, 1.24), "l")), (.11, 0, 1.30), 45, ruka=.005, t=t * 4)
    SVETLO3(1.45, 1.5)
    snih(t, .75)


# ============================================================================ O4) holub přistává: větší křídlo unese i pomalu
PXY = (6., 3.)


def O4(t):
    """Zpomaleně: přistávací plocha je Pepova čepice, světla dráhy jsou jeho hůlky."""
    jev((P,), ("H", "hulka0", "hulka1"))
    x, y = PXY
    q = poj(P, x, y, -90, bend=-2, L=(.44, -.08, 1.72), R=(-.44, -.08, 1.72), Ld=(.20, -.05, 1), Rd=(-.20, -.05, 1), Lp=(0, -1, 0), Rp=(0, -1, 0), Lpole=(1, .1, -.6), Rpole=(-1, .1, -.6), pest=(62, 62), prekvapeni=w(t, 11.6, 99, .3), hlava=(0, -2 - 4 * w(t, 11., 99, .5)))
    hraj(P, q)
    dej_hulky()
    vrch = V((x + .03, y, max(1.885, 0)))
    s = min(1, max(0, (t - 9.42) / 3.43))
    zb = (1 - s) ** 1.7                                        # brzdí, čím blíž, tím pomaleji
    ro = w(t, 10.22, 12.95, .45, .22)                          # roztáhne peří
    pi_ = k(t, (9.42, 2), (10.2, 4), (11.3, -46), (12.5, -52), (12.95, -8), (13.2, 0))
    kde = vrch + V((-6.4 * zb, .35 * math.sin(3 * zb), 1.35 * zb + .16 * math.sin(math.pi * min(1, s * 1.05)) ** 2))
    dosed = t > 12.86
    mava = 26 * math.sin((t - 9.42) * 5.4) * (1 - .55 * ro)
    H.poza(kde, 90, pitch=pi_, roll=5 * math.sin(t * 1.7) * (1 - s), let=0 if t > 13.12 else 1, mav=((12 + 16 * ro + mava, 6 + 10 * ro + .8 * mava) if not dosed else (26 + 160 * (t - 12.86), 10)), ocas=ro, nohy=(70 * (1 - ro) - 26 * ro * (not dosed), 70 * (1 - ro) - 20 * ro * (not dosed)), hlava=(0, -pi_ * .75, 0), vicka=k(t, (9.4, .2), (10.2, .2), (12.9, .3), (13.1, .6)), mer=1.25)
    kamera((x + k(t, (9.42, 2.30), (13.4, 2.0)), y + .10, k(t, (9.42, 2.16), (13.4, 2.22))), (x - 3, y, k(t, (9.42, 2.44), (12.9, 2.24))), k(t, (9.42, 40), (12.6, 45), (13.4, 40)), ruka=.002, t=t)
    un = w(t, 11.55, 12.9, .5, .2)
    for o, sg in zip(SIPH, (1, -1)):
        dej_sipku(o, kde + V((-.05, sg * .33, -.06 + .05 * math.sin(t * 6))), (0, 0, 1), .19 * un, .17 * un)
    SVETLO3(1.55, 1.8)
    snih(9.42 + (t - 9.42) * .35, .95, vel=1.2, blizko=1.0)    # vločky visí ve vzduchu


# ============================================================================ O5) „Ale letadlo nemá peří!“ „Má klapky!“
def O5(t):
    jev((J, K, P), ("RC", "pirko"), hejno=1)
    kl = float(k(t, (15.56, 0.), (15.68, .55, "o"), (15.82, .55), (15.94, 1., "o")))
    cx, cy, cz = .19, -.86, 1.37
    RC.poza((cx, cy, cz + .010 * math.sin(t * 5)), 180 + 8 * math.sin(t * .9), 3 - 4 * kl, 3, klapky=kl, vrtule=20, rychle=False)
    kx, jx = -.36, .48
    uk = w(t, 13.55, 15.0, .22, .2)
    b, n = prostor(kx, -.52, 14)
    vx = w(t, 14.36, 14.70, .20, .20)                          # vyskočí a zapíchne pírko do křídla
    hu = max(0, min(1, (t - 14.40) / .44))
    hop = .25 * 4 * hu * (1 - hu)
    d = poj(K, kx, -.52, 14, bend=3, Ld=smer((0, 0, -1), (-.1, -.55, .8), uk), Lp=smer((-1, 0, 0), (-.8, .2, -.3), uk), Lpole=(.8, .2, -.6), pest=(14 + 44 * uk, 14))
    d.update(look=(cx - .1, cy + .1, cz + .02), **tvar(t, "K", k(t, (13.4, .1), (15.5, -.1), (15.9, .7)), OboNahoru=.9, Udiv=max(.10, usta(t, "K"))))
    for a in ("hip", "R", "fL", "fR"):
        d[a] = (*d[a][:2], d[a][2] + hop, *d[a][3:])
    d["L"] = V(smer(b(.215, -.05, .53), smer(b(.17, -.30, .92), (-.10, -.78, 1.25), vx), uk)) + V((0, 0, hop * (1 - vx)))
    d["L"] = tuple(d["L"])
    hraj(K, d)
    if t < 14.62:
        drz(PIRKO, V(ruka(K, "L")) + V((.0, 0, .01)), n(.0, -.1, 1), 14, mer=1.5)
    else:                                                      # trčí z křídla
        PIRKO.matrix_world = RC.M @ T(1.72, .05, -.05) @ R4(0, -12, 10 + 6 * math.sin(t * 9) * math.exp(-3 * (t - 14.62))) @ Z4(1.5 / .165)
    PIRKO.hide_render = False
    b, n = prostor(jx, -.10, -18)
    e = poj(J, jx, -.10, -18, bend=16, pest=(18, 14))
    cv = w(t, 15.40, 16.0, .12, .2)
    e.update(R=(cx + .10, cy + .20, cz - .125), Rd=(-.55, -.80, .12), Rp=(0, 0, 1), Rpole=n(-.6, .2, -.9), L=smer(b(.30, -.06, .93), (cx + .24, cy - .02, cz + .10), cv), Ld=smer((0, 0, -1), (-.62, -.60, -.10), cv), prst=("L", cv))
    po = w(t, 14.95, 15.35, .1, .15)                           # nehybný pohled do kamery
    e.update(look=(cx - .15, cy + .1, cz + .10) if po < .5 else (0, -4, 1.6), **tvar(t, "J", k(t, (13.4, .3), (14.9, 0), (15.4, .7)), OboNahoru=k(t, (14.9, .3), (15.1, -.2), (15.5, .7)), Mrk=max(.35 * po, mrk(t, 15.16))))
    hraj(J, e)
    hraj(P, poj(P, -.10, 6.3, 0, L=(.30, -.10, .98), R=(-.30, -.10, .98), hlava=(0, 6), radost=0, vztek=.4))
    HJ.stoj(0, V((-.10, 6.3, 1.885)), 0, 0, 30 * math.sin(t * 2), mer=1.25)      # holub mu pořád sedí na hlavě
    kamera(k(t, (13.4, (.18, -3.70, 1.66)), (16.35, (.10, -3.35, 1.60), "l")), k(t, (13.4, (.08, -.6, 1.26)), (16.35, (.09, -.6, 1.28))), k(t, (13.4, 44), (16.35, 43)), ruka=.004, t=t * 3)
    SVETLO3(1.5, 1.4)
    snih(t, .55)


# ============================================================================ O6) „Arny, klapky!“ Která páka?
def O6a(t):
    """Arny sáhne po špatné páce; holub zavrtí hlavou a zobákem ťukne na tu žlutou."""
    jev((A,), ("L", "H"))
    u = t - 16.35
    kl = float(k(t, (18.50, 0.), (18.78, 1., "o")))
    zt = float(k(t, (17.52, .55), (17.66, .95, "o"), (17.95, .95), (18.10, .55)))
    cuk = puls(t, 17.60, .06, .25, .25)                        # přidal plyn: letadlo sebou škubne
    L.poza((-190 + 24 * u, 34, 30 + .4 * math.sin(t * 2)), 90, 2 * math.sin(t * 1.7) + 9 * cuk, 4 * math.sin(t * 1.3), vrtule=t * 2100, klapky=kl, plyn=zt)
    for jm, sg in (("plyn", 1), ("paka_klapek", -1)):           # obě páky větší a blíž ke středu, ať jsou v kabině vidět
        X = L.M @ T(sg * .125, -.09, .19) @ Z4(1.7) @ T(-sg * .235, .08, -.06) @ L.M.inverted()
        L.d[jm].matrix_world = X @ L.d[jm].matrix_world
    y, p, n = L.uhly
    pak = lambda jm, x: L.M.inverted() @ (L.d[jm].matrix_world @ L.klid[jm].inverted() @ V((x, -.08, .30)))
    cer, zlu = pak("plyn", .235), pak("paka_klapek", -.235)
    C = (T(L.M @ V((0, .20, .37))) @ R4(y, p, n)).inverted()
    g = C @ (L.d["knipl"].matrix_world @ L.klid["knipl"].inverted() @ V((0, -.055, .405)))
    kn = lambda sg: (g.x + sg * .035, g.y + .02, g.z)
    cr, zl = C @ (L.M @ cer), C @ (L.M @ zlu)
    na = w(t, 17.22, 18.00, .16, .12)                          # tlapka na červenou…
    nz = w(t, 18.24, 99, .18)                                  # a teď na žlutou
    tl = {"P.L": smer(kn(1), (cr.x - .01, cr.y + .01, cr.z + .02), na), "P.R": smer(kn(-1), (zl.x + .01, zl.y + .01, zl.z + .02), nz)}
    arny_v(t, tlapky=tl, hl=(k(t, (16.35, 0), (16.72, 0), (16.84, -30, "o"), (16.98, -30), (17.12, 32, "o"), (17.90, 30), (18.06, -28, "o"), (18.8, -26)), k(t, (16.72, 4), (16.9, 20), (18.8, 20)), 8 * w(t, 16.8, 17.2)), Udiv=k(t, (16.4, .2), (16.6, .9), (17.4, .5), (17.62, 1.), (18.2, .2)), Mnau=.8 * cuk, usi=10 + 26 * puls(t, 16.55, .08, .3, .2) - 30 * cuk, Zornice=.8, Usmev=.8 * w(t, 18.72, 99))
    ne = w(t, 17.36, 17.98, .06, .06)                          # „tuhle ne“
    kf = puls(t, 18.02, .06, .02, .06) + puls(t, 18.20, .06, .02, .08)      # ťuk, ťuk
    na_stroji3((-.250, .12, .435), 0, hlava=(k(t, (16.35, 0), (16.9, 0), (17.1, 40), (17.34, 46), (17.98, 30), (18.02, 0), (18.5, 0), (18.62, 34)) + 26 * ne * math.sin((t - 17.36) * 30), 8 + 40 * kf, 0), naklon_=-34 * kf, predkrk=2.6 * kf, vicka=k(t, (17.2, .5), (17.4, .15), (18.4, .3), (18.7, .7)))
    kam_v3(L.M, k(t, (16.35, (.10, -1.55, 1.62)), (18.9, (-.06, -1.36, 1.60))), (-.01, .0, k(t, (16.35, .50), (18.9, .46))), k(t, (16.35, 42), (18.9, 40)), t)
    SVETLO3(1.4, 1.4, strana=-1, body=[(L.M @ V((0, -.16, .60)), 2.4, "#FFE3BC")])
    snih(t, .7, rych=(24, 0, 0), blizko=1.9)


def na_stroji3(o, rel=0., naklon_=0., **kw):
    """Holub stojí na letadle (viz díl 2): drží se ho i při náklonu; naklon_ = předkloní se."""
    R = L.M.to_3x3().normalized() @ Rz(rel) @ Matrix.Rotation(rad(-naklon_), 3, "X")
    H.poza(L.M @ V(o), math.degrees(math.atan2(-R[0][1], R[1][1])), math.degrees(math.asin(max(-1, min(1, R[2][1])))), math.degrees(math.atan2(-R[2][0], R[2][2])), **{**dict(mer=1.2), **kw})


def kam_v3(X, pos, cil, fov, t=0., ruka_=.006, svet=.0, roll=0.):
    """Kamera přišroubovaná ke stroji."""
    p, c = X @ V(pos), X @ V(cil)
    c = c + V((math.sin(t * 5.1), math.sin(t * 3.9 + 1), math.sin(t * 6.3 + 2))) * ruka_
    f = (c - p).normalized()
    n, z = X.to_3x3() @ V((0, 0, 1)), V((0, 0, 1))
    n = (n * (1 - svet) + z * svet)
    n = Matrix.Rotation(rad(roll), 3, f) @ (n - f * n.dot(f)).normalized()
    kam.location, kam.rotation_euler, kam.data.angle_y = p, Matrix((f.cross(n), n, -f)).transposed().to_euler(), rad(fov)


def O6b(t):
    """Klapky vyjedou, křídlo se zvětší a letadlo zpomalí, aniž by spadlo."""
    jev((A,), ("L", "H"))
    u = t - 18.9
    kl = float(k(t, (18.98, .15), (19.34, 1., "o")))
    L.poza((-130 + 22 * u - 2.2 * u * u, 34, 15 - 1.6 * u), 90, k(t, (18.9, -2), (19.5, 5)), 3 * math.sin(t * 2), klapky=kl, vrtule=t * 2100, plyn=.6)
    arny_v(t, Usmev=.8, usi=16)
    na_stroji3((.02, .80, .44), 0, ocas=kl, vicka=.4)
    rozsvit(L, 1., .8)
    kam_u(prostor_letu(L.M, 90), k(t, (18.9, (1.55, 4.9, 1.30)), (20.3, (1.05, 5.3, .95))), (.0, .0, k(t, (18.9, -.05), (20.3, -.25))), k(t, (18.9, 52), (20.3, 54)), ruka_=.008, t=t * 4)
    si = w(t, 19.18, 99, .3)
    for o, sg in zip(SIPH, (1, -1)):
        dej_sipku(o, L.M @ V((sg * 1.02, .22, -1.02 + .06 * math.sin(t * 7))), (0, 0, 1), .70 * si, .70 * si)
    SVETLO3(1.3, 1.6)
    snih(t, .8, rych=(20, 0, 0), blizko=2.6)


# ============================================================================ O7) „Moc daleko! Zkus to znovu!“
def O7(t):
    """Letadlo se vznáší metr nad dráhou a tabule ubíhají: první třetina, druhá třetina, konec."""
    jev((A,), ("L", "H"), tab=True)
    u = t - 20.3
    x = -25.2 + 20 * u
    go = float(k(t, (22.12, 0.), (23.0, 1., "i")))
    st = k(t, (20.3, 5), (22.05, 7), (22.45, 24), (23.0, 26))
    L.poza((x, 34, 1.62 + .10 * math.sin(t * 5) + 4.6 * go), 90, st, 3 * math.sin(t * 4), klapky=1., vrtule=t * 2100, plyn=.4 + .6 * w(t, 22.05, 99, .1), kola=0)
    arny_v(t, hl=(0, 14 - 20 * go, 0), Udiv=.4 + .6 * w(t, 21.4, 99), Zornice=.9, Mnau=.7 * w(t, 22.0, 99), usi=16)
    na_stroji3((.02, .80, .44), 0, hlava=(k(t, (20.4, 0), (20.7, 60), (21.0, 0), (21.35, 60), (21.7, 0), (22.0, 70)), 0, 0), ocas=.8, vicka=.2)
    rozsvit(L, 1., .9)
    xk = x + k(t, (20.3, .2), (22.1, .2), (23.0, -.7))
    kamera((xk + .6, 22.4, 1.55), (xk - .1, 34, k(t, (20.3, 2.5), (22.2, 2.5), (23.0, 4.8))), k(t, (20.3, 42), (23.0, 45)), ruka=.01, t=t * 6)
    PR1.fuk(t, 20.3, 23.0, (x - 1.5, 34, .1), (-1, 0, .2), 9, .5, .8, .035, 1.5, 1.6)
    SVETLO3(1.35, 1.5)
    snih(t, .8, vitr=(-3, .2), blizko=2.2)


# ============================================================================ O8) winglety
def O8a(t):
    """Z vánice se vynoří obr. Proč má zahnuté konce křídel?"""
    jev((J, K), ("JET",))
    u = t - 23.0
    x = -150 + 37 * u
    JET.poza((x, 33.5, 19.0 - 3.3 * u), 90, 3, 2 * math.sin(t * 1.4), klapky=1., vetrak=t * 2600, podvozek=1.)
    rozsvit(JET, 1., 1.)
    kx, jx, y = 19.55, 20.10, 0
    uk = w(t, 23.45, 25.6, .2, .2)
    p = V((x + 10, 40, 21 - 3.4 * u))
    # Kubmod stojí vlevo a ukazuje, Jarpos se k němu sklání
    b, n = prostor(19.6, 18.9, -90)
    d = poj(K, 19.6, 18.9, -96, bend=-5, L=(.215, -.05, .53), R=smer((-.215, -.05, .53), (-.16, -.24, 1.13), uk), Rd=smer((0, 0, -1), (-.10, -.85, .45), uk), Rp=smer((1, 0, 0), (0, 0, -1), uk), pest=(14, 14 + 30 * uk), prst=("R", uk))
    ho = w(t, 24.55, 25.4, .2, .2)                             # otočí se na tátu
    d.update(look=tuple(p) if ho < .5 else (20.0, 20.1, 1.7), **tvar(t, "K", .5, OboNahoru=.9, Udiv=max(.2, usta(t, "K"))))
    hraj(K, d)
    e = poj(J, 19.95, 20.05, -84, bend=3, L=(.30, -.06, .93), R=(-.30, -.06, .93), pest=(24, 24))
    e.update(look=tuple(p) if t < 25.2 else (19.6, 18.9, 1.1), **tvar(t, "J", .4, OboNahoru=.5))
    hraj(J, e)
    kamera(k(t, (23.0, (23.75, 19.10, 1.34)), (25.9, (23.30, 19.15, 1.38), "l")), k(t, (23.0, (10, 20.35, 3.0)), (25.9, (10, 20.45, 3.0))), 50, ruka=.005, t=t * 3)
    SVETLO3(1.25, 1.6)
    snih(t, .75)


def vir(t, X, R_, sila, n=900):
    """Vír za koncem křídla: vločky ubíhají dozadu a točí se kolem jádra."""
    rr = np.random.default_rng(9)
    B = rr.random((n, 4))
    LM, U = 8.2, 7.
    s = (B[:, 0] * LM + U * t) % LM
    ram_ = np.floor(B[:, 1] * 4) * np.pi / 2 + (B[:, 1] * 4 % 1 - .5) * .42      # čtyři ramena šroubovice
    r_ = R_ * (1 - np.exp(-s / 1.1)) * (.84 + .22 * B[:, 2])
    th = ram_ + s * .95
    Q = np.stack([np.cos(th) * r_, s, np.sin(th) * r_], 1)
    M_ = np.array(X)
    Q = Q @ M_[:3, :3].T + M_[:3, 3]
    v = .034 * (.5 + B[:, 3]) * sila * np.clip(s / .5, 0, 1) * np.clip((LM - s) / 2.5, 0, 1)
    PR1.body(Q, v)


def O8b(t):
    """Bez wingletu točí křídlo vločkami (a holubem) dokola; s wingletem se vír zkrotí."""
    jev((), ("JET",), hejno=1)
    u = t - 25.9
    JET.poza((-330 + 40 * u, 33.5, 74 - 1.5 * u), 90, 2, 1.5 * math.sin(t * 1.1), klapky=.6, vetrak=t * 2600, podvozek=1.)
    zk = float(k(t, (26.72, 0.), (27.02, 1.12, "o"), (27.16, 1.)))      # winglet se vyklopí
    KON = V((11.60, 2.0, -.08))
    JET.d["winglet_L"].matrix_world = JET.M @ T(KON) @ R4(0, 0, 82 * (1 - min(1.1, zk))) @ Z4(max(.05, min(1.15, .25 + .75 * zk))) @ T(-KON) @ JET.klid["winglet_L"]
    JET.d["winglet_L"].hide_render = zk < .02
    rozsvit(JET, 1., 0.)
    POZ[0][0].matrix_world = JET.M @ T((11.62, 2.0, 0) if zk < .5 else (12.25, 2.95, 1.62)) @ Z4(1.6)
    kr = float(k(t, (26.85, 0.), (27.75, 1.)))
    R_ = 1.08 - .82 * kr
    vir(25.9 + u, JET.M @ T(11.75, 2.9, .10 + 1.0 * kr), R_, 1 - .45 * kr)
    # holub ve víru: točí se, pak ho vír pustí a sedne si na winglet
    th = 7.6 * (min(t, 27.35) - 25.9) + .9
    od = float(k(t, (27.35, 0.), (28.35, 1.)))
    vp = V((11.75 + .80 * (1 - .4 * kr) * math.cos(th), 5.0, .10 + .80 * (1 - .4 * kr) * math.sin(th)))
    if t < 28.38:
        v = vp.lerp(V((12.18, 2.72, 1.64)), od) + V((0, 0, .75 * math.sin(math.pi * od)))
        HJ.let(0, JET.M @ v, 90, 0, (math.degrees(th) * 1.0) * (1 - od), t * 7, 1.1 if od > 0 else .5, mer=1.45)
    else:
        HJ.stoj(0, JET.M @ V((12.18, 2.72, 1.64)), 90, 0, 26 * math.sin(max(0, 29.0 - t) * 22) * w(t, 28.4, 29.0), mer=1.45, nakl=10)
    kam_u(JET.M, k(t, (25.9, (13.1, 13.6, 1.75)), (27.6, (13.0, 13.0, 1.80)), (29.7, (13.2, 9.2, 2.0))), k(t, (25.9, (11.35, 3., .20)), (27.6, (11.4, 3., .40)), (29.7, (11.7, 2.4, .85))), k(t, (25.9, 34), (29.7, 32)), ruka_=.012, t=t * 3)
    SVETLO3(1.5, 1.6)
    snih(t, .55, rych=(26, 0, 0), blizko=3.)


# ============================================================================ O9) obraceč tahu
KONEC = 251.2                                                  # tady jet zastaví: příďové kolo přesně u červených světel


def brzdi(t):
    return KONEC - 8. * max(0, 33.35 - t) ** 2


def O9a(t):
    """„Motory teď foukají dopředu.“ Kryt motoru se odsune a sníh letí před letadlo."""
    jev((), ("JET",))
    x = brzdi(t) - 75.                                         # o kus dřív na dráze: u jejího konce už za kamerou stojí kopec
    ob_ = float(k(t, (30.82, 0.), (31.12, 1., "o")))
    ko = float(k(t, (29.7, 1.1), (29.92, 0.), (30.02, .16), (30.16, 0.)))
    JET.poza((x, 34, 3.3 + ko), 90, k(t, (29.7, 4), (30.5, 0)), 0, klapky=1., stity=w(t, 30.1, 99, .2), obracec=ob_, vetrak=t * 2600, kola=t * 5200)
    rozsvit(JET, 1., .8)
    if t < 30.7:
        PR2.fuk(t, 29.92, 30.4, JET.M @ V((2.6, 1.2, -3.2)), (-1, 0, .25), 14, .5, .8, .16, 1.5, 1.8)
    if ob_ > .02:                                              # proud vzduchu dopředu, v prostoru letadla
        B = np.random.default_rng(4).random((1000, 5))
        f = (B[:, 0] + t * 2.1) % 1
        a = 2 * np.pi * B[:, 1]
        r_ = 1.15 + 1.9 * f * (.4 + .6 * B[:, 2])
        Q = np.stack([4.45 + np.cos(a) * r_, -2.0 - 10.5 * f ** .85, np.maximum(-3.2, -1.9 + np.sin(a) * r_ * .75)], 1)
        M_ = np.array(JET.M)
        PR1.body(Q @ M_[:3, :3].T + M_[:3, 3], .075 * (.4 + B[:, 3]) * np.sin(np.pi * f) ** .6 * ob_)
    kam_u(prostor_letu(JET.M, 90), k(t, (29.7, (11.8, -9.2, -.6)), (30.8, (11.5, -9.9, -.7)), (31.6, (11.2, -10.5, -.85))), k(t, (29.7, (3.4, -.6, -1.2)), (30.8, (3.5, -1.7, -1.15)), (31.6, (3.6, -2.5, -1.05))), k(t, (29.7, 50), (31.6, 48)), ruka_=.02 + .05 * puls(t, 29.95, .05, .1, .3), t=t * 9)
    for i, (dx, dz) in enumerate(((.95, 1.15), (1.80, -.15), (1.05, -1.15))):
        s = pop(t, 31.14 + .07 * i)
        dej_sipku(SIPD[i], JET.M @ V((4.45 + dx, -3.5 - .9 * ((t * 1.6 + i * .3) % 1) * s, -1.9 + dz)), JET.M.to_3x3() @ V((0, -1, 0)), 1.5 * s, 1.1 * s)
    SVETLO3(1.4, 1.6)
    snih(t, .7, vitr=(4, 0), blizko=2.2)


TRI = ((P, 33.24), (J, 34.02), (K, 34.68))                     # kdo stojí za koncem dráhy


def O9b(t):
    """Vlna sněhu přikryje Pepu, Jarpose i Kubmoda. Jet stojí. „Brzdí fakt dobře.“"""
    jev((J, K, P), ("JET", "koste"))
    x = brzdi(t)
    JET.poza((x, 34, 3.3), 90, k(t, (31.6, 0), (33.0, -1.6), (33.4, .8), (33.8, 0)), 0, klapky=1., stity=1., obracec=1 - w(t, 33.9, 99, .5), vetrak=t * 2600 if t < 33.4 else 33.4 * 2600 + (t - 33.4) * 300, kola=0)
    rozsvit(JET, 1., .12)
    vl = 32.52                                                 # vlna je u nich
    zas = t > vl + .16
    for q, y in TRI:
        yaw, c = 90 + (8 if q is P else 0), {J: "J", K: "K", P: ""}[q]
        b, n = prostor(268., y, yaw)
        tl = puls(t, vl, .06, .12, .3)
        if q is J:                                             # vysvětluje Kubmodovi, gesta rukama dopředu
            ge = w(t, 31.6, vl, .1, .1)
            e = poj(J, 268., y, yaw, bend=2 + 10 * tl, L=smer((.30, -.06, .93), (.34, -.40 - .06 * math.sin(t * 7), 1.20), ge), Ld=smer((0, 0, -1), (.1, -.9, .3), ge), Lp=smer((-1, 0, 0), (-.8, 0, .5), ge), R=(-.30, -.06, .93), pest=(24 - 12 * ge, 24), hlava=(k(t, (31.6, 40), (32.45, 40), (32.55, 0)), k(t, (31.6, 10), (32.5, 10), (32.6, 0))))
            e.update(tvar(t, "J", .5 * (not zas), OboNahoru=.6, Udiv=max(usta(t, "J"), .5 * tl), Mrk=max(.95 * puls(t, vl - .02, .05, .20, .15), mrk(t, 33.05, 34.55))))
        elif q is K:
            e = poj(K, 268., y, yaw, bend=2 + 12 * tl, hlava=(k(t, (31.6, -120 + 40), (32.3, -80), (32.5, 0), (33.2, 0), (33.32, -34), (34.4, -34), (34.6, 0)), k(t, (31.6, 0), (33.2, 0), (33.32, -16), (34.4, -16), (34.6, 0))), pest=(14, 14))
            e.update(tvar(t, "K", 0., OboNahoru=.4, Udiv=max(usta(t, "K"), .5 * tl), Mrk=max(.95 * puls(t, vl - .02, .05, .20, .15), .28 * w(t, 33.1, 99), mrk(t, 33.2, 34.5))))
        else:                                                  # opírá se o koště, konečně má zameteno
            e = poj(P, 268., y, yaw, bend=4 + 10 * tl, L=(.20, -.30, 1.10), R=(.10, -.30, 1.26), Ld=(-.6, -.6, .1), Rd=(.6, -.6, .1), Lp=(-.5, .3, -.6), pest=(58, 58), radost=1 - w(t, vl, 99, .1), prekvapeni=w(t, vl, 33.2, .06, .3), smutek=.9 * w(t, 33.3, 99, .3), zavrene_oci=max(.8 * (t < vl), mrk(t, 33.15)), hlava=(10, 0), tilt=k(t, (31.6, 8), (32.4, 8), (32.6, 0)))
        hraj(q, e)
        SN[q, True].hide_render = not zas
        if q is P:
            mezi_rukama(KOSTE, V(b(.20, -.30, 1.10)), V(b(.10, -.30, 1.26)), .5)
    PR1.fuk(t, 31.75, 33.0, (258, 34, 1.4), (1, 0, .04), 24, .30, .75, .075, .8, 1.0)
    PR2.fuk(t, vl - .1, vl + .35, (264.5, 34, 1.5), (1, 0, .05), 14, .35, .55, .16, .5, 1.4)
    dro = puls(t, 33.38, .05, .05, .3)                         # jet se zhoupne a stojí
    ot = .05 * puls(t, vl, .1, .3, .3) + .03 * dro
    kamera(k(t, (31.6, (272.9, 33.98, 1.42)), (33.1, (272.6, 33.98, 1.42), "l"), (34.8, (272.2, 34.0, 1.40))), k(t, (31.6, (262, 34, 1.75)), (34.8, (262, 34.02, 1.85))), k(t, (31.6, 48), (34.8, 46)), ruka=.004 + ot, t=t * 13)
    SVETLO3(1.45, 1.7)
    snih(t, .6)


# ============================================================================ O10) Arny přistává
def O10a(t):
    """Klapky venku, holub na čelním skle ukazuje, jak na to."""
    jev((A,), ("L", "H"))
    u = t - 34.8
    L.poza((-128 + 19 * u, 34 + .5 * math.sin(t * 2.2), 13.5 - 2.6 * u), 90, 3 + 1.5 * math.sin(t * 3), 7 * math.sin(t * 2.2 + 1), klapky=1., kridelka=9 * math.sin(t * 2.2 + 2), vyskovka=5 * math.sin(t * 3), vrtule=t * 2100, plyn=.35, rychle=False)      # bez rozmazaného kruhu: ležel by přes celý čumák
    L.d["vrtule"].hide_render = True                           # a bez listů, dole by problikávaly
    arny_v(t, hl=(4 * math.sin(t * 3), 6, 0), Privrene=.35 + .35 * w(t, 35.6, 36.8), Udiv=.2, Usmev=0, Zornice=.7, usi=18, Mrk=mrk(t, 35.3))
    f = .5 + .5 * math.sin(t * 2.6)
    na_stroji3((.23, -.31, .660), 0, let=1, mav=(20 + 14 * f, 12 + 10 * f), ocas=1., hlava=(k(t, (34.8, 0), (35.5, 0), (35.65, 130), (36.4, 130), (36.55, 0)), 0, 8 * math.sin(t * 3)), vicka=.35)
    rozsvit(L, 1.1, .8)
    kam_v3(L.M, k(t, (34.8, (-.62, -2.75, .98)), (37.2, (-.40, -2.30, 1.06))), (.06, .0, .72), 44, t, .010, svet=.6)
    SVETLO3(1.35, 1.7, strana=-1)
    snih(t, .95, rych=(19, 0, -2), blizko=2.)


def diva_se(t, y0=VY0, sevreni=1., kleci=.0):
    """Jarpos a Kubmod u dráhy, na čepicích zbytky sněhu."""
    for q, x, yaw in ((K, VX + KX, 14), (J, VX + JX, -12)):
        SN[q, False].hide_render = False


def O10b(t):
    """„Ještě kousek…“"""
    jev((J, K), ())
    b, n = prostor(VX + KX, VY0, 14)
    dr = .006 * math.sin(t * 38)
    d = poj(K, VX + KX, VY0, 14, bend=16, L=(.12, -.24, .92 + dr), R=(-.06, -.24, .92 - dr), Ld=(-.5, -.3, .8), Rd=(.5, -.3, .8), Lp=(-.5, .4, 0), Rp=(.5, .4, 0), pest=(46, 46), side=4 * math.sin(t * 1.8))
    d.update(hlava=(k(t, (37.2, 28), (38.6, 10)), k(t, (37.2, -14), (38.6, -4))), **tvar(t, "K", 0., OboNahoru=1., Udiv=max(.25, usta(t, "K"))))
    hraj(K, d)
    e = poj(J, VX + JX, VY0 + .05, -10, bend=12, L=(.10, -.26, 1.46 + dr), R=(-.30, -.36, 1.02), Ld=(-.6, -.1, .7), Lp=(-.3, .8, 0), Rd=(-.2, -.8, .4), Rp=(.3, 0, -1), pest=(40, 20), side=4 * math.sin(t * 1.8))
    e.update(hlava=(k(t, (37.2, 44), (38.6, 26)), k(t, (37.2, -8), (38.6, 2))), **tvar(t, "J", 0., OboNahoru=1., Udiv=.3, Mrk=.3 * w(t, 38.1, 99)))
    hraj(J, e)
    SN[J, False].hide_render = SN[K, False].hide_render = False
    kamera(k(t, (37.2, (VX + .08, VY0 - 3.95, 1.10)), (38.6, (VX + .11, VY0 - 3.55, 1.16), "l")), (VX + .12, VY0, 1.28), 45, ruka=.007, t=t * 6)
    SVETLO3(1.45, 1.7)
    snih(t, .8)


STOP = 41.02                                                   # stojí
XS = 11.0                                                      # kde stojí klidný holub


def dojezd(t):
    """Poloha hlavních kol při přistání: tři doteky a dlouhý smyk až k holubovi."""
    x = XS - 1.02 - 7.4 * max(0, STOP - t) ** 1.85
    z = 0.
    if t < 39.0:
        z = 2.3 * (39.0 - t) ** 1.25
    else:
        for a, b, h in ((39.0, 39.42, .55), (39.42, 39.70, .22), (39.70, 39.86, .07)):
            if a <= t < b:
                z = h * 4 * (t - a) * (b - t) / (b - a) ** 2
    return x, z


def O10c(t):
    """Poskočí, dosedne, klouže… a vrtule se zastaví holubovi těsně nad hlavou."""
    jev((A,), ("L", "H"), hejno=1)
    x, z = dojezd(t)
    ho = 34 + 1.4 * math.sin((t - STOP) * 3.1) * min(1, max(0, STOP - t)) ** 1.2
    sm_ = 14 * math.sin((t - STOP) * 3.1 + .6) * min(1, max(0, STOP - t))
    oc = float(k(t, (39.8, .15), (40.5, 1.)))
    dv = 0 - 460 * max(0, STOP + .02 - t) ** 1.9              # dotočí se listem dolů
    L.zem(x, ho, 90 + sm_, oc, z, klapky=1., vrtule=dv, rychle=t < 40.35, kola=x * 340, plyn=0., naklon=5 * math.sin(t * 6) * (z > .02), smerovka=-sm_)
    arny_v(t, hl=(0, k(t, (38.6, 6), (40.8, 6), (41.05, 24)), 0), Udiv=k(t, (38.6, .5), (40.9, 1.), (41.1, .6)), Mnau=.6 * w(t, 39.0, 40.9), Zornice=1., usi=16 + 10 * math.sin(t * 33) * (t < STOP))
    na_stroji3((.02, .80, .44), 0, let=1 if t < 40.9 else 0, mav=let_mav(t * 5), ocas=1., vicka=.1)
    rozsvit(L, 1.1, .8, refl=900)
    z0 = max(0, math.sin((t - 38.6) * 5.2)) if t < 40.55 else 0
    zob = z0 if t < 40.55 else k(t, (40.55, 0.), (41.02, 0.), (41.10, -.75, "o"))
    HJ.stoj(0, (XS + .10, 34.02, .015), 60, zob, 14 * math.sin(t * 2) * (t < 40.5), mer=1.25)
    for a in (39.0, 39.42, 39.70):
        if a - .05 < t < a + .9:
            PR2.fuk(t, a, a + .10, (dojezd(a)[0], 34, .06), (-.4, 0, .6), 5, 1.1, .7, .08, 4., 1.6)
    if t > 39.8:
        PR1.fuk(t, 39.8, STOP - .15, (x + .1, ho, .05), (-.7, .2, .5), 5.5, .9, .7, .038, 5., 1.4)
    kamera(k(t, (38.6, (XS + 2.35, 35.0, .50)), (40.9, (XS + 2.05, 34.62, .46), "l"), (41.15, (XS + 1.95, 34.55, .46))), k(t, (38.6, (-10, 34, 2.4)), (40.2, (XS - 6, 34, 1.05)), (41.0, (XS - .8, 33.92, .74))), k(t, (38.6, 48), (41.0, 52)), ruka=.004 + .02 * w(t, 39.0, 40.9), t=t * 11)
    SVETLO3(1.35, 1.6)
    snih(t, .85)


# ============================================================================ O11) „Přistál!“ … „Tati?“
PL = (VX - .6, 29.4)                                           # letadlo odstavené za nimi


def skok(t, t0, f=7.4):
    return abs(math.sin(max(0, t - t0) * f)) * .13 * (t > t0)


def O11(t):
    """Jásot, Arny skočí Jarposovi do náruče… a za jejich zády se roztočí vrtule."""
    jev((J, K, A, P), ("L", "H", "koste"))
    roz = float(k(t, (45.35, 0.), (46.6, 1.)))                 # letadlo se rozjede
    ro = float(k(t, (46.35, 0.), (48.4, 1., "i")))
    L.zem(PL[0] - 7.5 * ro, PL[1], -90, 1., 0, klapky=.4, vrtule=t * (300 + 1800 * (roz > .5)) * (t > 45.35) + 90, rychle=roz > .6, kola=-ro * 1500, plyn=roz)
    H.poza(L.M @ V((0, .20, .36)), -90, pitch=L.uhly[1], let=0, hlava=(k(t, (45.5, 0), (46.9, 0), (47.2, 60)), 0, 0), bryle=True, vicka=.35, mer=1.25)
    sk = 42.35                                                 # skok do náruče
    du = float(k(t, (sk, 0.), (sk + .55, 1., "l")))
    objeti = w(t, sk + .40, 99, .16)
    vesel = 1 - w(t, 47.0, 99, .3)                              # úsměvy zhasnou
    oh = w(t, 47.55, 99, .35)                                  # pomalu se otočí
    yk, yj = VX + KX, VX + JX - .04
    # --- Kubmod skáče radostí, pak hladí kocoura a zeptá se
    s = skok(t, 41.2) * (t < 43.0)
    hl_ = w(t, 43.3, 45.6, .25, .2)
    b, n = prostor(yk, VY0, 16)
    d = poj(K, yk, VY0, 16, bend=-4 * (t < 43), L=smer((.24, -.10, 1.16), smer((.215, -.05, .53), (.26, -.28, 1.12 + .03 * math.sin(t * 6)), hl_), w(t, 42.9, 99, .25)), R=smer((-.24, -.10, 1.16), (-.215, -.05, .53), w(t, 42.9, 99, .25)), Ld=smer((.25, -.1, 1), smer((0, 0, -1), (.6, -.4, .5), hl_), w(t, 42.9, 99, .25)), Rd=smer((-.25, -.1, 1), (0, 0, -1), w(t, 42.9, 99, .25)), Lp=smer((0, -1, 0), (-1, 0, 0), w(t, 42.9, 99, .25)), Rp=smer((0, -1, 0), (1, 0, 0), w(t, 42.9, 99, .25)), pest=(k(t, (42.8, 60), (43.2, 10)), k(t, (42.8, 60), (43.2, 14))))
    for a in ("hip", "L", "R", "fL", "fR"):
        d[a] = (*d[a][:2], d[a][2] + s, *d[a][3:])
    d.update(hlava=(k(t, (41.15, 0), (43.0, 0), (43.4, 30), (45.5, 30), (45.7, 44), (46.45, 44), (46.8, 10), (47.5, 10)) - 100 * oh, k(t, (41.15, -8), (43.4, -16), (45.7, -26), (46.8, -4))), **tvar(t, "K", vesel, OboNahoru=1. - .3 * oh, Udiv=max(.2 + .4 * (1 - vesel), usta(t, "K"))))
    hraj(K, d)
    # --- Jarpos: ruce nahoru, pak chytí kocoura
    b, n = prostor(yj, VY0, -8)
    e = poj(J, yj, VY0, -8, bend=-3 + 3 * objeti, L=smer((.36, -.12, 1.78), (.10, -.30, 1.13), objeti), R=smer((-.36, -.12, 1.78), (-.14, -.29, 1.06), objeti), Ld=smer((.2, 0, 1), (-.95, -.25, .05), objeti), Rd=smer((-.2, 0, 1), (.95, -.25, .0), objeti), Lp=smer((0, -1, 0), (0, .8, .4), objeti), Rp=smer((0, -1, 0), (0, .7, .5), objeti), pest=(k(t, (42.5, 56), (42.9, 20)), k(t, (42.5, 56), (42.9, 20))))
    e.update(hlava=(k(t, (41.15, 0), (42.6, 14), (43.2, 22), (45.6, 22), (45.9, 34), (46.6, 34), (47.0, 0)) + 96 * oh, k(t, (41.15, -8), (43.2, 14), (45.6, 14), (47.0, 0))), **tvar(t, "J", vesel, OboNahoru=.9, Udiv=.3 * (t < 42.4) + .45 * (1 - vesel), Mrk=max(.95 * w(t, 43.2, 44.6, .15, .15), mrk(t, 47.1))))
    hraj(J, e)
    SN[J, False].hide_render = SN[K, False].hide_render = False
    # --- Arny
    nar = V(b(-.02, -.25, 1.02))
    if t < sk + .55:
        z0 = V((VX - .35, VY0 - .75, .02))
        p = z0.lerp(nar, du)
        p.z = z0.z * (1 - du) + nar.z * du + .42 * 4 * du * (1 - du)
        A.poza(kde=p, yaw=190 - 40 * du, pitch=34 * (1 - 2 * du), akce=("Jump", 12.5) if t > sk else ("Sed", 60), Usmev=1., Mnau=.4 * (t < sk), usi=14, mavni=(20, t * 14))
    else:
        s2 = .012 * math.sin(t * 5)
        ohl = 80 * oh
        A.poza(kde=nar + V((0, 0, s2)), yaw=-8, pitch=-6, akce=("Sed", 60), Usmev=vesel, Mrk=max(.95 * w(t, 43.1, 45.4, .2, .2), mrk(t, 46.2)), Udiv=.9 * (1 - vesel), Zornice=.5 + .5 * (1 - vesel), hl=(k(t, (43, 10), (45.6, 10), (46.9, 0)) - ohl, 0, 8 * w(t, 43.1, 45.4)), usi=8 + 20 * (1 - vesel), mavni=(16, t * 5))
    # --- Pepa v pozadí tančí s koštětem
    td = t * 3.6
    b, n = prostor(VX + 2.0 - .3 * math.sin(td * .5), 24.6, 20 * math.sin(td))
    q = poj(P, VX + 2.0 - .3 * math.sin(td * .5), 24.6, 20 * math.sin(td), bend=-4, L=(.24, -.30, 1.26), R=(-.02, -.30, 1.02), Ld=(-.6, -.6, .2), Rd=(.6, -.6, .1), pest=(58, 58), radost=1., side=8 * math.sin(td), tilt=8 * math.sin(td))
    q["hip"] = (*q["hip"][:2], q["hip"][2] - .04 * abs(math.sin(td)))
    hraj(P, q)
    mezi_rukama(KOSTE, V(b(-.02, -.30, 1.02)), V(b(.24, -.30, 1.26)), .5)
    kamera(k(t, (41.15, (VX + .12, VY0 - 4.45, 1.12)), (42.9, (VX + .12, VY0 - 4.0, 1.22)), (45.5, (VX + .11, VY0 - 3.6, 1.26)), (48.4, (VX + .08, VY0 - 3.75, 1.26))), (VX + .13, VY0, k(t, (41.15, 1.30), (43.4, 1.30))), 45, ruka=.005, t=t * 3)
    SVETLO3(1.5, 1.7)
    snih(t, .7)


def O11b(t):
    """Zatímco se mazlí, holub se plíží po trupu, rozhlédne se, nasadí si brýle a sedne si za knipl."""
    jev((), ("L", "H"))
    L.zem(PL[0], PL[1], -90, 1., 0, klapky=.4, vrtule=90 + 1500 * max(0, t - 45.3) ** 2, rychle=False)
    ch = float(k(t, (43.7, 0.), (44.30, 1., "l")))             # jde po trupu
    sk = float(k(t, (44.92, 0.), (45.18, 1., "l")))            # hop do kabiny
    y = .98 - .42 * ch
    kr = (1 - ch) * abs(math.sin(ch * 13)) * (ch > 0)
    o = (.0, y - (y - .16) * sk, .435 + .012 * kr - .05 * sk + .16 * 4 * sk * (1 - sk))
    oh = k(t, (43.7, 0), (44.36, 0), (44.46, 128, "o"), (44.70, 128), (44.80, 0), (45.2, 0), (45.36, 118, "o"), (45.62, 118))
    na_stroji3(o, 0, let=1 if .02 < sk < .98 else 0, mav=(40 * math.sin(t * 40), 20), hlava=(oh, 16 * math.sin(ch * 26) * (ch < 1), 0), predkrk=.7 * abs(math.sin(ch * 13)) * (ch < 1), vicka=k(t, (43.7, .55), (44.4, .55), (44.5, .85), (44.7, .85), (44.8, .5), (45.36, .4), (45.5, .9)), bryle=t > 44.80, mer=1.35)
    kam_u(prostor_letu(L.M, -90), k(t, (43.7, (1.25, 2.55, 1.22)), (45.62, (1.05, 2.05, 1.12))), k(t, (43.7, (.0, .55, .50)), (44.9, (.0, .45, .54)), (45.62, (.0, .18, .52))), k(t, (43.7, 42), (45.62, 38)), ruka_=.004, t=t * 3)
    SVETLO3(1.6, 1.8)
    snih(t, .75)


# ============================================================================ O12) věž volá červené letadlo
def O12(t):
    jev((M, A), ("L", "H", "hrnek"))
    x, y = VEZ.x + .05, VEZ.y + .05
    u = t - 48.4
    dl = 9.0 + 9.5 * u                                         # letí od věže k západu, na obrazovce pořád vpravo od Marmodl
    L.poza((VEZ.x + 2.4 - dl, VEZ.y + .34 + .165 * dl, VEZ.z + 1.66 + .030 * dl), -90, 8, 7 * math.sin(t * 3), vrtule=t * 2100, plyn=1.)
    na_stroji3((0, .20, .36), 0, bryle=True, vicka=.35, hlava=(60, 0, 0), let=0)
    for o in LIDE[A]:
        o.hide_render = True
    rozsvit(L, 1., .8)
    ot = w(t, 48.62, 99, .22)
    vy = w(t, 49.75, 99, .12)
    yaw = 40 - 126 * ot + 152 * vy
    sl = w(t, 48.75, 49.7, .15, .15)
    ru = w(t, 49.80, 99, .14)
    e = poj(M, x, y, yaw, VEZ.z, bend=2 - 4 * vy, L=smer(smer((.25, -.05, .88), (.17, -.05, 1.62), sl), (.33, -.24, 1.42), ru), Ld=smer(smer((0, 0, -1), (-.25, .05, 1), sl), (.45, -.35, .8), ru), Lp=smer(smer((-1, 0, 0), (-1, -.1, 0), sl), (-.1, -.9, .3), ru), Lpole=(1, -.2, -.3), R=(-.17, -.30, 1.13), Rd=(.75, -.45, .25), Rp=(.45, .3, -.2), pest=(20 - 8 * ru, 52), hlava=(k(t, (48.4, -30), (48.7, 0), (49.7, 0), (49.9, -6)), -4))
    e.update(tvar(t, "M", 0., OboNahoru=.5 + .5 * vy, Udiv=max(.25 + .3 * vy, usta(t, "M")), Mrk=mrk(t, 49.72)))
    hraj(M, e)
    na_kost(SKV3, M, "chest")
    SKV3.hide_render = False
    drz(HRNEK, ruka(M, "R") + V((.01, .02, -.05)), (0, 0, 1), 80 + yaw)
    kamera((k(t, (48.4, VEZ.x + 2.45), (50.8, VEZ.x + 2.20)), VEZ.y + .34, 14.86), (VEZ.x - 1, VEZ.y + .26, 14.76), k(t, (48.4, 48), (50.8, 45)), ruka=.004, t=t * 3)
    SVETLO3(1.5, 1.3, body=[((VEZ.x + 1.2, VEZ.y - .6, 16.1), 34, "#FFD9A0")])
    snih(t, .5, bez=bez_kabiny)


def skvrna3():
    """Skvrna od kávy z dílu 2 zůstala na uniformě."""
    from mathutils.bvhtree import BVHTree
    te = max(LIDE[M], key=lambda o: len(o.data.polygons))
    bm = bmesh.new()
    bm.from_mesh(te.data)
    B = BVHTree.FromBMesh(bm)
    bm.free()
    bod = lambda x, z: V((x, B.ray_cast(V((x, -1, z)), V((0, 1, 0)))[0].y - .0035, z))
    c, g = (.035, 1.255), Obj("Skvrna3")
    P_ = [bod(c[0] + r_ * math.cos(a), c[1] + r_ * 1.1 * math.sin(a)) for i in range(16) for a, r_ in [(2 * math.pi * i / 16, (.072, .050, .082, .058)[i % 4] * (1.15 if 9 < i < 14 else 1))]]
    C_ = [bod(c[0] + .5 * (q.x - c[0]), c[1] + .5 * (q.z - c[1])) for q in P_]
    s = bod(*c)
    for i in range(16):
        j = (i + 1) % 16
        g.poly([P_[i], C_[i], C_[j], P_[j]], KAV), g.poly([C_[i], s, C_[j]], KAV)
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces)
    o = g.done()
    do_svetla(o)
    return o


SKV3 = skvrna3()
DOPLNKY.append(SKV3)


# ============================================================================ O13) holub za kniplem, Arny na zemi
def O13(t):
    """„…holub?!“ Brýle, křídla na okrajích kabiny a výraz, že to je přece jasné."""
    jev((), ("L", "H"), hejno=6)
    u = t - 50.8
    L.poza((60 - 24 * u, 34, 26 + 1.6 * u), -90, 6 + 2 * math.sin(t * 2), 6 * math.sin(t * 1.9), vrtule=t * 2100, plyn=1., vyskovka=6 + 5 * math.sin(t * 2))
    pk = puls(t, 52.05, .10, .16, .16)                         # pokrčí křídly
    ot = k(t, (50.8, 0), (51.35, 0), (51.55, 32, "o"), (52.6, 32))
    na_stroji3((0, .10, .40 - .02 * pk), 0, bryle=True, vicka=k(t, (50.8, .3), (51.6, .3), (51.75, .72), (52.3, .72), (52.45, .4)), let=1, mav=(-34 + 60 * pk + 5 * math.sin(t * 9), -46 + 50 * pk), hlava=(ot, k(t, (51.3, 0), (51.6, 6)), 12 * pk), mer=1.45)
    for i in range(6):
        r_ = (i // 2 + 1) * 1.15
        HJ.let(i, L.M.translation + V((3.4 + r_ * 1.2, (1 if i % 2 else -1) * r_, .75 + .15 * math.sin(t * 3 + i))), -90, 3, 0, t * 6.2 + i * .37, mer=1.3)
    rozsvit(L, 1., .6)
    kam_v3(L.M, k(t, (50.8, (-.46, -2.10, 1.10)), (52.6, (-.30, -1.62, 1.04))), (.03, .1, .66), k(t, (50.8, 44), (52.6, 41)), t, .008, svet=.5)
    SVETLO3(1.4, 1.7, strana=-1)
    snih(t, .7, rych=(-24, 0, 0), blizko=2.2)


def O14(t):
    """„MŇAU?!“"""
    jev((J, K, A), ())
    kr = puls(t, 52.78, .07, .62, .25)
    A.poza(kde=(VX + .10, VY0 - 2.25, 0), yaw=-8 + 4 * kr, pitch=-8 * kr, akce=("Sed", 60), hl=(k(t, (52.6, 26), (52.72, 26), (52.86, 0, "o"), (53.75, 0), (53.95, -20, "o"), (54.4, -24)), k(t, (52.6, -34), (52.72, -34), (52.86, -10, "o"), (53.75, -8), (53.95, -38, "o")), 0), Mnau=1. * kr, Udiv=1., Zornice=1., usi=36 * kr + 10, Privrene=.5 * w(t, 53.9, 99), mavni=(24, t * 16))
    p = (VX + 7 - 6 * (t - 52.6), VY0 - 9, 8.)                 # letadlo jim přelétá nad hlavami
    for q, x, yaw in ((K, VX + KX, 0), (J, VX + JX, 0)):
        c = "K" if q is K else "J"
        d = poj(q, x, VY0 + .15, yaw, bend=2, pest=(14, 14), look=p)
        d.update(tvar(t, c, 0., OboNahoru=1., Udiv=.6, Mrk=mrk(t, 53.4 if q is K else 53.7)))
        hraj(q, d)
        SN[q, False].hide_render = False
    kamera(k(t, (52.6, (VX + .10, VY0 - 4.25, .66)), (54.4, (VX + .11, VY0 - 3.95, .64), "l")), (VX + .11, VY0 - 1, k(t, (52.6, 1.00), (54.4, .96))), k(t, (52.6, 47), (52.85, 43, "o"), (53.6, 43), (54.4, 46)), ruka=.004 + .02 * kr, t=t * 12)
    SVETLO3(1.5, 1.6)
    snih(t, .7)


def O15(t):
    draha(t - 60., t - 60.)


nastav = zabery([(0, 3.6, O1), (3.6, 5.3, O2a), (5.3, 7.25, O2b), (7.25, 9.42, O3), (9.42, 13.4, O4), (13.4, 16.35, O5), (16.35, 18.9, O6a), (18.9, 20.3, O6b), (20.3, 23., O7), (23., 25.9, O8a), (25.9, 29.7, O8b), (29.7, 31.6, O9a), (31.6, 34.8, O9b), (34.8, 37.2, O10a), (37.2, 38.6, O10b),
                 (38.6, 41.15, O10c), (41.15, 43.7, O11), (43.7, 45.62, O11b), (45.62, 48.4, O11), (48.4, 50.8, O12), (50.8, 52.6, O13), (52.6, 54.4, O14), (54.4, 60., O15)])

if __name__ == "__main__" and "render" in sys.argv:
    renderuj(nastav, *map(int, sys.argv[sys.argv.index("render") + 1:][:2]))
