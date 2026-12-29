"""
Provoz před přechodem: auta i autobusy jedou za sebou, před chodci zpomalí, zastaví v koloně a po přejití se jedno po druhém rozjedou.
Řízení podle modelu IDM (Intelligent Driver Model): zrychlení určuje mezera k autu vpředu nebo k čáře před přechodem.
Zkouška:  python3 bus_provoz.py
"""
import math

import numpy as np

DELKA = dict(e46=4.47, e60=4.84, e92=4.58, octavia1=4.51, octavia2=4.57, octavia3=4.66, superb3=4.86, dodavka=5.91, bus0=8.6, bus1=8.6, bus2=8.6)
PRECHODY = ((-9.3, -6.4), (5.4, 7.2))                          # dva přechody pro chodce: rozsah y
ROZJEZD, BRZDENI, NEJVIC, ODSTUP, MEZERA = 3.0, 3.4, 8.5, .8, 1.2      # m/s², m/s², m/s², s, m v koloně


def provoz(auta, cary, t0, t1, v0=8.5, dt=1 / 120):
    """auta = [(jméno, směr ±1 podél y, y středu v t0, rychlost)], od prvního v pruhu; cary = [(směr, y čáry, od, do[, jen pro koho])] = kdy je na přechodu někdo.
    Vrací f(t) = {jméno: dict(y, yaw, ujeto, v, a, klop)}; klop > 0 = příď dolů při brzdění."""
    n = int(round((t1 - t0) / dt)) + 1
    s, v = [sm * y for _, sm, y, _ in auta], [float(q[3]) for q in auta]
    th, om = [0.] * len(auta), [0.] * len(auta)
    H = np.zeros((len(auta), n, 4))
    for i in range(n):
        t, a = t0 + i * dt, []
        for j, (jm, sm, _, _) in enumerate(auta):
            pr = s[j] + DELKA[jm] / 2                          # přední nárazník
            pred = [(s[q] - DELKA[auta[q][0]] / 2 - pr, v[q]) for q in range(j) if auta[q][1] == sm]
            pred = [min(pred)] if pred else []
            pred += [(sm * c - pr + MEZERA - .25, 0.) for d, c, od, do, *jen in cary if d == sm and od <= t < do and sm * c - pr > -.2 and (not jen or jm in jen)]
            am = 1.6 if jm.startswith("bus") else ROZJEZD       # autobus se rozjíždí pomaleji
            q = 1 - (v[j] / v0) ** 4
            for m, vp in pred:
                q = min(q, 1 - (v[j] / v0) ** 4 - ((MEZERA + max(0., v[j] * ODSTUP + v[j] * (v[j] - vp) / (2 * math.sqrt(am * BRZDENI)))) / max(m, .05)) ** 2)
            a.append(max(-NEJVIC, min(am, am * q)))
        for j in range(len(auta)):
            nv = max(0., v[j] + a[j] * dt)
            sk = (nv - v[j]) / dt                              # skutečné zrychlení; stojící auto už nebrzdí
            om[j] += (100. * (-.30 * sk - th[j]) - 7. * om[j]) * dt      # karoserie na pružinách
            th[j] += om[j] * dt
            H[j, i] = s[j], nv, sk, th[j]
            s[j], v[j] = s[j] + nv * dt, nv
    H[:, :, 2] = [np.convolve(np.pad(r, 6, "edge"), np.ones(13) / 13, "valid") for r in H[:, :, 2]]
    T = t0 + dt * np.arange(n)

    def f(t):
        o = {}
        for j, (jm, sm, y, _) in enumerate(auta):
            q = [float(np.interp(t, T, H[j, :, c])) for c in range(4)]
            o[jm] = dict(y=sm * q[0], yaw=0 if sm < 0 else 180, ujeto=q[0] - sm * y, v=q[1], a=q[2], klop=q[3])
        return o
    for sm, c, od, do, *jen in cary:                           # dokud je na přechodu člověk, žádné auto na něm nesmí být
        a, b = min(PRECHODY, key=lambda p: abs(sum(p) / 2 - c))
        for t in np.arange(max(od, t0), min(do, t1), .05):
            for jm, q in f(t).items():
                if (q["yaw"] == 0) == (sm < 0) and (not jen or jm in jen):
                    assert q["y"] - DELKA[jm] / 2 > b or q["y"] + DELKA[jm] / 2 < a, f"{jm} je v čase {t:.2f} na přechodu"
    return f


if __name__ == "__main__":
    A = [("e60", -1, 14.6, 8.), ("octavia2", -1, 30., 8.), ("dodavka", -1, 39., 8.), ("bus1", -1, 50., 8.), ("superb3", 1, -42., 8.)]
    f = provoz(A, [(-1, -5.35, 3.6, 11.), (1, -10.35, 3.6, 11.)], 2., 15.6)
    P = {round(t, 2): f(t) for t in np.arange(2., 15.6, .05)}
    for t, q in P.items():
        for a, b in (("e60", "octavia2"), ("octavia2", "dodavka"), ("dodavka", "bus1")):
            assert q[b]["y"] - q[a]["y"] - (DELKA[a] + DELKA[b]) / 2 > .8, ("srážka", t, a, b)
        if 3.6 <= t < 11:
            assert q["e60"]["y"] - DELKA["e60"] / 2 > -5.45 and q["superb3"]["y"] + DELKA["superb3"] / 2 < -10.25, ("přejelo čáru", t)
    st = P[10.95]
    assert all(q["v"] < .4 for q in st.values()), ("nestojí", {a: round(q["v"], 2) for a, q in st.items()})
    roz = {a: next(t for t in P if t > 11 and P[t][a]["v"] > .5) for a in st}
    assert roz["e60"] < roz["octavia2"] < roz["dodavka"] < roz["bus1"] < 15.4, roz
    print("PASS  kolona:", {a: round(q["y"], 1) for a, q in st.items()}, " rozjezd:", roz)
