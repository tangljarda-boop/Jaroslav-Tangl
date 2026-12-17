"""
Systém pro krátká svislá videa (TikTok / Instagram Reels / YouTube Shorts) – Blender Python (bpy).

Postaví scénu z hotových dílů (postavy + kostry + akce z lowpoly_postavy.py, park z park_scena.py),
nastaví svislou kameru 1080x1920 / 30 fps, uloží projekt .blend, vyrenderuje MP4 (H.264 + AAC)
a vytvoří kontrolní snímek s bezpečnými zónami.

Spuštění:   python video_system.py          (pip balíček bpy)   nebo   blender -b -P video_system.py
Proměnné:   VIDEO_OUT=/cesta  VIDEO_SAMPLES=10  VIDEO_FRAMES=1-5 (jen část)  VIDEO_NO_RENDER=1 (jen projekt + kontrola)

Nová scéna = nová funkce `scene_xyz()` níže: rozmístí postavy, spustí akce (NLA) a nastaví kameru.
Akce postav: Idle, Walk, Wave (muž, žena), Idle, Walk, Jump (kočka) – viz lowpoly_postavy.py.
"""
import math
import os
import subprocess

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("VIDEO_OUT", os.path.join(HERE, "video_out"))
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30

# ---------------------------------------------------------------- 1) díly: postavy + prostředí
os.environ["NO_STAGE"] = "1"
g1 = {"__name__": "postavy"}
exec(compile(open(os.path.join(HERE, "lowpoly_postavy.py")).read(), "lowpoly_postavy.py", "exec"), g1)
os.environ["KEEP_SCENE"] = "1"
g2 = {"__name__": "park"}
exec(compile(open(os.path.join(HERE, "park_scena.py")).read(), "park_scena.py", "exec"), g2)
bpy.data.objects.remove(bpy.data.objects["Kamera"])  # park má vlastní kameru, video používá svislou
scene = bpy.context.scene
man, woman, cat = g1["man_arm"], g1["woman_arm"], g1["cat_arm"]


# ---------------------------------------------------------------- 2) pomocníci
def play(arm, track, start, length, scale=1.0, blend_in=0):
    """Spustí akci (NLA stopu) od snímku `start` po dobu `length` snímků; ostatní akce zůstanou vypnuté."""
    tr = arm.animation_data.nla_tracks[track]
    tr.mute = False
    st = tr.strips[0]
    st.scale = scale
    st.repeat = max(1.0, length / ((st.action_frame_end - st.action_frame_start) * scale))
    st.frame_start_ui = start
    st.blend_in = blend_in
    print("NLA", arm.name, track, st.frame_start, st.frame_end, st.repeat)
    st.extrapolation = "NOTHING" if start > 1 else "HOLD"


def keys(obj, path, items, interp="LINEAR"):
    """Klíčuje vlastnost objektu {snímek: hodnota}; interpolace se bere z uživatelských předvoleb."""
    ed = bpy.context.preferences.edit
    old, ed.keyframe_new_interpolation_type = ed.keyframe_new_interpolation_type, interp
    for f, v in items.items():
        setattr(obj, path, v)
        obj.keyframe_insert(path, frame=f)
    ed.keyframe_new_interpolation_type = old


def vertical_camera(lens=24):
    cam = bpy.data.objects.new("Kamera_9x16", bpy.data.cameras.new("Kamera_9x16"))
    cam.data.sensor_fit, cam.data.sensor_height, cam.data.lens = "VERTICAL", 24, lens
    bpy.data.collections["Camera"].objects.link(cam)
    scene.camera = cam
    return cam


def look_at(cam, target):
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"


