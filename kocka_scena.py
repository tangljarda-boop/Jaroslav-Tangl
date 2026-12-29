"""Režie filmu „Výchova kočky“ (60 s, na výšku): Marmodl vypráví, jak má Arnyho skvěle vychovaného, a on za jejími zády dělá přesný opak.
Časy záběrů se počítají ze začátků a délek vět; hotový hlas (kocka_hlas/slova.json) tak jen posune střihy.
Spuštění: POSTEL_OUT=složka [ST=časy] blender -b --factory-startup -P kocka_scena.py -- <část> <částí>
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kocka_veci import *          # noqa: E402,F403
from kocka_cas import *           # noqa: E402,F403 (až po rekvizitách: ZAC a S patří větám)

# ============================================================================ herci a pusy podle hlasu
J, M, K, A = Muz("Jarpos"), Muz("Marmodl"), Muz("Kubmod"), Kocour()
MIRY.update({J: (.942, .12, .94, .31), M: (.892, .12, .90, .30), K: (.538, .069, .525, .225)})
SIRE = {J: .125, M: .105, K: .085}
CEL = lambda jm: [o for o in bpy.data.collections[jm].objects if o.type in ("MESH", "FONT")]
LIDE = {J: CEL("Jarpos"), M: CEL("Marmodl"), K: CEL("Kubmod"), A: [A.body, A.face]}
for v_ in LIDE.values():
    do_svetla(*v_)
for q_ in (*J.keys, *M.keys, *K.keys, *A.keys):
    q_.slider_min, q_.slider_max = -1, 3
USTA = {c: np.zeros(int(KONEC * FPS) + 3) for c in "MA"}
for i_, (kdo_, txt_, _, _) in enumerate(VETY):
    U_, n0_ = USTA[kdo_], round(ZAC[i_] * FPS)
    if SLOVA:
        a_ = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HLASY}/L{i_:02d}.mp3", "-ac", "1", "-ar", "2400", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        e_ = np.sqrt(np.convolve(a_ ** 2, np.ones(120) / 120, "same"))[::100]
        e_ = np.minimum(1, e_ / max(np.sort(e_)[int(.9 * len(e_))], 1e-6))
    else:
        x_ = np.arange(int(DEL[i_] * FPS)) / FPS
        e_ = np.clip(.45 + .4 * np.sin(x_ * 26) + .25 * np.sin(x_ * 41 + 1), 0, 1)
    U_[n0_:n0_ + len(e_)] = np.maximum(U_[n0_:n0_ + len(e_)], e_[:len(U_) - n0_])


def w(t, t0, t1=1e9, a=.22, b=.26):
    """Náběh a doznění: 0 → 1 mezi t0 a t0+a, zpět od t1."""
    return float(k(t, (t0, 0.), (t0 + a, 1.), (t1, 1.), (t1 + b, 0.)))


def pop(t, t0, t1=1e9):
    """Vyskočení věci: 0 → 1 s malým přeskokem v t0, v t1 zase zmizí."""
    return float(k(t, (t0, 0.), (t0 + .14, 1.14, "o"), (t0 + .24, 1.), (t1, 1.), (t1 + .09, 0., "i")))


usta = lambda t, c: float(np.interp(t * FPS, np.arange(len(USTA[c])), USTA[c]))
mrkani = lambda t, posun=0.: mrk(t, *(posun + 2.9 * i + .7 * math.sin(i * 2.3 + posun) for i in range(0, 22)))
smer = lambda a, b, u: tuple(V(a).lerp(V(b), u))


def tvar(t, c="M", usm=.5, **kw):
    """Obličej mluvčího: pusa podle hlasu, úsměv ustupuje slabikám, oči mrkají; c = None němá postava."""
    u = usta(t, c) if c else 0.
    d = dict(Usmev=usm * (1 - .45 * u), Udiv=.85 * u, OboNahoru=.2 + .35 * u, Mrk=mrkani(t, {"M": .9, None: 1.7}.get(c, 0)))
    d.update(kw)
    return d


def prostor(x, y, yaw, z=0.):
    """Bod a směr v prostoru těla → svět."""
    return lambda *p: tuple(tel(x, y, yaw, p) + V((0, 0, z))), lambda *v: tuple(Rz(yaw) @ V(v))


def stuj(q, x, y, yaw=0, z=0., **kw):
    """Stojí, ruce podél těla; L, R body a Ld, Rd, Lp, Rp, Lpole, Rpole, kolena směry v prostoru těla."""
    b, n = prostor(x, y, yaw, z)
    d = stoj(q, x, y, yaw)
    for s, sg in (("L", 1), ("R", -1)):
        d["f" + s] = (*tel(x, y, yaw, (sg * SIRE[q], -sg * .015, MIRY[q][1])), yaw + sg * 9, 0)
    for c in ("hip", "L", "R", "fL", "fR"):
        d[c] = (*d[c][:2], d[c][2] + z, *d[c][3:])
    for a, v in kw.items():
        d[a] = b(*v) if a in ("L", "R") else n(*v) if a in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena") else v
    return d


def boky(d, dz=0., dx=0., dy=0., yaw=0.):
    """Posune boky (přikrčení, náklon) o vektor v prostoru těla."""
    q = Rz(yaw) @ V((dx, dy, 0))
    d["hip"] = (d["hip"][0] + q.x, d["hip"][1] + q.y, d["hip"][2] + dz)
    return d


def hraj(q, d):
    """Zapózuje člověka; Marmodl se za hlavou dohoupnou vlasy."""
    q.poza(**d)


def vlasy(p, t):
    """Marmodl s pohybem vlasů: p(t) → póza; prameny zaostávají za hlavou."""
    M.poza(**p(t - .09))
    a = M.bod("head", (0, 0, 1.55))
    Ga = M.G["head"].copy()
    M.poza(**p(t))
    b = M.bod("head", (0, 0, 1.55))
    Gb = M.G["head"]
    v = (Gb.transposed() @ (a - b)) * 1.6
    ot = Ga.transposed() @ Gb
    kr = math.degrees(math.atan2(ot[1][0], ot[0][0])) * .8
    svisle = Gb.transposed() @ V((0, 0, -1))                   # náklon hlavy: vlasy visí dál dolů
    for jm, sg in (("vlasy_zada", 1), ("vlasy_L", 1), ("vlasy_P", 1)):
        for i, f in ((1, .5), (2, .9), (3, 1.2)):
            c = M.P.get(f"{jm}{i}")
            if c is None:
                continue
            rx = math.degrees(math.atan2(-(svisle.y * .45 + v.y * 2.2), 1)) * f
            ry = math.degrees(math.atan2(svisle.x * .45 + v.x * 2.2 + rad(kr) * .3 * (1 if jm != "vlasy_zada" else -1), 1)) * f
            rx = max(-6, min(30, rx)) if jm != "vlasy_zada" else max(-30, min(4, rx))      # nezajet do těla
            R_ = M.rest[c.name]
            c.rotation_quaternion = (R_.transposed() @ (Rx(-rx if False else rx * -1) @ Ry(-max(-22, min(22, ry)))) @ R_).to_quaternion()


def arny(t, kde, yaw=0, akce=("Sed", 60), **kw):
    """Kocour: ocas se vlní, mrká, pusa podle hlasu."""
    u = usta(t, "A")
    d = dict(kde=kde, yaw=yaw, akce=akce, mavni=(9, t * 4), Zornice=.5, Usmev=.35 * (1 - u), Mnau=.75 * u, Mrk=mrkani(t, 2.0))
    d.update(kw)
    A.poza(**d)


W_ = np.array([[(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b] for a in (0, .25, .5, .75, 1) for b in (.15, .35, .5, .65, .85, 1)])


def _vysunuti(q, *skupiny):
    """Mezipolohy výrazů vedou rovně pod vypouklým povrchem: po každé póze se plochy `co` (a s nimi `nese`) vysunou těsně před `pred`.
    skupiny = (jméno tvaru, co, nese, pred, mezera, kdy); plochy jsou čtveřice vrcholů, pred(tvar) vrací strom ploch."""
    o, puvodni = q.face, q.poza
    B = {n.name: np.array([d.co[:] for d in n.data]) for n in q.keys}
    B0, K_ = B.pop("Basis"), []
    for jm, _, nese, *_ in skupiny:
        n = o.shape_key_add(name=jm, from_mix=False)
        n.slider_max = 2
        for v in {int(x) for x in nese.ravel()}:
            n.data[v].co = B0[v] + [0, -.01, 0]
        K_.append(n)

    def poza(*a, **kw):
        for n in ("PohledL", "PohledP"):                                             # při mrknutí se oči vracejí doprostřed
            kw[n] = kw.get(n, 0) * (1 - .8 * min(1, max(0, kw.get("Mrk", 0))))
        ven = puvodni(*a, **kw)
        if kw.get("videt", True):
            H = {n: q.keys[n].value for n in B}
            P_ = B0 + sum(h * (B[n] - B0) for n, h in H.items())
            for n, (_, co, nese, pred, mezera, kdy) in zip(K_, skupiny):
                n.value = 0
                if (sila := kdy(H)) > 0:
                    st, Q_ = pred(P_), P_[co]
                    n_ = np.cross(Q_[:, 1] - Q_[:, 0], Q_[:, 2] - Q_[:, 0])
                    Q_ = Q_[np.abs(n_[:, 1]) > .5 * np.linalg.norm(n_, axis=1)]                 # boky zahnuté dozadu smějí být zapuštěné
                    z_ = [x[1] - h.y for x in np.einsum("wk,qkc->qwc", W_, Q_).reshape(-1, 3) if (h := st.ray_cast(V((x[0], -.6, x[2])), V((0, 1, 0)))[0])]
                    n.value = sila * min(1.8, max(0, max(z_, default=0) + mezera) / .01)
                    P_[np.unique(nese)] -= [0, .01 * n.value, 0]                     # další skupina už počítá s vysunutou
        return ven
    q.poza = poza


def _obliceje():
    from mathutils.bvhtree import BVHTree
    strom = lambda pl: (lambda P_: BVHTree.FromPolygons(P_.tolist(), pl.tolist()))

    def plochy(q, *m):
        me = q.face.data
        return np.array([(*p.vertices[:], p.vertices[-1])[:4] for p in me.polygons if len(p.vertices) < 5 and me.materials[p.material_index].name.split(".")[0].split("_", 1)[1] in m])

    def hybe(q, jm, pl):
        a, b = (np.array([d.co[:] for d in q.keys[n].data]) for n in (jm, "Basis"))
        return pl[(np.abs(a - b).max(1) > 1e-6)[pl].all(1)]
    vicka = lambda q, oko: (plochy(q, "vicko"), np.vstack((plochy(q, "vicko"), hybe(q, "Mrk", plochy(q, "cerna")))), strom(oko))
    cerna, duha, pusa = plochy(A, "cerna"), plochy(A, "oko"), plochy(A, "pusa", "jazyk")
    zorn = hybe(A, "Zornice", cerna)
    brada = BVHTree.FromPolygons([v.co[:] for v in A.body.data.vertices], [p.vertices[:] for p in A.body.data.polygons])
    _vysunuti(A, ("VenPusa", pusa, np.vstack((pusa, hybe(A, "Mnau", cerna))), lambda P_: brada, .0012, lambda H: max(H["Mnau"], H["Udiv"]) > .02),
              ("VenZornice", zorn, np.vstack((zorn, hybe(A, "PohledL", plochy(A, "bila")))), strom(duha), .0004, lambda H: 1),
              ("VenVicka", *vicka(A, np.vstack((duha, zorn, hybe(A, "PohledL", plochy(A, "bila"))))), .0006, lambda H: max(H["Mrk"], H["Privrene"]) > .02))
    for q in (J, M, K):
        d_ = plochy(q, "duhovka")
        X = np.array([v.co[:] for v in q.face.data.vertices])[d_]
        n_ = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
        vpredu = d_[n_[:, 1] < -.45 * np.linalg.norm(n_, axis=1)]                 # jen líc duhovky, okraj koule smí být zapuštěný
        oko = np.vstack([hybe(q, "PohledL", plochy(q, m)) for m in ("duhovka", "cerna", "zuby")])
        _vysunuti(q, ("VenOci", vpredu, oko, strom(plochy(q, "oko_bila")), .0004, lambda H: max(H["PohledL"], H["PohledP"], H["Soustredeni"]) > .02),
                  ("VenVicka", *vicka(q, np.vstack((oko, plochy(q, "oko_bila")))), .0006, lambda H: H["Mrk"] > .02))


_obliceje()


def na_hlavu(o, off=(0, 0, 0), X=Matrix.Identity(4), b="head"):
    """Přilepí věc na kocourovu hlavu (nebo jinou kost); off = místo v klidovém postoji kocoura."""
    bpy.context.view_layer.update()
    o.matrix_world = A.arm.matrix_world @ A.P[b].matrix @ A.arm.data.bones[b].matrix_local.inverted() @ T(off) @ X
    return o


def na_kost(o, q, b, off, X=Matrix.Identity(4)):
    """Přilepí věc na kost člověka; off = místo v klidové póze."""
    o.matrix_world = T(q.pos[b]) @ q.G[b].to_4x4() @ T(-q.hd[b]) @ T(off) @ X
    return o


ruka = lambda q, s: q.dlan("." + s)


def drz(o, kde, osa, otoc=0., posun=(0, 0, 0), mer=1.):
    """Věc v ruce: počátek v bodě kde, její osa Z míří podle osa."""
    R_ = V(osa).to_track_quat("Z", "Y").to_matrix() @ Rz(otoc)
    o.matrix_world = T(V(kde) + R_ @ V(posun)) @ R_.to_4x4() @ Z4(mer)
    return o


def pad(t, t0, a, v=(0, 0, 0), ot=(0, 0, 0), zem=0.):
    """Volný pád věci od t0: vrací (matice, dopadlo?)."""
    u = max(0, t - t0)
    p = V(a) + V(v) * u - V((0, 0, 4.905 * u * u))
    return T(p) @ (Rz(ot[2] * u) @ Rx(ot[0] * u) @ Ry(ot[1] * u)).to_4x4(), p.z < zem


def osy(f, u=(0, 0, 1)):
    """Natočení kocoura: dívá se směrem f, hřbet (temeno) má směrem u."""
    f, u = V(f).normalized(), V(u)
    u = (u - f * u.dot(f)).normalized()
    return Matrix(((-f).cross(u), -f, u)).transposed()


def krout(kosti, D):
    """Rozloží natočení D rovnoměrně na řetěz kostí kocoura."""
    q = Quaternion().slerp(D.to_quaternion(), 1 / len(kosti)).to_matrix()
    for b in kosti:
        r_ = A.rest[b]
        A.P[b].rotation_quaternion = (r_.transposed() @ q @ r_).to_quaternion() @ A.P[b].rotation_quaternion


def tlama_bod():
    """Místo těsně před Arnyho tlamou."""
    bpy.context.view_layer.update()
    return (A.arm.matrix_world @ A.P["head"].matrix @ A.arm.data.bones["head"].matrix_local.inverted()) @ V((0, -.245, .335))


def packa(n, bod, Q=None):
    """Tlapka n („P.L“, „Z.R“…) na bod ve světě; Q = natočení chodidla (osy), jinak jako tělo."""
    b, Mi = "tlapka_" + n, A.M.transposed()
    A.P[b].location = A.rest[b].transposed() @ (Mi @ (V(bod) - A.arm.location) - A.hd[b])
    if Q is not None:
        A.P[b].rotation_quaternion = (A.rest[b].transposed() @ Mi @ Q @ A.rest[b]).to_quaternion()


SK_BYT = {n for n in SVET if n not in ("chodba", "okousane")}


PRESUN = {n: SVET[n] for n in ("konvice", "zidle0", "zidle1", "garnyz")}


def zidle_na(i, x, y, yaw):
    """Přenese židli i na jiné místo."""
    a, b, c = ((XS - .82, YS + .02, 90), (XS + .82, YS + .02, -90))[i]
    for o in SVET[f"zidle{i}"]:
        o.matrix_world = T(x, y) @ R4(yaw - c) @ T(-a, -b)


def patri(n, co):
    return any(n == c or n.startswith(c) and n[len(c)] in "_0123456789" for c in co)


def scena(kdo=(), co=(), bez=(), kde="byt"):
    """Kdo a co je v záběru; bez = skupiny zařízení, které by překážely; ostatní se schová."""
    kam.data.clip_start = .03
    for q, v in LIDE.items():
        for o in v:
            o.hide_render = o.hide_viewport = q not in kdo
    for n, o in VECI.items():
        o.hide_render = not patri(n, co)
    for n, v in SVET.items():
        h = n != "chodba" if kde == "chodba" else n not in SK_BYT and n not in co or patri(n, bez)
        for o in v:
            o.hide_render = h
    for n, v in PRESUN.items():                                # přestavěný nábytek zpátky na místo
        for o in v:
            o.matrix_world = Matrix.Identity(4)
    BATERKA.data.energy = 0
    MOC.show_render = MOC.show_viewport = False
    for q in (J, M, K):
        jen_cast(q)
        q.arm.matrix_world = Matrix.Identity(4)


def zabery(Z):
    """Vrátí funkci nastav(t): pustí záběr, do kterého čas t patří."""
    for (_, b, _), (c, _, _) in zip(Z, Z[1:]):
        assert abs(b - c) < 1e-6, (b, c)

    def nastav(t):
        for a, b, f in Z:
            if a <= t < b or b >= KONEC and t >= a:
                SNEZ.set(t), PRSL.set(t)
                return f(t)
    return nastav


STUL_ = ("stul", "zidle")

# ============================================================================ A – úchvatný začátek
XA, YA = -1.95, 2.14                                           # osa záběru a místo Arnyho na lince


def a1(t):
    """Marmodl se ptá diváků, Arny za ní shazuje jednu skleničku za druhou."""
    nalada(0)
    scena((M, A), ("sklenice0", "sklenice1", "vaza", "strepy"), STUL_ + ("lampy",))
    X = [-1.82, -1.70, -1.57]
    T_ = [-.13, .98, 2.02]                                      # kdy věc přepadne přes hranu
    C = [t0 + .43 for t0 in T_]
    leknuti = sum(puls(t, c + .02, .05, .06, .30) for c in C[:2])

    def p(t):
        d = stuj(M, XA - .18, 1.42, 3 + 3 * math.sin(t * 1.3), bend=2 + 1.2 * math.sin(t * 2.1), twist=2 * math.sin(t * 1.7), hlava=(-2 + 5 * math.sin(t * 2.0), -1 + 3 * math.sin(t * 3.1)), tilt=5 * math.sin(t * 1.5),
                 L=(.15 + .03 * math.sin(t * 5), -.27, 1.10 + .05 * math.sin(t * 4.2)), R=(-.15 - .03 * math.sin(t * 4.4), -.27, 1.11 + .05 * math.sin(t * 4.9 + 1)), Ld=(-.20, -.65, .55), Rd=(.20, -.65, .55), Lp=(-.6, 0, .7), Rp=(.6, 0, .7),
                 Lpole=(.8, .3, -.6), Rpole=(-.8, .3, -.6), pest=(16, 16), ramena=9 * leknuti)
        return d
    f = tvar(t, usm=.75)
    f["Mrk"] = max(f["Mrk"], .75 * leknuti)
    f["OboNahoru"] += .5 * leknuti
    vlasy(lambda t: {**p(t), **f}, t)
    i = 0 if t < .42 else 1 if t < 1.42 else 2                  # tlapka: na skleničku, dotlačit, zpátky
    dot = [k(t, (-.6, 0.), (-.30, 0.), (T_[0], 1., "i"), (.10, 1.), (.40, -1.)), k(t, (.42, -1.), (.66, 0.), (.74, 0.), (T_[1], 1., "i"), (1.12, 1.), (1.40, -1.)), k(t, (1.42, -1.), (1.62, 0.), (1.72, 0.), (T_[2], 1.), (2.6, 1.))][i]
    zd = max(0, -dot)
    sah = V(((float(k(t, (.24, X[0]), (.58, X[1]))) if i < 2 else X[2]) + 1.68, -.155 - .085 * max(0, dot) + .03 * zd, .055 + .05 * zd))
    if i < 2:
        tl = {"P.R": (*sah, -12)}
    else:                                                       # pravou položí, levou zvedne
        vym = float(k(t, (1.42, 0.), (1.60, 1.)))
        tl = {"P.L": (*V((.05, -.11, 0)).lerp(sah, vym), -12 * vym)}
        if vym < 1:
            tl["P.R"] = (*V((X[1] + 1.68, -.125, .105)).lerp(V((-.05, -.11, 0)), vym), 12 * (vym - 1))
    arny(t, (-1.68, YA, DES), 0, tlapky=tl, krk=(0, 2, 0), hl=(float(k(t, (.0, 0.), (.45, 0.), (.6, -10.), (.8, 0.), (1.45, 0.), (1.58, 9.), (1.75, 0.))), 0, 4 * math.sin(t * 2)), Privrene=.42, Usmev=.25, Zornice=.35, Mrk=puls(t, 1.52, .09, .05, .12), mavni=(11, t * 3.2))
    for j, n in enumerate(("sklenice0", "sklenice1", "vaza")):
        if t < T_[j]:
            d_ = [k(t, (-.30, 0.), (T_[0], 1., "i")), k(t, (.74, 0.), (T_[1], 1., "i")), k(t, (1.72, 0.), (T_[2], 1.))][j]
            VECI[n].matrix_world = T(X[j], 1.965 - .035 * d_, DES)
        else:
            m, dole = pad(t, T_[j], (X[j], 1.915, DES), (0, -.32, 0), (150, 0, 0))
            VECI[n].matrix_world, VECI[n].hide_render = m, dole
        STR[j].set(t, C[j], (X[j], 1.79, .02), 1.1, 4.4)
    kamera((XA + .02 * t, -.50 + .05 * t, 1.47), (XA, 2.0, 1.235), k(t, (0, 43.), (2.6, 40.5, "l")), roll=.4 * math.sin(t * 40) * sum(puls(t, c, .01, .02, .12) for c in C[:2]))
    svetla(1.25, 1.1)


def klek(q, x, y, yaw=0, z=0., **kw):
    """Klečí vzpřímeně, ruce volně před sebou."""
    m = MIRY[q][0] / .538
    b, n = prostor(x, y, yaw, z)
    d = dict(hip=b(0, 0, .285 * m), yaw=yaw, pitch=0, bend=8, twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=b(.20 * m, -.18 * m, .36 * m), R=b(-.20 * m, -.18 * m, .36 * m), Ld=n(-.2, -.9, -.3), Rd=n(.2, -.9, -.3), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=n(.9, .3, -.4), Rpole=n(-.9, .3, -.4), pest=(20, 20),
             fL=(*b(.085 * m, .10 * m, .070 * m), yaw + 6, 58), fR=(*b(-.085 * m, .10 * m, .070 * m), yaw - 6, 58), kolena=n(0, -1, -.5))
    for a, v in kw.items():
        d[a] = b(*v) if a in ("L", "R") else n(*v) if a in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena") else v
    return d


def ctyri(q, x, y, yaw=0, krok=0., **kw):
    """Na všech čtyřech jako pes; krok = fáze běhu."""
    m = MIRY[q][0] / .942
    b, n = prostor(x, y, yaw)
    s = math.sin(krok)
    d = dict(hip=b(0, 0, (.50 + .02 * abs(s)) * m), yaw=yaw, pitch=66, bend=8, twist=0, side=0, hlava=(0, -58), tilt=0, ramena=0, L=b(.20 * m, (-.56 - .10 * s) * m, .07 + .06 * max(0, s)), R=b(-.20 * m, (-.56 + .10 * s) * m, .07 + .06 * max(0, -s)), Ld=n(.1, -1, -.05), Rd=n(-.1, -1, -.05), Lp=(0, 0, -1), Rp=(0, 0, -1),
             Lpole=n(.5, .8, 0), Rpole=n(-.5, .8, 0), pest=(14, 14), fL=(*b(.12 * m, (.40 + .08 * s) * m, .10), yaw + 5, 66), fR=(*b(-.12 * m, (.40 - .08 * s) * m, .10), yaw - 5, 66), kolena=n(0, -.6, -1))
    for a, v in kw.items():
        d[a] = b(*v) if a in ("L", "R") else n(*v) if a in ("Ld", "Rd", "Lp", "Rp", "Lpole", "Rpole", "kolena") else v
    return d


def sed_gauc(q, x, t, y=1.30, **kw):
    """Kubmod sedí na gauči, nohy mu visí."""
    d = dict(hip=(x, y, SED + .070), yaw=0, pitch=-4, bend=6 + .5 * math.sin(t * 2 + x), hlava=(0, 0), L=(x + .11, y - .20, SED + .135), R=(x - .11, y - .20, SED + .135), Ld=(-.2, -.9, -.2), Rd=(.2, -.9, -.2), Lp=(0, 0, -1), Rp=(0, 0, -1), Lpole=(.8, .3, -.6), Rpole=(-.8, .3, -.6),
             pest=(20, 20), fL=(x + .085, y - .285 - .03 * math.sin(t * 3), .345, 8, 14 + 8 * math.sin(t * 3)), fR=(x - .085, y - .285 + .03 * math.sin(t * 3), .345, -8, 14 - 8 * math.sin(t * 3)), kolena=(0, -1, .4))
    d.update(kw)
    return d


def smich(t, f=5.2):
    """Smích: chvění těla a pusa dokořán."""
    s = .5 + .5 * math.sin(2 * math.pi * f * t)
    return dict(bend=10 + 5 * s, Udiv=.55 + .35 * s, Usmev=1., Mrk=.55 + .25 * s, OboNahoru=.6)


XR, YR = 1.70, -.50                                            # Arnyho místo na koberci


def a2(t):
    """Aport: Jarmod hází míček, kočka se nehne – a tak si pro něj doběhne sám."""
    u = t - S(1)
    nalada(0)
    scena((J, K, A), ("micek",), ("stolek", "lampy"))
    X = 2.14
    vybeh = k(u, (1.05, 0.), (1.55, 1., "i"))
    vrat = k(u, (1.66, 0.), (2.08, 1., "o"))
    def stoji(u):
        hod, cekani, dr = k(u, (-.1, .15), (.12, 1., "o")), w(t, S(1) + .55), k(u, (.88, 0.), (1.05, 1., "i"))
        d = stuj(J, X, .28, -34, bend=14 + 10 * hod + 6 * cekani + 46 * dr, twist=-24 + 44 * hod, hlava=(-6, 10 - 40 * dr), R=smer((-.16 - .10 * hod, .10 - .72 * hod, 1.62 - .30 * hod - .10 * cekani), (-.22, -.62, .30), dr), Rd=(.1, -.8, .4 - .5 * hod - .4 * dr), L=smer((.30, .02, 1.02), (.22, -.62, .30), dr), Lpole=(.9, .4, -.3), pest=(20, 40 - 30 * hod), kolena=(0, -1, .1))
        boky(d, -.16 - .24 * dr)
        return {**d, **tvar(t, None, .8, Udiv=.45 * (1 - cekani), OboNahoru=.7)}
    def v_dlani(d):
        hraj(J, d)
        return V(ruka(J, "R")) + V((0, -.03, .04))
    A0 = v_dlani(stoji(.12))                                   # odkud míček vyletí
    if u < 1.66:                                               # z podřepu plynule přepadne na všechny čtyři a vyběhne
        dlan_ = v_dlani(smes(stoji(u), {**ctyri(J, X - 2.4 * vybeh, .30 - .15 * vybeh, -90, u * 24), "hlava": (0, -50), **tvar(t, None, .9)}, float(k(u, (.98, 0.), (1.24, 1.)))))
    else:
        mava = math.sin(t * 15) * (u > 2.05)
        po, s = float(k(u, (2.02, 0.), (2.36, 1.))), math.sin(min(u, 2.08) * 22)      # psí poklona: hruď ke koberci, zadek nahoře
        d = ctyri(J, .45 + .73 * vrat, .10, 26, hlava=(12 + 4 * mava * (1 - po), -56 - 44 * po), twist=3 * mava, side=3 * mava, tilt=-10 * vrat, pitch=66 + 59 * po, pest=(14, 14),
                  L=(.20 - .18 * po, -(.56 + .10 * s) * (1 - po) - .74 * po, .07 + .06 * max(0, s) * (1 - po)), R=(-.20 - .06 * po, -(.56 - .10 * s) * (1 - po) - .72 * po, .07 + .06 * max(0, -s) * (1 - po)),
                  Lpole=(.5 - .1 * po, .8, -.3 * po), Rpole=(-.5 - .3 * po, .8 - .4 * po, 0))
        d["hip"] = (*d["hip"][:2], .50 - .04 * po)
        hraj(J, {**d, **tvar(t, None, 1., Udiv=.75, OboNahoru=.8, PohledL=.6)})
    hraj(K, {**sed_gauc(K, 1.30, t, L=(1.36, 1.05, SED + .20), R=(1.24, 1.05, SED + .20), Ld=(-.9, -.3, .1), Rd=(.9, -.3, .1)), **smich(t)})
    if u < .12:
        VECI["micek"].matrix_world = T(dlan_)
    elif u < 1.66:
        VECI["micek"].matrix_world = T(oblouk(u, .12, .66, A0, (-.1, -.95, .06)) if u < .66 else V((-.4, -1, .06)))
    else:
        VECI["micek"].matrix_world = T(J.bod("head", (0, -.17, 1.58)))
    y_ = float(k(u, (-.1, 24.), (.12, 22.), (.52, -40.), (.80, -40.), (1.0, 0.), (1.32, 0.), (1.45, 14.), (1.62, -30.), (1.95, -34.), (3.0, -34.), (3.2, 0.)))        # nakonec spiklenecky na diváka
    pac = float(k(u, (2.26, 0.), (2.46, 1.)))
    klep = abs(math.sin((u - 2.46) * 11)) * (u > 2.46)
    hlad = V((-.05, -.11, 0)).lerp(J.bod("head", (.075, -.07, 1.87)) - V((XR, YR, .012)), pac) + V((0, 0, .06 * math.sin(math.pi * pac) + .05 * klep))
    arny(t, (XR, YR, .012), 0, krk=(y_ * .45, -4 - 8 * w(u, 1.72), 0), hl=(y_ * .55, 0, 0), PohledP=max(0, -y_ / 40) * .8, PohledL=max(0, y_ / 40) * .8, Privrene=.38, Usmev=.15 + .5 * pac, Mrk=puls(u, 1.08, .10, .07, .14), Zornice=.3,
         tlapky={"P.R": (*hlad, -20 * pac)} if pac > .01 else None)
    bl = float(k(u, (2.1, 0.), (3.9, 1., "o")))                  # pomalý nájezd na „hodného pejska“
    kamera((XR - .13 - .08 * bl, -2.62 + .05 * u + .40 * bl, .66 - .06 * bl), (XR - .11 - .08 * bl, 0, .56 - .34 * bl), 45, roll=k(u, (0, 0.), (3, 1.)))
    svetla(1.2, 1.1)


def usate(t, zi=0.):
    """Čelenka s psíma ušima: po dosednutí se plácne a dohoupe."""
    na_hlavu(VECI["celenka"], (0, -.085, .425), Rx(-4).to_4x4())
    for o, sg in zip(PSI_U, (1, -1)):
        na_hlavu(o, (sg * .088, -.115, .490), Ry(sg * (zi - 6)).to_4x4())
    na_hlavu(VECI["obojek"], (0, -.100, .290), Rx(16).to_4x4() @ Z4((1.16, 1.22, 1.1)), "krk2")


def a3(t):
    """No dovol?! – detail uraženého kocoura s nasazenýma psíma ušima."""
    u = t - S(2)
    nalada(0)
    scena((A,), ("celenka", "psi_ucho", "obojek"), ("stolek", "lampy"))
    ot = k(u, (-.08, 0.), (.55, 0.), (.75, 1.))
    arny(t, (XR, YR, .012), k(u, (-.1, 6.), (.2, 0., "o")), krk=(0, -6 + 4 * ot, 0), hl=(0, -2, k(u, (.0, 0.), (.12, 7., "o"), (.5, 5.))), Udiv=max(.5 * w(u, .02, .5), .8 * usta(t, "A")), Zornice=1. - .7 * ot, Privrene=.55 * ot, usi=26 * ot, Usmev=0, Mrk=puls(u, .62, .06, .03, .08))
    usate(t, dozniva(t, S(2) - .1, 34, 3.4, 4.2) + 10 * usta(t, "A"))
    kamera((XR + .02, k(u, (-.1, -1.72), (.14, -1.46, "o"), (1.2, -1.40, "l")), .40), (XR, YR, .328), 37, roll=k(u, (-.1, -4.), (.14, 0., "o")))
    svetla(1.35, 1.2)


# ============================================================================ B – kniha a závěs
XB = 1.33
XZ_ = (TRH.A_ + TRH.B_) / 2


def b_m(t, x=1.50, y=.62, dz=0.):
    """Marmodl s knihou VÝCHOVA KOČEK u ramene."""
    def p(t):
        s = math.sin
        ukaz = w(t, slovo(3, 7) - .1, E(3))
        d = stuj(M, x, y, -5, bend=1 + s(t * 2), twist=2 * s(t * 1.6), hlava=(3 + 4 * s(t * 1.9), -2 + 3 * s(t * 2.8)), tilt=-3 + 5 * s(t * 1.4), R=(-.20, -.27, 1.18 + dz + .015 * s(t * 3)), Rd=(.55, -.12, .45), Rp=(.0, -.55, .85), Rpole=(-.8, .2, -.7),
                 L=(.06 + .16 * (1 - ukaz), -.30, 1.10 + dz + .10 * ukaz + .04 * s(t * 4.5)), Ld=(-.65, -.45, .55), Lp=(-.3, .3, -.9), Lpole=(.8, .3, -.6), pest=(20, 14))
        return d
    return p


def kniha_m():
    """Kniha stojí na Marmodlině pravé dlani, obálkou ke kameře."""
    c = ruka(M, "R")
    VECI["kniha_k"].matrix_world = T(c + V((.015, -.052, .112))) @ R4(-6, 6, -5)
    VECI["kniha_k_o"].hide_render = False


def visi(t, zp, **kw):
    """Arny visí drápy na závěsu (přední tlapky ve výšce zp) a ohlíží se na diváky."""
    arny(t, (XZ_, YZ - .175, zp - .30), 180, pitch=-84, akce=("Idle", 1), tlapky={"P.L": (.060, -.30, .0), "P.R": (-.060, -.30, .0), "Z.L": (.07, .02, .01), "Z.R": (-.07, .05, .01)}, **{**dict(krk=(-52, 0, 0), hl=(-62, 6, 0), mavni=(16, t * 6), Zornice=1., Udiv=.5, usi=16, Usmev=0), **kw})


def b1(t):
    """Dá se kočka vychovat? Za jejími zády sjíždí Arny po závěsu a páře ho."""
    u = t - S(3)
    nalada(0)
    scena((M, A), ("kniha_k", "trhany"), ("stolek", "lampy", "zavesL", "k_zaves2"))
    f = tvar(t, usm=.55)
    vlasy(lambda t: {**b_m(t)(t), **f}, t)
    kniha_m()
    D_ = E(3) - S(3)
    zp = float(k(u, (-.1, 2.34), (.45, 2.32), (.62, 2.18, "i"), (.95, 2.12), (1.15, 1.86, "i"), (1.55, 1.80), (1.8, 1.50, "i"), (2.2, 1.45), (D_ - .05, 1.08, "i"), (D_ + .5, 1.05)))
    TRH.set(zp, t)
    visi(t, zp, Udiv=.35 + .4 * w(u, .5, .7), krk=(-52 + 4 * math.sin(t * 9), 0, 0))
    kamera((XB + .02, -1.30 + .06 * u, 1.45), (XB, 2.4, 1.36), k(u, (0, 45.), (3.6, 42., "l")))
    svetla(1.25, 1.1, -1)


def garnyz_pad(u0):
    """Garnýž: levý konec se utrhne a dopadne za gauč."""
    a = k(u0, (0, 0.), (.52, 27., "i"), (.62, 24.), (.74, 27., "i"))
    c = V((OK_O[1] + .24, YZ - .12, 2.50))
    m = T(c + V((0, -.10 * min(1, max(0, u0) / .5), 0))) @ Ry(-a).to_4x4() @ T(-c)
    for o in SVET["garnyz"]:
        o.matrix_world = m
    return a / 27


def b2(t):
    """Já osobně si myslím, že ano – garnýž spadne a Arny si odnáší kus záclony jako závoj."""
    u = t - S(4)
    nalada(0)
    T0 = .42
    scena((M, A), ("kniha_k", "trhany", "zavoj"), ("stolek", "lampy", "zavesL", "k_zaves2", "zavesP"))
    f = tvar(t, usm=.9)
    ulek = puls(u, T0 + .52, .05, .05, .30)

    def p(t):
        d = b_m(t, 1.52, .62, -.12)(t)
        d["hlava"], d["ramena"], d["bend"] = (d["hlava"][0], -7 + 3 * math.sin(t * 3)), 10 * puls(t, S(4) + T0 + .52, .05, .05, .30), -3
        return d
    f["Mrk"] = max(f["Mrk"], .9 * ulek, 0.)
    vlasy(lambda t: {**p(t), **f}, t)
    kniha_m()
    q = garnyz_pad(u - T0)
    vyskok = k(u, (T0 + .62, 0.), (T0 + .95, 1., "o"))
    TRH.set(1.08, t, pad=float(k(u, (T0, 0.), (T0 + .50, 1., "i"))))
    if u < T0 + .60:
        z_ = 1.06 - 4.9 * max(0, u - T0) ** 2
        VECI["zavoj"].hide_render = True
        visi(t, max(.3, z_), Udiv=.9)
    else:
        arny(t, (1.03, 1.735, .885 - .55 * (1 - vyskok)), 8, krk=(4, -4, 0), hl=(0, 0, 9 * w(u, T0 + 1.05)), Privrene=.45, Usmev=.8, Zornice=.4, Mrk=puls(u, T0 + 1.25, .08, .05, .1))
        na_hlavu(VECI["zavoj"], (0, -.10, .39), Rx(4).to_4x4())
    kamera((XB, k(u, (0, -.80), (2.4, -.68, "l")), 1.50), (XB + .01, 2.0, 1.36), 43, roll=.7 * math.sin(t * 45) * puls(u, T0 + .52, .01, .03, .2))
    svetla(1.3, 1.1, -1)


# ============================================================================ C – hnědá bestie
XK_ = XC - .42


def zadni(t, x, y, yaw, **kw):
    """Naježená kočka: hřbet do oblouku, ocas jako kartáč."""
    arny(t, (x, y, 0), yaw, akce=("Idle", 1), **{**dict(telo=(0, 0, .045, 0), zada=(34, 0), krk=(0, 26, 0), hl=(0, -8, 0), ocas=(-46, 0), usi=12, mavni=(7, t * 15), Zornice=1., Usmev=0), **kw})


def c1(t):
    """Tmavá chodba, baterka a na zdi obří stín: „hnědá bestie“."""
    u = t - S(5)
    nalada(0, True)
    scena((K, A), ("baterka", "perina"), kde="chodba")
    tr = .010 * math.sin(t * 47) * w(u, .5)
    otoc = k(u, (1.25, 0.), (1.45, 1., "o"))
    x, y = XC - .46, -.40
    c = V((x + .20, y + .28, .10 + tr))
    d = klek(K, x, y, 158 - 50 * otoc, bend=6, hlava=(-78 * otoc, 4 - 8 * otoc), Mrk=0, Udiv=.95, OboNahoru=1., Usmev=-.4, ramena=10)
    ukaz = prostor(x, y, 158)[0]
    d["R"], d["Rd"], d["Rp"], d["L"], d["Ld"] = tuple(c + V((-.09, -.03, .01))), (.75, .45, .15), (.2, .2, -1), tuple(c + V((-.20, .06, -.02))), (.9, .2, .1)
    hraj(K, d)
    cil = V((XC + .10, 1.5, 1.05 + 4 * tr))
    drz(VECI["baterka"], c, cil - c)
    VECI["perina"].matrix_world = T(x + .02, y, .012) @ R4(118 - 44 * otoc) @ Z4((.92, .92, .92))
    prich = k(u, (-.1, 0.), (.75, .72, "o"), (1.30, .80), (1.75, .89, "o"))
    chod = u < .62
    kx = XC + .92 - 1.06 * prich
    if chod:
        arny(t, (kx, .30, 0), -90, akce=("Walk", 1 + (t * 30) % 24), krk=(0, 8, 0), Zornice=1.)
    else:
        zadni(t, kx, .30, -90, zada=(34 * w(u, .62, a=.28), 0), telo=(0, 0, .045 * w(u, .62, a=.28), 0), Mnau=1.1 * w(u, 1.18, a=.12), krk=(0, 26 - 34 * w(u, 1.18, a=.15), 0), ocas=(-46 * w(u, .62), 0))
    BATERKA.data.energy = (150 + 16 * math.sin(t * 31)) * (.06 if .97 < u < 1.055 or 1.14 < u < 1.225 else 1)        # baterka dvakrát problikne, pokaždé na dva snímky
    BATERKA.location = c + (cil - c).normalized() * .07
    BATERKA.rotation_euler = (cil - c).to_track_quat("-Z", "Y").to_euler()
    kamera((XC - .02, -2.78 + .10 * u, .80), (XC + .02, 1.5, 1.05), 50, roll=k(u, (0, -2.), (2.4, 2.)))
    svetla(.6 + .5 * otoc, .6 + .5 * otoc, -1)


XSK, YSK, ZSK = .54, 1.95, 1.3625                              # horní patro škrabadla: hodiny za hlavou = svatozář


def c2(t):
    """Ve světle: malý andílek se svatozáří, Marmodl ho hladí; jakmile se otočí, svatozář zčervená."""
    u = t - T_SV
    nalada(0)
    zlo = w(t, E(5) - .22, a=.10)
    scena((M, A), ("halo",), ("lampy", "k_zaves2", "o_list"))
    def p(t):
        u = t - T_SV
        ot = k(u, (.75, 0.), (1.15, 1.))
        h = .5 + .5 * math.sin(u * 7.5)
        hx, hz = .54 - .010 - .05 * h, ZSK + .575 - .020 * h
        d = stuj(M, .03, 1.56, 62, bend=5, hlava=(-33 - 37 * ot, 6 - 8 * ot), tilt=-6 + 12 * ot, pest=(14, 10))
        d["L"], d["Ld"], d["Lp"], d["Lpole"] = (hx - .13, 1.80, hz + .055), (.9, .15, -.28), (.1, -.1, -1), (-.2, .4, -.8)
        return d
    f = tvar(t, usm=.8, PohledL=.9 * (1 - w(u, .85)))              # na kocoura kouká hlavně očima, z profilu by čouhalo obočí
    vlasy(lambda t: {**p(t), **f}, t)
    h = .5 + .5 * math.sin(u * 7.5)
    arny(t, (XSK, YSK, ZSK), 0, krk=(-3, -4 + 3 * h * (1 - zlo), 0), hl=(0, 2 - 5 * zlo, 4 - 4 * zlo), Mrk=1. - zlo, Usmev=.95, Privrene=.75 * zlo, Zornice=.1, usi=8 * h * (1 - zlo) + 10 * zlo, OboNahoru=0, mavni=(5, t * 2))
    HALO.matrix_world = T(HOX - .01, YZ - .06, HOZ - .015) @ Z4(.40)
    HALO_S.default_value = (2.0 + .5 * math.sin(t * 3)) * (1 + 1.3 * zlo)
    HALO_B.default_value = srgb("#FF2A12") if zlo > .3 else srgb("#FFD35E")
    kamera((.20 + .01 * u, -.05 + .05 * u, 1.45), (.30, 2.6, 1.84), k(u, (0, 45.), (2, 42.5, "l")))
    svetla(1.25, 1.2)


def c3(t):
    """„Bestii?“ – detail na škrabadle."""
    u = t - S(6)
    nalada(0)
    scena((A,), ("halo",), ("lampy", "k_zaves2", "o_list"))
    arny(t, (XSK, YSK, ZSK), 0, krk=(k(u, (-.1, -16.), (.06, 0., "o")), -5, 0), hl=(0, 0, k(u, (.30, 0.), (.55, -11., "o"))), Privrene=.42, Zornice=.35, Usmev=0, Udiv=.4 * w(u, .02, .5), Mrk=puls(u, .70, .06, .03, .08), usi=0)
    HALO.matrix_world, HALO_S.default_value, HALO_B.default_value = T(HOX - .01, YZ - .06, HOZ - .015) @ Z4(.40), 1.6, srgb("#FFD35E")
    kamera((.40, k(u, (-.1, .95), (.12, 1.10, "o"), (1.2, 1.14, "l")), 1.66), (.555, 2.0, 1.80), 40)
    svetla(1.35, 1.2)


# ============================================================================ D – kam všude může a co nesmí
def v_lozi(t, kde, yaw, dz=-.105, **kw):
    """Kočka jako bochánek: leží na břiše, tlapky před sebou."""
    arny(t, V(kde), yaw, akce=("Idle", 1), **{**dict(telo=(0, 0, dz, 0), tlapky={"P.L": (.055, -.20, .0), "P.R": (-.055, -.20, .0), "Z.L": (.075, .03, 0), "Z.R": (-.075, .03, 0)}, krk=(0, 4, 0), Privrene=.35, Usmev=.5), **kw})


def d1a(t):
    """Může… na lednici."""
    u = t - D1[0]
    nalada(0)
    scena((A,), (), STUL_ + ("lampy",))
    v_lozi(t, (-3.86, 2.14, 1.69), 12, tlapky={"P.L": (.055, -.245, -.045, 40), "P.R": (-.055, -.245, -.045, 40), "Z.L": (.075, .03, 0), "Z.R": (-.075, .03, 0)}, krk=(0, 16, 0), hl=(k(u, (0, -14.), (.3, 10., "o")), 4, 0), ocas=(20, 0), Mrk=puls(u, .42, .06, .03, .08), Zornice=.6)
    kamera((-3.42, k(u, (0, .10), (.8, .26, "o")), 1.42), (-3.84, 2.1, 1.70), 40, roll=k(u, (0, -5.), (.7, -2., "o")))
    svetla(1.3, 1.1)


def d1b(t):
    """…do krabičky, do které se nevejde."""
    u = t - D1[1]
    nalada(0)
    scena((A,), ("krabice",), ("stolek", "lampy"))
    vr = dozniva(u, .0, 9, 4.5, 4.)
    KRAB.matrix_world = T(1.70, -.10, .012) @ R4(4, 0, vr * .4)
    v_lozi(t, (1.70, -.055, .075), 4 + vr, dz=-.06, krk=(0, -4, 0), hl=(0, 0, 8 * math.sin(u * 6) * w(u, .2)), tlapky={"P.L": (.075, -.215, .10, 50), "P.R": (-.075, -.215, .10, 50), "Z.L": (.07, .06, 0), "Z.R": (-.07, .06, 0)}, Privrene=.6, Usmev=.9, Mrk=0)
    kamera((1.60, k(u, (0, -1.42), (.8, -1.30, "o")), .52), (1.70, 0, .24), 38, roll=3)
    svetla(1.3, 1.1)


def jarmod_stul(t, **kw):
    """Jarmod sedí za stolem čelem ke kameře."""
    b, n = prostor(XS, .34, 0)
    d = dict(hip=(XS, .34, .545), yaw=0, pitch=0, bend=7 + .5 * math.sin(t * 1.9), twist=0, side=0, hlava=(0, 0), tilt=0, ramena=0, L=(XS + .24, -.03, ZS + .055), R=(XS - .24, -.03, ZS + .055), Ld=(-.45, -.88, .05), Rd=(.45, -.88, .05), Lp=(0, 0, -1), Rp=(0, 0, -1),
             Lpole=(.8, .3, -.5), Rpole=(-.8, .3, -.5), pest=(24, 24), fL=(XS + .13, -.12, .12, 8, 0), fR=(XS - .13, -.12, .12, -8, 0), kolena=(0, -1, .5))
    d.update(kw)
    return d


def d1c(t):
    """…a Jarmodovi na hlavu. Ten už to ani neřeší a pije kávu."""
    u = t - D1[2]
    nalada(0)
    scena((J, A), ("hrnek", "talir0"), ("lampy", "zidle0", "zidle1"))
    pij = k(u, (0, .55), (.35, 1.), (.8, .9))
    d = jarmod_stul(t, bend=2, hlava=(0, -2 - 6 * pij), R=smer((XS - .20, -.14, ZS + .16), (XS - .117, .051, 1.111), pij), Rd=(.62, .10, .62), Rp=(.25, .92, -.1), Rpole=(-.55, -.35, -1), pest=(24, 52))
    hraj(J, {**d, **tvar(t, None, .1, Mrk=.42 + .5 * puls(u, .35, .06, .1, .1), OboNahoru=0)})
    c = ruka(J, "R")
    nakl = k(pij, (.55, 6.), (1., 35.))                         # okraj hrnku se opře o ret
    VECI["hrnek"].matrix_world = T(c + V((.045, .035, .005))) @ Rx(-nakl).to_4x4() @ T(0, 0, -.045) @ R4(20)
    VECI["talir0"].matrix_world = T(XS + .30, -.42, ZS + .004)
    h = J.bod("head", (0, .020, 1.905))
    v_lozi(t, h + V((0, .06, -.012)), 0, dz=-.12, pitch=4, tlapky={"P.L": (.105, -.17, -.115, 60), "P.R": (-.105, -.17, -.115, 60), "Z.L": (.12, .05, -.06), "Z.R": (-.12, .05, -.06)}, krk=(0, 8, 0), hl=(0, 0, 5 * math.sin(u * 5)), Privrene=.7, Usmev=.9, ocas=(28, 0), mavni=(10, t * 5))
    kamera((XS + .03, k(u, (0, -1.42), (.8, -1.30, "o")), 1.36), (XS, .2, 1.40), 40, roll=k(u, (0, 3.), (.7, 0., "o")))
    svetla(1.25, 1.1)


XSE = -2.92                                                    # svislá osa seznamu


def d2(t):
    """Existují určitá pravidla: seznam se odvíjí až na zem a Arnymu pod nohy."""
    u = t - S(8)
    nalada(0)
    scena((M, A), ("seznam",), STUL_ + ("lampy",))
    roz = k(u, (.10, .20), (.50, 1.20, "i"), (1.65, 2.30, "o"))
    f = tvar(t, usm=.5, OboDolu=0, Soustredeni=.3)

    def p(t):
        u = t - S(8)
        trh = puls(u, .10, .10, .05, .25)
        d = stuj(M, XSE, 1.16, 0, bend=2, hlava=(3 * math.sin(t * 2.2), 2 + 3 * math.sin(t * 3)), tilt=4 * math.sin(t * 1.6), L=(.255, -.27, 1.27 - .05 * trh), R=(-.255, -.27, 1.27 - .05 * trh), Ld=(-.75, -.45, .25), Rd=(.75, -.45, .25), Lp=(-.3, .5, -.8), Rp=(.3, .5, -.8), Lpole=(.8, .2, -.7), Rpole=(-.8, .2, -.7), pest=(56, 56))
        return d
    vlasy(lambda t: {**p(t), **f}, t)
    top = (ruka(M, "L") + ruka(M, "R")) / 2
    kon = SEZ.set((XSE, top.y - .02, top.z + .02), 0, float(roz), vln=t * 6)
    cum = k(u, (1.55, 0.), (1.85, 1.))
    arny(t, (XSE + .16, -.62, 0), 176, krk=(0, 10 * cum + 14 * w(u, .6, 1.6), 0), hl=(-26 * w(u, 2.15, a=.3), 0, 0), usi=20 * puls(u, 1.62, .05, .1, .3), Zornice=.8, tlapky={"P.L": (.05, -.17 - .05 * w(u, 1.72), .055 * w(u, 1.72, a=.12), 0)})
    kamera((XSE + .10, k(u, (0, -.95), (.6, -1.35), (2.2, -1.75, "o")), k(u, (0, 1.46), (.6, 1.25), (1.8, 1.02, "o"))), (XSE + .02, 1.0, k(u, (0, 1.42), (.35, 1.25), (1.5, .66, "o"))), k(u, (0, 40.), (1.6, 47., "o")))
    svetla(1.25, 1.1)


def d3(t):
    """Jaká pravidla? – sedí na hromádce rozcupovaného papíru."""
    u = t - S(9)
    nalada(0)
    scena((A,), ("cary", "prouzek"), STUL_ + ("lampy",))
    zv = puls(t, S(9) + .55 * DEL[9], .10, .02, .3)
    VECI["cary"].matrix_world = T(XSE + .10, -.42, .004)
    arny(t, (XSE + .10, -.40, .02), 0, krk=(k(u, (-.1, 12.), (.05, 0., "o")), -4, 0), hl=(0, 0, 8 * zv), Zornice=.75, Udiv=.35 * zv, Usmev=.35, Mrk=puls(u, .85, .07, .05, .1), usi=0, mavni=(12, t * 5))
    na_hlavu(VECI["prouzek"], (.022, -.262, .335), Ry(9 * math.sin(t * 17) * (usta(t, "A") + .15)).to_4x4())
    kamera((XSE + .02, k(u, (-.1, -1.66), (.2, -1.50, "o"), (1.5, -1.45, "l")), .46), (XSE + .09, -.40, .28), 39, roll=k(u, (-.1, 3.), (.2, 0., "o")))
    svetla(1.35, 1.2)


# ============================================================================ E – linka a sporák
g_ = A.body.vertex_groups.new(name="_ocas")
ok_ = {g.index for g in A.body.vertex_groups if g.name.startswith("ocas")}
g_.add([v.index for v in A.body.data.vertices if sum(e.weight for e in v.groups if e.group in ok_) > .5], 1, "REPLACE")
MOC = A.body.modifiers.new("JenOcas", "MASK")
MOC.vertex_group = "_ocas"
A.body.modifiers.move(len(A.body.modifiers) - 1, 0)


HLAVA_ = ("head", "krk2", "neck", "ucho.L", "ucho.R", "masle.L", "masle.R", "_hlava")


def jen_cast(q, co=None):
    """Z člověka je vidět jen „hlava“ nebo „hlava.L“ (hlava a levá paže); None = celý."""
    o = q.body
    for jm in ("hlava", "hlava.L"):
        m = o.modifiers.get("Jen_" + jm)
        if m is None:
            ok = {g.index for g in o.vertex_groups if g.name in HLAVA_ or g.name.startswith("vlasy") or jm[5:] and g.name.endswith(".L") and not g.name.startswith(("thigh", "shin", "foot", "toe", "shoulder"))}
            g = o.vertex_groups.new(name="_" + jm.replace("hlava", "hlv"))
            g.add([v.index for v in o.data.vertices if sum(e.weight for e in v.groups if e.group in ok) > .3], 1, "REPLACE")
            m = o.modifiers.new("Jen_" + jm, "MASK")
            m.vertex_group = g.name
            o.modifiers.move(len(o.modifiers) - 1, 0)
        m.show_render = m.show_viewport = co == jm


for q_ in (J, M, K):
    jen_cast(q_)


def jen_ocas(on):
    """Z kocoura kouká jen ocas (zbytek je za dózami)."""
    MOC.show_render = MOC.show_viewport = on
    A.face.hide_render = on or A.face.hide_render


ZSP = .925                                                     # deska sporáku
XE, XE1 = -1.98, -2.24


def e1(t):
    """Kuchyňská linka a sporák? Za dózami pluje ocas jako žraločí ploutev."""
    u = t - S(10)
    nalada(0)
    scena((M, A), ("dozy",), STUL_ + ("lampy",))
    f = tvar(t, usm=.15, Soustredeni=.75, OboNahoru=0, OboDolu=.4)

    def p(t):
        s = math.sin
        pr = w(t, S(10) + .15)
        return stuj(M, XE1 - .20, 1.40, 4, bend=4, hlava=(-3 + 3 * s(t * 2.4), 2 + 4 * s(t * 5)), tilt=4 * s(t * 1.8), R=(-.17 + .05 * s(t * 9) * pr, -.34, 1.36), Rd=(.12 * s(t * 9), -.35, .95), Rp=(.1, -.95, .2), Rpole=(-.8, .3, -.7), L=(.20, .02, 1.00), Ld=(-.6, -.5, -.5), Lpole=(.9, .7, -.1), pest=(40, 12))
    vlasy(lambda t: {**p(t), **f}, t)
    DOZY.matrix_world = T(XE1 + .27, 2.20, DES)
    x = float(k(u, (-.1, XE1 + .07), (1.9, XE1 + .66, "l")))
    arny(t, (x, 2.40, DES + .12 + .012 * math.sin(t * 7)), 90, akce=("Walk", 1 + (t * 22) % 24), ocas=(-22, 0), mavni=(6, t * 8))
    jen_ocas(True)
    kamera((XE1 + .05, -.42 + .05 * u, 1.44), (XE1 + .03, 2.0, 1.27), 42)
    svetla(1.25, 1.1)


def bokem_konvice():
    """Konvici Arny odstrčil na linku vpravo a udělal si místo."""
    for o in SVET["konvice"]:
        o.location = (.40, -.06, -.012)


def na_boku(t, c, naklon=0., pohled=(.10, -1, -.06), **kw):
    """Póza z obrazu: leží na boku čelem k divákům, hlavu si podpírá tlapkou; c = pánev na podložce."""
    arny(t, V(c) + V((.11, -.225, .034)), 90, roll=80, akce=("Idle", 1), **{**dict(ocas=(10, 0), Privrene=.5, Usmev=.8, Zornice=.4), **kw})
    Qh, Qz = osy((.80, -.30, .62), (-.45, -.25, .85)), osy(pohled, (-.30 - naklon, 0, 1))
    krout(("spine", "spine2", "chest"), A.M.transposed() @ Qh)
    krout(("neck", "krk2", "head"), Qh.transposed() @ Qz)
    c = V(c)
    packa("P.L", c + V((.37, -.12, .004)), osy((.6, -1, 0)))
    packa("P.R", c + V((.11, -.19, .004)), osy((-.5, -1, 0)))
    packa("Z.L", c + V((-.25, -.08, .012)), osy((-1, -.25, .1), (0, -.5, 1)))
    packa("Z.R", c + V((-.17, -.17, .004)), osy((-1, -.55, 0), (0, -.2, 1)))


def e2(t):
    """Absolutní NE! – a Arny se za ní rozvaluje na sporáku jako na obraze."""
    u = t - T_NE
    nalada(0)
    scena((M, A), ("dozy", "kvitek"), STUL_ + ("lampy",))
    f = tvar(t, usm=.05, Soustredeni=1., OboDolu=.5, OboNahoru=0)

    def p(t):
        u = t - T_NE
        x_ = k(u, (0, .15), (.18, 1., "o"))
        ne = k(t, (slovo(10, 5) - .06, 0.), (slovo(10, 5) + .08, 1., "o"))
        d = stuj(M, XE + .09, 1.36, 2, bend=5 + 7 * ne, hlava=(5 * math.sin(u * 13) * (1 - ne), 4 + 6 * ne), tilt=0, ramena=8 * x_)
        d.update(stuj(M, XE + .09, 1.36, 2, bend=5 + 7 * ne, hlava=(5 * math.sin(u * 13) * (1 - ne), 4 + 6 * ne), ramena=8 * x_, L=(-.13 * x_ + .1 * (1 - x_), -.33 - .10 * ne, 1.30), R=(.13 * x_ - .1 * (1 - x_), -.29 - .10 * ne, 1.28), Ld=(-.62, -.10, .78), Rd=(.62, -.10, .78), Lp=(-.1, -.98, -.1), Rp=(.1, -.98, -.1), Lpole=(.9, .2, -.8), Rpole=(-.9, .2, -.8), pest=(8, 8)))
        return d
    vlasy(lambda t: {**p(t), **f}, t)
    DOZY.matrix_world = T(XE + .07 - .30, 2.30, DES)
    bokem_konvice()
    na_boku(t, (-1.47, 2.27, ZSP), mavni=(12, t * 3))
    na_hlavu(VECI["kvitek"], (0, -.262, .345))
    kamera((XE + .32, -.52 + .06 * u, 1.42), (XE + .35, 2.0, 1.20), 44, roll=.9 * math.sin(t * 50) * puls(t, slovo(10, 5), .01, .04, .18))
    svetla(1.25, 1.1)


def e3(t):
    """„Jasně.“"""
    u = t - S(11)
    nalada(0)
    scena((A,), ("kvitek",), STUL_ + ("lampy",))
    na_boku(t, (-1.47, 2.27, ZSP), .22 * w(u, .35), Privrene=.62 + .15 * w(u, .1), mavni=(14, t * 2.5), Udiv=.35 * usta(t, "A"), OboNahoru=0)
    na_hlavu(VECI["kvitek"], (0, -.262, .345 - .008 * usta(t, "A")))
    bokem_konvice()
    kamera((-1.42, k(u, (-.1, .72), (.12, .88, "o"), (1., .92, "l")), 1.22), (-1.37, 2.2, 1.08), 38, roll=k(u, (-.1, 4.), (.12, 0., "o")))
    svetla(1.35, 1.2)


# ============================================================================ F – talíře a řízky
def f1(t):
    """Neleze do talířů – Arny je hlavní chod i s oblohou."""
    u = t - S(12)
    nalada(0)
    scena((J, M, A), ("talir0", "garnitura", "vidlicka", "nuz"), ("lampy", "zidle0", "zidle1"))
    f = tvar(t, usm=.8, Mrk=.95 * w(u, .15, 1.0, .15, .2))
    vlasy(lambda t: {**stuj(M, XS - .46, .64, 11, bend=-2, hlava=(4 + 5 * math.sin(t * 2), -8 + 3 * math.sin(t * 5)), tilt=5 * math.sin(t * 2.2), L=(.10, -.22, 1.13), R=(-.10, -.24, 1.11), Ld=(-.7, -.1, .3), Rd=(.7, -.1, .3), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5), pest=(34, 34)), **f}, t)
    dol = k(u, (.35, 0.), (.55, 1.))
    d = jarmod_stul(t, bend=6, hlava=(-6 * w(u, .95, a=.12), 24 - 26 * w(u, .75, a=.14)), L=(XS + .27, -.13, ZS + .085), R=(XS - .27, -.13, ZS + .085), Ld=(-.35, -.75, .15), Rd=(.35, -.75, .15), Lp=(-.9, .2, -.2), Rp=(.9, .2, -.2), pest=(60, 60))
    hraj(J, {**d, **tvar(t, None, 0., Mrk=puls(u, .62, .06, .05, .08), OboNahoru=.8 * dol, OboDolu=.5, Udiv=.12, Soustredeni=.3)})
    drz(VECI["vidlicka"], ruka(J, "L") + V((0, 0, .02)), (.10, .02, 1), 90, mer=1.55)
    drz(VECI["nuz"], ruka(J, "R") + V((0, 0, .02)), (-.10, .02, 1), 90, mer=1.55)
    VECI["talir0"].matrix_world = T(XS, -.36, ZS + .004) @ Z4(1.25)
    VECI["garnitura"].matrix_world = T(XS, -.36, ZS + .014) @ Z4(1.12)
    arny(t, (XS, -.345, ZS + .018), 0, krk=(0, -3, 0), hl=(0, 0, k(u, (.2, 0.), (.5, 8.), (1.2, 8.))), Privrene=.5, Usmev=.8, Zornice=.4, Mrk=puls(u, .85, .08, .05, .1), mavni=(8, t * 4))
    kamera((XS - .02, -2.12 + .08 * u, 1.90), (XS - .05, 0, 1.06), 44, roll=k(u, (0, 1.5), (1.4, 0.)))
    svetla(1.25, 1.1)


def kluk_stul(t, **kw):
    """Kubmod klečí na židli za pravým rohem stolu."""
    x, y = XS + .50, .33
    zidle_na(1, x, .27, 0)
    d = klek(K, x, y, -8, .452, bend=8, hlava=(6, 0))
    d.update(L=(x + .13, -.03, ZS + .05), R=(x - .13, -.03, ZS + .05), Ld=(-.45, -.88, .05), Rd=(.45, -.88, .05), Lpole=(.8, .3, -.5), Rpole=(-.8, .3, -.5))
    d.update(kw)
    return d


def marmodl_stul(t):
    """Marmodl stojí za levým rohem stolu a chválí se do kamery."""
    s = math.sin
    return stuj(M, XS - .52, .46, 10, bend=3 + s(t * 2), hlava=(-4 + 5 * s(t * 2.3), -5 + 3 * s(t * 5)), tilt=5 * s(t * 1.9), L=(.12, -.24, 1.12 + .03 * s(t * 5)), R=(-.17, -.26, 1.18 + .04 * s(t * 6)), Ld=(-.7, -.2, .3), Rd=(.25, -.35, .9), Rp=(.4, -.8, .3), Lpole=(.9, .3, -.5), Rpole=(-.9, .3, -.5), pest=(30, 26))


def f2(t):
    """Nekrade jídlo ze stolu – tlapka zpod stolu odnese Jarmodovi řízek a vidlička cinkne o prázdný talíř."""
    u = t - S(13)
    nalada(0)
    scena((J, M, K), ("talir", "rizek0", "rizek1", "rizek2", "obloha", "vidlicka", "tlapa", "packa"), ("lampy", "zidle0"))
    v = t - T_KR
    f = tvar(t, usm=.7, OboNahoru=.5)
    vlasy(lambda t: {**marmodl_stul(t), **f}, t)
    P_ = [V((XS, YS + .10, ZS + .004)), V((XS - .42, YS + .04, ZS + .004)), V((XS + .42, YS + .04, ZS + .004))]
    for i, q in enumerate(P_):
        VECI[f"talir{i}"].matrix_world = T(q)
        VECI[f"rizek{i}"].matrix_world = T(q + V((0, 0, .012))) @ R4((8, -14, 20)[i])
    VECI["obloha"].matrix_world = T(P_[0])
    dr = [(XS + .20, YS - .60, .20), (XS + .19, YS - .60, .50), (XS + .17, YS - .56, .80), (XS + .11, YS - .36, .90), (XS + .06, YS - .10, .87), (XS + .03, YS + .04, ZS + .055)]
    vys = float(k(v, (-.50, .10), (-.16, .90, "o"), (-.03, 1., "i"), (.08, 1.), (.40, .08, "i")))
    X = TLAPA.set(dr, vys)
    if v > .02:
        zd = k(v, (.02, 0.), (.12, 1.))
        VECI["rizek0"].matrix_world = X @ T(0, -.02 + .06, .075) @ R4(0, 78 * zd, 90)
        VECI["rizek0"].hide_render = v > .36
    TLAPA.o.hide_render = TLAPA.p.hide_render = v > .40
    # Jarmod: dívá se na Marmodl, píchne naslepo, pak pohled do prázdného talíře
    pich = k(v, (.42, 0.), (.52, -.4), (.66, 1., "i"), (1.6, 1.))
    kouk = k(v, (.80, 0.), (.92, 1., "o"))
    znovu = k(v, (1.12, 0.), (1.22, 1., "o"))
    fr = V((XS - .02, YS + .12, ZS + .05))
    dolu, pi_ = V((.28, -.36, -.89)).normalized(), max(0., min(1., float(pich)))
    sm = V((.55, -.30, -.78)).lerp(dolu, pi_).normalized()      # kam míří hroty; vidlička vyčnívá ze sevřené pěsti pod malíkem
    vid = V((XS - .16, YS + .18, ZS + .40 - .10 * min(0., float(pich)))).lerp(fr - dolu * .25, pi_)
    prsty = V((.1, -.9, .3))
    prsty = (prsty - sm * prsty.dot(sm)).normalized()
    d = jarmod_stul(t, bend=9 + 6 * kouk, hlava=(-24 * (1 - kouk) + 8 * znovu * math.sin((v - 1.12) * 16) * (v < 1.6), 4 + 26 * kouk - 36 * znovu), R=tuple(vid - prsty * .1025), Rd=tuple(prsty), Rp=tuple((-sm).cross(prsty)), pest=(24, 62))
    hraj(J, {**d, **tvar(t, None, .5 * (1 - kouk), Udiv=.75 * w(v, .84, a=.08), OboNahoru=.3 + .7 * kouk, Mrk=puls(v, 1.02, .05, .02, .06), PohledL=0)})
    drz(VECI["vidlicka"], ruka(J, "R"), sm, posun=(0, 0, .09), mer=1.55)
    sm_ = w(v, .10, a=.15)
    hraj(K, {**kluk_stul(t), **tvar(t, None, .4), **({n: x for n, x in smich(t).items() if n != "bend"} if sm_ > .5 else {})})
    kamera((XS + .02, -2.62 + .06 * u, 1.62), (XS, 0, 1.10), 52, roll=.5 * math.sin(t * 50) * puls(v, .66, .01, .02, .1))
    svetla(1.25, 1.1)


def f3(t):
    """„Nikdy.“ – pod stolem s řízkem větším než hlava."""
    u = t - S(14)
    nalada(0)
    scena((J, M, K, A), ("rizek_v",), ("lampy", "zidle0"))
    hraj(J, jarmod_stul(t)), hraj(K, kluk_stul(t)), hraj(M, marmodl_stul(t))
    zv = usta(t, "A")
    arny(t, (XS + .02, -.42, 0), k(u, (-.1, 14.), (.08, 0., "o")), krk=(0, -5, 0), hl=(0, 0, 3 * math.sin(t * 23) * zv), Mnau=.35 + .3 * zv, Zornice=.9, Udiv=.35, Usmev=0, usi=8, Mrk=puls(u, .62, .06, .03, .08))
    na_hlavu(VECI["rizek_v"], (0, -.268, .262 - .006 * zv), R4(3 * math.sin(t * 23) * zv, 78, 0) @ Z4(.66))
    kamera((XS, k(u, (-.1, -1.62), (.12, -1.46, "o"), (1.2, -1.40, "l")), .37), (XS + .01, -.4, .32), 40, roll=k(u, (-.1, -4.), (.12, 0., "o")))
    svetla(1.5, 1.2)


# ============================================================================ G – pokojové rostliny
ZP = OK_O[2] + .025                                            # parapetní lavice s květinami


def kropi(q, smer_, u, cil, sklon=26):
    """Konev v pravé ruce postavy q; kropítko míří vodorovně směrem smer_, voda dopadá na cil."""
    a = math.degrees(math.atan2(smer_[1], smer_[0])) + 180
    X = T(ruka(q, "R")) @ R4(a, 0, -sklon) @ T(0, 0, -.225)
    zalevej(X, cil, u)


def g1(t):
    """Marmodl láskyplně zalévá – pahýly."""
    u = t - S(15)
    nalada(.30)
    scena((M,), ("konev", "proud", "okousane"), ("stolek", "lampy", "gauc", "polstare", "k_lavice"))
    x, y = 1.22, 1.86
    f = tvar(t, usm=.7, OboNahoru=.7)

    def p(t):
        s = math.sin
        d = stuj(M, x, y, 88, bend=13, hlava=(-64 + 5 * s(t * 2.2), -6 + 3 * s(t * 4)), tilt=6 * s(t * 1.7), twist=-8, pest=(14, 60))
        d["R"], d["Rd"], d["Rp"], d["Rpole"] = (x + .40, y + .02 + .02 * s(t * 3), 1.06 + .012 * s(t * 2)), (.75, .15, -.1), (0, 0, -1), (-.2, -.8, -.6)
        d["L"], d["Ld"], d["Lpole"] = (x + .18, y + .30, 1.02), (.7, .2, .3), (-.2, .8, -.5)
        return d
    vlasy(lambda t: {**p(t), **f}, t)
    kropi(M, (.72, .69), 1., (2.00, 2.44, ZP + .13))
    kamera((1.47 + .03 * u, -.16 + .06 * u, 1.36), (1.53 + .03 * u, 2.5, 1.02), 47)
    svetla(1.3, 1.1)


XKV, YKV = 3.64, 1.02                                          # obří květináč (místo monstery)


def v_kvetinaci(t, **kw):
    """Arny „roste“ v květináči."""
    arny(t, (XKV, YKV + .04, .335), -8, **{**dict(Zornice=.7, Privrene=.25, Usmev=.3), **kw})


def g2(t):
    """Naprosto zakázané území! – v květináči místo monstery sedí Arny a dostává zálivku na hlavu."""
    u = t - T_ZA
    nalada(.30)
    scena((M, A), ("konev", "proud", "velky_kv", "listky", "cedule", "list_hlava", "kapky"), ("stolek", "lampy", "k_monstera", "polstare"))
    x, y = XKV - .62, YKV + .34
    f = tvar(t, usm=.1, Soustredeni=.9, OboNahoru=0, OboDolu=.5)

    def p(t):
        s = math.sin
        ne = w(t, slovo(15, 5) - .05, slovo(15, 6) - .06, .10, .12)
        d = stuj(M, x, y, 26, bend=8 + 3 * ne, hlava=(-24 + 7 * s(t * 11) * ne, 3), tilt=3 * s(t * 2), pest=(60, 60))
        d["R"], d["Rd"], d["Rp"], d["Rpole"] = (x - .10, y - .34, 1.36 + .04 * s(t * 12)), (.1 * s(t * 12), -.25, .95), (.2, -.9, .1), (-.8, .1, -.7)
        d["L"], d["Ld"], d["Lp"], d["Lpole"] = (x + .36, y - .20, 1.22), (.7, -.5, 0), (0, 0, -1), (.6, .6, -.5)
        return d
    vlasy(lambda t: {**p(t), **f}, t)
    VECI["velky_kv"].matrix_world = VECI["listky"].matrix_world = T(XKV, YKV)
    CEDULE.matrix_world = T(XKV + .215, YKV + .03, .26) @ R4(-8, 0, 6)
    lek = puls(u, .10, .05, .12, .3)
    v_kvetinaci(t, usi=26, krk=(0, 6 * lek, 0), hl=(0, 0, 0), Mrk=max(.55, lek), Privrene=0, Usmev=0)
    na_hlavu(VECI["list_hlava"], (.02, -.07, .555), R4(0, 8, 14))
    a_ = V((XKV, YKV - .06, .335)) + V((0, 0, .58))
    X = T(ruka(M, "L")) @ R4(math.degrees(math.atan2(-.45, .8)) + 180, 0, -30) @ T(0, 0, -.225)
    zalevej(X, a_, 1.)
    KAPKY.set(t, t - .12 - (t * 3 % 1) * .1, tuple(a_), .55, 1.0, .02)
    kamera((XKV - .13 + .02 * u, -1.52 + .10 * u, 1.12), (XKV - .15, 1.2, 1.0), 47, roll=.8 * math.sin(t * 48) * puls(t, slovo(15, 6), .01, .04, .16))
    svetla(1.3, 1.1)


def g3(t):
    """„Jaké rostliny?“ – detail: mokrý, s listem na hlavě a druhým v tlamě."""
    u = t - S(16)
    nalada(.30)
    scena((A,), ("velky_kv", "cedule", "list_hlava", "list_tlama", "kapky"), ("stolek", "lampy", "k_monstera", "polstare"))
    zv = math.sin(t * 15) * (1 - w(u, .0, DEL[16])) * (u < .1) + math.sin(t * 13) * w(u, DEL[16] + .02)
    VECI["velky_kv"].matrix_world = T(XKV, YKV)
    CEDULE.matrix_world = T(XKV + .215, YKV + .03, .26) @ R4(-8, 0, 6)
    v_kvetinaci(t, krk=(k(u, (-.1, 14.), (.06, 0., "o")), -3, 0), hl=(0, 2 * zv, k(u, (.2, 0.), (.45, -9., "o"))), usi=14, Mnau=.75 * usta(t, "A") + .12 * abs(zv), Udiv=.6 * w(u, .05, .8), Zornice=1., Privrene=0, Usmev=.2, Mrk=puls(u, .62, .06, .04, .1))
    na_hlavu(VECI["list_hlava"], (.02, -.07, .555), R4(0, 8, 14))
    na_hlavu(VECI["list_tlama"], (.012, -.240, .334 - .010 * usta(t, "A")), R4(-10, 8 * zv, 6 * zv))
    KAPKY.set(t, S(16) - .25 + math.floor((t - S(16) + .25) / .5) * .5, (XKV - .06, YKV - .20, .335 + .34), .10, .0, .335)
    kamera((XKV + .05, k(u, (-.1, -.66), (.12, -.48, "o"), (1.3, -.43, "l")), .86), (XKV + .085, YKV, .72), 40, roll=k(u, (-.1, 4.), (.12, 0., "o")))
    svetla(1.4, 1.2)


# ============================================================================ H – kdo cvičí koho
XH, YH = .74, .62                                              # stolek se zvonkem


def h_scena(t):
    nalada(.55)
    scena((M, A), ("stolicek", "zvonek", "pamlsek0"), ("stolek", "lampy", "skrabadlo"))
    VECI["stolicek"].matrix_world = T(XH, YH)
    VECI["zvonek"].matrix_world = T(XH - .15, YH - .13, .72)
    VECI["zvonek_t"].matrix_world = T(XH - .15, YH - .13, .72 - .010 * sum(puls(t, a, .02, .03, .06) for a in DING))


def h1(t):
    """Kočka má svou hlavu: cink – a pamlsek přijde sám, Marmodl si toho ani nevšimne."""
    u = t - S(17)
    h_scena(t)
    dava = [k(t, (a + .10, 0.), (a + .42, 1.), (a + .62, 1.), (a + .92, 0.)) for a in DING]
    dv = max(dava)
    x, y = XH - .60, YH + .16
    f = tvar(t, usm=.7)
    klep = sum(puls(t, a - .10, .10, .03, .16) for a in DING)
    zv = sum(w(t, a + .52, a + .98, .05, .05) for a in DING) * abs(math.sin(t * 14))
    arny(t, (XH, YH, .72), -6, tlapky={"P.R": (-.05 - .085 * klep, -.11 - .02 * klep, .10 * max(0, sum(puls(t, a - .16, .10, .0, .08) for a in DING)) + .075 * klep, 0)}, krk=(-14 * dv, 2 + 7 * dv, 0), hl=(-12 * dv, 3 * dv, 3 * math.sin(t * 2) - 5 * dv), Mnau=.55 * w(t, DING[0] + .36, DING[0] + .52, .08, .06) + .55 * w(t, DING[1] + .36, DING[1] + .52, .08, .06) + .25 * zv, Privrene=.45, Usmev=.6, Zornice=.4, mavni=(9, t * 4))
    ld, na_d = V((.92, -.14, .12)).normalized(), V((0, 0, .024))
    cil = tlama_bod() + V((-.034, -.016, -.020)) - na_d - ld * .155

    def p(t):
        s = math.sin
        dv = max(k(t, (a + .10, 0.), (a + .42, 1.), (a + .62, 1.), (a + .92, 0.)) for a in DING)
        d = stuj(M, x, y, 8, bend=3, side=0, hlava=(-6 + 5 * s(t * 2.1), -2 + 3 * s(t * 4.6)), tilt=5 * s(t * 1.6), R=(-.16, -.26, 1.14 + .05 * s(t * 5)), Rd=(.35, -.55, .6), Rp=(.5, -.1, .8), Rpole=(-.8, .3, -.6), pest=(30, 18))
        d["L"] = smer((x + .24, y - .06, .94), tuple(cil), dv)
        d["Ld"], d["Lp"], d["Lpole"] = smer((.1, -.5, -.8), tuple(ld), dv), smer((-1, 0, 0), (-.12, .10, .98), dv), (.7, .5, -.6)
        d["pest"] = (30 - 24 * dv, 18)
        return d
    vlasy(lambda t: {**p(t), **f}, t)
    i = 0 if t < DING[0] + 1.0 else 1
    VECI["pamlsek0"].hide_render = not (DING[i] + .12 < t < DING[i] + .53)
    VECI["pamlsek0"].matrix_world = T(ruka(M, "L") + ld * .052 + na_d) @ R4(90)
    kamera((XH - .27, -1.62 + .05 * u, 1.38), (XH - .26, 1.6, 1.19), 44)
    svetla(1.3, 1.1, -1)


def h2(t):
    """Jak to máte doma vy? – oba se nakloní ke kameře a nakloní hlavu úplně stejně."""
    u = t - S(18)
    h_scena(t)
    VECI["pamlsek0"].hide_render = True
    x, y = XH - .20, YH + .36
    vy = slovo(18, 7)
    f = tvar(t, usm=.55, OboNahoru=.5 + .4 * w(t, vy))
    nk = lambda t: 15 * w(t, vy - .30, 1e9, .22)

    def p(t):
        s = math.sin
        ukaz = k(t, (vy - .30, 0.), (vy - .02, 1., "o"))
        d = stuj(M, x, y, 4, bend=6 + 10 * w(t, S(18) + .1, 1e9, .5), hlava=(-2 + 3 * s(t * 2), -8 + 2 * s(t * 4)), tilt=nk(t) + 2 * s(t * 1.7), L=(.17, -.20, 1.05), Ld=(-.5, -.6, .5), Lpole=(.8, .3, -.6), pest=(30, 70 - 20 * ukaz))
        d["R"], d["Rd"], d["Rp"], d["Rpole"] = prostor(x, y, 4)[0](-.17, -.30 - .14 * ukaz, 1.14 + .10 * ukaz), smer((.3, -.6, .5), (.05, -1, .02), ukaz), smer((.4, 0, .8), (.2, 0, -1), ukaz), (-.8, .2, -.6)
        return d
    vlasy(lambda t: {**p(t), **f}, t)
    arny(t, (XH + .03, YH - .06, .72), -4, krk=(0, -2 - 5 * w(u, .1, a=.5), 0), hl=(0, 0, nk(t)), telo=(0, -.02 * w(u, .1, a=.5), 0, 0), Zornice=.6, Privrene=.30, Usmev=.6, Mrk=mrkani(t, .9), mavni=(9, t * 4))
    kamera((XH - .08, -.98 + .08 * u, 1.44), (XH - .07, 1.6, 1.36), 43)
    svetla(1.3, 1.1, -1)


# ============================================================================ I – omotaní kolem tlapky
XK, YK_ = 1.88, .02                                            # střed koberce, kde se to celé odehraje
RXZ = ((.10, .19), (.45, .20), (.72, .25), (.90, .285), (1.15, .275), (1.30, .245), (1.42, .19))
RYZ = ((.10, .15), (.45, .12), (.72, .155), (.90, .185), (1.15, .175), (1.30, .155), (1.42, .13))


def omotej(x, y, uhel, z0=.30, stoup=.265, n0=-.65):
    """Pět souběžných smyček kolem Marmodl až po úhel (v otáčkách), na konci se sbíhají do jedné niti; vrací její konec."""
    kon = None
    for i, o in enumerate(OMOTY):
        B, n = [], 200
        for j in range(n + 1):
            f = n0 + (uhel - n0) * j / n
            sb = max(0, 1 - (uhel - f) / .20)
            z_ = z0 + stoup * f + stoup * (i + (4 - i) * sb * sb * (3 - 2 * sb)) / 5 + .010 * math.sin(f * 9 + i * 2) * (1 - sb)
            a = 2 * math.pi * f - rad(35)
            B.append((x + float(np.interp(z_, *zip(*RXZ))) * math.cos(a), y - .01 + float(np.interp(z_, *zip(*RYZ))) * math.sin(a), z_))
        o.set(B)
        kon = B[-1]
    return kon


def i1(t):
    """Dá se kočka vychovat? Arny mezitím obíhá Marmodl s vlnou v tlamě."""
    u = t - S(19)
    nalada(.85)
    scena((M, A), ("omotavka", "nit"), ("stolek", "lampy"))
    ot = float(k(u, (-.1, .95), (S(20) - S(19), 3.25, "l")))
    f = tvar(t, usm=.35, OboNahoru=.75)

    def p(t):
        s = math.sin
        return stuj(M, XK, YK_ + .22, 0, bend=1 + s(t * 2), hlava=(7 * s(t * 1.9), -4 + 3 * s(t * 4)), tilt=8 * s(t * 1.5), L=(.215, -.03, .84), R=(-.215, -.03, .84), Ld=(-.05, -.15, -1), Rd=(.05, -.15, -1), Lpole=(.5, .8, 0), Rpole=(-.5, .8, 0), pest=(20 + 18 * s(t * 9), 20 + 18 * s(t * 9 + 1)))
    vlasy(lambda t: {**p(t), **f}, t)
    kon = V(omotej(XK, YK_ + .22, ot))
    a = 2 * math.pi * ot
    q = V((XK + .56 * math.cos(a), YK_ + .22 + .50 * math.sin(a), .012))
    yaw = math.degrees(math.atan2(.50 * math.cos(a), -.56 * math.sin(a))) + 90
    arny(t, q, yaw, akce=("Walk", 1 + (t * 62) % 24), telo=(0, 0, -.015, 0), krk=(-12, 4, 0), Privrene=.35, Usmev=.8, Zornice=.8, usi=18, mavni=(8, t * 12), ocas=(-20, 0))
    tl = tlama_bod()
    NIT.set([kon.lerp(tl, i / 12) + V((0, 0, -.10 * math.sin(math.pi * i / 12))) for i in range(13)])
    kamera((XK + .10 * math.sin(u), -2.78 + .10 * u, 1.18), (XK, .4, .81), 44)
    svetla(1.25, 1.2)


def i2(t):
    """Nebo si jen myslíme…? – přes nos jí sjede nit a jí to začne docházet."""
    u = t - S(20)
    nalada(.95)
    scena((M,), ("omotavka", "nosnit"), ("stolek", "lampy"))
    T1 = slovo(20, 4)                                          # „myslíme, že ji máme vychovanou“
    dojde = w(t, T1 + .15, 1e9, .5)
    kouk = k(u, (1.0, 0.), (1.12, 1.), (1.55, 1.), (1.67, -1.), (2.10, -1.), (2.25, 0.))
    f = tvar(t, usm=.35 * (1 - dojde), Soustredeni=.2 + .6 * dojde * (1 - w(t, E(20) - .5)), OboNahoru=.9 * w(t, E(20) - .5) + .1, PohledL=max(0, kouk) * .9, PohledP=max(0, -kouk) * .9)

    def p(t):
        s = math.sin
        return stuj(M, XK, YK_ + .22, 0, bend=2, hlava=(-9 * kouk * .5 + 2 * s(t * 1.6), 1 + 2 * s(t * 3)), tilt=-7 * dojde, L=(.215, -.03, .84), R=(-.215, -.03, .84), Ld=(-.05, -.15, -1), Rd=(.05, -.15, -1), Lpole=(.5, .8, 0), Rpole=(-.5, .8, 0), pest=(20, 20))
    vlasy(lambda t: {**p(t), **f}, t)
    omotej(XK, YK_ + .22, 3.33 + .04 * k(u, (0, 0.), (.4, 1., "o")))
    zz = float(k(u, (.10, 1.90), (.55, 1.556, "i"), (.62, 1.572), (.70, 1.556)))
    B = []
    for j in range(25):                                        # nit přes nos kolem celé hlavy
        a = rad(-275 + 370 * j / 24)
        B.append(M.bod("head", (.168 * math.cos(a), .022 + .172 * math.sin(a) - (.016 if abs(a + math.pi / 2) < .16 else 0), zz + .018 * math.cos(a))))
    NIT_N.set(B)
    kamera((XK + .02, k(u, (-.05, -1.22), (3.6, -1.02, "l")), 1.62), (XK, .3, 1.56), 38, roll=k(u, (1.2, 0.), (3.4, -4.)))
    svetla(1.3, 1.2)


KLB = {M: ((0, -.62, .95), 14, 0), J: ((-.42, -.36, 1.10), 8, -17), K: ((.43, -.36, 1.02), 8, 17)}      # středy hlav proti klubku, předklon a náklon
OSA_HL = {M: 1.62, J: 1.71, K: 1.07}                           # výška středu hlavy, když postava stojí
LIMEC = {M: (.02, .215, .200, 1.385, 1.465, .5), J: (0, .160, .172, 1.475, 1.555, 1), K: (0, .150, .160, .835, .895, 1)}      # vlna kolem krku (Marmodl i kolem vlasů): y, poloměry, výšky, oblost
XT, YT, ZT = XK - .02, YK_ + .06, 1.218                        # trůn na vršku klubka


def klubko(t, kdo=(J, M, K)):
    """Celá rodina zabalená v obřím klubku; koukají jen hlavy."""
    KLUB.matrix_world = T(XK, YK_, .60)
    VECI["trun"].matrix_world = VECI["trun_t"].matrix_world = T(XT, YT, ZT - .015)


def v_klubku(q, **kw):
    """Hlava trčící z klubka, kolem krku omotaná vlna; póza je v prostoru kostry."""
    c, p, n = KLB[q]
    X = q.arm.matrix_world = T(XK + c[0], YK_ + c[1], c[2]) @ (Rx(p) @ Ry(n)).to_4x4() @ T(0, 0, -OSA_HL[q])
    y, rx, ry, z0, z1, e = LIMEC[q]
    ob = lambda a: math.copysign(abs(a) ** e, a)
    OMOTY[(M, J, K).index(q)].set([X @ V((rx * (1.10 - .10 * f) * ob(math.cos(f * 22)), y + ry * (1.10 - .10 * f) * ob(math.sin(f * 22)), z0 + (z1 - z0) * f)) for f in (i / 168 for i in range(169))])
    return stuj(q, 0, 0, 0, **kw)


def kral(t, tl=None, **kw):
    """Arny na trůně s korunou; tl = zvednutá tlapka s namotanou nití."""
    arny(t, (XT, YT, ZT + .060), 0, tlapky=tl, **{**dict(Privrene=.45, Usmev=.8, Zornice=.35, mavni=(8, t * 3)), **kw})
    na_hlavu(VECI["koruna"], (0, -.075, .488))


def nit_na_tlapce():
    """Nit z klubka vede Arnymu k pravé tlapce a těsně ji několikrát obtáčí."""
    bpy.context.view_layer.update()
    X = A.arm.matrix_world @ A.P["f_lower.R"].matrix                     # předloktí: osa y, průřez ±.028
    B = [V((XT - .16, YT - .30, 1.02)), V((XT - .19, YT - .33, 1.20)), V((XT - .17, YT - .30, 1.34))]
    p = X.inverted() @ B[-1]
    a0 = math.atan2(p.z + .008, p.x)
    B += [X @ V((.034 * math.cos(a0 + a), .030 + .046 * a / 27.5, -.008 + .035 * math.sin(a0 + a))) for a in (27.5 * j / 70 for j in range(71))]
    NIT_T.set(B)


def i3(t):
    """…zatímco ona nás má dokonale omotané kolem tlapky: kamera odjede a odhalí krále Arnyho."""
    u = t - S(21)
    nalada(1.)
    scena((J, M, K, A), ("klubko", "trun", "koruna", "tlapnit", "omotavka0", "omotavka1", "omotavka2"), ("stolek", "lampy"))
    klubko(t)
    jen_cast(J, "hlava"), jen_cast(M, "hlava"), jen_cast(K, "hlava")
    s = math.sin
    od = float(k(u, (.75, 0.), (1.70, 1.)))
    skub = lambda t: sum(puls(t, slovo(21, i) - .04, .09, .05, .22) for i in (5, 6))      # „omotané“ – škub – „kolem“ – škub
    q = skub(t - .05)
    f = tvar(t, usm=0, OboNahoru=.9, Udiv=.15 + .7 * usta(t, "M"))
    vlasy(lambda t: {**v_klubku(M, hlava=(4 * s(t * 2.1), -12 + 2 * s(t * 4) - 13 * skub(t - .05)), tilt=5 * s(t * 1.8)), **f}, t)
    hraj(J, {**v_klubku(J, hlava=(6 + 6 * q, -6 - 13 * q), tilt=3 * s(t * 1.4) + 9 * q), **tvar(t, None, 0., Mrk=max(.35, mrkani(t, 1.7)), OboNahoru=.5 + .5 * w(u, 2.3, 3.0))})
    hraj(K, {**v_klubku(K, hlava=(-6 - 6 * q, -8 - 13 * q), tilt=3 * s(t * 1.7) - 9 * q), **tvar(t, None, 1., OboNahoru=.6, Udiv=.35)})
    m = .5 + .5 * s(t * 5.2)
    kral(t, {"P.R": (-.125 - .015 * m, -.17, .30 + .03 * m + .10 * skub(t), -60)}, krk=(0, -2, 0), hl=(0, 0, 3 * s(t * 2)))
    nit_na_tlapce()
    P0_, P1_ = (V((XK + .02, -1.86, 1.02)), V((XK, .2, .97)), 34.), (V((XK - .02, -3.24, 1.30)), V((XK - .01, .2, 1.05)), 43.5)
    pr = float(k(u, (1.75, 0.), (4.6, 1., "l")))
    zm = float(k(t, (slovo(21, 7) - .10, 0.), (slovo(21, 7) + .10, 1.), (1e3, 1.)))
    kamera(P0_[0].lerp(P1_[0], od) + V((0, .25 * pr, .05 * pr + .25 * zm)), P0_[1].lerp(P1_[1], od) + V((-.05 * zm, 0, .06 * pr + .52 * zm)), P0_[2] + (P1_[2] - P0_[2]) * od - (22.5 + 1.5 * pr) * zm)
    svetla(1.25, 1.25)


def i4(t):
    """„No konečně jí to došlo.“ – Arny sklopí knihu VÝCHOVA LIDÍ."""
    u = t - S(22)
    nalada(1.)
    scena((A,), ("klubko", "trun", "koruna", "kniha_l"), ("stolek", "lampy"))
    klubko(t)
    dolu = float(k(u, (-.62, 0.), (-.10, 0.), (.14, 1.)))
    kral(t, {"P.L": (.085, -.215, .235 - .10 * dolu, -40), "P.R": (-.085, -.215, .235 - .10 * dolu, -40)}, krk=(0, 2 - 4 * dolu, 0), hl=(0, 0, k(u, (.9, 0.), (1.2, 8.))), Zornice=.35, Privrene=.42, Usmev=.55 * w(u, DEL[22] - .15), Mrk=puls(u, .55, .08, .05, .10))
    KN_L.matrix_world = T(XT, YT - .270 - .02 * dolu, ZT + .060 + .215 - .155 * dolu) @ R4(0, -8 - 16 * dolu, 2 * math.sin(t * 2))
    kamera((XT + .02, k(u, (-.6, -1.62), (2.2, -1.46, "l")), 1.60), (XT, YT, 1.590), 34)
    svetla(1.35, 1.25)


def i5(t):
    """Cink – z klubka vylétne pamlsek; a pak už zbývá jen shodit skleničku z Jarmodovy hlavy."""
    u = t - T_FIN
    nalada(1.)
    scena((J, M, K, A), ("klubko", "trun", "koruna", "zvonek", "pamlsek0", "sklenice0", "omotavka0", "omotavka1", "omotavka2"), ("stolek", "lampy"))
    klubko(t)
    jen_cast(J, "hlava"), jen_cast(M, "hlava.L"), jen_cast(K, "hlava")
    s = math.sin
    vyh = k(t, (CINK + .08, 0.), (CINK + .30, 1.), (CINK + .55, 1.), (CINK + .80, 0.))
    d = v_klubku(M, hlava=(0, -20), tilt=4)
    x, y, Xi = XK + .26, YK_ - .60, M.arm.matrix_world.inverted()
    v = lambda *p: tuple(Xi.to_3x3() @ V(p))
    d.update(L=tuple(Xi @ V((x, y, .78 + .42 * vyh))), Ld=v(-.1, -.1, 1), Lp=v(-.4, .3, .9), Lpole=v(.8, -.3, -.5), pest=(16, 16))
    hraj(M, {**d, **tvar(t, None, .35, Mrk=.3, OboNahoru=.5)})
    kouk = w(u, .95)
    hraj(J, {**v_klubku(J, hlava=(6 + 10 * kouk, -6 - 10 * kouk), tilt=0), **tvar(t, None, 0., OboNahoru=.9 * kouk, Udiv=.25 * w(t, SHOZ - .1), Mrk=mrkani(t, 1.1))})
    hraj(K, {**v_klubku(K, hlava=(-8, -8)), **smich(t)})
    klep = puls(t, CINK - .10, .10, .03, .16)
    VECI["zvonek"].matrix_world = T(XT + .140, YT - .120, ZT + .0725)
    VECI["zvonek_t"].matrix_world = T(XT + .140, YT - .120, ZT + .0725 - .010 * puls(t, CINK, .02, .03, .06))
    chn = CINK + .60                                           # pamlsek je v tlamě
    a, b = V((x - .03, y, 1.36)), V((XT, YT - .25, ZT + .060 + .335))
    let_ = CINK + .30
    VECI["pamlsek0"].hide_render = not (CINK + .10 < t < chn)
    VECI["pamlsek0"].matrix_world = T(M.arm.matrix_world @ ruka(M, "L") + V((-.02, -.02, .07)) if t < let_ else oblouk(t, let_, chn, a, b)) @ R4(90, 0, 500 * max(0, t - let_))
    zv = w(t, chn, chn + .35, .04, .05) * abs(s(t * 15))
    ZPO = ZT + .0725                                           # vršek polštáře, na něm královská sklenička
    G0 = V((XT - .150, YT - .125, ZPO))
    sah = k(t, (chn + .20, 0.), (chn + .42, .75, "o"), (chn + .55, .85), (SHOZ - .42, 1.))      # tlapka ke skleničce
    tl = float(k(t, (SHOZ - .42, 0.), (SHOZ - .28, .30), (SHOZ - .22, .30), (SHOZ, 1., "i"), (KONEC + 1, 1.)))      # tlačí
    dr = V((-.055, -.11, 0)).lerp(V((-.070, -.135, .16)), min(1, sah / .75)) if sah < .75 else V((-.070, -.135, .16)).lerp(V((-.086, -.150, .080)), (sah - .75) / .25)
    kral(t, {"P.R": (dr.x - .060 * tl, dr.y, dr.z, -20 * min(1, sah * 2)), "P.L": (.05 + .085 * klep, -.11 - .01 * klep, .10 * puls(t, CINK - .16, .10, 0, .08) + .085 * klep)}, krk=(-14 * w(t, chn + .20, SHOZ - .50, .15, .12), 2 - 9 * w(t, chn - .22, chn, .08, .06), 0), Mnau=.8 * w(t, chn - .24, chn - .01, .08, .04) + .25 * zv, Usmev=.7, Privrene=.42, Zornice=.4)
    sk = VECI["sklenice0"]
    if t < SHOZ:
        sk.matrix_world = T(G0 + V((-.060 * tl, 0, 0))) @ R4(0, 0, -16 * max(0, tl - .55) / .45)
    else:
        sk.matrix_world = pad(t, SHOZ, G0 + V((-.065, 0, 0)), (-.62, -.12, .10), (20, -190, 0))[0]
    kamera((XK - .035, -2.46 + .06 * u, 1.42), (XK - .03, .2, 1.215), 37)
    svetla(1.3, 1.25)


if __name__ == "__main__":
    print("CASY", [round(x, 2) for x in ZAC], "MER", round(MER, 2), "NE", round(T_NE, 2), "ZA", round(T_ZA, 2), "FIN", round(T_FIN, 2), flush=True)
    A_ = [int(x) for x in sys.argv[sys.argv.index("--") + 1:][:2]]
    renderuj(zabery([(a, b, globals()[n]) for n, a, b in ZABERY]), *A_)
