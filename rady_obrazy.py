"""Obsah obrazovek (telefon, monitor, počitadla) a popisky kreslené přes hotový obraz; bez Blenderu."""
import functools
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F_ = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
CERVENA, BILA, TMAVA = (229, 56, 59), (250, 247, 240), (22, 24, 32)


@functools.lru_cache(64)
def pismo(vel, rez="Black"):
    return ImageFont.truetype(F_ % rez, vel)


@functools.lru_cache(64)
def foto(jm, w_, h):
    """Snímek z vlastního staršího videa v dané velikosti."""
    im = Image.open(os.path.join(HERE, "rady_textury", jm + (".jpg" if "." not in jm else ""))).convert("RGB")
    k = max(w_ / im.width, h / im.height)
    im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w_) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w_, y + h))


def tisice(n):
    return f"{int(round(n)):,}".replace(",", " ")


def _text(d, xy, s, vel, barva, kotva="mm", rez="Black"):
    d.text(xy, s, font=pismo(vel, rez), fill=barva, anchor=kotva)


def ikony(d, w_, h, srdce=0., cislo=""):
    """Obecné ikony vpravo dole (srdce, bublina, šipka) – vlastní kresba."""
    x = int(w_ * .885)
    v = w_ * .052
    for i, y in enumerate((.56, .68, .80)):
        y = h * y
        if i == 0:
            k = 1 + .35 * srdce
            c = CERVENA if srdce > .05 else BILA
            r_ = v * .55 * k
            d.ellipse((x - 2 * r_ * .96, y - r_, x, y + r_ * .9), fill=c), d.ellipse((x, y - r_, x + 2 * r_ * .96, y + r_ * .9), fill=c)
            d.polygon([(x - 1.86 * r_, y + r_ * .35), (x + 1.86 * r_, y + r_ * .35), (x, y + r_ * 2.1)], fill=c)
        elif i == 1:
            d.rounded_rectangle((x - v, y - v * .8, x + v, y + v * .6), v * .5, fill=BILA), d.polygon([(x - v * .5, y + v * .4), (x, y + v * .4), (x - v * .6, y + v * 1.15)], fill=BILA)
        else:
            d.polygon([(x - v, y + v * .3), (x + v * .1, y - v * .9), (x + v * .1, y - v * .35), (x + v, y - v * .35), (x + v, y + v * .6), (x + v * .1, y + v * .6), (x + v * .1, y + v * 1.2)], fill=BILA)


@functools.lru_cache(32)
def karta(jm, nazev, w_=540, h=1170, srdce=0., pocet=""):
    """Jedno krátké video ve feedu."""
    im = foto(jm, w_, h).copy()
    st = Image.new("L", (1, h), 0)
    for y in range(h):
        st.putpixel((0, y), int(170 * max(0, (y / h - .62) / .38) ** 1.3))
    im.paste((8, 8, 14), (0, 0), st.resize((w_, h)))
    d = ImageDraw.Draw(im)
    ikony(d, w_, h, srdce)
    y = int(h * .885)
    for i, r_ in enumerate(nazev.split("|")):
        _text(d, (int(w_ * .055), y + i * int(w_ * .085)), r_, int(w_ * .068), BILA, "lm")
    if pocet:
        _text(d, (int(w_ * .055), y - int(w_ * .10)), pocet, int(w_ * .058), (255, 214, 102), "lm")
    return im


FEED = [("vanoce", "Přejeme vám|lásku"), ("salat", "Zloděj|salátu"), ("prani", "Seznam|přání"), ("silvestr", "Silvestr|v sedm ráno"), ("kultura", "Vánoce|napůl"), ("taxi2", "Kapr|v taxíku"), ("postel2", "Jak převlíct|postel"), ("problem", "Největší|problém")]


