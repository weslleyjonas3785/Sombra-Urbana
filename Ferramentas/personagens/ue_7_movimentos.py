# -*- coding: utf-8 -*-
"""PERSONAGENS 7 (rodar.ps1 personagens/ue_7_movimentos.py -Editor): movimentos captados de gente de verdade (Microsoft Rocketbox, MIT).
Antes: baixe os .fbx para original/anim e rode ue_1_importar.py com PESSOAS_SO=anim.
1. poe no lugar as caminhadas novas e mede a velocidade de cada uma (velocidades.json)
2. o jogador (BS_Idle_Walk_Run_RB, sem arma) para, anda e corre com esses movimentos
3. sorteia andar, parar e conversar para cada pessoa do mapa, sem mexer no lugar de ninguem
Partes: PARTE=1,2,3 (padrao: todas)."""
import json, math, os, random, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; ML = unreal.MathLibrary
P = '/Game/Pessoas/Animacoes/A_'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PARTE = os.environ.get('PARTE', '1,2,3').split(',')
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
VJ = A + '/velocidades.json'; VEL = json.load(open(VJ)) if os.path.exists(VJ) else {}
ANDA = ('walk_neutral', 'walk_neutral_01', 'walk_neutral_02', 'walk_neutral_03', 'walk_fast_01', 'walk_stroll_01', 'walk_stroll_02', 'walk_slow_01', 'walk_cool_01', 'walk_self_assured', 'run_neutral', 'run_neutral_01', 'run_fast_01', 'run_fast_02')
tem = lambda g, n: E.does_asset_exist(P + g + '_' + n)
pega = lambda g, n: E.load_asset(P + g + '_' + n)


