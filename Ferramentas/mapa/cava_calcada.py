# -*- coding: utf-8 -*-
"""MAPA (python comum, depois de layout.py e antes de ue_3_mundo.py): nenhuma grama furando calcada. Mede o terreno contra as frentes das lojas, os caminhos das casas
e a calcada da rua e rebaixa, em terreno.bin, so os pontos do terreno que ficam por cima do piso. Rodar de novo nao cava duas vezes."""
import importlib.util, os, struct, sys, time
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); BIN = os.path.join(A, 'terreno.bin'); FOLGA = .04; t0 = time.time()
sp = importlib.util.spec_from_file_location('calc', os.path.join(A, '..', 'cidade', '10_calcada.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); r = m.r
T = np.array(r.ter, dtype=np.float64).reshape(r.GH, r.GW); H = np.array(r.alt, dtype=np.float64).reshape(r.GH, r.GW); T0 = T.copy()


def cel(x, y): gx, gy = (x + r.MG) / r.C, (y + r.MG) / r.C; ix = np.clip(gx.astype(int), 0, r.GW - 2); iy = np.clip(gy.astype(int), 0, r.GH - 2); return ix, iy, gx - ix, gy - iy


def z(g, x, y):      # os dois jeitos de dividir a celula em triangulos: vale o mais alto
    ix, iy, fx, fy = cel(x, y); p, q, a, b = g[iy, ix], g[iy, ix + 1], g[iy + 1, ix], g[iy + 1, ix + 1]
    d1 = np.where(fx >= fy, p + (q - p) * fx + (b - q) * fy, p + (b - a) * fx + (a - p) * fy); d2 = np.where(fx + fy <= 1, p + (q - p) * fx + (a - p) * fy, b + (a - b) * (1 - fx) + (q - b) * (1 - fy)); return np.maximum(d1, d2)


def pisos():
    P = np.concatenate([np.array(M.v)[np.array(M.tri)] for M in m.monta()[0].values()]); a, b, c = P[:, 0], P[:, 1], P[:, 2]
    P = P[np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) > 1e-3]; k = 7; L = [P[:, 0] * (1 - (i + j) / k) + P[:, 1] * i / k + P[:, 2] * j / k for i in range(k + 1) for j in range(k + 1 - i)]; S = np.concatenate(L)
    return S[:, 0] + r.OX, S[:, 1] + r.OY, S[:, 2]


def rua():
    xs, ys = [], []      # anel da calcada de cada rua, de 0,5 em 0,5 m
    for q in r.L['ruas']:
        for a, b in zip(q['p'], q['p'][1:]):
            d = np.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(d / .5)); t = np.linspace(0, 1, n); ux, uy = (b[0] - a[0]) / max(d, 1e-6), (b[1] - a[1]) / max(d, 1e-6)
            for w in np.arange(-(q['larg'] / 2 + r.CALC), q['larg'] / 2 + r.CALC + .01, .5): xs.append(a[0] + (b[0] - a[0]) * t - uy * w); ys.append(a[1] + (b[1] - a[1]) * t + ux * w)
    x, y = np.concatenate(xs), np.concatenate(ys); return x, y, z(H, x, y) + .03


RX, RY, RZ = rua(); antes = None
for volta in range(3):
    X, Y, Z = (np.concatenate(v) for v in zip(pisos(), (RX, RY, RZ)))
    if antes is None: f = z(T, X, Y) - Z; antes = int((f > -.005).sum()); print('antes: pontos com terra por cima', antes, 'pior %.0f cm' % (f.max() * 100))
    for _ in range(12):
        f = z(T, X, Y) - Z + FOLGA; k = f > FOLGA - .005
        if not k.any(): break
        ix, iy, _a, _b = cel(X[k], Y[k]); D = np.zeros_like(T)
        for dx in (0, 1):
            for dy in (0, 1): np.maximum.at(D, (iy + dy, ix + dx), f[k])
        T -= D
    r.ter[:] = type(r.ter)('f', T.ravel().tolist()); print('volta', volta, 'sobram', int((z(T, X, Y) - Z > -.005).sum()), '%.0f s' % (time.time() - t0))
    if volta and not D.any(): break
c = T0 - T; print('nos rebaixados', int((c > 1e-6).sum()), 'mais fundo %.0f cm' % (c.max() * 100))
if '-ver' not in sys.argv:
    b = bytearray(open(BIN, 'rb').read()); i = 16 + 4 * r.GW * r.GH; b[i:i + 4 * r.GW * r.GH] = T.astype('<f4').tobytes(); open(BIN, 'wb').write(b); print('terreno.bin gravado')