def feed(poz, srdce=0., w_=540, h=1170):
    """Posouvaný feed: poz = kolikáté video je na displeji (desetinné = mezi dvěma)."""
    i = math.floor(poz)
    u = poz - i
    a = karta(*FEED[i % len(FEED)], srdce=round(srdce, 1) if u < .5 else 0.)
    if u < 1e-3:
        im = a.copy()
    else:
        im = Image.new("RGB", (w_, h))
        im.paste(a, (0, -int(u * h))), im.paste(karta(*FEED[(i + 1) % len(FEED)]), (0, h - int(u * h)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((w_ * .36, h * .014, w_ * .64, h * .036), h * .011, fill=(6, 6, 9))
    d.rectangle((0, h - 7, w_, h), fill=(70, 70, 78)), d.rectangle((0, h - 7, int(w_ * (.2 + .6 * (poz * 3.7 % 1))), h), fill=CERVENA)
    return im


def plocha(w_, h, c1, c2):
    """Svislý barevný přechod."""
    a = np.linspace(0, 1, h)[:, None, None]
    return Image.fromarray((np.array(c1) * (1 - a) + np.array(c2) * a).repeat(w_, 1).astype(np.uint8))


def pocitadlo(cislo, popis="", barva=(255, 92, 82), w_=900, h=300, pozadi=(14, 15, 20), ikona=True):
    """Svítící počitadlo zhlédnutí."""
    im = Image.new("RGB", (w_, h), pozadi)
    d = ImageDraw.Draw(im)
    s = cislo if isinstance(cislo, str) else tisice(cislo)
    vel = int(h * (.62 if popis else .78))
    while pismo(vel).getlength(s) + (h * .55 if ikona else 0) > w_ * .93:
        vel -= 4
    y = h * (.40 if popis else .5)
    x = w_ / 2 + (h * .20 if ikona else 0)
    _text(d, (x, y), s, vel, barva)
    if ikona:
        b = d.textbbox((x, y), s, font=pismo(vel), anchor="mm")
        oko(d, b[0] - h * .26, y, h * .16, barva)
    if popis:
        _text(d, (w_ / 2, h * .80), popis, int(h * .19), (190, 196, 210), rez="Bold")
    for i in range(0, h, 6):
        d.line((0, i, w_, i), fill=tuple(int(c * .6) for c in pozadi))
    return im


def oko(d, x, y, r_, barva):
    d.ellipse((x - r_ * 1.45, y - r_ * .85, x + r_ * 1.45, y + r_ * .85), outline=barva, width=max(2, int(r_ * .24))), d.ellipse((x - r_ * .42, y - r_ * .42, x + r_ * .42, y + r_ * .42), fill=barva)


def moje_videa(u, w_=1280, h=720):
    """Graf: první dvě videa vyrostla, další skoro nic (bez vymyšlených čísel)."""
    im = plocha(w_, h, (18, 24, 44), (30, 42, 74))
    d = ImageDraw.Draw(im)
    _text(d, (50, 58), "MOJE SHORTS", 50, BILA, "lm")
    oko(d, w_ - 90, 58, 24, (255, 214, 102))
    v = [1., .86, .10, .06, .12, .05, .08]
    jm = ["postel2", "problem", "taxi2", "stavba", "prani", "vanoce", "silvestr"]
    for i, (a, j) in enumerate(zip(v, jm)):
        x = 60 + i * 170
        p = max(0., min(1., u * 7 - i * .85))
        p = 1 - (1 - p) ** 3
        b = h - 252
        vy = int(300 * a * p)
        d.rectangle((x, b - vy, x + 130, b), fill=(94, 224, 160) if i < 2 else (240, 88, 88))
        if p > .9:
            _text(d, (x + 65, b - vy - 30), "▲" if False else ("super" if i < 2 else "nic"), 30, (94, 224, 160) if i < 2 else (240, 120, 120))
        im.paste(foto(j, 130, 212), (x, h - 236)), d.rectangle((x, h - 236, x + 130, h - 24), outline=(200, 208, 225), width=3)
    return im


def prehravac(u, zhl=0., nazev="JAK ROSTOU SHORTS", hlava=0, w_=1280, h=720):
    """Danovo video: postavička s kšiltovkou a počítadlo."""
    im = plocha(w_, h, (255, 196, 84), (255, 122, 92))
    d = ImageDraw.Draw(im)
    for i in range(12):
        a = i * math.pi / 6 + u * .25
        d.polygon([(w_ * .31, h * .55), (w_ * .31 + 1500 * math.cos(a), h * .55 + 1500 * math.sin(a)), (w_ * .31 + 1500 * math.cos(a + .26), h * .55 + 1500 * math.sin(a + .26))], fill=(255, 208, 110))
    f = os.path.join(HERE, "rady_textury", f"dan{hlava}.png")
    if os.path.exists(f):
        q = Image.open(f).convert("RGBA")
        k = h * 1.02 / q.height
        q = q.resize((int(q.width * k), int(q.height * k)))
        im.paste(q, (int(w_ * .31 - q.width / 2), int(h * .02 + 6 * math.sin(u * 6))), q)
    d.rounded_rectangle((w_ * .53, h * .16, w_ * .965, h * .50), 26, fill=TMAVA)
    _text(d, (w_ * .748, h * .255), "DAN", 84, (255, 214, 102)), _text(d, (w_ * .748, h * .40), "6 rad na Shorts", 50, BILA)
    if zhl:
        _text(d, (w_ * .748, h * .63), tisice(zhl), 74, TMAVA), _text(d, (w_ * .748, h * .735), "zhlédnutí", 46, TMAVA, rez="Bold")
    d.rectangle((0, h - 16, w_, h), fill=(90, 60, 60)), d.rectangle((0, h - 16, int(w_ * min(1, .05 + u * .05)), h), fill=CERVENA)
    return im


def prehravac_v(u, hlava=0, w_=540, h=1170):
    """Danovo video na výšku."""
    im = plocha(w_, h, (255, 196, 84), (255, 122, 92)).convert("RGB")
    d = ImageDraw.Draw(im)
    for i in range(12):
        a = i * math.pi / 6 + u * .25
        d.polygon([(w_ / 2, h * .5)] + [(w_ / 2 + 1500 * math.cos(b), h * .5 + 1500 * math.sin(b)) for b in (a, a + .26)], fill=(255, 208, 110))
    q = Image.open(os.path.join(HERE, "rady_textury", f"dan{hlava}.png")).convert("RGBA").resize((760, 820))
    im.paste(q, (int(w_ / 2 - 380), int(h * .36 + 6 * math.sin(u * 6))), q)
    d.rounded_rectangle((w_ * .14, h * .12, w_ * .86, h * .27), 30, fill=TMAVA)
    _text(d, (w_ / 2, h * .165), "DAN", 80, (255, 214, 102)), _text(d, (w_ / 2, h * .228), "rady na Shorts", 46, BILA)
    ikony(d, w_, h, 1.)
    return im


@functools.lru_cache(64)
def _vlozka(jm, i, kresba, w_, h):
    im = Image.open(os.path.join(HERE, "rady_textury", "vlozky", f"{jm}_{i:02d}.jpg")).convert("RGB").resize((w_, h), Image.LANCZOS)
    if kresba:                                                      # náčrt tužkou s nádechem barvy (ve skutečnosti kočka nikdy nespadla)
        a = np.asarray(im).astype(np.float32)
        g = a.mean(2)
        n = 255 - g
        ob = np.minimum(255, g * 255 / np.maximum(1, 255 - cv2.GaussianBlur(n, (0, 0), 7)))
        hr = np.abs(cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), 1.2), cv2.CV_32F, ksize=3)) * 5
        t = np.clip(ob - hr, 40, 255)[..., None] / 255
        bar = 255 - (255 - np.clip(a * 1.5 + 60, 0, 255)) * .45
        im = Image.fromarray(np.clip(bar * t * np.array([1., .985, .94]), 0, 255).astype(np.uint8))
    return im


