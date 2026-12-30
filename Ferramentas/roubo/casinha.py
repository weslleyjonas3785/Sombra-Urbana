# -*- coding: utf-8 -*-
"""desenha casinha.png (T_Casinha; fora da Unreal, sons/ambiente/Scripts/python.exe): casa verde-limao com borda branca e preta, que marca no mapa as casas do jogador. Depois: 3h_roda.py com SO=T_Casinha."""
import os
from PIL import Image, ImageDraw, ImageFilter
T = 512; m = Image.new('L', (T, T), 0); d = ImageDraw.Draw(m)
d.polygon([(256, 70), (450, 250), (62, 250)], fill=255); d.rectangle((112, 240, 400, 430), fill=255); d.rectangle((345, 95, 392, 220), fill=255)
g = lambda n: m.filter(ImageFilter.MaxFilter(n)); im = Image.new('RGBA', (T, T), (0, 0, 0, 0))
im.paste((8, 10, 12, 255), (0, 0), g(83)); im.paste((255, 255, 255, 255), (0, 0), g(47)); im.paste((120, 255, 0, 255), (0, 0), m)
d = ImageDraw.Draw(im); d.rectangle((222, 310, 290, 430), fill=(20, 60, 0, 255)); d.line([(62, 250), (450, 250)], fill=(50, 130, 0, 255), width=14)
im.resize((128, 128), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'casinha.png'))