# -*- coding: utf-8 -*-
"""ROUBO 3s (rodar.ps1 roubo/3s_provador.py -Editor): circulo do provador nas lojas de roupas (loja 8). Procura no chao da loja o ponto livre com mais espaco em volta e lugar para a camera na frente.
Apaga e refaz so a pasta 'Provador' do Outliner. O ponto do E e uma BP_Coisa tipo 5, loja 30 (jogador.bp: AbreProva). Rode depois de mudar as lojas."""
import math, os, time, traceback, unreal
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); V = unreal.Vector; SL = unreal.SystemLibrary; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE


def faz():
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == 'Provador']); al = AS.get_all_level_actors(); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); CIL = E.load_asset('/Engine/BasicShapes/Cylinder'); mat = lambda n: E.load_asset('/Game/Mapa/Materiais/MI_' + n)
    gente = [a for a in al if a.get_class().get_name() == 'BP_Pedestre_C']; lojas = [a for a in al if a.get_class().get_name() == 'BP_Coisa_C' and a.get_editor_property('Tipo') == 5 and a.get_editor_property('Loja') == 8]; log('lojas de roupa', len(lojas))
    P3 = lambda h: h.to_tuple()[4]
    bola = lambda a, b, r: SL.sphere_trace_single(W, a, b, r, CH, True, gente, ND, True)
    linha = lambda a, b: SL.line_trace_single(W, a, b, CH, True, gente, ND, True)
    ok = 0
    for l in lojas:
        c = l.get_editor_property('Centro'); melhor = None; N = {}; dz = []; nao = lambda q: N.__setitem__(q, N.get(q, 0) + 1)
        for r in range(170, 701, 45):
            for k in range(0, 360, 15):
                p = V(c.x + r * math.cos(math.radians(k)), c.y + r * math.sin(math.radians(k)), c.z); h = linha(p + V(0, 0, 60), p - V(0, 0, 260))
                if not h: nao('sem chao'); continue
                z = P3(h).z; dz.append(round(z - c.z))
                if abs(z - (c.z - 110)) > 60: nao('altura'); continue                      # em cima de movel ou fora do piso da loja
                if not linha(V(p.x, p.y, z + 120), V(p.x, p.y, z + 900)): nao('sem teto'); continue      # sem teto: rua
                if linha(V(p.x, p.y, z + 150), V(c.x, c.y, z + 150)): nao('parede'); continue      # parede entre o balcao e o circulo
                if bola(V(p.x, p.y, z + 95), V(p.x, p.y, z + 96), 82): nao('apertado'); continue
                f = []
                for g in range(0, 360, 15):
                    o = V(p.x, p.y, z + 150); q = bola(o, o + V(math.cos(math.radians(g)), math.sin(math.radians(g)), 0) * 400, 14); f.append(((P3(q) - o).length() if q else 400, g))
                cam = max(f); aberto = sorted(x[0] for x in f)[:8]
                if cam[0] < 230: nao('camera'); continue
                nota = min(cam[0], 340) + 1.5 * min(sum(aberto) / 8, 200) - .15 * r
                if melhor is None or nota > melhor[0]: melhor = (nota, V(p.x, p.y, z), cam[1], cam[0], aberto[0], r)
        if not melhor: log('SEM LUGAR', N, 'alturas', sorted((dz.count(q), q) for q in set(dz))[-6:], 'ator', [round(v) for v in l.get_actor_location().to_tuple()], l.get_actor_label(), [round(v) for v in c.to_tuple()]); continue
        _, p, g, dc, li, r = melhor
        a = AS.spawn_actor_from_class(CO, p + V(0, 0, 1.2), unreal.Rotator(0, 0, g)); a.set_actor_label('Provador'); a.set_folder_path('Provador'); m = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha')
        m.set_static_mesh(CIL); m.set_material(0, mat('branco')); m.set_collision_profile_name('NoCollision'); a.set_actor_scale3d(V(1.5, 1.5, .02))
        for k, v in dict(Tipo=5, Nome='Experimentar roupas', Centro=p + V(0, 0, 95), SoRoubo=False, SoPaz=True, Loja=30, Alcance=95.0).items(): a.set_editor_property(k, v)
        d = AS.spawn_actor_from_class(unreal.StaticMeshActor, p + V(0, 0, 1.6), unreal.Rotator(0, 0, 0)); d.set_actor_label('Provador, meio'); d.set_folder_path('Provador'); s = d.static_mesh_component; s.set_static_mesh(CIL); s.set_material(0, mat('escuro')); s.set_collision_profile_name('NoCollision'); d.set_actor_scale3d(V(1.32, 1.32, .02))
        ok += 1; log('provador', [round(v) for v in p.to_tuple()], 'frente', g, 'camera livre %.0f' % dc, 'espaco %.0f' % li, 'a %.0f do balcao' % r)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); log('provadores ok', ok, 'de', len(lojas))


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); t0 = time.time()


def tick(dt):
    if time.time() - t0 < 5: return          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.unregister_slate_post_tick_callback(h_)
    try: faz()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)
