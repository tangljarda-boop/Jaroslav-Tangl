"""Dokončení videa „Šest rad na Shorts“: návaznost záběrů, titulky, sestřih a autoři modelů.

python3 rady_finale.py kontrola            záběry na sebe navazují a mají všechny snímky?
python3 rady_finale.py titulky  [.srt]     titulky z časů slov
python3 rady_finale.py autori   info.json  přehled použitých modelů → rady_modely/AUTORI.md
python3 rady_finale.py popis               název, popis s kapitolami a autory, komentáře → rady_POPIS.txt
python3 rady_finale.py sestrih  [.mp4]     spojí rady_out/seg/*.mp4 se zvukem rady_out/zvuk.wav
"""
import glob
import json
import os
import re
import subprocess
import sys

from rady_cas import FPS, KARTA, KARTY, KONEC, VETY, Z, ZAC

HERE = os.path.dirname(os.path.abspath(__file__))
V_ = os.path.join(HERE, "rady_out", "")


def plany():
    return sorted((json.load(open(f)) for f in glob.glob(V_ + "*/plan.json")), key=lambda p: p["od"])


def kontrola():
    """Záběry musí jít za sebou bez děr a překryvů od 0 do KONEC, součet snímků sedí s délkou."""
    P, t, n, chyby = plany(), 0, 0, []
    for p in P:
        a, b = round(p["od"] * FPS), round(p["do"] * FPS)
        if a != t:
            chyby.append(f"{p['jm']}: začíná snímkem {a}, čeká se {t}")
        if len(p["snimky"]) != b - a:
            chyby.append(f"{p['jm']}: {len(p['snimky'])} snímků místo {b - a}")
        t, n = b, n + len(p["snimky"])
    if t != round(KONEC * FPS):
        chyby.append(f"konec {t}, čeká se {round(KONEC * FPS)}")
    print(f"{len(P)} záběrů, {n} snímků = {n / FPS:.2f} s, video {KONEC:.2f} s")
    print("\n".join(chyby) or "NÁVAZNOST V POŘÁDKU")
    return not chyby


def titulky(vystup):
    """Nejvýš dva řádky po 40 znacích; láme se po větách a čárkách, časy jdou podle slov."""
    cas = lambda t: f"{int(t // 3600):02d}:{int(t // 60) % 60:02d}:{int(t) % 60:02d},{int(round(t % 1 * 1000)) % 1000:03d}"
    L = []
    for i, v in enumerate(VETY):
        slova, text = v["slova"], v["text"].split()
        # časy slov z přepisu se nemusí krýt s počtem slov v textu → poměrně podle znaků
        zn = [0]
        for s in text:
            zn.append(zn[-1] + len(s) + 1)
        wz = [0]
        for a, b, s in slova:
            wz.append(wz[-1] + len(s) + 1)

        def kdy(k, konec=False):
            if len(slova) == len(text):
                return slova[k - 1][1] if konec else slova[k][0]
            x = zn[k] / zn[-1] * wz[-1]
            j = max(q for q in range(len(slova)) if wz[q] <= x + 1e-6)
            return slova[min(j, len(slova) - 1)][0] if not konec else slova[max(0, j - (wz[j] >= x - 1e-6 and j > 0))][1]
        z = 0
        while z < len(text):
            k = z + 1
            while k < len(text) and len(" ".join(text[z:k + 1])) <= 78:
                k += 1
            if k < len(text):                                       # radši zlomit za čárkou, jinak před spojkou; na konci nesmí zbýt jedno slovo
                m_ = [q for q in range(z + 1, k + 1) if len(" ".join(text[z:q])) >= 26 and len(" ".join(text[q:])) >= 20] or [k]
                k = ([q for q in m_ if text[q - 1][-1] in ",.:?!…"] or [q for q in m_ if text[q] in ("a", "i", "ale", "nebo", "než", "jako")] or m_)[-1]
            r = " ".join(text[z:k])
            if len(r) > 40:                                         # dva podobně dlouhé řádky
                m = min((q for q in range(z + 1, k)), key=lambda q: abs(len(" ".join(text[z:q])) - len(r) / 2) - 6 * (text[q - 1][-1] in ",.:?!"))
                r = " ".join(text[z:m]) + "\n" + " ".join(text[m:k])
            L.append([ZAC[i] + kdy(z), ZAC[i] + (kdy(k, True) if k < len(text) else v["dl"]), r])
            z = k
    for q, n in zip(L, L[1:]):                                      # krátké dozvuky, ale nikdy přes další titulek
        q[1] = min(max(q[1] + .25, q[0] + 1.), n[0] - .04)
    L[-1][1] += .6
    assert all(a < b for a, b, _ in L), "titulek s nulovou délkou"
    assert " ".join(r.replace("\n", " ") for *_, r in L) == " ".join(v["text"] for v in VETY), "text titulků se liší od předlohy"
    with open(vystup, "w", encoding="utf-8") as f:
        f.write("\n".join(f"{i}\n{cas(a)} --> {cas(b)}\n{r}\n" for i, (a, b, r) in enumerate(L, 1)))
    print(f"TITULKY {vystup}: {len(L)} ks, nejkratší {min(b - a for a, b, _ in L):.2f} s, nejrychlejší {max(len(r) / (b - a) for a, b, r in L):.0f} znaků/s")


