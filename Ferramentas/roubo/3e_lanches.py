# -*- coding: utf-8 -*-
"""ROUBO 3e (rodar.ps1 roubo/3e_lanches.py -Editor): comida das lanchonetes com o "Modular Burger Builder Kit" (Fab, InvertedButtonStudios) e barras da tela com o "Sue Health Bar" (Fab).
Junta as pecas do kit em SM_hamburguer, SM_xbacon, SM_batata, SM_lata e SM_lanche_mesa (/Game/Roubo/Modelos), poe nas mesas e no balcao de cada LOCAL e cria MI_barra_* em /Game/Roubo/Fx."""
import json, math, os, sys, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..', 'mapa')); import malha
import escala
E, ML = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); SE = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); K, DE = '/Game/BurgerBuilerKit/Meshes/', '/Game/Roubo/Modelos/'; TEMAS = ('lanche', 'burger'); V = unreal.Vector
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
CORES = dict(vida=((.75, .02, .03), (1, .25, .2)), estamina=((.85, .5, .01), (1, .85, .25)), sede=((.02, .22, .8), (.2, .65, 1)), fome=((.8, .2, .01), (1, .5, .12)))
L = json.load(open(os.path.join(A, '..', 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2


def junta(nome, pecas):
    """pecas: (malha, posicao cm, giro, escala)"""
    dm = unreal.new_object(unreal.DynamicMesh); mats = []; GA, GM = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_Materials
    for m, p, g, s in pecas:
        q = E.load_asset(m if m.startswith('/') else K + m); d = unreal.new_object(unreal.DynamicMesh); GA.copy_mesh_from_static_mesh(q, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        ms = [x.material_interface for x in q.static_materials]; [mats.append(x) for x in ms if x not in mats]
        for i in range(len(ms)): GM.remap_material_i_ds(d, i, 500 + i)                 # em dois passos, para nao trocar duas vezes o mesmo numero
        for i, x in enumerate(ms): GM.remap_material_i_ds(d, 500 + i, mats.index(x))
        unreal.GeometryScript_MeshEdits.append_mesh(dm, d, unreal.Transform(V(*p), unreal.Rotator(0, 0, g), V(s, s, s)))
    m = malha.gravar(dm, DE + nome, mats, [x.get_name() for x in mats], False, False); b = m.get_bounding_box(); log(nome, [round(v, 1) for v in b.min.to_tuple()], [round(v, 1) for v in b.max.to_tuple()], [x.material_interface.get_name() for x in m.static_materials]); return m

try:
    for n, (a, b) in CORES.items():
        p = '/Game/Roubo/Fx/MI_barra_' + n; m = E.load_asset(p) if E.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_barra_' + n, '/Game/Roubo/Fx', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(m, E.load_asset('/Game/SueHealthBar/Material/M_Statusbar_' + dict(vida='Fill', estamina='Fill2', sede='NoAnimation', fome='Exp')[n]))
        for c, v in dict(FillColor=a, NoiseFillColor=b, DelayColor=(.9, .9, .9), NoiseDelayColor=(1, 1, 1), EmptyColor=(.012, .014, .018), NoiseEmptyColor=(.03, .034, .04)).items(): ML.set_material_instance_vector_parameter_value(m, c, unreal.LinearColor(*v, 1))
        for c, v in {'Size X': 10.0, 'Size Y': 1.0, 'Roundness': .45, 'Glow Max': .05}.items(): ML.set_material_instance_scalar_parameter_value(m, c, v)
        ML.update_material_instance(m); E.save_loaded_asset(m, False)
    LE.load_level('/Game/Mapa/Ilhas'); al = AS.get_all_level_actors(); AS.destroy_actors([a for a in al if str(a.get_folder_path()).startswith('Lanches')])
    P = 'Bun/Bottom/SM_BunBottom', 'Patty/SM_Patty', 'Lettuce/SM_Lettuce', 'Tomato/SM_TomatoSlice_1', 'Tomato/SM_TomatoSlice_2', 'Onion/SM_OnionRing_1', 'Bun/Top/SM_BunTop', 'Cheese/SM_Cheese'; Z = (0, 0, 0)
    H = junta('SM_hamburguer', [(p, Z, 0, 1) for p in P[:7]])
    X = junta('SM_xbacon', [(P[0], Z, 0, 1), (P[1], Z, 0, 1), (P[7], Z, 0, 1), (P[1], (0, 0, 2.6), 40, 1), (P[7], (0, 0, 2.7), 45, 1)] + [(p, (0, 0, 2.8), 0, 1) for p in P[2:5] + P[6:7]])
    F = junta('SM_batata', [('FriesBox/SM_FriesBox', Z, 0, 1), ('Fries/SM_Fries', Z, 0, 1)]); T = junta('SM_lata', [('Can/SM_Can', Z, 0, 1)])
    # lugar de uma pessoa: lanche no prato, lata e batata do lado (cm; +x = para o meio da mesa)
    M = junta('SM_lanche_mesa', [(DE + 'SM_hamburguer', (0, 0, 1.6), 20, .8), (DE + 'SM_lata', (9, 19, 0), 0, .6), (DE + 'SM_batata', (6, -20, .5), 200, .7)]); BA = E.load_asset(K + 'SM_SM_BurgerMeal'); n = 0
    for l in [q for q in L['locais'] if q['tema'] in TEMAS]:
        ca, sa, g = math.cos(l['ang']), math.sin(l['ang']), math.degrees(l['ang'])

        def poe(m, x, y, z, giro, s=1.0):
            global n
            x, y = escala.ida(l, x, y)
            a = AS.spawn_actor_from_class(unreal.StaticMeshActor, V((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + z) * 100), unreal.Rotator(0, 0, g + giro), False); c = a.static_mesh_component
            c.set_static_mesh(m); c.set_collision_profile_name('NoCollision'); a.set_actor_scale3d(V(s, s, s)); c.set_editor_property('ld_max_draw_distance', 2600.0); a.set_folder_path('Lanches/%s %s' % (l['nome'], l['bairro'])); a.set_actor_label('Lanche'); n += 1
        for x, y in malha.MESAS:
            for q in (-1, 1): poe(M, x + q * .2, y - .1, .12 + .747, 0 if q < 0 else 180)
        for x in (-1.3, .7, 2.75, 3.55): poe(BA, x, 2.45, 1.241, 90, .2)
    log('lanches postos', n, 'salvo', LE.save_current_level())
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()