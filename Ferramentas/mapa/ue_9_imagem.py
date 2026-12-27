# -*- coding: utf-8 -*-
"""MAPA 9 (rodar.ps1 mapa/ue_9_imagem.py -Editor): cores vivas e imagem nitida. Muda o PosProcesso e a LuzDoCeu do mapa Ilhas. Rode depois de ue_4_nivel.py.
A resolucao cheia vem de AplicaAjustes (roubo/jogador.bp); nitidez e texturas, de Config/DefaultEngine.ini."""
import os, traceback, unreal
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
try:
    at = {a.get_actor_label(): a for a in AS.get_all_level_actors()}; pp = at['PosProcesso']; pp.modify(); st = pp.get_editor_property('settings'); V4 = unreal.Vector4
    for k, v in dict(color_saturation=V4(1.0, 1.0, 1.0, 1.20), color_contrast=V4(1.0, 1.0, 1.0, 1.06), color_gain=V4(1.02, 1.0, .97, 1.05), color_saturation_shadows=V4(1.0, 1.0, 1.0, 1.05), color_gamma_shadows=V4(1.0, 1.0, 1.02, 1.06),
                     auto_exposure_min_brightness=.5, auto_exposure_max_brightness=3.5, auto_exposure_bias=.8, bloom_intensity=.5, vignette_intensity=.18, motion_blur_amount=.08, film_toe=.5).items():
        try: st.set_editor_property('override_' + k, True); st.set_editor_property(k, v)
        except Exception as x: log('sem', k, x)
    pp.set_editor_property('settings', st); c = at['LuzDoCeu'].light_component; c.modify(); c.set_editor_property('intensity', 1.35)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False); log('imagem ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()