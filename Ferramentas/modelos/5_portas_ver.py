# -*- coding: utf-8 -*-
"""Desenha os carros de portas/*.json com as portas abertas. Uso: python 5_portas_ver.py saida.png [angulo] [nomes]"""
import sys, json, os, math, numpy as np, concurrent.futures as cf
from PIL import Image, ImageDraw
AQ = os.path.dirname(os.path.abspath(__file__)) + '/portas/'; ANG = float(sys.argv[2]) if len(sys.argv) > 2 else 62
def um(c):
    D = json.load(open(AQ + c + '.json')); w, h = 900, 520; T = []
    def cor(m): return np.array([.05, .05, .06]) if m == 'Forro' else np.array([.35, .25, .18]) if m == 'Banco' else np.array([.45, .65, .85]) if any(k in m for k in ('lass', 'indow', 'itre', 'GLASS')) else np.array([.75, .2, .18]) if any(k in m.lower() for k in ('body', 'clearcoat', 'material.001', 'carrosserie', 'root')) else np.array([.45, .45, .47])
    for p in D['corpo']: T.append((np.array(p['v'])[np.array(p['f'])], cor(p['m'])))
    for k, d in D['portas'].items():
        if k in ('M', 'VE', 'VD'):
            t = D['mala']; a = math.radians(t['ang'])
            if k == 'M': a *= -1 if t['tipo'] == 'cima' else 1; R = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]) .T
            else: a *= 1 if k == 'VE' else -1; R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
            for p in d['partes']: T.append(((np.array(p['v']) @ R.T + d['eixo'])[np.array(p['f'])], cor(p['m'])))
            continue
        a = math.radians(ANG) * (1 if k[1] == 'E' else -1); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        if k[1] == 'E': R = R.T
        else: R = R.T
        for p in d['partes']: T.append(((np.array(p['v']) @ R.T + d['eixo'])[np.array(p['f'])], cor(p['m'])))
    out = []
    for az, el in (((145, 24), (200, 14)) if len(sys.argv) > 4 else ((-60, 22), (-120, 14))):
        img = np.ones((h, w, 3)); zb = np.full((h, w), -1e9); a, e = math.radians(az), math.radians(el); fw = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); rt = np.cross([0, 1, 0], fw); rt /= np.linalg.norm(rt); rt=-rt if False else rt; up = np.cross(fw, rt); C = np.array([-1.5 if len(sys.argv) > 4 else 0, .95, 0]); Z = 250 if len(sys.argv) > 4 else 175
        for q, k in T:
            P = np.stack([(q - C) @ rt, (q - C) @ up, (q - C) @ fw], -1); X = w / 2 + P[..., 0] * Z; Y = h / 2 - P[..., 1] * Z; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; sh = .4 + .6 * np.abs(n @ np.array([.3, .75, -.58]))
            for x, y, z, s in zip(X, Y, P[..., 2], sh):
                x0, x1, y0, y1 = max(0, int(x.min())), min(w - 1, int(x.max()) + 1), max(0, int(y.min())), min(h - 1, int(y.max()) + 1); D_ = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
                if x1 < x0 or y1 < y0 or abs(D_) < 1e-9: continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); a_ = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / D_; b_ = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / D_; c_ = 1 - a_ - b_; zz = a_ * z[0] + b_ * z[1] + c_ * z[2]; S = (slice(y0, y1 + 1), slice(x0, x1 + 1)); ok = (a_ >= -.01) & (b_ >= -.01) & (c_ >= -.01) & (zz > zb[S]); zb[S][ok] = zz[ok]; img[S][ok] = np.clip(k * s, 0, 1)
        I = Image.fromarray((img * 255).astype('uint8')); ImageDraw.Draw(I).text((8, 5), c, fill='black'); out.append(I)
    return out
if __name__ == '__main__':
    so = sys.argv[3].split(',') if len(sys.argv) > 3 else [f[:-5] for f in sorted(os.listdir(AQ))]
    with cf.ProcessPoolExecutor(5) as ex: r = list(ex.map(um, so))
    W = Image.new('RGB', (1800, 520 * len(r)), 'white'); [W.paste(x, (900 * j, 520 * i)) for i, l in enumerate(r) for j, x in enumerate(l)]; W.save(sys.argv[1])