def vlozka(jm, i, nazev="", srdce=0., kresba=0, postup=None, w_=540, h=1170):
    """Krátká animace na displeji obřího telefonu."""
    im = _vlozka(jm, i, kresba, w_, h).copy()
    st = Image.new("L", (1, h), 0)
    for y in range(h):
        st.putpixel((0, y), int(190 * max(0, (y / h - .72) / .28) ** 1.2))
    im.paste((8, 8, 14), (0, 0), st.resize((w_, h)))
    d = ImageDraw.Draw(im)
    ikony(d, w_, h, srdce)
    for j, r_ in enumerate(nazev.split("|")):
        _text(d, (int(w_ * .055), int(h * .885) + j * int(w_ * .085)), r_, int(w_ * .068), BILA, "lm")
    p = i / 20 if postup is None else postup
    d.rectangle((0, h - 12, w_, h), fill=(70, 70, 78)), d.rectangle((0, h - 12, int(w_ * p), h), fill=CERVENA)
    return im


def listuj(a, b, u, w_=540, h=1170):
    """Přejetí z obsahu a na obsah b (u = 0–1)."""
    A_ = globals()[a[0]](**a[1])
    if u <= 0:
        return A_
    im = Image.new("RGB", (w_, h))
    im.paste(A_, (0, -int(u * h))), im.paste(globals()[b[0]](**b[1]), (0, h - int(u * h)))
    return im


