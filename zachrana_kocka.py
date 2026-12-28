"""Hladký kocour Arny podle fotky: tmavě hnědá orientální kočka s obříma ušima, klínovitou hlavou a olivovýma očima.
Stavba:   blender -b --factory-startup -P zachrana_kocka.py -- postav     → postavy/arny_hladky/arny_hladky.blend
Ve scéně: from zachrana_kocka import Kocka; K = Kocka(); K.poza(...)"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SOUBOR = HERE + "/postavy/arny_hladky/arny_hladky.blend"
rad = math.radians

# ============================================================================ kostra (metry; hledí k −y)
KOSTI = [("panev", None, (0, .165, .300), (0, .09, .310)), ("pater1", "panev", (0, .09, .310), (0, .01, .318)), ("pater2", "pater1", (0, .01, .318), (0, -.07, .318)),
         ("hrud", "pater2", (0, -.07, .318), (0, -.150, .322)), ("krk1", "hrud", (0, -.140, .322), (0, -.180, .385)), ("krk2", "krk1", (0, -.180, .385), (0, -.212, .440)),
         ("hlava", "krk2", (0, -.212, .440), (0, -.330, .470)), ("celist", "hlava", (0, -.268, .447), (0, -.355, .432)), ("snurka", "krk1", (0, -.224, .336), (0, -.228, .276))]
OCAS0, OCAS_D, OCAS_N = (0, .205, .318), .046, 8
KOSTI += [(f"ocas{i + 1}", f"ocas{i}" if i else "panev", (0, OCAS0[1] + i * OCAS_D, OCAS0[2]), (0, OCAS0[1] + (i + 1) * OCAS_D, OCAS0[2])) for i in range(OCAS_N)]
OKO, OKO_R = (.0322, -.3055, .4865), .0238
UCHO0, UCHO_D, UCHO_L = (.0400, -.236, .5165), (.60, .07, .80), .096
for s_, p_ in ((1, ".L"), (-1, ".R")):
    m_ = lambda x, y, z, s_=s_: (x * s_, y, z)
    KOSTI += [("ucho" + p_, "hlava", m_(*UCHO0), m_(*(a + b * UCHO_L for a, b in zip(UCHO0, UCHO_D)))),
              ("oko" + p_, "hlava", m_(*OKO), m_(OKO[0], OKO[1] - .03, OKO[2])), ("vicko_h" + p_, "hlava", m_(*OKO), m_(OKO[0], OKO[1] - .03, OKO[2])),
              ("vicko_d" + p_, "hlava", m_(*OKO), m_(OKO[0], OKO[1] - .03, OKO[2])),
              ("p_nad" + p_, "hrud", m_(.043, -.128, .262), m_(.048, -.090, .176)), ("p_pred" + p_, "p_nad" + p_, m_(.048, -.090, .176), m_(.048, -.118, .058)),
              ("p_tlapa" + p_, "p_pred" + p_, m_(.048, -.118, .058), m_(.048, -.150, .014)),
              ("z_stehno" + p_, "panev", m_(.042, .150, .285), m_(.054, .080, .192)), ("z_berec" + p_, "z_stehno" + p_, m_(.054, .080, .192), m_(.054, .182, .112)),
              ("z_nart" + p_, "z_berec" + p_, m_(.054, .182, .112), m_(.054, .160, .022)), ("z_tlapa" + p_, "z_nart" + p_, m_(.054, .160, .022), m_(.054, .118, .012))]
HS, TYL = 1.30, np.array([0, -.212, .440])                       # o kolik je hlava větší než u živé kočky
KRK0, KRK_S = np.array([0, -.146, .335]), np.array([0, .028, -.052])
V_HLAVE = lambda n: n.split(".")[0] in ("hlava", "celist", "ucho", "oko", "vicko_h", "vicko_d")


def pomery(P, hl):
    """Roztomilejší poměry: větší hlava, kratší krk a nohy (tlapky zůstanou). hl = co patří k hlavě."""
    P, o = np.array(P, float).reshape(-1, 3), TYL - KRK0
    hl = np.broadcast_to(hl, len(P))
    P[hl] = TYL + (P[hl] - TYL) * HS
    P += KRK_S * np.where(hl, 1, np.clip((P - KRK0) @ o / (o @ o), 0, 1) * (P[:, 1] < -.1))[:, None]
    z = P[:, 2]
    P[:, 2] = np.where(z < .04, z, np.where(z < .25, .04 + (z - .04) * .78, z - .0462))
    return P


KOSTI0 = KOSTI
KOSTI = [(n, p, *(tuple(q) for q in pomery([h, t], V_HLAVE(n)))) for n, p, h, t in KOSTI0]
HD = {n: V(h) for n, _, h, _ in KOSTI}
RODIC = {n: p for n, p, _, _ in KOSTI}
BARVY = dict(tmava="#472E22", hneda="#754F3A", svetla="#9C7459", zlata="#B88D63", skvrna="#CDA988", oprsk="#977865", nos="#513C38", ruzova="#96583F", lysina="#DDB9A8", jazyk="#E0707C", tlama="#6A2229")


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


# ============================================================================ stavba modelu
def postav():
    from zachrana_hlina import Dily, Hlina, body_na_siti, koule_sit, mrizka_sit, normaly, nrm, otoc, praminky, trubka_sit, vyhlad
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rnd = np.random.default_rng(7)
    C = {n: lin(h) for n, h in BARVY.items()}

    # ---- kostra
    a_ = bpy.data.armatures.new("ArnyH_Kostra")
    kostra = bpy.data.objects.new("ArnyH_Kostra", a_)
    bpy.context.scene.collection.objects.link(kostra)
    bpy.context.view_layer.objects.active = kostra
    bpy.ops.object.mode_set(mode="EDIT")
    for n, p, h, t in KOSTI:
        b = a_.edit_bones.new(n)
        b.head, b.tail = h, t
        if p:
            b.parent = a_.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    sousedi = {}
    for n, p, *_ in KOSTI:
        if p:
            sousedi.setdefault(n, set()).add(p)
            sousedi.setdefault(p, set()).add(n)
    sousedi["pater1"] |= {"z_stehno.L", "z_stehno.R"}
    sousedi["hrud"] |= {"krk2"}

    # ---- trup, nohy, ocas
    H = Hlina()
    H.elip((0, -.088, .284), (.056, .105, .072), "hrud", .03).elip((0, -.148, .287), (.044, .046, .060), "hrud", .03)
    H.elip((0, -.015, .290), (.055, .098, .065), "pater2", .04).elip((0, .070, .294), (.055, .088, .063), "pater1", .04)
    H.elip((0, .152, .294), (.055, .070, .066), "panev", .04).elip((0, .195, .305), (.030, .030, .034), "panev", .03)
    H.elip((.040, -.122, .262), (.026, .042, .060), "p_nad.L", .03, zrc=True)
    H.kuzel((.045, -.120, .230), (.048, -.092, .178), .030, .0235, "p_nad.L", .025, zrc=True).kuzel((.048, -.090, .176), (.048, -.116, .066), .0235, .0155, "p_pred.L", .012, zrc=True)
    H.elip((.040, .140, .240), (.034, .063, .071), "z_stehno.L", .03, R=otoc(-18), zrc=True).kuzel((.050, .105, .215), (.054, .082, .192), .034, .026, "z_stehno.L", .02, zrc=True)
    H.kuzel((.054, .084, .190), (.054, .178, .116), .0265, .0160, "z_berec.L", .015, zrc=True).kuzel((.054, .182, .112), (.054, .162, .030), .0160, .0150, "z_nart.L", .010, zrc=True)
    for j, x, y in (("p_tlapa", .048, -.136), ("z_tlapa", .054, .142)):
        H.elip((x, y, .0205), (.0230, .031, .0195), j + ".L", .014, zrc=True)
        H.kuzel((x, y + .018, .060 if j[0] == "p" else .028), (x, y + .004, .024), .0135, .0150, j + ".L", .012, zrc=True)
        for i, dx in enumerate((-.0150, -.0050, .0050, .0150)):  # prsty
            H.elip((x + dx, y - .027 - (.005 if i in (1, 2) else 0), .0140), (.0076, .0135, .0118), j + ".L", .004, zrc=True)
    H.kuzel((0, -.140, .312), (0, -.182, .385), .052, .049, "krk1", .035).kuzel((0, -.182, .385), (0, -.222, .460), .049, .051, "krk2", .02)
    r_oc = np.interp(np.arange(OCAS_N + 1), [0, 1, 3, 8], [.0225, .0185, .0165, .0115])
    for i in range(OCAS_N):
        a, b = KOSTI0[9 + i][2:4]
        H.kuzel(a, b, r_oc[i], r_oc[i + 1], f"ocas{i + 1}", .012 if i else .03)
    P, Q = H.sit((-.10, -.29, -.004), (.10, .60, .50), .0036)
    P = vyhlad(P, Q, 2)
    W = H.vahy(P, sousedi, .011)

    # ---- hlava (jemnější síť) a čelist zvlášť
    G = Hlina()
    G.elip((0, -.250, .491), (.062, .058, .051), "hlava").elip((0, -.284, .503), (.051, .046, .034), "hlava", .03).elip((.0360, -.280, .4630), (.033, .041, .033), "hlava", .025, zrc=True)
    G.elip((0, -.324, .4650), (.0290, .036, .0200), "hlava", .03).kuzel((0, -.290, .508), (0, -.3430, .4790), .0225, .0135, "hlava", .024)
    G.elip((.0150, -.3410, .4590), (.0172, .0190, .0130), "hlava", .0055, zrc=True)
    G.elip((.0325, -.2965, .5120), (.022, .016, .0070), "hlava", .014, zrc=True)
    G.elip(OKO, (OKO_R * .98,) * 3, "hlava", .006, minus=True, zrc=True)
    G.elip((0, -.308, .4425), (.0215, .041, .0075), "hlava", .004, minus=True)
    # úsměv je jen měkký záhyb v srsti: od čumáčku dolů a do obou koutků nahoru
    yy = np.arange(.002, .050, .0003)
    nahmat = lambda x, be: (lambda o, sm: o + sm * yy[(G.pole((o + sm * yy[:, None]).astype(np.float32)) > 0).argmax()])(np.array([x, -.341, .4590]), np.array([0, -math.cos(rad(be)), -math.sin(rad(be))]))
    usmev = [[nahmat(s * .0002, q) for q in (-16, 0, 18)] + [nahmat(s * x, be) for x, be in ((.0025, 32), (.0060, 42), (.0105, 45), (.0150, 40), (.0195, 27), (.0235, 8), (.0262, -14))] for s in (1, -1)]
    for B in usmev:
        for i in range(len(B) - 1):
            G.kuzel(B[i], B[i + 1], .0015, .0015, "hlava", .0025, minus=True)
    usmev = np.array([a + (b - a) * q for B in usmev for a, b in zip(B, B[1:]) for q in (0, .33, .66)])
    Ph, Qh = G.sit((-.085, -.41, .415), (.085, -.18, .555), .0021)
    Ph = vyhlad(Ph, Qh, 2)
    J = Hlina()
    J.elip((0, -.294, .4400), (.0260, .047, .0115), "celist").elip((0, -.3290, .4380), (.0150, .0150, .0095), "celist", .012).elip((.020, -.266, .4430), (.013, .026, .011), "celist", .015, zrc=True)
    J.elip((0, -.308, .4512), (.0190, .034, .0085), "celist", .004, minus=True)
    Pj, Qj = J.sit((-.045, -.370, .42), (.045, -.23, .462), .0019)
    Pj = vyhlad(Pj, Qj, 2)

    # ---- barvy podle místa na těle
    def smes(a, b, w):
        w = np.clip(w, 0, 1)[:, None]
        return a * (1 - w) + b * w

    gauss = lambda q, c, r: np.exp(-(((q - np.asarray(c)) / np.asarray(r)) ** 2).sum(1))

    def barva(p, hlava=False):
        q = np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1)
        c = np.broadcast_to(C["hneda"], (len(p), 3))
        if not hlava:
            c = smes(c, C["zlata"], .75 * np.clip((.268 - p[:, 2]) / .05, 0, 1) * (np.abs(p[:, 1]) < .16) * np.clip((.045 - q[:, 0]) / .02, 0, 1))        # zlatavé bříško a vnitřek nohou
            c = smes(c, C["svetla"], .45 * np.clip((.24 - p[:, 2]) / .08, 0, 1))
            c = smes(c, C["skvrna"], .65 * gauss(p, (0, -.200, .292), (.017, .030, .020)))                                                                # světlá skvrnka na hrudi
            pr = .5 + .5 * np.sin(p[:, 2] * 260 + 3 * np.sin(p[:, 1] * 40))
            c = smes(c, C["tmava"], .32 * pr * np.clip((.20 - p[:, 2]) / .03, 0, 1) * np.clip((p[:, 2] - .05) / .02, 0, 1))                                # sotva znatelné proužky na nohou
            c = smes(c, C["tmava"], np.clip((.045 - p[:, 2]) / .035, 0, 1) * .55)
            oc = np.clip((p[:, 1] - .24) / .05, 0, 1)
            c = smes(c, C["tmava"], oc * (.12 + .24 * (np.sin(p[:, 1] * 130) > .2)) + np.clip((p[:, 1] - .44) / .10, 0, 1) * .5)                         # kroužky na ocase a tmavá špička
            c = smes(c, C["tmava"], .25 * np.clip((p[:, 2] - .335) / .03, 0, 1) * (p[:, 1] > -.12) * (p[:, 1] < .2))
        else:
            c = smes(c, C["oprsk"], .80 * np.exp(-((p[:, 1] + .335) / .034) ** 2) * np.clip((.492 - p[:, 2]) / .02, 0, 1))
            c = smes(c, C["svetla"], .75 * gauss(q, (.036, -.318, .4590), (.017, .03, .013)))                                                       # světlé tváře pod očima
            c = smes(c, C["svetla"], .60 * gauss(q, (.010, -.300, .5200), (.010, .03, .016)))                                                       # světlejší čelo mezi obočím
            c = smes(c, C["tmava"], .45 * gauss(q, (.0215, -.30, .5230), (.0042, .05, .020)))                                                        # dva tmavší proužky na čele
            c = smes(c, C["tmava"], .60 * np.exp(-(np.linalg.norm(p[:, None] - usmev[None], axis=2).min(1) / .0036) ** 2))                         # záhyb úsměvu je jen o něco tmavší hnědá
            r = np.linalg.norm(q - np.array(OKO), axis=1)
            c = smes(c, C["skvrna"], .42 * np.exp(-((r - .0360) / .0050) ** 2))                                                                    # světlé kroužky kolem očí
            c = smes(c, C["tmava"] * .7, .95 * np.clip((.0300 - r) / .004, 0, 1))                                                                    # tmavé linky
        return c
    D = Dily()
    KUZE, SRST, OCI, LESK, SNURA, VOUS, UCHO = range(7)
    D.pridej(P, Q, KUZE, barva(P) * .85, W)
    nos = lambda p: (p[:, 1] < -.3500) & (p[:, 2] > .4640) & (p[:, 2] < .4800) & (np.abs(p[:, 0]) < .0040 + np.clip((p[:, 2] - .4640) / .0105, 0, 1) * .0075)
    ustni = lambda p: (np.linalg.norm((p - np.array([0, -.308, .4425])) / np.array([.0225, .0425, .0085]), axis=1) < 1.02) & (np.abs(p[:, 0]) < .023)
    b = barva(Ph, True) * .86
    b[nos(Ph)] = C["nos"]
    b[ustni(Ph)] = C["tlama"]
    D.pridej(Ph, Qh, KUZE, b, "hlava")
    L_ = Hlina()                                               # lesklý čumáček
    L_.elip((0, -.3585, .4745), (.0112, .0074, .0052), "hlava").elip((0, -.3600, .4692), (.0050, .0062, .0056), "hlava", .006)
    L_.elip((.0062, -.3665, .4722), (.0026, .0036, .0015), "hlava", .0015, minus=True, zrc=True)
    q, w = L_.sit((-.016, -.375, .458), (.016, -.345, .485), .0009)
    D.pridej(vyhlad(q, w, 2), w, LESK, C["nos"], "hlava")
    b = smes(np.broadcast_to(C["oprsk"], Pj.shape) * .7, C["tlama"], (np.linalg.norm((Pj - np.array([0, -.308, .4512])) / np.array([.0205, .0355, .0098]), axis=1) < 1.03) * 1.)
    D.pridej(Pj, Qj, KUZE, b, "celist")
    q, w = koule_sit((0, -.270, .4465), (.0250, .036, .0120))
    D.pridej(q, w, KUZE, C["tlama"] * .45, "hlava")                # tma v krku
    # jazyk a zoubky
    B = np.array([(0, -.262, .4440), (0, -.281, .4450), (0, -.300, .4458), (0, -.319, .4462), (0, -.332, .4458), (0, -.3390, .4445)])
    T, w = trubka_sit(B, [.010, .0115, .0120, .0112, .0085, .0030], 12)
    T[:, 2] = (T[:, 2] - .4450) * .32 + .4450 - .0022 * np.exp(-(T[:, 0] / .0025) ** 2)
    D.pridej(T, w, KUZE, C["jazyk"], "celist")
    for z, y, x, r, d, strany in ((.4505, -.3500, .0120, .0029, -.0125, (1,)), (.4455, -.3420, .0092, .0022, .0085, (1, -1))):      # horní pravý špičák mu chybí
        for s in strany:
            T, w = trubka_sit([(s * x, y, z), (s * x * 1.02, y - .0008, z + d * .55), (s * x * .98, y + .0004, z + d)], [r, r * .72, .0003], 8)
            D.pridej(T, w, LESK, (.95, .91, .80), "hlava" if d < 0 else "celist")
    # ---- oči: koule s duhovkou počítanou ze souřadnic, víčka jako skořápky, odlesky
    for s, p_ in ((1, ".L"), (-1, ".R")):
        c = np.array((OKO[0] * s, *OKO[1:]))
        P0, w = koule_sit((0, 0, 0), OKO_R, 28, 20)
        osa = otoc(3, 0, 11 * s)                               # oči míří mírně do stran
        D.pridej(P0 @ osa.T + c, w, OCI, (1, 1, 1), "oko" + p_, Oko=P0 / OKO_R)
        for hor, jm in ((1, "vicko_h"), (-1, "vicko_d")):
            nu, nv = 25, 14
            u = np.linspace(-1, 1, nu)[:, None]
            v = np.linspace(0, 1, nv)[None, :]
            uh = rad(90) * u                                     # podél oka zevnitř ven
            kraj = (45 if hor > 0 else 47) * np.sqrt(np.maximum(1 - np.abs(u) ** 2.4, 0)) - (3 if hor > 0 else 1)
            el = np.radians(kraj + ((168 if hor > 0 else 140) - kraj) * v ** 1.5)
            rr = OKO_R * (1.075 + .05 * np.sin(np.pi * np.minimum(v * 4, 1)) * (v < .25)) - .03 * OKO_R * np.clip((v - .5) / .3, 0, 1)
            X = np.stack(np.broadcast_arrays(rr * np.sin(uh), -rr * np.cos(uh) * np.cos(el), hor * rr * np.cos(uh) * np.sin(el)), -1)
            X = np.moveaxis(X, 0, 0)
            T, w = mrizka_sit(X)
            T = T @ otoc(0, (-13 if hor > 0 else -13) * s, 0).T @ osa.T + c
            bb = smes(np.broadcast_to(C["tmava"] * .28, (nu * nv, 3)), C["hneda"] * .80, (np.tile(v.ravel(), nu) - .17) / .28)
            D.pridej(T, w if hor * 1 > 0 else [q[::-1] for q in w], KUZE, bb, jm + p_)

    # ---- uši: zahnuté listy s růžovým vnitřkem; na pravém uchu lysinka jako na fotce
    nu, nv = 21, 26
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
    d = nrm(np.array(UCHO_D))
    nf = np.array([.30, -.95, -.05])
    nf = nrm(nf - d * (nf @ d))
    sm = np.cross(nf, d)
    sir = np.where(v < .38, .0295 + .0035 * np.sin(np.clip(v / .38, 0, 1) * np.pi / 2), .0330 * np.maximum(1 - (np.maximum(v - .38, 0) / .62) ** 2.35, 0) ** .56)
    al = np.radians(np.interp(v, [0, .25, 1], [96, 60, 30]))
    hl_ = sir / np.sin(np.minimum(al, np.pi / 2)) * (1 - np.cos(al * np.abs(u)))
    X0 = np.array(UCHO0) + d * (v * UCHO_L)[..., None] + sm * (sir * np.sin(al * u) / np.sin(np.minimum(al, np.pi / 2)))[..., None] + nf * (hl_ - .010 * (1 - v))[..., None] + nf * (-.016 * v ** 2)[..., None]
    for s, p_ in ((1, ".L"), (-1, ".R")):
        X = X0 * np.array([s, 1, 1])
        vn, w = mrizka_sit(X)
        N = normaly(vn, w)
        if (N * (nf * np.array([s, 1, 1]))).sum() < 0:
            w, N = [q[::-1] for q in w], -N
        uu, vv = u.ravel(), v.ravel()
        ok = np.clip((np.abs(uu) - .70) / .22, 0, 1) + np.clip((vv - .80) / .16, 0, 1)
        c = smes(np.broadcast_to(C["ruzova"], vn.shape), C["hneda"], ok)
        c = smes(c, C["tlama"] * .9, .75 * np.clip((.24 - vv) / .2, 0, 1) * np.clip(1.1 - np.abs(uu), 0, 1))
        lys = np.full(len(vn), 9.)
        if s < 0:                                              # lysinka s roztřepeným okrajem
            lys = np.hypot((uu - .06) / .46, (vv - .60) / .25) + .17 * np.sin(uu * 11 + vv * 7) + .13 * np.sin(vv * 31 - uu * 5)
            c = smes(c, C["lysina"], np.clip((1.02 - lys) / .10, 0, 1))
        D.pridej(vn + N * .0002, w, UCHO, c, "ucho" + p_)
        ven = vn - N * .0026
        D.pridej(ven, [q[::-1] for q in w], UCHO, smes(np.broadcast_to(C["hneda"] * .8, vn.shape), C["tmava"], vv * .7), "ucho" + p_)
        okraj = [i * nu for i in range(nv)] + [(nv - 1) * nu + j for j in range(1, nu)] + [i * nu + nu - 1 for i in range(nv - 2, -1, -1)]
        T, w2 = trubka_sit(vn[okraj] - N[okraj] * .0012, .0021, 6)
        D.pridej(T, w2, KUZE, C["tmava"], "ucho" + p_)
        # hladká srst na rubu, kratičká uvnitř (kromě lysinky) a světlé chloupky u kořene
        dd, zz = d * np.array([s, 1, 1]), np.array([s, 1, 1])
        for lic, roz, dl, si in ((0, .0034, .0095, .0024), (1, .0030, .0060, .0015)):
            sit_ = w if lic else [q[::-1] for q in w]
            pb, tri, wt = body_na_siti(vn if lic else ven, sit_, roz, rnd)
            ub, vb, lb = ((h[tri] * wt).sum(1) for h in (uu, vv, lys))
            if lic:
                z_ = (lb > 1.06) & (vb > .16)
                pb, tri, wt, ub, vb = pb[z_], tri[z_], wt[z_], ub[z_], vb[z_]
            nn = nrm(((N if lic else -N)[tri] * wt[..., None]).sum(1))
            kr = np.clip((1 - np.abs(ub)) / .30, 0, 1) * np.clip((1.02 - vb) / .16, 0, 1)     # u rubu se srst zkracuje a stáčí po okraji
            sm_u = dd + (np.sign(ub) * -np.maximum(vb - .35, 0) * 1.3)[:, None] * sm * zz * (1 if s > 0 else 1)
            T, w2, kt, ks = praminky(pb, nn, sm_u, dl * (.40 + .60 * kr), si, .06, rnd, .10)
            ct = smes(np.broadcast_to(C["hneda"] if not lic else C["ruzova"], pb.shape), C["tmava"], vb * .55) * rnd.uniform(.85, 1.18, (len(pb), 1))
            D.pridej(T, w2, SRST if not lic else UCHO, ct[kt] * (.82 + .26 * ks[:, None]), "ucho" + p_, Pram=np.stack((rnd.random(len(pb))[kt], nn[kt][:, 2] * (1 - lic), ks), 1), Hlad=nn[kt])
        i = rnd.choice(np.nonzero((vv < .22) & (np.abs(uu) > .10))[0], 160)
        T, w2, kt, ks = praminky(vn[i], N[i], np.broadcast_to(dd, vn[i].shape), .012, .0012, .12, rnd, .16)
        D.pridej(T, w2, SRST, np.broadcast_to(C["svetla"], (len(T), 3)) * (.85 + .30 * ks[:, None]), "ucho" + p_, Pram=np.stack((rnd.random(len(i))[kt], np.zeros(len(T)), ks), 1), Hlad=N[i][kt])

    # ---- červená šňůrka: dva spletené prameny, uzel a dva konce
    kruh = np.linspace(0, 2 * np.pi, 121)[:-1]
    ax = nrm(np.array([0, -.42, .907]))                          # rovina šňůrky je šikmo kolem krku
    e1, e2, st = np.array([1., 0, 0]), np.cross(ax, np.array([1., 0, 0])), np.array([0, -.168, .366])
    sm_ = np.cos(kruh)[:, None] * e1 + np.sin(kruh)[:, None] * e2
    rr = np.arange(.02, .12, .0005)
    d_ = np.stack([H.pole((st + sm_ * q).astype(np.float32)) for q in rr], 1)
    ob = rr[(d_ > 0).argmax(1)]
    ob = np.mean([np.roll(ob, i) for i in range(-5, 6)], 0) + .0092
    m = st + sm_ * ob[:, None]
    for f in (0, np.pi):
        a_ = kruh * 17 + f
        T, w = trubka_sit(m + .0040 * (np.cos(a_)[:, None] * sm_ + np.sin(a_)[:, None] * ax), .0056, 8, True)
        D.pridej(T, w, SNURA, lin("#D3201F"), "krk1")
    uz = m[m[:, 1].argmin()] + np.array([0, -.004, -.003])
    q, w = koule_sit(uz, (.0130, .0110, .0120), 16, 10)
    D.pridej(q, w, SNURA, lin("#C21A1C"), "krk1")
    for s in (1, -1):
        B = uz + np.array([(0, -.004, -.004), (s * .006, -.008, -.014), (s * .0095, -.008, -.030), (s * .0110, -.006, -.046), (s * .0125, -.005, -.058)])
        T, w = trubka_sit(B, [.0052, .0055, .0052, .0054, .0072], 8)
        D.pridej(T, w, SNURA, lin("#D3201F"), "snurka")

    # ---- srst
    def tok(p, w, kosti):
        """Směr srsti: podle kosti, ke které místo patří."""
        SM = dict(panev=(0, 1, -.25), pater1=(0, 1, -.15), pater2=(0, 1, -.15), hrud=(0, 1, -.35), krk1=(0, .55, -.83), krk2=(0, .50, -.86), hlava=(0, 1, 0), celist=(0, 1, -.2))
        S = np.zeros_like(p)
        for i, j in enumerate(kosti):
            z = SM.get(j) or (tuple(np.array(KOSTI[[q[0] for q in KOSTI].index(j)][3]) - np.array(KOSTI[[q[0] for q in KOSTI].index(j)][2])))
            S += w[:, i:i + 1] * nrm(np.array(z, float))
        return nrm(S)

    def osrsti(P, Q, W, roz, delka, sirka, zved, hust, barv, tokf, jas=1.):
        N = normaly(P, Q)
        pb, tri, wt = body_na_siti(P, Q, roz, rnd, hust)
        nn = nrm((N[tri] * wt[..., None]).sum(1))
        wb = (W[1][tri] * wt[..., None]).sum(1)
        T, w2, kt, ks = praminky(pb, nn, tokf(pb, wb), delka(pb), sirka(pb), zved(pb), rnd, .15)
        c = barv(pb) * rnd.uniform(.90, 1.12, (len(pb), 1)) * jas
        D.pridej(T, w2, SRST, c[kt] * (.87 + .19 * ks[:, None]), (W[0], wb[kt]), Pram=np.stack((rnd.random(len(pb))[kt], nn[kt][:, 2], ks), 1), Hlad=nn[kt])
        return len(pb)
    cis = lambda p: np.clip((p[:, 2] - .03) / .10, 0, 1)
    n1 = osrsti(P, Q, W, .0038, lambda p: .0065 + .0080 * cis(p) * np.clip((p[:, 2] - .10) / .12, .35, 1) - .002 * (p[:, 1] > .24), lambda p: .0017 + .0010 * cis(p), lambda p: .07 + .04 * cis(p),
                lambda p: np.where(p[:, 2] < .008, .1, 1.) * np.where((p[:, 1] < -.225) & (p[:, 2] > .43), .25, 1) * (np.linalg.norm(p[:, None] - m[None, ::3], axis=2).min(1) > .0085), barva, lambda p, w: tok(p, w, W[0]))
    ceni = np.array([0, -.372, .468])
    volno = lambda p: (np.linalg.norm(p[:, None] - usmev[None], axis=2).min(1) > .0023) * (np.linalg.norm(p - np.array([.0120, -.3530, .4460]), axis=1) > .0040) * (~nos(p)) * (~ustni(p)) * (np.linalg.norm(np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1) - np.array(OKO), axis=1) > .0272) * np.where((p[:, 1] > -.235) & (p[:, 2] < .46), .3, 1)
    u_oka = lambda p: np.clip((np.linalg.norm(np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1) - np.array(OKO), axis=1) - .020) / .030, .35, 1)
    u_nosu = lambda p: np.clip(np.linalg.norm(p - ceni, axis=1) / .085, .25, 1)
    n2 = osrsti(Ph, Qh, (["hlava"], np.ones((len(Ph), 1))), .0028, lambda p: .0110 * u_nosu(p) * u_oka(p), lambda p: .0010 + .0010 * u_nosu(p), lambda p: .05 + .05 * u_nosu(p), volno, lambda p: barva(p, True), lambda p, w: nrm(p - ceni))
    ven_j = lambda p: (np.linalg.norm((p - np.array([0, -.308, .4512])) / np.array([.0205, .0355, .0098]), axis=1) > 1.05) * 1.
    n3 = osrsti(Pj, Qj, (["celist"], np.ones((len(Pj), 1))), .0028, lambda p: .0095 * u_nosu(p), lambda p: .0010 + .0010 * u_nosu(p), lambda p: np.full(len(p), .08), ven_j, lambda p: np.broadcast_to(C["oprsk"], p.shape), lambda p, w: nrm(p - ceni))

    # ---- vousky a obočí
    for s in (1, -1):
        for i in range(7):
            z, y = .4600 - .0036 * (i % 3), -.345 + .0052 * (i // 2)
            L = rnd.uniform(.060, .085)
            smer = nrm(np.array([s * 1., -.10 + .16 * (i // 2) * .5, .18 - .16 * (i % 3)]))
            t = np.linspace(0, 1, 7)[:, None]
            B = np.array([s * .0280, y, z]) + smer * L * t + np.array([0, .012, -.024]) * t ** 2
            T, w = trubka_sit(B, np.linspace(.00055, .00015, 7), 5)
            D.pridej(T, w, VOUS, (.86, .82, .76), "hlava")
        for i in range(3):
            t = np.linspace(0, 1, 6)[:, None]
            B = np.array([s * (.031 + .004 * i), -.306, .5215]) + nrm(np.array([s * (.25 + .25 * i), -.35, 1.])) * .036 * t + np.array([s * .004, .012, -.010]) * t ** 2
            T, w = trubka_sit(B, np.linspace(.00045, .00014, 6), 5)
            D.pridej(T, w, VOUS, (.80, .75, .69), "hlava")

    M_ = [materialy(n) for n in ("KocKuze", "KocSrst", "KocOko", "KocLesk", "KocSnura", "KocVous", "KocUcho")]
    zaber = np.zeros(D.n, bool)
    for j, L_ in D.W.items():
        if V_HLAVE(j):
            for i, _ in L_:
                zaber[i] = True
    P = np.concatenate(D.P)
    D.P = [pomery(P, zaber)]
    o = D.hotovo("ArnyH", M_, kostra)
    print("KOCKA vrcholů", len(o.data.vertices), "plošek", len(o.data.polygons), "pramínků", n1 + n2 + n3)
    kol = bpy.data.collections.new("ArnyH")
    bpy.context.scene.collection.children.link(kol)
    for q in (kostra, o):
        bpy.context.scene.collection.objects.unlink(q)
        kol.objects.link(q)
    os.makedirs(os.path.dirname(SOUBOR), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=SOUBOR, compress=True)


def materialy(jm):
    """Materiály kocoura; barvu nesou vrcholy, sníh v srsti a zornice řídí vlastnosti objektu."""
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    vst = lambda n: b.inputs[n]
    vl = lambda jm, typ="GEOMETRY": (lambda n: (setattr(n, "attribute_name", jm), setattr(n, "attribute_type", typ), n)[2])(N.new("ShaderNodeAttribute"))

    def mat(op, a, b_=0., c=0.):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for s, q in zip(n.inputs, (a, b_, c)):
            if isinstance(q, bpy.types.NodeSocket):
                L.new(q, s)
            else:
                s.default_value = q
        return n.outputs[0]

    def mix(f, a, b_):
        n = N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for s, q in zip((n.inputs[0], n.inputs[6], n.inputs[7]), (f, a, b_)):
            if isinstance(q, bpy.types.NodeSocket):
                L.new(q, s)
            else:
                s.default_value = q
        return n.outputs[2]
    if jm == "KocOko":
        o = vl("Oko")
        x = N.new("ShaderNodeSeparateXYZ")
        L.new(o.outputs["Vector"], x.inputs[0])
        r = mat("SQRT", mat("ADD", mat("MULTIPLY", x.outputs[0], x.outputs[0]), mat("MULTIPLY", x.outputs[2], x.outputs[2])))
        z = vl("zornice", "OBJECT").outputs["Fac"]
        sirka = mat("MULTIPLY_ADD", z, .50, .13)                  # zornice: štěrbina → velká kulatá
        vyska = mat("MULTIPLY_ADD", z, .16, .47)
        e = mat("SQRT", mat("ADD", mat("POWER", mat("DIVIDE", x.outputs[0], sirka), 2.), mat("POWER", mat("DIVIDE", x.outputs[2], vyska), 2.)))
        duh = mix(mat("SMOOTH_MIN", mat("DIVIDE", r, .80), 1., .05), (*lin("#C3D3AE"), 1), (*lin("#7C9A7C"), 1))
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 9
        L.new(o.outputs["Vector"], n.inputs["Vector"])
        duh = mix(mat("MULTIPLY", n.outputs[0], .5), duh, (*lin("#A5BB92"), 1))
        kr = lambda q, a, b_: (lambda n: (setattr(n, "interpolation_type", "SMOOTHSTEP"), L.new(q, n.inputs[0]), setattr(n.inputs[1], "default_value", a), setattr(n.inputs[2], "default_value", b_), n.outputs[0])[4])(N.new("ShaderNodeMapRange"))
        c = mix(kr(r, .74, .80), duh, (*lin("#2A2115"), 1))
        c = mix(kr(e, 1.06, .94), c, (.004, .004, .006, 1))
        L.new(c, vst("Base Color"))
        vst("Roughness").default_value = .20
        vst("Specular IOR Level").default_value = .7
        # stálý odlesk vlevo nahoře a menší vpravo dole
        od = mat("ADD", mat("LESS_THAN", mat("SQRT", mat("ADD", mat("POWER", mat("ADD", x.outputs[0], .20), 2.), mat("POWER", mat("SUBTRACT", x.outputs[2], .30), 2.))), .155),
                 mat("MULTIPLY", mat("LESS_THAN", mat("SQRT", mat("ADD", mat("POWER", mat("SUBTRACT", x.outputs[0], .24), 2.), mat("POWER", mat("ADD", x.outputs[2], .24), 2.))), .070), .55))
        vst("Emission Color").default_value = (1, 1, 1, 1)
        L.new(mat("MULTIPLY", od, vl("lesk", "OBJECT").outputs["Fac"]), vst("Emission Strength"))
        return m
    c = vl("Barva").outputs["Color"]
    if jm in ("KocKuze", "KocSrst", "KocUcho"):                     # odstín celé kočky (sourozenci mají jiné barvy)
        n = N.new("ShaderNodeVectorMath")
        n.operation = "MULTIPLY"
        L.new(c, n.inputs[0])
        L.new(vl("odstin", "OBJECT").outputs["Vector"], n.inputs[1])
        c = n.outputs[0]
    if jm == "KocSnura":                                            # snura = 0 → bez červené šňůrky
        L.new(vl("snura", "OBJECT").outputs["Fac"], vst("Alpha"))
    vst("Roughness").default_value = {"KocKuze": .55, "KocSrst": .48, "KocLesk": .25, "KocSnura": .75, "KocVous": .4, "KocUcho": .6}[jm]
    vst("Specular IOR Level").default_value = {"KocSrst": .45, "KocSnura": .2}.get(jm, .4)
    if jm == "KocSrst":                                             # sníh v srsti: shluky shora, řízené vlastností „snih“
        p = N.new("ShaderNodeSeparateXYZ")
        L.new(vl("Pram").outputs["Vector"], p.inputs[0])
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 23
        q = N.new("ShaderNodeTexCoord")
        L.new(q.outputs["Generated"], n.inputs["Vector"])
        f = mat("ADD", mat("MULTIPLY", n.outputs[0], 1.15), mat("MULTIPLY", p.outputs[0], .22))
        f = mat("ADD", f, mat("MULTIPLY", p.outputs[1], .28))
        f = mat("GREATER_THAN", f, mat("SUBTRACT", 1.55, mat("MULTIPLY", vl("snih", "OBJECT").outputs["Fac"], .75)))
        c = mix(f, c, (.88, .92, .98, 1))
        vst("Sheen Weight").default_value = .12
        vst("Sheen Roughness").default_value = .4
    L.new(c, vst("Base Color"))
    if jm == "KocUcho":                                             # uši proti slunci prosvítají
        t = N.new("ShaderNodeBsdfTranslucent")
        L.new(mix(.55, c, (*lin("#E2603C"), 1)), t.inputs[0])
        s = N.new("ShaderNodeMixShader")
        s.inputs[0].default_value = .30
        out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
        L.new(b.outputs[0], s.inputs[1])
        L.new(t.outputs[0], s.inputs[2])
        L.new(s.outputs[0], out.inputs[0])
    return m


# ============================================================================ póza
Rx, Ry, Rz = (lambda a, i=i: Matrix.Rotation(rad(a), 3, i) for i in "XYZ")


def baze(d, n_):
    d = d.normalized()
    n_ = n_ - d * n_.dot(d)
    n_ = n_.normalized() if n_.length > 1e-6 else d.orthogonal().normalized()
    return Matrix((d, n_, d.cross(n_))).transposed()


def dve_kosti(root, cil, l1, l2, pol):
    d = cil - root
    L = max(min(d.length, (l1 + l2) * .998), abs(l1 - l2) * 1.05)
    d.normalize()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    pp = pol - d * pol.dot(d)
    pp = pp.normalized() if pp.length > 1e-6 else d.orthogonal().normalized()
    return root + d * a + pp * math.sqrt(max(0, l1 * l1 - a * a)), root + d * L


CHODIDLO = {"P.L": V((.048, -.140, 0)), "P.R": V((-.048, -.140, 0)), "Z.L": V((.054, .140, 0)), "Z.R": V((-.054, .140, 0))}


class Kocka:
    def __init__(self, kopie=None):
        if "ArnyH" not in bpy.data.collections:
            with bpy.data.libraries.load(SOUBOR) as (a, b):
                b.collections = ["ArnyH"]
            bpy.context.scene.collection.children.link(bpy.data.collections["ArnyH"])
        self.arm, self.body = bpy.data.objects["ArnyH_Kostra"], bpy.data.objects["ArnyH"]
        if kopie:
            self.arm, self.body = self.arm.copy(), self.body.copy()
            self.arm.name, self.body.name = f"ArnyH_Kostra_{kopie}", f"ArnyH_{kopie}"
            for o in (self.arm, self.body):
                bpy.context.scene.collection.objects.link(o)
            self.body.parent, self.body.modifiers["Armature"].object = self.arm, self.arm
        self.P = self.arm.pose.bones
        self.rest = {b.name: b.matrix_local.to_3x3() for b in self.arm.data.bones}
        for b in self.P:
            b.rotation_mode = "QUATERNION"
        for n, h in (("snih", 0.), ("zornice", .75), ("lesk", 1.), ("snura", 1.), ("odstin", (1., 1., 1.))):
            self.body[n] = h
        self.mer = {}

    def poza(self, kde=(0, 0, 0), yaw=0, pitch=0, roll=0, mer=1., panev=(0, 0, 0), panev_r=(0, 0, 0), hrbet=0, bok=0, vrt=0, krk=(0, 0, 0), hl=(0, 0, 0), look=None, nohy=None, svet=None,
             ocas=(35, 12), ocas_b=(0, 0), usi=(0, 0), vicka=0., prim=0., tlama=0., pohled=(0, 0), snurka=(0, 0), narty=None, hlava_mer=1., videt=True):
        """kde = místo na zemi, yaw/pitch/roll celého těla; panev = posun pánve, panev_r = její (náklon, náklon do strany, otočení);
        hrbet = prohnutí páteře (+ dolů vpředu), bok a vrt do strany; nohy = {"P.L": (x, y, z[, náklon tlapky])} v prostoru těla, svet = totéž ve světě;
        ocas = (zdvih u kořene, stočení na článek), ocas_b = do strany stejně; prim = přivřené oči zespodu i shora."""
        for o in (self.body,):
            o.hide_render = o.hide_viewport = not videt
        if not videt:
            return
        M, K0 = Rz(yaw) @ Rx(pitch) @ Ry(roll), V(kde)
        G, pos = {}, {}
        G["panev"] = M @ Rz(panev_r[2]) @ Rx(panev_r[0]) @ Ry(panev_r[1])
        pos["panev"] = K0 + M @ ((HD["panev"] + V(panev)) * mer)

        def dej(b, r):
            p = RODIC[b]
            pos[b] = pos[p] + G[p] @ ((HD[b] - HD[p]) * mer)
            G[b] = G[p] @ r
        for b in ("pater1", "pater2", "hrud"):
            dej(b, Rx(hrbet / 3) @ Rz(bok / 3) @ Ry(vrt / 3))
        for b in ("krk1", "krk2"):
            dej(b, Rz(krk[0] / 2) @ Rx(krk[1] / 2) @ Ry(krk[2] / 2))
        dej("hlava", Rz(hl[0]) @ Rx(hl[1]) @ Ry(hl[2]))
        if look is not None:                                   # hlava míří na bod ve světě, krk pomůže
            for w in (.45, 1.):
                c = pos["hlava"] + G["hlava"] @ (V((0, -.07, .045)) * mer)
                f = (V(look) - c).normalized()
                q = (G["hlava"] @ V((0, -.966, -.259 + .22))).normalized().rotation_difference(f)
                if w < 1:
                    e = q.to_euler()
                    q2 = q.slerp(q, 1).copy()
                    q2.w, ang = q.w, 2 * math.acos(max(-1, min(1, q.w)))
                    R = Matrix.Rotation(min(ang, rad(70)) * w * .5, 3, q.axis) if ang > 1e-5 else Matrix.Identity(3)
                    for b in ("krk1", "krk2"):
                        p = RODIC[b]
                        pos[b] = pos[p] + G[p] @ ((HD[b] - HD[p]) * mer)
                        G[b] = R @ G[b]
                    pos["hlava"] = pos["krk2"] + G["krk2"] @ ((HD["hlava"] - HD["krk2"]) * mer)
                    G["hlava"] = R @ R @ G["hlava"]
                else:
                    G["hlava"] = q.to_matrix() @ G["hlava"]
        dej("celist", Rx(tlama * 34 - 2.6))
        dej("snurka", Rx(snurka[0]) @ Ry(snurka[1]))
        for i in range(OCAS_N):
            b = f"ocas{i + 1}"
            r = Rx(ocas[0] if i == 0 else (ocas[1] if not hasattr(ocas[1], "__call__") else ocas[1](i))) @ Rz(ocas_b[0] if i == 0 else (ocas_b[1] if not hasattr(ocas_b[1], "__call__") else ocas_b[1](i)))
            dej(b, r)
        for s, sg in ((".L", 1), (".R", -1)):
            u = usi if not isinstance(usi, dict) else usi[s]
            dej("ucho" + s, Rx(-u[0]) @ Ry(sg * u[1]) @ Rz(sg * u[0] * .5))
            dej("oko" + s, Rz(pohled[0]) @ Rx(pohled[1]))
            v = vicka if not isinstance(vicka, dict) else vicka[s]
            osa = (Rz(11 * sg) @ Ry(-13 * sg)) @ V((1, 0, 0))
            dej("vicko_h" + s, Matrix.Rotation(rad(min(62, v * 62 + prim * 18)), 3, osa))
            dej("vicko_d" + s, Matrix.Rotation(rad(-min(38, v * 38 + prim * 20)), 3, osa))
            for z, kor, (a, b_, c) in (("P" + s, "hrud", ("p_nad", "p_pred", "p_tlapa")), ("Z" + s, "panev", ("z_stehno", "z_berec", "z_nart"))):
                a, b_, c = a + s, b_ + s, c + s
                q = (nohy or {}).get(z)
                T = K0 + M @ (V(q[:3]) * mer) if q is not None else K0 + M @ (CHODIDLO[z] * mer)
                nk = q[3] if q is not None and len(q) > 3 else 0
                if svet and z in svet:
                    T, nk = V(svet[z][:3]), svet[z][3] if len(svet[z]) > 3 else 0
                Y = Rz(yaw) @ Rx(nk) if not (abs(pitch) > 60 or abs(roll) > 60) else M @ Rx(nk)
                kycel = pos[kor] + G[kor] @ ((HD[a] - HD[kor]) * mer)
                l1, l2 = (HD[b_] - HD[a]).length * mer, (HD[c] - HD[b_]).length * mer
                if z[0] == "P":
                    zap = T + Y @ ((HD[c] - CHODIDLO[z]) * mer)
                    lok, zap = dve_kosti(kycel, zap, l1, l2, G[kor] @ V((sg * .12, 1, -.15)))
                    G[c] = Y
                    pos[c] = zap
                else:
                    n0 = (narty or {}).get(z, None)
                    if n0 is None:                             # nárt se přidá k napnutí nohy
                        d = (T - kycel)
                        n0 = max(-55, min(45, -(d.dot(Rz(yaw) @ V((0, 1, 0))) / mer - 0) * 150))
                    Yn = Rz(yaw) @ Rx(nk * .6 + n0) if not (abs(pitch) > 60 or abs(roll) > 60) else M @ Rx(nk * .6 + n0)
                    tl = "z_tlapa" + s
                    pos[tl] = T + Y @ ((HD[tl] - CHODIDLO[z]) * mer)
                    G[tl] = Y
                    hlez = pos[tl] + Yn @ ((HD[c] - HD[tl]) * mer)
                    lok, hlez2 = dve_kosti(kycel, hlez, l1, l2, G[kor] @ V((sg * .15, -1, .1)))
                    pos[c] = hlez2
                    G[c] = baze(pos[tl] - hlez2, G[kor] @ V((1, 0, 0))) @ baze(HD[tl] - HD[c], V((1, 0, 0))).transposed()
                    zap = hlez2
                ex = G[kor] @ V((1, 0, 0))
                G[a] = baze(lok - kycel, ex) @ baze(HD[b_] - HD[a], V((1, 0, 0))).transposed()
                G[b_] = baze(zap - lok, ex) @ baze(HD[c] - HD[b_], V((1, 0, 0))).transposed()
                pos[a], pos[b_] = kycel, lok
        self.arm.location, self.arm.scale = (0, 0, 0), (1, 1, 1)
        for b, g in G.items():
            p = RODIC[b]
            r = self.rest[b]
            q = g if p is None else G[p].transposed() @ g
            self.P[b].rotation_quaternion = (r.transposed() @ q @ r).to_quaternion()
        # měřítko nese celá kostra, pánev se posune tak, aby seděla ve světě
        self.arm.scale = (mer,) * 3
        self.P["hlava"].scale = (hlava_mer,) * 3               # kotě = větší hlava
        self.P["panev"].location = self.rest["panev"].transposed() @ (pos["panev"] / mer - HD["panev"])
        self.G, self.pos, self.s = G, pos, mer

    def bod(self, b, off):
        """Bod ve světě: off = poloha v klidové kostře, jede s kostí b."""
        return self.pos[b] + self.G[b] @ ((V(off) - HD[b]) * self.s)


if __name__ == "__main__" and "postav" in sys.argv:
    postav()
