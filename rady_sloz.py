"""
Skládání záběrů: deska + výřezy pohyblivých věcí + hlavy + obrazovky + pohyb 2D kamery + záře → 1920×1080.
  python3 rady_sloz.py nahled jm1,jm2|- [sloupců] výstup.jpg       arch z náhledů            python3 rady_sloz.py video jm1,jm2|- [díl/dílů]       rady_out/seg/<jm>.mp4
"""
import functools
import glob
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np

import rady_obrazy as O

HERE = os.path.dirname(os.path.abspath(__file__))
V_ = os.path.join(HERE, "rady_out") + "/"
VW, VH, FPS = 1920, 1080, 24
cv2.setNumThreads(1)


@functools.lru_cache(90)
def cti(jm, co=cv2.IMREAD_COLOR):
    a = cv2.imread(V_ + jm + ".png", co)
    if a is None:
        raise FileNotFoundError(jm)
    return cv2.cvtColor(a, cv2.COLOR_BGR2RGB) if co == cv2.IMREAD_COLOR else cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)


@functools.lru_cache(60)
def zaklad(d, v, h, p):
    """Poskládaný snímek v rozlišení vykreslení: výřez přepíše desku jen tam, kde se od ní opravdu liší."""
    P = cti(d)
    B = P.astype(np.float32)
    H, W = P.shape[:2]
    for x0, y0, x1, y1, jm in v:
        N, Q = cti(jm), P[y0:y1, x0:x1]
        if N.shape[:2] != Q.shape[:2]:
            raise ValueError(f"{jm}: {N.shape} != {Q.shape}")
        r_ = cv2.GaussianBlur(np.abs(N.astype(np.float32) - Q).max(2), (0, 0), 1.6)
        a = np.clip((r_ - 3.5) / 7, 0, 1)
        a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        a = cv2.GaussianBlur(a, (0, 0), 1.4)
        e = np.ones(a.shape, np.float32)                            # u okraje výřezu plynule do desky (ne u kraje obrazu)
        n = 12
        g = np.linspace(0, 1, n + 1)[1:]
        if x0 > 0:
            e[:, :n] *= g[:e.shape[1]]
        if x1 < W:
            e[:, -n:] *= g[::-1][-e.shape[1]:]                  # výřez může být užší než prolnutí (věc teprve vjíždí do obrazu)
        if y0 > 0:
            e[:n] *= g[:e.shape[0], None]
        if y1 < H:
            e[-n:] *= g[::-1][-e.shape[0]:, None]
        a = (a * e)[..., None]
        B[y0:y1, x0:x1] = Q * (1 - a) + N * a
    for x0, y0, x1, y1, jm in h:
        N = cti(jm).astype(np.float32)
        a = np.zeros(N.shape[:2], np.float32)
        n = 4
        a[n if y0 else 0:a.shape[0] - (n if y1 < H else 0), n if x0 else 0:a.shape[1] - (n if x1 < W else 0)] = 1
        a = cv2.blur(a, (2 * n + 1, 2 * n + 1))[..., None] if min(a.shape) > 3 * n else a[..., None]
        B[y0:y1, x0:x1] = B[y0:y1, x0:x1] * (1 - a) + N * a
    if p:
        F = cti(p, cv2.IMREAD_UNCHANGED).astype(np.float32)
        B = (B, F)
    return B


def matice(k2, W, H):
    """2D kamera: přiblížení, posun (podíl šířky), náklon → matice z vykreslení do 1920×1080."""
    z, x, y, ro = k2
    s = VW / W * z
    a = math.radians(ro)
    c, d = s * math.cos(a), s * math.sin(a)
    return np.array([[c, -d, VW / 2 - c * W / 2 + d * H / 2 - x * VW * z], [d, c, VH / 2 - d * W / 2 - c * H / 2 - y * VW * z]], np.float64)


def v_obraze(k2, h=VH / VW):
    """Kamera nesmí vyjet z vykresleného obrazu, jinak se při otřesu rozmaže okraj: posun se přirazí, při náklonu se i přiblíží."""
    z, x, y, ro = k2
    a = math.radians(ro)
    c, s = math.cos(a), math.sin(a)
    C, D = abs(c), abs(s)
    z = max(z, C + D / h)
    mx, my = .5 - (C + h * D) / (2 * z), h / 2 - (D + h * C) / (2 * z)
    u, v = min(max(x * c + y * s, -mx), mx), min(max(y * c - x * s, -my), my)
    return z, u * c - v * s, u * s + v * c, ro


