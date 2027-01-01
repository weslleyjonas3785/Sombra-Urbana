# -*- coding: utf-8 -*-
"""Condominios novos (V35): onde ficam. Portaria em (x, y), rua para dentro na direcao ang; terreno de 74 x 46 m. Quem constroi e 3x_condominios.py; mapa/desenha.py e 3v_vida.py tambem leem.
Os lugares foram escolhidos com a portaria a 4,5 m da pista, chao quase plano e poucas casas no caminho."""
import math
SITIOS = [dict(nome='Mar Azul', x=1458.982, y=794.543, ang=-2.151), dict(nome='Praia Bela', x=829.005, y=965.171, ang=2.089), dict(nome='Costa Dourada', x=302.354, y=529.915, ang=-3.106)]


def xy(c, a, b): return c['x'] + a * math.cos(c['ang']) - b * math.sin(c['ang']), c['y'] + a * math.sin(c['ang']) + b * math.cos(c['ang'])
def local(c, x, y): dx, dy = x - c['x'], y - c['y']; return dx * math.cos(c['ang']) + dy * math.sin(c['ang']), -dx * math.sin(c['ang']) + dy * math.cos(c['ang'])
def no(c, x, y, f=0.0): a, b = local(c, x, y); return -f < a < 74 + f and abs(b) < 23 + f
def dentro(x, y, f=0.0): return any(no(c, x, y, f) for c in SITIOS)
def ret(c, a0, a1, b0, b1): return [xy(c, a0, b0), xy(c, a1, b0), xy(c, a1, b1), xy(c, a0, b1)]
def casas(c): return [(*xy(c, 12 + 17 * (k % 4), 14.5 if k < 4 else -14.5), c['ang'] + (0 if k < 4 else math.pi)) for k in range(8)]