def prouzek(s, barva=(255, 214, 102), w_=900, h=90, pozadi=(14, 15, 20)):
    """Úzký svítící nápis."""
    im, vel = Image.new("RGB", (w_, h), pozadi), int(h * .74)
    while pismo(vel).getlength(s) > w_ * .92:
        vel -= 3
    _text(ImageDraw.Draw(im), (w_ / 2, h / 2), s, vel, barva)
    return im


def znak(ok=True, prazdny=False, w_=720, h=348):
    """Zelená fajfka, nebo červený křížek."""
    im = Image.new("RGB", (w_, h), (14, 15, 20))
    d = ImageDraw.Draw(im)
    x, y, r_ = w_ / 2, h / 2, h * .28
    if prazdny:
        _text(d, (x, y), "ZKOUŠKA", int(h * .34), (140, 255, 222))
    elif ok:
        d.line([(x - r_ * 1.1, y), (x - r_ * .2, y + r_ * .9), (x + r_ * 1.4, y - r_ * .9)], fill=(110, 240, 150), width=int(h * .13), joint="curve")
    else:
        for s_ in (1, -1):
            d.line([(x - r_, y - r_ * s_), (x + r_, y + r_ * s_)], fill=(255, 92, 82), width=int(h * .13))
    return im


@functools.lru_cache(80)
def _obloha(n, w_, h):
    u = n / 40
    P = [(0, (120, 196, 240), (214, 238, 250)), (.30, (120, 196, 240), (214, 238, 250)), (.45, (244, 150, 108), (255, 205, 140)), (.56, (24, 26, 70), (62, 48, 110)), (.84, (24, 26, 70), (62, 48, 110)), (.94, (250, 170, 140), (255, 220, 170)), (1.01, (120, 196, 240), (214, 238, 250))]
    for a, b in zip(P, P[1:]):
        if a[0] <= u < b[0]:
            q = (u - a[0]) / (b[0] - a[0])
            c = [tuple(int(x + (y - x) * q) for x, y in zip(a[i], b[i])) for i in (1, 2)]
            break
    im = plocha(w_, h, *c)
    d = ImageDraw.Draw(im)
    if .52 < u < .9:
        g = np.random.default_rng(4)
        for x, y in g.random((26, 2)):
            d.ellipse((x * w_ - 2, y * h * .8 - 2, x * w_ + 2, y * h * .8 + 2), fill=(255, 250, 225))
        q = (u - .52) / .38
        d.ellipse((w_ * q - 34, h * (.62 - 1.5 * q * (1 - q)) - 34, w_ * q + 34, h * (.62 - 1.5 * q * (1 - q)) + 34), fill=(255, 244, 205))
    else:
        q = (u + .1) / .62 if u < .52 else (u - .9) / .62
        d.ellipse((w_ * q - 44, h * (.72 - 2.0 * q * (1 - q)) - 44, w_ * q + 44, h * (.72 - 2.0 * q * (1 - q)) + 44), fill=(255, 226, 120))
    d.polygon([(0, h), (0, h * .80), (w_ * .25, h * .72), (w_ * .55, h * .84), (w_, h * .74), (w_, h)], fill=tuple(int(x * .55) for x in c[1]))
    return im


def obloha(u, w_=560, h=504):
    """Výhled z okna: den, soumrak, noc, svítání (u = 0–1)."""
    return _obloha(int(u * 40) % 40, w_, h)


def noc(img, bod, u):
    """Přechod do noci přes celý obraz."""
    if u > .01:
        img *= 1 - np.array([.62, .50, .22], np.float32) * u
        img[..., 2] += 10 * u


def konfety(img, bod, u, n=140, sm=1):
    """Padající konfety přes obraz."""
    g = np.random.default_rng(sm)
    B = [(255, 107, 107), (255, 209, 102), (6, 214, 160), (76, 201, 240), (199, 125, 255), (255, 255, 255)]
    X, v, f, s_ = g.random(n), g.uniform(330, 620, n), g.random(n) * 6.3, g.uniform(9, 20, n)
    for i in range(n):
        y = -60 - 500 * g.random() * (i % 3 > 0) + v[i] * u
        x = X[i] * 1920 + 40 * math.sin(u * 3 + f[i])
        if -30 < y < 1110:
            c, e = math.cos(f[i] + u * 5), .25 + .75 * abs(math.sin(f[i] * 2 + u * 7))
            a, b = s_[i], s_[i] * e
            q = np.array([(-a, -b), (a, -b), (a, b), (-a, b)]) @ np.array([[c, math.sin(f[i] + u * 5)], [-math.sin(f[i] + u * 5), c]]) + (x, y)
            cv2.fillConvexPoly(img, np.round(q * 8).astype(np.int32), B[i % 6], cv2.LINE_AA, 3)


