# -*- coding: utf-8 -*-
"""MODELOS 10 (rodar.ps1 modelos/ue_10_cabine.py -Editor; depois ue_7_estrago.py): V39, os bancos aparecem. Vidro mais claro em todos os carros, bancos e forro menos pretos,
e a picape ranger (vidro e lataria na mesma textura) ganha M_ModeloRanger: M_Modelo + vidro pontilhado onde ranger_vidro.png e branco."""
import os, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty; B = '/Game/Modelos/Base/'; LC = unreal.LinearColor
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
CARROS = 'sedan2010 mazda3 sedan83 sedan80s japones86 jipe_g picape_jp picape78 van luxo_jdm luxo_azul luxo_laranja pol_crown pol_charger'.split()
BANCO = {'sedan2010': ('solar_void',), 'sedan83': ('interior_void',), 'picape_jp': ('void', 'void_0')}
JANELA = {'luxo_jdm': ('UCB_Lights_and_Glass_Transperent',), 'pol_crown': ('glass',)}      # janela de verdade que veio com .8 (farol e lanterna ficam)
try:
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/Modelos'], True)
    for n in CARROS:
        sm = E.load_asset('/Game/Modelos/%s/SM_%s' % (n, n)); r = []
        for q in sm.static_materials:
            m, k = q.material_interface, str(q.material_slot_name)
            if not isinstance(m, unreal.MaterialInstanceConstant): continue
            if 'Vidro' in m.get_editor_property('parent').get_name():
                o = ML.get_material_instance_scalar_parameter_value(m, 'Opaco')
                if o < .55 and 'light' not in k.lower() or k in JANELA.get(n, ()): ML.set_material_instance_scalar_parameter_value(m, 'Opaco', .16); r.append('%s %.2f' % (k, o))
            elif k in BANCO.get(n, ()): ML.set_material_instance_vector_parameter_value(m, 'Tinta', LC(.16, .135, .11, 1)); ML.set_material_instance_scalar_parameter_value(m, 'Aspereza', .75); r.append('banco ' + k)
            else: continue
            ML.update_material_instance(m); E.save_loaded_asset(m, False)
        log(n, r)
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = A + '/ranger_vidro.png', B[:-1], 'T_RangerVidro'; t.automated = t.replace_existing = True; t.save = False; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); tx = E.load_asset(B + 'T_RangerVidro'); tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS); tx.set_editor_property('srgb', False); E.save_loaded_asset(tx, False)
    if E.does_asset_exist(B + 'M_ModeloRanger'): m = E.load_asset(B + 'M_ModeloRanger')
    else:
        m = E.duplicate_asset(B + 'M_Modelo', B + 'M_ModeloRanger'); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
        s = ML.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, 1500); s.texture = tx; s.sampler_type = unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
        k = ML.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -600, 1500); k.set_editor_property('const_a', 1.0); k.set_editor_property('const_b', .30); ML.connect_material_expressions(s, 'R', k, 'Alpha')
        d = ML.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -350, 1500); d.set_material_function(E.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA')); log('dither', ML.connect_material_expressions(k, '', d, 'Alpha Threshold'), ML.connect_material_property(d, '', MP.MP_OPACITY_MASK))
        ML.recompile_material(m); E.save_loaded_asset(m, False)
    for n in ('ranger', 'pol_ranger'):
        q = E.load_asset('/Game/Modelos/%s/SM_%s' % (n, n)).static_materials[0].material_interface; log(n, q.get_path_name(), q.get_editor_property('parent').get_name())
        ML.set_material_instance_parent(q, m); ML.update_material_instance(q); E.save_loaded_asset(q, False)
    for n, c, a_ in (('Forro', (.05, .05, .054), .75), ('BancoCarro', (.20, .15, .105), .7)): q = E.load_asset(B + 'MI_' + n); ML.set_material_instance_vector_parameter_value(q, 'Tinta', LC(*c, 1)); ML.set_material_instance_scalar_parameter_value(q, 'Aspereza', a_); ML.update_material_instance(q); E.save_loaded_asset(q, False)      # iguais aos de ue_5_portas.py
    log('cabine ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()