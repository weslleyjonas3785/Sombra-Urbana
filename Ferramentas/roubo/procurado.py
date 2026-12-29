# -*- coding: utf-8 -*-
"""Letreiro PROCURADO (roubo/procurado.png, T_Procurado, 1024 x 1024). Uso: python procurado.py  e depois 3h_roda.py (SO=T_Procurado). Quem desenha e hud.bp (Letreiro).
Faixas de 256: 0 placa sem texto; 1 luz vermelha acesa; 2 luz azul acesa; 3 os textos (pt, en, es), 85 cada."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
A = os.path.dirname(os.path.abspath(__file__)); W, H = 2800, 700; O = lambda ps: [(x * 1.85 + 105, y * 1.85 - 8) for x, y in ps]      # pontos medidos na imagem do usuario (1400 x 400)
novo = lambda: Image.new('RGBA', (W, H), (0, 0, 0, 0)); VM, AZ = np.array([255, 52, 62]), np.array([64, 150, 255])


def mistura(escuro=1.0):
    """cor que vai do vermelho (esquerda) ao azul (direita)"""
    t = np.clip((np.arange(W) / W - .34) / .36, 0, 1)[None, :, None]; c = (VM * (1 - t) + AZ * t) * escuro; return np.repeat(c, H, 0)


def pinta(masc, cor, a=1.0): m = np.asarray(masc).astype(float) * a; return Image.fromarray(np.dstack([np.broadcast_to(cor, (H, W, 3)), m]).clip(0, 255).astype('uint8'), 'RGBA')
def poli(ps): m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(O(ps), fill=255); return m
def linha(ps, w): m = Image.new('L', (W, H), 0); q = O(ps); ImageDraw.Draw(m).line(q + q[:2], fill=255, width=w, joint='curve'); return m
def brilho(m, r): return m.filter(ImageFilter.GaussianBlur(r))


FORA = [(152, 80), (1302, 80), (1334, 112), (1240, 326), (352, 326), (330, 350), (98, 350), (58, 292)]; DENTRO = [(166, 98), (1296, 98), (1316, 118), (1230, 306), (354, 306), (336, 322), (106, 322), (78, 286)]
BARRA = [(892, 52), (1268, 52), (1288, 96), (862, 96)]; base = novo()
base.alpha_composite(pinta(brilho(linha(FORA, 26), 26), mistura(), .55)); base.alpha_composite(pinta(poli(FORA), mistura(.26), .96))
y = np.linspace(0, 1, H)[:, None, None]; base.alpha_composite(pinta(poli(DENTRO), mistura(.30) * (1.25 - .7 * y) + 4, .97)); base.alpha_composite(pinta(linha(FORA, 7), mistura() * .55 + 115)); base.alpha_composite(pinta(linha(DENTRO, 5), mistura() * .8 + 40, .9))
for x0, y0, c in ((300, 78, 1), (340, 334, 1)):
    for k in range(6): q = x0 + k * 42; base.alpha_composite(pinta(poli([(q + 18, y0), (q + 42, y0), (q + 24, y0 + 22), (q, y0 + 22)]), VM + 20, .75))
for k in range(3): q = 1048 + k * 58; base.alpha_composite(pinta(poli([(q + 46, 166), (q + 78, 166), (q + 34, 248), (q, 248)]), np.array([120, 160, 230]), .38))
base.alpha_composite(pinta(poli(BARRA), mistura(.35), 1)); base.alpha_composite(pinta(linha(BARRA, 6), mistura() * .7 + 60))
for k in range(19): q = 898 + k * 19.6; base.alpha_composite(pinta(poli([(q, 63), (q + 14, 63), (q + 14, 80), (q, 80)]), (VM if k < 9 else AZ) * .62, .95))
# escudo com estrela
ES = [(250, 126), (268, 138), (290, 134), (304, 142), (318, 152), (312, 176), (318, 210), (308, 244), (284, 268), (250, 286), (216, 268), (192, 244), (182, 210), (188, 176), (182, 152), (196, 142), (210, 134), (232, 138)]
cx, cy = 250, 205; menor = lambda f: [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in ES]; grad = np.array([255, 255, 255]) * (1 - y * .0) - np.array([0, 90, 84]) * np.clip((y - .3) * 1.5, 0, 1)
base.alpha_composite(pinta(poli(ES), np.array([255, 236, 236]))); base.alpha_composite(pinta(poli(menor(.90)), np.array([70, 8, 16]))); base.alpha_composite(pinta(poli(menor(.80)), grad))
base.alpha_composite(pinta(poli([(cx + (40 if k % 2 == 0 else 16) * np.sin(k * np.pi / 5), cy + 2 - (40 if k % 2 == 0 else 16) * np.cos(k * np.pi / 5)) for k in range(10)]), np.array([66, 8, 16])))


def luz(cor, x, lado):
    """o que acende: lampada, contorno daquele lado e o clarao em volta"""
    im = novo(); m = linha(FORA, 14); g = np.asarray(m).astype(float); u = np.arange(W)[None, :] / W; g = Image.fromarray((g * (np.clip((.62 - u) / .4, 0, 1) if lado < 0 else np.clip((u - .38) / .4, 0, 1))).astype('uint8'))
    im.alpha_composite(pinta(brilho(g, 44), cor, 1.0)); im.alpha_composite(pinta(brilho(g, 12), cor, 1.0)); im.alpha_composite(pinta(g, cor * .5 + 128, .95)); e = Image.new('L', (W, H), 0); d = ImageDraw.Draw(e); X, Y = O([(x, 72)])[0]
    d.ellipse((X - 170, Y - 46, X + 170, Y + 46), fill=235); im.alpha_composite(pinta(brilho(e, 26), cor)); e = Image.new('L', (W, H), 0); ImageDraw.Draw(e).ellipse((X - 62, Y - 32, X + 62, Y + 32), fill=255); im.alpha_composite(pinta(brilho(e, 13), cor * .25 + 191)); return im


vm, az = luz(VM, 1008, -1), luz(AZ, 1156, 1); T = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); peq = lambda i: i.resize((1024, 256), Image.LANCZOS)
for k, i in enumerate((base, vm, az)): T.paste(peq(i), (0, 256 * k))
F = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', 82); F.set_variation_by_name('Bold SemiCondensed')
for k, p in enumerate(('PROCURADO', 'WANTED', 'BUSCADO')):
    m = Image.new('L', (560, 85), 0); d = ImageDraw.Draw(m); d.text((4, 42), p, font=F, fill=255, anchor='lm'); u = np.linspace(0, 1, 560)[None, :, None]; c = np.repeat(np.array([255, 226, 226]) * (1 - u) + np.array([222, 236, 255]) * u, 85, 0); T.paste(Image.fromarray(np.dstack([c, np.asarray(m)]).astype('uint8'), 'RGBA'), (0, 768 + 85 * k)); print(p, m.getbbox())
T.save(os.path.join(A, 'procurado.png'))
if os.environ.get('PREVIA'):
    P = Image.new('RGBA', (2048, 768), (120, 150, 180, 255))
    for k, on in enumerate(((), (vm,), (az,), (vm, az))):
        x, y_ = k % 2 * 1024, k // 2 * 300 + 40; P.alpha_composite(peq(base), (x, y_)); [P.alpha_composite(peq(i), (x, y_)) for i in on]; P.alpha_composite(T.crop((0, 768, 560, 853)), (x + 290, y_ + 94))
    P.convert('RGB').save(os.environ['PREVIA'])