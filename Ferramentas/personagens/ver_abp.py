# -*- coding: utf-8 -*-
"""confere as poses de mira para cima e para baixo e a ligacao do AimOffset nos ABP de arma (rodar.ps1 personagens/ver_abp.py -Editor)"""
import os, traceback, unreal
E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; KM = unreal.MathLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); M = E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_08'); D = '/Game/Roubo/Anim/'
def osso(a, b, f=0):
    T, k = None, b
    while k and k != 'None': x = AL.get_bone_pose_for_frame(a, k, f, False); T = x if T is None else KM.compose_transforms(T, x); k = str(SM.get_bone_parent(M, k))
    return [round(v) for v in T.translation.to_tuple()]
try:
    for n in ('MF_Rifle_Idle_ADS_RB', 'MM_Rifle_Idle_ADS_AO_CC_RB', 'MM_Rifle_Idle_ADS_AO_CU_RB', 'MM_Rifle_Idle_ADS_AO_CD_RB', 'MF_Pistol_Idle_ADS1_RB', 'MF_Pistol_Idle_ADS_AO_CU_RB', 'A_mira_fuzil'):
        a = E.load_asset(D + n); log(n, a.get_editor_property('additive_anim_type'), a.get_skeleton().get_name() if hasattr(a, 'get_skeleton') else '', {b: osso(a, b) for b in ('Bip01-Spine2', 'Bip01-Head', 'Bip01-L-Hand', 'Bip01-R-Hand')})
    from editor_toolset.toolsets.blueprint import BlueprintTools as B
    for abp in ('ABP_TP_Pistol_RB', 'ABP_TP_Rifle_RB'):
        for g in B.list_graphs(E.load_asset(D + abp)):
            if g.get_name() != 'AnimGraph': continue
            for q in B.find_nodes(g):
                i = B._get_node_info(q)
                for lado in ('input_pins', 'output_pins'):
                    for p in i.get_editor_property(lado):
                        for c in p.get_editor_property('connected_pins'): log(abp, q.get_name(), lado, p.get_editor_property('name'), '->', c.get_editor_property('node').get_name(), c.get_editor_property('index_id'))
        for q in unreal.ObjectIterator(unreal.AnimGraphNode_LayeredBoneBlend):
            if q.get_path_name().startswith(D + abp + '.'): log(abp, q.get_editor_property('node').export_text()[:900])
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()