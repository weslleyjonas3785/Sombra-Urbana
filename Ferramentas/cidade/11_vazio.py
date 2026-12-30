# -*- coding: utf-8 -*-
"""CIDADE 11 (passos.ps1 cidade/11_vazio.py): olha a cidade de cima, um raio a cada 3 m, e grava o que ha em cada ponto (cidade/vazio.json). So mede, nao muda nada."""
import json, os, time, unreal
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 5: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='vazio'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
else:
    A = os.path.dirname(os.path.abspath(__file__)); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); V = unreal.Vector; W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); t0 = time.time()
    al = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors(); CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NO = unreal.DrawDebugTrace.NONE
    ig = [a for a in al if a.get_class().get_name().startswith(('BP_Carro', 'BP_Pedestre', 'BP_Policial', 'BP_Ladrao')) or 'Limbo' in a.get_actor_label()]; nomes = {}; pts = []; Z = []; P = 3
    for x0, y0, x1, y1 in ((556, 340, 1010, 520), (1326, 455, 1990, 770)):
        for y in range(y0, y1, P):
            for x in range(x0, x1, P):
                X, Y = (x - 1008) * 100, (y - 567) * 100; h = unreal.SystemLibrary.line_trace_single(W, V(X, Y, 20000), V(X, Y, -500), CH, False, ig, NO, True); h = h.to_tuple() if h else None
                n = h[9].get_actor_label() if h and h[9] else '-'; n = n.rstrip('0123456789_ ') if n.startswith(('casa', 'predio')) else n; pts.append((x, y, nomes.setdefault(n, len(nomes)), round(h[4].z / 100, 2) if h else None))
    arv = []
    for a in al:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.static_mesh.get_name() if c.static_mesh else ''
            if not m.startswith('SM_arv_'): continue
            for i in range(c.get_instance_count()) if isinstance(c, unreal.InstancedStaticMeshComponent) else [None]:
                t = c.get_world_transform() if i is None else c.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t; p = t.translation; arv.append((m, round(p.x / 100 + 1008, 1), round(p.y / 100 + 567, 1), round(p.z / 100, 2), round(t.scale3d.z, 2), a.get_actor_label(), c.get_class().get_name()))
    cs = [(a.get_actor_label(), str(a.get_folder_path()), round(a.get_actor_location().x / 100 + 1008, 1), round(a.get_actor_location().y / 100 + 567, 1), a.static_mesh_component.static_mesh.get_name() if a.static_mesh_component.static_mesh else '') for a in al if isinstance(a, unreal.StaticMeshActor)]
    json.dump(dict(passo=P, nomes=list(nomes), pts=pts, arv=arv, casas=cs), open(A + '/vazio.json', 'w', encoding='utf-8')); log('pontos', len(pts), 'plantas', len(arv), 'atores', len(cs), round(time.time() - t0), 's')