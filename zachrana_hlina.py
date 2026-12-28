"""Modelovací hlína pro hladké postavy: tvary se plynule slévají, z objemu vznikne síť, na ni pramínky srsti a váhy kostí."""
import math

import bpy
import numpy as np
import openvdb as vdb

F = np.float32


def nrm(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * h * k / 6


def otoc(ax=0, ay=0, az=0):
    """Matice otočení ve stupních (z · y · x)."""
    a, b, c = (math.radians(q) for q in (ax, ay, az))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def d_elip(p, c, r, R=None):
    q = p - np.asarray(c, F)
    if R is not None:
        q = q @ np.asarray(R, F)
    r = np.asarray(r, F)
    k0, k1 = np.linalg.norm(q / r, axis=-1), np.linalg.norm(q / (r * r), axis=-1)
    return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -r.min())


def d_kuzel(p, a, b, r1, r2):
    """Kapsle s různými poloměry konců."""
    a, b = np.asarray(a, F), np.asarray(b, F)
    ba = b - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1 / l2
    pa = p - a
    y = pa @ ba
    z = y - l2
    x2 = np.sum((pa * l2 - y[..., None] * ba) ** 2, -1)
    y2, z2 = y * y * l2, z * z * l2
    k = np.sign(rr) * rr * rr * x2
    return np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2,
                    np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1, (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1))


class Hlina:
    """Hromádka tvarů; každý patří jedné kosti. tvar(p) → vzdálenost od povrchu."""

    def __init__(self):
        self.T = []                                            # (funkce, kost, plynulost, ubírá?)

    def elip(self, c, r, kost="", k=.02, R=None, minus=False, zrc=False):
        for s in ((1, -1) if zrc else (1,)):
            M = R if s == 1 or R is None else np.diag([-1., 1, 1]) @ np.asarray(R) @ np.diag([-1., 1, 1])
            self.T.append((lambda p, c=(c[0] * s, *c[1:]), M=M: d_elip(p, c, r, M), self._k(kost, s), k, minus))
        return self

    def kuzel(self, a, b, r1, r2, kost="", k=.02, minus=False, zrc=False):
        for s in ((1, -1) if zrc else (1,)):
            self.T.append((lambda p, a=(a[0] * s, *a[1:]), b=(b[0] * s, *b[1:]): d_kuzel(p, a, b, r1, r2), self._k(kost, s), k, minus))
        return self

    def tvar(self, f, kost="", k=.02, minus=False):
        self.T.append((f, kost, k, minus))
        return self

    @staticmethod
    def _k(kost, s):
        return kost if s == 1 else kost.replace(".L", ".R")

    def pole(self, p):
        d = None
        for f, _, k, m in self.T:
            q = f(p)
            d = q if d is None else (-smin(-d, q, k) if m else smin(d, q, k))
        return d

    def sit(self, lo, hi, krok, uprav=None):
        """Síť povrchu: (vrcholy, plošky – trojúhelníky a čtyřúhelníky). uprav(p, d) může přidat reliéf."""
        lo = np.asarray(lo, float)
        n = np.ceil((np.asarray(hi, float) - lo) / krok).astype(int) + 1
        A = np.empty(n, F)
        Y, Z = np.meshgrid(np.arange(n[1]) * krok + lo[1], np.arange(n[2]) * krok + lo[2], indexing="ij")
        for i in range(0, n[0], 16):                           # po plátcích, ať stačí paměť
            x = np.arange(i, min(i + 16, n[0])) * krok + lo[0]
            p = np.stack((np.broadcast_to(x[:, None, None], (len(x), n[1], n[2])), np.broadcast_to(Y, (len(x), n[1], n[2])), np.broadcast_to(Z, (len(x), n[1], n[2]))), -1).astype(F)
            d = self.pole(p)
            A[i:i + len(x)] = uprav(p, d) if uprav else d
        g = vdb.FloatGrid(krok * 4)
        g.copyFromArray(np.clip(A, -krok * 4, krok * 4))
        g.gridClass = vdb.GridClass.LEVEL_SET
        g.transform = vdb.createLinearTransform(voxelSize=krok)
        P, tri, quad = g.convertToPolygons(isovalue=0., adaptivity=0.)
        return P + lo, [tuple(int(i) for i in q[::-1]) for q in tri] + [tuple(int(i) for i in q[::-1]) for q in quad]

    def vahy(self, P, sousedi, sigma=.010, nej=4):
        """Váhy kostí podle vzdálenosti od jejich tvarů; mísí se jen sousední kosti."""
        kosti = sorted({q[1] for q in self.T if not q[3]})
        D = np.stack([np.min([f(P.astype(F)) for f, b, _, m in self.T if b == j and not m], 0) for j in kosti], 1)
        b0 = D.argmin(1)
        ok = np.array([[a == b or b in sousedi.get(a, ()) or a in sousedi.get(b, ()) for b in kosti] for a in kosti])
        W = np.exp(-(D - D[np.arange(len(P)), b0][:, None]) / sigma) * ok[b0]
        W[W < np.sort(W, 1)[:, -min(nej, W.shape[1])][:, None]] = 0
        W[W < .02] = 0
        return kosti, W / W.sum(1, keepdims=True)


