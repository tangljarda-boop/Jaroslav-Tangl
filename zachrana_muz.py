"""Hladký muž pro film „Zachránil ho dvakrát“: hlava a ruce ze sítě MakeHuman (CC0, github.com/makehumancommunity/makehuman), vlasy, vousy a oblečení vlastní.
Stavba:   MH_DATA=…/makehuman/data blender -b --factory-startup -P zachrana_muz.py -- postav     → postavy/muz_hladky/muz_hladky.blend
Ve scéně: from zachrana_muz import MuzH; M = MuzH(); M.poza(...)   (stejné ovládání jako Jarpos v jadro3d.Muz)"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SOUBOR = HERE + "/postavy/muz_hladky/muz_hladky.blend"
MH = os.environ.get("MH_DATA", "/home/user/makehumancommunity/makehuman/makehuman/data")
rad = math.radians


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


# ============================================================================ výchozí síť a cílové tvary
TVAR = {"macrodetails/caucasian-male-young": 1, "macrodetails/universal-male-young-averagemuscle-averageweight": 1, "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": .6,
        "eyes/l-eye-scale-incr": 1.75, "eyes/r-eye-scale-incr": 1.75, "eyes/l-eye-height2-incr": .75, "eyes/r-eye-height2-incr": .75, "eyes/l-eye-height3-incr": .5, "eyes/r-eye-height3-incr": .5, "head/head-round": .35, "chin/chin-width-incr": .25, "nose/nose-scale-vert-decr": .25, "nose/nose-point-width-incr": .35,
        "mouth/mouth-scale-horiz-incr": .25, "ears/l-ear-scale-incr": .3, "ears/r-ear-scale-incr": .3}
VYRAZY = {"Mrk": {"eye-left-closure": 1, "eye-right-closure": 1}, "MrkL": {"eye-left-closure": 1}, "Smutek": {"eyebrows-left-inner-up": 1, "eyebrows-right-inner-up": 1}, "Zamrac": {"eyebrows-left-down": 1, "eyebrows-right-down": 1},
          "Udiv": {"eyebrows-left-up": 1, "eyebrows-right-up": 1, "eye-left-opened-up": 1, "eye-right-opened-up": 1}, "Usmev": {"mouth-corner-puller": 1}, "Pusa": {"mouth-open": 1}, "Koutky": {"mouth-depression": 1},
          "Zuby": {"mouth-retraction": 1}, "O": {"mouth-pursing": 1}}
OBLICEJ = {"Stary": {"head/head-age-incr": 1}, "Baculaty": {"head/head-fat-incr": 1}, "Nos": {"nose/nose-volume-incr": 1, "nose/nose-hump-incr": .7}, "Hubeny": {"head/head-fat-decr": 1, "head/head-rectangular": .6},
           "Brada": {"chin/chin-prominent-incr": 1, "chin/chin-width-incr": 1}}


def na_metry(X):
    return np.stack((X[:, 0], -X[:, 2], X[:, 1]), 1) / 10


def zaklad():
    """Vrcholy v metrech (stojí na zemi, hledí k −y), plošky se skupinami, váhy a posuny výrazů."""
    X, Q, G, g = [], [], [], None
    for l in open(MH + "/3dobjs/base.obj"):
        if l[:2] == "v ":
            X.append([float(q) for q in l.split()[1:4]])
        elif l[:2] == "f ":
            Q.append(tuple(int(q.split("/")[0]) - 1 for q in l.split()[1:]))
            G.append(g)
        elif l[:2] == "g ":
            g = l[2:].strip()
    X = np.array(X)

    def cil(j):
        D = np.zeros_like(X)
        for l in open(f"{MH}/targets/{j}.target"):
            if l.strip() and l[0] != "#":
                a = l.split()
                D[int(a[0])] += [float(q) for q in a[1:4]]
        return D
    X = X + sum(w * cil(j) for j, w in TVAR.items())
    K = {n: na_metry(sum(w * cil("expression/units/caucasian/" + j) for j, w in d.items())) for n, d in VYRAZY.items()}
    K.update({n: na_metry(sum(w * cil(j) for j, w in d.items())) for n, d in OBLICEJ.items()})
    P = na_metry(X)
    sk = {}
    for q, g in zip(Q, G):
        sk.setdefault(g, set()).update(q)
    P[:, 2] += .015 - P[sorted(sk["body"]), 2].min()             # .015 = podrážka
    return P, Q, G, {g: np.array(sorted(s)) for g, s in sk.items()}, json.load(open(MH + "/rigs/default_weights.mhw"))["weights"], K


def zjemni(X, Q):
    """Jedna úroveň Catmull–Clark; X = (n × cokoli), takže stejně projdou i váhy, barvy a výrazy."""
    F4 = np.array([q if len(q) == 4 else (*q, q[-1]) for q in Q])
    poc = np.array([len(q) for q in Q])
    n = len(X)
    fp = np.stack([X[list(q)].mean(0) for q in Q]) if (poc != 4).any() else X[F4].mean(1)
    H, kde = {}, np.full((len(Q), 4), -1)
    for f, q in enumerate(Q):
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            e = H.setdefault((min(a, b), max(a, b)), [len(H), []])
            e[1].append(f)
            kde[f, i] = e[0]
    E = np.array(list(H))
    fe = [v[1] for v in H.values()]
    kraj = np.array([len(f) != 2 for f in fe])
    f1, f2 = np.array([f[0] for f in fe]), np.array([f[-1] for f in fe])
    st = (X[E[:, 0]] + X[E[:, 1]]) / 2
    ep = np.where(kraj[:, None], st, (st + (fp[f1] + fp[f2]) / 2) / 2)
    nf, SF, SE, ne = np.zeros(n), np.zeros_like(X), np.zeros_like(X), np.zeros(n)
    for i in range(4):
        z = poc > i
        np.add.at(SF, F4[z, i], fp[z])
        np.add.at(nf, F4[z, i], 1)
    for i in (0, 1):
        np.add.at(SE, E[:, i], st)
        np.add.at(ne, E[:, i], 1)
    m = np.maximum(nf, 1)[:, None]
    vp = (SF / m + 2 * SE / np.maximum(ne, 1)[:, None] + (m - 3) * X) / m
    KS, kn = np.zeros_like(X), np.zeros(n)
    for i in (0, 1):
        np.add.at(KS, E[kraj, i], X[E[kraj, 1 - i]])
        np.add.at(kn, E[kraj, i], 1)
    na_kraji = kn > 0
    vp[na_kraji] = np.where((kn[na_kraji] == 2)[:, None], (KS[na_kraji] + 6 * X[na_kraji]) / 8, X[na_kraji])
    vp[nf == 0] = X[nf == 0]
    oe, of = n, n + len(E)
    Q2 = [(q[i], oe + kde[f, i], of + f, oe + kde[f, (i - 1) % len(q)]) for f, q in enumerate(Q) for i in range(len(q))]
    return np.concatenate((vp, ep, fp)), [tuple(int(a) for a in q) for q in Q2]


PRSTY = ("palec", "ukazovak", "prostrednik", "prstenik", "malik")
HM, HKRK = 1.16, np.array([0, -.035, 1.545])                       # zvětšení hlavy


def zvetsi_hlavu(P, D=None):
    f = np.clip((P[:, 2] - 1.475) / .10, 0, 1)
    f = (1 + (HM - 1) * f * f * (3 - 2 * f))[:, None] * (np.abs(P[:, :1]) < .2) + (np.abs(P[:, :1]) >= .2)
    return (HKRK + (P - HKRK) * f) if D is None else D * f


def klouby(P, sk):
    """Kostra se stejnými jmény jako Jarpos."""
    P = zvetsi_hlavu(P)
    J = lambda n: P[sk["joint-" + n]].mean(0)
    b = J("pelvis")
    K = [("hips", None, b, b + [0, 0, .08]), ("pas1", "hips", b + [0, 0, .06], b + [0, 0, .11]), ("pas2", "pas1", b + [0, 0, .11], b + [0, 0, .17]), ("spine", "pas2", b + [0, 0, .17], [0, .01, 1.30]),
         ("chest", "spine", [0, .01, 1.30], [0, -.005, 1.47]), ("neck", "chest", J("neck") - [0, 0, .035], J("neck") + [0, -.008, .015]), ("krk2", "neck", J("neck") + [0, -.008, .015], J("head")),
         ("head", "krk2", J("head"), J("head-2") + [0, 0, .05])]
    for s, l in ((".L", "l-"), (".R", "r-")):
        K += [("shoulder" + s, "chest", J(l + "clavicle"), J(l + "shoulder")), ("upper_arm" + s, "shoulder" + s, J(l + "shoulder"), J(l + "elbow")), ("forearm" + s, "upper_arm" + s, J(l + "elbow"), J(l + "hand")),
              ("hand" + s, "forearm" + s, J(l + "hand"), J(l + "finger-3-1")),
              ("thigh" + s, "hips", J(l + "upper-leg"), J(l + "knee")), ("shin" + s, "thigh" + s, J(l + "knee"), J(l + "ankle")), ("foot" + s, "shin" + s, J(l + "ankle"), J(l + "foot-1")),
              ("oko" + s, "head", J(l + "eye"), J(l + "eye") - [0, .03, 0])]
        for i, n in enumerate(PRSTY):
            for j in (1, 2, 3):
                K.append((f"{n}{j}{s}", f"{n}{j - 1}{s}" if j > 1 else "hand" + s, J(f"{l}finger-{i + 1}-{j}"), J(f"{l}finger-{i + 1}-{j + 1}")))
    return [(n, p, tuple(float(q) for q in h), tuple(float(q) for q in t)) for n, p, h, t in K]


def nase_kost(j):
    """Kost MakeHuman → naše."""
    s = j[-2:] if j[-2:] in (".L", ".R") else ""
    if j.startswith("finger"):
        return f"{PRSTY[int(j[6]) - 1]}{j[8]}{s}"
    if j.startswith(("wrist", "metacarpal")):
        return "hand" + s
    if j.startswith("lowerarm"):
        return "forearm" + s
    if j.startswith(("neck03", "neck02")):
        return "krk2"
    if j.startswith("neck01"):
        return "neck"
    if j.startswith(("spine", "clav", "shoul", "breast", "upperarm")):
        return "chest"
    return "head"


def postav():
    from zachrana_hlina import Dily, Hlina, body_na_siti, koule_sit, normaly, nrm, praminky, trubka_sit, vyhlad
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rnd = np.random.default_rng(5)
    P0, Q0, G0, sk, MW, KL = zaklad()
    KO = klouby(P0, sk)
    HD = {n: np.array(h) for n, _, h, _ in KO}
    KL = {n: zvetsi_hlavu(P0, d) for n, d in KL.items()}
    P0 = zvetsi_hlavu(P0)

    a_ = bpy.data.armatures.new("MuzH_Kostra")
    kostra = bpy.data.objects.new("MuzH_Kostra", a_)
    bpy.context.scene.collection.objects.link(kostra)
    bpy.context.view_layer.objects.active = kostra
    bpy.ops.object.mode_set(mode="EDIT")
    for n, p, h, t in KO:
        b = a_.edit_bones.new(n)
        b.head, b.tail = h, t
        if p:
            b.parent = a_.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")

    def smes(a, b, w):
        w = np.clip(w, 0, 1)[:, None]
        return a * (1 - w) + b * w
    gs = lambda q, c, r: np.exp(-(((q - np.asarray(c)) / np.asarray(r)) ** 2).sum(1))

    # ---- hlava s krkem a ruce ze zjemněné sítě
    kosti = sorted({nase_kost(j) for j in MW})
    W0 = np.zeros((len(P0), len(kosti)))
    for j, L in MW.items():
        i = np.array([q[0] for q in L], int)
        W0[i, kosti.index(nase_kost(j))] += [q[1] for q in L]
    W0 /= np.maximum(W0.sum(1, keepdims=True), 1e-9)
    jm_kl = list(KL)
    oko = {s: P0[sk[f"helper-{l}-eye"]] for s, l in ((".L", "l"), (".R", "r"))}
    OK = {s: ((q.max(0) + q.min(0)) / 2, (q.max(0) - q.min(0)).max() / 2) for s, q in oko.items()}
    eo, er = OK[".L"]
    zuby = P0[sk["helper-upper-teeth"]], P0[sk["helper-lower-teeth"]]
    usta = np.array([0, zuby[0][:, 1].min(), (zuby[0][:, 2].min() + zuby[1][:, 2].max()) / 2])          # kde se potkávají rty
    D = Dily()
    DEL = {n: [] for n in jm_kl}                                # posuny výrazů pro jednotlivé díly

    def dil(P, Q, mat, barva, vahy, posuny=None, **navic):       # D a DEL jsou právě skládaný objekt
        for n in jm_kl:
            DEL[n].append(np.zeros((len(P), 3)) if posuny is None else posuny[n])
        D.pridej(P, Q, mat, barva, vahy, **navic)
    KUZE, VLASY, OCI, ZUBY = range(4)
    ruka_t = {}
    for s in (".L", ".R"):
        a, b = HD["forearm" + s], HD["hand" + s]
        ruka_t[s] = ((P0 - a) @ (b - a)) / ((b - a) @ (b - a))
    CASTI = {}
    for jm, vyber, kolik in (("hlava", (P0[:, 2] > 1.462) & (np.abs(P0[:, 0]) < np.where(P0[:, 2] < 1.55, .088, .17)), 2), ("ruce", (ruka_t[".L"] > .72) & (P0[:, 0] > .3) | (ruka_t[".R"] > .72) & (P0[:, 0] < -.3), 1)):
        q_ = [q for q, g in zip(Q0, G0) if g == "body" and vyber[list(q)].all()]
        i = np.unique([a for q in q_ for a in q])
        z = np.full(len(P0), -1)
        z[i] = np.arange(len(i))
        X = np.concatenate([P0[i], W0[i]] + [KL[n][i] for n in jm_kl], 1)
        q_ = [tuple(int(z[a]) for a in q) for q in q_]
        for _ in range(kolik):
            X, q_ = zjemni(X, q_)
        k = len(kosti)
        CASTI[jm] = (X[:, :3], q_, X[:, 3:3 + k], {n: X[:, 3 + k + 3 * j:6 + k + 3 * j] for j, n in enumerate(jm_kl)})
    P, Q, W, DD = CASTI["hlava"]
    pk, ruz, ret = lin("#DDA684"), lin("#D4705A"), lin("#B5685A")
    nos = P[P[:, 1].argmin()]                                   # špička nosu
    us = np.array([0, P[(np.abs(P[:, 0]) < .004) & (np.abs(P[:, 2] - usta[2]) < .008), 1].min(), usta[2]])
    q = np.stack((np.abs(P[:, 0]), P[:, 1], P[:, 2]), 1)
    c = np.broadcast_to(pk, P.shape)
    c = smes(c, ruz, .55 * gs(q, (eo[0] + .012, eo[1] - .01, eo[2] - .034), (.022, .05, .016)))                       # zimou červené tváře, nos a uši
    c = smes(c, ruz, .60 * gs(P, nos, (.018, .020, .012)))
    c = smes(c, ruz, .50 * np.clip((q[:, 0] - .088) / .012, 0, 1) * (P[:, 2] > 1.57))
    c = smes(c, ret, .75 * gs(P, us, (.026, .03, .0075)))
    N = normaly(P, Q)
    D.obl = dict(eo=eo, er=er, nos=nos, usta=us)
    print("OBLIČEJ oko", np.round(eo, 4), "r %.4f" % er, "nos", np.round(nos, 4), "ústa", np.round(us, 4), "kloub úst", np.round(usta, 4), "hlava", np.round(P.min(0), 3), np.round(P.max(0), 3))
    vnitrek = (np.abs(P[:, 0]) < .034) & (np.abs(P[:, 2] - us[2]) < .030) & (P[:, 1] > us[1] + .017) & (P[:, 1] < -.09) & (N[:, 1] > -.2)
    c = np.where(vnitrek[:, None], lin("#5A1C1E"), c)
    hl_ = (P, Q, W, DD, c)                                      # kůže hlavy se přidá, až bude jasné, kde rostou vlasy a vousy
    P, Q, W, DD = CASTI["ruce"]
    dil(P, Q, KUZE, smes(np.broadcast_to(pk, P.shape), ruz, np.full(len(P), .22)), (kosti, W), DD)

    # ---- oči, řasy, zuby
    for s in (".L", ".R"):
        o_, r_ = OK[s]
        p, w = koule_sit((0, 0, 0), 1., 32, 24)
        dil(p * r_ * .985 + o_, w, OCI, (1, 1, 1), "oko" + s, Oko=p)
    for g, mat, b in (("helper-l-eyelashes-2", VLASY, "#1C120D"), ("helper-r-eyelashes-2", VLASY, "#1C120D"), ("helper-upper-teeth", ZUBY, "#E9E2D4"), ("helper-lower-teeth", ZUBY, "#DDD5C6"), ("helper-tongue", KUZE, "#B5525A")):
        q_ = [q for q, h in zip(Q0, G0) if h == g]
        i = sk[g]
        z = np.full(len(P0), -1)
        z[i] = np.arange(len(i))
        dil(P0[i], [tuple(int(z[a]) for a in q) for q in q_], mat, lin(b), "head", {n: KL[n][i] for n in jm_kl})

    # ---- vlasy, obočí, vousy z pramínků; výrazy obličeje je nesou s sebou
    P, Q, W, DD = CASTI["hlava"]
    N = normaly(P, Q)
    ez = eo[2]
    ucho = lambda p: (np.abs(p[:, 0]) > .083) & (p[:, 1] > -.075) & (p[:, 1] < .005) & (p[:, 2] < ez + .035)
    linie = lambda p: np.interp(p[:, 1], [-.17, -.135, -.112, -.096, -.080, -.060, -.03, .0, .06], [ez + .075, ez + .068, ez + .050, ez + .020, ez - .010, ez - .022, ez - .022, ez - .045, ez - .070])

    def trs(hust, roz, delka, sirka, zved, smer, barva, rozhoz=.22):
        pb, tri, wt = body_na_siti(P, Q, roz, rnd, hust)
        nn = nrm((N[tri] * wt[..., None]).sum(1))
        T, w2, kt, ks = praminky(pb, nn, smer(pb), delka(pb), sirka, zved, rnd, rozhoz)
        b = np.broadcast_to(lin(barva), pb.shape) * rnd.uniform(.80, 1.25, (len(pb), 1))
        dil(T, w2, VLASY, b[kt] * (.72 + .40 * ks[:, None]), (kosti, (W[tri] * wt[..., None]).sum(1)[kt]), {n: (DD[n][tri] * wt[..., None]).sum(1)[kt] for n in jm_kl}, Hlad=nn[kt])
        return len(pb)
    temeno = np.array([.012, .02, P[:, 2].max()])
    D_ob, DEL_ob = D, DEL
    D, DEL = Dily(), {n: [] for n in jm_kl}
    n = trs(lambda p: ((p[:, 2] > linie(p) + rnd.normal(0, .002, len(p))) & ~ucho(p)) * 1., .0042, lambda p: .013 + .021 * np.clip((p[:, 2] - ez - .035) / .06, 0, 1), .0046, .20, lambda p: nrm(p - temeno) + np.array([.15, -.55, 0]) * np.clip((p[:, 2] - ez - .04) / .05, 0, 1)[:, None], "#4B3122")
    M_ = [materialy(j) for j in ("MuzKuze", "MuzVlasy", "MuzOko", "MuzZuby")]
    D.M = [0] * len(D.M)
    pod = np.concatenate([p.reshape(-1, 7, 3)[:, :3].mean(1)[:, 2] for p in D.P]) < 1.718
    D.hotovo("MuzH_Vlasy", M_[1:2], kostra).vertex_groups.new(name="dole").add(np.nonzero(np.repeat(pod, 7))[0].tolist(), 1., "REPLACE")          # co kouká zpod čepice
    D, DEL = D_ob, DEL_ob
    ob = lambda p: (np.abs(p[:, 0]) - eo[0]) / .0235
    n += trs(lambda p: (np.abs(p[:, 2] - (eo[2] + .0300 + .0050 * (1 - ob(p) ** 2) - .003 * ob(p))) < .0034 * (1.05 - .35 * ob(p))) * (np.abs(ob(p)) < 1) * (p[:, 1] < -.10) * 1., .0019, lambda p: np.full(len(p), .0100), .0017, .14,
             lambda p: np.stack((np.sign(p[:, 0]), np.full(len(p), .35), .25 - .4 * np.clip(ob(p), 0, 1)), 1), "#3A2418", .14)

    def vous(p):
        x, z = np.abs(p[:, 0]), p[:, 2]
        tvar = z < np.interp(x, [0, .022, .034, .052, .070, .085], [us[2] - .016, us[2] - .012, us[2] - .004, us[2] + .012, us[2] + .040, ez + .0])       # kotlety a čelist
        knir = (np.abs(z - (us[2] + .0135 - 5. * x * x)) < .0052) & (x < .030) & (p[:, 1] < us[1] + .02)
        rty = (np.abs(z - us[2]) < .0095) & (x < .028)
        return ((tvar | knir) & ~rty & (z > us[2] - .062) & (p[:, 1] < -.055) & ~ucho(p)) * 1.
    P_, Q_, W_, DD_, c = hl_
    pk_ = np.stack((.62 * (vous(P_) > 0), .80 * ((P_[:, 2] > linie(P_) + .002) & ~ucho(P_)), np.zeros(len(P_))), 1)          # stín pod vousy a pod vlasy
    dil(P_, Q_, KUZE, c, (kosti, W_), DD_, Podklad=pk_)
    pred = D.n
    n += trs(vous, .0023, lambda p: np.full(len(p), .0100), .0015, .13, lambda p: np.stack((np.sign(p[:, 0]) * .25, np.full(len(p), .1), np.full(len(p), -1.)), 1), "#5A3B28", .20)

    o = D.hotovo("MuzH_Oblicej", M_, kostra)
    o.vertex_groups.new(name="vousy").add(list(range(pred, D.n)), 1., "REPLACE")
    o.shape_key_add(name="Basis")
    B = np.concatenate(D.P)
    for j in jm_kl:
        kb = o.shape_key_add(name=j)
        kb.data.foreach_set("co", (B + np.concatenate(DEL[j])).astype(np.float32).ravel())
        kb.slider_min, kb.slider_max = -1, 2
    print("HLAVA vrcholů", len(B), "pramínků", n)

    obleceni(P0, HD, KO, kostra)
    kol = bpy.data.collections.new("MuzH")
    bpy.context.scene.collection.children.link(kol)
    for q in list(bpy.context.scene.collection.objects):
        bpy.context.scene.collection.objects.unlink(q)
        kol.objects.link(q)
    os.makedirs(os.path.dirname(SOUBOR), exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=SOUBOR, compress=True)


def obleceni(P0, HD, KO, kostra):
    """Prošívaný kabát, opasek, šála, kalhoty, válenky; zvlášť kulich, beranice a palčáky."""
    from zachrana_hlina import Dily, Hlina, body_na_siti, koule_sit, mrizka_sit, normaly, nrm, praminky, trubka_sit, vyhlad
    rnd = np.random.default_rng(8)
    KT = {n: np.array(t) for n, _, _, t in KO}
    ra, lo, za, ky, ko, kt = (HD[n + ".L"] for n in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot"))
    dp = nrm(za - lo)
    sousedi = {}
    for n, p, *_ in KO:
        if p:
            sousedi.setdefault(n, set()).add(p)
            sousedi.setdefault(p, set()).add(n)
    sousedi["hips"] |= {"thigh.L", "thigh.R"}
    KABAT, KALHOTY, BOTY, SALA, PASEK, KOZICH = range(6)
    D = Dily()

    def latka(P, W):
        """Souřadnice látky v metrech: trup dokola a nahoru, rukávy dokola a podél ruky."""
        U = np.stack((np.arctan2(P[:, 0], -P[:, 1]) * .17, P[:, 2], np.zeros(len(P))), 1)
        j = np.array(W[0])[W[1].argmax(1)]
        for s in (".L", ".R"):
            for b, c, d0 in (("upper_arm", "forearm", 0.), ("forearm", "hand", np.linalg.norm(lo - ra))):
                z = j == b + s
                a, o = HD[b + s], nrm(HD[c + s] - HD[b + s])
                e1 = nrm(np.cross(o, [0, 0, 1.]))
                e2 = np.cross(o, e1)
                q = P[z] - a
                U[z] = np.stack((np.arctan2(-(q @ e1), -(q @ e2)) * .066, q @ o + d0, np.ones(z.sum())), 1)          # spoj vzoru zespodu rukávu
        return U
    # kabát
    K = Hlina()
    K.elip((0, -.012, 1.340), (.176, .132, .150), "chest").elip((0, -.012, 1.175), (.170, .136, .150), "spine", .05).elip((0, -.008, 1.070), (.166, .136, .110), "pas1", .05).elip((0, .002, .985), (.186, .152, .130), "hips", .05)
    K.kuzel((.045, -.005, 1.462), ra + [-.01, .01, .012], .058, .068, "shoulder.L", .04, zrc=True)

    def sukne(p):
        h = np.clip((1.0 - p[..., 2]) / .30, 0, 1)
        a, b = .184 + .052 * h, .150 + .050 * h
        d = (np.sqrt((p[..., 0] / a) ** 2 + (p[..., 1] / b) ** 2) - 1) * b
        dno = np.sqrt((p[..., 0] / (a - .022)) ** 2 + (p[..., 1] / (b - .022)) ** 2) < 1
        d = np.where(dno & (p[..., 2] < .80), np.maximum(d, .80 - p[..., 2]), d)            # zespodu dutá
        return np.maximum(np.maximum(d, .705 - p[..., 2]), p[..., 2] - 1.0).astype(np.float32)
    K.tvar(sukne, "hips", .05)
    K.kuzel(ra, lo, .078, .064, "upper_arm.L", .045, zrc=True).kuzel(lo, za - dp * .098, .066, .055, "forearm.L", .02, zrc=True).kuzel(za - dp * .143, za - dp * .093, .063, .063, "forearm.L", .006, zrc=True)
    P, Q = K.sit((-.62, -.36, .68), (.62, .24, 1.56), .0075)
    P = vyhlad(P, Q, 2)
    W = K.vahy(P, sousedi, .022)
    kosti = W[0] + ["thigh.L", "thigh.R"]
    M = np.concatenate((W[1], np.zeros((len(P), 2))), 1)
    dole = np.clip((.985 - P[:, 2]) / .26, 0, 1) * (np.abs(P[:, 0]) < .27)
    dole = (.90 * dole * dole * (3 - 2 * dole))[:, None]
    lv = .5 + .5 * np.tanh(P[:, 0] / .055)
    M *= 1 - dole
    M[:, -2:] += dole * np.stack((lv, 1 - lv), 1)
    D.pridej(P, Q, KABAT, (1, 1, 1), (kosti, M), Latka=latka(P, (kosti, M)))

    def povrch(p0, smer, tel=K):
        """Bod na povrchu: z bodu uvnitř ven ve směru."""
        r = np.arange(.01, .40, .001)
        d = tel.pole((np.asarray(p0) + np.asarray(smer) * r[:, None]).astype(np.float32))
        return np.asarray(p0) + np.asarray(smer) * r[(d > 0).argmax()]
    # léga a opasek s uzlem
    L_ = np.array([povrch((x, 0, h), (0, -1, 0)) for x, h in zip(np.interp(np.linspace(0, 1, 34), [0, .45, 1], [-.030, .038, .050]), np.linspace(1.455, .712, 34))])
    T, w = trubka_sit(L_, .0095, 8)
    w1 = K.vahy(T, sousedi, .022)
    dl = np.clip((.985 - T[:, 2]) / .26, 0, 1)
    dl = (.90 * dl * dl * (3 - 2 * dl))[:, None]
    lv = .5 + .5 * np.tanh(T[:, 0] / .055)
    M1 = np.concatenate((w1[1] * (1 - dl), dl * np.stack((lv, 1 - lv), 1)), 1)
    D.pridej(T, w, KABAT, (.72, .72, .72), (w1[0] + ["thigh.L", "thigh.R"], M1), Latka=np.stack((np.full(len(T), .03), T[:, 2], np.zeros(len(T))), 1))
    uh = np.linspace(0, 2 * np.pi, 97)
    zp = 1.082
    prst = np.array([povrch((0, -.006, zp), (math.sin(a), -math.cos(a), 0)) for a in uh])
    ven = nrm(prst - [0, -.006, zp])
    X = np.stack([prst + ven * o + np.array([0, 0, h]) for o, h in ((-.004, -.026), (.007, -.025), (.010, -.012), (.010, .012), (.007, .025), (-.004, .026))], 1)
    T, w = mrizka_sit(X)
    D.pridej(T, [q[::-1] for q in w], PASEK, (1, 1, 1), K.vahy(T, sousedi, .022), Latka=np.stack((np.repeat(uh, 6) * .17, T[:, 2], np.zeros(len(T))), 1))
    uz = povrch((.03, -.006, zp), (0, -1, 0)) + [0, -.012, 0]
    p, w = koule_sit(uz, (.026, .020, .022), 16, 10)
    D.pridej(p, w, PASEK, (.9, .9, .9), "pas1", Latka=p)
    for dx, dz in ((-.022, -.115), (.026, -.135)):
        T, w = trubka_sit([uz, uz + [dx * .6, -.014, dz * .3], uz + [dx, -.016, dz * .7], uz + [dx * 1.1, -.014, dz]], [.013, .015, .015, .016], 8)
        D.pridej(T, w, PASEK, (.95, .95, .95), "hips", Latka=T)
    # šála: dva závity a cíp
    kr = np.array([0, -.022, 1.500])
    uh = np.linspace(0, 2 * np.pi, 65)[:-1]
    for r_, dz, nakl, tl, f in ((.098, -.022, .20, .040, 0.), (.088, .018, -.10, .036, 2.)):
        B = kr + np.stack((np.sin(uh) * r_, -np.cos(uh) * (r_ - .004) - .004, dz - np.cos(uh) * -nakl * r_ * -1), 1)
        T, w = trubka_sit(B, tl * (1 + .10 * np.sin(uh * 5 + f)), 14, True)
        U = np.stack((np.tile((np.arange(14) - 11) % 14, 64) / 14 * .24, np.repeat(np.roll(uh, 32), 14) * r_, np.full(len(T), 2.)), 1)            # spoj vzoru vzadu a u krku
        D.pridej(T, w, SALA, (1, 1, 1), (["neck", "chest"], np.full((len(T), 2), .5)), Latka=U)
    B = np.array([(.035, -.120, 1.485), (.060, -.150, 1.440), (.072, -.166, 1.380), (.076, -.172, 1.300), (.078, -.170, 1.235)])
    T, w = trubka_sit(np.array([B[int(i)] + (B[min(int(i) + 1, 4)] - B[int(i)]) * (i % 1) for i in np.linspace(0, 4, 17)]), np.interp(np.arange(17), [0, 4, 16], [.030, .040, .046]), 14)
    c0 = np.repeat(np.array([T[i * 14:i * 14 + 14].mean(0) for i in range(17)]), 14, 0)
    T = c0 + (T - c0) * [1, .42, 1]
    D.pridej(T, w, SALA, (1, 1, 1), "chest", Latka=np.stack((np.tile((np.arange(14) - 7) % 14, 17) / 14 * .20, T[:, 2], np.full(len(T), 2.)), 1))
    # pletené manžety mezi rukávem a rukou
    hz = np.array([-.080, -.050, -.030, -.016, -.002, .010, .016, .015, .004])                          # podél předloktí ven a zpátky dovnitř
    rz = np.array([.046, .0455, .0445, .043, .0415, .040, .0365, .033, .031])
    uh = np.linspace(0, 2 * np.pi, 33)
    for s in (1, -1):
        c, o = za * [s, 1, 1], dp * [s, 1, 1]
        e1 = nrm(np.cross(o, [0, 1., 0]))
        e2 = np.cross(o, e1)
        T, w = mrizka_sit(np.stack([c + o * h_ + r_ * (np.cos(uh)[:, None] * e1 + np.sin(uh)[:, None] * e2) for h_, r_ in zip(hz, rz)], 1))
        q = T[list(w[0])]
        if np.cross(q[1] - q[0], q[2] - q[1]) @ (q.mean(0) - c - o * hz[0]) < 0:
            w = [k_[::-1] for k_ in w]
        ru = .55 * np.clip((np.tile(hz, 33) + .012) / .026, 0, 1)
        j = ".L" if s > 0 else ".R"
        D.pridej(T, w, SALA, (1, 1, 1), (["forearm" + j, "hand" + j], np.stack((1 - ru, ru), 1)), Latka=np.stack((np.repeat(uh, 9) * .042, np.tile(np.concatenate(([0], np.cumsum(np.hypot(np.diff(hz), np.diff(rz))))), 33), np.full(len(T), 2.)), 1))
    # kalhoty
    H = Hlina()
    H.elip((0, .004, .955), (.158, .128, .115), "hips").kuzel(ky + [-.012, .004, -.02], ko, .092, .070, "thigh.L", .04, zrc=True).kuzel(ko, kt + (ko - kt) * .50, .071, .060, "shin.L", .02, zrc=True)
    P, Q = H.sit((-.30, -.16, .10), (.30, .16, 1.09), .0095)
    P = vyhlad(P, Q, 2)
    D.pridej(P, Q, KALHOTY, (1, 1, 1), H.vahy(P, sousedi, .022), Latka=P)
    # válenky s kožíškem
    H = Hlina()
    ho = kt + (ko - kt) * .62
    H.kuzel(kt + [0, .004, .01], ho, .064, .079, "shin.L", zrc=True).elip(kt + [.002, -.082, -.036], (.053, .130, .047), "foot.L", .045, zrc=True).elip(kt + [0, .012, -.040], (.049, .062, .045), "foot.L", .03, zrc=True)
    P, Q = H.sit((-.30, -.26, -.01), (.30, .10, .46), .0080)
    P = vyhlad(P, Q, 2)
    P[:, 2] = np.maximum(P[:, 2], .002)
    D.pridej(P, Q, BOTY, (1, 1, 1), H.vahy(P, sousedi, .018), Latka=P)
    for s in (1, -1):
        c = ho * [s, 1, 1]
        o = nrm((ko - kt) * [s, 1, 1])
        e1 = nrm(np.cross(o, [0, 1., 0]))
        e2 = np.cross(o, e1)
        uh = np.linspace(0, 2 * np.pi, 41)[:-1]
        T, w = trubka_sit(c + .078 * (np.cos(uh)[:, None] * e1 + np.sin(uh)[:, None] * e2) - o * .01, .021, 10, True)
        j = "shin" + (".L" if s > 0 else ".R")
        D.pridej(T, w, KOZICH, (.75, .75, .75), j, Latka=T)
        N = normaly(T, w)
        pb, tri, wt = body_na_siti(T, w, .0075, rnd)
        nn = nrm((N[tri] * wt[..., None]).sum(1))
        T2, w2, kt_, ks = praminky(pb, nn, np.broadcast_to(-o, pb.shape), .021, .0065, .55, rnd, .35)
        D.pridej(T2, w2, KOZICH, (.75 + .35 * ks)[:, None] * np.ones(3), j, Latka=T2)
    o = D.hotovo("MuzH", [materialy(j) for j in ("MuzKabat", "MuzKalhoty", "MuzBoty", "MuzSala", "MuzPasek", "MuzKozich")], kostra)
    # palčáky
    H = Hlina()
    for s in ("L",):
        f = lambda n: HD[n + ".L"]
        for n in PRSTY[1:]:
            H.kuzel(f("hand") + (f(n + "1") - f("hand")) * .25, f(n + "1"), .026, .025, "hand.L", .03, zrc=True).kuzel(f(n + "1"), f(n + "3"), .024, .022, n + "1.L", .03, zrc=True).kuzel(f(n + "3"), KT[n + "3.L"], .022, .019, n + "2.L", .03, zrc=True)
        H.kuzel(f("palec1"), f("palec3"), .023, .021, "palec1.L", .02, zrc=True).kuzel(f("palec3"), KT["palec3.L"], .021, .017, "palec2.L", .015, zrc=True)
        H.kuzel(za - dp * .075, za + dp * .01, .052, .042, "forearm.L", .02, zrc=True)
    P, Q = H.sit((-.70, -.46, .90), (.70, -.10, 1.22), .0055)
    P = vyhlad(P, Q, 2)
    for a in PRSTY[1:]:
        for b in PRSTY[1:]:
            for s in (".L", ".R"):
                sousedi.setdefault(a + "1" + s, set()).update({b + "1" + s, b + "2" + s})
                sousedi.setdefault(a + "2" + s, set()).update({b + "1" + s, b + "2" + s})
    D = Dily().pridej(P, Q, 0, (1, 1, 1), H.vahy(P, sousedi, .012), Latka=np.stack((P[:, 0] + P[:, 1], P[:, 2] * 1.4 - P[:, 1], np.full(len(P), 2.)), 1))
    D.hotovo("MuzH_Palcaky", [materialy("MuzPalcaky")], kostra)
    # kulich a beranice na míru hlavě
    hl = P0[(P0[:, 2] > 1.60) & (np.abs(P0[:, 0]) < .12)]
    vr, bok, zad, pr = hl[:, 2].max(), .098, hl[:, 1].max(), hl[(hl[:, 2] > 1.74), 1].min()
    st = np.array([0, (zad + pr) / 2, 1.742])
    dy = (zad - pr) / 2
    H = Hlina().elip(st + [0, .006, .0], (bok + .018, dy + .020, vr - st[2] + .034), "head")
    H.elip(st + [0, 0, -.12], (.30, .30, .105), "head", .006, minus=True)
    P, Q = H.sit(st - [.15, .18, .06], st + [.15, .18, .16], .005)
    P = vyhlad(P, Q, 1)
    uf = lambda P: np.stack((np.arctan2(P[:, 0], -(P[:, 1] - st[1])) * .115, P[:, 2], np.full(len(P), 2.)), 1)
    D = Dily().pridej(P, Q, 0, (1, 1, 1), "head", Latka=uf(P))
    uh = np.linspace(0, 2 * np.pi, 73)[:-1]
    B = st + [0, .006, -.004] + np.stack((np.sin(uh) * (bok + .020), -np.cos(uh) * (dy + .022), -.012 * -np.cos(uh)), 1)
    T, w = trubka_sit(B, .021, 12, True)
    T[:, 2] = (T[:, 2] - st[2]) * 1.25 + st[2]
    D.pridej(T, w, 0, (.86, .86, .86), "head", Latka=np.stack((np.repeat(np.roll(uh, 36), 12) * .115, T[:, 2] * 1.6, np.full(len(T), 2.)), 1))
    b0 = st + [0, .012, vr - st[2] + .048]
    p, w = koule_sit(b0, .026, 16, 12)
    D.pridej(p, w, 0, (.8, .8, .8), "head", Latka=p)
    pb, tri, wt = body_na_siti(p, w, .0062, rnd)
    T2, w2, _, ks = praminky(pb, nrm(pb - b0), rnd.normal(size=pb.shape), .020, .0045, 1.4, rnd, .4)
    D.pridej(T2, w2, 0, (.8 + .35 * ks)[:, None] * np.ones(3), "head", Latka=T2)
    D.hotovo("MuzH_Kulich", [materialy("MuzKulich")], kostra)
    H = Hlina().elip(st + [0, .004, .012], (bok + .020, dy + .022, vr - st[2] + .026), "head").elip(st + [bok + .006, .004, -.055], (.024, .050, .075), "head", .025, zrc=True).elip(st + [0, dy + .004, -.05], (.085, .026, .055), "head", .03)
    H.elip(st + [0, -.035, -.105], (.092, dy + .02, .100), "head", .008, minus=True)
    P, Q = H.sit(st - [.16, .18, .16], st + [.16, .20, .16], .005)
    P = vyhlad(P, Q, 1)
    D = Dily().pridej(P, Q, 0, (.55, .55, .55), "head", Latka=P)
    N = normaly(P, Q)
    kozich = lambda p: ((p[:, 2] < st[2] + .040) & (np.abs(np.arctan2(p[:, 0], -(p[:, 1] - st[1]))) < 3.2)) * 1.
    pb, tri, wt = body_na_siti(P, Q, .0068, rnd, kozich)
    nn = nrm((N[tri] * wt[..., None]).sum(1))
    T2, w2, _, ks = praminky(pb, nn, np.array([0, 0, -1.]) + nn * .2, .020, .0062, .55, rnd, .35)
    D.pridej(T2, w2, 0, (.80 + .45 * ks)[:, None] * np.ones(3), "head", Latka=T2)
    D.hotovo("MuzH_Beranice", [materialy("MuzBeranice")], kostra)
    # slamák: kuželový klobouk ze slámy
    pr = np.array([(.004, .212), (.030, .200), (.075, .163), (.130, .115), (.185, .068), (.235, .026), (.272, -.008), (.278, -.014), (.272, -.016), (.235, .014), (.185, .056), (.130, .102), (.075, .149), (.030, .186), (.004, .198)])
    uh = np.linspace(0, 2 * np.pi, 97)
    X = np.stack([np.stack((np.sin(uh) * r_, -np.cos(uh) * r_ + .006, np.full(97, h_ + st[2]) + .004 * np.sin(uh * 3 + 1) * (r_ / .27) ** 2), 1) for r_, h_ in pr], 1)
    T, w = mrizka_sit(X)
    D = Dily().pridej(T, [q[::-1] for q in w], 0, (1, 1, 1), "head", Latka=np.stack((np.repeat(uh, len(pr)), np.tile(pr[:, 0], 97), np.zeros(len(T))), 1))
    T, w = trubka_sit(np.stack((np.sin(uh[:-1]) * .275, -np.cos(uh[:-1]) * .275 + .006, st[2] - .012 + .004 * np.sin(uh[:-1] * 3 + 1)), 1), .0065, 8, True)
    D.pridej(T, w, 0, (.55, .48, .42), "head", Latka=np.stack((np.repeat(uh[:-1], 8), np.full(len(T), .2), np.zeros(len(T))), 1))
    D.hotovo("MuzH_Slamak", [materialy("MuzSlamak")], kostra)
    # batoh turisty
    kv = lambda c, r_, z_: (lambda p: (np.linalg.norm(np.maximum(np.abs(p - np.asarray(c, np.float32)) - (np.asarray(r_, np.float32) - z_), 0), axis=-1) - z_).astype(np.float32))
    H = Hlina().tvar(kv((0, .215, 1.235), (.150, .085, .225), .06), "chest", .01).tvar(kv((0, .220, 1.462), (.140, .092, .045), .04), "chest", .012).tvar(kv((0, .310, 1.150), (.110, .038, .105), .03), "chest", .012)
    P, Q = H.sit((-.20, .08, .96), (.20, .38, 1.54), .0085)
    P = vyhlad(P, Q, 2)
    D = Dily().pridej(P, Q, 0, (1, 1, 1), "chest", Latka=P)
    for s in (1, -1):
        B = np.array([(s * .085, .16, 1.47), (s * .095, .06, 1.545), (s * .105, -.06, 1.520), (s * .115, -.140, 1.42), (s * .125, -.150, 1.28), (s * .150, -.10, 1.15), (s * .155, .06, 1.07), (s * .12, .17, 1.06)])
        T, w = trubka_sit(np.array([B[int(i)] + (B[min(int(i) + 1, 7)] - B[int(i)]) * (i % 1) for i in np.linspace(0, 7, 43)]), .021, 10)
        D.pridej(T, w, 0, (.6, .6, .6), "chest", Latka=T)
    D.pridej(*trubka_sit([(-.10, .352, 1.205), (0, .356, 1.205), (.10, .352, 1.205)], .005, 6), 0, (3.2, 2.0, .7), "chest", Latka=np.zeros((18, 3)))
    D.hotovo("MuzH_Batoh", [materialy("MuzBatoh")], kostra)
    print("ŠATY vrcholů", len(o.data.vertices))


def materialy(jm):
    m = bpy.data.materials.new(jm)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")

    def at(j, typ="GEOMETRY"):
        n = N.new("ShaderNodeAttribute")
        n.attribute_name, n.attribute_type = j, typ
        return n

    def mat(op, a, b_=0., c=0.):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for s, q in zip(n.inputs, (a, b_, c)):
            if isinstance(q, bpy.types.NodeSocket):
                L.new(q, s)
            else:
                s.default_value = q
        return n.outputs[0]

    def mix(f, a, c):
        n = N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for s, q in zip((n.inputs[0], n.inputs[6], n.inputs[7]), (f, a, c)):
            if isinstance(q, bpy.types.NodeSocket):
                L.new(q, s)
            else:
                s.default_value = q
        return n.outputs[2]
    b.inputs["Roughness"].default_value = {"MuzKuze": .50, "MuzVlasy": .50, "MuzOko": .22, "MuzZuby": .25, "MuzBoty": .8, "MuzPasek": .55}.get(jm, .85)
    b.inputs["Specular IOR Level"].default_value = {"MuzKuze": .35}.get(jm, .5)
    if jm == "MuzOko":
        x = N.new("ShaderNodeSeparateXYZ")
        L.new(at("Oko").outputs["Vector"], x.inputs[0])
        r = mat("SQRT", mat("ADD", mat("MULTIPLY", x.outputs[0], x.outputs[0]), mat("MULTIPLY", x.outputs[2], x.outputs[2])))
        kr = lambda q, a, c: (lambda n: (setattr(n, "interpolation_type", "SMOOTHSTEP"), L.new(q, n.inputs[0]), setattr(n.inputs[1], "default_value", a), setattr(n.inputs[2], "default_value", c), n.outputs[0])[4])(N.new("ShaderNodeMapRange"))
        du = mix(kr(r, .20, .50), (*lin("#8C4F22"), 1), (*lin("#2E170A"), 1))
        c = mix(kr(r, .50, .55), du, mix(kr(r, .6, .95), (*lin("#F1EBE3"), 1), (*lin("#D9B9AC"), 1)))
        c = mix(kr(r, .25, .22), c, (.004, .004, .005, 1))
        L.new(c, b.inputs["Base Color"])
        od = mat("LESS_THAN", mat("SQRT", mat("ADD", mat("POWER", mat("ADD", x.outputs[0], .15), 2.), mat("POWER", mat("SUBTRACT", x.outputs[2], .20), 2.))), .10)
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        L.new(mat("MULTIPLY", od, .9), b.inputs["Emission Strength"])
        return m
    c = at("Barva").outputs["Color"]
    if jm not in ("MuzKuze", "MuzZuby"):                          # odstín nese vlastnost objektu, snih = sníh na horních plochách
        n = N.new("ShaderNodeMix")
        n.data_type, n.blend_type = "RGBA", "MULTIPLY"
        n.inputs[0].default_value = 1
        L.new(c, n.inputs[6])
        L.new(at({"MuzVlasy": "vlas", "MuzKabat": "kabat", "MuzKalhoty": "kalhoty", "MuzBoty": "boty", "MuzSala": "sala", "MuzPasek": "pasek", "MuzKozich": "kozich"}.get(jm, "barva"), "OBJECT").outputs["Vector"], n.inputs[7])
        c = n.outputs[2]
    if jm == "MuzKuze":
        x = N.new("ShaderNodeSeparateXYZ")
        L.new(at("Podklad").outputs["Vector"], x.inputs[0])
        for w, h in ((mat("MULTIPLY", x.outputs[0], at("strniste", "OBJECT").outputs["Fac"]), "#5A3B28"), (x.outputs[1], "#4B3122")):
            n = N.new("ShaderNodeVectorMath")
            n.operation = "MULTIPLY"
            n.inputs[0].default_value = lin(h)
            L.new(at("vlas", "OBJECT").outputs["Vector"], n.inputs[1])
            c = mix(w, c, n.outputs[0])
    if jm in ("MuzKuze", "MuzZuby"):
        L.new(c, b.inputs["Base Color"])
        return m
    x = N.new("ShaderNodeSeparateXYZ")
    if jm != "MuzVlasy":
        L.new(at("Latka").outputs["Vector"], x.inputs[0])
    vys = None
    if jm == "MuzKabat":                                         # prošívání do kosočtverců se světlým stehem
        a = .078
        cely = mat("GREATER_THAN", mat("ABSOLUTE", mat("SUBTRACT", x.outputs[2], .5)), .48)              # ve švu mezi trupem a rukávem se vzor neprošívá
        q = []
        for zn in (1, -1):
            t_ = mat("DIVIDE", mat("ADD", x.outputs[0], mat("MULTIPLY", x.outputs[1], .72 * zn)), a)
            q.append(mat("MULTIPLY", cely, mat("ABSOLUTE", mat("SUBTRACT", mat("MULTIPLY", mat("FRACT", t_), 2.), 1.))))
        kr = mat("MAXIMUM", q[0], q[1])
        vys = mat("MULTIPLY", mat("SUBTRACT", 1., mat("POWER", q[0], 5.)), mat("SUBTRACT", 1., mat("POWER", q[1], 5.)))
        c = mix(mat("MULTIPLY", mat("POWER", kr, 12.), .42), c, (.01, .012, .02, 1))
        carky = mat("GREATER_THAN", mat("FRACT", mat("MULTIPLY", x.outputs[1], 95.)), .45)
        c = mix(mat("MULTIPLY", mat("MULTIPLY", mat("GREATER_THAN", kr, .972), carky), .55), c, (.62, .60, .52, 1))
        sila, hl = .75, .012
    elif jm in ("MuzSala", "MuzKulich", "MuzPalcaky"):           # pletenina: sloupky a očka
        s1 = mat("ABSOLUTE", mat("SINE", mat("MULTIPLY", x.outputs[0], math.pi / .0125)))
        s2 = mat("SINE", mat("ADD", mat("MULTIPLY", x.outputs[1], 2 * math.pi / .010), mat("MULTIPLY", s1, 1.6)))
        vys = mat("ADD", s1, mat("MULTIPLY", s2, .28))
        c = mix(mat("MULTIPLY", mat("POWER", mat("SUBTRACT", 1., s1), 2.), .5), c, (.01, .008, .006, 1))
        sila, hl = .8, .006
    elif jm == "MuzSlamak":                                      # stébla od středu k okraji, prošitá dokola
        s1 = mat("ABSOLUTE", mat("SINE", mat("MULTIPLY", x.outputs[0], 85.)))
        s2 = mat("POWER", mat("ABSOLUTE", mat("COSINE", mat("MULTIPLY", x.outputs[1], math.pi / .0295))), 14.)
        vys = mat("SUBTRACT", s1, mat("MULTIPLY", s2, .9))
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 9
        L.new(at("Latka").outputs["Vector"], n.inputs["Vector"])
        c = mix(mat("MULTIPLY", n.outputs[0], .55), c, (.32, .17, .05, 1))
        c = mix(mat("MULTIPLY", mat("SUBTRACT", 1., s1), .45), c, (.16, .08, .02, 1))
        c = mix(mat("MULTIPLY", s2, .55), c, (.12, .06, .02, 1))
        sila, hl = .8, .006
    elif jm != "MuzVlasy":
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = {"MuzBoty": 70, "MuzPasek": 60}.get(jm, 130)
        n.inputs["Detail"].default_value = 2
        L.new(at("Latka").outputs["Vector"], n.inputs["Vector"])
        vys, sila, hl = n.outputs[0], .35, .006
        c = mix(mat("MULTIPLY", n.outputs[0], .30), c, (.02, .015, .01, 1))
    g = N.new("ShaderNodeNewGeometry")
    zz = N.new("ShaderNodeSeparateXYZ")
    L.new(g.outputs["Normal"], zz.inputs[0])
    n = N.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 26, 3
    t_ = N.new("ShaderNodeTexCoord")
    L.new(t_.outputs["Generated"], n.inputs["Vector"])
    f = mat("ADD", mat("MULTIPLY", zz.outputs[2], .45), n.outputs[0])
    f = mat("GREATER_THAN", f, mat("SUBTRACT", 1.6, mat("MULTIPLY", at("snih", "OBJECT").outputs["Fac"], .9)))
    c = mix(f, c, (.88, .92, .98, 1))
    L.new(c, b.inputs["Base Color"])
    if vys is not None:
        bu = N.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = sila, hl
        L.new(vys, bu.inputs["Height"])
        L.new(bu.outputs[0], b.inputs["Normal"])
    return m


# ============================================================================ ovládání ve scéně
def nacti():
    if "MuzH" not in bpy.data.collections:
        with bpy.data.libraries.load(SOUBOR) as (a, b):
            b.collections = ["MuzH"]
        bpy.context.scene.collection.children.link(bpy.data.collections["MuzH"])


def tridy():
    """Třída MuzH vzniká až ve scéně, protože jadro3d si při načtení zakládá vlastní scénu."""
    from jadro3d import Muz, MIRY, rad, Rx, Rz
    MIRY["H"] = (.955, .087, .900, .290)

    class MuzH(Muz):
        DLAN = (-.77, 0, -.63)

        def __init__(self, kopie, kabat="#1F5A66", sala="#6B4A33", kalhoty="#3B3A40", boty="#A9793F", pasek="#6E4A2C", kozich="#CDB89A", vlas=(1, 1, 1), cepice=None, barva="#8A8F96", palcaky=None, vousy=True, tvar=None, batoh=None):
            """cepice = None | Kulich | Beranice | Slamak (barva = její barva); palcaky, batoh = barva; tvar = {"Nos": .8, …} stálé rysy obličeje."""
            nacti()
            z = bpy.data.objects
            self.arm = z["MuzH_Kostra"].copy()
            self.O = {}
            for n in ("MuzH", "MuzH_Oblicej") + (("MuzH_" + cepice,) if cepice else ()) + ("MuzH_Vlasy",) + (("MuzH_Palcaky",) if palcaky else ()) + (("MuzH_Batoh",) if batoh else ()):
                o = self.O[n] = z[n].copy()
                o.name = f"{n}_{kopie}"
                o.parent, o.modifiers["Armature"].object = self.arm, self.arm
            self.body, self.face = self.O["MuzH"], self.O["MuzH_Oblicej"]
            self.face.data = self.face.data.copy()
            if not vousy:
                m = self.face.modifiers.new("BezVousu", "MASK")
                m.vertex_group, m.invert_vertex_group = "vousy", True
            if cepice in ("Kulich", "Beranice"):
                m = self.O["MuzH_Vlasy"].modifiers.new("PodCepici", "MASK")
                m.vertex_group = "dole"
            self.cepice = self.O.get(f"MuzH_{cepice}")
            for o in (self.arm, *self.O.values()):
                bpy.context.scene.collection.objects.link(o)
                o.hide_render = o.hide_viewport = False
            for n, h in (("kabat", kabat), ("sala", sala), ("kalhoty", kalhoty), ("boty", boty), ("pasek", pasek), ("kozich", kozich)):
                self.body[n] = [float(q) for q in lin(h)]
            for n, o in self.O.items():
                o["snih"], o["vlas"], o["strniste"] = 0., [float(q) for q in vlas], 1. if vousy else .12
                o["barva"] = [float(q) for q in lin(palcaky if n.endswith("Palcaky") else batoh if n.endswith("Batoh") else barva)]
            self.tvar = tvar or {}
            self.priprav(self.face)
            self.osa = {}
            for s, sg in ((".L", 1), (".R", -1)):
                dl = V((sg * self.DLAN[0], *self.DLAN[1:]))
                for n in PRSTY:
                    for j in (1, 2, 3):
                        b = self.arm.data.bones[f"{n}{j}{s}"]
                        d = (b.tail_local - b.head_local).normalized()
                        self.osa[b.name] = self.rest[b.name].transposed() @ d.cross(dl).normalized()
            schovej()

        def pest(self, s, a):
            for n in PRSTY:
                for j in (1, 2, 3):
                    b = f"{n}{j}{s}"
                    self.P[b].rotation_quaternion = Matrix.Rotation(rad(a * (.45 if n == "palec" else 1) + (3 if j == 1 else 0)), 3, self.osa[b]).to_quaternion()

        def zkrut(self, s):
            """Část otočení dlaně přebírá předloktí, jinak by se zápěstí zaškrtilo; u 180° se vrací k nule, aby rukáv neskočil."""
            G, ua, fa, ha = self.G, "upper_arm" + s, "forearm" + s, "hand" + s
            osa = (self.hd[ha] - self.hd[fa]).normalized()
            q = (G[fa].transposed() @ G[ha]).to_quaternion()
            a = (math.degrees(2 * math.atan2(V((q.x, q.y, q.z)).dot(osa), q.w)) + 180) % 360 - 180
            self.toc = {**getattr(self, "toc", {}), s: a}
            G[fa] = G[fa] @ Matrix.Rotation(rad(.6 * a * min(1, (180 - abs(a)) / 50)), 3, osa)
            for b, p in ((fa, ua), (ha, fa)):
                r = self.rest[b]
                self.P[b].rotation_quaternion = (r.transposed() @ G[p].transposed() @ G[b] @ r).to_quaternion()

        def poza(self, pohled=(0, 0), snih=None, videt=True, cepice=True, **kw):
            for o in self.O.values():
                o.hide_render = o.hide_viewport = not videt
                if snih is not None and o["snih"] != snih:
                    o["snih"] = float(snih)
                    o.update_tag()
            if not videt:
                return None
            if self.cepice and not cepice:
                self.cepice.hide_render = self.cepice.hide_viewport = True
            super().poza(**{**self.tvar, **kw})
            for s in (".L", ".R"):
                self.zkrut(s)
                r = self.rest["oko" + s]
                self.P["oko" + s].rotation_quaternion = (r.transposed() @ (Rz(pohled[0]) @ Rx(pohled[1])) @ r).to_quaternion()
            return self.pos

    def schovej():
        for o in bpy.data.collections["MuzH"].objects:          # předloha se nevykresluje
            o.hide_render = o.hide_viewport = True
    return MuzH


if __name__ == "__main__" and "postav" in sys.argv:
    postav()
