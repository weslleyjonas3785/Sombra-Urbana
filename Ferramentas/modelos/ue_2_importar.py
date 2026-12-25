# -*- coding: utf-8 -*-
"""MODELOS 2 (dentro da Unreal, rodar.ps1 modelos/ue_2_importar.py -Editor): traz pronto/*.glb para /Game/Modelos/<nome>/SM_<nome>.
Carros ganham 3 niveis de detalhe. SO=nome1,nome2 na variavel MODELOS_SO refaz so alguns."""
import glob, json, os, time, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); P = '/Game/Modelos'
E = unreal.EditorAssetLibrary; t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game', '/Interchange'], True)
SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
med = json.load(open(A + '/pronto/medidas.json')); so = [x for x in os.environ.get('MODELOS_SO', '').split(',') if x]
pl = P + '/PL_Importar'
if E.does_asset_exist(pl): E.delete_asset(pl)
if True:
    x = E.duplicate_asset('/Interchange/Pipelines/DefaultGLTFAssetsPipeline', pl)
    en = type(x.mesh_pipeline.get_editor_property('combine_static_meshes_behavior')); log([v for v in dir(en) if v.isupper()]); x.mesh_pipeline.set_editor_property('combine_static_meshes_behavior', en.ALL if hasattr(en, 'ALL') else [getattr(en, v) for v in dir(en) if v.isupper() and 'ALL' in v][0]); x.mesh_pipeline.set_editor_property('build_nanite', False)
    try: x.mesh_pipeline.set_editor_property('collision', False)
    except Exception as e: log(e)
    E.save_loaded_asset(x, False)
im = unreal.InterchangeManager.get_interchange_manager_scripted()
for f in sorted(glob.glob(A + '/pronto/*.glb')):
    n = os.path.basename(f)[:-4]; pasta = P + '/' + n
    if so and n.replace('_roda', '') not in so: continue
    if E.does_asset_exist(pasta + '/SM_' + n) and not so: continue
    p = unreal.ImportAssetParameters(); p.is_automated = True; p.replace_existing = True
    p.override_pipelines = [unreal.SoftObjectPath(pl + '.PL_Importar')]
    im.import_asset(pasta, unreal.InterchangeManager.create_source_data(f), p)
    ms = [E.load_asset(a) for a in E.list_assets(pasta, True)]; ms = [m for m in ms if isinstance(m, unreal.StaticMesh)]
    if len(ms) != 1: log('ATENCAO', n, 'malhas', [m.get_name() for m in ms])
    if not ms: continue
    m = ms[0]
    if m.get_name() != 'SM_' + n: E.rename_asset(m.get_path_name().split('.')[0], pasta + '/SM_' + n); m = E.load_asset(pasta + '/SM_' + n)
    if n.replace('_roda', '') in med and med[n.replace('_roda', '')].get('rodas'):
        o = unreal.EditorScriptingMeshReductionOptions(); o.reduction_settings = [unreal.EditorScriptingMeshReductionSettings(1.0, 1.0), unreal.EditorScriptingMeshReductionSettings(.4, .35), unreal.EditorScriptingMeshReductionSettings(.12, .12)]; o.auto_compute_lod_screen_size = False
        SM.set_lods_with_notification(m, o, False)
    E.save_directory(pasta, True, True); b = m.get_bounding_box()
    log(n, 'min', [round(v) for v in b.min.to_tuple()], 'max', [round(v) for v in b.max.to_tuple()], 'tri', m.get_num_triangles(0), [str(s.material_slot_name) for s in m.static_materials][:9], m.get_material(0).get_base_material().get_path_name().split('.')[-1] if m.get_material(0) else None)
log('modelos ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
