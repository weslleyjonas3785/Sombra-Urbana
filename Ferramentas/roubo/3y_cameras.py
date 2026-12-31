# -*- coding: utf-8 -*-
"""ROUBO 3y (rodar.ps1 roubo/3y_cameras.py -Editor; pode repetir, sempre depois de 3_becos.py): toda camera que nao tem teto logo acima
vai para a parede mais perto, com o suporte encostado nela. Sem parede em 12 m, ganha um poste."""
import math, os, time, traceback, unreal
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); V = unreal.Vector; SL = unreal.SystemLibrary; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE
BRACO = 72.0      # cm da placa do suporte ate a camera


def faz():
    AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); AS.destroy_actors([a for a in AS.get_all_level_actors() if a.get_actor_label() == 'Poste da camera']); al = [a for a in AS.get_all_level_actors() if a]
    sup = [a for a in al if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == 'SM_suporte_camera']
    cam = [a for a in al if a.get_class().get_name() == 'BP_Coisa_C' and a.get_editor_property('Tipo') == 17]; fora = sup + cam + [a for a in al if a.get_class().get_name() in ('BP_Pedestre_C', 'BP_Carro_C')]
    raio = lambda a, b: (lambda h: h.to_tuple() if h else None)(SL.line_trace_single(W, a, b, CH, True, fora, ND, True)); log('cameras', len(cam), 'com suporte', len(sup)); n = 0
    for s in sup:
        c = min(cam, key=lambda q: (q.get_actor_location() - s.get_actor_location()).length()); p = c.get_actor_location(); q = p + V(0, 0, 17); op = []
        for g in range(0, 360, 5):
            d = V(math.cos(math.radians(g)), math.sin(math.radians(g)), 0); h = raio(q, q + d * 1200)
            if not h or abs(h[6].z) > .1: continue
            m = V(h[6].x, h[6].y, 0); m = m / m.length()
            if (-(d.x * m.x + d.y * m.y)) < .9: continue
            k = raio(q, q - m * 1200)                       # de frente para a parede
            if not k or not all(raio(k[4] + m * 20 + V(-m.y, m.x, 0) * l + V(0, 0, z), k[4] - m * 20 + V(-m.y, m.x, 0) * l + V(0, 0, z)) for l in (-9, 9) for z in (-12, 11)): continue      # a placa inteira precisa de parede atras
            op.append((k[3], round(m.x, 3), round(m.y, 3), k[4], str(k[9].get_actor_label()) if k[9] else '?'))
        if not op: 
            f = c.get_actor_forward_vector(); b = p + V(0, 0, 17) - f * (BRACO + 5); h = raio(b, b - V(0, 0, 1500)); s.set_actor_location_and_rotation(p + V(0, 0, 17), unreal.Rotator(0, 0, c.get_actor_rotation().yaw), False, True)
            if not h: log('SEM CHAO', c.get_actor_label()); continue
            alt = b.z + 12 - h[4].z; t = AS.spawn_actor_from_class(unreal.StaticMeshActor, V(b.x, b.y, h[4].z + alt / 2), unreal.Rotator(0, 0, 0)); t.set_actor_label('Poste da camera'); t.set_folder_path('Becos/Condominio'); q = t.static_mesh_component; q.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cylinder')); q.set_material(0, unreal.load_asset('/Game/Mapa/Materiais/MI_escuro')); t.set_actor_scale3d(V(.1, .1, alt / 100)); log('poste', c.get_actor_label(), 'altura %.0f' % alt, 'em', h[9].get_actor_label() if h[9] else '?'); continue
        # de preferencia a parede que fica atras do olhar da camera
        f = c.get_actor_forward_vector(); op.sort(key=lambda o: o[0] + (900 if f.x * o[1] + f.y * o[2] < .2 else 0)); d, x, y, onde, quem = op[0]; m = V(x, y, 0); m = m / m.length(); np_ = onde + m * BRACO
        c.modify(); s.modify(); c.set_actor_location(V(np_.x, np_.y, p.z), False, True); c.set_editor_property('Centro', V(np_.x, np_.y, p.z)); s.set_actor_location_and_rotation(V(np_.x, np_.y, p.z + 17), unreal.Rotator(0, 0, math.degrees(math.atan2(y, x))), False, True)
        if f.x * m.x + f.y * m.y < .2: c.set_actor_rotation(unreal.Rotator(0, 0, math.degrees(math.atan2(y, x))), True)
        n += 1; log('presa', c.get_actor_label(), 'em', quem, 'andou %.0f cm' % (np_ - q).length(), [round(v) for v in (np_ - V(0, 0, 17)).to_tuple()], 'giro', round(c.get_actor_rotation().yaw))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); log('cameras presas', n, 'de', len(sup))


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); t0 = time.time()


def tick(dt):
    if time.time() - t0 < 5: return          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.unregister_slate_post_tick_callback(h_)
    try: faz()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)