# -*- coding: utf-8 -*-
"""MENU 3a (rodar.ps1 menu/3a_fotos.py -Editor): fotografa 4 carros do jogo em 32 direcoes (cor sem luz e relevo) em Saved/carros_menu. Nao salva nada no mapa.
Em seguida: menu/3_carros.py e menu/ue_2_menu.py."""
import json, os, re, time, unreal
P = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); MED = json.load(open(P + 'Ferramentas/modelos/pronto/medidas.json', encoding='utf-8')); A_ = unreal.EditorAssetLibrary.load_asset; RL = unreal.RenderingLibrary
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); MO = '/Game/Modelos/'; V, R = unreal.Vector, unreal.Rotator; o = V(0, 0, 60000)
pasta = P + 'Saved/carros_menu'; os.makedirs(pasta, exist_ok=True); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))


def peca(m, p, giro): a = EA.spawn_actor_from_class(unreal.StaticMeshActor, p, giro); a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); a.static_mesh_component.set_static_mesh(A_(m)); return a


def camera(fonte, fmt):
    rt = RL.create_render_target2d(W, 768, 768, fmt); g = R(0, -28, 0); a = EA.spawn_actor_from_class(unreal.SceneCapture2D, o + V(0, 0, 70) - unreal.MathLibrary.get_forward_vector(g) * 1500, g); c = a.capture_component2d
    for k, v in dict(projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC, ortho_width=620.0, capture_source=fonte, texture_target=rt, capture_every_frame=False, capture_on_movement=False, primitive_render_mode=unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST).items(): c.set_editor_property(k, v)
    return c, rt


def faz():
    cb, rb = camera(unreal.SceneCaptureSource.SCS_BASE_COLOR, unreal.TextureRenderTargetFormat.RTF_RGBA8); cn, rn = camera(unreal.SceneCaptureSource.SCS_NORMAL, unreal.TextureRenderTargetFormat.RTF_RGBA16F); yield 1
    for i, (c, slot, cor) in enumerate((('mazda3', 'Clearcoat', 'vermelho'), ('sedan2010', 'solar_body', 'branco'), ('picape78', 'Bodycolour', 'azul'), ('van', 'Carrosserie', 'prata'))):
        b = peca(MO + '%s/SM_%s' % (c, c), o, R(0, 0, 0)); ps = [b]
        for k, x in enumerate(b.static_mesh_component.static_mesh.static_materials):
            if re.sub(r'[^A-Za-z0-9\-]', '_', str(x.material_slot_name)) == slot: b.static_mesh_component.set_material(k, A_(MO + 'Base/Tintas/MI_%s_%s_%s' % (c, slot, cor)))
        K = unreal.AttachmentRule.KEEP_WORLD
        for q in ('TD', 'FD', 'TE', 'FE'): z = MED[c]['rodas'][q]; w = peca(MO + '%s_roda/SM_%s_roda' % (c, c), o + V(100 * z[0], 100 * z[2], 100 * z[1]), R(0, 0, 0 if q[1] == 'D' else 180)); w.attach_to_actor(b, '', K, K, K, False); ps.append(w)
        for k in (cb, cn): k.clear_show_only_components(); [k.show_only_actor_components(a) for a in ps]; k.capture_scene()
        yield 14 if i else 25
        for h in range(32):
            b.set_actor_rotation(R(0, 0, h * 11.25), True); yield .05
            for k in (cb, cn): k.capture_scene()
            yield .05; RL.export_render_target(W, rb, pasta, 'b_%d_%02d.png' % (i, h)); RL.export_render_target(W, rn, pasta, 'n_%d_%02d.exr' % (i, h))
        for a in ps: a.destroy_actor()
        log(c, 'ok')


g = faz(); e = [0]


def tick(dt):
    if time.time() < e[0]: return
    try: e[0] = time.time() + next(g); return
    except StopIteration: pass
    except Exception:
        import traceback; unreal.log_error(traceback.format_exc())
    unreal.unregister_slate_post_tick_callback(h_); unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)