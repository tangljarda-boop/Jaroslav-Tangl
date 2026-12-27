"""
Kreslič: hlídá složku s vrstvami z Blenderu, každou hotovou kresbu obtáhne (kresba.py), domaluje oblohu, sníh, kouř a paprsky, uloží JPG a vrstvy smaže.
python svycarsko_kresli.py složka [--konec]     (--konec = zpracuje, co je hotové, a skončí)
"""
import glob
import json
import os
import sys
import time

import cv2
import numpy as np

from kresba import hl, kresba, sum_
from svycarsko_rezie import ZAB

INK = np.array((.085, .066, .058), np.float32)
AZ, EL0, EL1 = 3600, -14., 86.                                 # obloha: 10 bodů na stupeň vodorovně i svisle
# nebe: barvy od obzoru vzhůru (výška ve stupních, barva), barvy mraků (světlo, stín), měsíc (azimut, výška, poloměr), hvězdy
NEBE = {
    "soumrak": (((-14, (.42, .37, .28)), (4, (.47, .41, .30)), (16, (.33, .34, .30)), (34, (.19, .235, .235)), (86, (.10, .135, .145))), ((.44, .42, .35), (.17, .20, .205)), None, 0),
    "zapad": (((-14, (.60, .40, .24)), (3, (.63, .43, .25)), (13, (.47, .36, .25)), (30, (.27, .27, .24)), (86, (.13, .16, .165))), ((.62, .47, .31), (.24, .225, .20)), None, 0),
    "noc": (((-14, (.15, .195, .205)), (6, (.155, .20, .21)), (30, (.095, .135, .15)), (86, (.05, .078, .092))), ((.25, .295, .295), (.085, .115, .13)), (24, 33, 2.6), 1),
    "modro": (((-14, (.27, .33, .35)), (10, (.24, .30, .325)), (86, (.13, .18, .20))), ((.36, .41, .41), (.17, .22, .235)), None, 0),
    "rano": (((-14, (.55, .60, .585)), (10, (.49, .55, .545)), (86, (.28, .345, .36))), ((.66, .69, .66), (.36, .42, .425)), None, 0),
    "den": (((-14, (.72, .73, .69)), (12, (.66, .69, .665)), (40, (.50, .56, .56)), (86, (.38, .45, .47))), ((.80, .80, .755), (.47, .515, .515)), None, 0),
}
_N = {}


