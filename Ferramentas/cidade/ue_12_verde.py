# -*- coding: utf-8 -*-
"""CIDADE ue_12 (passos.ps1 cidade/ue_12_verde.py -Editor; depois de 12_verde.py): poe no mapa as casas, caminhos, arvores, bancos e postes de cidade/verde.json, na pasta 'Verde' (apaga e refaz so ela).
Depois rode 7_arvores.py. Rode de novo se 3_becos.py ou ue_4_nivel.py refizerem o mapa."""
import json, math, os, time, unreal
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 5: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='verde'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
else:
    import sys, importlib.util as U
    A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A, os.path.join(os.path.dirname(A), 'mapa')]; import relevo as r, malha
    sp = U.spec_from_file_location('calcada10', A + '/10_calcada.py'); fonte = open(A + '/10_calcada.py', encoding='utf-8').read().split("if __name__ == '__main__'")[0]; c10 = U.module_from_spec(sp); exec(compile(fonte, A + '/10_calcada.py', 'exec'), c10.__dict__)
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); SL = unreal.SystemLibrary; SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); V = lambda x, y, z: unreal.Vector((x - r.OX) * 100, (y - r.OY) * 100, z * 100); R = lambda a: unreal.Rotator(0, 0, math.degrees(a)); D = json.load(open(A + '/verde.json', encoding='utf-8')); mat = lambda n: E.load_asset('/Game/Mapa/Materiais/MI_' + n)
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()).startswith('Verde')]); al = AS.get_all_level_actors()
    chao = [a for a in al if a.get_actor_label().startswith(('Terreno', 'Mar', 'Lago', 'Limbo', 'SM_Limbo')) or 'Limbo' in a.get_actor_label()]; plantas = [a for a in al for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh and c.static_mesh.get_name().startswith('SM_arv_')]
    anda = [a for a in al if a.get_class().get_name().startswith(('BP_Pedestre', 'BP_Policial', 'BP_Ladrao'))]; ig = list(set(chao + plantas + anda)); fixos = [(a.get_actor_location(), a) for a in al if a not in ig and a.get_actor_location().length() > 500]
    # ---- casas
    boas, fora = [], []; TP = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]; toldos = ['toldo', 'toldo_generico', 'toldo_carro', 'toldo_restaurante', 'toldo_surf', 'toldo_oficina']; Ms = malha.Malha(); area = [0.0]; lig = 0
    for k, p in enumerate(D['casas']):
        w, d = r.L['tam_predios'][p['tipo']]; e = r.Eixo(p); bate = None
        for o, a in fixos:
            if abs(o.x - V(p['x'], 0, 0).x) < 1500 and abs(o.y - V(0, p['y'], 0).y) < 1500:
                x, y = e.local(o.x / 100 + r.OX, o.y / 100 + r.OY)
                if abs(x) < w / 2 + 1 and -d / 2 - 2.5 < y < d / 2 + 1 and not a.get_actor_label().startswith('Nome '): bate = a.get_actor_label(); break
        if not bate:      # raios de lado a lado em duas alturas: nada solido no lugar da casa
            for z in (.6, 2.0):
                for i in range(5):
                    y = -d / 2 - 2 + (d + 3) * i / 4; a, b = e.xy(-w / 2 - 1, y), e.xy(w / 2 + 1, y); h = SL.line_trace_single(W, V(*a, p['z'] + z), V(*b, p['z'] + z), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ig, unreal.DrawDebugTrace.NONE, True)
                    if h: bate = bate or h.to_tuple()[9].get_actor_label()
        if bate: fora.append((k, bate)); continue
        boas.append(p)
    for p in boas: p['modelo'] = p['tipo']; r._pr[int(p['x'] // 40), int(p['y'] // 40)].append(p)
    for k, p in enumerate(boas):
        a = AS.spawn_actor_from_class(unreal.StaticMeshActor, V(p['x'], p['y'], p['z']), R(p['ang']), False); c = a.static_mesh_component; c.set_static_mesh(E.load_asset('/Game/Mapa/Modelos/SM_' + p['tipo'])); a.set_actor_label('%s_Verde_%03d' % (p['tipo'] if p['tipo'].startswith('casa') else 'casa_' + p['tipo'], k)); a.set_folder_path('Verde/Casas')
        for s, m in (('parede', 'parede_%d' % p['cor']), ('toldo', toldos[p['cor']])):
            i = c.get_material_index(s)
            if i >= 0: c.set_material(i, mat(m))
        lig += any([c10.faixa(Ms, r.Eixo(p), *f, 14.0, area) for f in c10.PORTA.get(p['tipo'], [])])
    log('casas', len(boas), 'de', len(D['casas']), 'com caminho ate a calcada', lig, 'recusadas', fora)
    # ---- caminhos: tapete acompanhando o chao, com saia dos lados
    for ci, c in enumerate(D['caminhos']):
        p, fecha, alto = c['p'], c.get('fecha'), .075 if c.get('fecha') else .055; q = [p[0]]
        for a, b in zip(p, p[1:]):
            n = max(1, round(math.dist(a, b) / 1.0)); q += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(1, n + 1)]
        if fecha: q[-1] = q[0]
        L = []
        for i, (x, y) in enumerate(q):
            a = q[i - 1] if i else (q[-2] if fecha else q[0]); b = q[i + 1] if i + 1 < len(q) else (q[1] if fecha else q[-1]); h = math.dist(a, b) or 1; nx, ny = -(b[1] - a[1]) / h, (b[0] - a[0]) / h; col = []
            for j in range(5):
                o = (j / 4 - .5) * c['larg']; u, v = x + nx * o, y + ny * o; z = max(r.altura(u + i_, v + j_) for i_ in (-.4, 0, .4) for j_ in (-.4, 0, .4)) + alto
                if not fecha and r.dist_rua(u, v) < r.CALC + .3: z = r.altura(u, v, r.alt) + r.ALT_CALCADA - .008
                col.append((u - r.OX, v - r.OY, z))
            L.append((col, nx, ny))
        for (A1, nx, ny), (B1, _, _) in zip(L, L[1:]):
            for j in range(4): Ms.face([A1[j], B1[j], B1[j + 1], A1[j + 1]], 'passeio', (0, 0, 1))
            for j, s in ((0, -1), (4, 1)): a, b = A1[j], B1[j]; Ms.face([a, b, (b[0], b[1], b[2] - .6), (a[0], a[1], a[2] - .6)], 'concreto', (s * nx, s * ny, 0))
    malha.salvar(Ms, '/Game/Mapa/Mundo/SM_Verde_Caminhos', mat); a = AS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), R(0), False); a.static_mesh_component.set_static_mesh(E.load_asset('/Game/Mapa/Mundo/SM_Verde_Caminhos')); a.static_mesh_component.set_collision_profile_name('BlockAll'); a.set_actor_label('Terreno Verde Caminhos'); a.set_folder_path('Verde')
    # ---- arvores antigas que ficaram no meio dos caminhos novos saem (as novas ja nascem longe deles)
    CP = [((a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n), c['larg'] / 2 + 1.8) for c in D['caminhos'] for a, b in zip(c['p'], c['p'][1:]) for n in [max(1, round(math.dist(a, b)))] for t in range(n + 1)]; saiu = 0
    for a in set(plantas):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            ids = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t; x, y = t.translation.x / 100 + r.OX, t.translation.y / 100 + r.OY
                if any(abs(q[0] - x) < l and math.dist(q, (x, y)) < l for q, l in CP): ids.append(i)
            if ids: c.modify(); c.remove_instances(ids); saiu += len(ids)
    log('arvores antigas tiradas dos caminhos', saiu)
    # ---- plantas, bancos e postes: mesmas malhas e ajustes dos que ja existem
    def modelo(rot): return next(a for a in al if a.get_actor_label() == rot).get_component_by_class(unreal.InstancedStaticMeshComponent)
    def por(rot, de, trs):
        a = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), R(0), False); p = unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(a)[0]); p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent); SO.add_new_subobject(p)
        c = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent); o = modelo(de); c.set_static_mesh(o.static_mesh)
        for i, m in enumerate(o.get_editor_property('override_materials')): m and c.set_material(i, m)
        for k in ('cast_shadow', 'world_position_offset_disable_distance'): c.set_editor_property(k, o.get_editor_property(k))
        c.set_collision_profile_name('BlockAll'); c.add_instances(trs, False, True); a.set_actor_label(rot); a.set_folder_path('Verde'); log(rot, c.get_instance_count(), c.static_mesh.get_name())
    g = lambda i: math.radians(i * 137.5); T = lambda x, y, z, a, e=1.0: unreal.Transform(V(x, y, z), R(a), unreal.Vector(e, e, e)); livre = lambda x, y: r.predio_em(x, y, 1.0) is None
    for t, n in ((0, 'Arvore_A'), (1, 'Arvore_B')): por(n + ' verde', n, [T(x, y, z, g(i), e) for i, (x, y, z, k, e) in enumerate(D['arvores']) if k == t])
    por('Bancos verde', 'BancosDoParque', [T(x, y, z, a) for x, y, z, a in D['bancos'] if livre(x, y)]); PO = [q for q in D['postes'] if livre(q[0], q[1])]; por('Postes verde', 'Postes', [T(*q) for q in PO])
    m = next(a for a in al if a.get_class().get_name() == 'BP_Mundo_C'); luz = lambda x, y, z, a: V(x + 2.4 * math.sin(a), y - 2.4 * math.cos(a), z + 7.8); m.modify(); m.set_editor_property('Postes', [luz(*q) for q in r.L['postes']] + [luz(*q) for q in PO]); log('luzes de poste', len(m.get_editor_property('Postes')))
    D['casas'] = [{k: v for k, v in p.items() if k != 'modelo'} for p in boas]; json.dump(D, open(A + '/verde.json', 'w', encoding='utf-8'), ensure_ascii=False)
    log('verde ok', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))