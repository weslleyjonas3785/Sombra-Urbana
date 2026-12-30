# -*- coding: utf-8 -*-
"""MAPA 6 (rodar.ps1 mapa/ue_6_pedras_fab.py -Editor; depois de ue_4_nivel.py): troca as pedras do cenario pelas 5 do pacote gratis da Fab
"Thai Beach Rocks Pack" (Quixel Megascans), com textura. Arquivos em mapa/pedras_fab/arquivos (fora do repositorio). Pode rodar de novo."""
import glob, math, os, traceback, unreal
E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); ML = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty
A0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pedras_fab', 'arquivos'); D = '/Game/Mapa/PedrasFab'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))


def importa(arq, nome, op=None):
    t = unreal.AssetImportTask()
    for k, v in dict(filename=arq, destination_path=D, destination_name=nome, automated=True, replace_existing=True, save=False, options=op).items(): t.set_editor_property(k, v)
    AT.import_asset_tasks([t]); return [E.load_asset(p) for p in t.get_editor_property('imported_object_paths')]


def material():
    tx = {}
    for n in ('BaseColor', 'Normal', 'Roughness', 'AO'):
        q = importa(glob.glob(A0 + '/*_4K_%s.jpg' % n)[0], 'T_Pedra_' + n)[0]; q.set_editor_property('max_texture_size', 2048); q.set_editor_property('srgb', n == 'BaseColor')
        if n == 'Normal': q.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif n != 'BaseColor': q.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
        E.save_loaded_asset(q, False); tx[n] = q
    p = D + '/M_PedraFab'
    if E.does_asset_exist(p): m = E.load_asset(p); ML.delete_all_material_expressions(m)
    else: m = AT.create_asset('M_PedraFab', D, unreal.Material, unreal.MaterialFactoryNew())
    ST = unreal.MaterialSamplerType; tipo = dict(BaseColor=ST.SAMPLERTYPE_COLOR, Normal=ST.SAMPLERTYPE_NORMAL, Roughness=ST.SAMPLERTYPE_MASKS, AO=ST.SAMPLERTYPE_MASKS); no = {}
    for i, n in enumerate(tx):
        no[n] = ML.create_material_expression(m, unreal.MaterialExpressionTextureSample, -700, i * 260); no[n].set_editor_property('texture', tx[n]); no[n].set_editor_property('sampler_type', tipo[n])
    cor = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, -200); cor.set_editor_property('constant', unreal.LinearColor(1.7, 1.75, 1.85, 1)); mu = ML.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 0)
    ML.connect_material_expressions(no['BaseColor'], 'RGB', mu, 'A'); ML.connect_material_expressions(cor, '', mu, 'B'); ML.connect_material_property(mu, '', MP.MP_BASE_COLOR)
    ML.connect_material_property(no['Normal'], 'RGB', MP.MP_NORMAL); ML.connect_material_property(no['Roughness'], 'R', MP.MP_ROUGHNESS); ML.connect_material_property(no['AO'], 'R', MP.MP_AMBIENT_OCCLUSION)
    m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('used_with_nanite', True); ML.recompile_material(m); E.save_loaded_asset(m, False); return m


def malhas(m):
    ja = [E.load_asset(D + '/SM_pedra_%d' % k) for k in range(5) if E.does_asset_exist(D + '/SM_pedra_%d' % k)]
    if len(ja) < 5:
        op = unreal.FbxImportUI(); op.import_mesh = True; op.import_as_skeletal = False; op.import_materials = False; op.import_textures = False; op.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        d = op.static_mesh_import_data; d.combine_meshes = False; d.auto_generate_collision = True; d.convert_scene = True
        novas = sorted((a for a in importa(glob.glob(A0 + '/*.fbx')[0], 'pedra_bruta', op) if isinstance(a, unreal.StaticMesh)), key=lambda a: a.get_name()); log('importou', len(novas), [a.get_name() for a in novas]); ja = []
        for k, a in enumerate(novas): E.rename_asset(a.get_path_name().split('.')[0], D + '/SM_pedra_%d' % k); ja.append(E.load_asset(D + '/SM_pedra_%d' % k))
    for a in ja:
        for i in range(len(a.static_materials)): a.set_material(i, m)
        E.save_loaded_asset(a, False)
    return ja


try:
    ms = malhas(material()); cx = [a.get_bounding_box() for a in ms]; raio = lambda b: max(math.hypot(x, y) for x in (b.min.x, b.max.x) for y in (b.min.y, b.max.y))
    for a, b in zip(ms, cx): log(a.get_name(), 'cm', [round(v) for v in (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)], 'centro', [round((b.max.x + b.min.x) / 2), round((b.max.y + b.min.y) / 2)], 'tri', a.get_num_triangles(0))
    LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LE.load_level('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); total = 0
    for at in [a for a in AS.get_all_level_actors() if a.get_actor_label() == 'Pedras']:
        c = at.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent) or at.get_component_by_class(unreal.InstancedStaticMeshComponent); velha = c.static_mesh; vb = velha.get_bounding_box(); log('antes', velha.get_name(), [str(c.get_material(i).get_name()) if c.get_material(i) else 'SEM MATERIAL' for i in range(c.get_num_materials())], c.get_instance_count())
        if velha in ms: log('ja trocadas'); break
        lista = [[] for _ in ms]
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True); r = t[1] if isinstance(t, tuple) else t; k = (i * 7) % len(ms); b = cx[k]; e = raio(vb) * r.scale3d.x / raio(b)
            rot = r.rotation.rotator(); ce = unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector((b.max.x + b.min.x) / 2, (b.max.y + b.min.y) / 2, 0), rot) * e
            chao = r.translation.z + vb.min.z * r.scale3d.x; lista[k].append(unreal.Transform(unreal.Vector(r.translation.x - ce.x, r.translation.y - ce.y, chao - b.min.z * e), rot, unreal.Vector(e, e, e)))
        for k, l in enumerate(lista):
            a = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), False); p = unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(a)[0]); p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent); SO.add_new_subobject(p)
            q = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent); q.set_static_mesh(ms[k]); q.set_collision_profile_name('BlockAll'); q.add_instances(l, False, True); a.set_actor_label('Pedras %d' % (k + 1)); a.set_folder_path('Natureza'); total += len(l)
        AS.destroy_actor(at)
    soltas = [a.get_actor_label() for a in AS.get_all_level_actors() for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and 'PCG_Boulder' in c.static_mesh.get_name()]
    log('pedras trocadas', total, 'ainda antigas', soltas[:5], 'salvo', LE.save_current_level())
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()