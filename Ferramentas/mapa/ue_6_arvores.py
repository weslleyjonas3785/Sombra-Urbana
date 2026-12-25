# -*- coding: utf-8 -*-
"""ARVORES 2 (rodar.ps1 mapa/ue_6_arvores.py -Editor -limite 900): importa mapa/arvores/*.glb, cria os materiais com vento e troca as arvores do nivel.
So troca a malha: lugares, colisao e quantidade continuam os do layout. TROCA diz qual arvore antiga vira qual nova."""
import glob, os, re, sys, time, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); E = unreal.EditorAssetLibrary; P = '/Game/Mapa/Arvores'
TROCA = {'SM_arvore_1': 'arv_bordo', 'SM_arvore_2': 'arv_jogo', 'SM_pinheiro': 'arv_choupo', 'SM_coqueiro': 'arv_coqueiros', 'SM_arbusto': 'arv_moita'}


def fase():
    global unreal
    src = open(A + '/ue_1_materiais.py', encoding='utf-8').read(); amb = dict(__file__=A + '/ue_1_materiais.py'); exec(src[:src.index('# ---------------------------------------------------------------- texturas')] + src[src.index("def novo(nome):"):src.index('# ---------------------------------------------------------------- mestre')], amb)
    G, novo, salvar, tempo, venta, conta, ML, AT, MP = [amb[k] for k in ('G', 'novo', 'salvar', 'tempo', 'venta', 'conta', 'ML', 'AT', 'MP')]; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
    ts = []
    for f in sorted(glob.glob(A + '/arvores/*.png')): t = unreal.AssetImportTask(); t.filename = f; t.destination_path = P; t.destination_name = os.path.basename(f)[:-4]; t.automated = t.replace_existing = True; t.save = False; ts.append(t)
    AT.import_asset_tasks(ts)
    for t in ts:
        x = E.load_asset(P + '/' + t.destination_name)
        if '_folha_' in t.destination_name: x.set_editor_property('do_scale_mips_for_alpha_coverage', True); x.set_editor_property('alpha_coverage_thresholds', unreal.Vector4(0, 0, 0, .4))
        E.save_loaded_asset(x, False)
    pad = E.load_asset(P + '/' + ts[0].destination_name)
    ms = {}
    for nome, folha in (('M_ArvoreFolha', True), ('M_ArvoreTronco', False)):
        m = novo(nome); ms[folha] = m
        if folha: m.set_editor_property('two_sided', True); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property('opacity_mask_clip_value', .38)
        for u in ('used_with_nanite', 'used_with_instanced_static_meshes'): m.set_editor_property(u, True)
        g = G(m); x = g.e('TextureSampleParameter2D', parameter_name='Textura', texture=pad); k = g.cor('Cor', (1, 1, 1, 1))
        # cada arvore com um tom um pouco diferente
        c = conta(g, 'float h=frac(sin(dot(floor(O.xy/50),float2(12.9,78.2)))*43758.5); return C*K*lerp(float3(.8,.86,.78),float3(1.18,1.1,.95),h);', 3, C=x, K=k, O=g.e('ObjectPositionWS')); g.fim(c, MP.MP_BASE_COLOR)
        if folha: d = conta(g, 'float d=frac(52.9829189*frac(dot(floor(Parameters.SvPosition.xy)+5.588238*View.StateFrameIndexMod8,float2(.06711056,.00583715)))); return A*step(d,Z);', 1, Z=g.esc('Solidez', 1.0), A=x); g.l(x, d, 'A', 'A'); g.fim(d, MP.MP_OPACITY_MASK); g.fim(g.op('Multiply', c, g.const(.55)), MP.MP_SUBSURFACE_COLOR)
        g.fim(g.lerp(g.const(.72 if folha else .92), g.const(.35), tempo(g, 'Chuva')), MP.MP_ROUGHNESS); g.fim(g.const(.25), MP.MP_SPECULAR)
        if folha: venta(g)
        else: g.fim(conta(g, amb['VENTO'].replace('return ', 'V*=saturate((P.z-O.z)/900); f=V; return '), 3, P=g.e('WorldPosition'), T=g.e('Time'), V=tempo(g, 'Vento'), O=g.e('ObjectPositionWS')), MP.MP_WORLD_POSITION_OFFSET)
        salvar(m)
    pl = '/Game/Modelos/PL_Importar'; assert E.does_asset_exist(pl); im = unreal.InterchangeManager.get_interchange_manager_scripted(); SMs = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); novas = {}
    for f in sorted(glob.glob(A + '/arvores/*.glb')):
        n = os.path.basename(f)[:-4]; pasta = P + '/' + n; alvo = pasta + '/SM_' + n
        p = unreal.ImportAssetParameters(); p.is_automated = True; p.replace_existing = True; p.override_pipelines = [unreal.SoftObjectPath(pl + '.PL_Importar')]
        if not E.does_asset_exist(alvo) or os.environ.get('REFAZ'): im.import_asset(pasta, unreal.InterchangeManager.create_source_data(f), p)
        m = next(x for x in (E.load_asset(a) for a in E.list_assets(pasta, True)) if isinstance(x, unreal.StaticMesh))
        if m.get_name() != 'SM_' + n: E.rename_asset(m.get_path_name().split('.')[0], alvo); m = E.load_asset(alvo)
        for i, s in enumerate(m.static_materials):
            k = str(s.material_slot_name); q = next((t.destination_name for t in ts if t.destination_name == 'T_%s_%s' % (n, k)), None)
            if not q: log('ATENCAO sem textura', n, k); continue
            c = P + '/MI_%s_%s' % (n, k); mi = E.load_asset(c) if E.does_asset_exist(c) else AT.create_asset('MI_%s_%s' % (n, k), P, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            ML.set_material_instance_parent(mi, ms['folha' in k]); ML.set_material_instance_texture_parameter_value(mi, 'Textura', E.load_asset(P + '/' + q)); ML.set_material_instance_vector_parameter_value(mi, 'Cor', unreal.LinearColor(*({'arv_bordo': (1.5, 1.45, 1.2), 'arv_moita': (1.4, 1.4, 1.1), 'arv_choupo': (.75, .8, .65), 'arv_jogo': (.85, .95, .75)}.get(n, (1, 1, 1)) if 'folha' in k else (.8, .78, .75)), 1)); ML.update_material_instance(mi); E.save_loaded_asset(mi, False); m.set_material(i, mi)
        ns = m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); ns.set_editor_property('fallback_percent_triangles', .3)
        try: ns.set_editor_property('shape_preservation', unreal.NaniteShapePreservation.PRESERVE_AREA)
        except Exception as e: log('nanite', e)
        m.set_editor_property('nanite_settings', ns); SMs.set_nanite_settings(m, ns, True)
        SMs.remove_collisions(m)
        if n != 'arv_moita' and SMs.get_simple_collision_count(m) == 0:      # tronco solido
            b = m.get_editor_property('body_setup'); cx = unreal.KBoxElem(); cx.set_editor_property('x', 38.0); cx.set_editor_property('y', 38.0); cx.set_editor_property('z', 420.0); cx.set_editor_property('center', unreal.Vector(0, 0, 210))
            try: ag = b.get_editor_property('agg_geom'); ag.set_editor_property('box_elems', [cx]); b.set_editor_property('agg_geom', ag); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
            except Exception as e: log('colisao', n, e)
        E.save_loaded_asset(m, False); b = m.get_bounding_box(); novas[n] = m; log(n, 'tri', m.get_num_triangles(0), 'tam', [round(v) for v in (b.max - b.min).to_tuple()], 'z0', round(b.min.z), [str(s.material_slot_name) for s in m.static_materials], 'colisao', SMs.get_simple_collision_count(m))
    c = P + '/MI_moita_clara'; mi = E.load_asset(c) if E.does_asset_exist(c) else AT.create_asset('MI_moita_clara', P, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())      # moita vista por quem esta dentro
    ML.set_material_instance_parent(mi, E.load_asset(P + '/MI_arv_moita_folha_0')); ML.set_material_instance_scalar_parameter_value(mi, 'Solidez', .2); ML.update_material_instance(mi); E.save_loaded_asset(mi, False)
    AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); tot = {}
    for a in AS.get_all_level_actors():
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.static_mesh; n = TROCA.get(m.get_name()) if m else None
            if not n and m and m.get_name() in ('SM_' + x for x in TROCA.values()): n = m.get_name()[3:]
            if not n or 'Palmeiras' in a.get_actor_label(): continue
            c.set_editor_property('override_materials', []); c.set_static_mesh(novas[n]); tot[a.get_actor_label() + ' -> ' + n] = c.get_instance_count(); c.set_editor_property('world_position_offset_disable_distance', 7000)
            c.set_collision_profile_name('BlockAll' if n != 'arv_moita' else 'NoCollision')
            if n == 'arv_coqueiros' and not any(x.get_actor_label() == 'Palmeiras' for x in AS.get_all_level_actors()):      # metade vira palmeira-imperial
                q = c.get_instance_count(); ids = list(range(0, q, 2)); tr = [c.get_instance_transform(i, True) for i in ids]; tr = [getattr(x, 'to_tuple', lambda: x)() if not isinstance(x, unreal.Transform) else x for x in tr]; tr = [x[0] if isinstance(x, tuple) else x for x in tr]
                z = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0)); z.set_actor_label('Palmeiras'); z.set_folder_path(a.get_folder_path()); SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); p = unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(z)[0]); p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent); SO.add_new_subobject(p)
                h = z.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent); h.set_static_mesh(novas['arv_palmeira']); h.set_collision_profile_name('BlockAll'); h.set_editor_property('world_position_offset_disable_distance', 7000); h.add_instances(tr, False, True); c.remove_instances(ids); tot['Palmeiras'] = h.get_instance_count()
    log('trocadas', tot); assert tot
    unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), '/Game/Mapa/Ilhas'); log('arvores ok')


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t = time.time()


def _depois(dt):
    if time.time() - _t < 4: return
    unreal.unregister_slate_post_tick_callback(_h)
    try: fase()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


_h = unreal.register_slate_post_tick_callback(_depois)