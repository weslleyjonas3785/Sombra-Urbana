# -*- coding: utf-8 -*-
"""TOUCA (rodar.ps1 personagens/6b_touca.py -Editor, depois de ue_6_ladrao.py e antes de roubo/2_blueprints.py): SKM_Touca = so a cabeca de balaclava do SKM_Ladrao.
O corpo militar sai do modelo: escondido por material ele piscava por um instante quando o jogador punha a mascara."""
import os, traceback, unreal
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); P = '/Game/Pessoas/Modelos/'
try:
    if E.does_asset_exist(P + 'SKM_Touca'): E.delete_asset(P + 'SKM_Touca')
    sm = E.duplicate_asset(P + 'SKM_Ladrao', P + 'SKM_Touca'); S = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); n = S.get_lod_count(sm)
    if n > 1: log('lods', n, S.remove_lods(sm, list(range(1, n))))
    D = unreal.DynamicMesh(); F = unreal.GeometryScript_AssetUtils; F.copy_mesh_from_skeletal_mesh(sm, D, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); Q = unreal.GeometryScript_MeshQueries; log('antes', D.get_triangle_count())
    for i, m in enumerate(sm.materials):
        if 'head' not in str(m.material_slot_name).lower(): log(m.material_slot_name, unreal.GeometryScript_Materials.delete_triangles_by_material_id(D, i)[-1] if 1 else 0)
    log('depois', D.get_triangle_count()); o = unreal.GeometryScriptCopyMeshToAssetOptions(); o.set_editor_property('emit_transaction', False); o.set_editor_property('enable_recompute_normals', False); o.set_editor_property('enable_recompute_tangents', False)
    r = F.copy_mesh_to_skeletal_mesh(D, sm, o, unreal.GeometryScriptMeshWriteLOD()); log('gravou', r, S.get_num_verts(sm, 0), 'lods', S.get_lod_count(sm), [str(m.material_slot_name) for m in sm.materials]); E.save_loaded_asset(sm, False); log('touca ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
