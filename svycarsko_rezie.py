"""Časový plán filmu „What if you were born in Switzerland, 1930?“ (60 s): záběry, vzhled každého z nich a texty v obraze. Čte ho Blender, kreslič, skladač i zvuk."""
KRESEB = 12                                                    # kreseb za vteřinu („na dvojky“), film běží 24 obrázků za vteřinu
SIR, VYS = 1116, 1984                                          # kresba má kolem dokola rezervu na jemný pohyb kamery mezi kresbami

# jméno: (od, do, vzhled)      vzhled: expo, tma, sytost, mlha (od, do, síla, barva), nebe, snih (hustota), vitr
ZAB = {
    "01": (0.00, 3.28, dict(expo=1.9, nebe="soumrak", snih=.55, mlha=(16, 150, .62, (.235, .262, .262)))),
    "02": (3.28, 5.80, dict(expo=1.9, nebe="soumrak", snih=.45, mlha=(16, 150, .62, (.235, .262, .262)))),
    "03": (5.80, 8.50, dict(expo=2.0, nebe="modro")),
    "04": (8.50, 11.10, dict(expo=3.1, nebe="rano", snih=.35)),
    "05": (11.10, 13.90, dict(expo=1.9, nebe="soumrak", snih=.45, mlha=(12, 120, .62, (.235, .262, .262)))),
    "06": (13.90, 17.10, dict(expo=1.9, nebe="soumrak", snih=.35, mlha=(9, 90, .70, (.200, .225, .225)))),
    "07": (17.10, 18.10, dict(expo=1.9, nebe="soumrak", snih=.35, mlha=(9, 90, .70, (.200, .225, .225)))),
    "08": (18.10, 21.10, dict(expo=2.1, nebe="zapad", snih=.35, mlha=(20, 260, .60, (.330, .300, .260)))),
    "09": (21.10, 25.07, dict(expo=2.0, nebe="noc")),
    "10": (25.07, 27.60, dict(expo=1.9, nebe="noc")),
    "11": (27.60, 29.75, dict(expo=2.2, nebe="zapad", mlha=(14, 200, .55, (.360, .290, .220)))),
    "12": (29.75, 32.30, dict(expo=1.9, nebe="noc")),
    "13": (32.30, 34.25, dict(expo=2.1, nebe="noc", otoc=(27, 15), snih=.8, mlha=(6, 30, .78, (.205, .250, .262)))),
    "14": (34.25, 37.86, dict(expo=2.4, nebe="noc", otoc=(27, 12), snih=.8, mlha=(6, 30, .72, (.205, .250, .262)))),
    "15": (37.86, 40.12, dict(expo=2.0, nebe="noc", otoc=(27, 12), snih=.6, mlha=(4, 24, .80, (.205, .250, .262)))),
    "16": (40.12, 42.75, dict(expo=2.0, nebe="noc", otoc=(27, 12), snih=.4, mlha=(7, 34, .70, (.205, .250, .262)))),
    "17": (42.75, 45.10, dict(expo=1.7, nebe="noc", snih=.5)),
    "18": (45.10, 48.15, dict(presah=True, expo=1.9, nebe="soumrak", snih=.5, mlha=(9, 120, .80, (.260, .285, .280)))),
    "19": (48.15, 51.45, dict(expo=2.0, nebe="modro")),
    "20": (51.45, 53.55, dict(expo=1.9, nebe="den", mlha=(24, 260, .50, (.520, .545, .530)))),
    "21": (53.55, 56.55, dict(expo=1.9, nebe="den")),
    "22": (56.55, 60.00, dict(expo=1.9, nebe="den")),
}
