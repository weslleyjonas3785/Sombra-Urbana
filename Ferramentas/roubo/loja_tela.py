# -*- coding: utf-8 -*-
"""Junta as fotos de 3q_fotos_loja.py em roubo/loja_fotos.png (4096 x 4096: 8 colunas de 512 x 288). Uso: python loja_tela.py <pasta Saved/fotos_loja>
Casa = numero do produto (jogador.bp, PNome); 45 casa, 46 divida do hospital, 47 multa, 50 carrinho do botao Comprar. Quem desenha a tela e hud.bp (LojaT, FotoL).
As municoes, a divida, a multa, o carrinho e as pecas de metal sao desenho; o resto e foto do modelo do jogo."""
import os, sys
import numpy as np, OpenEXR
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import label
A = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1]; W, H = 512, 288; S = 2
# mesmo modelo com outra cor: produto -> (foto, cor que multiplica)
OUTRO = {7: (8, (1, 1, 1)), 10: (33, (1.5, 1.6, 1.9)), 34: (33, (.55, .55, .6)), 48: (18, (1, 1, 1))}
GIRO = {0: -50, 2: -50, 3: -40, 36: -50, 6: 6, 7: 6, 8: 6, 24: -25}; ESPELHA = (6, 7, 8); TETO = {5: .035}      # inclina a foto, vira para o outro lado, limita o brilho do metal


def normais(arq): c = OpenEXR.File(arq).channels(); k = next(iter(c.values())).pixels; return (k[..., :3] if k.ndim == 3 else np.dstack([c[q].pixels for q in 'RGB'])).astype(float)


def foto(n, cor=(1, 1, 1)):
    b = np.array(Image.open('%s/b_%d.png' % (F, n)).convert('RGB')).astype(float) / 255; v = normais('%s/n_%d.exr' % (F, n)); m = np.linalg.norm(v, axis=2)
    q, _ = label((np.abs(v - v[0, 0]).max(2) < .004) & (b.max(2) < .004)); a = (q != q[0, 0]).astype(float); v = v / np.maximum(m, 1e-3)[..., None]
    b = np.minimum(b, TETO.get(n, 1.0))
    if 56 <= n < 74: r = np.array(Image.open('%s/b_%d.png' % (F, 73 if n > 67 else 72)).convert('RGB')).astype(float) / 255; q = 0 if n < 62 else 1 if n < 68 else 2; a = a * np.clip((r[..., q] - np.maximum(r[..., (q + 1) % 3], r[..., (q + 2) % 3]) - .5) * 4, 0, 1)      # so a peca
    luz = .55 + .35 * np.abs(v[..., 2]) + .55 * np.clip(v @ np.array([-.55, -.45, .70]), 0, 1); c = np.clip((b * np.array(cor) + .012) * luz[..., None] * 1.35 + .02, 0, 1) ** (1 / 2.2)
    im = Image.fromarray((np.dstack([c, a]) * 255).round().astype('uint8'), 'RGBA'); cx = im.getchannel('A').getbbox(); return im.crop(cx) if cx else None


def cilindro(w, h, cor, bico=0.0, escuro=.35):
    """peca redonda vista de lado: claro no meio, escuro nas bordas; bico = parte de cima que afina"""
    x = np.linspace(-1, 1, w)[None, :]; y = np.arange(h)[:, None]; hb = max(1, int(h * bico)); r = np.where(y < hb, np.sqrt(np.clip(y / hb, 0, 1)), 1.0); u = np.where(r > 0, x / np.maximum(r, 1e-3), 9)
    luz = escuro + (1 - escuro) * np.sqrt(np.clip(1 - u ** 2, 0, 1)); brilho = np.exp(-((u + .38) / .16) ** 2) * .55; c = np.array(cor)[None, None, :] / 255 * luz[..., None] + brilho[..., None] * .8
    return Image.fromarray((np.dstack([np.clip(c, 0, 1), (np.abs(u) <= 1).astype(float)]) * 255).astype('uint8'), 'RGBA')


