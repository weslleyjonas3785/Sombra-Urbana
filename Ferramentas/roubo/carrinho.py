# -*- coding: utf-8 -*-
"""desenha carrinho.png (fora da Unreal, sons/ambiente/Scripts/python.exe): carro visto de cima, para mostrar no mapa onde o jogador deixou o carro."""
import os
from PIL import Image, ImageDraw, ImageFilter
S = 1024; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = lambda a, b, c, e, r, cor: d.rounded_rectangle((a, b, c, e), r, fill=cor)
m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((24, 24, 1000, 1000), fill=200); im.paste((0, 0, 0, 255), (0, 0), m.filter(ImageFilter.GaussianBlur(10)))
d.ellipse((56, 56, 968, 968), fill=(255, 255, 255, 255)); d.ellipse((98, 98, 926, 926), fill=(18, 24, 34, 255))
for y in (300, 640):                                  # rodas
    R(318, y, 372, y + 120, 20, (120, 130, 140, 255)); R(652, y, 706, y + 120, 20, (120, 130, 140, 255))
R(346, 196, 678, 828, 110, (255, 196, 20, 255)); R(392, 352, 632, 468, 40, (24, 34, 48, 255)); R(400, 668, 624, 742, 34, (24, 34, 48, 255)); R(404, 484, 620, 652, 34, (255, 222, 110, 255))
for x in (376, 588): R(x, 214, x + 60, 250, 16, (255, 255, 240, 255)); R(x, 782, x + 60, 812, 14, (220, 30, 30, 255))
im.resize((128, 128), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carrinho.png'))