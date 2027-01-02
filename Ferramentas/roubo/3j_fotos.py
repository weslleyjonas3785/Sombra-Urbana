# -*- coding: utf-8 -*-
"""ROUBO 3j (rodar.ps1 roubo/3j_fotos.py -Editor -Video): fotografa o modelo de cada item da mochila (cor e relevo) em Saved/fotos_itens. Nao salva nada no mapa.
Depois: ambiente\Scripts\python.exe roubo/fotos.py <pasta> e 3h_roda.py. MODELO: nome do item -> modelo, giro, inclinacao da camera."""
import json, os, re, time, unreal
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); A_ = unreal.EditorAssetLibrary.load_asset; RL = unreal.RenderingLibrary; M, B = '/Game/Modelos/%s/SM_%s', '/Game/Roubo/Modelos/SM_%s'
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V, R = unreal.Vector, unreal.Rotator; o = V(0, 0, 60000)
m = lambda n: M % (n, n); b = lambda n: B % n; pi = '/Game/Weapons/Pistol/Meshes/SM_Pistol'
MODELO = {'Gazua': (m('lockpick'), 0, -60), 'Furadeira': (m('furadeira'), 0, -5), 'Alicate corta-aço': (m('alicate'), 0, 0), 'Broca gigante': (m('broca'), 40, -20), 'Bandagem': (m('bandagem'), 30, -30), 'Misto quente': (b('misto'), 0, -22), 'Água': (m('agua'), 0, -5), 'Maçarico': (b('macarico'), 90, -10),
          'Algemas': (b('algemas_m'), 0, -60), 'Hambúrguer': (b('hamburguer'), 0, -15), 'Pizza': (b('pizza_fatia'), 0, -48), 'Batata frita': (b('batata'), 0, -15), 'Refrigerante': (b('lata'), 0, -8), 'Colete médio': (b('colete_corpo'), 0, -5), 'Colete pesado': (b('colete_corpo'), 0, -5), 'Placa de colete': (b('placa'), 160, -10), 'Dinheiro': (b('tijolo'), 30, -35),
          'Pistola': (pi, 0, 0), 'Escopeta': (m('escopeta2'), 90, 0), 'Fuzil de assalto': (m('ak47'), 90, 0), 'TV': (m('tv'), 70, -5), 'Micro-ondas': (b('microondas'), 72, -10), 'Notebook': (m('notebook'), 25, -30), 'Tablet': (m('notebook'), 0, -89), 'Celular': (m('celular'), 75, 0), 'Mala': (m('mala'), 20, -10), 'Bancada': (m('bancada'), 60, -20), 'Mochila média': (b('mochila_m'), 108, -10), 'Mochila grande': (b('mochila_g'), 108, -10),
          'Caixa de mercadoria': (b('papelao'), 30, -25), 'Bolsa de grife': (m('mala'), 35, -15), 'Mochila impermeavel': (b('mochila_m'), 108, -10), 'Colar de perolas': (m('colar'), 90, 0), 'Pulseira de ouro': (m('pulseira'), 30, -35), 'Barra de ouro': (b('barras'), 35, -30), 'Chave de fenda': (b('chave_fenda'), 0, -60), 'Pendrive': (b('pendrive'), 30, -45), 'Armário': (b('armario_casa'), 70, -8), 'Baú': (b('bau'), 65, -20)}
pasta = P + 'Saved/fotos_itens'; os.makedirs(pasta, exist_ok=True); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); T = 768; so = [q for q in os.environ.get('SO', '').split(',') if q]


def camera(fonte, fmt):
    rt = RL.create_render_target2d(W, T, T, fmt); a = EA.spawn_actor_from_class(unreal.SceneCapture2D, o, R(0, 0, 0)); c = a.capture_component2d
    for k, v in dict(projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC, ortho_width=100.0, capture_source=fonte, texture_target=rt, capture_every_frame=False, capture_on_movement=False, primitive_render_mode=unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST).items(): c.set_editor_property(k, v)
    return a, c, rt


def faz():
    ca = camera(unreal.SceneCaptureSource.SCS_BASE_COLOR, unreal.TextureRenderTargetFormat.RTF_RGBA8); cn = camera(unreal.SceneCaptureSource.SCS_NORMAL, unreal.TextureRenderTargetFormat.RTF_RGBA16F); yield 1
    for k, (n, (md, yaw, inc)) in enumerate(MODELO.items()):
        if so and n not in so: continue
        s = A_(md)
        if not s: log('FALTA', n, md); continue
        x = s.get_bounding_box(); c = (x.min + x.max) * .5; g = R(0, inc, yaw); frente = unreal.MathLibrary.get_forward_vector(g); d = (x.max - x.min).length()
        a = EA.spawn_actor_from_class(unreal.StaticMeshActor, o - c, R(0, 0, 0)); a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.static_mesh_component.set_static_mesh(s); a.static_mesh_component.set_editor_property('force_nanite_for_masked', False) if False else None
        for q, (at, cc, rt) in enumerate((ca, cn)): at.set_actor_location_and_rotation(o - frente * (d + 100), g, False, True); cc.set_editor_property('ortho_width', d * 1.02); cc.clear_show_only_components(); cc.show_only_actor_components(a)
        yield (6 if k == 0 else .35)
        for r_ in range(3):
            for at, cc, rt in (ca, cn): cc.capture_scene()
            yield .15
        RL.export_render_target(W, ca[2], pasta, 'b_%s.png' % n); RL.export_render_target(W, cn[2], pasta, 'n_%s.exr' % n); a.destroy_actor()
    log('fotos', len(MODELO), pasta)


g_ = faz(); e = [0]


def tick(dt):
    if time.time() < e[0]: return
    try: e[0] = time.time() + next(g_); return
    except StopIteration: pass
    except Exception:
        import traceback; unreal.log_error(traceback.format_exc())
    unreal.unregister_slate_post_tick_callback(h_); unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)