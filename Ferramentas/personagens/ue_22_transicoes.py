"""So le: quanto tempo cada animacao do jogador leva para passar de um estado para o outro (ABP_*_RB)."""
import unreal
R0 = '/Game/Roubo/Anim/'
for n in ('ABP_Unarmed_RB', 'ABP_TP_Pistol_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Escopeta_RB', 'ABP_Ferido_RB'):
    unreal.EditorAssetLibrary.load_asset(R0 + n)
    for q in unreal.ObjectIterator(unreal.AnimStateTransitionNode):
        if not q.get_path_name().startswith(R0 + n + '.'): continue
        r = {}
        for k in ('crossfade_duration', 'blend_mode', 'logic_type', 'automatic_rule_based_on_sequence_player_in_state'):
            try: r[k] = str(q.get_editor_property(k))
            except Exception as e: r[k] = 'nao le'
        unreal.log('MAPA TRANS %s %s %s' % (n, q.get_name(), r))
b = unreal.EditorAssetLibrary.load_asset(R0 + 'BS_Idle_Walk_Run_RB')
for k in ('interpolation_param', 'target_weight_interpolation_speed_per_sec', 'blend_parameters'):
    try: unreal.log('MAPA TRANS BS %s %s' % (k, b.get_editor_property(k)))
    except Exception as e: unreal.log('MAPA TRANS BS %s nao le' % k)import os
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