def nebe(typ):
    """Panorama oblohy: přechod, vrstvené mraky s tušovou konturou a vodorovné šrafy jako v rytině."""
    if typ in _N:
        return _N[typ]
    br, (sv, st), mesic, hvezdy = NEBE[typ]
    h, w = int((EL1 - EL0) * 10), AZ
    el = np.linspace(EL1, EL0, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    o = np.dstack([np.interp(el, [q[0] for q in br], [q[1][i] for q in br]) for i in range(3)]).astype(np.float32)
    o *= (1 + .16 * (sum_(h, w, 420, 201, 3) - .5))[..., None]
    if hvezdy:
        rn = np.random.default_rng(8)
        for i in range(420):
            x, y, r_ = rn.integers(0, w), int(rn.uniform(0, h * .80)), rn.uniform(.7, 2.0)
            cv2.circle(o, (int(x), y), 1 if r_ < 1.5 else 2, (float(.55 + .3 * rn.random()),) * 2 + (.62,), -1, cv2.LINE_AA)
    if mesic:
        a, e, r_ = mesic
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        d = np.hypot(X - (180 + a) * 10, Y - (EL1 - e) * 10) / 10
        o += (np.exp(-(d / 13) ** 2) * .16 + np.exp(-(d / 5.5) ** 2) * .16)[..., None] * np.array((.86, .95, .92), np.float32)
        kr = np.clip((r_ - d) * 10 + .5, 0, 1)[..., None]
        o = o * (1 - kr) + kr * np.array((.86, .87, .78), np.float32) * (.86 + .22 * sum_(h, w, 16, 207, 2))[..., None]
        o = o * (1 - np.clip(1.6 - np.abs(d - r_) * 10, 0, 1)[..., None] * .8) + INK * np.clip(1.6 - np.abs(d - r_) * 10, 0, 1)[..., None] * .8
    # mraky: šum protažený do šířky, spojitý přes okraj panoramatu
    rn = np.random.default_rng(31)
    n = 0
    for i, (kx, ky) in enumerate(((9, 7), (20, 15), (44, 30), (96, 60))):
        q = rn.random((ky, kx)).astype(np.float32)
        q = np.concatenate([q, q[:, :3]], 1)
        n = n + cv2.resize(q, (w + int(3 * w / kx), h), interpolation=cv2.INTER_CUBIC)[:, :w] * .56 ** i
    n = (n - n.mean()) / n.std()
    pas = np.exp(-((el - 20) / 26) ** 2)
    for th, sila in ((.35, .50), (.95, .62)):                  # dvě patra mraků
        m = n * (.55 + .6 * pas) - th
        _, st_, ko, _ = (lambda q: (q[0], q[1], q[2], q[3]))(cv2.connectedComponentsWithStats((m > 0).astype(np.uint8), connectivity=8))
        male = cv2.dilate(np.isin(st_, np.flatnonzero(ko[:, cv2.CC_STAT_AREA] < 60000)).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
        m = np.where(male, np.minimum(m, -.25), m)             # drobné osamělé obláčky pryč
        gy, gx = np.gradient(cv2.GaussianBlur(m, (0, 0), 2.0))
        g = np.hypot(gx, gy) + 1e-5
        d = m / g                                              # vzdálenost od kontury v bodech
        me = np.clip(d / 2 + .5, 0, 1) * sila
        ho = hl(-gy / g, -.4, .8)[..., None]                   # světlejší horní hrana, tmavší břicho
        c = np.array(st, np.float32) * (1 - ho) + np.array(sv, np.float32) * ho
        c = c * np.exp(-np.clip(d, 0, 300) / 420)[..., None] + np.array(st, np.float32) * (1 - np.exp(-np.clip(d, 0, 300) / 420))[..., None]
        o = o * (1 - me[..., None]) + c * me[..., None]
        tl = .5 + 1.4 * sum_(h, w, 70, 211 + int(th * 10))
        li = np.clip(1.25 * tl - np.abs(d) + .5, 0, 1) * hl(sum_(h, w, 150, 215 + int(th * 10)), .22, .55) * .78
        _, st_, ko, _ = cv2.connectedComponentsWithStats((li > .12).astype(np.uint8), connectivity=8)
        li[np.isin(st_, np.flatnonzero(np.maximum(ko[:, cv2.CC_STAT_WIDTH], ko[:, cv2.CC_STAT_HEIGHT]) < 70))] = 0        # osamělé kaňky pryč
        o = o * (1 - li[..., None]) + INK * li[..., None]
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    u = (Y + (sum_(h, w, 240, 221) - .5) * 60 + (sum_(h, w, 46, 222) - .5) * 5) / 11.
    s = np.abs(u % 1 - .5) * 2
    lum = o.mean(2)
    kde = np.clip((float(np.percentile(lum, 62)) - lum) * 5.5, 0, 1) * (.35 + .9 * sum_(h, w, 90, 223))
    sr = np.clip((kde * .34 - s) * 11 * .5 + .5, 0, 1) * (kde > .05) * .55
    o = o * (1 - sr[..., None]) + INK * sr[..., None]
    _N[typ] = np.clip(o, 0, 1).astype(np.float32)
    return _N[typ]


def paprsek(K, w, h):
    f = h / 2 / np.tan(K["fov"] / 2)
    return f, np.array(K["kam"], np.float32), np.array(K["poz"], np.float32)


def promitni(P, K, w, h):
    """Body světa → (x, y, hloubka) v obraze."""
    f, M, c = paprsek(K, w, h)
    q = (np.asarray(P, np.float32) - c) @ M
    z = np.maximum(-q[:, 2], 1e-4)
    return w / 2 + f * q[:, 0] / z, h / 2 - f * q[:, 1] / z, np.where(q[:, 2] < 0, z, -1)


def pozadi(typ, K, w, h, t, otoc=(0, 0)):
    f, M, _ = paprsek(K, w, h)
    X, Y = np.meshgrid((np.arange(0, w, 4, dtype=np.float32) + 1.5 - w / 2) / f, -(np.arange(0, h, 4, dtype=np.float32) + 1.5 - h / 2) / f)
    D = np.dstack([X, Y, -np.ones_like(X)]) @ M.T
    az, el = np.degrees(np.arctan2(D[..., 0], D[..., 1])), np.degrees(np.arctan2(D[..., 2], np.hypot(D[..., 0], D[..., 1])))
    N = nebe(typ)
    mx, my = cv2.resize(((az + 180 + otoc[0] + .5 * t) * 10).astype(np.float32), (w, h)), cv2.resize(((EL1 - el - otoc[1]) * 10).astype(np.float32), (w, h))
    return cv2.remap(N, mx % AZ, np.clip(my, 0, N.shape[0] - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def snezi(o, z, K, t, hust, w, h, vitr=(.55, -.12), seed=3):
    """Vločky v prostoru: padají, vítr je unáší, schovávají se za věci; bílé kvašové tečky."""
    rn = np.random.default_rng(seed)
    n = int(2600 * hust)
    B = np.array((15., 15., 9.), np.float32)
    P0, v, fa = rn.random((n, 3)) * B, rn.uniform(.75, 1.35, n), rn.uniform(0, 6.28, n)
    P = P0 + np.stack([vitr[0] * v * t + .10 * np.sin(t * 1.9 + fa), vitr[1] * v * t + .10 * np.cos(t * 1.6 + fa), -1.05 * v * t], 1)
    M = np.array(K["kam"], np.float32)
    stred = np.array(K["poz"], np.float32) - M[:, 2] * 7.0     # krabice sněhu před kamerou
    P = (P - stred + B / 2) % B + stred - B / 2
    x, y, d = promitni(P, K, w, h)
    f = h / 2 / np.tan(K["fov"] / 2)
    r_ = rn.uniform(.007, .0165, n) * f / np.maximum(d, .1)
    V_ = np.zeros((h, w), np.float32)
    for i in np.flatnonzero((d > .9) & (x > -20) & (x < w + 20) & (y > -20) & (y < h + 20)):
        xi, yi = int(np.clip(x[i], 0, w - 1)), int(np.clip(y[i], 0, h - 1))
        if z[yi, xi] < d[i] - .1:
            continue
        rr = float(np.clip(r_[i], .9, 9.0))
        cv2.circle(V_, (int(x[i] * 8), int(y[i] * 8)), int(rr * 8), float(np.clip(1.25 - rr * .09, .42, .92)), -1, cv2.LINE_AA, 3)
    V_ = cv2.GaussianBlur(V_, (0, 0), .8)[..., None]
    lum = np.clip(.52 + 1.1 * cv2.GaussianBlur(o.mean(2), (0, 0), 40), .5, .95)[..., None]
    return o * (1 - V_) + V_ * np.array((.95, .96, .90), np.float32) * lum


def dym(o, z, K, para, w, h):
    """Pára a kouř: obláčky slité do jednoho tvaru se dvěma tóny a tenkou konturou. para = [(x, y, z, poloměr, hustota), …]"""
    if not para:
        return o
    mekka = [q[:5] for q in para if len(q) > 5]                # dech: bez kontury, jen závoj
    if mekka:
        o = dym(o, z, K, [q for q in para if len(q) == 5], w, h)
    P = np.array(mekka or para, np.float32)
    x, y, d = promitni(P[:, :3], K, w, h)
    f = h / 2 / np.tan(K["fov"] / 2)
    H_ = np.zeros((h // 2, w // 2), np.float32)
    X, Y = np.meshgrid(np.arange(w // 2, dtype=np.float32) * 2, np.arange(h // 2, dtype=np.float32) * 2)
    for i in range(len(P)):
        if d[i] <= .05:
            continue
        r_ = P[i, 3] * f / d[i]
        a, b, c, e = max(0, int((y[i] - 2.2 * r_) / 2)), max(0, int((y[i] + 2.2 * r_) / 2)), max(0, int((x[i] - 2.2 * r_) / 2)), max(0, int((x[i] + 2.2 * r_) / 2))
        if b > a and e > c:
            vid = (cv2.resize(z[::2, ::2], (w // 2, h // 2), interpolation=cv2.INTER_NEAREST)[a:b, c:e] > d[i] - .25)
            H_[a:b, c:e] += P[i, 4] * np.exp(-((X[a:b, c:e] - x[i]) ** 2 + (Y[a:b, c:e] - y[i]) ** 2) / r_ ** 2)[: vid.shape[0], : vid.shape[1]] * vid
    H_ = cv2.resize(H_, (w, h)) * (.62 + .76 * sum_(h, w, 38, 231, 2))
    lum = np.clip(.35 + 1.25 * cv2.GaussianBlur(o.mean(2), (0, 0), 30), .34, .9)[..., None]
    if mekka:
        a = (hl(H_, .03, .95) * .50)[..., None]
        return o * (1 - a) + np.array((.88, .90, .86), np.float32) * lum * a
    a1, a2 = hl(H_, .10, .34)[..., None] * .46, hl(H_, .42, .60)[..., None] * .34
    b = np.array((.88, .90, .86), np.float32) * lum
    o = o * (1 - a1) + b * .82 * a1
    o = o * (1 - a2) + b * a2
    li = (np.clip(1.4 - np.abs(H_ - .20) * 30, 0, 1) * hl(sum_(h, w, 60, 233), .35, .6) * .42)[..., None]
    return o * (1 - li) + INK * li


def paprsky(o, K, L, w, h):
    """Pruhy světla ve vzduchu: L = [(4 body světa, síla, barva)]"""
    for P, s, c in L:
        x, y, d = promitni(np.array(P, np.float32), K, w, h)
        if (d <= 0).any():
            continue
        m = np.zeros((h // 2, w // 2), np.float32)
        cv2.fillPoly(m, [np.stack([x * 4, y * 4], 1).astype(np.int32)], 1., cv2.LINE_AA, 3)
        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 7), (w, h)) * (.7 + .6 * sum_(h, w, 120, 241, 2))
        o = 1 - (1 - np.clip(o, 0, 1)) * (1 - np.clip(m[..., None] * s * np.array(c, np.float32), 0, .9))
    return o


def obraz(cesta, zab=None, varianta=None, vrat_z=False):
    K = json.load(open(cesta + "_k.json"))
    st = dict(ZAB[zab or K["zab"]][2])
    st.update(K.get("styl", {}))
    typ, sn, vi = st.pop("nebe", None), st.pop("snih", 0), st.pop("vitr", (.55, -.12))
    st.pop("presah", None)                                     # jen pro spouštění: díl má navíc půl vteřiny na prolnutí
    ot = st.pop("otoc", (0, 0))                                # pootočení oblohy (azimut, výška): kde visí měsíc
    o, al, z = kresba(cesta, (K.get("i", 0) // 2) % 3 if varianta is None else varianta, vrat_z=True, **st)
    h, w = al.shape
    if typ and (al < 1).any():
        o = o * al[..., None] + pozadi(typ, K, w, h, K["t"], ot) * (1 - al[..., None])
    if K.get("paprsky"):
        o = paprsky(o, K, K["paprsky"], w, h)
    o = dym(o, z, K, K.get("para"), w, h)
    if sn:
        o = snezi(o, z, K, K["t"] + 20, sn, w, h, vi)
    if vrat_z:
        return np.clip(o, 0, 1), K, z
    return np.clip(o, 0, 1), K


def uloz_z(z, c):
    """Hloubka pro mezisnímky: poloviční velikost, 16 bitů, uložená jako 1/z (nula = obloha)."""
    cv2.imwrite(c + "_z.png", np.where(z[::2, ::2] > 1e5, 0, np.clip(6553.5 / np.maximum(z[::2, ::2], .1), 1, 65535)).astype(np.uint16))


def uloz(o, cil, q=95):
    cv2.imwrite(cil, (o[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])


if __name__ == "__main__":
    slozka, konec = sys.argv[1], "--konec" in sys.argv
    cv2.setNumThreads(1)
    if "hloubky" in sys.argv:                                  # dopočítané hloubky (…_h.exr) → …_z.png
        import OpenEXR
        for q in glob.glob(slozka + "/*/*_h.exr"):
            z = next(c.pixels for p in OpenEXR.File(q).parts for n, c in p.channels.items() if n.endswith("Depth.Z"))
            uloz_z(np.repeat(np.repeat(z, 2, 0), 2, 1), q[:-6])
            os.remove(q)
        sys.exit()
    while True:
        L = sorted(glob.glob(slozka + "/*/*_k.json"))
        kus = [q for q in L if not os.path.exists(q[:-7] + ".jpg")]
        for q in kus:
            c = q[:-7]
            zam = c + ".zamek"
            try:
                os.close(os.open(zam, os.O_CREAT | os.O_EXCL))
            except (FileExistsError, FileNotFoundError):       # dělá ji jiná kopie, nebo složka mezitím zmizela
                continue
            if os.path.exists(c + ".jpg"):                     # mezitím ji dokončila jiná kopie
                os.remove(zam)
                continue
            o, _, z = obraz(c, vrat_z=True)
            uloz_z(z, c), uloz(o, c + ".cast.jpg")
            os.replace(c + ".cast.jpg", c + ".jpg")
            for k_ in ("_c.exr", "_s.exr", ".zamek"):
                os.remove(c + k_)
        if konec and not [q for q in glob.glob(slozka + "/*/*_k.json") if not os.path.exists(q[:-7] + ".jpg")]:
            break
        if not kus:
            time.sleep(.5)
