"""Ruční cedulka na lednici pro „Bramborový salát“: python3 salat_textury.py složka_s_písmem → salat_textury/cedulka.png"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salat_textury")
os.makedirs(D, exist_ok=True)
F = lambda v: ImageFont.truetype(os.path.join(sys.argv[1], "PatrickHand-Regular.ttf"), v)
im = Image.new("RGB", (512, 512), "#FFE36B")
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 512, 46), fill="#F2D04E")
for txt, y, v, c in (("SALÁT", 58, 150, "#B3202A"), ("je až na", 206, 92, "#20242E"), ("OBĚD!", 286, 140, "#B3202A"), ("– Marmodl", 424, 66, "#20242E")):
    d.text((256, y), txt, font=F(v), fill=c, anchor="mt", stroke_width=3, stroke_fill=c)
im.save(D + "/cedulka.png")
