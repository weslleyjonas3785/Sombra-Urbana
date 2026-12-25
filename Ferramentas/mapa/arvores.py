# -*- coding: utf-8 -*-
"""ARVORES 1 (Python do ambiente de sons, fora da Unreal): prepara as arvores baixadas do Sketchfab (CC-BY, creditos em modelos/original/fontes.json).
Entrada: modelos/original/<n>.glb. Saida: mapa/arvores/<n>.glb (metros, base em 0, materiais 'tronco' e 'folha') e texturas png.
Rodar: Ferramentas/sons/ambiente/Scripts/python.exe Ferramentas/mapa/arvores.py ; depois rodar.ps1 mapa/ue_6_arvores.py -Editor"""
import os, logging, warnings, numpy as np, trimesh
from PIL import Image, ImageFilter
logging.disable(50); warnings.simplefilter('ignore')
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); O = A + '/../modelos/original/'; S = A + '/arvores/'; os.makedirs(S, exist_ok=True)
# nome: (altura em metros, materiais que sao folha, materiais para jogar fora)
ARV = {'arv_bordo': (6.6, ['sugar_maple_leaf'], ['grass', 'Groundcover']), 'arv_jogo': (8.2, ['Material.003'], []), 'arv_choupo': (9.5, ['Material.001'], []),
       'arv_coqueiros': (8.0, ['Tree_2Mat'], []), 'arv_palmeira': (10.0, ['initialShadingGroup', 'lambert2SG', 'lambert3SG'], []),
       'arv_moita': (1.7, ['sugar_maple_leaf'], ['grass', 'Groundcover', 'sugar_maple_bark'])}      # moita = so a copa do bordo, achatada no chao


def alfa(t, n=''):
    """textura RGBA; se nao tem transparencia mas tem fundo branco ou preto, o fundo vira transparente. As bordas herdam a cor da folha."""
    a = np.asarray(t.convert('RGBA')).astype(float)
    if n in ('arv_bordo', 'arv_moita'): a[..., 3] = np.asarray(Image.fromarray(np.where(a[..., :3].mean(2) < 72, 255, 0).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)))      # folha escura sobre fundo claro
    elif a[..., 3].min() > 200:
        mn, mx = a[..., :3].min(2), a[..., :3].max(2)
        if (mn > 225).mean() > .08: a[..., 3] = np.where(mn > 190, 0, 255)
        elif (mx < 12).mean() > .08: a[..., 3] = np.where(mx < 22, 0, 255)
    m = a[..., 3] > 110; cor = a[..., :3].copy(); med = cor[m].mean(0) if m.any() else np.array([80, 100, 50.]); cor[~m] = med
    b = np.asarray(Image.fromarray(cor.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(float); cor[~m] = b[~m]
    return Image.fromarray(np.dstack([cor, a[..., 3]]).clip(0, 255).astype(np.uint8), 'RGBA'), m.mean()


for n, (alt, folhas, fora) in ARV.items():
    s = trimesh.load(O + n.replace('moita', 'bordo') + '.glb', force='scene'); g = {}
    for no in s.graph.nodes_geometry:
        T, k = s.graph[no]; m = s.geometry[k]; mt = getattr(m.visual, 'material', None); nm = getattr(mt, 'name', '') or ''
        if not hasattr(m, 'faces') or not len(m.faces) or any(nm.startswith(f) for f in fora): continue
        v = trimesh.transform_points(m.vertices, T); f = np.array(m.faces); f = f[:, ::-1] if np.linalg.det(T[:3, :3]) < 0 else f
        uv = getattr(m.visual, 'uv', None); N = np.array(m.vertex_normals) @ np.linalg.inv(T[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        g.setdefault(nm, dict(mt=mt, l=[]))['l'].append((v, f, np.array(uv) if uv is not None else np.zeros((len(v), 2)), N))
    tv = np.vstack([q[0] for d in g.values() for q in d['l']]); y0 = np.percentile(tv[:, 1], .05); k = alt / (tv[:, 1].max() - y0)
    base = tv[tv[:, 1] < y0 + .06 * (tv[:, 1].max() - y0)]; cx, cz = base[:, 0].mean(), base[:, 2].mean()
    if n == 'arv_coqueiros': cx, cz = (tv[:, 0].min() + tv[:, 0].max()) / 2, (tv[:, 2].min() + tv[:, 2].max()) / 2
    sc = trimesh.Scene(); tri = 0; topo = np.array([0, alt * .62, 0]); inf = []
    for i, (nm, d) in enumerate(g.items()):
        o = 0; V, F, U, NN = [], [], [], []
        for v, f, u, N in d['l']: V.append((v - [cx, y0, cz]) * k); F.append(f + o); U.append(u); NN.append(N); o += len(v)
        if n == 'arv_moita': V = [v * [1.35, 1, 1.35] - [0, .1, 0] for v in V]
        V, F, U, NN = np.vstack(V), np.vstack(F), np.vstack(U), np.vstack(NN); folha = nm in folhas
        if folha and n in ('arv_bordo', 'arv_moita', 'arv_jogo', 'arv_choupo'):      # normais para fora da copa: luz macia, sem manchas
            q = V - topo * [1, 1, 1]; q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-6; NN = q * .75 + NN * .25; NN /= np.linalg.norm(NN, axis=1, keepdims=True) + 1e-9
        t = getattr(d['mt'], 'baseColorTexture', None); nome = '%s_%d' % ('folha' if folha else 'tronco', i)
        if t is None: t = Image.new('RGB', (8, 8), (92, 74, 56) if not folha else (70, 92, 40))
        fc = getattr(d['mt'], 'baseColorFactor', None)
        if max(t.size) > 1024: t = t.resize((1024, 1024), Image.LANCZOS)
        cob = 1
        if folha: t, cob = alfa(t, n)
        t.convert('RGBA' if folha else 'RGB').save(S + 'T_%s_%s.png' % (n, nome)); tri += len(F); inf.append((nome, nm, len(F), round(float(cob), 2), None if fc is None else [int(x) for x in fc]))
        sc.add_geometry(trimesh.Trimesh(V, F, vertex_normals=NN, visual=trimesh.visual.TextureVisuals(U, material=trimesh.visual.material.PBRMaterial(name=nome)), process=False), node_name=nome, geom_name=nome)
    sc.export(S + n + '.glb'); print(n, tri, 'tri', inf)
