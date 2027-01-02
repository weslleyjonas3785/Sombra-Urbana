# -*- coding: utf-8 -*-
"""ROUBO 1 (dentro da Unreal, rodar.ps1 roubo/1_encaixes.py): calcula como cada arma encaixa na mao e a mascara e o capuz na cabeca.
Resultado em encaixes.json (posicao em cm, giro em graus, relativo ao osso). Cria tambem a malha do capuz (/Game/Roubo/Modelos/SM_capuz).
ARMAS: malha, giro do cano (graus para o cano apontar para frente), ponto do punho na malha (cm), escala, qual pose de mira."""
import json, math, os, sys, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A), 'mapa')); import malha
E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; ML = unreal.MathLibrary; V = unreal.Vector
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
D = '/Game/Roubo/Anim/'
ARMAS = {'pistola': ('/Game/Weapons/Pistol/Meshes/SM_Pistol', 0, (0, 0, 0), .85, 'MF_Pistol_Idle_ADS_RB'),
         'escopeta': ('/Game/Modelos/escopeta2/SM_escopeta2', 90, (-17, 0, 15), .95, 'MF_Rifle_Idle_ADS_RB'),
         'submetralhadora': ('/Game/Modelos/mp5/SM_mp5', -90, (4, 0, 9), .95, 'MF_Rifle_Idle_ADS_RB'),
         'fuzil': ('/Game/Modelos/ak47/SM_ak47', 90, (-17, 0, 12.5), 1.0, 'MF_Rifle_Idle_ADS_RB')}
SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); corpo = E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_18')


def pose(a, osso):
    T, b = None, osso
    while b and b != 'None':
        x = AL.get_bone_pose_for_frame(a, b, 0, False); T = x if T is None else ML.compose_transforms(T, x); b = str(SM.get_bone_parent(corpo, b))
    return T


r = {}
for n, (m, yaw, punho, esc, an) in ARMAS.items():
    a = E.load_asset(D + an); assert a, an
    b = E.load_asset(m).get_bounding_box(); mao, dedo = pose(a, 'Bip01-R-Hand'), pose(a, 'Bip01-R-Finger1'); esq = pose(a, 'Bip01-L-Hand').translation
    palma = ML.v_lerp(mao.translation, dedo.translation, .75)
    q = unreal.Rotator(0, 0, yaw); p = ML.greater_greater_vector_rotator(V(*punho) * esc, q)
    alvo = unreal.Transform(palma - p, q, V(esc, esc, esc)); rel = ML.make_relative_transform(alvo, mao); ro = ML.quat_rotator(rel.rotation) if isinstance(rel.rotation, unreal.Quat) else rel.rotation
    r[n] = dict(malha=m, pos=[round(v, 2) for v in rel.translation.to_tuple()], giro=[round(ro.roll, 2), round(ro.pitch, 2), round(ro.yaw, 2)], esc=esc)
    log(n, 'limites', [round(v) for v in b.min.to_tuple()], [round(v) for v in b.max.to_tuple()], 'palma', [round(v) for v in palma.to_tuple()], 'mao esq', [round(v) for v in esq.to_tuple()], r[n])
a = E.load_asset(D + 'MM_Idle_RB'); cab = pose(a, 'Bip01-Head')
log('cabeca', [round(v, 1) for v in cab.translation.to_tuple()])


def na_cabeca(yaw, dx, dy, dz, esc):
    rel = ML.make_relative_transform(unreal.Transform(cab.translation + V(dx, dy, dz), unreal.Rotator(0, 0, yaw), V(esc, esc, esc)), cab); ro = rel.rotation if not isinstance(rel.rotation, unreal.Quat) else ML.quat_rotator(rel.rotation)
    return dict(pos=[round(v, 2) for v in rel.translation.to_tuple()], giro=[round(ro.roll, 2), round(ro.pitch, 2), round(ro.yaw, 2)], esc=esc)


