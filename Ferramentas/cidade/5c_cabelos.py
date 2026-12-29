# -*- coding: utf-8 -*-
"""CIDADE 5c (rodar.ps1 cidade/5c_cabelos.py -Editor): quanto o topo do cabelo (ou quepe) de cada pessoa passa do osso da cabeca. Grava modelos/pronto/cabelos.json, lido por 5_bancos.py."""
import json, os, traceback, unreal
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = unreal.EditorAssetLibrary; R = {}; GS = unreal.GeometryScript_AssetUtils; SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); KM = unreal.MathLibrary
try:
    for p in E.list_assets('/Game/Pessoas/Modelos', True):
        n = p.split('.')[-1]; m = E.load_asset(p)
        if not isinstance(m, unreal.SkeletalMesh): continue
        d = unreal.DynamicMesh(); GS.copy_mesh_from_skeletal_mesh(m, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); bx = unreal.GeometryScript_MeshQueries.get_mesh_bounding_box(d)
        a = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0)); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(m); h = c.get_socket_location('Bip01-Head'); a.destroy_actor(); R[n] = round(bx.max.z - h.z, 1)
    json.dump(R, open(B + '/modelos/pronto/cabelos.json', 'w'), indent=1); unreal.log('MAPA cabelos ' + ' '.join('%s=%s' % (k.replace('SKM_', ''), v) for k, v in sorted(R.items(), key=lambda x: -x[1])))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()