# ============================================================================ sítě do Blenderu
def vyhlad(P, Q, kolik=2, sila=.5):
    """Zjemní schůdky z objemu (průměr sousedů)."""
    E = np.array([(a, b) for q in Q for a, b in zip(q, q[1:] + q[:1])])
    n = np.bincount(E[:, 0], minlength=len(P)) + np.bincount(E[:, 1], minlength=len(P))
    for _ in range(kolik):
        S = np.zeros_like(P)
        np.add.at(S, E[:, 0], P[E[:, 1]])
        np.add.at(S, E[:, 1], P[E[:, 0]])
        P = P * (1 - sila) + S / np.maximum(n, 1)[:, None] * sila
    return P


def normaly(P, Q):
    N = np.zeros_like(P)
    for m in {len(q) for q in Q}:
        q = np.array([a for a in Q if len(a) == m])
        n = np.cross(P[q[:, 1]] - P[q[:, 0]], P[q[:, 2]] - P[q[:, 0]])
        if m == 4:
            n = n + np.cross(P[q[:, 2]] - P[q[:, 0]], P[q[:, 3]] - P[q[:, 0]])
        for i in range(m):
            np.add.at(N, q[:, i], n)
    return nrm(N)


class Dily:
    """Skládá díly jedné postavy do jedné sítě: vrcholy, plošky, materiály, barvy, váhy a pomocné vlastnosti."""

    def __init__(self):
        self.P, self.Q, self.M, self.B, self.W, self.X, self.n = [], [], [], [], {}, {}, 0

    def pridej(self, P, Q, mat, barva=(1, 1, 1), vahy=None, **navic):
        """vahy = jméno kosti, nebo (kosti, matice); navic = další vlastnosti vrcholů (n×3 nebo n×1)."""
        P = np.asarray(P, float)
        B = np.asarray(barva, float)
        self.P.append(P)
        self.Q += [tuple(i + self.n for i in q) for q in Q]
        self.M += list(mat) if isinstance(mat, (list, np.ndarray)) else [mat] * len(Q)
        self.B.append(np.broadcast_to(B, (len(P), 3)))
        if isinstance(vahy, str):
            vahy = ([vahy], np.ones((len(P), 1)))
        for j, w in zip(vahy[0], vahy[1].T):
            i = np.nonzero(w > 0)[0]
            self.W.setdefault(j, []).append((i + self.n, w[i]))
        for jm, h in navic.items():
            self.X.setdefault(jm, []).append((self.n, np.asarray(h, float).reshape(len(P), -1)))
        self.n += len(P)
        return self

    def hotovo(self, jmeno, materialy, kostra=None, hladce=True):
        me = bpy.data.meshes.new(jmeno)
        P = np.concatenate(self.P)
        me.from_pydata(P.tolist(), [], self.Q)
        for m in materialy:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.asarray(self.M, np.int32))
        me.polygons.foreach_set("use_smooth", np.full(len(self.Q), hladce))
        a = me.color_attributes.new("Barva", "FLOAT_COLOR", "POINT")
        B = np.concatenate(self.B)
        a.data.foreach_set("color", np.concatenate((B, np.ones((len(B), 1))), 1).astype(F).ravel())
        hlad = np.zeros((len(P), 3))
        for i, h in self.X.pop("Hlad", ()):                    # Hlad = normála kůže pod pramínkem: srst se stínuje měkce jako povrch
            hlad[i:i + len(h)] = h
        for jm, L in self.X.items():
            m = L[0][1].shape[1]
            H = np.zeros((len(P), 3 if m > 1 else 1), F)
            for i, h in L:
                H[i:i + len(h), :m] = h
            a = me.attributes.new(jm, "FLOAT_VECTOR" if m > 1 else "FLOAT", "POINT")
            a.data.foreach_set("vector" if m > 1 else "value", H.ravel())
        me.update()
        if hlad.any():
            N = np.empty(len(P) * 3, F)
            me.vertices.foreach_get("normal", N)
            N = N.reshape(-1, 3)
            z = np.linalg.norm(hlad, axis=1) > 0
            N[z] = nrm(N[z] * .25 + hlad[z] * .75)
            me.normals_split_custom_set_from_vertices(N.tolist())
        o = bpy.data.objects.new(jmeno, me)
        bpy.context.scene.collection.objects.link(o)
        for j, L in self.W.items():
            g = o.vertex_groups.new(name=j)
            for i, w in L:
                for h in np.unique(np.round(w, 2)):            # po hladinách vah, je to řádově rychlejší než po vrcholech
                    g.add(i[np.round(w, 2) == h].tolist(), float(h), "REPLACE")
        if kostra:
            o.parent = kostra
            m = o.modifiers.new("Armature", "ARMATURE")
            m.object = kostra
        return o


def mrizka_sit(P):
    """Síť z mřížky bodů (u × v × 3)."""
    a, b = P.shape[:2]
    return P.reshape(-1, 3), [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]


