"""
Složí film „What if you were born in Switzerland, in 1930?“: kresby 12/s → obraz 24/s (mezi dvěma kresbami se posune jen kamera),
nápisy tuší, anglické titulky, zatmavené kraje, prolnutí dívka → žena.

python svycarsko_sloz.py SLOŽKA_KRESEB kontrola                 má každý záběr všechny kresby?
python svycarsko_sloz.py SLOŽKA_KRESEB nahled t1,t2,… out.png   vybrané snímky vedle sebe
python svycarsko_sloz.py SLOŽKA_KRESEB film out.mp4 [zvuk.wav]
"""
import json
import math
import os
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from svycarsko_rezie import KRESEB, ZAB

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 24, 60
VETY = json.load(open(HERE + "/svycarsko_hlas/slova.json"))
SLOVO = {(v["klic"], i): s for v in VETY for i, s in enumerate(v["slova"])}
PRESAH = {"18": .42}                                           # prolnutí do dalšího záběru
KREM, ZLATA, TUS, CERVENA = (240, 229, 204), (246, 184, 78), (20, 15, 13), (206, 66, 48)
TITULEK_Y = {"03": 1500, "09": 1530, "11": 1530, "12": 1530, "15": 1510, "19": 1530, "22": 400}      # jinde 1400: titulek nesmí zakrýt tvář ani hlavní věc


def pismo(jm, v):
    return ImageFont.truetype(f"{HERE}/svycarsko_pisma/{jm}.ttf", v)


