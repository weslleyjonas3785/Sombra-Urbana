# -*- coding: utf-8 -*-
"""CIDADE 5b (rodar.ps1 cidade/5_bancos.py -Editor): senta motorista e carona na altura certa de cada carro, para a cabeca nunca passar do teto.
Usa modelos/pronto/tetos.json (5_tetos.py) e mede a cabeca de cada pessoa sentada. FOLGA = espaco entre o cabelo e a lataria. Rode depois de 3_povoar.py."""
import json, os, unreal
A = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(A); TE = json.load(open(B + '/modelos/pronto/tetos.json')); E = unreal.EditorAssetLibrary; KM = unreal.MathLibrary; AL = unreal.AnimationLibrary; V = unreal.Vector
FOLGA, CARNE = 3.0, 8.0          # cm: folga do teto; quadril (osso) acima do assento
CAB = json.load(open(B + '/modelos/pronto/cabelos.json'))          # topo do cabelo acima do osso da cabeca, em cada pessoa (5c_cabelos.py)
QUEPE = max(v for k, v in CAB.items() if 'Police' in k)
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
# assento de cada carro, medido no modelo: x do quadril e altura do estofado (m)
BANCO = dict(luxo_laranja=(-.10, .22), luxo_azul=(-.02, .30), luxo_jdm=(-.10, .38), sedan2010=(.08, .46), mazda3=(.08, .515), sedan83=(.12, .61), sedan80s=(.12, .47), japones86=(.10, .46), jipe_g=(.08, .80), picape_jp=(.40, .83), picape78=(.10, .44), ranger=(.32, .82), van=(1.10, .98),
             pol_crown=(.14, .57), pol_charger=(.08, .49), pol_ranger=(.32, .82), pol_suv=(.1, .64))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mapa/Ilhas'); al = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); guarda = {}


def osso(an, m, b):
    if (an, b) in guarda: return guarda[an, b]
    T, k = None, b; q = E.load_asset(an)
    while k and k != 'None': x = AL.get_bone_pose_for_frame(q, k, 0, False); T = x if T is None else KM.compose_transforms(T, x); k = str(SM.get_bone_parent(m, k))
    p = T.translation; guarda[an, b] = (p.y, -p.x, p.z); return guarda[an, b]


vistos = {}; n = 0; JOG = E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_08')


def senta(c, an, m, lado):      # onde por o corpo e o tamanho dele, para a cabeca ficar FOLGA abaixo do teto
    bx, bz = BANCO.get(c, (.06, .46)); ha, ca = osso(an, m, 'Bip01-Pelvis'), osso(an, m, 'Bip01-Head'); alto = ca[2] - ha[2] + (max(QUEPE, CAB.get(m.get_name(), 24)) if c.startswith('pol_') else CAB.get(m.get_name(), 24)); xc = bx * 100 + ca[0] - ha[0]
    t = [100 * v for k, v in TE[c].items() if abs(int(k) * 10 - xc) <= 11]; teto = min(t) if t else 100 * max(TE[c].values())
    e = min(1.0, max(.76, (teto - FOLGA - bz * 100) / (alto + CARNE))); z = min(bz * 100 + CARNE * e, teto - FOLGA - alto * e)
    vistos.setdefault((c, an.split('_')[-1]), 'teto %.0f alto da cabeca %.0f assento %.0f quadril %.0f tamanho %.2f' % (teto, z + alto * e, bz * 100, z, e)); return V(bx * 100 - ha[0] * e, lado * 37 - ha[1] * e, z - ha[2] * e), e


for a in al:
    if not a.get_class().get_name().startswith('BP_Carro'): continue
    # primeiro mede tudo, depois grava: gravar no carro recria as pecas dele
    c = str(a.get_editor_property('Modelo')); p, e = senta(c, '/Game/Pessoas/Animacoes/A_m_volante', JOG, -1); h = osso('/Game/Pessoas/Animacoes/A_m_volante', JOG, 'Bip01-Pelvis'); por = dict(PosJ=p, EscJ=e, Quadril=V(p.x + h[0] * e, p.y + h[1] * e, p.z + h[2] * e))
    for nome, mo in (('Motorista', True), ('Carona', False)):
        q = a.get_editor_property(nome); m = q.get_skeletal_mesh_asset(); d = q.get_editor_property('animation_data').get_editor_property('anim_to_play'); g = 'f' if m and 'Female' in m.get_name() else 'm'
        an = d.get_path_name().split('.')[0] if d else '/Game/Pessoas/Animacoes/A_%s_%s' % (g, 'dirigindo' if mo else 'passageiro'); p, e = senta(c, an, m or E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_01'), -1 if mo else 1); por['Pos' + ('M' if mo else 'C')] = p; por['Esc' + ('M' if mo else 'C')] = e; n += 1
    a.modify()
    for k, v in por.items(): a.set_editor_property(k, v)
    for nome, k in (('Motorista', 'M'), ('Carona', 'C')): q = a.get_editor_property(nome); e = por['Esc' + k]; q.set_relative_scale3d(V(e, e, e)); q.set_relative_location(por['Pos' + k], False, False)
    if abs(a.get_editor_property('PosC').z - por['PosC'].z) > .1: log('NAO GRAVOU', a.get_actor_label())
for c, x in sorted(vistos.items()): log(c, x)
log('pessoas sentadas', n, 'salvo', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()