def autori(info):
    """Modely stažené z internetu, které jsou ve videu opravdu vidět, s autory a licencí."""
    J = json.load(open(info))
    MODELY = dict(re.findall(r'(\w+)=\("(\w+_\d+)"', open(os.path.join(HERE, "rady_modely.py"), encoding="utf-8").read()))      # jméno v projektu → stažený soubor
    zdroj = "\n".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(HERE, "rady_*.py")) if not f.endswith(("modely.py", "finale.py")))
    pouzite = sorted(n for n in MODELY if re.search(r"""["']%s["']""" % n, zdroj))
    R = ["# Autoři 3D modelů ve videu „Šest rad na Shorts“", "", "Modely jsou ze Sketchfabu (přes sbírku Objaverse) a jsou upravené: zjednodušené, přebarvené a zmenšené do low-poly stylu.", "", "| V projektu | Model | Autor | Licence |", "|---|---|---|---|"]
    lic = {"by": "CC BY 4.0", "cc0": "CC0"}
    for n in pouzite:
        q = J[MODELY[n]]
        R.append(f"| {n} | [{q['nazev'].strip().replace(' | ', ' / ')}]({q['url']}) | {q['autor']} | {lic[q['lic']]} |")
    open(os.path.join(HERE, "rady_modely", "AUTORI.md"), "w", encoding="utf-8").write("\n".join(R) + "\n")
    print("AUTORI", len(pouzite), "modelů, z toho s povinným uvedením autora", sum(J[MODELY[n]]["lic"] != "cc0" for n in pouzite), "| nepoužité:", " ".join(sorted(set(MODELY) - set(pouzite))))


