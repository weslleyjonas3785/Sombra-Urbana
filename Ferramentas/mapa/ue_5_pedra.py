# -*- coding: utf-8 -*-
"""PEDRA: copia a pedra do plugin PCGBiomeSample (e os materiais/texturas dela) para /Game/Mapa/Pedra e troca no mapa.
Assim o jogo empacota sem o plugin, que exigiria Visual Studio. Pode rodar de novo. Uso: rodar.ps1 mapa\\ue_5_pedra.py -Editor"""
import os, unreal, traceback
E = unreal.EditorAssetLibrary; AR = unreal.AssetRegistryHelpers.get_asset_registry(); D = '/Game/Mapa/Pedra/'
try:
    AR.scan_paths_synchronous(['/PCGBiomeSample', '/Game'], True)
    op = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True, include_searchable_names=False, include_soft_management_references=False, include_hard_management_references=False)
    ini = '/PCGBiomeSample/Meshes/PCG_Boulder_01'; todos, fila = [], [ini]
    while fila:
        p = fila.pop()
        if p in todos: continue
        todos.append(p); fila += [str(x) for x in (AR.get_dependencies(p, op) or []) if str(x).startswith('/PCGBiome')]
    unreal.log('MAPA pedra depende de %s' % todos)
    novo = {}
    for p in todos:
        n = D + p.split('/')[-1]
        novo[p] = E.load_asset(n) if E.does_asset_exist(n) else E.duplicate_asset(p, n)
        assert novo[p], p
    acha = lambda o: novo.get(o.get_path_name().split('.')[0]) if o else None
    for a in novo.values():
        if isinstance(a, unreal.StaticMesh):
            for i, m in enumerate(a.static_materials):
                if acha(m.material_interface): a.set_material(i, acha(m.material_interface))
        elif isinstance(a, unreal.MaterialInstanceConstant):
            L = unreal.MaterialEditingLibrary
            if acha(a.get_editor_property('parent')): L.set_material_instance_parent(a, acha(a.get_editor_property('parent')))
            for n in L.get_texture_parameter_names(a):
                t = acha(L.get_material_instance_texture_parameter_value(a, n))
                if t: L.set_material_instance_texture_parameter_value(a, n, t)
            L.update_material_instance(a)
    for a in novo.values(): E.save_loaded_asset(a, False)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mapa/Ilhas'); k = 0
    for at in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        for c in at.get_components_by_class(unreal.StaticMeshComponent):
            m = acha(c.get_editor_property('static_mesh'))
            if m: at.modify(); c.set_static_mesh(m); k += 1
            for i in range(c.get_num_materials()):
                x = acha(c.get_material(i))
                if x: c.set_material(i, x)
    unreal.log('MAPA pedras trocadas: %d' % k)
    unreal.log('MAPA salvo: %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
    AR.scan_paths_synchronous(['/Game/Mapa'], True)
    for p in ['/Game/Mapa/Ilhas'] + [D + x.split('/')[-1] for x in todos]:
        s = [str(x) for x in (AR.get_dependencies(p, op) or []) if str(x).startswith('/PCGBiome')]
        unreal.log('MAPA %s ainda usa o plugin: %s' % (p, s))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
