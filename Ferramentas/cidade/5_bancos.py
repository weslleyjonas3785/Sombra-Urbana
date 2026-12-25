# -*- coding: utf-8 -*-
"""CIDADE 5b (rodar.ps1 cidade/5_bancos.py -Editor): senta motorista e carona na altura certa de cada carro, para a cabeca nunca passar do teto.
Usa modelos/pronto/tetos.json (5_tetos.py) e mede a cabeca de cada pessoa sentada. FOLGA = espaco entre o cabelo e a lataria. Rode depois de 3_povoar.py."""
import json, os, unreal
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(A); TE = json.load(open(B + '/modelos/pronto/tetos.json')); E = unreal.EditorAssetLibrary; KM = unreal.MathLibrary; AL = unreal.AnimationLibrary; V = unreal.Vector
FOLGA, CABELO, PISO = 7.0, 13.0, 27.0          # cm: folga do teto; topo do cabelo acima do osso da cabeca; quadril nunca abaixo disto
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
BANCO = dict(jipe_g=(.05, .78), picape_jp=(.35, .62), picape78=(.2, .5), ranger=(.3, .82), van=(1.2, .95), pol_ranger=(.3, .82), pol_suv=(.1, .72))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mapa/Ilhas'); al = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); guarda = {}


def osso(an, m, b):
    if (an, b) in guarda: return guarda[an, b]
    T, k = None, b; q = E.load_asset(an)
    while k and k != 'None': x = AL.get_bone_pose_for_frame(q, k, 0, False); T = x if T is None else KM.compose_transforms(T, x); k = str(SM.get_bone_parent(m, k))
    p = T.translation; guarda[an, b] = (p.y, -p.x, p.z); return guarda[an, b]


vistos = {}; n = 0
for a in al:
    if not a.get_class().get_name().startswith('BP_Carro'): continue
    c = str(a.get_editor_property('Modelo')); bx, bz = BANCO.get(c, (.02, .47))
    for q in a.get_components_by_class(unreal.SkeletalMeshComponent):
        if q.get_name() not in ('Motorista', 'Carona'): continue
        m = q.get_skeletal_mesh_asset(); d = q.get_editor_property('animation_data').get_editor_property('anim_to_play')
        g = 'f' if m and 'Female' in m.get_name() else 'm'; an = d.get_path_name().split('.')[0] if d else '/Game/Pessoas/Animacoes/A_%s_%s' % (g, 'dirigindo' if q.get_name() == 'Motorista' else 'passageiro'); m = m or E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_01')
        ha, ca = osso(an, m, 'Bip01-Pelvis'), osso(an, m, 'Bip01-Head'); alto = ca[2] - ha[2] + CABELO; xc = bx * 100 + ca[0] - ha[0]
        t = [100 * v for k, v in TE[c].items() if abs(int(k) * 10 - xc) <= 14 and v > .88 * max([w for j, w in TE[c].items() if abs(int(j) * 10 - xc) <= 34] or [0])]; teto = min(t) if t else 100 * max(TE[c].values())
        z = min(bz * 100, teto - FOLGA - alto); e = 1.0
        if z < PISO: e = max(.8, (teto - FOLGA - PISO) / alto); z = teto - FOLGA - alto * e
        q.modify(); q.set_relative_scale3d(V(e, e, e)); lado = -1 if q.get_name() == 'Motorista' else 1
        q.set_relative_location(V(bx * 100 - ha[0] * e, lado * 37 - ha[1] * e, z - ha[2] * e), False, False); n += 1
        vistos.setdefault(c, 'teto %.0f cabeca antes %.0f agora %.0f quadril %.0f tamanho %.2f' % (teto, bz * 100 + alto, z + alto * e, z, e))
for c, x in sorted(vistos.items()): log(c, x)
log('pessoas sentadas', n, 'salvo', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()