# -*- coding: utf-8 -*-
"""ROUBO 3v (rodar.ps1 roubo/3v_tv.py -Editor; pode repetir): TV LED de 50 polegadas. Cria o material da tela (M_TelaLed) e o modelo SM_tv_led (malha.tv_led, tela para -y)
e troca no mapa toda TV de tubo que ainda houver, virando a tela para o lado livre. Quem roda 3_becos.py ou 3i_extras.py de novo ja recebe a LED."""
import os, sys, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A0), 'mapa')); import malha
E, ML = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); PT = '/Game/Mapa/Materiais/M_TelaLed'
if not E.does_asset_exist(PT):      # tela desligada: preta e lisa
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_TelaLed', '/Game/Mapa/Materiais', unreal.Material, unreal.MaterialFactoryNew())
    c = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(.006, .007, .010, 1)); ML.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR)
    r = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); r.set_editor_property('r', .12); ML.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    ML.recompile_material(m); E.save_loaded_asset(m, False)
nova = malha.salvar(malha.tv_led(), '/Game/Roubo/Modelos/SM_tv_led', lambda n: E.load_asset(PT if n == 'tela_led' else '/Game/Mapa/Materiais/MI_' + n), nanite=False); x = nova.get_bounding_box(); log('modelo', [round(v) for v in (x.max - x.min).to_tuple()], 'cm')
velha = E.load_asset('/Game/Modelos/tv/SM_tv'); fura = E.load_asset('/Game/Modelos/furadeira/SM_furadeira'); T = [a for a in AS.get_all_level_actors() if a]; casas = [a for a in T if a.get_actor_label() == 'Casa do receptador']; n = {}
perto = lambda a: min(casas, key=lambda c: (c.get_actor_location() - a.get_actor_location()).length())
for a in T:
    rec = a.get_actor_label() == 'Mercadoria do receptador'
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        s = c.get_editor_property('static_mesh')
        if s == fura and rec and abs((a.get_actor_location() - perto(a).get_actor_location()).z - 185) < 8: a.add_actor_world_offset(unreal.Vector(0, 0, -60), False, True); n['furadeira desceu'] = n.get('furadeira desceu', 0) + 1
        if s != velha: continue
        pasta = str(a.get_folder_path()); c.set_static_mesh(nova); c.set_editor_property('override_materials', [])
        if rec:
            a.set_actor_scale3d(unreal.Vector(1, 1, 1))
            if abs((a.get_actor_location() - perto(a).get_actor_location()).z - 125) < 8: a.add_actor_world_offset(unreal.Vector(0, 0, 60), False, True)      # a de 50 so cabe na prateleira de cima
        # a do estoque das lojas ja olha para a sala (180); nas casas e no receptador a tela olha para -y da casa (0)
        if not pasta.endswith('Lojas') and (rec or 'Casa' in pasta): a.add_actor_world_rotation(unreal.Rotator(0, 0, 180), False, True)
        k = 'receptador' if rec else 'casa' if 'Casa' in pasta else 'loja'; n[k] = n.get(k, 0) + 1
log('trocadas', n, 'ainda de tubo', sum(1 for a in AS.get_all_level_actors() for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_editor_property('static_mesh') == velha))
if n: log('salvo', unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), '/Game/Mapa/Ilhas'))
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