OURO, COBRE, VERM = (222, 170, 62), (196, 112, 62), (190, 28, 26)


def bala(w, h, ponta): im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); p = int(h * ponta); im.alpha_composite(cilindro(int(w * .84), p + 4, COBRE, 1.0), (int(w * .08), 0)); im.alpha_composite(cilindro(w, h - p, OURO), (0, p)); im.alpha_composite(cilindro(w, 8, (120, 84, 26)), (0, h - 26)); return im


def cartucho(w, h): im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); im.alpha_composite(cilindro(w - 8, int(h * .78), VERM, .04), (4, 0)); im.alpha_composite(cilindro(w, int(h * .24), OURO), (0, h - int(h * .24))); im.alpha_composite(cilindro(w, 8, (120, 84, 26)), (0, h - 22)); return im


def des(n):
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if n == 42:
        for x, y in ((300, 60), (400, 30), (500, 60), (600, 40)): im.alpha_composite(bala(86, 330, .32), (x, y))
        d.rounded_rectangle((250, 300, 740, 540), 16, fill=(168, 128, 60, 255)); d.rectangle((250, 300, 740, 322), fill=(210, 170, 92, 255)); d.rounded_rectangle((300, 366, 690, 486), 10, fill=(92, 58, 24, 255)); d.rounded_rectangle((316, 382, 674, 470), 8, outline=(214, 176, 100, 255), width=6)
    elif n == 43:
        for x, y, g in ((300, 40, 0), (520, 70, 0)): im.alpha_composite(cartucho(180, 470), (x, y))
    elif n == 44:
        for x, y in ((330, 40), (460, 10), (590, 40)): im.alpha_composite(bala(104, 520, .34), (x, y))
    elif n == 9:
        im.alpha_composite(bala(96, 420, .3), (250, 130)); im.alpha_composite(cartucho(160, 430), (420, 120)); im.alpha_composite(bala(100, 520, .34), (650, 30))
    elif n == 4:
        import math
        for cx, cy, r, c in ((400, 330, 170, 150), (680, 380, 120, 176)):
            for k in range(10): a = k * math.tau / 10; d.regular_polygon((cx + math.cos(a) * r, cy + math.sin(a) * r, r * .24), 4, rotation=-math.degrees(a), fill=(c, c + 4, c + 10, 255))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(c, c + 4, c + 10, 255)); d.ellipse((cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8), fill=(c - 34, c - 30, c - 24, 255)); d.ellipse((cx - r * .32, cy - r * .32, cx + r * .32, cy + r * .32), fill=(26, 27, 30, 255))
    elif n in (15, 40, 41):
        c, e = {15: ((36, 84, 160), (24, 56, 112)), 40: ((150, 62, 36), (104, 42, 24)), 41: ((44, 120, 74), (28, 82, 50))}[n]
        d.polygon([(330, 70), (380, 26), (700, 26), (700, 500), (650, 546), (330, 546)], fill=(236, 238, 242, 255)); [d.line([(655 + k * 13, 64 - k * 11 + 8), (655 + k * 13, 530 - k * 11)], fill=(170, 174, 182, 255), width=4) for k in range(3)]
        d.rounded_rectangle((316, 64, 648, 550), 16, fill=c + (255,)); d.rectangle((316, 64, 362, 550), fill=e + (255,)); d.rounded_rectangle((396, 120, 610, 230), 10, fill=(240, 200, 70, 255)); [d.rectangle((416, y, 590 - (y % 3) * 20, y + 12), fill=(90, 66, 20, 255)) for y in (150, 188)]
    elif n == 26:
        for x in (300, 560): d.ellipse((x, 170, x + 190, 400), outline=(188, 192, 200, 255), width=30); d.rounded_rectangle((x + 60, 392, x + 130, 440), 8, fill=(150, 154, 164, 255))
        [d.ellipse((x, 262, x + 34, 300), outline=(168, 172, 182, 255), width=9) for x in (486, 508, 530)]
    elif n == 25:
        d.ellipse((330, 190, 500, 370), outline=(222, 176, 60, 255), width=36); d.rectangle((490, 262, 720, 298), fill=(222, 176, 60, 255)); d.rectangle((640, 298, 664, 350), fill=(222, 176, 60, 255)); d.rectangle((690, 298, 714, 364), fill=(222, 176, 60, 255))
    elif n == 14:
        im.alpha_composite(cilindro(210, 520, (30, 62, 150)), (407, 28)); im.alpha_composite(cilindro(196, 26, (190, 194, 202)), (414, 14)); im.alpha_composite(cilindro(196, 22, (190, 194, 202)), (414, 540)); d.polygon([(530, 130), (456, 320), (510, 320), (480, 460), (574, 258), (518, 258), (556, 130)], fill=(250, 214, 50, 255))
    elif n == 46:
        d.rounded_rectangle((330, 20, 694, 556), 20, fill=(238, 240, 244, 255)); d.rectangle((470, 60, 554, 220), fill=(206, 36, 40, 255)); d.rectangle((432, 98, 592, 182), fill=(206, 36, 40, 255)); [d.rectangle((372, 270 + k * 52, 652 - (k % 3) * 60, 290 + k * 52), fill=(150, 156, 166, 255)) for k in range(5)]
    elif n == 47:
        d.rounded_rectangle((330, 20, 694, 556), 20, fill=(248, 232, 150, 255)); d.rectangle((330, 60, 694, 130), fill=(28, 52, 120, 255)); [d.rectangle((372, 180 + k * 56, 652 - (k % 3) * 60, 200 + k * 56), fill=(120, 104, 50, 255)) for k in range(5)]; d.ellipse((540, 420, 660, 540), outline=(190, 30, 30, 255), width=14)
    elif n == 50:
        c = (255, 255, 255, 255); d.line([(230, 90), (330, 90), (420, 380), (760, 380)], fill=c, width=44, joint='curve'); d.polygon([(350, 140), (830, 140), (770, 320), (404, 320)], fill=c); d.ellipse((420, 430, 510, 520), fill=c); d.ellipse((670, 430, 760, 520), fill=c)
        for x in (470, 580, 690): d.line([(x, 150), (x, 312)], fill=(0, 0, 0, 0), width=14)
        d.line([(370, 230), (810, 230)], fill=(0, 0, 0, 0), width=14)
    else: return None
    return im.crop(im.getchannel('A').getbbox())


