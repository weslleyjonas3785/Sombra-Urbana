# -*- coding: utf-8 -*-
"""PERSONAGENS 13 (rodar.ps1 personagens/ue_13_algemas.py -Editor): SM_algemas_m e SM_algemas_f, as algemas da pose A_*_algemado.
A malha ja nasce no espaco do osso Bip01-R-Hand: uma argola em cada pulso e a corrente entre eles. Se a pose TRAS de ue_4_acoes.py mudar, rode de novo."""
import math, os, sys, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'mapa')); import malha
E, AL, ML = unreal.EditorAssetLibrary, unreal.AnimationLibrary, unreal.MathLibrary; SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
aco = '/Game/Roubo/Modelos/M_algema'
if not E.does_asset_exist(aco):
    x = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_algema', '/Game/Roubo/Modelos', unreal.Material, unreal.MaterialFactoryNew()); L = unreal.MaterialEditingLibrary
    k = L.create_material_expression(x, unreal.MaterialExpressionConstant3Vector, -300, 0); k.set_editor_property('constant', unreal.LinearColor(.75, .77, .8, 1)); L.connect_material_property(k, '', unreal.MaterialProperty.MP_BASE_COLOR)
    for v, y, p in ((.85, 200, unreal.MaterialProperty.MP_METALLIC), (.28, 300, unreal.MaterialProperty.MP_ROUGHNESS)): k = L.create_material_expression(x, unreal.MaterialExpressionConstant, -300, y); k.set_editor_property('r', v); L.connect_material_property(k, '', p)
    L.recompile_material(x); E.save_loaded_asset(x, False)
S = lambda a, b: tuple(p + q for p, q in zip(a, b)); K = lambda a, k: tuple(p * k for p in a)


def rosca(M, c, n, R, r, x=None, larg=1.0, nu=28, nv=10):          # argola: centro c, eixo n; larg estica no eixo
    n = malha.norm(n); x = malha.norm(malha.X(n, x or ((0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)))); y = malha.X(n, x)
    def p(i, j):
        a, b = 2 * math.pi * i / nu, 2 * math.pi * j / nv; d = S(K(x, math.cos(a)), K(y, math.sin(a))); return S(c, S(K(d, R + r * math.cos(b)), K(n, r * larg * math.sin(b)))), malha.norm(S(K(d, math.cos(b)), K(n, math.sin(b) / larg)))
    for i in range(nu):
        for j in range(nv): q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; M.face([z[0] for z in q], 'aco', malha.norm(S(S(q[0][1], q[1][1]), S(q[2][1], q[3][1]))), None, [z[1] for z in q])


for g, corpo in (('m', 'SKM_Male_Adult_18'), ('f', None)):
    a = E.load_asset('/Game/Pessoas/Animacoes/A_%s_algemado' % g)
    corpo = E.load_asset('/Game/Pessoas/Modelos/' + corpo) if corpo else next(E.load_asset(x) for x in sorted(E.list_assets('/Game/Pessoas/Modelos', False)) if '/SKM_Female_Adult' in x)
    f = AL.get_num_frames(a)
    def pose(osso):
        T, b = None, osso
        while b and b != 'None': x = AL.get_bone_pose_for_frame(a, b, f, False); T = x if T is None else ML.compose_transforms(T, x); b = str(SM.get_bone_parent(corpo, b))
        return T
    d = pose('Bip01-R-Hand'); loc = lambda v: tuple(q / 100 for q in ML.inverse_transform_location(d, v).to_tuple()); M = malha.Malha(); pt = []
    for l in 'RL':
        m, fo = loc(pose('Bip01-%s-Hand' % l).translation), loc(pose('Bip01-%s-Forearm' % l).translation); e = malha.norm(malha.V(m, fo)); c = S(m, K(e, -.012)); pt.append((c, e)); rosca(M, c, e, .038, .0042, None, 2.0)
    (c0, _), (c1, _) = pt; v = malha.V(c1, c0); dist = math.sqrt(malha.P(v, v)); u = malha.norm(v); log(g, corpo.get_name(), 'pulsos a %.1f cm' % (dist * 100))
    vao = max(.02, dist - .084); n = max(2, round(vao / .017)); lado = malha.norm(malha.X(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0))); outro = malha.X(u, lado)
    for i in range(n): rosca(M, S(c0, K(u, .042 + vao * (i + .5) / n)), lado if i % 2 else outro, vao / n * .56, .0022, None, 1.0, 14, 6)
    malha.salvar(M, '/Game/Roubo/Modelos/SM_algemas_' + g, lambda n: E.load_asset(aco), nanite=False, colisao=False)
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()