def hl(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------------------- obraz: kresba + pohyb kamery
@lru_cache(12)
def kresba(slozka, zab, i):
    c = f"{slozka}/{zab}/{i:04d}"
    o = cv2.imread(c + ".jpg")
    assert o is not None, "chybí kresba " + c
    return o[..., ::-1].astype(np.float32) / 255, json.load(open(c + "_k.json"))


SLEDUJE = {"11", "14"}                                       # kamera jede s postavami: mezisnímek by je rozechvěl, kresba se drží dva snímky


@lru_cache(8)
def hloubka(slozka, zab, i):
    """Hloubka kresby v poloviční velikosti (obloha = velmi daleko)."""
    q = cv2.imread(f"{slozka}/{zab}/{i:04d}_z.png", cv2.IMREAD_UNCHANGED)
    # obrys postavy leží zčásti už na pozadí → popředí se o kousek rozšíří, ať se linka hýbe s ním
    return cv2.erode(np.where(q == 0, 1e6, 6553.5 / np.maximum(q, 1)).astype(np.float32), np.ones((5, 5), np.uint8))


def do_sveta(k, x, y, z, w, h):
    f, R = h / 2 / math.tan(k["fov"] / 2), np.array(k["kam"], np.float32)
    return np.array(k["poz"], np.float32) + (((x - w / 2) / f)[..., None] * R[:, 0] - ((y - h / 2) / f)[..., None] * R[:, 1] - R[:, 2]) * z[..., None]


def do_obrazu(k, P, w, h):
    f, q = h / 2 / math.tan(k["fov"] / 2), (P - np.array(k["poz"], np.float32)) @ np.array(k["kam"], np.float32)
    d = np.maximum(-q[..., 2], 1e-3)
    return w / 2 + f * q[..., 0] / d, h / 2 - f * q[..., 1] / d, d


def presad(o, k, z, cil, w, h):
    """Kresba k překreslená pro kameru cil podle hloubky → (obraz, 1 tam, kde kresba dané místo opravdu vidí, hloubka z pohledu cil)."""
    hh, ww = z.shape
    Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32)
    x, y, d = do_obrazu(cil, do_sveta(k, X * 2 + .5, Y * 2 + .5, z, w, h), w, h)
    ix, iy = np.floor(x / 2).astype(np.int32), np.floor(y / 2).astype(np.int32)
    ok = (ix >= 0) & (ix < ww) & (iy >= 0) & (iy < hh)
    inv, kam = 1 / d[ok], (iy * ww + ix)[ok]
    j = np.argsort(inv)                                        # nejbližší se zapíše naposled
    B = np.full(hh * ww, -1., np.float32)
    B[kam[j]] = inv[j]
    B = B.reshape(hh, ww)
    B = np.where(B < 0, cv2.dilate(B, np.ones((3, 3), np.uint8)), B)       # škvíry mezi body
    D = cv2.resize(np.where(B < 0, 1e6, 1 / np.maximum(B, 1e-6)).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    mx, my, d = do_obrazu(k, do_sveta(cil, X + .5, Y + .5, D, w, h), w, h)
    mx, my = (mx - .5).astype(np.float32), (my - .5).astype(np.float32)
    vid = cv2.remap(z, mx / 2, my / 2, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    ok = (np.abs(vid - d) < .06 * d + .02) & (cv2.resize((B < 0).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) == 0)
    return cv2.remap(o, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), ok, D


def zalij(o, D, je):
    """Místa, která nevidí žádná kresba: barva a hloubka nejbližšího souseda v řádku, a to toho, který je dál (pozadí)."""
    h, w = je.shape
    X = np.arange(w)[None].repeat(h, 0)
    L = np.maximum.accumulate(np.where(je, X, -1), 1)
    P = np.minimum.accumulate(np.where(je, X, w)[:, ::-1], 1)[:, ::-1]
    r = np.arange(h)[:, None]
    dl, dp = np.where(L < 0, -1, D[r, np.maximum(L, 0)]), np.where(P >= w, -1, D[r, np.minimum(P, w - 1)])
    q = np.clip(np.where(dl >= dp, L, P), 0, w - 1)
    return np.where(je[..., None], o, o[r, q]), np.where(je, D, D[r, q])


def mezikresba(slozka, zab, i, cil):
    """Obraz mezi kresbami i a i+1 → (obraz, hloubka): postavy z kresby i, kamera o půl kroku dál; co kresba i nevidí, doplní kresba i+1."""
    o, k = kresba(slozka, zab, i)
    h, w = o.shape[:2]
    a, va, D = presad(o, k, hloubka(slozka, zab, i), cil, w, h)
    if va.all():
        return a, D
    if os.path.exists(f"{slozka}/{zab}/{i + 1:04d}_z.png"):
        o2, k2 = kresba(slozka, zab, i + 1)
        b, vb, D2 = presad(o2, k2, hloubka(slozka, zab, i + 1), cil, w, h)
        a, D = np.where(va[..., None], a, b), np.where(va, D, D2)
        va2 = va | vb
    else:
        va2 = va
    a, D = zalij(a, D, va2)
    m = cv2.GaussianBlur((~va).astype(np.float32), (0, 0), 1.2)[..., None]                   # švy mezi oběma kresbami se zjemní
    return a * (1 - m) + cv2.GaussianBlur(a, (0, 0), .8) * m, D


def rozmaz(o, D, k0, k1):
    """Pohybová neostrost rychlé kamery: rozmaže každé místo podle toho, o kolik se do dalšího snímku posune (závěrka 180°)."""
    h, w = o.shape[:2]
    D = D if D.shape == (h // 2, w // 2) else D[::2, ::2]
    Y, X = np.mgrid[0:h // 2, 0:w // 2].astype(np.float32)

    def posun(D):
        x, y, _ = do_obrazu(k1, do_sveta(k0, X * 2 + .5, Y * 2 + .5, D, w, h), w, h)
        return (x - X * 2 - .5).astype(np.float32), (y - Y * 2 - .5).astype(np.float32)

    dx, dy = posun(D)
    v = float(np.percentile(np.hypot(dx, dy), 90))
    if v < 14:
        return o
    n = int(v / 4) | 1                                         # rozmaz popředí přesáhne i přes jeho obrys
    dx, dy = posun(cv2.erode(D.astype(np.float32), np.ones((1, n) if np.abs(dx).mean() > np.abs(dy).mean() else (n, 1), np.uint8)))
    dx, dy = (cv2.GaussianBlur(cv2.resize(q, (w, h)), (0, 0), 6) for q in (dx, dy))
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    N = min(25, max(5, int(v / 8) | 1))
    return sum(cv2.remap(o, X + dx * u, Y + dy * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for u in np.linspace(-.25, .25, N, dtype=np.float32)) / N


def zaber(slozka, zab, t):
    """Obraz jednoho záběru v čase t (rgb 0–1, 1080×1920)."""
    od, do, _ = ZAB[zab]
    x = (t - od) * KRESEB
    i = max(0, int(x + 1e-6))
    o, k = kresba(slozka, zab, i)
    if zab not in SLEDUJE:
        if x - i >= .5 - 1e-6:
            o, D = mezikresba(slozka, zab, i, k["dal"])
            if os.path.exists(f"{slozka}/{zab}/{i + 1:04d}_k.json"):
                o = rozmaz(o, D, k["dal"], kresba(slozka, zab, i + 1)[1])
        else:
            o = rozmaz(o, hloubka(slozka, zab, i), k, k["dal"])
    h, w = o.shape[:2]
    return o[(h - H) // 2:(h + H) // 2, (w - W) // 2:(w + W) // 2].copy()


@lru_cache(1)
def kraje():
    """Zatmavené kraje s nepravidelnou hranou jako u staré ilustrace."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    rn = np.random.default_rng(3)
    s = sum(cv2.resize(rn.random((int(H / m) + 3, int(W / m) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for m, a in ((240, .6), (70, .3), (18, .1)))
    d = np.minimum(np.minimum(x, W - 1 - x) / W, np.minimum(y, H - 1 - y) / W) + (s - .5) * .055
    r = np.hypot((x / W - .5) * 1.15, (y / H - .5) * .95) * 2
    return ((1 - .50 * (1 - hl(d, .0, .045))) * (1 - .22 * hl(r, .66, 1.30)))[..., None]


# ---------------------------------------------------------------------------- nápisy tuší
def T(k, i, konec=False):
    return SLOVO[k, i][1 if konec else 0]


# (od, do, [(text, velikost, písmo, střed y, kdy se začne psát, barva)])
NAPISY = [
    (T("a1", 6) - .10, 3.24, [("SWITZERLAND", 124, "fell_sc", 236, T("a1", 6) - .10, KREM), ("1930", 236, "fell_sc", 402, T("a1", 8) - .08, KREM)]),
    (T("c2", 6) - .10, 17.10, [("LOWEST BID", 142, "fell_sc", 236, T("c2", 6) - .10, KREM), ("WINS", 180, "fell_sc", 386, T("c2", 7) + .02, ZLATA)]),
    (T("d1", 3) - .06, 21.10, [("VERDINGKIND", 126, "fell_sc", 222, T("d1", 3) - .06, KREM), ("= contract child", 86, "fell_it", 338, T("d1", 5) - .12, ZLATA)]),
    (T("f1", 5) - .08, 29.75, [("UNPAID", 184, "fell_sc", 262, T("f1", 5) - .08, KREM)]),
    (T("g1", 2) + .10, 34.25, [("LÖTSCHENTAL", 122, "fell_sc", 236, T("g1", 2) + .10, KREM), ("a valley in the Alps", 74, "fell_it", 342, T("g1", 4) - .05, ZLATA)]),
    (T("g1b", 5) - .06, 40.12, [("real animal teeth", 88, "fell_it", 1350, T("g1b", 5) - .06, KREM)]),
    (T("h1", 3) - .06, 47.70, [("35,000", 236, "fell_sc", 250, T("h1", 3) - .06, KREM), ("children, around 1930", 78, "fell_it", 392, T("h1", 4) - .05, ZLATA)]),
    (51.53, 53.55, [("2013", 250, "fell_sc", 262, 51.53, KREM)]),
    (T("j2", 2) - .04, 56.55, [("11 APRIL 2013", 118, "fell_sc", 470, T("j2", 2) - .04, KREM)]),
]


@lru_cache(64)
def tus(text, vel, jm, barva, varianta):
    """Slovo jako otisk tuší: barva a krytí, okraj se mezi variantami lehce chvěje."""
    p = pismo(jm, vel)
    a, b, c, d = p.getbbox(text)
    o = 46
    w, h = c - a + 2 * o, d - b + 2 * o
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).text((o - a, o - b), text, 255, p)
    m = np.asarray(m, np.float32) / 255
    rn = np.random.default_rng(varianta * 17 + vel)
    sm = lambda q, sd: cv2.resize(np.random.default_rng(sd + varianta * 31).random((int(h / q) + 3, int(w / q) + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - .5
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    m = cv2.remap(m, gx + 5.5 * sm(26, 1) + 2.4 * sm(8, 2), gy + 5.5 * sm(26, 3) + 2.4 * sm(8, 4), cv2.INTER_LINEAR)
    flek = np.clip(1.06 - .34 * np.clip(sm(9, 5) + .6 * sm(40, 6) + .1, 0, 1), 0, 1)          # tuš místy prosvítá
    ob = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), 1.6)
    stin = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), (0, 0), 14)
    al = np.clip(np.maximum(ob * .92, stin * .62), 0, 1)
    rgb = np.array(TUS, np.float32) / 255 * (1 - (m * flek)[..., None]) + np.array(barva, np.float32) / 255 * (m * flek)[..., None]
    return rgb, al


def poloz(o, rgb, al, x, y, kryti=1.):
    """Vloží nápis se středem (x, y)."""
    h, w = al.shape
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    a, b, c, d = max(0, -x0), max(0, -y0), min(w, W - x0), min(h, H - y0)
    if a >= c or b >= d:
        return
    k_ = (al[b:d, a:c] * kryti)[..., None]
    v = o[y0 + b:y0 + d, x0 + a:x0 + c]
    v[:] = v * (1 - k_) + rgb[b:d, a:c] * k_


def napisy(o, t):
    for od, do, R in NAPISY:
        if not od <= t < do:
            continue
        for text, vel, jm, y, kdy, barva in R:
            if t < kdy:
                continue
            rgb, al = tus(text, vel, jm, barva, int(t * 6) % 3)
            u = (t - kdy) / .34                                # napíše se zleva doprava
            if u < 1:
                x = np.linspace(0, 1, al.shape[1], dtype=np.float32)
                al = al * (1 - hl(x, u * 1.25 - .25, u * 1.25))[None]
            poloz(o, rgb, al, W / 2, y)


# ---------------------------------------------------------------------------- titulky
@lru_cache(300)
def titulek(slova, ktere):
    """Skupina slov, právě vyslovené zlatě; bílá s tlustou tmavou konturou."""
    p, mez, o = pismo("vollkorn_black", 84), 20, 26
    s = [p.getlength(q, features=["lnum"]) for q in slova]
    zm = min(1., 900 / (sum(s) + mez * (len(s) - 1)))
    if zm < 1:
        p = pismo("vollkorn_black", int(84 * zm))
        s = [p.getlength(q, features=["lnum"]) for q in slova]
    w, h = int(sum(s) + mez * (len(s) - 1)) + 2 * o, 84 + 2 * o + 24
    im = Image.new("RGBA", (w, h), (*TUS, 0))
    d = ImageDraw.Draw(im)
    for kolo in (0, 1):                                        # nejdřív všechny kontury, pak písmena
        x = o
        for i, (q, l) in enumerate(zip(slova, s)):
            d.text((x, h / 2 + 26), q, (*(TUS if not kolo else ZLATA if i == ktere else (250, 244, 230)), 255), p, anchor="ls", stroke_width=0 if kolo else 10, stroke_fill=(*TUS, 255), features=["lnum"])
            x += l + mez
    a = np.asarray(im, np.float32) / 255
    al = np.maximum(a[..., 3], cv2.GaussianBlur(a[..., 3], (0, 0), 7) * .55)
    return a[..., :3] * a[..., 3:] + np.array(TUS, np.float32) / 255 * (1 - a[..., 3:]), al


def skupiny():
    """→ [(od, do, slova, [začátky slov])]"""
    L = []
    for v in VETY:
        i = 0
        for n in v["skupiny"]:
            q = v["slova"][i:i + n]
            L.append([q[0][0], q[-1][1], tuple(s for _, _, s in q), [a for a, _, _ in q]])
            i += n
    for a, b in zip(L, L[1:] + [None]):                        # titulek drží do dalšího, nejvýš o 0,35 s déle
        rec = a[1]
        a[1] = min(rec + .35, b[0]) if b else rec + .8
        a[1] = min([a[1]] + [z for z, _, _ in ZAB.values() if rec - .08 <= z < a[1]])      # dořečený titulek zmizí se střihem
    return L


SKUPINY = skupiny()


def titulky(o, t, zab):
    for od, do, slova, zac in SKUPINY:
        if od <= t < do:
            rgb, al = titulek(slova, max(0, sum(t >= z - .02 for z in zac) - 1))
            u = (t - od) * FPS
            if u < 2.5:                                        # drobné „vyskočení“ při změně
                z = .90 + .10 * min(1, u / 2)
                rgb, al = cv2.resize(rgb, None, fx=z, fy=z, interpolation=cv2.INTER_AREA), cv2.resize(al, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
            poloz(o, rgb, al, W / 2, TITULEK_Y.get(zab, 1400))


# ---------------------------------------------------------------------------- snímek a film
def ktery(t):
    return next(z for z, (od, do, _) in ZAB.items() if od <= t < do or (z == "22" and t >= od))


def snimek(slozka, n):
    if not n:                                                  # první snímek = titulní obrázek (u Shorts se vybírá jen ze snímků videa)
        return np.array(Image.open(HERE + "/svycarsko_NAHLED.jpg").convert("RGB"))
    if n >= FPS * DUR - 6:                                     # konec: střih do tmy, doznívá jen hrací skříňka
        return np.zeros((H, W, 3), np.uint8)
    t = n / FPS
    z = ktery(t)
    o = zaber(slozka, z, t)
    for p, d in PRESAH.items():
        u = (t - ZAB[p][1]) / d
        if 0 <= u < 1:
            u = float(hl(u, 0, 1))
            o = zaber(slozka, p, t) * (1 - u) + o * u
    bl = 1 + .010 * math.sin(n // 2 * 2.4) + .006 * math.sin(n // 2 * 5.1 + 1)               # nepatrné chvění světla po kresbách
    o = np.power(np.clip(o, 0, 1), .85) * (kraje() * bl)       # projasnění, ať je film čitelný i na mobilu
    napisy(o, t), titulky(o, t, z)
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


def _bajty(a):
    cv2.setNumThreads(1)
    return snimek(*a).tobytes()


def kontrola(slozka):
    chyby = 0
    for z, (od, do, st) in ZAB.items():
        n = math.ceil((do - od) * KRESEB - 1e-6) + (KRESEB // 2 if st.get("presah") else 0)
        m = [i for i in range(n) if not all(os.path.exists(f"{slozka}/{z}/{i:04d}{q}") for q in (".jpg", "_z.png", "_k.json"))]
        chyby += len(m)
        print(z, f"{n - len(m)}/{n}", "chybí " + str(m[:8]) if m else "ok")
    print("CHYBÍ", chyby)
    return chyby


if __name__ == "__main__":
    slozka, co = sys.argv[1:3]
    if co == "kontrola":
        sys.exit(bool(kontrola(slozka)))
    if co == "nahled":
        I = [Image.fromarray(snimek(slozka, round(float(t) * FPS))).resize((360, 640), Image.LANCZOS) for t in sys.argv[3].split(",")]
        n = 6
        A = Image.new("RGB", (360 * min(n, len(I)), 640 * math.ceil(len(I) / n)))
        for i, q in enumerate(I):
            A.paste(q, (360 * (i % n), 640 * (i // n)))
        A.save(sys.argv[4])
    if co == "film":
        out, zvuk = sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None
        c = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        c += ["-i", zvuk, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"] if zvuk else []
        c += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-t", str(DUR), "-movflags", "+faststart", out]
        f = subprocess.Popen(c, stdin=subprocess.PIPE)
        with Pool(int(os.environ.get("PROCESU", 3))) as p:
            for i, b in enumerate(p.imap(_bajty, ((slozka, n) for n in range(FPS * DUR)), 6)):
                f.stdin.write(b)
        f.stdin.close()
        assert f.wait() == 0
        print("HOTOVO", out, i + 1, "snímků")