mb = E.load_asset('/Game/Modelos/mascara/SM_mascara').get_bounding_box(); log('mascara', mb.min.to_tuple(), mb.max.to_tuple())
c = lambda k: (getattr(mb.min, k) + getattr(mb.max, k)) / 2
MASC = json.loads(os.environ.get('MASC', '[0, -0.9, 3.6, 5, 1.18]'))      # yaw, dx, dy, dz do centro, escala
r['mascara'] = na_cabeca(MASC[0], MASC[1], MASC[2], MASC[3] - c('z') * MASC[4], MASC[4])
CAP = json.loads(os.environ.get('CAP', '[0, -0.3, -0.2, 6.3, 1.29]')); r['capuz'] = na_cabeca(*CAP)

# ------------------------------------------------ capuz: casca aberta na frente (+y), em metros, centro na cabeca
M = malha.Malha(); NA, NB = 12, 26


def ponto(i, k, f=1.0):
    b = 2 * math.pi * k / NB; a0 = 62 - 27 * max(0, math.sin(b)) ** .7; a = math.radians(a0 + (180 - a0) * i / NA)      # em cima vem mais para a frente e cobre a testa
    x, z, y = math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)
    X, Y, Z = .118 * x, .135 * y, .15 * z
    if Z < -.05: g = (-.05 - Z) / .1; X *= 1 + .5 * g; Y = Y * (1 + .2 * g) - .015 * g; Z -= .05 * g      # cai sobre os ombros
    if Z > .05 and y < 0: Y -= .02 * (Z - .05) / .1
    r = 1 + .02 * math.sin(a) ** 2 * math.sin(b * 5 + a * 4)
    return (X * r * f, Y * r * f, Z * r * f)


for f in (1.0, .94):
    for i in range(NA):
        for k in range(NB):
            p = [ponto(i, k, f), ponto(i + 1, k, f), ponto(i + 1, k + 1, f), ponto(i, k + 1, f)]
            if i == NA - 1: p = p[:2] + [p[3]]
            s = 1 if f == 1 else -1; m = [sum(q[j] for q in p) / len(p) for j in range(3)]
            M.face(p, 'capuz', tuple(s * v for v in m), None, [malha.norm(tuple(s * v for v in q)) for q in p])
for k in range(NB): M.face([ponto(0, k), ponto(0, k + 1), ponto(0, k + 1, .94), ponto(0, k, .94)], 'capuz', (0, 1, 0))
mt = '/Game/Roubo/Modelos/M_capuz'
if not E.does_asset_exist(mt):
    x = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_capuz', '/Game/Roubo/Modelos', unreal.Material, unreal.MaterialFactoryNew()); L = unreal.MaterialEditingLibrary
    k = L.create_material_expression(x, unreal.MaterialExpressionConstant3Vector, -300, 0); k.set_editor_property('constant', unreal.LinearColor(.022, .024, .03, 1)); L.connect_material_property(k, '', unreal.MaterialProperty.MP_BASE_COLOR)
    k = L.create_material_expression(x, unreal.MaterialExpressionConstant, -300, 200); k.set_editor_property('r', .95); L.connect_material_property(k, '', unreal.MaterialProperty.MP_ROUGHNESS); L.recompile_material(x); E.save_loaded_asset(x, False)
iv = '/Game/Roubo/Modelos/M_invisivel'          # esconde o cabelo quando o capuz sobe
if not E.does_asset_exist(iv):
    x = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_invisivel', '/Game/Roubo/Modelos', unreal.Material, unreal.MaterialFactoryNew()); L = unreal.MaterialEditingLibrary
    x.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); x.set_editor_property('used_with_skeletal_mesh', True)
    k = L.create_material_expression(x, unreal.MaterialExpressionConstant, -300, 0); k.set_editor_property('r', 0.0); L.connect_material_property(k, '', unreal.MaterialProperty.MP_OPACITY_MASK); L.recompile_material(x); E.save_loaded_asset(x, False)
malha.salvar(M, '/Game/Roubo/Modelos/SM_capuz', lambda n: E.load_asset(mt), nanite=False, colisao=False)
r['pistola_pol'] = dict(r['pistola'])      # a da policia fica como saiu da conta: a pose dela e outra
r['pistola']['pos'] = [7.72, -2.49, .41]      # V39: cabo dentro da palma, escolhido por foto (punho39)
json.dump(r, open(os.path.join(A, 'encaixes.json'), 'w'), indent=1); log('encaixes ok', r['mascara'], r['capuz'])