"""
Kreslený vzhled, část obrazová: z vrstev Blenderu (kresba3d.py) udělá temnou ručně kreslenou ilustraci – tušové linky, šrafování podle tvaru, kvašové plochy, papír.
Spuštění pro kontrolu:  python kresba.py cesta_bez_pripony vystup.png [varianta]
"""
import json
import os
import sys

import cv2
import numpy as np

INKOUST = np.array((.085, .066, .058), np.float32)            # skoro černá sépie
STIN, SVETLO = np.array((.80, .93, .98), np.float32), np.array((1.07, 1.0, .86), np.float32)
_SUM = {}


def nacti(cesta, k_):
    import OpenEXR
    f = OpenEXR.File(f"{cesta}_{k_}.exr")
    v = {}
    for p in f.parts:
        for n, c in p.channels.items():
            v[n.split(".", 1)[1]] = c.pixels
    o = {"z": v["Depth.Z"], "a": v["Diffuse Color"][..., :3].astype(np.float32), "e": v["Emission"][..., :3].astype(np.float32)}
    if k_ == "c":
        o["n"], o["id"] = np.dstack([v["Normal." + q] for q in "XYZ"]), v["cislo.X"]
    else:
        o["c"] = v["Combined"].astype(np.float32)
    return o


def sum_(h, w, m, seed, okt=2):
    """Měkký šum 0–1 s velikostí skvrn m px (uložený, ať se nepočítá znovu)."""
    q = (h, w, m, seed, okt)
    if q not in _SUM:
        rn, s, a = np.random.default_rng(seed * 7919 + int(m * 13)), 0, 1.
        for i in range(okt):
            mm = max(1.5, m / 2 ** i)
            s = s + a * cv2.resize(rn.random((int(h / mm) + 3, int(w / mm) + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
            a *= .5
        lo, hi = np.percentile(s[::7, ::7], (2, 98))
        if len(_SUM) > 60:
            _SUM.clear()
        _SUM[q] = np.clip((s - lo) / (hi - lo), 0, 1)
    return _SUM[q]


def hl(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x < .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - .055)


def papir(h, w):
    q = ("papir", h, w)
    if q not in _SUM:
        rn = np.random.default_rng(5)
        z = cv2.GaussianBlur(rn.random((h, w)).astype(np.float32), (0, 0), .9)
        z = (z - z.mean()) / z.std()
        vl = cv2.GaussianBlur(rn.random((h, w)).astype(np.float32), (0, 0), sigmaX=6, sigmaY=.8)
        vl = (vl - vl.mean()) / vl.std()
        _SUM[q] = 1 + .028 * z + .016 * vl + .10 * (sum_(h, w, 260, 3, 3) - .5) + .05 * (sum_(h, w, 40, 4, 2) - .5)
    return _SUM[q]


def kresba(cesta, varianta=0, expo=1., srafy=1., linky=1., mlha=None, stupne=.62, sytost=.72, tma=0., bez_pozadi=True, zar=1., tuse=None, vrat_z=False):
    """→ (RGB 0–1, alfa 0–1). varianta = jiný tah ruky (linky a šrafy se mezi variantami zachvějí). mlha = (od, do, síla, barva)."""
    C, S = nacti(cesta, "c"), nacti(cesta, "s")
    M = np.array(json.load(open(cesta + "_k.json"))["kam"], np.float32) if os.path.exists(cesta + "_k.json") else np.eye(3, dtype=np.float32)
    h, w = C["z"].shape
    me = w / 1188
    z = np.where(C["z"] > 1e6, 1e6, C["z"]).astype(np.float32)
    je = z < 1e5
    v = varianta % 3
    # --- světlo: podíl osvětleného obrazu a barvy; díry v pozadí se zalijí okolím, ať se u obrysu nedělá lem
    a_s = (S["z"] < 1e5).astype(np.float32)
    svit = S["e"].max(2) > .05
    L = np.clip((S["c"][..., :3] - S["e"]) / np.maximum(S["a"], .02), 0, 12)
    va = a_s * (1 - svit)
    L = np.where(va[..., None] > 0, L, 0)
    bl = lambda q, s: cv2.GaussianBlur(q, (0, 0), s)
    L = np.where(va[..., None] > 0, L, bl(L, 4) / np.maximum(bl(va, 4), 1e-3)[..., None])
    L = np.where(svit[..., None], 1.3, L)                      # co samo svítí, je plně osvětlené
    L = cv2.resize(bl(L, 1.1), (w, h), interpolation=cv2.INTER_LINEAR)
    lum = L @ np.array((.25, .6, .15), np.float32)
    T = 1 - np.exp(-1.35 * expo * lum)
    T = np.clip(T + (sum_(h, w, 90 * me, 11 + v // 3) - .5) * .10 + (sum_(h, w, 14 * me, 12) - .5) * .05, 0, 1)
    # --- kvašové plochy: tři tóny s měkkou hranou, zbytek plynule
    kv = .16 + .26 * hl(T, .13, .21) + .30 * hl(T, .38, .47) + .30 * hl(T, .68, .78)
    ton = stupne * kv + (1 - stupne) * (.10 + .92 * T)
    ton = ton * (1 - tma)
    b = np.clip(srgb(C["a"]), 0, 1)
    sed = (b @ np.array((.3, .59, .11), np.float32))[..., None]
    b = sed + (b - sed) * sytost
    ti = L / np.maximum(lum, 1e-3)[..., None]
    ti = 1 + (np.clip(ti, .45, 1.8) - 1) * .62
    m = hl(T, .15, .8)[..., None]
    o = b * ton[..., None] * (STIN * (1 - m) + SVETLO * m) * ti
    # --- okraj skvrny: barva se u hranice tónu lehce slije
    o *= (1 - .10 * np.exp(-((T - .42) / .035) ** 2) - .08 * np.exp(-((T - .17) / .03) ** 2))[..., None]
    # --- hrany: hloubka, dílky, lom ploch
    d2 = np.zeros((h, w), np.uint8)
    di, dn = d2.copy(), d2.copy()
    n = C["n"].astype(np.float32)
    for ax in (0, 1):
        p = [slice(None)] * 2
        q = [slice(None)] * 2
        p[ax], q[ax] = slice(0, -1), slice(1, None)
        p, q = tuple(p), tuple(q)
        zz = np.abs(np.diff(z, 2, axis=ax))
        st = [slice(None)] * 2
        st[ax] = slice(1, -1)
        d2[tuple(st)] |= (zz > .022 * np.minimum(z[tuple(st)], 60)).astype(np.uint8)
        obe = je[p] & je[q]
        di[p] |= (obe & (np.abs(C["id"][p] - C["id"][q]) > 1e-4)).astype(np.uint8)
        dn[p] |= (obe & ((n[p] * n[q]).sum(2) < .80)).astype(np.uint8)
    dal = lambda q: cv2.distanceTransform(1 - q, cv2.DIST_L2, 3) if q.any() else np.full((h, w), 99, np.float32)
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    A_ = 3.0 * me
    wx, wy = (sum_(h, w, 46 * me, 21 + v) - .5) * A_ + (sum_(h, w, 210 * me, 31) - .5) * 5 * me, (sum_(h, w, 46 * me, 24 + v) - .5) * A_ + (sum_(h, w, 210 * me, 34) - .5) * 5 * me
    tl = .45 + 1.0 * sum_(h, w, 60 * me, 41 + v)
    tus = np.zeros((h, w), np.float32)
    daleko = np.clip(1.15 - z / 60, .35, 1)
    for hr, si, kryje in ((d2, 2.5, 1.), (di, 1.55, .92), (dn, 1.15, .70)):
        hust = cv2.GaussianBlur(hr.astype(np.float32), (0, 0), 7 * me)
        fa = np.clip(1.30 - 3.1 * hust, .10, 1) if hr is not d2 else np.clip(1.4 - 2.0 * hust, .35, 1)
        D = cv2.remap(dal(hr), (gx + wx).astype(np.float32), (gy + wy).astype(np.float32), cv2.INTER_LINEAR)
        sir = si * me * tl * linky * (.6 + .4 * fa) * (.55 + .45 * daleko)
        tus = np.maximum(tus, np.clip(sir - D + .5, 0, 1) * kryje * fa * (.55 + .45 * daleko))
    # --- šrafy: směr podle sklonu plošky, hustota podle tmy
    if srafy:
        nk = n @ M                                             # normála v prostoru kamery
        uh = np.degrees(np.arctan2(nk[..., 1], nk[..., 0])) + 90
        uh = np.where(np.hypot(nk[..., 0], nk[..., 1]) < .28, 40. + 45 * (sum_(h, w, 330 * me, 81) > .5), uh)      # plocha čelem ke kameře: šikmé tahy po skvrnách
        ix = (np.round(uh / 22.5) % 8).astype(np.uint8)
        per = 8.6 * me
        wob = (sum_(h, w, 70 * me, 51 + v) - .5) * 5.5 * me
        gat = .55 + .9 * sum_(h, w, 26 * me, 61 + v)
        S1, S2 = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
        ne = C["e"].max(2) < .05
        c1, c2 = np.clip((.43 - T) / .43, 0, 1) ** .8 * .48 * gat * ne, np.clip((.22 - T) / .22, 0, 1) ** .8 * .46 * gat * ne
        for i in range(8):
            mk = ix == i
            if not mk.any():
                continue
            for posun, cc, CIL in ((0, c1, S1), (3, c2, S2)):
                f = math_rad((i + posun) * 22.5)
                u = gx[mk] * np.sin(f) - gy[mk] * np.cos(f) + wob[mk]
                s = np.abs((u / per + .13 * v) % 1 - .5) * 2
                CIL[mk] = np.clip((cc[mk] - s) * per * .5 / .9 + .5, 0, 1) * (cc[mk] > .02)
        tm = np.maximum(S1 * .62, S2 * .62) * srafy
        tus = 1 - (1 - tus) * (1 - tm * np.where(je, 1, 0) * np.clip(1.1 - z / 90, .25, 1))
    ink = INKOUST if tuse is None else np.array(tuse, np.float32)
    o = o * (1 - tus[..., None]) + ink * tus[..., None]
    # --- vlastní svit (okna, lampy, oheň) a záře kolem
    e = np.clip(C["e"], 0, 6)
    if e.max() > .05:
        sv = e.max(2)
        ez = 1 - np.exp(-e * 1.1)
        o = o * (1 - np.clip(sv * 1.2, 0, 1)[..., None] * (1 - .8 * tus[..., None])) + ez * np.clip(sv * 1.2, 0, 1)[..., None] * (1 - .85 * tus[..., None])
        mm = cv2.resize(e, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
        g = cv2.resize(sum(bl(mm, s * me) * q for s, q in ((3, .50), (10, .55), (26, .6))), (w, h), interpolation=cv2.INTER_LINEAR)
        o = 1 - (1 - np.clip(o, 0, 1)) * (1 - np.clip(1 - np.exp(-g * .8 * zar), 0, .85))
    if mlha:
        od, do, si, ba = mlha
        f = (hl(z, od, do) * si * (.82 + .30 * sum_(h, w, 200 * me, 71, 3)))[..., None]
        o = o * (1 - f) + np.array(ba, np.float32) * f
    o = np.clip(o * papir(h, w)[..., None], 0, 1)
    # --- průhlednost: obrys smí přesáhnout tvar o půl linky
    if je.all():
        al = np.ones((h, w), np.float32)
    else:
        D = cv2.distanceTransform((~je).astype(np.uint8), cv2.DIST_L2, 3)
        al = np.where(je, 1., np.clip(1.6 * me * tl * linky - D + .5, 0, 1)).astype(np.float32)
        o = np.where(je[..., None], o, ink)
    return (o.astype(np.float32), al, z) if vrat_z else (o.astype(np.float32), al)


def math_rad(a):
    return a * np.pi / 180


if __name__ == "__main__":
    import time
    t = time.time()
    o, a = kresba(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    print(o.shape, round(time.time() - t, 2), "s")
    p = np.array((.20, .22, .21), np.float32)
    cv2.imwrite(sys.argv[2], (np.clip(o * a[..., None] + p * (1 - a[..., None]), 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8))
