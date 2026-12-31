# -*- coding: utf-8 -*-
"""ROUBO 3w2 (passos.ps1 roubo/3w2_interiores.py; depois de 3_becos.py e 3w_casas.py; pode repetir): por dentro das 24 casas de roubar, cada uma diferente (casas32.py).
Refaz o que esta nas pastas 'Becos/Casa <nome>' menos a casa e as tres portas, leva os moradores para lugares livres e poe a estante de itens raros nas casas que se compram (pasta 'Raros')."""
import importlib, json, math, os, random, sys, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A0, os.path.join(os.path.dirname(A0), 'mapa')]
import casas32 as K, malha, planta22 as PL, escala; [importlib.reload(m) for m in (malha, K)]
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PM = '/Game/Roubo/Modelos/SM_'; A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p))
MI = lambda n: A('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja', 'piso_interno': 'MI_madeira_clara', 'parede_interna': 'MI_branco', 'quadro': 'M_Quadro'}.get(n, 'MI_' + n)); R = lambda g: unreal.Rotator(0, 0, g)


def quadro(k, w=.9, h=.7, b=.07):      # caixa rasa que esconde o cofre; dobradica na esquerda (x 0)
    M = malha.Malha(); M.caixa(w / 2, -.055, 0, w, .11, h, 'porta', fundo=True)
    for x, z, a, c in ((w / 2, 0, w, b), (w / 2, h - b, w, b), (b / 2, b, b, h - 2 * b), (w - b / 2, b, b, h - 2 * b)): M.caixa(x, -.125, z, a, .03, c, 'bronze', fundo=True)
    q = (k % 4, k // 4); uv = lambda s, t: ((q[0] + .01 + .98 * s) / 4, (q[1] + .01 + .98 * t) / 4)
    M.face([(b, -.113, b), (w - b, -.113, b), (w - b, -.113, h - b), (b, -.113, h - b)], 'quadro', (0, -1, 0), [uv(0, 1), uv(1, 1), uv(1, 0), uv(0, 0)]); return M


def tapete():      # canto na origem
    M = malha.Malha(); M.caixa(.75, .55, 0, 1.5, 1.1, .016, 'vermelho', fundo=True); M.caixa(.75, .55, .016, 1.3, .9, .003, 'amarelo'); M.caixa(.75, .55, .019, 1.2, .8, .003, 'azul_navio'); return M


def cofre(chao, est):
    """0 fechado, 1 aberto com dinheiro, 2 aberto e vazio. u = de lado, v = para fora, w = para cima (no chao vira o fundo)"""
    M = malha.Malha()
    def B(u, v, w, du, dv, dw, m): M.caixa(*((u, w - .25 + dw / 2, v, du, dw, dv) if chao else (u, -v - dv / 2, w, du, dv, dw)), m, fundo=True)
    e = .012 if chao else .05
    for u, w, du, dw in ((0, 0, .56, .04), (0, .46, .56, .04), (-.26, .04, .04, .42), (.26, .04, .04, .42)): B(u, 0, w, du, e, dw, 'chapa')
    B(0, 0, .04, .48, .006, .42, 'escuro')
    if est == 0:
        B(0, 0, .04, .48, e - .004, .42, 'aco'); B(.12, e - .004, .2, .1, .02, .1, 'escuro'); B(-.12, e - .004, .15, .03, .03, .2, 'bronze')
    else: B(-.27, e, .04, .03, .44, .42, 'aco')
    if est == 1:
        for i in range(3):
            for j in range(2): B(-.14 + .14 * i, .006, .08 + .17 * j, .11, .03, .13, 'nota')
        B(.17, .006, .3, .06, .03, .1, 'ouro')
    return M


def raro(k):      # uns 16 cm, em pe na estante
    M = malha.Malha(); X = lambda *a: M.caixa(*a, fundo=True); C = lambda *a, **q: M.cilindro(*a, fundo=True, **q); X(0, 0, 0, .13, .1, .015, 'escuro')
    if k == 0: C(0, 0, .015, .05, .02, 'ouro', n=24); C(0, 0, .035, .043, .004, 'branco', n=24); X(0, .01, .039, .005, .035, .003, 'escuro'); X(0, .06, .02, .02, .02, .012, 'ouro')
    elif k == 1: X(0, 0, .015, .12, .02, .16, 'ouro'); X(0, -.011, .03, .095, .004, .13, 'azul_navio'); X(0, -.014, .03, .06, .003, .05, 'vermelho'); X(0, -.014, .085, .035, .003, .045, 'parede_1')
    elif k == 2: X(0, 0, .015, .11, .02, .12, 'ouro'); X(0, -.011, .05, .08, .003, .06, 'vermelho'); X(0, 0, .135, .08, .02, .01, 'ouro')
    elif k == 3: X(0, .01, .015, .16, .012, .16, 'madeira'); [X(0, .002 - .001 * i, .095 - r, 2 * w, .003, 2 * r, m) for i, (r, w, m) in enumerate(((.07, .035, 'ouro'), (.05, .062, 'ouro'), (.02, .02, 'escuro')))]
    elif k == 4: X(0, 0, .015, .11, .03, .15, 'cont_vermelho'); X(.004, 0, .02, .108, .022, .14, 'branco'); X(0, -.016, .08, .06, .003, .04, 'branco')
    elif k == 5: C(0, 0, .015, .06, .025, 'bronze', n=24); C(0, 0, .04, .05, .003, 'branco', n=24); X(0, .018, .043, .008, .04, .003, 'vermelho'); X(0, -.018, .043, .008, .04, .003, 'escuro')
    elif k == 6: C(0, 0, .015, .008, .05, 'azul_claro', n=8, r2=.05); C(0, 0, .065, .05, .02, 'azul_claro', n=8, r2=.03)
    elif k == 7: X(0, .01, .015, .02, .02, .05, 'escuro'); [X(0, 0, .11 - r, 2 * w, .012, 2 * r, 'bronze') for r, w in ((.05, .02), (.042, .036), (.028, .046), (.012, .051))]
    elif k == 8: X(0, 0, .015, .03, .03, .04, 'escuro'); X(0, 0, .055, .1, .04, .1, 'bronze'); X(0, 0, .155, .07, .04, .02, 'bronze'); [X(q * .024, -.021, .11, .022, .004, .01, 'escuro') for q in (-1, 1)]; X(0, -.026, .085, .014, .014, .03, 'bronze'); X(0, -.021, .067, .04, .004, .008, 'escuro')
    else: X(0, .01, .015, .1, .05, .1, 'escuro'); X(0, -.025, .035, .06, .03, .06, 'madeira'); X(0, -.05, .042, .046, .02, .046, 'chapa'); X(0, .01, .115, .03, .02, .015, 'chapa')
    return M


def estante():
    M = malha.Malha(); X = lambda *a: M.caixa(*a, fundo=True); X(0, -.015, 0, 1.86, .03, 1.0, 'madeira')
    for z in (.06, .5): X(0, -.14, z, 1.78, .24, .03, 'escuro')
    X(0, -.03, .95, 1.86, .04, .05, 'ouro'); return M


def tintas():
    ML = unreal.MaterialEditingLibrary; MT = '/Game/Mapa/Materiais/MI_'
    for n, de, cor, k in (('bronze', 'ouro', (.62, .33, .13), dict(Metal=.85, Aspereza=.38)), ('parede_noite', 'parede_1', (.17, .22, .36), {}), ('parede_barro', 'parede_1', (.6, .27, .18), {})):
        m = E.load_asset(MT + n) if E.does_asset_exist(MT + n) else E.duplicate_asset(MT + de, MT + n); ML.set_material_instance_vector_parameter_value(m, 'Cor', unreal.LinearColor(*cor, 1)); [ML.set_material_instance_scalar_parameter_value(m, a, b) for a, b in k.items()]; ML.update_material_instance(m); E.save_loaded_asset(m, False)


def faz():
    tintas()
    import time; t0 = time.time(); [malha.salvar(malha.casa_roubo((K.PAREDES[k], K.LUZES[k])), PM + 'casa_roubo_%d' % k, MI, nanite=False) for k in range(3)]
    for k in range(12): malha.salvar(quadro(k), PM + 'quadro_porta_%d' % k, MI, nanite=False)
    for c in (0, 1):
        for e in range(3): malha.salvar(cofre(c, e), PM + 'cofre_oculto_%d%d' % (c, e), MI, nanite=False)
    malha.salvar(tapete(), PM + 'tapete', MI, nanite=False, colisao=False); malha.salvar(estante(), PM + 'estante_raros', MI, nanite=False)
    for k in range(10): malha.salvar(raro(k), PM + 'raro_%d' % k, MI, nanite=False, colisao=False)
    log('modelos', round(time.time() - t0)); unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa')
    T = {}
    for a in AS.get_all_level_actors(): T.setdefault(str(a.get_folder_path()), []).append(a)
    AS.destroy_actors(T.get('Raros', [])); n = dict(casas=0, tirados=0, coisas=0, moveis=0, gente=0); random.seed(32)
    for c in K.casas():
        nome = c['nome']; pa = 'Becos/Casa ' + nome; pasta = T.get(pa, []); h = [a for a in pasta if a.get_actor_label() == 'Casa ' + nome]
        assert len(h) == 1, (nome, len(h)); h = h[0]; X = h.get_actor_transform(); g0 = h.get_actor_rotation().yaw; P = lambda x, y, z: X.transform_location(unreal.Vector(x * 100, y * 100, z * 100))
        fora = [a for a in pasta if a != h and not a.get_actor_label().startswith('Porta')]; n['tirados'] += len(fora); AS.destroy_actors(fora); m = K.monta(c); t = m['tema']; n['casas'] += 1
        sm = h.static_mesh_component; sm.set_static_mesh(A(PM + 'casa_roubo_%d' % c['planta'])); sm.set_editor_property('override_materials', [])
        for i, sl in enumerate(sm.get_material_slot_names()):
            q = {'piso_interno': t['piso'], 'parede_interna': t['cor']}.get(str(sl))
            if q: sm.set_material(i, MI(q))
        def guarda(a, r): a.set_actor_label(r); a.set_folder_path(pa); return a
        def movel(ml, x, y, z, g, e, co, r):
            a = guarda(AS.spawn_actor_from_class(unreal.StaticMeshActor, P(x, y, z), R(g0 + g), False), r); q = a.static_mesh_component; q.set_static_mesh(ml); a.set_actor_scale3d(unreal.Vector(e, e, e)); n['moveis'] += 1
            q.set_editor_property('ld_max_draw_distance', 6000.0)
            if r == 'comoda': [q.set_material(i, MI('marmore')) for i, sl in enumerate(q.get_material_slot_names()) if 'azul' in str(sl)]
            if not co: q.set_collision_profile_name('NoCollision')
        def coisa(tp, nm, ml, x, y, z, g, e=1.0, centro=None, co=False, **k):
            a = guarda(AS.spawn_actor_from_class(CO, P(x, y, z), R(g0 + g), False), '%s %s' % (nm, nome))
            for q, w in dict(Tipo=tp, Nome=nm, Centro=P(*(centro or (x, y, z + .15))), **k).items(): a.set_editor_property(q, w)
            a.set_actor_scale3d(unreal.Vector(e, e, e)); q = next(i for i in a.get_components_by_class(unreal.StaticMeshComponent) if i.get_name() == 'Malha')      # a referencia so depois das propriedades
            if ml: q.set_static_mesh(ml)
            q.set_editor_property('ld_max_draw_distance', 6000.0)
            if not co: q.set_collision_profile_name('NoCollision')
            n['coisas'] += 1; return a
        for p, x, y, z, g, e, co in m['moveis']: movel(A(K.PECA[p][0]), x, y, z, g, e, co, p)
        for nm, p, x, y, z, g, e, v in m['rouba']: coisa(0, nm, A(K.PECA[p][0]), x, y, z, g, e, centro=(x, y, z + (.5 if p.startswith('quadro') else .15)), Valor=int(v * random.uniform(.85, 1.15)))
        x, y, z, g = m['pagina']; coisa(40, 'Ler a página', A(K.PECA['livro'][0]), x, y, z, g, 1.2, SoRoubo=False, Hist=c['tema'], Pag=c['pag'], Alcance=240.0)
        for x, y, g, bom in m['armarios']: coisa(16, 'Armario', A(PM + 'armario'), x, y, K.Z, g, co=True, centro=(x, y, K.Z + 1.1), Trancada=bom, Valor=100)
        x, y, g = m['cofre']; dx, dy = K.gira(0, -.3, g); coisa(3, 'Cofre', A(K.PECA['cofre'][0]), x, y, K.Z, g, co=True, centro=(x + dx, y + dy, .6), Valor=random.randint(*t['cofre']))
        # esconderijo: o quadro ou o tapete cobre um cofre que so passa a valer depois de aberto
        fim = c['pag'] == 3; ky = dict(Valor=random.randint(2500, 6000), Ativo=False, Raro=c['raro'], Hist=c['tema'] if fim else -1, CofMalhas=[A(PM + 'cofre_oculto_%d%d' % (c['chao'], e)) for e in range(3)], Alcance=260.0)
        if c['chao']: x, y = m['segredo']; q = coisa(3, 'Cofre escondido', ky['CofMalhas'][0], x, y, K.Z + .004, 0, centro=(x, y, .35), **ky); coisa(41, 'Levantar o tapete', A(PM + 'tapete'), x - .75, y - .55, K.Z + .022, 0, centro=(x, y, .3), Par=q, Abre=100.0, Alcance=230.0)
        else:
            x, y, l = m['segredo']; g = K.GIRO[l]; q = coisa(3, 'Cofre escondido', ky['CofMalhas'][0], x, y, 1.28, g, centro=(x + K.gira(0, -.2, g)[0], y + K.gira(0, -.2, g)[1], 1.5), **ky); dx, dy = K.gira(-.45, 0, g)
            coisa(41, 'Olhar atrás do quadro', A(PM + 'quadro_porta_%d' % ((c['quadro'] + 5) % 12)), x + dx, y + dy, 1.18, g, centro=(x + K.gira(0, -.2, g)[0], y + K.gira(0, -.2, g)[1], 1.5), Par=q, Abre=-105.0, Alcance=230.0)
        for x, y in K.LUZES[c['planta']]:
            q = guarda(AS.spawn_actor_from_class(unreal.PointLight, P(x, y, escala.H_CASA - .4), R(0), False), 'Luz ' + nome).point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE)
            for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=18, attenuation_radius=900, cast_shadows=False, max_draw_distance=4000.0, max_distance_fade_range=800.0, light_color=unreal.Color(r=t['luz'][0], g=t['luz'][1], b=t['luz'][2], a=255)).items(): q.set_editor_property(k, v)
        for i, a in enumerate(T.get('Cidade/Pessoas nos locais/' + nome, [])):
            x, y = K.PESSOAS[c['planta']][i % 3]; p = P(x, y, 0); p.z = a.get_actor_location().z; a.set_actor_location(p, False, False); n['gente'] += 1
    # ---- estante de itens raros nos quatro interiores que se compram
    for c, (w, d, gx, sy, qx) in PL.P.items():
        a, b = w / 2, d / 2; o = unreal.Vector((c - 2) * PL.VAO * 100, 0, PL.ALTO * 100); sx = (-a + gx) / 2 - .5; x0 = -1.4 if c == 1 else sx + 1.95; at = lambda x, y, z: o + unreal.Vector(x * 100, y * 100, z * 100)
        q = AS.spawn_actor_from_class(unreal.StaticMeshActor, at(x0, -b, 1.25), R(180), False); q.set_actor_label('Estante de raros %d' % c); q.set_folder_path('Raros'); q.static_mesh_component.set_static_mesh(A(PM + 'estante_raros')); q.static_mesh_component.set_editor_property('ld_max_draw_distance', 15000.0)
        for k in range(10):
            q = AS.spawn_actor_from_class(CO, at(x0 + .68 - .34 * (k % 5), -b + .14, 1.25 + (.53 if k < 5 else .09)), R(180), False); q.set_actor_label('Raro %d classe %d' % (k, c)); q.set_folder_path('Raros')
            for i, v in dict(Tipo=44, Nome=K.RAROS[k], Raro=k, Ativo=False, SoRoubo=False).items(): q.set_editor_property(i, v)
            q.set_actor_scale3d(unreal.Vector(1.6, 1.6, 1.6)); i = next(i for i in q.get_components_by_class(unreal.StaticMeshComponent) if i.get_name() == 'Malha'); i.set_static_mesh(A(PM + 'raro_%d' % k)); i.set_collision_profile_name('NoCollision')
    log('interiores', n, 'salvo', unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'), round(time.time() - t0), 's')


try: faz()
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()