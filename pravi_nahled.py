"""Náhledový obrázek filmu „Víš, co je dnes největší problém?“: blender -b --factory-startup -P pravi_nahled.py -- [procenta] [vzorky]; pak python3 pravi_nahled.py [film.mp4 výstup.mp4] dopíše nadpis a vloží náhled jako první snímek filmu."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOTO, VEN = HERE + "/pravi_out/nahled_foto.png", HERE + "/nejvetsi_problem_NAHLED.jpg"
sys.path.insert(0, HERE)


def vyfot(proc, vz):
    import pravi_scena as R
    globals().update({k: v for k, v in vars(R).items() if k not in globals()})      # FOTO má i scéna, nesmí přepsat naši
    nastav(9.0)                                                # „chtějí lásku“: ustlaná postel, lampa svítí
    svit(1, P=(.05, -3.5, .80))
    L_stin.data.energy = 104
    for n in ("Hodiny", "Ruc_h", "Ruc_m", "Pl_rallye", "Pl_rallyeBRNO", "Pl_rallyeRALLYE"):
        bpy.data.objects[n].hide_render = True                 # čistá zeď pro stín
    # Jarpos s úsměvem nabízí na dlaních celé srdce
    oko, sr, hc = (.02, -2.75, 1.22), .33, V((-.20, -1.32, 1.24))
    dl = -.5 * sr - .02
    J.poza(**sed(.10, bend=8, look=V(oko), tilt=7, L=hc + V((.15, .13, dl)), R=hc + V((-.15, .13, dl)), Ld=(-.55, -.85, .12), Rd=(.55, -.85, .12), Lp=(-.15, 0, 1), Rp=(.15, 0, 1), pest=(22, 22), Lpole=(.8, .4, -.7), Rpole=(-.8, .4, -.7)),
           Usmev=1., OboNahoru=.75, Mrk=.05)
    dej(srdce, hc, Rz(-16) @ Rx(-8), sr)
    # jeho stín to samé srdce láme: dvojník stojí vpravo, hlavu má z profilu a půlky drží přesně nad červeným srdcem
    st_srdce.hide_render = True
    sh, sg, sc_ = .53, .035, V((-.18, -1.02, 1.59))
    do_stinu(S, sed(.38, hip=(.38, -.86, .86), yaw=-20, pitch=2, bend=4, hlava=(-62, -4), ramena=6, L=sc_ + V((.22, 0, -.26)), R=sc_ + V((-.17, 0, -.27)), Ld=(-.45, 0, 1), Rd=(-.6, 0, .9), pest=(70, 70), Lpole=(.3, 0, -1), Rpole=(-.3, 0, -1)))
    pulky(0, sc_, I3, sg, sh, st=True)
    prisvit((.5, -3.6, 1.7), (-.05, -1.0, 1.15), 22)
    kamera(oko, (-.03, 0, 1.60), 54)
    sc.render.resolution_percentage, sc.cycles.samples = proc, vz
    sc.render.filepath = FOTO
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        a = sys.argv[sys.argv.index("--") + 1:]
        sys.argv = [sys.argv[0], "--", "nic"]
        vyfot(int(a[0]) if a else 100, int(a[1]) if len(a) > 1 else 48)
    else:
        from salat_nahled import text
        text(FOTO, VEN, (("TVŮJ STÍN", 60, "#FFFFFF"), ("NELŽE", 262, "#FFD23F")))
        if len(sys.argv) > 2:
            from zvuk_jadro import obrazek_na_zacatek
            obrazek_na_zacatek(sys.argv[1], VEN, sys.argv[2], 60.03, 20)
