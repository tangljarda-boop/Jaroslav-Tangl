"""Ohebný kapr (postavy/kapr) pro „Taxi a kapr“ a „Guláš od Ježíška“."""
from jadro3d import *          # noqa: F403

O = bpy.data.objects
T = lambda *p: Matrix.Translation(p)


class Kapr:
    """Ohebný kapr: tělo se ohýbá podél páteře, hlava je pevná; oči, víčka a pusa mají vlastní pohyb."""
    KOTVA = .30                                                # místo na těle, které drží v hladině vody

    def __init__(self):
        self.o, self.cepice = O["Kapr"], O["Cepicka"]
        me = self.o.data
        n = len(me.vertices)
        a = np.empty(n * 3)
        me.vertices.foreach_get("co", a)
        self.co = a.reshape(-1, 3)
        c = np.empty(n, int)
        me.attributes["cast"].data.foreach_get("value", c)
        self.cast = c

    def poza(self, M, hlava=(0, 0, 0), telo=90, ohyb=0, faze=0, pusa=.35, usmev=0, look=(0, 0), vicko=.12, oci=1., vys=0, mav=0, cepice=False):
        """M = matice tašky; hlava = (otočení, zdvih, náklon) ve stupních; look = kam koukají zornice (do strany, nahoru)."""
        X, c = self.co.copy(), self.cast
        for sg, zo, vi, ok in ((1, 1, 3, 8), (-1, 2, 4, 9)):
            o_ = np.array((sg * .040, .050, .040))
            B = basis(V((sg * .62, -.78, .06)).normalized(), V((0, 0, 1)))
            otoc = lambda ids, R: X.__setitem__(ids, (X[ids] - o_) @ np.array(R).T + o_)
            otoc(c == zo, Matrix.Rotation(rad(look[0]), 3, B.col[1]) @ Matrix.Rotation(rad(look[1]), 3, B.col[2]))
            otoc(c == vi, Matrix.Rotation(-rad(78) * vicko, 3, B.col[2]))
            ids = (c == zo) | (c == vi) | (c == ok)
            X[ids] = (X[ids] - o_) * oci + o_
        p = c == 5
        X[p, 0] *= 1.12 - .25 * pusa + .25 * usmev
        X[p, 2] = -.004 + (X[p, 2] + .004) * (.42 + 1.0 * pusa) + usmev * 16 * X[p, 0] ** 2
        X[p, 1] -= .010 * pusa
        f = (c == 7) & (np.abs(X[:, 0]) > .05)
        d_, u_ = np.abs(X[f, 0]) - .05, rad(48) * mav
        X[f, 0], X[f, 2] = np.sign(X[f, 0]) * (.05 + d_ * math.cos(u_)), X[f, 2] + d_ * math.sin(u_)
        X[:, 2] *= 1 - .6 * np.clip((X[:, 1] - .38) / .09, 0, 1) * (telo > 45)          # ocas se v tašce složí
        ys = np.linspace(0, .56, 29)
        h = np.clip((ys - .10) / .15, 0, 1)
        h = h * h * (3 - 2 * h)
        el = hlava[1] * (1 - h) + telo * h
        ya = hlava[0] * (1 - h) + ohyb * np.sin(faze - ys * 9) * np.clip(.35 + ys * 1.6, 0, 1)
        R = np.array([np.array(Rz(b) @ Rx(-a) @ Ry(hlava[2] * (1 - q))) for a, b, q in zip(el, ya, h)])
        P = np.zeros((29, 3))
        for i in range(28):
            P[i + 1] = P[i] + (R[i] + R[i + 1])[:, 1] / 2 * (ys[1] - ys[0])
        P -= P[round(self.KOTVA / .02)]
        u = np.clip(X[:, 1], 0, .5599) / .02
        i, w = u.astype(int), (u % 1)[:, None]
        zb = np.stack([X[:, 0], X[:, 1] - np.clip(X[:, 1], 0, .56), X[:, 2]], 1)
        Y = (P[i] + np.einsum("nij,nj->ni", R[i], zb)) * (1 - w) + (P[i + 1] + np.einsum("nij,nj->ni", R[i + 1], zb)) * w
        self.o.data.vertices.foreach_set("co", Y.ravel())
        self.o.data.update()
        self.o.matrix_world = K = M @ T(0, 0, .312 + vys)
        self.o.hide_render = False
        q = Matrix([list(x) for x in R[0]])
        self.hlava = K @ (T(*P[0]) @ q.to_4x4())
        self.cepice.hide_render = not cepice
        self.cepice.matrix_world = self.hlava @ T(.004, .088, .074) @ (Rx(-14) @ Ry(-10)).to_4x4()
