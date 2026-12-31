# -*- coding: utf-8 -*-
"""MODELOS 10b (passos.ps1 modelos/ue_10_notebook.py; depois de 10_notebook.py; pode repetir): troca o desenho de SM_notebook pelo aparelho aberto sozinho e faz o SM_tablet com o fechado.
Importar por cima criaria outra malha ao lado (notebook), por isso entra numa pasta provisoria e a malha e copiada."""
import os, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); P = '/Game/Modelos'; T = P + '/_provisorio'; E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
try:
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game', '/Interchange'], True); im = unreal.InterchangeManager.get_interchange_manager_scripted(); GA = unreal.GeometryScript_AssetUtils
    if E.does_directory_exist(T): E.delete_directory(T)
    for n in ('notebook', 'tablet'):
        p = unreal.ImportAssetParameters(); p.is_automated = True; p.override_pipelines = [unreal.SoftObjectPath(P + '/PL_Importar.PL_Importar')]; im.import_asset(T + '/' + n, unreal.InterchangeManager.create_source_data(A + '/pronto/' + n + '.glb'), p)
        de = [m for m in (E.load_asset(a) for a in E.list_assets(T + '/' + n, True)) if isinstance(m, unreal.StaticMesh)][0]; para = E.load_asset('%s/%s/SM_%s' % (P, n, n)); dm = unreal.new_object(unreal.DynamicMesh)
        nomes = [str(s.material_slot_name) for s in de.static_materials]; r = GA.copy_mesh_from_static_mesh_v2(de, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()) if hasattr(GA, 'copy_mesh_from_static_mesh_v2') else GA.copy_mesh_from_static_mesh(de, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        o = unreal.GeometryScriptCopyMeshToAssetOptions(); o.enable_recompute_normals = False; o.enable_recompute_tangents = True; o.replace_materials = True; o.new_materials = [E.load_asset(P + '/notebook/MI_notebook_' + k) for k in nomes]; o.new_material_slot_names = nomes
        GA.copy_mesh_to_static_mesh(dm, para, o, unreal.GeometryScriptMeshWriteLOD()); para.modify(); E.save_loaded_asset(para, False); b = para.get_bounding_box(); log(n, 'min', b.min.to_tuple(), 'max', b.max.to_tuple(), 'tri', para.get_num_triangles(0), nomes, [m.material_interface.get_name() for m in para.static_materials])
    de = None; E.delete_directory(T); log('provisorio apagado', not E.does_directory_exist(T))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()