# -*- coding: utf-8 -*-
"""MODELOS 11 (fora da Unreal): pecas da garagem das mansoes. 10 rodas (pronto/aro_0..9.glb) e os aerofolios (pronto/aero_0..N.glb).
Entrada: original/rodas_luxo.glb e original/aerofolios.glb (DevPoly3D, CC-BY). Mesmo eixo dos carros: +X frente, Y para cima.
Roda: raio 1 m, centro na origem, eixo em Z, face de fora em +Z (a escala do jogo e o raio da roda do carro). Aerofolio: 1.45 m de largura em Z, apoio em y=0."""
import importlib, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); P = importlib.import_module('1_preparar'); im = []
ps = P.carrega('rodas_luxo'); nm = lambda p: getattr(p[4], 'name', '')
pneus = [p for p in ps if nm(p) == 'Rubber']; cen = [(p[0].min(0) + p[0].max(0)) / 2 for p in pneus]; assert len(pneus) == 10, len(pneus)
grupos = [[] for _ in pneus]
for p in ps:
    c = (p[0].min(0) + p[0].max(0)) / 2; grupos[int(np.argmin([np.linalg.norm(c - q) for q in cen]))].append(p)
ordem = sorted(range(10), key=lambda i: (-round(cen[i][1]), cen[i][0]))
for k, i in enumerate(ordem):
    v = pneus[i][0] - pneus[i][0].mean(0); w, E = np.linalg.eigh(v.T @ v)
    j = int(np.argmax([abs(w[a] - (w.sum() - w[a]) / 2) for a in range(3)]))      # pneu: dois eixos iguais, o diferente e o da roda
    z = E[:, j]; aro = np.vstack([p[0] for p in grupos[i] if nm(p) in ('Rims', 'DarkRims')]); aro = aro if len(aro) else v
    d = np.vstack([p[0] for p in grupos[i] if nm(p) == 'Rims']).mean(0) - (pneus[i][0].min(0) + pneus[i][0].max(0)) / 2
    if d @ z < 0: z = -z
    y = np.array([0, 1., 0]); y = y - z * (y @ z); y /= np.linalg.norm(y); x = np.cross(y, z); M = np.array([x, y, z])
    q = pneus[i][0] @ M.T; o = (q.min(0) + q.max(0)) / 2; r = (q[:, 1].max() - q[:, 1].min()) / 2; g = []
    for p in grupos[i]: g.append([(p[0] @ M.T - o) / r, p[1], p[2], p[3] @ M.T, p[4]])
    P.exporta(g, P.S + 'aro_%d.glb' % k); a, b = P.lim(g); t = P.previa([[p[0] @ P.RY(-55).T] + p[1:] for p in g], 260, 190, 0, 8); im.append(('aro_%d' % k, t)); print('aro', k, np.round(a, 2), np.round(b, 2), sum(len(p[1]) for p in g))
s = P.carrega('aerofolios'); asas = sorted([p for p in s if nm(p) == 'Material1'], key=lambda p: p[0][:, 2].mean()); meio = lambda p: (p[0][:, 2].min() + p[0][:, 2].max()) / 2
grupos = [[p] for p in asas]      # asa (Material1) + suportes (Material2) do mesmo aerofolio, casados pela posicao
for p in s:
    if nm(p) == 'Material2': grupos[int(np.argmin([abs(meio(p) - meio(a)) for a in asas]))].append(p)
for k, g in enumerate(grupos):
    g = [[p[0] @ P.RY(90).T, p[1], p[2], p[3] @ P.RY(90).T, p[4]] for p in g]; a, b = P.lim(g); e = 1.45 / (b[2] - a[2])
    for p in g: p[0] = (p[0] - [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2]) * e
    P.exporta(g, P.S + 'aero_%d.glb' % k); a, b = P.lim(g); im.append(('aero_%d' % k, P.previa(g, 260, 190, -35, 18))); print('aero', k, np.round(b - a, 2), sum(len(p[1]) for p in g), 'partes', len(g))
W = Image.new('RGB', (6 * 260, (len(im) + 5) // 6 * 206), 'white'); d = ImageDraw.Draw(W)
for i, (n, t) in enumerate(im): q = (i % 6 * 260, i // 6 * 206); W.paste(t, q); d.text((q[0] + 4, q[1] + 191), n, fill='black')
W.save(P.AQUI + '/previa_garagem.png')