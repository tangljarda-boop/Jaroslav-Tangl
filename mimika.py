"""Mimika společná pro filmy: vlasy, které se za hlavou dohoupnou, a oči s víčky, které se v mezipolohách nezanoří do obličeje."""
from jadro3d import *          # noqa: F403
from mathutils.bvhtree import BVHTree


def vlasy(q, p, t):
    """Žena q (kostra Marmodl) s pohybem vlasů: p(t) → póza; prameny zaostávají za hlavou."""
    q.poza(**p(t - .09))
    a = q.bod("head", (0, 0, 1.55))
    Ga = q.G["head"].copy()
    q.poza(**p(t))
    b = q.bod("head", (0, 0, 1.55))
    Gb = q.G["head"]
    v = (Gb.transposed() @ (a - b)) * 1.6
    ot = Ga.transposed() @ Gb
    kr = math.degrees(math.atan2(ot[1][0], ot[0][0])) * .8
    svisle = Gb.transposed() @ V((0, 0, -1))                   # náklon hlavy: vlasy visí dál dolů
    for jm, sg in (("vlasy_zada", 1), ("vlasy_L", 1), ("vlasy_P", 1)):
        for i, f in ((1, .5), (2, .9), (3, 1.2)):
            c = q.P.get(f"{jm}{i}")
            if c is None:
                continue
            rx = math.degrees(math.atan2(-(svisle.y * .45 + v.y * 2.2), 1)) * f
            ry = math.degrees(math.atan2(svisle.x * .45 + v.x * 2.2 + rad(kr) * .3 * (1 if jm != "vlasy_zada" else -1), 1)) * f
            rx = max(-6, min(30, rx)) if jm != "vlasy_zada" else max(-30, min(4, rx))      # nezajet do těla
            R_ = q.rest[c.name]
            c.rotation_quaternion = (R_.transposed() @ (Rx(-rx if False else rx * -1) @ Ry(-max(-22, min(22, ry)))) @ R_).to_quaternion()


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


def obliceje(lide, A=None):
    """Oči a víčka lidí (a kocoura A) i v mezipolohách výrazů před povrchem obličeje."""
    strom = lambda pl: (lambda P_: BVHTree.FromPolygons(P_.tolist(), pl.tolist()))

    def plochy(q, *m):
        me = q.face.data
        return np.array([(*p.vertices[:], p.vertices[-1])[:4] for p in me.polygons if len(p.vertices) < 5 and me.materials[p.material_index].name.split(".")[0].endswith(tuple("_" + x for x in m))])

    def hybe(q, jm, pl):
        a, b = (np.array([d.co[:] for d in q.keys[n].data]) for n in (jm, "Basis"))
        return pl[(np.abs(a - b).max(1) > 1e-6)[pl].all(1)]
    vicko = lambda q: plochy(q, "vicko", "kuze_tm")            # děti s jinou pletí mají víčko v barvě kůže
    vicka = lambda q, oko: (vicko(q), np.vstack((vicko(q), hybe(q, "Mrk", plochy(q, "cerna")))), strom(oko))
    if A:
        cerna, duha, pusa = plochy(A, "cerna"), plochy(A, "oko"), plochy(A, "pusa", "jazyk")
        zorn = hybe(A, "Zornice", cerna)
        brada = BVHTree.FromPolygons([v.co[:] for v in A.body.data.vertices], [p.vertices[:] for p in A.body.data.polygons])
        _vysunuti(A, ("VenPusa", pusa, np.vstack((pusa, hybe(A, "Mnau", cerna))), lambda P_: brada, .0012, lambda H: max(H["Mnau"], H["Udiv"]) > .02),
                  ("VenZornice", zorn, np.vstack((zorn, hybe(A, "PohledL", plochy(A, "bila")))), strom(duha), .0004, lambda H: 1),
                  ("VenVicka", *vicka(A, np.vstack((duha, zorn, hybe(A, "PohledL", plochy(A, "bila"))))), .0006, lambda H: max(H["Mrk"], H["Privrene"]) > .02))
    for q in lide:
        d_ = plochy(q, "duhovka")
        X = np.array([v.co[:] for v in q.face.data.vertices])[d_]
        n_ = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
        vpredu = d_[n_[:, 1] < -.45 * np.linalg.norm(n_, axis=1)]                 # jen líc duhovky, okraj koule smí být zapuštěný
        oko = np.vstack([hybe(q, "PohledL", plochy(q, m)) for m in ("duhovka", "cerna", "zuby")])
        _vysunuti(q, ("VenOci", vpredu, oko, strom(plochy(q, "oko_bila")), .0004, lambda H: max(H["PohledL"], H["PohledP"], H["Soustredeni"]) > .02),
                  ("VenVicka", *vicka(q, np.vstack((oko, plochy(q, "oko_bila")))), .0006, lambda H: H["Mrk"] > .02))
