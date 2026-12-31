# -*- coding: utf-8 -*-
"""MODELOS 10 (Python do ambiente de sons; rode depois de 1_preparar.py): o modelo baixado traz DOIS aparelhos lado a lado, um aberto e um fechado, por isso cada um ficava pequeno.
Separa os dois, endireita e poe no tamanho: pronto/notebook.glb (o aberto, 36 cm) e pronto/tablet.glb (o fechado, 28 cm). Depois: ue_2_importar.py com MODELOS_SO=notebook,tablet."""
import json, math, os, sys, numpy as np, trimesh
A = os.path.dirname(os.path.abspath(__file__)); P = A + '/pronto/'; org = sys.argv[1] if len(sys.argv) > 1 else P + 'notebook.glb'
s = trimesh.load(org, force='scene'); med = json.load(open(P + 'medidas.json', encoding='utf-8')); G = []      # G: (malha, [faces de cada peca solta])
for n in s.graph.nodes_geometry:
    T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); _, inv = np.unique(m.vertices.round(5), axis=0, return_inverse=True); inv = inv.ravel(); F = inv[m.faces]; E = np.vstack([F[:, :2], F[:, 1:]]); r = np.arange(inv.max() + 1)
    while True:
        a = np.minimum(r[E[:, 0]], r[E[:, 1]]); q = r.copy(); np.minimum.at(q, E[:, 0], a); np.minimum.at(q, E[:, 1], a); q = q[q]
        if (q == r).all(): break
        r = q
    lab = r[F[:, 0]]; G.append((m, [np.where(lab == k)[0] for k in np.unique(lab)]))
    print(n, 'pecas', len(G[-1][1]), 'limites', m.bounds.round(3).tolist(), m.visual.material.name)
corpo = max(G, key=lambda g: max(len(p) for p in g[1])); lim = lambda m, p: (m.vertices[m.faces[p]].reshape(-1, 3).min(0), m.vertices[m.faces[p]].reshape(-1, 3).max(0)); assert len(corpo[1]) == 4, 'o modelo mudou: ja foi separado?'


def ret(v):
    """giro em que a base ocupa o menor retangulo, com o lado maior em x"""
    melhor = None
    for g_ in np.arange(0, 180, .25):
        a = math.radians(g_); w = v @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]).T; d = np.ptp(w, axis=0)
        if d[0] >= d[1] and (melhor is None or d[0] * d[1] < melhor[0] - 1e-9): melhor = (d[0] * d[1], a, w.min(0), w.max(0))
    return melhor


base = {}
for p in corpo[1]:
    a, b = lim(corpo[0], p); k = 'tablet' if a[0] > -.01 else 'notebook'
    if len(p) > len(base.get(k, [])): base[k] = p
R2 = {k: ret(corpo[0].vertices[np.unique(corpo[0].faces[p])][:, [0, 2]]) for k, p in base.items()}


def de_quem(m, p):
    a, b = lim(m, p)
    if m is corpo[0]: return 'tablet' if a[0] > -.01 else 'notebook'
    c = m.vertices[m.faces[p]].reshape(-1, 3).mean(0)[[0, 2]]; f = {}
    for k, (_, g, lo, hi) in R2.items(): w = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]]) @ c; f[k] = max((lo - w).max(), (w - hi).max())
    return min(f, key=f.get)


for nome, larg in (('notebook', .36), ('tablet', .28)):
    a = R2[nome][1]; R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); ps = []
    for m, pec in G:
        q = [p for p in pec if de_quem(m, p) == nome]
        if q: k = m.submesh([np.concatenate(q)], append=True, repair=False); ps.append([k, k.vertices @ R.T, k.vertex_normals @ R.T, len(q)])
    V = np.vstack([q[1] for q in ps]); alto = V[V[:, 1] > V[:, 1].max() * .6]; f = -1 if nome == 'notebook' and alto[:, 2].mean() > (V[:, 2].min() + V[:, 2].max()) / 2 else 1      # tela atras (-z), teclado para quem usa (+z)
    V = V * [f, 1, f]; e = larg / np.ptp(V[:, 0]); lo, hi = V.min(0) * e, V.max(0) * e; c = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]); S = trimesh.Scene()
    for i, (k, v, n, _) in enumerate(ps): S.add_geometry(trimesh.Trimesh(v * [f, 1, f] * e - c, k.faces, vertex_normals=n * [f, 1, f], visual=k.visual, process=False), node_name='m%d' % i, geom_name='m%d' % i)
    S.export(P + nome + '.glb'); med[nome] = dict(med['notebook'], min=(lo - c).round(3).tolist(), max=(hi - c).round(3).tolist(), tri=int(sum(len(q[0].faces) for q in ps))); print(nome, 'girou %.1f' % math.degrees(a), med[nome]['min'], med[nome]['max'], 'tri', med[nome]['tri'], 'pecas', [q[3] for q in ps])
json.dump(med, open(P + 'medidas.json', 'w', encoding='utf-8'), indent=1)