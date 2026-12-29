"""Společný základ zvuku a titulků tří filmů „Silvestr ve světě“ (Španělsko, Japonsko, Skotsko): zvon, dav, kocour za sklem, hlasy a složení MP4."""
import json
import os
import subprocess

from kocka_zvuk import brnk, hrac, kastanety, krup, noty, rana_orchestru, smich, smyc, zvonek
from zvuk_jadro import (SR, S_, VSKOK, add, band, boing, buben, bubinek, cas, cinkot, cvak, davu, desky, dopad, drnk, efektivni, efekty, frkacka, hlasek, housle, hrej, hudba, latka, lup, mlask, nahani, nota, np, obal,
                        obrazek_na_zacatek, pizz, plesk, pokrik, radek, raketka, rana, rng, sbor, skrinka, sklouz, sloz, struna, sum_, sust, svist, trubka, tympan, vitr, vrz, vybuch, zest)

HERE = os.path.dirname(os.path.abspath(__file__))
BARVY = dict(K="", A="\\c&H45C3FF&", M="\\c&HC49EFF&", J="\\c&H9BE89B&")      # každý mluví svou barvou
FILTR = ("split[a][b];[b]scale=270:480:flags=area,curves=all='0/0 0.74/0 1/1',gblur=sigma=6.5,eq=saturation=1.3,scale=1080:1920:flags=bicubic,format=gbrp[c];[a]format=gbrp[d];[d][c]blend=all_mode=screen:all_opacity=0.28,"
         "eq=saturation=1.05,format=gbrp,vignette=angle=0.32")
ZE_SKLA = "highpass=f=90,lowpass=f=5200,equalizer=f=170:t=q:w=1:g=3,equalizer=f=2400:t=q:w=1.2:g=5,aecho=0.9:0.7:120|260:0.20|0.11"      # obří kocour za sklem; víc ozvěny už nebylo rozumět


def uder(t, gain, f=220., d=2.9):
    """Věžní zvon: náraz srdce a pomalu doznívající tóny."""
    x = cas(d)
    s = sum(a * np.sin(2 * np.pi * f * h * x) * np.exp(-x * r) for h, a, r in ((.5, .55, .8), (1, 1, 1.05), (1.19, .55, 1.5), (1.5, .38, 1.9), (2, .55, 2.2), (2.74, .25, 3.3), (4.1, .15, 6)))
    add(efekty, t, (s + .5 * sum_(d, 700, 5200) * np.exp(-x * 70)) * np.minimum(1, x * 700) * np.clip((d - x) / .3, 0, 1), gain)


def sum_davu(t0, t1, gain):
    """Náměstí plné lidí: hukot, občas slovo nebo smích."""
    d = t1 - t0
    add(efekty, t0, sum_(d, 190, 1250) * (.7 + .3 * np.sin(cas(d) * 3.7 + t0)) * obal(d, .06, .10), gain), davu(t0, t1, gain * .55)


def tuk(t, gain):
    """Dráp o sklo, ve kterém stojíme: hluboká rána a dlouhé zvonění skla."""
    x = cas(1.1)
    dopad(t, gain * 1.5, 46, .5)
    add(efekty, t, sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * r) for f, a, r in ((612, 1, 4.5), (1630, .5, 6), (2914, .3, 8))) + .6 * sum_(1.1, 60, 420) * np.exp(-x * 9), gain * .6)


def dudy(f, d):
    """Skotské dudy: ostrá píšťala plná harmonických; bručák = stejný nástroj o dvě oktávy níž."""
    x = cas(d)
    return sum(np.sin(2 * np.pi * f * h * x * (1 + .0012 * q) + q) * a for h, a in ((1, .55), (2, .8), (3, 1), (4, .7), (5, .5), (6, .35), (7, .22), (8, .12)) for q in (-1, 1)) * obal(d, .015, .03) * .16