def srdicka(img, bod, u, n=24, sm=2):
    """Srdíčka stoupající od spodního kraje."""
    g = np.random.default_rng(sm)
    for i in range(n):
        x, z0, v, r_ = g.random() * 1500 + 210, g.random() * .5, g.uniform(520, 820), g.uniform(16, 34)
        q = u - z0
        if q < 0:
            continue
        y = 1130 - v * q
        a = max(0., 1 - q / 1.5)
        if a <= 0 or y < -60:
            continue
        T_ = np.linspace(0, 2 * math.pi, 26)
        P_ = np.c_[16 * np.sin(T_) ** 3, -(13 * np.cos(T_) - 5 * np.cos(2 * T_) - 2 * np.cos(3 * T_) - np.cos(4 * T_))] * r_ / 16 + (x + 26 * math.sin(q * 5 + i), y)
        cv2.fillPoly(img, [np.round(P_ * 8).astype(np.int32)], (255, 71, 96) if i % 3 else (255, 140, 160), cv2.LINE_AA, 3)


def cerno(w_=1280, h=720):
    return Image.new("RGB", (w_, h), (9, 10, 14))


# ============================================================================ popisky přes obraz
@functools.lru_cache(256)
def nalepka(s, vel, barva, okraj, sirka_ok):
    """Text s tlustým obrysem a měkkým stínem jako RGBA."""
    f = pismo(vel)
    l, t, r_, b = f.getbbox(s, stroke_width=sirka_ok)
    m = sirka_ok + vel // 5
    im = Image.new("RGBA", (r_ - l + 2 * m, b - t + 2 * m), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((m - l, m - t), s, font=f, fill=barva, stroke_width=sirka_ok, stroke_fill=okraj)
    a = np.array(im)
    st = cv2.GaussianBlur(a[..., 3], (0, 0), vel * .07)
    st = np.roll(st, int(vel * .06), 0) * .55
    out = np.zeros(a.shape, np.float32)
    al = a[..., 3:].astype(np.float32) / 255
    out[..., :3] = a[..., :3] * al
    out[..., 3] = np.maximum(al[..., 0], st / 255 * (1 - al[..., 0]) + al[..., 0]) * 255
    return out


def vloz(img, q, x, y, mer=1., alfa=1., uhel=0.):
    """Vloží nálepku (přednásobené RGBA) středem do (x, y)."""
    if mer <= .02 or alfa <= .01:
        return
    if abs(mer - 1) > .01 or uhel:
        h, w_ = q.shape[:2]
        n = int(math.hypot(w_, h) * mer) + 4 if uhel else None
        nw, nh = (n, n) if uhel else (max(2, int(w_ * mer)), max(2, int(h * mer)))
        M = cv2.getRotationMatrix2D((w_ / 2, h / 2), uhel, mer)
        M[0, 2] += nw / 2 - w_ / 2
        M[1, 2] += nh / 2 - h / 2
        q = cv2.warpAffine(q, M, (nw, nh), flags=cv2.INTER_AREA if mer < .8 else cv2.INTER_LINEAR)
    h, w_ = q.shape[:2]
    x0, y0 = int(round(x - w_ / 2)), int(round(y - h / 2))
    a, b, c, e = max(0, x0), max(0, y0), min(img.shape[1], x0 + w_), min(img.shape[0], y0 + h)
    if c <= a or e <= b:
        return
    q = q[b - y0:e - y0, a - x0:c - x0]
    al = q[..., 3:] / 255 * alfa
    img[b:e, a:c] = np.clip(img[b:e, a:c] * (1 - al) + q[..., :3] * alfa, 0, 255)


def popisek(img, bod, s, vel=110, barva=(255, 255, 255), okraj=(20, 22, 34), mer=1., alfa=1., uhel=0., dx=0, dy=0):
    x, y = bod if bod else (960, 540)
    vloz(img, nalepka(s, int(vel), tuple(barva), tuple(okraj), max(4, int(vel * .085))), x + dx, y + dy, mer, alfa, uhel)