ntice = lambda v: tuple(map(ntice, v)) if isinstance(v, list) else {n: ntice(x) for n, x in v.items()} if isinstance(v, dict) else v      # JSON zná jen seznamy
_y, _x = np.mgrid[0:VH, 0:VW].astype(np.float32)
VIN = (1 - .20 * (((_x / VW - .5) * 1.9) ** 2 + ((_y / VH - .5) * 1.75) ** 2) ** 1.25)[..., None]


def klic_podil(B, kde):
    """Podíl klíčovací zelené. Souvislé plochy přirozeně zelených věcí před obrazovkou (tričko, závěs, oči) se neklíčují."""
    g = np.clip((B[..., 1] - np.maximum(B[..., 0], B[..., 2])) / 255 * 1.07, 0, 1).astype(np.float32)
    k5, k3 = np.ones((5, 5), np.uint8), np.ones((3, 3), np.uint8)
    plocha = cv2.dilate(g, k5) - cv2.erode(g, k5) < .10             # hrana obrazovky je strmá, látka plochá
    plocha |= (cv2.dilate(g, k3) - cv2.erode(g, k3) < .07) & (cv2.distanceTransform((g < .9).astype(np.uint8), cv2.DIST_L2, 3) > 18)      # malé plošky (oči) daleko od obrazovky
    plocha = (plocha & (g > .04) & (g < .45) & (kde > 0)).astype(np.uint8)
    plocha = cv2.morphologyEx(plocha, cv2.MORPH_OPEN, k3)
    g[(cv2.dilate(plocha, np.ones((9, 9), np.uint8)) > 0) & (g < .45)] = 0
    return g * (kde > 0)


