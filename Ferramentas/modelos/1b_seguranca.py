# -*- coding: utf-8 -*-
"""MODELOS 1b (python do ambiente, com -I): acerta tamanho, lado e texturas (1024) da camera, sirene, teclado e porta de aco baixados da Fab.
Entrada modelos/original/lojas/seguranca/*.glb, saida modelos/original/lojas/protecao/*.glb. Eixos glTF: x, y para cima, z = frente (vira +Y na Unreal)."""
import os, sys, numpy as np, trimesh
A = os.path.dirname(os.path.abspath(__file__)); I = A + '/original/lojas/seguranca/'; O = A + '/original/lojas/protecao/'; os.makedirs(O, exist_ok=True)
def pecas(f):
    s = trimesh.load(I + f)
    for k in s.graph.nodes_geometry:
        T, g = s.graph[k]; m = s.geometry[g].copy(); m.apply_transform(T); yield k, m
def giro(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); M = np.eye(4); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; return M      # em volta do eixo vertical
def grava(nome, ms, esc, mover, g=0.0, opaco=True):
    sc = trimesh.Scene()
    for i, m in enumerate(ms):
        m.apply_translation(mover); m.apply_transform(np.diag([*esc, 1.0])); m.apply_transform(giro(g)); t = m.visual.material
        for c in ('baseColorTexture', 'metallicRoughnessTexture', 'normalTexture', 'occlusionTexture', 'emissiveTexture'):
            x = getattr(t, c, None)
            if x is not None and max(x.size) > 1024: setattr(t, c, x.resize((1024, 1024)))
        if opaco:
            t.alphaMode = 'OPAQUE'
            if getattr(t, 'baseColorTexture', None) is not None: t.baseColorTexture = t.baseColorTexture.convert('RGB')
        t.name = 'M_%s_%d' % (nome, i); sc.add_geometry(m, node_name='SM_%s_%d' % (nome, i), geom_name='SM_%s_%d' % (nome, i))
    sc.export(O + 'SM_%s.glb' % nome); print(nome, np.round(sc.bounds, 3).tolist(), 'malhas', len(ms), os.path.getsize(O + 'SM_%s.glb' % nome) // 1024, 'KB')
v = 'defaultMaterial_1'
grava('cctv', [m for k, m in pecas('SM_camera_cctv.glb') if k != v], (.25,) * 3, (0, 0, 0), 90)                      # lente para +X; vidro da frente fica de fora
grava('teclado', [m for _, m in pecas('SM_teclado.glb')], (3.0,) * 3, (0, .066, .02), 180)                             # costas em y=0, frente em -Y
grava('sirene', [m for _, m in pecas('SM_sirene.glb')], (.0078,) * 3, (0, 26.733, 0), 180)
d = dict(pecas('SM_porta_aco.glb')); f = next(m for k, m in d.items() if k.startswith('Door_')); q = next(m for k, m in d.items() if k.startswith('Doorframe'))
grava('folha_aco', [f], (.985 / 1.262, 2.09 / 2.443, .6), (.643, .02, .014), 0); grava('batente_aco', [q], (.79, 2.30 / 2.66, .8), (.0065, .02, 0), 0)