# -*- coding: utf-8 -*-
"""So mede: perfil do chao nas duas pontas de cada beco (rampas.json). rodar com passos.ps1 roubo/ue_mede_rampas.py"""
import json, math, os, time, unreal
A0 = os.path.dirname(os.path.abspath(__file__))
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)
    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='rampas'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
else:
    AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); V = unreal.Vector; ML = unreal.MathLibrary; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    CHAO = ('Terreno', 'Calcada', 'Rua', 'Frente', 'Faixas')
    T = AS.get_all_level_actors(); becos = sorted([a for a in T if a.get_actor_label().startswith('Beco ')], key=lambda a: a.get_actor_label()); R = {}
    def olha(p, ig):      # atravessa o que nao e chao; devolve a altura do chao e o que havia em cima
        ig = list(ig); cima = []
        for _ in range(12):
            h = unreal.SystemLibrary.line_trace_single(W, p + V(0, 0, 500), p - V(0, 0, 900), CH, True, ig, unreal.DrawDebugTrace.NONE, True)
            if not h: return None, cima
            t = h.to_tuple(); n = t[9].get_actor_label() if t[9] else '?'
            if n.startswith(CHAO): return t[4].z, cima
            cima.append(n); ig.append(t[9])
        return None, cima
    for a in becos:
        tr = a.get_actor_transform(); e = a.get_actor_scale3d(); r = dict(lugar=[round(v, 1) for v in a.get_actor_location().to_tuple()], giro=round(a.get_actor_rotation().yaw, 2), escala=[round(v, 3) for v in e.to_tuple()], lados={})
        for q in (-1, 1):
            fora = ML.normal(ML.transform_direction(tr, V(q, 0, 0))); L = []; cima = {}
            for j in range(11):
                p0 = ML.transform_location(tr, V(q * 900, 1150 + 50 * j, 0)); li = []
                for i in range(0, 25):
                    z, c = olha(p0 + fora * (50 * i), [a]); li.append(None if z is None else round(z - p0.z, 1))
                    for n in c: cima[n] = min(cima.get(n, 999), i * .5)
                L.append(li)
            r['lados'][q] = dict(fora=[fora.x, fora.y], perfil=L, cima=cima); k = 12; fim = [l[int(round(6 * e.x / .5))] for l in L]; vao = [round(-180 * e.z - z) for z in fim if z is not None]
            unreal.log('MAPA %s lado %d escala %s vao na ponta cm %s..%s chao a 0/2/4/6/8 m %s em cima %s' % (a.get_actor_label(), q, r['escala'][0], min(vao or [0]), max(vao or [0]), [L[5][x] for x in (0, 4, 8, 12, 16)], dict(sorted(cima.items(), key=lambda x: x[1])[:5])))
        R[a.get_actor_label()] = r
    json.dump(R, open(A0 + '/rampas.json', 'w', encoding='utf-8'), ensure_ascii=False); unreal.log('MAPA becos %d' % len(R))