def dokonci(B, R, W, H, svit):
    """Obrazovky, 2D kamera, záře, vinětace a popisky."""
    pr = None
    if isinstance(B, tuple):
        B, pr = B
    k2 = v_obraze(R["k2"])
    M = matice(k2, W, H)
    maska = None
    if R["obr"]:
        kde = np.zeros((H, W), np.uint8)                            # klíčuje se jen uvnitř obrazovek, zelené listí zůstane
        for i, (_, _, _, rohy) in enumerate(R["obr"], 1):           # odzadu dopředu: bližší obrazovka překryje vzdálenější
            q = np.clip(np.array(rohy, np.float64)[:, :2], -4 * W, 4 * W).round().astype(np.int32)
            cv2.fillPoly(kde, [q], i), cv2.polylines(kde, [q], True, i, max(3, W // 240))
        g = klic_podil(B, kde)
        cislo = cv2.warpAffine(kde, M, (VW, VH), flags=cv2.INTER_NEAREST)
        maska = cv2.warpAffine(g, M, (VW, VH), flags=cv2.INTER_LINEAR)
        B = B - g[..., None] * np.array([0, 255, 0], np.float32)
    I = cv2.warpAffine(B, M, (VW, VH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for i, (jm, fn, par, rohy) in enumerate(R["obr"], 1):
        ob = np.asarray(getattr(O, fn)(**ntice(par)))[..., :3]
        h, w_ = ob.shape[:2]
        q = np.c_[np.array(rohy), np.ones(4)] @ M.T
        L = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h], [0, h]]), np.float32(q))
        zm = max(np.linalg.norm(q[1] - q[0]) / w_, 1e-3)
        if zm < .6:                                                 # zmenšování bez zubů
            n = (max(2, int(w_ * zm * 1.3)), max(2, int(h * zm * 1.3)))
            ob = cv2.resize(ob, n, interpolation=cv2.INTER_AREA)
            L = cv2.getPerspectiveTransform(np.float32([[0, 0], [n[0], 0], [n[0], n[1]], [0, n[1]]]), np.float32(q))
        x0, y0 = np.floor(np.maximum(q.min(0) - 3, 0)).astype(int)
        x1, y1 = np.ceil(np.minimum(q.max(0) + 3, (VW, VH))).astype(int)
        if x1 <= x0 or y1 <= y0:
            continue
        S_ = cv2.warpPerspective(ob, np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]]) @ L, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        I[y0:y1, x0:x1] += S_ * (maska[y0:y1, x0:x1] * (cislo[y0:y1, x0:x1] == i))[..., None]
    if pr is not None:                                              # přední vrstva se hýbe o trochu víc než scéna
        z, x, y, ro = k2
        F = cv2.warpAffine(pr, matice(v_obraze((1 + (z - 1) * 1.7, x * 1.7, y * 1.7, ro)), W, H), (VW, VH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a = F[..., 3:] / 255
        I = I * (1 - a) + F[..., :3] * a
    I = np.clip(I, 0, 255)
    if svit:
        m = cv2.resize(I, (480, 270), interpolation=cv2.INTER_AREA) / 255
        hot = m * np.clip((m.max(2, keepdims=True) - .80) / .2, 0, 1) ** 1.5
        g = cv2.GaussianBlur(hot, (0, 0), 5) * .8 + cv2.GaussianBlur(hot, (0, 0), 17) * .9
        g = cv2.resize(g, (VW, VH), interpolation=cv2.INTER_LINEAR) * svit
        I = 255 - (255 - I) * (1 - np.clip(g, 0, 1))
    m = I @ np.array([.2126, .7152, .0722], np.float32)
    I = m[..., None] + (I - m[..., None]) * 1.07                    # o chlup sytější a kontrastnější
    I = np.clip(I + (I - 118) * .045, 0, 255) * VIN
    out = np.ascontiguousarray(np.clip(I, 0, 255))
    for fn, bod, par in R["nad"]:
        if bod is not None:
            bod = tuple(M @ np.array([bod[0], bod[1], 1.]))
        getattr(O, fn)(out, bod, **ntice(par))
    return np.clip(out, 0, 255).astype(np.uint8)


def snimek(P, R):
    kl = lambda L: tuple(tuple(x) for x in L)
    return dokonci(zaklad(R["d"], kl(R["v"]), kl(R["h"]), R.get("p")), R, P["W"], P["H"], P["svit"])


def nahled(jm, sl, vystup, sir=640):
    F = sorted(glob.glob(V_ + "nahled/*.json"), key=lambda f: (len(f), f))
    if jm != "-":
        poradi = jm.split(",")
        F = [f for j in poradi for f in F if os.path.basename(f).rsplit("_", 1)[0] == j]
    L = []
    for f in F:
        R = json.load(open(f))
        B = cv2.cvtColor(cv2.imread(f[:-4] + "png"), cv2.COLOR_BGR2RGB).astype(np.float32)
        I = cv2.resize(dokonci(B, R, B.shape[1], B.shape[0], R["svit"]), (sir, sir * 9 // 16), interpolation=cv2.INTER_AREA)
        cv2.putText(I, f"{os.path.basename(f)[:-5]} {R['t']:.1f}", (6, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 0, 0), 3), cv2.putText(I, f"{os.path.basename(f)[:-5]} {R['t']:.1f}", (6, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (255, 255, 255), 1)
        L.append(I)
    n = -(-len(L) // sl)
    A = np.zeros((n * (sir * 9 // 16 + 4), sl * (sir + 4), 3), np.uint8)
    for i, I in enumerate(L):
        y, x = i // sl * (sir * 9 // 16 + 4), i % sl * (sir + 4)
        A[y:y + I.shape[0], x:x + I.shape[1]] = I
    cv2.imwrite(vystup, cv2.cvtColor(A, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])


def video(jm):
    P = json.load(open(f"{V_}{jm}/plan.json"))
    os.makedirs(V_ + "seg", exist_ok=True)
    c = f"{V_}seg/{jm}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "1", c + ".tmp.mp4"], stdin=subprocess.PIPE)
    for R in P["snimky"]:
        p.stdin.write(snimek(P, R).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(jm)
    os.replace(c + ".tmp.mp4", c)
    print("SLOŽENO", jm, len(P["snimky"]), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "nahled":
        nahled(sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 640)
    else:
        P_ = sorted((json.load(open(f)) for f in glob.glob(V_ + "*/plan.json")), key=lambda p: p["od"])
        jen = None if sys.argv[2] == "-" else sys.argv[2].split(",")
        d, dd = map(int, (sys.argv[3] if len(sys.argv) > 3 else "0/1").split("/"))
        for q in [p for p in P_ if not jen or p["jm"] in jen][d::dd]:
            video(q["jm"])