# ---------------------------------------------------------------- 3) scéna: procházka k fontáně a zamávání
def scene_walk(end=156):
    walk_end, z0 = 105, .08                      # nášlapná výška cesty
    speed = 2.0                                  # m/s (krok postavy ~1,7 m na cyklus)
    y0, y1 = -5.0, -5.0 - speed * walk_end / FPS
    for arm, x, s in ((woman, -.55, 1.0), (man, .6, 1.0), (cat, 0.0, .2)):
        ya = y0 - (2.2 if arm is cat else 0)
        arm.location = (x, ya, z0)
        keys(arm, "location", {1: (x, ya, z0), walk_end: (x, ya - (y0 - y1), z0), end: (x, ya - (y0 - y1), z0)})
        play(arm, "Walk", 1, walk_end + 1, scale=s)
    for arm in (man, woman):                      # zastaví se a zamává na kameru
        play(arm, "Wave", walk_end - 8, 48, blend_in=8)
    play(cat, "Idle", walk_end - 8, 60, blend_in=8)

    # kamera: couvá před postavami, nízký záběr stoupá nahoru (jeřáb), na konci pomalý nájezd
    tgt = bpy.data.objects.new("Cil_kamery", None)
    bpy.data.collections["Camera"].objects.link(tgt)
    keys(tgt, "location", {1: (0, y0, 1.0), walk_end: (0, y1, 1.0), end: (0, y1, 1.0)})
    cam = vertical_camera()
    keys(cam, "location", {1: (-.45, y0 - 4.4, .5), walk_end: (.9, y1 - 4.6, 1.5), end: (.2, y1 - 3.9, 1.35)}, "BEZIER")
    look_at(cam, tgt)
    scene.frame_start, scene.frame_end = 1, end


scene_walk()

# ---------------------------------------------------------------- 4) formát videa
r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = W, H, 100, FPS
r.engine = "CYCLES"                                  # bez GPU funguje jen Cycles na CPU
scene.cycles.device, scene.cycles.samples = "CPU", int(os.environ.get("VIDEO_SAMPLES", 10))
scene.cycles.use_denoising = True
try:  # v Blenderu s ffmpeg se v projektu rovnou nastaví MP4 H.264 + AAC (pip balíček bpy ho nemá)
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.audio_codec = "MPEG4", "H264", "AAC"
    r.ffmpeg.constant_rate_factor, r.ffmpeg.ffmpeg_preset = "HIGH", "GOOD"
    r.filepath = os.path.join(OUT, "video_")
except TypeError:
    r.image_settings.file_format = "PNG"
if os.environ.get("VIDEO_FRAMES"):
    scene.frame_start, scene.frame_end = (int(v) for v in os.environ["VIDEO_FRAMES"].split("-"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "video_projekt.blend"))   # vždy ukládáme projekt

# ---------------------------------------------------------------- 5) kontrola kompozice (bezpečné zóny)
FRAMES = os.path.join(OUT, "snimky")
if not os.environ.get("VIDEO_NO_RENDER"):
    r.image_settings.file_format = "PNG"          # snímky -> MP4 skládá systémový ffmpeg
    os.makedirs(FRAMES, exist_ok=True)
    r.filepath = os.path.join(FRAMES, "")
    mid = (scene.frame_start + scene.frame_end) // 2
    bpy.ops.render.render(animation=True)
    try:
        from PIL import Image, ImageDraw
        im = Image.open(os.path.join(FRAMES, "%04d.png" % mid)).convert("RGBA")
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for box in ((0, 0, W, 250), (0, H - 480, W, H), (W - 140, 250, W, H - 480)):  # horní lišta, titulky/popis, tlačítka
            d.rectangle(box, fill=(255, 0, 0, 70))
        Image.alpha_composite(im, ov).convert("RGB").save(os.path.join(OUT, "kontrola_bezpecne_zony.png"))
    except ImportError:
        print("Pillow není k dispozici – kontrola se zónami přeskočena")
    # ------------------------------------------------------------ 6) univerzální MP4 (H.264, yuv420p, AAC)
    # Zvuková stopa je zatím tichá; hudbu/hlas nahradíte druhým vstupem místo anullsrc.
    final = os.path.join(OUT, "video_9x16.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(scene.frame_start),
                    "-i", os.path.join(FRAMES, "%04d.png"), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", final], check=True)
    print("HOTOVO:", final)
