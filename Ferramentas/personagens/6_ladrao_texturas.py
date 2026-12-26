# -*- coding: utf-8 -*-
"""ROUPA DE LADRAO, texturas (fora da Unreal, com sons/ambiente/Scripts/python.exe). Pinta de preto a farda do Military_Male_01 (Rocketbox, MIT),
apaga bandeira e insignias, faz a balaclava na cabeca e recorta oculos e fones. Sai em original/Military_Male_01/lad_*.tga; depois rode ue_6_ladrao.py.
Coordenadas em 600 x 600 (a textura tem 2048). OLHOS: centro, meia largura e meia altura da abertura da touca."""
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'original', 'Military_Male_01', ''); rnd = np.random.default_rng(4)
OLHOS = (300, 163, 82, 23)
JOGADOR = os.path.join(os.path.dirname(D), '..', 'Male_Adult_08', 'm014_head_color.tga')      # pele em volta dos olhos: a do jogador
le = lambda n: np.asarray(Image.open(D + 'sm002_' + n + '.tga').convert('RGB'), np.float32)
borra = lambda a, r: np.asarray(Image.fromarray(np.clip(a, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)), np.float32)


def grava(n, rgb, alfa=None):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8'))
    if alfa is not None: im.putalpha(Image.fromarray(np.clip(alfa * 255, 0, 255).astype('uint8')))
    im.save(D + 'lad_' + n + '.tga')


def preto(a, base, forca, caixas=()):
    L = a.mean(2); L = np.minimum(L, 170); fino = L - borra(L, 22)          # so as dobras e costuras; o camuflado some
    dobra = borra(L, 5) - borra(L, 60)
    for x0, y0, x1, y1 in caixas:
        k = a.shape[1] / 600; s = np.s_[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]; fino[s] *= .08; dobra[s] *= .15
    v = base + forca * fino + .1 * dobra + rnd.normal(0, 1.3, L.shape)
    return np.stack([v * .97, v * 1.0, v * 1.07], 2)


b = le('body_color_acu'); grava('body_color', preto(b, 31, .10, ((78, 308, 130, 382), (478, 308, 528, 382))))
q = le('equipment_color_acu'); al = np.ones(q.shape[:2], np.float32); al[:int(165 / 300 * q.shape[0]), :int(335 / 600 * q.shape[1])] = 0; grava('equipment_color', preto(q, 30, .2), al)
h = le('head_color'); N = h.shape[0]; k = N / 600; yy, xx = np.mgrid[0:N, 0:N] / k
cx, cy, a, c = OLHOS
d = (np.abs(xx - cx) / a) ** 2.6 + (np.abs(yy - cy - 2.5 * np.cos((xx - cx) / a * np.pi)) / c) ** 2.4          # 1 = borda da abertura
abre = 1 / (1 + np.exp(np.minimum((d - 1) * 16, 60)))
malha = 23 + 3.2 * np.sin(xx * 5.2) + 1.6 * np.sin(yy * 7.0) + rnd.normal(0, 1.5, d.shape); malha += 15 * np.exp(-((d - 1.22) / .1) ** 2)          # tricô e a costura em volta dos olhos
sombra = 1 - .55 * np.exp(-((d - .95) / .22) ** 2)
touca = np.stack([malha * .98, malha, malha * 1.06], 2); pele = np.asarray(Image.open(JOGADOR).convert('RGB').resize((N, N), Image.LANCZOS), np.float32) * sombra[..., None]
rosto = Image.new('L', (N, N), 0); ds = ImageDraw.Draw(rosto); ds.polygon([(int(x * k), int(y * k)) for x, y in ((0, 0), (600, 0), (600, 276), (545, 303), (478, 350), (440, 380), (400, 393), (185, 393), (150, 378), (95, 345), (50, 300), (0, 286))], fill=255); rosto = np.asarray(rosto, np.float32) / 255
boca = ((xx < 118) & (yy > 352) & ~((xx > 88) & (yy < 515))) | ((xx < 206) & (yy > 513))
# oculos e fone da cabeca original (touca_solto.json, de ver_touca.py): nada deles pode ficar visivel, senao flutua um pedaco na frente do rosto
solto = Image.new('L', (N, N), 0); ds = ImageDraw.Draw(solto); [ds.polygon([(x * k, y * k) for x, y in u], fill=255, outline=255) for c in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touca_solto.json'))) for u in c]; solto = np.asarray(solto.filter(ImageFilter.MaxFilter(9))) > 0
print('apagado', int((solto & np.maximum(rosto > .5, boca)).sum()), 'pontos que estavam a vista, no rosto', int((solto & (rosto > .5)).sum()))
fora = (rosto < .5)[..., None]; grava('head_color', np.where(fora, h, touca * (1 - abre[..., None]) + pele * abre[..., None]), np.maximum(rosto, boca) * ~(solto & (rosto < .5)))
print('texturas do ladrao ok')