# -*- coding: utf-8 -*-
"""Desenha os 10 itens raros (roubo/raros.png, 1024 x 1024, 4 x 4, na ordem de RAROS em casas32.py). Depois: SO=T_Raros, 3h_roda.py. Usado em FotoR (hud.bp)."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); N = 1024; OU, OE, OC = (236, 188, 72), (150, 104, 30), (255, 232, 150); FT = 'D:/unreal/UE_5.8/Engine/Content/Slate/Fonts/Roboto-Black.ttf'
F = Image.new('RGBA', (N, N), (0, 0, 0, 0))
def grad(im, forca=70):      # luz de cima para baixo e brilho na diagonal
    g = Image.linear_gradient('L').resize(im.size).point(lambda v: 255 - v); br = Image.new('RGBA', im.size, (255, 255, 255, 0)); br.putalpha(g.point(lambda v: v * forca // 255)); br.putalpha(Image.composite(br.getchannel('A'), Image.new('L', im.size, 0), im.getchannel('A').point(lambda v: 255 if v > 128 else 0))); im.alpha_composite(br); return im
for k in range(10):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = lambda x, y, r, cor, o=None, w=0: d.ellipse((x - r, y - r, x + r, y + r), fill=cor, outline=o, width=w); q = lambda a, b, x, y, cor, r=20, o=None, w=0: d.rounded_rectangle((a, b, x, y), r, fill=cor, outline=o, width=w); m = N // 2
    if k == 0:
        c(m, 150, 80, None, OU, 34); q(m - 50, 190, m + 50, 270, OE); c(m, 590, 350, OU, OE, 18); c(m, 590, 285, (250, 246, 232), OE, 10)
        for i in range(12): a = math.radians(30 * i); d.line((m + 235 * math.sin(a), 590 - 235 * math.cos(a), m + 268 * math.sin(a), 590 - 268 * math.cos(a)), fill=(30, 26, 20), width=20 if i % 3 == 0 else 10)
        for a, l, w in ((350, 150, 26), (240, 215, 16)): a = math.radians(a); d.line((m, 590, m + l * math.sin(a), 590 - l * math.cos(a)), fill=(30, 26, 20), width=w)
        c(m, 590, 26, (30, 26, 20))
    elif k == 1:
        q(150, 60, 874, 964, OU, 30, OE, 16); q(230, 140, 794, 884, (40, 58, 74), 6); d.ellipse((290, 620, 734, 1100), fill=(132, 26, 44)); d.rectangle((230, 884, 794, 950), fill=OU); q(450, 520, 574, 700, (226, 184, 154), 40); d.ellipse((372, 210, 652, 560), fill=(64, 34, 24)); d.ellipse((410, 280, 614, 580), fill=(238, 200, 170))
        for x in (465, 559): c(x, 420, 14, (40, 26, 20))
        d.arc((470, 450, 554, 520), 20, 160, fill=(170, 50, 60), width=12); [c(430 + 41 * i, 690 + 18 * (2 - abs(2 - i)), 17, (250, 250, 240)) for i in range(5)]; im.paste((0, 0, 0, 0), (0, 960, N, N)); d.rectangle((180, 890, 844, 950), fill=OU)
    elif k == 2:
        q(190, 90, 834, 950, OU, 50, OE, 18); q(270, 180, 754, 640, (28, 30, 60), 24); d.polygon(((512, 230), (690, 420), (610, 420), (610, 590), (414, 590), (414, 420), (334, 420)), fill=(255, 120, 40)); q(300, 700, 724, 800, OE, 16); [q(270 + 84 * i, 860, 320 + 84 * i, 950, OE, 6) for i in range(6)]
    elif k == 3:
        c(m, m, 450, OU, OE, 14); [c(m, m, r, None, OE, 4) for r in range(190, 440, 26)]; c(m, m, 160, (150, 24, 40)); c(m, m, 34, (20, 18, 24))
        for a in (-60, 120): d.pieslice((72, 72, 952, 952), a, a + 26, fill=(255, 240, 180, 255)); 
        c(m, m, 160, (150, 24, 40)); c(m, m, 34, (20, 18, 24))
    elif k == 4:
        q(180, 90, 860, 940, (250, 244, 228), 30); q(150, 70, 820, 920, (176, 40, 62), 36, (110, 20, 36), 14); q(260, 230, 710, 480, (252, 244, 226), 20); fo = ImageFont.truetype(FT, 96); d.text((485, 355), 'RECEITAS', font=ImageFont.truetype(FT, 86), fill=(120, 30, 46), anchor='mm'); q(390, 640, 580, 770, (250, 214, 160), 20); d.pieslice((360, 540, 610, 760), 180, 360, fill=(255, 130, 150)); c(485, 540, 30, (210, 20, 40))
    elif k == 5:
        c(m, 540, 430, (186, 116, 56), (104, 58, 22), 20); c(m, 540, 340, (244, 238, 220), (104, 58, 22), 10)
        for i, t in enumerate('NLSO'): a = math.radians(90 * i); d.text((m + 270 * math.sin(a), 540 - 270 * math.cos(a)), t, font=ImageFont.truetype(FT, 92), fill=(50, 40, 30), anchor='mm')
        d.polygon(((m + 150, 340), (m + 50, 580), (m - 50, 500)), fill=(206, 34, 34)); d.polygon(((m - 150, 740), (m + 50, 580), (m - 50, 500)), fill=(60, 64, 76)); c(m, 540, 30, OU); q(m - 40, 40, m + 40, 116, (186, 116, 56))
    elif k == 6:
        P = [(m, 930), (90, 400), (290, 170), (734, 170), (934, 400)]; d.polygon(P, fill=(50, 128, 236)); d.polygon(((290, 170), (734, 170), (650, 400), (374, 400)), fill=(170, 220, 255)); d.polygon(((90, 400), (290, 170), (374, 400)), fill=(100, 176, 250)); d.polygon(((934, 400), (734, 170), (650, 400)), fill=(72, 150, 244)); d.polygon(((374, 400), (650, 400), (m, 930)), fill=(110, 190, 255)); d.polygon(((90, 400), (374, 400), (m, 930)), fill=(40, 104, 214)); d.line(P + [P[0]], fill=(220, 240, 255), width=10)
    elif k == 7:
        c(m, m, 440, (196, 140, 72), (110, 70, 28), 22); c(m, m, 366, None, (110, 70, 28), 10); d.polygon(((330, 420), (400, 520), (450, 380), (512, 500), (574, 380), (624, 520), (694, 420), (660, 640), (364, 640)), fill=(110, 70, 28)); q(364, 660, 660, 710, (110, 70, 28), 8); d.text((m, 795), '1822', font=ImageFont.truetype(FT, 110), fill=(110, 70, 28), anchor='mm'); d.text((m, 262), 'IMPÉRIO', font=ImageFont.truetype(FT, 80), fill=(110, 70, 28), anchor='mm')
    elif k == 8:
        d.ellipse((200, 80, 824, 960), fill=(168, 106, 52), outline=(92, 52, 20), width=18); d.rectangle((250, 250, 774, 300), fill=(120, 72, 30)); [d.polygon(((512 + s * 70, 430), (512 + s * 230, 380), (512 + s * 210, 500), (512 + s * 90, 510)), fill=(24, 16, 10)) for s in (-1, 1)]; d.polygon(((512, 430), (580, 690), (444, 690)), fill=(206, 144, 80)); d.ellipse((410, 750, 614, 830), fill=(24, 16, 10)); [d.line((512 + s * 270, 560, 512 + s * 170, 700), fill=(92, 52, 20), width=18) for s in (-1, 1)]
    else:
        q(100, 260, 924, 860, (44, 36, 34), 40, (20, 16, 16), 16); q(380, 160, 644, 280, (150, 154, 160), 20); q(140, 330, 884, 780, (112, 66, 36), 20); c(m, 560, 250, (160, 164, 172), (60, 60, 66), 14); c(m, 560, 180, (26, 28, 36)); c(m, 560, 110, (52, 84, 140)); c(462, 510, 36, (220, 236, 255)); c(810, 380, 40, OU)
    grad(im); sm = Image.new('RGBA', (N, N), (0, 0, 0, 0)); sm.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(22)).point(lambda v: v // 2)); sm.alpha_composite(im); F.alpha_composite(sm.resize((236, 236), Image.LANCZOS), (256 * (k % 4) + 10, 256 * (k // 4) + 10))
F.save(os.path.join(A, 'raros.png')); print('raros.png')