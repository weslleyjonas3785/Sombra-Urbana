# -*- coding: utf-8 -*-
"""ROUBO 3q (rodar.ps1 roubo/3q_fotos_loja.py -Editor -Video): fotografa (cor e relevo) o que as lojas vendem em Saved/fotos_loja. Nao salva nada no mapa.
Depois: ambiente/Scripts/python.exe roubo/loja_tela.py <pasta Saved/fotos_loja> e 3h_roda.py. MODELO: numero do produto (jogador.bp, PNome) -> modelo, giro, inclinacao."""
import os, time, traceback, unreal
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); A_ = unreal.EditorAssetLibrary.load_asset; RL = unreal.RenderingLibrary
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas')
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V, R = unreal.Vector, unreal.Rotator; o = V(0, 0, 60000)
m = lambda n: '/Game/Modelos/%s/SM_%s' % (n, n); b = lambda n: '/Game/Roubo/Modelos/SM_' + n; reg = unreal.AssetRegistryHelpers.get_asset_registry()
s_ = {str(a.asset_name): str(a.package_name) for a in reg.get_assets_by_path('/Game/Lojas', True)}; s = lambda n: s_.get('SM_Supermarket_' + n, 'falta ' + n)
MODELO = {0: (m('lockpick'), 0, -60), 1: (m('furadeira'), 20, -12), 2: (m('alicate'), 0, 0), 3: (m('broca'), 40, -20), 5: ('/Game/Weapons/Pistol/Meshes/SM_Pistol', 24, -10), 6: (m('escopeta2'), 104, -8), 8: (m('ak47'), 104, -8), 11: (m('bandagem'), 30, -30), 12: (b('misto'), 0, -22),
          13: (m('agua'), 0, -8), 14: (s('EnergyCan_A'), 0, -10), 15: (m('livro'), 30, -50), 16: (m('bancada'), 60, -20), 21: (b('mochila_m'), 108, -10), 22: (b('mochila_g'), 108, -10), 23: (s('FirstAidBox_A'), 25, -20), 24: (b('macarico'), 90, -10), 27: (b('hamburguer'), 0, -15), 28: (b('pizza_fatia'), 0, -48),
          29: (b('batata'), 0, -15), 30: (b('lata'), 0, -8), 31: (s('JuiceCarton_A'), 25, -12), 32: (s_.get('SM_F14_Cup_Coffee_Saucer', 'falta cafe'), 25, -30), 33: (b('colete_corpo'), 15, -8), 35: (b('placa'), 160, -10), 36: (b('chave_fenda'), 0, -60), 37: (b('pendrive'), 30, -45), 38: (b('armario_casa'), 65, -10), 39: (b('bau'), 60, -20), 45: (b('casa'), 60, -12)}
pasta = P + 'Saved/fotos_loja'; os.makedirs(pasta, exist_ok=True); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); T = 1024; so = [int(q) for q in os.environ.get('SO', '').split(',') if q]


def camera(fonte, fmt):
    rt = RL.create_render_target2d(W, T, T, fmt); a = EA.spawn_actor_from_class(unreal.SceneCapture2D, o, R(0, 0, 0)); c = a.capture_component2d
    for k, v in dict(projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC, ortho_width=100.0, capture_source=fonte, texture_target=rt, capture_every_frame=False, capture_on_movement=False, primitive_render_mode=unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST).items(): c.set_editor_property(k, v)
    return a, c, rt


def faz():
    cs = camera(unreal.SceneCaptureSource.SCS_BASE_COLOR, unreal.TextureRenderTargetFormat.RTF_RGBA8), camera(unreal.SceneCaptureSource.SCS_NORMAL, unreal.TextureRenderTargetFormat.RTF_RGBA16F); yield 1
    fila = [(k, None, md, yaw, inc) for k, (md, yaw, inc) in MODELO.items()]
    for a in EA.get_all_level_actors():
        if a.get_class().get_name().startswith('BP_Carro') and a.get_editor_property('Origem') == 2: fila.append(((16 if a.get_editor_property('Numero') < 5 else 73) + a.get_editor_property('Numero'), a, '', 0, -14))      # carros comprados: o carro inteiro, com rodas
    log('fila', len(fila)); n = 0
    for k in range(56, 74): fila.append((k, None, k, -18 if k > 67 and k != 72 else -68, -14 if k > 67 and k != 72 else -4))      # roupas no corpo do jogador; 72 e 73 = recorte das pecas (corpo todo, pes)
    for k, carro, md, yaw, inc in fila:
        if so and k not in so: continue
        if carro: a = carro; [q.set_material(i, a.get_editor_property('Pintura')) for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Carroceria' and a.get_editor_property('Pintura') for i in a.get_editor_property('Slots')]; c = a.get_actor_location() + V(0, 0, 70); tam = 560.0; g = R(0, inc, a.get_actor_rotation().yaw + 145)
        elif isinstance(md, int):
            a = EA.spawn_actor_from_class(unreal.SkeletalMeshActor, o - V(0, 0, 80), R(0, 0, 0)); x = a.skeletal_mesh_component; x.set_skeletal_mesh_asset(A_('/Game/Pessoas/Modelos/SKM_Male_Adult_08')); pe = k > 67 and k != 72; c = o - V(0, 0, 74) if pe else o; tam = 84.0 if pe else 158.0; nm = 'roupa_recorte' if k > 71 else 'roupa_%d%d%d' % ((k - 56) if k < 62 else 0, (k - 62) if 61 < k < 68 else 0, (k - 68) if pe else 0); g = R(0, inc, yaw)
            for j, w in enumerate(x.get_skeletal_mesh_asset().materials): x.set_material(j, A_('/Game/Pessoas/Materiais/' + 'MI_' + nm) if 'body' in str(w.material_slot_name).lower() else A_('/Game/Roubo/Modelos/M_invisivel'))
            x.set_update_animation_in_editor(True); x.override_animation_data(A_('/Game/Roubo/Anim/MM_Idle_RB'), False, False, 0.0, 0.0); yield .8
        else:
            x = A_(md) if md[0] == '/' else None
            if not x: log('FALTA', k, md); continue
            q = x.get_bounding_box(); tam = (q.max - q.min).length() * 1.02; c = o; g = R(0, inc, yaw)
            a = EA.spawn_actor_from_class(unreal.StaticMeshActor, o - (q.min + q.max) * .5, R(0, 0, 0)); a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.static_mesh_component.set_static_mesh(x)
        frente = unreal.MathLibrary.get_forward_vector(g)
        for at, cc, rt in cs: at.set_actor_location_and_rotation(c - frente * (tam + 100), g, False, True); cc.set_editor_property('ortho_width', tam); cc.clear_show_only_components(); cc.show_only_actor_components(a, True)
        yield (6 if n == 0 else .5)
        for r_ in range(3):
            for at, cc, rt in cs: cc.capture_scene()
            yield .15
        RL.export_render_target(W, cs[0][2], pasta, 'b_%d.png' % k); RL.export_render_target(W, cs[1][2], pasta, 'n_%d.exr' % k); n += 1
        if not carro: a.destroy_actor()
    log('fotos', n, pasta)


g_ = faz(); e = [0]


def tick(dt):
    if time.time() < e[0]: return
    try: e[0] = time.time() + next(g_); return
    except StopIteration: pass
    except Exception: unreal.log_error(traceback.format_exc())
    unreal.unregister_slate_post_tick_callback(h_); unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)