T = Image.new('RGBA', (8 * W, 4096), (0, 0, 0, 0)); falta = []
for k in [*range(72), 78, 79, 80]:      # 78 a 80 = carros de luxo
    im = des(k)
    if im is None:
        de, cor = OUTRO.get(k, (k, (1, 1, 1)))
        if not os.path.exists('%s/b_%d.png' % (F, de)): falta.append(k); continue
        im = foto(de, cor)
        if im is None: falta.append(k); continue
        if k in ESPELHA: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if k in GIRO: im = im.rotate(GIRO[k], Image.BICUBIC, expand=True); im = im.crop(im.getchannel('A').getbbox())
    f = min(W * .94 / im.width, H * .92 / im.height); im = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)
    # sombra embaixo e contorno fino claro, para o que e preto aparecer no painel escuro
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); p = ((W - im.width) // 2, (H - im.height) // 2); c.alpha_composite(im, p); a = c.getchannel('A')
    if k != 50: borda = a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2)); f0 = Image.new('RGBA', (W, H), (120, 124, 134, 0)); f0.putalpha(borda.point(lambda v: int(v * .42))); f0.alpha_composite(c); c = f0
    T.alpha_composite(c, (k % 8 * W, k // 8 * H))
T.save(os.path.join(A, 'loja_fotos.png')); f = Image.new('RGBA', T.size, (30, 30, 32, 255)); f.alpha_composite(T); f.convert('RGB').resize((1600, 1600)).save(os.path.join(F, 'previa.png')); print('fotos da loja; sem foto:', falta)