def koule_sit(c, r, nu=24, nv=16, R=None):
    """Koule z trojúhelníků a čtyřúhelníků s póly na ose y (vepředu a vzadu)."""
    r = np.broadcast_to(np.asarray(r, float), (3,))
    P = [(0, -1, 0)] + [(math.sin(math.pi * i / nv) * math.cos(2 * math.pi * j / nu), -math.cos(math.pi * i / nv), math.sin(math.pi * i / nv) * math.sin(2 * math.pi * j / nu)) for i in range(1, nv) for j in range(nu)] + [(0, 1, 0)]
    q = lambda i, j: 1 + (i - 1) * nu + j % nu
    Q = [(0, q(1, j + 1), q(1, j)) for j in range(nu)] + [(q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)) for i in range(1, nv - 1) for j in range(nu)] + [(len(P) - 1, q(nv - 1, j), q(nv - 1, j + 1)) for j in range(nu)]
    P = np.array(P) * r
    return (P if R is None else P @ np.asarray(R).T) + np.asarray(c, float), Q


def trubka_sit(B, r, n=8, uzav=False):
    """Hladká trubka po bodech s proměnným poloměrem."""
    B = np.asarray(B, float)
    r = np.broadcast_to(np.asarray(r, float), (len(B),))
    T = nrm(np.roll(B, -1, 0) - np.roll(B, 1, 0)) if uzav else nrm(np.gradient(B, axis=0))
    a = np.array([0, 0, 1.]) if abs(T[0][2]) < .8 else np.array([1., 0, 0])
    P = []
    for b, t, q in zip(B, T, r):
        a = a - t * (a @ t)
        a = a / np.linalg.norm(a)
        c = np.cross(t, a)
        P += [b + (a * math.cos(2 * math.pi * j / n) + c * math.sin(2 * math.pi * j / n)) * q for j in range(n)]
    m = len(B)
    Q = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m if uzav else m - 1) for j in range(n)]
    if not uzav:
        Q += [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]
    return np.array(P), Q


# ============================================================================ srst
def body_na_siti(P, Q, rozestup, rnd, hustota=None):
    """Rovnoměrně rozházené body na povrchu: nejvýš jeden v každé krychličce. hustota(p) → 0–1 prořídne."""
    T = np.array([t for q in Q if len(q) == 4 for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))] + [q for q in Q if len(q) == 3])
    A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    S = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2
    n = int(S.sum() / rozestup ** 2 * 6)
    i = rnd.choice(len(T), n, p=S / S.sum())
    u, v = rnd.random(n), rnd.random(n)
    z = u + v > 1
    u[z], v[z] = 1 - u[z], 1 - v[z]
    w = np.stack((1 - u - v, u, v), 1)
    p = A[i] * w[:, :1] + B[i] * w[:, 1:2] + C[i] * w[:, 2:]
    r = rozestup * 1.12
    _, j = np.unique(np.floor(p / r).astype(np.int64) @ np.array([1, 100003, 10000600009]), return_index=True)
    if hustota is not None:
        j = j[rnd.random(len(j)) < hustota(p[j])]
    return p[j], T[i[j]], w[j]


def praminky(p, n, smer, delka, sirka, zved, rnd, rozhoz=.22):
    """Zahnuté pramínky srsti: 7 vrcholů na pramínek. smer = po srsti, zved = odstávání (0–1). Vrací (P, Q, pořadí pramínku, 0 kořen – 1 špička)."""
    m = len(p)
    delka, sirka, zved = (np.broadcast_to(np.asarray(q, float), (m,)) for q in (delka, sirka, zved))
    t = smer - n * np.sum(smer * n, 1, keepdims=True)
    t = nrm(nrm(t) + rnd.normal(0, rozhoz, (m, 3)))
    t = nrm(t - n * np.sum(t * n, 1, keepdims=True))
    w = np.cross(t, n)
    L, S, Z = (delka * rnd.uniform(.75, 1.25, m))[:, None], (sirka * rnd.uniform(.8, 1.2, m))[:, None], zved[:, None]
    a = p - n * S * .5
    g = nrm(t + n * Z)
    b = p + g * L * .50 + n * S * .35
    c = b + nrm(t + n * Z * .25) * L * .55
    P = np.stack((a - w * S * .42, a + w * S * .42, a + n * S * .5, b - w * S * .5, b + w * S * .5, b + n * S * .55, c), 1).reshape(-1, 3)
    z = np.arange(m)[:, None, None] * 7
    q4 = (z + np.array([[2, 5, 3, 0], [1, 4, 5, 2], [0, 3, 4, 1]])).reshape(-1, 4)
    q3 = (z + np.array([[5, 6, 3], [4, 6, 5], [3, 6, 4]])).reshape(-1, 3)
    return P, [tuple(q) for q in q4.tolist()] + [tuple(q) for q in q3.tolist()], np.repeat(np.arange(m), 7), np.tile([0, 0, 0, .55, .55, .55, 1.], m)
