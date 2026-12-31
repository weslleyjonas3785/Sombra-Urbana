# -*- coding: utf-8 -*-
"""Desenha o cartao de credito da mochila (roubo/cartao.png, 512 x 512). Banco inventado e numero falso. Depois: SO=T_Cartao, 3h_roda.py. Usado em Foto (hud.bp)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); L, H = 1560, 984; FT = 'D:/unreal/UE_5.8/Engine/Content/Slate/Fonts/Roboto-%s.ttf'; fo = lambda n, t: ImageFont.truetype(FT % n, t)
y, x = np.mgrid[:H, :L].astype(float); k = np.clip((x / L * .65 + y / H * .35), 0, 1)[..., None]; c = np.array([22, 66, 168.]) * (1 - k) + np.array([92, 34, 150.]) * k
for r, (cx, cy) in ((900, (1500, 1050)), (620, (1500, 1050))): c += (np.hypot(x - cx, y - cy) < r)[..., None] * 16.      # curvas de fundo
c += np.clip(1 - np.abs((x + y * .8) - 1080) / 190, 0, 1)[..., None] * 46      # reflexo
im = Image.fromarray(np.clip(c, 0, 255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(im); W = (245, 247, 252, 255)
def relevo(p, t, f): d.text((p[0] + 5, p[1] + 6), t, font=f, fill=(0, 0, 0, 130)); d.text(p, t, font=f, fill=W)
relevo((96, 70), 'BANCO URBANO', fo('Black', 104))
d.rounded_rectangle((104, 300, 384, 510), 40, fill=(232, 192, 96, 255), outline=(150, 112, 40, 255), width=8)      # chip
for a in ((104, 370, 204, 370), (104, 440, 204, 440), (284, 370, 384, 370), (284, 440, 384, 440), (204, 300, 204, 510), (284, 300, 284, 510)): d.line(a, fill=(150, 112, 40, 255), width=9)
for r in (50, 95, 140): d.arc((440 - r, 405 - r, 440 + r, 405 + r), -42, 42, fill=W, width=20)      # aproximacao
relevo((96, 570), '5067  0000  1234  0000', fo('Bold', 132)); relevo((96, 800), 'CRÉDITO', fo('Bold', 100)); relevo((1010, 800), '12/32', fo('Bold', 100))
m = Image.new('L', (L, H), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, L - 1, H - 1), 84, fill=255); im.putalpha(m); ImageDraw.Draw(im).rounded_rectangle((5, 5, L - 6, H - 6), 80, outline=(255, 255, 255, 170), width=12)
T = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); T.alpha_composite(im, ((2048 - L) // 2, (2048 - H) // 2)); T = T.rotate(14, Image.BICUBIC); q = T.getchannel('A').getbbox(); T = T.crop(q); n = 2000 / max(T.size); T = T.resize((round(T.width * n), round(T.height * n)), Image.LANCZOS)
F = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); F.alpha_composite(T, ((2048 - T.width) // 2, (2048 - T.height) // 2)); so = Image.new('RGBA', F.size, (0, 0, 0, 0)); so.putalpha(F.getchannel('A').filter(ImageFilter.GaussianBlur(24)).point(lambda v: v // 2)); so.alpha_composite(F); so.resize((512, 512), Image.LANCZOS).save(os.path.join(A, 'cartao.png')); print('cartao ok')