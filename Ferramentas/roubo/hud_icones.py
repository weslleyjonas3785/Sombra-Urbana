# -*- coding: utf-8 -*-
"""desenha hud_icones.png (fora da Unreal, sons/ambiente/Scripts/python.exe): 1024 x 512, icones da tela do jogo. 3h_roda.py traz para /Game/Roubo/Fx/T_Hud.
Quadros de 128 (8 por linha): 0 coracao  1 gota  2 raio  3 talher  4 sol  5 lua  6 nuvem de chuva  7 pino  8 painel (cantos de 32)  9 faixa da bussola  10 seta da bussola  11 balas  12 touca
Embaixo, quadros de 256: pistola, escopeta, fuzil (silhuetas tiradas de fotos.png)."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); Q = 512; T = Image.new('RGBA', (1024, 512), (255, 255, 255, 0)); W = (255, 255, 255, 255)


def novo(cor=(255, 255, 255)): im = Image.new('RGBA', (Q, Q), cor + (0,)); return im, ImageDraw.Draw(im)
def bota(k, im): T.paste(im.resize((128, 128), Image.LANCZOS), (k % 8 * 128, k // 8 * 128))


C = (240, 34, 40); im, d = novo(C); pts = []
for i in range(200): t = i / 200 * 2 * math.pi; pts.append((256 + 13.2 * 16 * math.sin(t) ** 3, 240 - 13.2 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
d.polygon(pts, fill=C + (255,)); bota(0, im)
C = (40, 150, 245); im, d = novo(C); d.ellipse((116, 190, 396, 470), fill=C + (255,)); d.polygon([(256, 36), (133, 262), (379, 262)], fill=C + (255,)); d.arc((160, 236, 350, 426), 95, 165, fill=(190, 225, 255, 255), width=24); bota(1, im)
C = (255, 184, 20); im, d = novo(C); d.polygon([(310, 30), (110, 290), (240, 290), (196, 482), (402, 206), (268, 206)], fill=C + (255,)); bota(2, im)
im, d = novo(C); [d.rounded_rectangle((104 + k * 46, 40, 126 + k * 46, 190), 10, fill=C + (255,)) for k in range(3)]; d.rounded_rectangle((104, 150, 218, 230), 34, fill=C + (255,)); d.rounded_rectangle((140, 200, 182, 474), 20, fill=C + (255,)); d.pieslice((290, 40, 430, 420), 90, 270, fill=C + (255,)); d.rounded_rectangle((330, 40, 372, 474), 18, fill=C + (255,)); bota(3, im)
im, d = novo(C); d.ellipse((156, 156, 356, 356), fill=C + (255,))
for k in range(8): a = k * math.pi / 4; d.line([(256 + 140 * math.cos(a), 256 + 140 * math.sin(a)), (256 + 216 * math.cos(a), 256 + 216 * math.sin(a))], fill=C + (255,), width=34)
bota(4, im)
C = (214, 226, 255); im, d = novo(C); d.ellipse((76, 66, 436, 426), fill=C + (255,)); m = Image.new('L', (Q, Q), 0); ImageDraw.Draw(m).ellipse((196, 20, 516, 340), fill=255); im.paste(C + (0,), (0, 0), m); bota(5, im)
C = (225, 232, 240); im, d = novo(C); d.ellipse((60, 170, 220, 330), fill=C + (255,)); d.ellipse((140, 80, 350, 290), fill=C + (255,)); d.ellipse((290, 150, 460, 330), fill=C + (255,)); d.rounded_rectangle((120, 230, 390, 330), 40, fill=C + (255,)); [d.line([(x, 366), (x - 34, 450)], fill=(60, 160, 250, 255), width=28) for x in (170, 270, 370)]; bota(6, im)
im, d = novo(); d.ellipse((116, 40, 396, 320), fill=W); d.polygon([(136, 246), (376, 246), (256, 480)], fill=W); m = Image.new('L', (Q, Q), 0); ImageDraw.Draw(m).ellipse((196, 120, 316, 240), fill=255); im.paste((255, 255, 255, 0), (0, 0), m); bota(7, im)
im, d = novo(); d.rounded_rectangle((0, 0, 511, 511), 120, fill=W); bota(8, im)
f = Image.new('RGBA', (128, 128), (255, 255, 255, 0)); [f.putpixel((x, y), (255, 255, 255, round(255 * min(1, min(x, 127 - x) / 30)))) for x in range(128) for y in range(128)]; T.paste(f, (128, 128))
im, d = novo((20, 20, 20)); d.polygon([(20, 60), (492, 60), (256, 460)], fill=(20, 20, 20, 255)); m = Image.new('L', (Q, Q), 0); ImageDraw.Draw(m).polygon([(82, 96), (430, 96), (256, 394)], fill=255); im.paste(W, (0, 0), m); bota(10, im)
im, d = novo(); [(d.pieslice((x, 60, x + 96, 280), 180, 360, fill=W), d.rectangle((x, 180, x + 96, 400), fill=W), d.rounded_rectangle((x - 8, 424, x + 104, 462), 8, fill=W)) for x in (66, 208, 350)]; bota(11, im)
im, d = novo(); d.rounded_rectangle((106, 40, 406, 480), 146, fill=W); m = Image.new('L', (Q, Q), 0); e = ImageDraw.Draw(m); e.rounded_rectangle((146, 190, 366, 262), 34, fill=255); e.rounded_rectangle((206, 350, 306, 384), 17, fill=255); im.paste((255, 255, 255, 0), (0, 0), m); bota(12, im)
F = Image.open(os.path.join(A, 'fotos.png')).convert('RGBA')
for k, (q, giro) in ((1, (24, 14)), (2, (25, 3))):
    a = F.crop((q % 8 * 256, q // 8 * 256, q % 8 * 256 + 256, q // 8 * 256 + 256)).getchannel('A').resize((1024, 1024), Image.LANCZOS).rotate(giro, Image.BICUBIC); a = a.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 0 if v < 100 else 255 if v > 156 else round((v - 100) * 255 / 56)); a = a.crop(a.getbbox()); s = min(244 / a.width, 200 / a.height); a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS)
    a = a.transpose(Image.FLIP_LEFT_RIGHT); im = Image.new('L', (256, 256), 0); im.paste(a, ((256 - a.width) // 2, (256 - a.height) // 2)); b = Image.new('RGBA', (256, 256), W); b.putalpha(im); T.paste(b, (k * 256, 256))
im = Image.new('L', (1024, 1024), 0); d = ImageDraw.Draw(im)                     # pistola, cano para a direita
d.rounded_rectangle((190, 330, 850, 458), 18, fill=255); d.rectangle((214, 306, 252, 340), fill=255); d.rectangle((790, 310, 820, 340), fill=255); d.polygon([(200, 470), (800, 470), (800, 520), (560, 540), (440, 540), (392, 780), (206, 780), (262, 540), (200, 500)], fill=255); d.line([(560, 530), (548, 620), (500, 640), (424, 636)], fill=255, width=22, joint='curve'); d.line([(498, 536), (484, 590)], fill=255, width=20); [d.line([(250 + 30 * q, 352), (250 + 30 * q, 436)], fill=0, width=9) for q in range(4)]; d.rectangle((470, 350, 600, 384), fill=0)
b = Image.new('RGBA', (256, 256), W); b.putalpha(im.resize((256, 256), Image.LANCZOS)); T.paste(b, (0, 256))
T.save(os.path.join(A, 'hud_icones.png'))
