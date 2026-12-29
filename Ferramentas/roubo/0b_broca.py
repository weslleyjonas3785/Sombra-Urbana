# -*- coding: utf-8 -*-
"""ROUBO 0b (rodar.ps1 roubo/0b_broca.py -Editor, depois de modelos/9_broca.py): SM_broca_corpo, SM_broca_ponta (gira sozinha) e SM_faisca_broca (jato de faiscas que cai, saindo para -Y)."""
import json, math, os, random, sys, unreal
F = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(F, 'mapa')); import malha
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); P = '/Game/Roubo/Modelos/'
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
D = json.load(open(os.path.join(F, 'modelos', 'broca_partes.json'))); orig = E.load_asset('/Game/Modelos/broca/SM_broca'); mt = orig.static_materials[0].material_interface
for k in ('corpo', 'ponta'):
    p = D[k]; M = malha.Malha(); M.mats = ['broca']
    M.v = [(x, z, y) for x, y, z in p['v']]; M.n = [(x, z, y) for x, y, z in p['n']]; M.uv = [(a, 1 - b) for a, b in p['uv']]; M.cor = [(1, 1, 1, 1)] * len(M.v)
    M.tri = [(a, c, d) for a, c, d in p['f']]; M.tm = [0] * len(M.tri)
    x = malha.salvar(M, P + 'SM_broca_' + k, lambda n: mt, nanite=False, colisao=False); log(k, x.get_num_triangles(0), x.get_bounding_box())
log('original', orig.get_bounding_box(), 'eixo da ponta (cm)', D['eixo'][0] * 100, D['eixo'][2] * 100)
if True:
    ml = unreal.MaterialEditingLibrary; m = E.load_asset(P + 'M_faisca') if E.does_asset_exist(P + 'M_faisca') else unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_faisca', P[:-1], unreal.Material, unreal.MaterialFactoryNew()); ml.delete_all_material_expressions(m)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True)
    c = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(40, 14, 2.4, 1))
    ml.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR); ml.recompile_material(m); E.save_loaded_asset(m, False)
q = random.Random(9); M = malha.Malha()
for i in range(170):          # cada faisca e um risco curvo de 3 pedacos, em cruz, ja no lugar da queda
    g, ab, v = q.uniform(0, 6.283), q.uniform(.1, .9), q.uniform(1.6, 4.4); vx, vy, vz = math.cos(g) * ab * v, -v * q.uniform(.45, 1), math.sin(g) * ab * v + .7
    t0, dt, w = q.uniform(0, .34), q.uniform(.03, .07), q.uniform(.0028, .0055); pt = lambda t: (vx * t, vy * t, vz * t - 4.9 * t * t)
    for j in range(3):
        a, b = pt(t0 + dt * j / 3), pt(t0 + dt * (j + 1) / 3); d = malha.norm(tuple(b[k] - a[k] for k in range(3))); l = malha.norm(malha.X(d, (0, 0, 1))); c = malha.norm(malha.X(d, l))
        for s, n in ((l, c), (c, l)):
            M.face([tuple(z[k] + e * s[k] * w for k in range(3)) for z, e in ((a, -1), (a, 1), (b, 1), (b, -1))], 'faisca', n)
malha.salvar(M, P + 'SM_faisca_broca', lambda n: E.load_asset(P + 'M_faisca'), nanite=False, colisao=False); log('broca ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
