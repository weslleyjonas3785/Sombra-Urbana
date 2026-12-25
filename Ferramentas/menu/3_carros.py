# -*- coding: utf-8 -*-
"""MENU 3 (ambiente\Scripts\python.exe menu/3_carros.py <pasta das fotos>): junta as fotos do roteiro carros_menu (testes/jogar.py) em pronto/T_MenuCarros.png
(4 carros, 32 direcoes, 8 colunas x 16 linhas de 256) e grava carros.json: o caminho das duas pistas da avenida na foto, em passos iguais no chao.
Depois rode menu/ue_2_menu.py. Para mudar o caminho, mexa em VEM e VAI (posicao na foto, 0 a 1)."""
import json, math, os, sys
import numpy as np, OpenEXR
from scipy.ndimage import label      # pip install OpenEXR
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1]; C = 256; INC = math.radians(28)
VEM = [(.738, .395), (.722, .44), (.700, .48), (.672, .518), (.648, .550), (.643, .59), (.652, .635), (.660, .68), (.655, .725), (.637, .765), (.602, .805), (.555, .845), (.500, .882), (.440, .915), (.370, .950), (.290, .985)]
VAI = [(.756, .395), (.740, .44), (.717, .485), (.692, .522), (.671, .555), (.680, .595), (.705, .635), (.723, .68), (.727, .725), (.717, .775), (.692, .822), (.655, .865), (.608, .908), (.555, .948), (.500, .985), (.440, 1.03), (.380, 1.07)]
tam = lambda y: .241 * (y - .30)          # largura da celula de 6,2 m na foto (perspectiva)


def caminho(p, n=40):
    p = np.array(p); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); c = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, 40, endpoint=False): a, b, d, e = q[i - 1:i + 3]; c.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    c = np.array(c); d = np.diff(c, axis=0); m = (c[1:] + c[:-1]) / 2; passo = np.hypot(d[:, 0] * 16 / 9, d[:, 1] / math.sin(INC)) / (tam(m[:, 1]) * 16 / 9); s = np.concatenate([[0], np.cumsum(passo)])
    k = np.linspace(0, s[-1], n); x, y = np.interp(k, s, c[:, 0]), np.interp(k, s, c[:, 1]); dx, dy = np.gradient(x) * 16 / 9, np.gradient(y); g = np.unwrap(np.arctan2(dx, -dy / math.sin(INC)))
    return [[round(float(v), 4) for v in z] for z in zip(x, y, g)], round(float(s[-1]) * 6.2)


def normais(arq):
    c = OpenEXR.File(arq).channels(); k = next(iter(c.values())).pixels; return (k[..., :3] if k.ndim == 3 else np.dstack([c[q].pixels for q in 'RGB'])).astype(float)


def quadro(i, h):
    b = np.array(Image.open('%s/b_%d_%02d.png' % (F, i, h)).convert('RGB')).astype(float) / 255; n = normais('%s/n_%d_%02d.exr' % (F, i, h))
    m = np.linalg.norm(n, axis=2); vazio = (np.abs(n - n[0, 0]).max(2) < .004) & (b.max(2) < .004); q, _ = label(vazio); a = (q != q[0, 0]).astype(float)      # o fundo e a area lisa ligada ao canto
    n = n / np.maximum(m, 1e-3)[..., None]; lin = b          # a foto ja sai linear
    luz = .50 + .50 * n[..., 2] + .45 * np.clip(n @ np.array([-.45, -.55, .70]), 0, 1); cor = lin * luz[..., None] * np.array([.95, 1, 1.08]) + (.035 + .10 * np.clip(n[..., 2], 0, 1) ** 2)[..., None] * np.array([.8, .95, 1.15])
    k = b.shape[0] // C; red = lambda z: z.reshape(C, k, C, k, -1).mean((1, 3)); aa = red(a[..., None]); c = red(cor * a[..., None]) / np.maximum(aa, 1e-3)
    return np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), aa])


T = np.zeros((16 * C, 8 * C, 4))
for i in range(4):
    for h in range(32): T[(i * 4 + h // 8) * C:(i * 4 + h // 8 + 1) * C, h % 8 * C:(h % 8 + 1) * C] = quadro(i, h)
im = Image.fromarray((T * 255).round().astype('uint8'), 'RGBA'); im.save(A + '/pronto/T_MenuCarros.png'); (v, mv), (w, mw) = caminho(VEM), caminho(VAI)
json.dump(dict(vem=v, vai=[[x, y, round(g + math.pi, 4)] for x, y, g in w[::-1]], metros=[mv, mw]), open(A + '/carros.json', 'w')); print('pistas de', mv, mw, 'metros')
# previa: varios carros parados nas duas pistas
f = Image.open(A + '/pronto/T_MenuFundo.png').convert('RGB'); W, H = f.size
for lado, pts in ((0, v), (1, w)):
    for j in range(2 + lado, len(pts) - 1, 5):
        x, y, g = pts[j]; g += math.pi * lado; h = round(g / (2 * math.pi) * 32) % 32; i = (j + lado) % 4; t = int(tam(y) * W); q = im.crop((h % 8 * C, (i * 4 + h // 8) * C, (h % 8 + 1) * C, (i * 4 + h // 8 + 1) * C)).resize((t, t)); q = Image.merge('RGBA', [z.point(lambda p: int(p * .55)) for z in q.split()[:3]] + [q.split()[3]]); f.paste(q, (int(x * W - t / 2), int(y * H - t / 2)), q)
f.crop((int(.3 * W), int(.33 * H), int(.82 * W), H)).save(sys.argv[2] if len(sys.argv) > 2 else A + '/previa_carros.png')