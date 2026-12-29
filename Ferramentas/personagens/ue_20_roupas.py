# -*- coding: utf-8 -*-
"""ROUPAS DO JOGADOR (rodar.ps1 personagens/ue_20_roupas.py -Editor): importa as pecas de 20_roupas.py, cria o material M_Roupa (corpo + camisa + calca + sapato pela mascara)
e uma copia para cada combinacao: MI_roupa_<camisa 0-5><calca 0-5><sapato 0-3>. Quem veste e jogador.bp (TrocaRoupa, PoeTouca); a lista fica em roubo/2_blueprints.py (Roupas)."""
import os, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); E, T, ML = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary; PG = '/Game/Pessoas'
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); P = unreal.MaterialProperty


def tex(n):
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = A + '/original/Male_Adult_08/%s.tga' % n, PG + '/Texturas', 'T_' + n; t.automated, t.replace_existing, t.save = True, True, False
    T.import_asset_tasks([t]); x = E.load_asset(PG + '/Texturas/T_' + n)
    if n == 'roupa_mascara': x.set_editor_property('srgb', False); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
    E.save_loaded_asset(x, False); return x


o = E.load_asset(PG + '/Texturas/T_m014_body_color'); mk = tex('roupa_mascara'); tx = {k: [o] + [tex('%s_%d' % (k, i)) for i in range(1, n)] for k, n in (('camisa', 6), ('calca', 6), ('sapato', 4))}; cor = [tex('cor_' + c) for c in 'rgb']
p = PG + '/Materiais/M_Roupa'
m = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset('M_Roupa', PG + '/Materiais', unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m); m.set_editor_property('used_with_skeletal_mesh', True)


def am(nome, t, y, tipo=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR):
    c = ML.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, y); c.set_editor_property('parameter_name', nome); c.set_editor_property('texture', t); c.set_editor_property('sampler_type', tipo); return c


ma = am('Mascara', mk, -300, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS); ant = am('Cor', o, 0)
for i, (k, c) in enumerate((('Camisa', 'R'), ('Calca', 'G'), ('Sapato', 'B'))):
    q = am(k, o, 300 * (i + 1)); l = ML.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -500 + 150 * i, 200 * i); ML.connect_material_expressions(ant, 'RGB' if i == 0 else '', l, 'A'); ML.connect_material_expressions(q, 'RGB', l, 'B'); ML.connect_material_expressions(ma, c, l, 'Alpha'); ant = l
ML.connect_material_property(ant, '', P.MP_BASE_COLOR); ML.connect_material_property(am('Relevo', E.load_asset(PG + '/Texturas/T_m014_body_normal'), 1300, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), 'RGB', P.MP_NORMAL)
mi0 = E.load_asset(PG + '/Materiais/MI_m014_body')
for n, pr, y in (('Aspereza', P.MP_ROUGHNESS, 1600), ('Brilho', P.MP_SPECULAR, 1700)): s = ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, y); s.set_editor_property('parameter_name', n); s.set_editor_property('default_value', ML.get_material_instance_scalar_parameter_value(mi0, n)); ML.connect_material_property(s, '', pr)
ML.recompile_material(m); E.save_loaded_asset(m, False)


def inst(nome, ts):
    p = PG + '/Materiais/MI_' + nome; mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset('MI_' + nome, PG + '/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, m); [ML.set_material_instance_texture_parameter_value(mi, k, t) for k, t in zip(('Camisa', 'Calca', 'Sapato'), ts)]; ML.update_material_instance(mi); E.save_loaded_asset(mi, False)


inst('roupa_recorte', cor); n = 0
for a in range(6):
    for b in range(6):
        for c in range(4): inst('roupa_%d%d%d' % (a, b, c), (tx['camisa'][a], tx['calca'][b], tx['sapato'][c])); n += 1
unreal.log('MAPA combinacoes de roupa %d' % n)
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
