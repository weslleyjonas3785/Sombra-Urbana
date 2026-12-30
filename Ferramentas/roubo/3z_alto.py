# -*- coding: utf-8 -*-
"""ROUBO 3z (rodar.ps1 roubo/3z_alto.py -Editor; rode depois de 3u_casas.py; pode repetir): os interiores das casas da imobiliaria ficam a 600 m de altura.
Tudo o que esta la em cima so e desenhado a menos de 150 m, para ninguem ver as salas flutuando no ceu da cidade."""
import os, unreal
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); LONGE = 15000.0; n = {}
for a in AS.get_all_level_actors():
    if not a or a.get_actor_location().z < 30000: continue
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        if a.get_actor_label() in ('Sol', 'LuzDoCeu', 'Nuvens', 'Atmosfera', 'Neblina', 'PosProcesso'): continue
        c.modify(); c.set_editor_property('ld_max_draw_distance', LONGE); k = str(a.get_folder_path()); n[k] = n.get(k, 0) + 1
unreal.log('MAPA pecas la em cima ' + str(n)); assert n, 'nada no alto'
unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'); unreal.log('MAPA alto pronto')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()