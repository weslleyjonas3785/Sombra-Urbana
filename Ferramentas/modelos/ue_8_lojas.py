# -*- coding: utf-8 -*-
"""MODELOS 8 (rodar.ps1 modelos/ue_8_lojas.py -Editor -limite 1500): traz as pecas de loja baixadas da Fab (gratis, licenca padrao; creditos em CREDITOS.md)
para /Game/Lojas/<mercado|padaria|diner>. Entrada: modelos/original/lojas/<kit>/**.glb. Depois roubo/3p_lojas.py monta os interiores. LOJAS_SO=mercado refaz so um."""
import glob, os, time, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/original/lojas/'; P = '/Game/Lojas'; E = unreal.EditorAssetLibrary; t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game', '/Interchange'], True)
so = [x for x in os.environ.get('LOJAS_SO', '').split(',') if x] or ['mercado', 'padaria', 'diner', 'protecao']
try:
    pl = P + '/PL_Lojas'
    if E.does_asset_exist(pl): E.delete_asset(pl)
    x = E.duplicate_asset('/Interchange/Pipelines/DefaultGLTFAssetsPipeline', pl); mp = x.mesh_pipeline
    en = type(mp.get_editor_property('combine_static_meshes_behavior')); nomes = [v for v in dir(en) if v.isupper()]; log(nomes)
    mp.set_editor_property('combine_static_meshes_behavior', next(getattr(en, v) for v in nomes if 'NONE' in v or 'NOT' in v or 'KEEP' in v)); mp.set_editor_property('build_nanite', False)
    E.save_loaded_asset(x, False); im = unreal.InterchangeManager.get_interchange_manager_scripted()
    for kit in so:
        for f in sorted(glob.glob(A + kit + '/**/*.glb', recursive=True)):
            f = f.replace('\\', '/'); n = os.path.basename(f)[:-4]
            if '_Arch_' in n: continue
            p = unreal.ImportAssetParameters(); p.is_automated = True; p.replace_existing = True; p.override_pipelines = [unreal.SoftObjectPath(pl + '.PL_Lojas')]
            im.import_asset('%s/%s' % (P, kit), unreal.InterchangeManager.create_source_data(f), p)
        tot = tx = 0
        for a in E.list_assets('%s/%s' % (P, kit), True):
            o = E.load_asset(a)
            if isinstance(o, unreal.StaticMesh): tot += 1
            elif isinstance(o, unreal.Texture2D):
                tx += 1
                if max(o.blueprint_get_size_x(), o.blueprint_get_size_y()) > 1024: o.set_editor_property('max_texture_size', 1024)
        E.save_directory('%s/%s' % (P, kit), True, True); log(kit, 'malhas', tot, 'texturas', tx)
        for a in E.list_assets('%s/%s' % (P, kit), True)[:12]: log('  ', a)
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
