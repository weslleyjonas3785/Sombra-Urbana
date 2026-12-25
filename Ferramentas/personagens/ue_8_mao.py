# -*- coding: utf-8 -*-
"""PERSONAGENS 8 (dentro da Unreal): fecha os dedos da mao direita em volta do item.
Copia animacoes prontas e troca so os dedos: A_m_ferramenta (punho), A_m_gazua (pinca), A_m_comer_mao (larga), A_m_bandagem_mao e A_m_coletar_mao (pinca).
O lugar do item na palma fica em roubo/pega.json. No osso da mao: X = dedos, Y = polegar, Z = palma."""
import math, os, unreal
E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; ML = unreal.MathLibrary; MQ = ML.multiply_quat_quat
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/Pessoas'], True)
AN = '/Game/Pessoas/Animacoes/A_m_'
# graus de dobra: (base, meio, ponta) dos quatro dedos; (base, meio, ponta) do polegar
PEGA = {'punho': ((62, 72, 40), (38, 25, 30)), 'pinca': ((48, 42, 22), (42, 18, 12)), 'larga': ((30, 42, 28), (30, 18, 18))}
FAZ = [('work_mid', 'ferramenta', 'punho'), ('work_mid', 'gazua', 'pinca'), ('comer', 'comer_mao', 'larga'), ('bandagem', 'bandagem_mao', 'pinca'), ('coletar', 'coletar_mao', 'pinca')]


def Q(r): return r if isinstance(r, unreal.Quat) else r.quaternion()
def inv(q): return unreal.Quat(-q.x, -q.y, -q.z, q.w)
def giro(e, g): k = math.radians(g) / 2; s = math.sin(k); return unreal.Quat(e.x * s, e.y * s, e.z * s, math.cos(k))


for origem, nome, pega in FAZ:
    b = E.load_asset(AN + origem); p = AN + nome
    if E.does_asset_exist(p): E.delete_asset(p)
    s = E.duplicate_asset(AN + origem, p); c = s.get_editor_property('controller'); trilhas = {str(t) for t in AL.get_animation_track_names(b)}; n = AL.get_num_frames(b) + 1; ok = falta = 0
    c.open_bracket(nome, False)
    for d in range(5):
        ossos = ['Bip01-R-Finger%d%s' % (d, x) for x in ('', '1', '2')]; loc = [AL.get_bone_pose_for_frame(b, o, 0, False) for o in ossos]; velho = novo = unreal.Quat(0, 0, 0, 1); soma = 0
        eixo = unreal.Vector(0, -1, 0)
        if d == 0: x = ML.normal(ML.quat_rotate_vector(Q(loc[0].rotation), loc[1].translation), 1e-6); eixo = ML.normal(ML.cross_vector_vector(x, unreal.Vector(0, 0, 1)), 1e-6)
        for o, l, g in zip(ossos, loc, PEGA[pega][1 if d == 0 else 0]):
            soma += g; velho = MQ(velho, Q(l.rotation)); alvo = MQ(giro(eixo, soma), velho); r = MQ(inv(novo), alvo); novo = alvo
            if o not in trilhas: falta += 1; c.add_bone_curve(o, False)
            ok += c.set_bone_track_keys(o, [l.translation] * n, [r] * n, [l.scale3d] * n, False)
    c.close_bracket(False); E.save_loaded_asset(s, False); unreal.log('MAPA mao %s dedos %d de 15, sem trilha %d' % (nome, ok, falta))
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
