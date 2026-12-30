# -*- coding: utf-8 -*-
"""PERSONAGENS 21 (rodar.ps1 personagens/ue_21_mascaras.py -Editor, depois de 21_mascaras.py): SM_mascara_<nome> ja no espaco do osso Bip01-Head da touca, texturas, materiais e a touca vermelha.
Quem veste: roubo/jogador.bp, PoeMasc. Lista das opcoes: MatTouca e MalhaMasc em roubo/2_blueprints.py."""
import json, os, sys, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.path.insert(0, os.path.join(os.path.dirname(A), 'mapa')); import malha
E, T, ML, KM = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary, unreal.MathLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); D = '/Game/Pessoas/Mascaras'


def textura(arq, nome):
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = arq, D, nome; t.automated, t.replace_existing, t.save = True, True, False; T.import_asset_tasks([t]); x = E.load_asset(D + '/' + nome); x.set_editor_property('max_texture_size', 1024); E.save_loaded_asset(x, False); return x


def faz():
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); E.make_directory(D); p = D + '/M_Mascara'
    if E.does_asset_exist(p): m = E.load_asset(p)
    else:
        m = T.create_asset('M_Mascara', D, unreal.Material, unreal.MaterialFactoryNew()); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); k = ML.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 0); k.set_editor_property('parameter_name', 'Cor')
        k.set_editor_property('texture', E.load_asset('/Engine/EngineResources/DefaultTexture')); ML.connect_material_property(k, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR); ML.connect_material_property(k, 'A', unreal.MaterialProperty.MP_OPACITY_MASK)
        k = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 300); k.set_editor_property('r', .42); ML.connect_material_property(k, '', unreal.MaterialProperty.MP_ROUGHNESS); ML.recompile_material(m); E.save_loaded_asset(m, False)
    def inst(nome, pai, tex):
        q = D + '/' + nome; i = E.load_asset(q) if E.does_asset_exist(q) else T.create_asset(nome, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i, pai); ML.set_material_instance_texture_parameter_value(i, 'Cor', tex); return i
    ori = E.load_asset('/Game/Pessoas/Materiais/MI_ladrao_touca'); v = inst('MI_touca_vermelha', ori, textura(A + '/mascaras/T_touca_vermelha.png', 'T_touca_vermelha'))
    for n in ('Aspereza', 'Brilho'): ML.set_material_instance_scalar_parameter_value(v, n, ML.get_material_instance_scalar_parameter_value(ori, n))
    ML.set_material_instance_parent(v, ori.get_editor_property('parent')); E.save_loaded_asset(v, False)
    a = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(E.load_asset('/Game/Pessoas/Modelos/SKM_Touca')); h = c.get_socket_transform('Bip01-Head', unreal.RelativeTransformSpace.RTS_COMPONENT); log('osso da cabeca', h.translation, h.scale3d); a.destroy_actor()
    for n in ('palhaco', 'caveira', 'demonio', 'coelho'):
        mi = inst('MI_mascara_' + n, m, textura(A + '/mascaras/T_mascara_%s.png' % n, 'T_mascara_' + n)); E.save_loaded_asset(mi, False); d = json.load(open(A + '/mascaras/%s.json' % n)); M = malha.Malha(); V = unreal.Vector
        M.v = [tuple(x / 100 for x in KM.inverse_transform_location(h, V(*p)).to_tuple()) for p in d['v']]; M.n = [KM.inverse_transform_direction(h, V(*p)).to_tuple() for p in d['n']]; M.uv = [tuple(q) for q in d['uv']]; M.cor = [(1, 1, 1, 1)] * len(M.v); M.tri = [(x, z, y) for x, y, z in d['t']]; M.mats = ['m']; M.tm = [0] * len(M.tri)
        malha.salvar(M, D + '/SM_mascara_' + n, lambda q: mi, nanite=False, colisao=False); b = E.load_asset(D + '/SM_mascara_' + n).get_bounding_box(); log(n, 'de', b.min, 'a', b.max)
    log('mascaras ok')


try: faz()
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()