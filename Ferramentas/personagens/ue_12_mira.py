# -*- coding: utf-8 -*-
"""PERSONAGENS 12 (rodar.ps1 personagens/ue_12_mira.py -Editor): tronco firme na mira. A camada de cima do corpo (coluna, bracos e arma) dos ABP com arma
passa a valer no espaco do corpo inteiro: as pernas andam de lado ou de costas e a arma continua para a frente. Rode depois de ue_9_mocap.py parte 2."""
import os, unreal
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
for abp in ('ABP_TP_Pistol_RB', 'ABP_TP_Rifle_RB'):
    c = '/Game/Roubo/Anim/' + abp; bp = E.load_asset(c)
    for q in unreal.ObjectIterator(unreal.AnimGraphNode_LayeredBoneBlend):
        if not q.get_path_name().startswith(c + '.'): continue
        k = q.get_editor_property('node'); k.set_editor_property('mesh_space_rotation_blend', True); q.set_editor_property('node', k); log(abp, 'tronco firme', q.get_editor_property('node').get_editor_property('mesh_space_rotation_blend'))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp, False)
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()