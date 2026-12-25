# -*- coding: utf-8 -*-
"""ROUBO 1b (rodar.ps1 roubo/1b_pose_arma.py): a pose de segurar arma usa so do peito para cima. Troca o osso do boneco da Epic (spine_01) pelo do nosso esqueleto."""
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
for k in ('ABP_TP_Pistol_RB', 'ABP_TP_Rifle_RB'):
    b = E.load_asset('/Game/Roubo/Anim/' + k); g = next(x for x in B.list_graphs(b) if x.get_name() == 'AnimGraph')
    for n in B.find_nodes(g, ''):
        if 'Layered' not in str(n.get_node_title()): continue
        q = n.get_editor_property('node'); t = q.export_text(); print(t[:600])
        novo = t.replace('spine_01', 'Bip01-Spine1').replace('spine_02', 'Bip01-Spine1').replace('Spine_01', 'Bip01-Spine1')
        q.import_text(novo); n.set_editor_property('node', q); unreal.log('MAPA %s antes %s | depois %s' % (k, t[t.find('LayerSetup'):][:160], n.get_editor_property('node').export_text()[t.find('LayerSetup'):][:160]))
    unreal.BlueprintEditorLibrary.compile_blueprint(b); E.save_loaded_asset(b, False)
# a trava de raiz ergue o corpo uns 75 cm ao andar e pular (no nosso esqueleto a raiz de referencia fica no quadril)
n = 0
for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Roubo/Anim', True):
    if str(a.asset_class_path.asset_name) != 'AnimSequence': continue
    q = a.get_asset()
    if q.get_editor_property('force_root_lock') or q.get_editor_property('enable_root_motion'): q.set_editor_property('force_root_lock', False); q.set_editor_property('enable_root_motion', False); E.save_loaded_asset(q, False); n += 1
unreal.log('MAPA pose ok, raiz destravada em %d' % n)