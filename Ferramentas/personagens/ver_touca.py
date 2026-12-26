# -*- coding: utf-8 -*-
"""lista os pedacos soltos da cabeca do SKM_Ladrao, com o lugar no corpo e na textura, e grava em touca_solto.json os que nao sao da touca (rodar.ps1 personagens/ver_touca.py -Editor)"""
import json, os, traceback, collections, unreal
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
try:
    sm = E.load_asset('/Game/Pessoas/Modelos/SKM_Ladrao'); D = unreal.DynamicMesh(); F = unreal.GeometryScript_AssetUtils
    r = F.copy_mesh_from_skeletal_mesh(sm, D, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); Q = unreal.GeometryScript_MeshQueries; Mt = unreal.GeometryScript_Materials
    n = Q.get_num_triangle_i_ds(D); log('triangulos', n, [str(m.material_slot_name) for m in sm.materials]); alvo = [i for i, m in enumerate(sm.materials) if 'head' in str(m.material_slot_name).lower()]
    pai = {}
    def ac(x):
        while pai.setdefault(x, x) != x: pai[x] = pai[pai[x]]; x = pai[x]
        return x
    T = []; P = lambda v: v.to_tuple()
    for t in range(n):
        m = Mt.get_triangle_material_id(D, t); m = m[0] if isinstance(m, tuple) else m
        if m not in alvo: continue
        g = Q.get_triangle_positions(D, t); g = [x for x in (g if isinstance(g, tuple) else (g,)) if isinstance(x, unreal.Vector)]
        u = Q.get_triangle_u_vs(D, 0, t); u = [x for x in (u if isinstance(u, tuple) else (u,)) if isinstance(x, unreal.Vector2D)]
        if len(g) < 3: log('g', g, 'u', u); break
        k = [tuple(round(c, 2) for c in P(x)) for x in g[:3]]; T.append((k, [(x.x * 600, x.y * 600) for x in u[:3]])); [pai.__setitem__(ac(k[0]), ac(x)) for x in k[1:]]
    C = collections.defaultdict(list); [C[ac(k[0])].append((k, u)) for k, u in T]
    for c in sorted(C.values(), key=len):
        ps = [p for k, _ in c for p in k]; us = [p for _, u in c for p in u]; log(len(c), 'x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f' % sum(((min(p[i] for p in ps), max(p[i] for p in ps)) for i in range(3)), ()), 'uv', [round(f(p[i] for p in us)) for i in (0, 1) for f in (min, max)] if us else None)
    json.dump([[list(map(list, u)) for _, u in c] for c in C.values() if min(p[1] for k, _ in c for p in k) > 7.5 and len(c) not in (126,) or len(c) == 132], open(os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/touca_solto.json', 'w'))      # oculos e fone: 6_ladrao_texturas.py apaga
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()