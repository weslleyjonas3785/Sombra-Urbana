# -*- coding: utf-8 -*-
"""CIDADE 15 (passos.ps1 cidade/15_mansoes.py): bairro murado das mansoes (medidas em mansoes.py), na pasta 'Mansoes' (apaga e refaz so ela). Tira arvores e capim de dentro do muro.
Depois: roubo/3u_casas.py (portas e interiores) e cidade/13_navegacao.py. Rode de novo se o mapa for refeito."""
import json, math, os, sys, time, unreal
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 5: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='mansoes15'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
else:
    P0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [P0, os.path.join(os.path.dirname(P0), 'mapa')]; import importlib, malha, mansoes as N; importlib.reload(N)
    L = json.load(open(os.path.join(os.path.dirname(P0), 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); ME = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty; AT = unreal.AssetToolsHelpers.get_asset_tools()
    log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); V = lambda x, y, z: unreal.Vector((N.C[0] + x - OX) * 100, (N.C[1] + y - OY) * 100, z * 100); R = lambda g: unreal.Rotator(0, 0, math.degrees(g)); PASTA = 'Mansoes'
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == PASTA]); al = AS.get_all_level_actors()

    def material(n, faz):
        c = '/Game/Mapa/Materiais/' + n; m = E.load_asset(c) if E.does_asset_exist(c) else AT.create_asset(n, '/Game/Mapa/Materiais', unreal.Material, unreal.MaterialFactoryNew()); ME.delete_all_material_expressions(m)
        def ex(k, **a):
            e = ME.create_material_expression(m, getattr(unreal, 'MaterialExpression' + k), -400, 0); [e.set_editor_property(q, v) for q, v in a.items()]; return e
        faz(m, ex); ME.recompile_material(m); E.save_loaded_asset(m, False); return m
    def grama(m, ex):
        w = ex('WorldPosition'); k = ex('ComponentMask', r=True, g=True, b=False, a=False); ME.connect_material_expressions(w, '', k, ''); d = ex('Divide', const_b=260.0); ME.connect_material_expressions(k, '', d, 'A')
        t = ex('TextureSample', texture=E.load_asset('/Game/Mapa/Texturas/T_grama_C')); ME.connect_material_expressions(d, '', t, 'UVs'); ME.connect_material_property(t, 'RGB', MP.MP_BASE_COLOR); ME.connect_material_property(ex('Constant', r=.92), '', MP.MP_ROUGHNESS)
    def agua(m, ex):
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        ME.connect_material_property(ex('Constant3Vector', constant=unreal.LinearColor(.02, .33, .45, 1)), '', MP.MP_BASE_COLOR); ME.connect_material_property(ex('Constant', r=.55), '', MP.MP_OPACITY); ME.connect_material_property(ex('Constant', r=.05), '', MP.MP_ROUGHNESS)
    novos = dict(grama=material('M_Gramado', grama), agua=material('M_AguaPiscina', agua)); mat = lambda n: novos.get(n) or E.load_asset('/Game/Mapa/Materiais/MI_' + n) or (_ for _ in ()).throw(AssertionError(n))

    # ---- o que ja existe dentro do muro
    dentro = lambda x, y, f=1.0: (x / (N.A * f)) ** 2 + (y / (N.B * f)) ** 2 < 1
    def loc(v): return v.x / 100 + OX - N.C[0], v.y / 100 + OY - N.C[1]
    saiu, fica = {}, {}
    for a in al:
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.static_mesh.get_name() if c.static_mesh else ''; ids = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t; x, y = loc(t.translation)
                if dentro(x, y, 1.02) or (abs(x) < 5.5 and N.RY0 - .5 < y < -40): ids.append(i)
            if not ids: continue
            if 'poste' in m.lower() or 'Rua' in m: fica[m] = fica.get(m, 0) + len(ids); continue
            c.modify(); c.remove_instances(ids); saiu[m] = saiu.get(m, 0) + len(ids)
        if a.get_class().get_name() not in ('WorldSettings', 'Brush') and dentro(*loc(a.get_actor_location())): fica[a.get_actor_label()] = a.get_class().get_name()
    log('tirados de dentro', saiu); log('ainda dentro', fica)
    SL = unreal.SystemLibrary; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NO = unreal.DrawDebugTrace.NONE; ig = [a for a in al if a.get_class().get_name().startswith(('BP_', 'Water')) or 'Limbo' in a.get_actor_label()]
    def z_em(x, y): h = SL.line_trace_single(W, V(x, y, 40), V(x, y, -5), CH, True, ig, NO, True); return h.to_tuple()[4].z / 100 if h else None
    zs = [z for x in range(-62, 63, 4) for y in range(-42, 43, 4) if dentro(x, y) for z in [z_em(x, y)] if z is not None]; boca = [z_em(x, N.RY0 - .1) for x in (-3.5, 0, 3.5)]; log('terreno dentro', round(min(zs), 2), round(max(zs), 2), 'boca da rampa', boca, 'mais fora', [z_em(0, N.RY0 - k) for k in (1, 2, 3, 4)]); assert max(zs) < N.ALTO - .02, 'terreno mais alto que o gramado'
    z0 = max(b for b in boca if b is not None) + .01; sob = [(y, round(z_em(x, y), 2), round(N.rampa_z(y, z0), 2)) for x in (-3, 0, 3) for y in range(-47, -34, 2) if z_em(x, y) and z_em(x, y) > N.rampa_z(y, z0)]; log('terreno furando a rampa', sob)

    def por(m, p, g, nome, solido=True):
        a = AS.spawn_actor_from_class(unreal.StaticMeshActor, p, R(g), False); a.static_mesh_component.set_static_mesh(m); a.set_actor_label(nome); a.set_folder_path(PASTA); a.static_mesh_component.set_collision_profile_name('BlockAll' if solido else 'NoCollision'); return a
    S = '/Game/Mapa/Mundo/SM_Mansoes_'; por(malha.salvar(N.chao(malha.Malha(), z0), S + 'Chao', mat), V(0, 0, 0), 0, 'Mansoes chao e muro')
    ms = [malha.salvar(q(malha.Malha()), S + n, mat, nanite=n != 'Agua') for q, n in ((N.casa, 'Casa'), (N.quintal, 'Quintal'), (N.agua, 'Agua'))]
    for i, q in enumerate(N.MAN): [por(m, V(q[0], q[1], N.ALTO), q[2], 'Mansao %d %s' % (i + 1, n), n != 'agua') for m, n in zip(ms, ('casa', 'quintal', 'agua'))]
    pal = E.load_asset('/Game/Mapa/Arvores/arv_palmeira/SM_arv_palmeira'); moi = E.load_asset('/Game/Mapa/Arvores/arv_moita/SM_arv_moita'); esc = [t.scale3d.z for a in al for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent) if c.static_mesh == pal and c.get_instance_count() for t in [c.get_instance_transform(0, True)] for t in [t[-1] if isinstance(t, tuple) else t]][:3]; log('escala das palmeiras do mapa', esc); k = esc[0] if esc else 1.0
    for i, (x, y) in enumerate(N.PALMAS): a = por(pal, V(x, y, N.ALTO - .1), i * 1.3, 'Mansao palmeira %d' % i); a.set_actor_scale3d(unreal.Vector(k, k, k))
    for i, (x, y) in enumerate(N.POSTES):
        a = AS.spawn_actor_from_class(unreal.PointLight, V(x, y, N.ALTO + 4.0), R(0), False); a.set_actor_label('Mansao luz %d' % i); a.set_folder_path(PASTA); q = a.point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE)
        for n, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=30.0, attenuation_radius=1500.0, cast_shadows=False, max_draw_distance=9000.0, max_distance_fade_range=1500.0, light_color=unreal.Color(r=255, g=226, b=184, a=255)).items(): q.set_editor_property(n, v)
    log('mansoes prontas', unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'))