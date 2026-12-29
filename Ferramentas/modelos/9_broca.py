# -*- coding: utf-8 -*-
"""MODELOS 9 (Python do ambiente de sons, fora da Unreal): separa a ponta da broca gigante (peca solta de y 0 a 0,22 m) do corpo, para so ela girar.
Saida: modelos/broca_partes.json, lido por roubo/0b_broca.py. A ponta fica centrada no eixo dela; 'eixo' diz onde encaixa no corpo."""
import json, os, numpy as np, trimesh
A = os.path.dirname(os.path.abspath(__file__)); s = trimesh.load(A + '/pronto/broca.glb'); g = list(s.geometry.values())[0]
v, f, uv, n = np.array(g.vertices), np.array(g.faces), np.array(g.visual.uv), np.array(g.vertex_normals)
m = trimesh.Trimesh(v, f, process=False); m.merge_vertices(merge_tex=True, merge_norm=True); cs = trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(f)), min_len=1)
ponta = next(c for c in cs if v[f[c].ravel()][:, 1].max() < .25); resto = np.setdiff1d(np.arange(len(f)), ponta)
q = v[f[ponta].ravel()]; eixo = ((q[:, 0].min() + q[:, 0].max()) / 2, 0.0, (q[:, 2].min() + q[:, 2].max()) / 2)


def parte(t, o):
    u, i = np.unique(f[t], return_inverse=True)
    return dict(v=np.round(v[u] - o, 5).tolist(), f=i.reshape(-1, 3).tolist(), uv=np.round(uv[u], 5).tolist(), n=np.round(n[u], 4).tolist())


json.dump(dict(eixo=[float(x) for x in eixo], corpo=parte(resto, (0, 0, 0)), ponta=parte(ponta, eixo)), open(A + '/broca_partes.json', 'w'))
print('ponta', len(ponta), 'corpo', len(resto), 'eixo', eixo)
