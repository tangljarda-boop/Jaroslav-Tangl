"""Látka pro postel_scena.py: malý polohový (PBD) řešič v numpy – prostěradlo se napíná, plachtí, padá a kloudně leží."""
import numpy as np


class Latka:
    """Mřížka nx × ny vrcholů. Vazby jsou rozdělené do skupin bez společných vrcholů, takže jdou řešit naráz."""

    def __init__(self, nx, ny, sx, sy):
        self.nx, self.ny, self.sx, self.sy = nx, ny, sx, sy
        I = np.arange(nx * ny).reshape(ny, nx)
        self.I = I
        u, v = np.meshgrid(np.linspace(-.5, .5, nx) * sx, np.linspace(-.5, .5, ny) * sy)
        self.uv = np.stack([u.ravel(), v.ravel()], 1)
        g = []

        def add(a, b, k):
            a, b = a.ravel(), b.ravel()
            if len(a):
                g.append((a, b, np.linalg.norm(self.uv[a] - self.uv[b], axis=1), k))
        for p in (0, 1):
            add(I[:, p:-1:2], I[:, p + 1::2][:, :I[:, p:-1:2].shape[1]], 1)
            add(I[p:-1:2], I[p + 1::2][:I[p:-1:2].shape[0]], 1)
            a, b = I[p:-1:2], I[p + 1::2]
            n = min(len(a), len(b))
            for q in (0, 1):
                m = a[:n, q:-1:2].shape[1]
                add(a[:n, q:-1:2], b[:n, q + 1::2][:, :m], .45)
                add(a[:n, q + 1::2][:, :m], b[:n, q:-1:2], .45)
        for p in range(4):                                             # ohyb (ob jeden vrchol)
            c = np.arange(p, nx - 2, 4)
            add(I[:, c], I[:, c + 2], .06)
            c = np.arange(p, ny - 2, 4)
            add(I[c], I[c + 2], .06)
        self.g = g
        self.faces = [(I[j, i], I[j, i + 1], I[j + 1, i + 1], I[j + 1, i]) for j in range(ny - 1) for i in range(nx - 1)]

    def normals(self, x):
        P = x.reshape(self.ny, self.nx, 3)
        du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
        n = np.cross(du, dv).reshape(-1, 3)
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

    def sim(self, x0, t0, frames, pins, coll, fps=24, sub=14, it=3, drag=5.0, damp=.35, mu=.35, wind=None, v0=None, g=9.81, zahrat=0):
        """pins(t) -> (indexy, polohy); coll(t) -> [("box",střed,půlrozměr)|("sph",c,r)|("cap",a,b,r)|("rov",normála,d)]. Vrací polohy [snímek, vrchol, 3]."""
        x, v = x0.astype(float).copy(), np.zeros_like(x0, float) if v0 is None else v0.copy()
        h = 1 / fps / sub
        out = np.empty((frames, len(x), 3), np.float32)
        for f in range(-zahrat, frames):
            if f >= 0:
                out[f] = x
            for s in range(sub):
                t = t0 + max(0, f) / fps + ((s + 1) * h if f >= 0 else 0)
                v[:, 2] -= g * h
                n = self.normals(x)
                rel = v - (wind(t, x) if wind else 0)
                v -= np.minimum(drag * h, .9) * (rel * n).sum(1, keepdims=True) * n
                v *= 1 - damp * h
                p = x + v * h
                w = np.ones(len(x))
                idx, pos = pins(t)
                if len(idx):
                    w[idx] = 0
                    p[idx] = pos
                C = coll(t)
                for _ in range(it):
                    for a, b, L, k in self.g:
                        d = p[a] - p[b]
                        l = np.linalg.norm(d, axis=1)
                        ws = w[a] + w[b]
                        c = np.where(ws > 0, (l - L) / np.maximum(l * ws, 1e-9) * k, 0)[:, None] * d
                        p[a] -= c * w[a][:, None]
                        p[b] += c * w[b][:, None]
                    self._koll(p, x, w, C, mu / it)
                if len(idx):
                    p[idx] = pos
                v = (p - x) / h
                sp = np.linalg.norm(v, axis=1, keepdims=True)
                v *= np.minimum(1, 14 / np.maximum(sp, 1e-9))
                x = p
        self.v = v
        return out

    @staticmethod
    def _koll(p, x, w, C, mu):
        for c in C:
            if c[0] == "box":
                ce, hf = np.asarray(c[1]), np.asarray(c[2])
                q = p - ce
                ins = (np.abs(q) < hf).all(1) & (w > 0)
                if not ins.any():
                    continue
                i = np.nonzero(ins)[0]
                dep = hf - np.abs(q[i])
                dep[:, 2] = np.where(q[i, 2] > 0, dep[:, 2] * .55, 9)       # raději ven nahoru než bokem, nikdy dolů
                ax = dep.argmin(1)
                nn = np.zeros((len(i), 3))
                nn[np.arange(len(i)), ax] = np.where(q[i, ax] >= 0, 1, -1)
                dd = (hf - np.abs(q[i]))[np.arange(len(i)), ax]
            elif c[0] == "rov":                                             # rovina (podlaha, zeď): p · n ≥ d
                hl = p @ np.asarray(c[1], float)
                i = np.nonzero((hl < c[2]) & (w > 0))[0]
                if not len(i):
                    continue
                nn = np.tile(np.asarray(c[1], float), (len(i), 1))
                dd = c[2] - hl[i]
            else:
                if c[0] == "sph":
                    a, r = np.asarray(c[1]), c[2]
                    d = p - a
                else:
                    a, b, r = np.asarray(c[1]), np.asarray(c[2]), c[3]
                    ab = b - a
                    u = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
                    d = p - (a + u[:, None] * ab)
                l = np.linalg.norm(d, axis=1)
                i = np.nonzero((l < r) & (w > 0))[0]
                if not len(i):
                    continue
                nn = d[i] / np.maximum(l[i, None], 1e-6)
                dd = r - l[i]
            p[i] += nn * dd[:, None]
            dp = p[i] - x[i]
            dt_ = dp - (dp * nn).sum(1, keepdims=True) * nn
            p[i] -= dt_ * mu