def hlasy(c, D, vysky, velka={}, upravy={}):
    """Zisky, které srovnají všechny věty na stejnou hlasitost, a titulky. c = časování filmu, upravy = {věta: filtr ffmpeg}."""
    ven = os.path.join(D, "hlas")
    os.makedirs(ven, exist_ok=True)
    slova, zisky = [], {}
    for i, (v, z) in enumerate(zip(c.SLOVA, c.ZAC)):
        zdroj, cil = os.path.join(c.HLASY, f"L{i:02d}.mp3"), os.path.join(ven, f"L{i:02d}.mp3")
        if os.path.lexists(cil):
            os.remove(cil)
        f = ",".join(q for q in (f"lowpass=f={c.TLUMENE[i]}:p=2" if i in c.TLUMENE else "", upravy.get(i, "")) if q)
        if f:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", zdroj, "-af", f, "-ar", str(SR), "-b:a", "192k", cil], check=True)
        else:
            os.symlink(zdroj, cil)
        a = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", cil, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
        zisky[i] = float(np.clip(.12 / efektivni(a), .4, 6))
        r = []
        for j, (a_, b_, s) in enumerate(v["slova"]):
            y = next(vysky[n] for n, od, do in c.ZABERY if od <= z + a_ < do)
            fs = f"\\fs{velka[i, j]}" if (i, j) in velka else ""
            r.append([a_, b_, f"{{\\pos(540,{y}){fs}{BARVY[c.VETY[i][0]]}}}{getattr(c, 'pravopis', str)(s)}"])
        slova.append(r)
    json.dump(slova, open(os.path.join(ven, "slova.json"), "w"))
    return ven, zisky


def vyrovnat(tise=()):
    """Měkký strop efektů a hudba na podobnou hlasitost po celou dobu, ať nic nepřebije hlas. tise = [(od, do, krát)]"""
    efekty[:] = np.tanh(efekty / .24) * .24
    q = np.cumsum(np.concatenate(([0.], np.pad(hudba, SR // 2) ** 2)))[:len(hudba) + SR]
    hudba[:] *= np.clip((.10 / np.sqrt((q[SR:] - q[:-SR]) / SR + 1e-9)) ** .5, .5, 2.2) * 1.5
    for a, b, q in tise:
        hudba[:] *= np.interp(np.arange(len(hudba)) / SR, (a - .15, a, b, b + .15), (1, q, q, 1))


def tvar(a, b, x, y, kresba, barva, okraj=0, pruhl="00", nav="", vrstva=2):
    """Vektorový obrázek v titulcích (barva RRGGBB, pruhl = průhlednost hex)."""
    return f"Dialogue: {vrstva},{S_(a)},{S_(b)},S,{{\\an7\\pos({x},{y})\\bord{okraj}\\shad0\\1c&H{barva[4:]}{barva[2:4]}{barva[:2]}&\\1a&H{pruhl}&{nav}\\p1}}{kresba}{{\\p0}}\n"


def deska(a, b, x, y, sir, vys, barva="14143C", pruhl="58", r=34):
    """Zaoblená tabulka pod nápisy, ať jsou čitelné i přes neon."""
    k = r * .45
    kresba = f"m {r} 0 l {sir - r} 0 b {sir - k:.0f} 0 {sir} {k:.0f} {sir} {r} l {sir} {vys - r} b {sir} {vys - k:.0f} {sir - k:.0f} {vys} {sir - r} {vys} l {r} {vys} b {k:.0f} {vys} 0 {vys - k:.0f} 0 {vys - r} l 0 {r} b 0 {k:.0f} {k:.0f} 0 {r} 0"
    return tvar(a, b, x, y, kresba, barva, 0, pruhl, vrstva=0)


def slozit(D, HL, ZAC, ZI, navic, nazev, filtr=FILTR, delka=60.03):
    """Film, a je-li hotový náhled, i verze pro Shorts s náhledem jako prvním snímkem."""
    sloz(D, HL, ZAC, f"{nazev}_FINAL.mp4", ef=1.45, ztis=.84, navic=navic, zisky=ZI, filtr=filtr, crf=19)
    nahled = os.path.join(HERE, f"{nazev}_NAHLED.jpg")
    if os.path.exists(nahled):
        obrazek_na_zacatek(os.path.join(D, f"{nazev}_FINAL.mp4"), nahled, os.path.join(D, f"{nazev}_FINAL_s_nahledem.mp4"), delka, 20)