def popis(vystup):
    """Texty pod video; popis se musí vejít do 5000 znaků, komentář s odkazy do 10 000."""
    cas = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"
    M = re.findall(r"\| \[(.*)\]\((\S+)\) \| (.*) \| CC", open(os.path.join(HERE, "rady_modely", "AUTORI.md"), encoding="utf-8").read())
    K = [(0, "Proč moje Shorts nikdo nevidí")] + [(Z(v) - KARTA, f"Rada {n}: {j}") for (v, n), j in zip(KARTY.items(), ("udrž lidi u videa", "nový účet nech chvíli žít", "když se video nechytne", "tagy", "kolik videí denně", "název bez hashtagů"))]
    K += [(Z(73) - .1, "Co Dan neříká: jak se teď počítá zhlédnutí"), (Z(78) - .1, "Po deseti videích to nevzdávej")]
    assert all(b[0] - a[0] >= 10 for a, b in zip(K, K[1:])), "kapitola kratší než 10 s"
    P = f"""Děláš Shorts a nemají ani tisíc zhlédnutí? Tak to jsme na tom stejně.

Jarpos zkouší šest rad od Dana, který má na Shorts prý přes 75 milionů zhlédnutí. Marmodl je kontroluje v nápovědě YouTube. A kočka Arnymod má celou dobu jediný úkol: spadnout ze skříně.

KAPITOLY
""" + "\n".join(f"{cas(t)} {j}" for t, j in K) + """

ZDROJE
Danovo video z roku 2024: (sem vlož odkaz)
Jak se u Shorts počítají zhlédnutí: https://support.google.com/youtube/thread/333869549
Od 24. srpna 2026 se zhlédnutí počítá hned po spuštění i u dlouhých videí: https://techcrunch.com/2026/08/17/youtube-will-now-count-a-view-as-soon-as-a-video-starts-playing/
K čemu jsou tagy: https://support.google.com/youtube/answer/146402

Animace je celá z Blenderu, hudba a zvuky jsou vlastní, hlasy namluvil počítač.

3D MODELY
Část rekvizit je ze Sketchfabu pod licencí CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), upravená do low-poly stylu. Odkazy na všechny jsou v komentáři. Děkuju autorům:
""" + ", ".join(f"{n} – {a}" for n, _, a in M) + """

#youtubeshorts #animace #blender"""
    KOM = """Kolik zhlédnutí mají tvoje Shorts a co zkusíš jako první? Stačí napsat číslo rady 👇
1 silný začátek · 2 nový účet · 3 nahrát znovu (opatrně) · 4 tagy · 5 jedno denně · 6 název bez hashtagů
A kdo vydržel až do úplné tmy na konci, ať Jarposovi nic neříká. 😼"""
    ODK = "Odkazy na 3D modely z videa (CC BY 4.0, upravené):\n" + "\n".join(f"{n} – {a}: {u}" for n, u, a in M)
    assert len(P) <= 5000 and len(ODK) <= 10000 and not re.search("[<>]", P), (len(P), len(ODK))
    nazvy = ("Proč tvoje Shorts nikdo nevidí? 6 rad a jedna padající kočka", "Shorts nemají ani 1000 zhlédnutí? Zkus těchhle 6 věcí", "6 rad na Shorts (a YouTube s jednou nesouhlasí)")
    c = "\n\n" + "=" * 60 + "\n"
    open(vystup, "w", encoding="utf-8").write("NÁZEV (první je nejlepší, další dva na výměnu)\n" + "\n".join(nazvy) + c + "POPIS\n\n" + P + c + "KOMENTÁŘ K PŘIPNUTÍ\n\n" + KOM + c + "DRUHÝ KOMENTÁŘ: ODKAZY NA MODELY\n\n" + ODK + "\n")
    print(f"POPIS {len(P)} znaků, odkazy {len(ODK)} znaků, nejdelší název {max(map(len, nazvy))}, modelů {len(M)}")


def sestrih(vystup):
    if not kontrola():
        raise SystemExit("záběry na sebe nenavazují, nestříhám")
    seznam = V_ + "seg/seznam.txt"
    with open(seznam, "w") as f:
        f.write("".join(f"file '{V_}seg/{p['jm']}.mp4'\n" for p in plany()))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", seznam, "-i", V_ + "zvuk.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{KONEC:.3f}", vystup], check=True)
    print("SESTŘIH", vystup, f"{os.path.getsize(vystup) / 1e6:.0f} MB")


if __name__ == "__main__":
    co, arg = sys.argv[1], sys.argv[2:]
    if co == "kontrola":
        sys.exit(not kontrola())
    {"titulky": lambda: titulky(arg[0] if arg else V_ + "titulky.srt"), "autori": lambda: autori(arg[0]), "popis": lambda: popis(os.path.join(HERE, "rady_POPIS.txt")), "sestrih": lambda: sestrih(arg[0] if arg else V_ + "video.mp4")}[co]()
