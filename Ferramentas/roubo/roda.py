# -*- coding: utf-8 -*-
"""Desenha a RODA de itens (Tab segurado e mochila). Rode com sons/ambiente/Scripts/python.exe; depois 3h_roda.py -Editor importa.
Quadro 4 x 2: casa 0 = roda apagada, 1 a 6 = so a fatia acesa. Numeros, nomes e desenhos sao escritos por hud.bp (RodaIt)."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); T, F = 768, 2; S = T * F; C = S / 2
RF, RD = .84, .365                                  # raio de fora e de dentro das fatias (1 = meia largura)
P = lambda r, g: (C + math.sin(math.radians(g)) * r * C, C - math.cos(math.radians(g)) * r * C)      # g: graus a partir do alto, sentido do relogio
novo = lambda: Image.new('RGBA', (S, S), (0, 0, 0, 0))


def arco(d, r, a, b, cor, w):
    d.line([P(r, a + (b - a) * i / 90) for i in range(91)], fill=cor, width=int(w * F), joint='curve')


def fatia(g, folga=.018):                           # contorno de uma fatia de 60 graus com vao reto entre vizinhas
    f = lambda r: math.degrees(math.asin(folga / r)); a, b = 30 - f(RF), 30 - f(RD)
    return [P(RF, g - a + 2 * a * i / 60) for i in range(61)] + [P(RD, g + b - 2 * b * i / 60) for i in range(61)]


def base():
    im = novo(); d = ImageDraw.Draw(im); q = lambda r: (C - r * C, C - r * C, C + r * C, C + r * C)
    d.ellipse(q(.885), fill=(12, 20, 26, 150)); d.ellipse(q(RD - .012), fill=(13, 24, 31, 225))
    for g in range(0, 360, 60):
        p = fatia(g); d.polygon(p, fill=(44, 56, 64, 215)); d.line(p + p[:2], fill=(150, 160, 166, 235), width=int(1.8 * F), joint='curve')
        for r, m in ((.75, 9), (.80, 14)): arco(d, r, g - 24, g - m, (190, 200, 205, 120), 1.3); arco(d, r, g + m, g + 24, (190, 200, 205, 120), 1.3)
        for r in (.57, .65): arco(d, r, g - 24, g + 24, (130, 145, 152, 60), 1)
        arco(d, RD + .025, g - 22, g + 22, (190, 200, 205, 110), 1.2)
        arco(d, .885, g - 28, g + 28, (150, 160, 166, 190), 1.6); d.line([P(.865, g + 29), P(.905, g + 29)], fill=(170, 180, 186, 220), width=2 * F)
    for g in (0, 90, 180, 270): d.line([P(.885, g), P(.925, g)], fill=(170, 180, 186, 210), width=2 * F)
    for g in range(-65, 66, 5):
        for k in (90, 270): d.line([P(.285, k + g * .35), P(.30, k + g * .35)], fill=(170, 180, 186, 120), width=F)
    for g in (45, 135, 225, 315): arco(d, .325, g - 24, g + 24, (150, 160, 166, 130), 1.3)
    x, y, r = C, C - .255 * C, .03 * C                                                                 # mira pequena no alto
    d.ellipse((x - r, y - r, x + r, y + r), outline=(190, 200, 205, 200), width=int(1.4 * F)); d.line([(x - r * 1.5, y), (x + r * 1.5, y)], fill=(190, 200, 205, 200), width=F); d.line([(x, y - r * 1.5), (x, y + r * 1.5)], fill=(190, 200, 205, 200), width=F)
    for a in (-1, 1):
        for b in (-1, 1): x, y = C + a * .20 * C, C + b * .20 * C; d.line([(x - a * .035 * C, y), (x, y), (x, y - b * .035 * C)], fill=(200, 210, 215, 190), width=2 * F)
    arco(d, .337, 169, 191, (240, 140, 50, 255), 4)
    return im


def acesa(g):
    p = fatia(g); br = novo(); d = ImageDraw.Draw(br); d.line(p + p[:2], fill=(70, 215, 240, 255), width=9 * F, joint='curve'); br = br.filter(ImageFilter.GaussianBlur(9 * F))
    im = novo(); d = ImageDraw.Draw(im); d.polygon(p, fill=(52, 128, 146, 190)); im = Image.alpha_composite(br, im); d = ImageDraw.Draw(im)
    d.line(p + p[:2], fill=(110, 225, 245, 255), width=3 * F, joint='curve'); arco(d, RF - .012, g - 13, g + 13, (125, 230, 248, 255), 9); arco(d, RD - .012, g - 10, g + 10, (110, 225, 245, 255), 4)
    for q in (-1, 1): d.line([P(.60, g + q * 23.5), P(.65, g + q * 23.8)], fill=(125, 230, 248, 255), width=5 * F)
    return im


tudo = Image.new('RGBA', (T * 4, T * 2), (0, 0, 0, 0))
for k in range(7): tudo.paste((base() if k == 0 else acesa((k - 1) * 60)).resize((T, T), Image.LANCZOS), (k % 4 * T, k // 4 * T))
tudo.save(A + '/roda.png')