"""Časování filmu „Zachránil ho dvakrát“: záběry a titulky (bez zvuku). Jediný zdroj časů pro režii i titulky."""
KONEC = 58.0

# (jméno, konec); „/“ v titulcích dělí řádky, druhá část je žlutá a naskočí ve svůj čas
_Z = [("rez1", 2.0), ("tvar", 3.3), ("pul1", 6.0), ("plan", 8.0), ("beh1", 9.0), ("zboku", 10.0), ("skok1", 11.0), ("pul2", 16.0), ("ruka", 17.3),
      ("rada", 19.2), ("rada2", 20.3), ("lavina1", 21.4), ("lavina2", 22.4), ("lavina3", 23.2), ("tma1", 26.0), ("tma2", 28.0),
      ("oklep", 29.2), ("beh2", 30.2), ("rez2", 32.0), ("dira", 33.2), ("ven1", 35.0), ("cepice", 37.0), ("skok2", 38.0), ("svah2", 41.0),
      ("shora", 43.0), ("detail", 45.0), ("obeti", 46.0), ("dech", 47.0), ("hlazeni", 50.0), ("socha", 54.0), ("stodola2", 56.0), ("smich", 57.0), ("skok3", KONEC)]
ZABERY = [(n, a, b) for (n, b), a in zip(_Z, [0.] + [q[1] for q in _Z])]

# (začátek, konec, bílý text, žlutý text, kdy naskočí žlutý, místo: 0 volně, 1 v pruhu děleného obrazu, 2 obě barvy na jednom řádku)
TITULKY = [
    (0.0, 2.0, "KDYŽ TAHLE KOČKA", "PŘESTANE HRABAT,", .8, 0),
    (2.0, 3.3, "JEJÍ PÁN", "MŮŽE ZEMŘÍT.", 2.45, 0),
    (3.3, 6.0, "JE ZAŽIVA POHŘBENÝ", "POD LAVINOU.", 4.4, 1),
    (6.0, 8.0, "DRÁPY SE LÁMOU.", "TLAPKY KRVÁCÍ.", 7.0, 0),
    (8.0, 11.0, "ARNY", "HRABE DÁL!", 9.0, 0),
    (11.0, 13.2, "BYL NEJMENŠÍ", "Z PĚTI KOŤAT.", 12.0, 1),
    (13.2, 16.0, "„MOC MALÝ,“ ŘÍKALI.", "ON SI HO STEJNĚ VZAL.", 14.4, 1),
    (16.0, 17.3, "DOSTANE HO", "VEN!", 16.5, 0),
    (17.3, 20.3, "O DVA ROKY POZDĚJI", "SE TO STANE ZNOVU.", 18.8, 0),
    (20.3, 23.2, "ČTYŘI MUŽI JSOU ZASYPANÍ.", "I ARNY.", 22.0, 0),
    (23.2, 26.0, "TMA. ZIMA.", "TICHO.", 24.6, 0),
    (26.0, 28.0, "PÁN TO VZDÁVÁ.", "", 0, 0),
    (28.0, 30.2, "ARNY", "NE!", 28.5, 0),
    (30.2, 33.2, "VYHRABE HO", "ZNOVU!", 31.2, 2),
    (33.2, 37.0, "PAK BĚŽÍ", "K DALŠÍMU MUŽI|A HRABE.", 34.2, 0),
    (37.0, 41.0, "A PAK", "K DALŠÍMU|A HRABE.", 38.0, 0),
    (41.0, 45.0, "STIHNE TO", "VČAS?", 42.2, 0),
    (45.0, 47.0, "VŠICHNI ČTYŘI", "ŽIJÍ!", 46.0, 0),
    (47.0, 50.0, "„MOC MALÝ,“", "ŘÍKALI.", 48.2, 0),
    (50.0, 54.0, "DNES MÁ", "VLASTNÍ SOCHU.", 51.4, 0),
    (54.0, 56.0, "VZAL SI", "TOHO NEJMENŠÍHO.", 54.8, 0),
    (56.0, KONEC, "A TEN HO ZACHRÁNIL", "DVAKRÁT.", 57.0, 0)]


def zaber(t):
    """Jméno záběru, čas od jeho začátku a jeho délka."""
    for n, a, b in ZABERY:
        if a <= t + 1e-6 < b:
            return n, t - a, b - a
    n, a, b = ZABERY[-1]
    return n, t - a, b - a


assert all(b - a >= .8 for _, a, b in ZABERY) and ZABERY[-1][2] == KONEC
assert all(a < b and (not z or a < c < b) and (b - (c if z else a)) >= .3 * len((z or x).replace("|", " ").split()) for a, b, x, z, c, _ in TITULKY)
assert all(abs(p[1] - q[0]) < 1e-6 for p, q in zip(TITULKY, TITULKY[1:]))
