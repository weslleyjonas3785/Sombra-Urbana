# -*- coding: utf-8 -*-
"""CIDADE 5 (rodar.ps1 cidade/5_sosia.py -Editor): ninguem na rua tem o corpo do jogador (Male_Adult_08), e a pele em volta dos olhos da balaclava e a dele."""
import os, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = os.path.dirname(A) + '/personagens/original/Military_Male_01/lad_head_color.tga', '/Game/Pessoas/Texturas', 'T_ladrao_head'; t.automated, t.replace_existing, t.save = True, True, False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = E.load_asset('/Game/Pessoas/Texturas/T_ladrao_head'); x.set_editor_property('max_texture_size', 2048); E.save_loaded_asset(x, False)
LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LS.load_level('/Game/Mapa/Ilhas'); novo = E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_04'); n = 0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for c in a.get_components_by_class(unreal.SkeletalMeshComponent):
        m = c.get_skeletal_mesh_asset()
        if m and m.get_name() == 'SKM_Male_Adult_08': a.modify(); c.set_skeletal_mesh_asset(novo); n += 1
log('trocados', n, 'salvo', LS.save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
