# -*- coding: utf-8 -*-
"""ROUPAS DO JOGADOR, texturas (fora da Unreal, com sons/ambiente/Scripts/python.exe). Repinta camisa e calca do Male_Adult_08 (Rocketbox, MIT),
mantendo dobras, costuras e a pele. Sai em original/Male_Adult_08 (camisa_N, calca_N, sapato_N e roupa_mascara); depois ue_20_roupas.py. Coordenadas em 1000 x 1000 (a textura tem 2048)."""
import os, numpy as np
from PIL import Image, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'original', 'Male_Adult_08', '')
A = np.asarray(Image.open(D + 'm014_body_color.tga').convert('RGB'), np.float32); N = A.shape[0]; yy, xx = np.mgrid[0:N, 0:N] * (1000 / N); L = A.mean(2)
pele = (A[..., 0] > A[..., 2] + 18) & (yy > 725)
mangas = (yy > 435) & (yy < 736) & ((xx < 312) | (xx > 688)) & ~pele & ((yy > 464) | (L > 72))
tronco = (xx > 295) & (xx < 705) & (yy < 930) & ~((yy > 700) & (L < 62)); branca = np.asarray(Image.fromarray((((xx > 428) & (xx < 572) & (yy > 884) & (A[..., 2] < A[..., 0] + 24)) * 255).astype('uint8')).filter(ImageFilter.MedianFilter(15)).filter(ImageFilter.MaxFilter(5))) > 128; tronco &= ~branca
camisa = mangas | tronco; calca = (yy < 463) & ((xx < 303) | (xx > 697)) & ~camisa; sapato = (yy > 695) & ~pele & (L < 70) & ~camisa & (((xx > 200) & (xx < 425)) | ((xx > 575) & (xx < 800)))
suave = lambda m: np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
mc, mk, ms = suave(camisa), suave(calca), suave(sapato); lc, lk = L / np.median(L[camisa & (L > 90)]), L / np.median(L[calca & (L > 12)])


def xadrez():
    f = lambda t, p, w: (np.abs((t % p) - p / 2) < w).astype(np.float32); c = np.zeros(A.shape, np.float32) + (150, 26, 30); e = np.minimum(f(xx, 34, 8) + f(yy, 34, 8), 2)[..., None]
    c = c * (1 - .36 * e); return c + (np.maximum(f(xx + 17, 34, .9), f(yy + 17, 34, .9))[..., None] * (np.array((225, 200, 170)) - c) * .75)


def listras(): f = (np.abs((xx % 11) - 5.5) < 1.5)[..., None]; return np.where(f, (74, 98, 150), (222, 226, 234)).astype(np.float32)


# uma textura por peca (cada uma vale so na parte dela, dada por roupa_mascara): camisa_1..5, calca_1..5, sapato_1..3; a peca 0 e a textura original
grava = lambda n, x: Image.fromarray(np.clip(x, 0, 255).astype('uint8')).resize((1024, 1024), Image.LANCZOS).save(D + n + '.tga')
grava('roupa_mascara', np.concatenate([mc, mk, ms], 2) * 255); feitas = {}
for i, c in enumerate(((232, 232, 228), xadrez(), (30, 30, 33), (86, 96, 58), listras()), 1): feitas['camisa_%d' % i] = np.asarray(c, np.float32) * np.clip(lc, 0, 1.45)[..., None] ** 1.15
for i, c in enumerate(((138, 122, 98), (46, 64, 96), (24, 24, 27), (66, 50, 37), (78, 81, 88)), 1): feitas['calca_%d' % i] = np.asarray(c, np.float32) * np.clip(lk, .1, 1.9)[..., None] ** .8
for i, c in enumerate(((96, 60, 36), (205, 205, 200), (92, 22, 32)), 1): feitas['sapato_%d' % i] = np.asarray(c, np.float32) * np.clip(L / 34, 0, 2.2 if i != 2 else 1.25)[..., None] ** .8
for n, x in feitas.items(): grava(n, x)
for n, c in (('r', (255, 0, 0)), ('g', (0, 255, 0)), ('b', (0, 0, 255))): Image.new('RGB', (64, 64), c).save(D + 'cor_%s.tga' % n)      # para recortar as fotos da loja (3q_fotos_loja.py)
print('roupas ok', len(feitas))
