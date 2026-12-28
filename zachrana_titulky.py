"""Složení filmu „Zachránil ho dvakrát“: python3 zachrana_titulky.py [složka se snimky/] [výstup.mp4]
Dělené obrazy, sněhový prach laviny, měkká záře, vinětace a titulky. Bez zvuku."""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from zachrana_cas import KONEC, TITULKY, zaber

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "zachrana_out"))
VEN = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, "zachrana_FINAL.mp4"))
NAHLED = os.path.join(HERE, "zachrana_NAHLED.jpg")
PISMO = os.path.join(HERE, "zachrana_pismo", "Anton-Regular.ttf")
W, H, FPS = 1080, 1920, 24
# začátek titulku → [(od kdy, střed bloku jako podíl výšky)]; ostatní 0.66. Titulek nesmí zakrýt tváře, Arnyho ani akci.
VYSKA = {0.0: [(0, .745)], 2.0: [(0, .725)], 6.0: [(0, .76)], 8.0: [(0, .17), (10.0, .76)], 16.0: [(0, .125)], 17.3: [(0, .33)], 20.3: [(0, .27), (21.4, .775)], 23.2: [(0, .76)], 26.0: [(0, .76)], 28.0: [(0, .40)],
         30.2: [(0, .345)], 33.2: [(0, .33)], 37.0: [(0, .80), (38.0, .24)], 41.0: [(0, .79), (43.0, .39)], 45.0: [(0, .10), (46.0, .78)], 47.0: [(0, .125)], 50.0: [(0, .77)], 54.0: [(0, .80)], 56.0: [(0, .125)]}


# ---------------------------------------------------------------------------- sněhový prach letící do kamery
def sum_plocha(sem, n=1024, sklon=1.7):
    rn = np.random.default_rng(sem)
    f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None])
    f[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(rn.normal(size=(n, n))) / f ** sklon).real
    a = np.argsort(np.argsort(a, None)).reshape(n, n) / n ** 2          # rovnoměrné rozdělení 0–1
    return Image.fromarray(np.tile((a * 255).astype(np.uint8), (2, 2)))


S1, S2 = sum_plocha(1), sum_plocha(2, sklon=1.5)
ZR = np.random.default_rng(5).random((150, 5))
kr = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))


def prach(im, t, hust):
    """hust 0–1: průhledný opar → úplná bílá."""
    w, h = im.size

    def vrstva(S, m, vx, vy):
        k = 1 / m
        return np.asarray(S.transform((w, h), Image.AFFINE, (k * 700 / w, 0, 300 + vx * t % 300, 0, k * 700 / w, 200 + vy * t % 300), Image.BICUBIC), np.float32) / 255
    zv = 1 + (t * 1.7) % 1.
    n = .55 * vrstva(S1, 1.5 * zv, 330, -210) + .45 * vrstva(S2, .9 * zv, -270, -390)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    a = np.maximum(kr(n + .35 * (y - .5) + 1.25 * hust, .92, 1.30), kr(np.float32(hust), .80, 1.))[..., None]
    st = vrstva(S2, 1.7, 180, 90)[..., None]
    b = np.array([255, 255, 255], np.float32) * st + np.array([214, 228, 250], np.float32) * (1 - st)
    im = Image.fromarray((np.asarray(im, np.float32) * (1 - a) + b * a).clip(0, 255).astype(np.uint8))
    v = Image.new("L", (w, h))                                 # zrnka letící od středu ven
    d = ImageDraw.Draw(v)
    for q in ZR[:int(150 * min(1, hust * 1.6))]:
        u = (q[0] + t * (.9 + q[3])) % 1
        r_ = (.04 + u ** 2.2) * w * .95
        x, y_ = w / 2 + r_ * np.cos(q[1] * 6.283), h * .45 + r_ * 1.3 * np.sin(q[1] * 6.283)
        s = w * (.0016 + .010 * q[2] ** 3) * (.4 + 2.2 * u)
        d.ellipse((x - s, y_ - s, x + s, y_ + s), fill=int(235 * min(1, u * 5)))
    im.paste((250, 252, 255), (0, 0), v.filter(ImageFilter.GaussianBlur(w * .0022)))
    return im


HUST = {"lavina1": (.0, .30), "lavina2": (.10, .50), "lavina3": (.50, 1.05)}


def snimek(i):
    """Hotový obraz bez titulků, nebo cesta k nezměněnému snímku."""
    n, u, d = zaber(i / FPS)
    p = f"{D}/snimky/{i:04d}"
    if n.startswith("pul"):
        a, b = Image.open(p + "_a.png").convert("RGB"), Image.open(p + "_b.png").convert("RGB")
        w = a.width
        im = Image.new("RGB", (w, round(w * H / W)))
        im.paste(a, (0, 0)), im.paste(b, (0, im.height - b.height))
        return im
    if n in HUST:
        a, b = HUST[n]
        return prach(Image.open(p + ".png").convert("RGB"), i / FPS, a + (b - a) * u / d)
    return p + ".png"