def parte1():
    for g in 'mf':
        for n in ANDA:
            k = g + '_' + n
            if k in VEL or not tem(g, n): continue
            a = pega(g, n); q = AL.get_num_frames(a); ps = [AL.get_bone_pose_for_frame(a, 'Bip01', f, False) for f in range(q + 1)]
            dx, dy = [(getattr(ps[-1].translation, e) - getattr(ps[0].translation, e)) for e in 'xy']; d = math.hypot(dx, dy); v = d / a.get_play_length()
            if d > 20:
                c = a.get_editor_property('controller'); c.open_bracket('no lugar', False)
                c.set_bone_track_keys('Bip01', [unreal.Vector(p.translation.x - dx * f / q, p.translation.y - dy * f / q, p.translation.z) for f, p in enumerate(ps)], [p.rotation for p in ps], [p.scale3d for p in ps], False); c.close_bracket(False); E.save_loaded_asset(a, False)
            else:       # ja estava no lugar: a velocidade sai do pe que esta no chao
                L = lambda f, l: pe(a, f, l)
                vs = []
                for f in range(0, q):
                    l = min('LR', key=lambda x: L(f, x).z); t = L(f + 1, l) - L(f, l); vs.append(math.hypot(t.x, t.y))
                vs.sort(); v = vs[len(vs) // 2] * q / a.get_play_length()
            VEL[k] = round(v); log(k, 'dura %.2f' % a.get_play_length(), 'velocidade %.0f' % v, 'avanco (%.0f %.0f)' % (dx, dy))
    json.dump(VEL, open(VJ, 'w'), indent=1)


def pe(a, f, l):
    T = None
    for b in ('Bip01', 'Bip01-Pelvis', 'Bip01-Spine', 'Bip01-%s-Thigh' % l, 'Bip01-%s-Calf' % l, 'Bip01-%s-Foot' % l):
        x = AL.get_bone_pose_for_frame(a, b, f, False); T = x if T is None else ML.compose_transforms(x, T)
    return T.translation


def parte2():
    b = E.load_asset('/Game/Roubo/Anim/BS_Idle_Walk_Run_RB'); s = b.get_editor_property('sample_data')
    log('antes', [(x.get_editor_property('animation').get_name(), x.get_editor_property('sample_value').to_tuple(), x.get_editor_property('rate_scale')) for x in s])
    novos = []
    for x in s:
        v = max(x.get_editor_property('sample_value').to_tuple(), key=abs); n = 'idle_neutral_01' if v < 20 else 'walk_neutral' if v < 330 else 'run_neutral'
        x.set_editor_property('animation', pega('m', n)); x.set_editor_property('rate_scale', 1.0 if v < 20 else round(v / VEL.get('m_' + n, {'walk_neutral': 140}.get(n, v)), 3)); novos.append(x)
    b.set_editor_property('sample_data', novos); s = b.get_editor_property('sample_data')
    log('agora', [(x.get_editor_property('animation').get_name(), x.get_editor_property('sample_value').to_tuple(), x.get_editor_property('rate_scale')) for x in s]); E.save_loaded_asset(b, False)


def parte3():
    random.seed(23); LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LS.load_level('/Game/Mapa/Ilhas'); n = c = 0
    rua = ['walk_neutral', 'walk_neutral_01', 'walk_neutral_02', 'walk_neutral_03', 'walk_fast_01', 'walk_stroll_01', 'walk_stroll_02', 'walk_slow_01', 'walk_cool_01', 'walk_self_assured']
    para = ['cell_phone_textmessage', 'idle_look_around_01', 'idle_look_around_02', 'idle_waiting_01', 'idle_waiting_02', 'idle_neutral_01', 'idle_scratch_head_01', 'idle_stretch_arms_01', 'idle_touch_face_01', 'idle_breathe_01']
    fala = ['gestic_talk_neutral_01', 'gestic_talk_neutral_03', 'gestic_talk_excited_01', 'gestic_talk_relaxed_01', 'gestic_talk_angry_01', 'gestic_laugh_low']; ouve = ['gestic_listen_neutral_01', 'gestic_listen_accept_01', 'gestic_listen_relaxed_01']
    troca = {'gestic_talk_neutral_01': fala, 'gestic_listen_neutral_01': ouve, 'idle_waiting_01': ['idle_waiting_01', 'idle_waiting_02', 'idle_nervous_01', 'idle_breathe_01'], 'idle_look_around_01': ['idle_look_around_01', 'idle_look_around_02', 'idle_touch_face_01'],
             'sit_table_idle_neutral_01': ['sit_table_idle_neutral_01', 'sit_table_idle_relaxed_01', 'sit_table_gestic_shrug_01'], 'sit_chair_idle_neutral_01': ['sit_chair_idle_neutral_01', 'sit_chair_idle_relaxed_01']}

    def outro(an):
        if not an: return None
        g, k = an.get_name()[2], an.get_name()[4:]; op = [x for x in troca.get(k, ()) if tem(g, x)]; return pega(g, random.choice(op)) if op else None
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_class().get_name().startswith('BP_Pedestre'):
            g = 'f' if a.get_editor_property('Mulher') else 'm'; pm = a.get_editor_property('Pm'); a.modify()
            if a.get_editor_property('Fixo'):
                x = outro(a.get_editor_property('AnimFixo'))
                if x: a.set_editor_property('AnimFixo', x); c += 1
            elif not pm:
                k = random.choice([x for x in (rua if not a.get_editor_property('Interno') else ['walk_stroll_01', 'walk_stroll_02', 'walk_slow_01']) if tem(g, x) and VEL.get(g + '_' + x)]); v = float(VEL[g + '_' + k])
                for p, w in dict(AnimAnda=pega(g, k), VelNatural=v, VelBase=min(165.0, max(75.0, v * random.uniform(.94, 1.08)))).items(): a.set_editor_property(p, w)
                if not a.get_editor_property('Interno'): a.set_editor_property('AnimPara', pega(g, random.choice([x for x in para if tem(g, x)])))
            if tem(g, 'cell_phone_talk_02') and random.random() < .5: a.set_editor_property('AnLiga', pega(g, 'cell_phone_talk_02'))
            n += 1
        elif isinstance(a, unreal.SkeletalMeshActor):
            k = a.get_component_by_class(unreal.SkeletalMeshComponent); d = k.get_editor_property('animation_data'); x = outro(d.get_editor_property('anim_to_play'))
            if x: d.set_editor_property('anim_to_play', x); d.set_editor_property('saved_position', random.uniform(0, x.get_play_length())); a.modify(); k.set_editor_property('animation_data', d); c += 1
    log('pessoas com movimento novo', n, 'conversas e poses trocadas', c, 'salvo', LS.save_current_level())


try:
    for p in PARTE: globals()['parte' + p]()
    log('movimentos ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
