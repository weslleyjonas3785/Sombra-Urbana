# -*- coding: utf-8 -*-
"""desenha recept_tela.png (fora da Unreal, sons/ambiente/Scripts/python.exe): 2048 x 2048, pecas da tela do receptador. 3h_roda.py traz para /Game/Roubo/Fx/T_Recept; hud.bp: Recept.
Tudo em dobro (1 unidade da tela de 1080 = 2 pontos). Pecas: alto 760x320 em (0,0); meio 760x8 em (0,648); pe 760x178 em (0,672); cartao 720x116 normal (0,1036) e com o mouse (0,1276);
botao 720x82 aceso (0,1516) e apagado (0,1688); quadrado 76x76 normal, com o mouse, escolhido em (1540, 0 / 160 / 320)."""
import os
from PIL import Image, ImageDraw, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); T = Image.new('RGBA', (2048, 2048), (0, 0, 0, 0)); S = 4; LAR = (255, 150, 46); FUNDO = (22, 25, 33)


def tela(w, h): return Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
def e(v): return tuple(round(k * S) for k in v)
def bota(im, x, y): T.paste(im.resize((im.width // 2, im.height // 2), Image.LANCZOS), (x, y))
def ret(im, cx, raio, cor, borda=None, gr=1.5): c = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle(e(cx), raio * S, fill=cor, outline=borda, width=round(gr * S)); im.alpha_composite(c)


def brilho(im, desenha, raio, forca, cor=LAR):
    m = Image.new('L', im.size, 0); desenha(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(raio * S)).point(lambda v: min(255, round(v * forca))); c = Image.new('RGBA', im.size, cor + (0,)); c.putalpha(m); im.alpha_composite(c)


def linha(im, pts, cor, gr): c = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.line([e(p) for p in pts], fill=cor, width=round(gr * S), joint='curve'); im.alpha_composite(c)


def mochila(im, x, y, t, cor):
    c = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((140, 14, 260, 110), 40, outline=cor, width=26); d.rounded_rectangle((70, 70, 330, 380), 80, fill=cor); d.rounded_rectangle((120, 220, 280, 330), 20, fill=(0, 0, 0, 0)); d.rounded_rectangle((140, 240, 260, 330), 14, fill=cor); d.rounded_rectangle((130, 130, 270, 156), 12, fill=(0, 0, 0, 0)); d.rounded_rectangle((26, 200, 56, 340), 14, fill=cor); d.rounded_rectangle((344, 200, 374, 340), 14, fill=cor)
    im.alpha_composite(c.resize((t * S, t * S), Image.LANCZOS), e((x, y)))


def nota(im, x, y, w, h, cor, furo):
    d = ImageDraw.Draw(im); d.rounded_rectangle(e((x, y, x + w, y + h)), 3 * S, fill=cor); d.rounded_rectangle(e((x + 2.5, y + 2.5, x + w - 2.5, y + h - 2.5)), 2 * S, outline=furo, width=round(1.3 * S)); r = h * .24; mx, my = x + w / 2, y + h / 2; d.ellipse(e((mx - r, my - r, mx + r, my + r)), fill=furo)


def maos(im, x, y, t):
    """aperto de mao: dois punhos, a mao da direita por cima e os dedos da outra embaixo"""
    k = 10; c = Image.new('RGBA', (100 * k, 100 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(c); P = lambda *q: [(a * k, b * k) for a, b in q]; o, f = LAR + (255,), (58, 40, 26, 255)
    d.polygon(P((0, 30), (13, 24), (27, 60), (14, 66)), fill=o); d.polygon(P((100, 30), (87, 24), (73, 60), (86, 66)), fill=o)
    d.polygon(P((18, 29), (38, 25), (52, 31), (64, 25), (82, 29), (74, 57), (68, 62), (50, 78), (42, 76), (24, 58)), fill=o)
    for a, b, q, r in ((30, 60, 37, 68), (38, 66, 45, 74), (46, 71, 53, 79), (63, 63, 56, 71)):
        d.line(P((a, b), (q, r)), fill=o, width=10 * k); [d.ellipse(((u - 5) * k, (v - 5) * k, (u + 5) * k, (v + 5) * k), fill=o) for u, v in ((a, b), (q, r))]
    G = round(3 * k)
    d.line(P((52, 31), (38, 44), (43, 50), (54, 44), (72, 60)), fill=f, width=G, joint='curve')
    for q in (((58, 54), (66, 63)), ((51, 60), (59, 69)), ((44, 66), (50, 72)), ((34, 59), (30, 64)), ((42, 65), (38, 70))): d.line(P(*q), fill=f, width=round(2.4 * k))
    im.alpha_composite(c.resize((t * S, t * S), Image.LANCZOS), e((x, y)))


# ---- painel inteiro de 760 x 900, cortado em tres; o meio estica
H = 900; im = tela(760, H); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle(e((1, 1, 759, H - 1)), 16 * S, fill=255)
g = Image.new('RGBA', (760, H)); px = g.load()
for y in range(H):
    for x in range(760): l = max(0, 1 - y / 150) * (.3 + .7 * x / 760); px[x, y] = tuple(round(a + b * l) for a, b in zip(FUNDO, (18, 16, 14))) + (240,)
g = g.resize(im.size, Image.BICUBIC); im.paste(g, (0, 0), m); ret(im, (1, 1, 759, H - 1), 16, (0, 0, 0, 0), (120, 128, 145, 150), 1.6)
L = [(1, 117), (436, 117), (448, 114), (458, 106), (492, 70), (502, 62), (514, 60), (759, 60)]
brilho(im, lambda d: d.line([e(p) for p in L], fill=255, width=4 * S, joint='curve'), 5, .8); linha(im, L, LAR + (255,), 2)
brilho(im, lambda d: d.ellipse(e((560, 57, 690, 63)), fill=255), 3, 1.2, (255, 214, 150)); brilho(im, lambda d: d.ellipse(e((360, 114, 470, 120)), fill=255), 3, .8, (255, 200, 130))
ret(im, (30, 28, 92, 90), 10, (58, 40, 26, 255), (190, 116, 44, 230), 1.6); maos(im, 37, 36, 48)
ret(im, (30, 142, 192, 176), 6, (45, 50, 61, 255), (104, 112, 128, 255), 1.3); linha(im, [(205, 170), (212, 148)], (130, 136, 148, 255), 1.8)
brilho(im, lambda d: d.ellipse(e((226, 152, 240, 166)), fill=255), 5, .9); ImageDraw.Draw(im).ellipse(e((226, 152, 240, 166)), fill=LAR + (255,))
linha(im, [(30, H - 178 + 46), (730, H - 178 + 46)], (84, 92, 108, 255), 1.3)
corta = lambda a, b: im.crop((0, a * S, 760 * S, b * S)); bota(corta(0, 322), 0, 0); bota(corta(398, 410), 0, 644); bota(corta(H - 180, H), 0, 668)  # 2 a mais em cada emenda, senao aparece um risco
# ---- cartao "vender tudo": o desenho fica 10 para dentro
for y, luz in ((1036, 0), (1276, 1)):
    c = tela(720, 116); q = (10, 10, 710, 106); brilho(c, lambda d: d.rounded_rectangle(e(q), 12 * S, outline=255, width=4 * S), 4, 1.3 if luz else .8); ret(c, q, 12, (78, 54, 32, 255) if luz else (43, 41, 42, 255), LAR + (255,), 2)
    ret(c, (535, 34, 687, 82), 8, (240, 150, 56, 255) if luz else (206, 124, 46, 255), (255, 206, 140, 255), 1.4); nota(c, 550, 49, 28, 18, (255, 250, 240, 255), (206, 124, 46, 255)); mochila(c, 33, 66, 22, (168, 174, 186, 255)); bota(c, 0, y)
# ---- botao VENDER
for y, on in ((1516, 1), (1688, 0)):
    c = tela(720, 82); q = (10, 10, 710, 72)
    if on: brilho(c, lambda d: d.rounded_rectangle(e(q), 10 * S, fill=255), 4, .75)
    ret(c, q, 10, (222, 134, 46, 255) if on else (52, 56, 66, 255), (255, 210, 146, 255) if on else (90, 97, 112, 255), 1.6); bota(c, 0, y)
# ---- quadrados das coisas: 3 para dentro
for y, cor, bor, gr in ((0, (47, 52, 63, 255), (92, 100, 116, 255), 1.4), (160, (70, 76, 90, 255), (180, 188, 204, 255), 1.6), (320, (88, 58, 30, 255), LAR + (255,), 2.6)):
    c = tela(76, 76); q = (3, 3, 73, 73)
    if y == 320: brilho(c, lambda d: d.rounded_rectangle(e(q), 8 * S, outline=255, width=3 * S), 1.6, .9)
    ret(c, q, 8, cor, bor, gr)
    if y == 320: ImageDraw.Draw(c).ellipse(e((52, 6, 70, 24)), fill=LAR + (255,)); linha(c, [(56.5, 15), (60, 18.8), (65.8, 11.2)], (30, 20, 10, 255), 2.4)
    bota(c, 1540, y)
T.save(os.path.join(A, 'recept_tela.png')); print('ok')