# ---------------------------------------------------------------------------- titulky
def sirka(txt, vel):
    return ImageFont.truetype(PISMO, vel).getlength(txt)


def zalom(txt, vel, nej=960):
    """Rozdělí řádek co nejrovnoměrněji, když se nevejde."""
    if sirka(txt, vel) <= nej or " " not in txt:
        return [txt]
    s = txt.split()
    k = min(range(1, len(s)), key=lambda k: max(sirka(" ".join(s[:k]), vel), sirka(" ".join(s[k:]), vel)))
    return [" ".join(s[:k]), " ".join(s[k:])]


def ass():
    cas = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
         "Style: T,Anton,100,&H00FFFFFF,&H00FFFFFF,&H00101010,&H78000000,0,0,0,0,100,100,1,0,1,8,4,5,0,0,0,1", "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for a, b, bily, zluty, kdy, misto in TITULKY:
        vel = 96 if misto else 118
        if misto == 2:                                         # jeden řádek, žlutá část se objeví ve svůj čas
            L.append(f"Dialogue: 0,{cas(a)},{cas(b)},T,,0,0,0,,{{\\pos({W // 2},{H * VYSKA[a][0][1]:.0f})\\fs{vel * 1.5:.0f}\\fscx72\\fscy72\\t(0,90,\\fscx108\\fscy108)\\t(90,170,\\fscx100\\fscy100)}}{bily} {{\\1c&H0014D2FF&\\alpha&HFF&\\t({(kdy - a) * 1000:.0f},{(kdy - a) * 1000 + 40:.0f},\\alpha&H00&)}}{zluty}")
            continue
        R = [(x, 0, a) for x in zalom(bily, vel)] + [(x, 1, kdy) for y in zluty.split("|") if y for x in zalom(y, vel)]
        V = [min(vel, vel * 960 / sirka(x, vel)) for x, _, _ in R]
        roz = [v * 1.16 for v in V]
        useky = [(0, 940 / H)] if misto else VYSKA.get(a, [(0, .66)])
        for (t0, st), (t1, _) in zip(useky, useky[1:] + [(b, 0)]):
            y = H * st - sum(roz) / 2
            for (x, z, od), v, r_ in zip(R, V, roz):
                y += r_
                if od < t1:
                    skok = "\\fscx72\\fscy72\\t(0,90,\\fscx108\\fscy108)\\t(90,170,\\fscx100\\fscy100)" if od >= t0 else ""
                    L.append(f"Dialogue: 0,{cas(max(od, t0))},{cas(t1)},T,,0,0,0,,{{\\pos({W // 2},{y - r_ / 2:.0f})\\fs{v * 1.5:.0f}\\1c{'&H0014D2FF&' if z else '&H00FFFFFF&'}{skok}}}{x}")
    open(f"{D}/titulky.ass", "w").write("\n".join(L) + "\n")


FILTR = ("scale=1080:1920:flags=lanczos,split[a][b];[b]scale=270:480:flags=area,curves=all='0/0 0.80/0 1/1',gblur=sigma=7,scale=1080:1920:flags=bicubic,format=gbrp[c];[a]format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity=0.20,"
         "curves=all='0/0 0.2/0.180 0.5/0.505 0.8/0.815 1/1',eq=saturation=1.10,format=gbrp,vignette=angle=0.42,unsharp=5:5:0.45")


def sloz():
    n = round(KONEC * FPS)
    ass()
    fi = f"{D}/film"
    os.makedirs(fi, exist_ok=True)
    for i in range(n):
        q, c = snimek(i), f"{fi}/{i:04d}.png"
        if os.path.lexists(c):
            os.remove(c)
        os.symlink(q, c) if isinstance(q, str) else q.save(c, compress_level=1)
    kod = ["-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS), "-movflags", "+faststart"]
    f = (f"[0:v]{FILTR},ass=titulky.ass:fontsdir={os.path.dirname(PISMO)},format=yuv420p,setsar=1,split[f1][f2];"
         "[1:v]scale=1080:1920:out_range=tv,format=yuv420p,setsar=1[uvod];[uvod][f2]concat=n=2:v=1:a=0[f3]")          # druhé video má náhled jako první snímek
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{fi}/%04d.png", "-framerate", str(FPS), "-i", NAHLED, "-filter_complex", f,
                    "-map", "[f1]", *kod, VEN, "-map", "[f3]", *kod, VEN[:-4] + "_s_nahledem.mp4"], cwd=D, check=True)


if __name__ == "__main__":
    sloz()
