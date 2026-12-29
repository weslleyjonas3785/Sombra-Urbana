# -*- coding: utf-8 -*-
"""ROUBO 0c (rodar.ps1 roubo/0c_sangue.py -Editor): SM_sangue (respingo para +X), SM_poca (mancha no chao) e SM_bala (risco de luz)."""
import math, os, random, sys, unreal
F = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(F, 'mapa')); import malha
E = unreal.EditorAssetLibrary; P = '/Game/Roubo/Modelos/'; ml = unreal.MaterialEditingLibrary; q = random.Random(4)
def material(n, cor, brilho=None):
    m = E.load_asset(P + n) if E.does_asset_exist(P + n) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, P[:-1], unreal.Material, unreal.MaterialFactoryNew()); ml.delete_all_material_expressions(m); m.set_editor_property('two_sided', True)
    c = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(*cor, 1))
    if brilho is None: m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); ml.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        ml.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR); r = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); r.set_editor_property('r', brilho); ml.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS); sp = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300); sp.set_editor_property('r', .08); ml.connect_material_property(sp, '', unreal.MaterialProperty.MP_SPECULAR)
    ml.recompile_material(m); E.save_loaded_asset(m, False); return m
sg, bl = material('M_sangue', (.17, .001, .001), .8), material('M_bala', (30, 17, 5)); U = malha.norm; X = malha.X
def gota(M, p, d, comp, w, m):      # losango comprido
    l = U(X(d, (0, 0, 1)) if abs(d[2]) < .95 else (1, 0, 0)); c = U(X(d, l)); A = tuple(p[k] - d[k] * comp * .35 for k in range(3)); B = tuple(p[k] + d[k] * comp * .65 for k in range(3)); an = [tuple(p[k] + (l[k] * math.cos(g) + c[k] * math.sin(g)) * w for k in range(3)) for g in (0, 1.571, 3.142, 4.712)]
    for i in range(4):
        for t in ((A, an[i], an[(i + 1) % 4]), (B, an[(i + 1) % 4], an[i])): n = U(X(tuple(t[1][k] - t[0][k] for k in range(3)), tuple(t[2][k] - t[0][k] for k in range(3)))); M.face(list(t), m, n)
M = malha.Malha()
for i in range(90):
    g, ab, v = q.uniform(0, 6.283), abs(q.gauss(0, .5)), q.uniform(.05, .6); d = U((math.cos(ab), math.sin(ab) * math.cos(g), math.sin(ab) * math.sin(g) - .12)); gota(M, tuple(d[k] * v for k in range(3)), d, q.uniform(.016, .055), q.uniform(.005, .014), 'sangue')
malha.salvar(M, P + 'SM_sangue', lambda n: sg, nanite=False, colisao=False)
M = malha.Malha()
def mancha(x, y, r, z):
    k = 18; pt = [(x + math.cos(a) * r * f, y + math.sin(a) * r * f, z) for a, f in ((2 * math.pi * i / k, q.uniform(.72, 1.15)) for i in range(k))]
    for i in range(k): M.face([(x, y, z), pt[i], pt[(i + 1) % k]], 'sangue', (0, 0, 1))
mancha(0, 0, .16, .002)
for i in range(16): g, d = q.uniform(0, 6.283), q.uniform(.17, .48); mancha(math.cos(g) * d, math.sin(g) * d, q.uniform(.01, .04), .001)
malha.salvar(M, P + 'SM_poca', lambda n: sg, nanite=False, colisao=False)
M = malha.Malha(); gota(M, (0, 0, 0), (1, 0, 0), 1.9, .009, 'bala'); malha.salvar(M, P + 'SM_bala', lambda n: bl, nanite=False, colisao=False); unreal.log('MAPA sangue ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()