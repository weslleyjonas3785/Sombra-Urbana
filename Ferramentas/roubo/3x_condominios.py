# -*- coding: utf-8 -*-
"""ROUBO 3x (rodar.ps1 roubo/3x_condominios.py -Editor; pode repetir; depois de 3_becos.py, 3w_casas.py, 3w2_interiores.py, 3y_cameras.py e 3w_oficina.py): os condominios de condo35.py, o portao de todos e os carros dos moradores.
Cada condominio novo e uma copia do Vila Serena no lugar novo; cada casa e a copia de uma das 24 casas de roubar (interior pronto), sem a pagina de historia e sem o item raro. Pastas 'Condominios/...'. SO_VER=1 so mostra o que sairia do terreno."""
import json, math, os, random, re, sys, time, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path[:0] = [MAPA, A0]
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PM = '/Game/Roubo/Modelos/SM_'; PASTA = 'Condominios'; VER = os.environ.get('SO_VER') == '1'
CARROS = [('jipe_g', 'preto'), ('mazda3', 'grafite'), ('sedan2010', 'preto'), ('jipe_g', 'grafite')]; VAGAS = (0, 2, 5, 6)      # numero das casas que tem carro na frente da garagem


def faz():
    import malha, condo35 as K; import importlib; importlib.reload(K)
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); ML = unreal.MathLibrary; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; t0 = time.time(); random.seed(35)
    L = json.load(open(MAPA + '/layout.json', encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda g: unreal.Rotator(0, 0, g); A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa')
    mat = lambda n: A('/Game/Mapa/Materiais/' + {'gramado': 'M_Gramado'}.get(n, 'MI_' + n)); malha_ = lambda a: next(i for i in a.get_components_by_class(unreal.StaticMeshComponent) if i.get_name() == 'Malha')
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()).startswith(PASTA)] if not VER else [])
    T = {}; [T.setdefault(str(a.get_folder_path()), []).append(a) for a in AS.get_all_level_actors()]; tudo = [a for l in T.values() for a in l]
    def raio(x, y, ig=()):
        h = unreal.SystemLibrary.line_trace_single(W, V(x, y, 60), V(x, y, -5), CH, True, list(ig), unreal.DrawDebugTrace.NONE, True); return (h.to_tuple()[4].z / 100, h.to_tuple()[9].get_actor_label() if h.to_tuple()[9] else '?') if h else None
    # ---- o que esta no terreno sai
    xy_ = lambda v: (v.x / 100 + OX, v.y / 100 + OY); n = {}
    for a in list(tudo):
        fo, la = str(a.get_folder_path()), a.get_actor_label(); hs = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        for h in hs:
            if not h.static_mesh: continue
            b = h.static_mesh.get_bounding_box(); ta = max(b.max.x - b.min.x, b.max.y - b.min.y); ids = []
            for i in range(h.get_instance_count()):
                q = h.get_instance_transform(i, True); q = q[-1] if isinstance(q, tuple) else q; x, y = xy_(q.translation)
                if K.dentro(x, y, 1.5): ids.append(i)
            if ids: n['pecas %s/%s %s %.0f m' % (fo, la, h.static_mesh.get_name(), ta / 100)] = len(ids); VER or h.remove_instances(ids)
        if hs: continue
        o, e = a.get_actor_bounds(False); p = a.get_actor_location(); x, y = xy_(p); cant = [xy_(unreal.Vector(o.x + i * e.x * .8, o.y + j * e.y * .8, 0)) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        if max(e.x, e.y) < 2500 and (K.dentro(x, y, .5) or (isinstance(a, unreal.StaticMeshActor) and any(K.dentro(*q, .5) for q in cant))): n['ator %s/%s (%.0f, %.0f)' % (fo, la, x, y)] = 1; tudo.remove(a); VER or AS.destroy_actor(a)
    for k, v in sorted(n.items()): log('sai', v, k)
    for c in K.SITIOS: zs = [raio(*K.xy(c, a, b)) for a in range(0, 75, 6) for b in range(-22, 23, 6)]; log(c['nome'], 'chao', min(q[0] for q in zs), max(q[0] for q in zs), {q[1] for q in zs})
    if VER: return
    g_ = A('/Game/Mapa/Materiais/M_Gramado'); g_.set_editor_property('used_with_nanite', True); unreal.MaterialEditingLibrary.recompile_material(g_); E.save_loaded_asset(g_, False)
    # ---- modelos
    fonte = open(A0 + '/3_becos.py', encoding='utf-8').read(); d = dict(malha=malha); exec(fonte[fonte.index('CW, CD = 74.0'):fonte.index('# delegacia e servico de reboque: x de')].split('def patio')[0], d); malha.salvar(d['condominio'](), PM + 'condominio', mat, nanite=False)
    M = malha.Malha(); M.caixa(0, 0, .06, .1, 8.5, .14, 'escuro', fundo=True); M.caixa(0, 0, 2.3, .1, 8.5, .12, 'escuro', fundo=True); M.caixa(0, 0, .2, .05, 8.5, 1.15, 'chapa', fundo=True); M.caixa(0, 0, 1.35, .1, 8.5, .08, 'escuro', fundo=True)
    for k in range(33): M.caixa(0, -4.16 + .26 * k, 1.43, .04, .04, .87, 'escuro')
    for q in (-4.2, -2.1, 0, 2.1, 4.2): M.caixa(0, q, .2, .1, .1, 2.1, 'escuro')
    malha.salvar(M, PM + 'portao_condominio', mat, nanite=False); log('modelos', round(time.time() - t0))
    velho = next(a for a in T['Becos/Condominio'] if a.get_actor_label() == 'Condominio Vila Serena'); XV = velho.get_actor_transform(); moldes = [a for a in T['Becos/Condominio'] if a and a.get_actor_label() not in ('Rampa do condominio',) and not a.get_actor_label().startswith('Portao')]
    fontes = [q for q in json.load(open(A0 + '/casas.json', encoding='utf-8')) if q['casa'] < 0]; rotas = list({a.get_editor_property(k) for a in tudo if a.get_class().get_name() == 'BP_Pedestre_C' for k in ('RotaFuga',)} - {None}); splines = [(r, r.get_component_by_class(unreal.SplineComponent)) for r in rotas]
    def leva(lista, de, para, pasta, nome):
        """copia os atores do lugar 'de' para 'para' (transformacoes), com os pontos guardados neles"""
        b = list(AS.duplicate_actors(lista, W, unreal.Vector(0, 0, 0))); assert len(b) == len(lista), (nome, len(b), len(lista)); par = {}
        for o, q in zip(lista, b): assert o.get_class() == q.get_class() and (o.get_actor_location() - q.get_actor_location()).length() < 1, (o.get_actor_label(), q.get_actor_label()); par[o] = q
        pt = lambda v: ML.transform_location(para, ML.inverse_transform_location(de, v))
        for o, q in zip(lista, b):
            t = o.get_actor_transform(); cl = o.get_class().get_name()
            if cl == 'BP_Coisa_C':
                for k in ('Centro', 'Vg1', 'Vg2'):
                    v = o.get_editor_property(k)
                    if v.length() > 1: q.set_editor_property(k, pt(v))
                for k in ('Par', 'Alarme'):
                    v = o.get_editor_property(k)
                    if v: q.set_editor_property(k, par.get(v))
                if o.get_editor_property('Tipo') != 40: q.set_editor_property('Hist', -1)
                q.set_editor_property('Raro', -1)
                if o.get_editor_property('Valor') > 0: q.set_editor_property('Valor', int(o.get_editor_property('Valor') * random.uniform(.85, 1.2)))
            if cl == 'BP_Pedestre_C':
                for k in ('Saida1', 'Saida2'): q.set_editor_property(k, pt(o.get_editor_property(k)))
                s2 = q.get_editor_property('Saida2'); q.set_editor_property('RotaFuga', min(splines, key=lambda g: (g[1].find_location_closest_to_world_location(s2, unreal.SplineCoordinateSpace.WORLD) - s2).length())[0])
            q.set_actor_transform(ML.compose_transforms(ML.make_relative_transform(t, de), para), False, True); q.set_actor_label(o.get_actor_label().replace(nome[0], nome[1])); q.set_folder_path(pasta)
        return b
    portarias = [(velho.get_actor_location(), velho.get_actor_rotation().yaw, 'Vila Serena', XV)]; frota = {}; conta = dict(casas=0, atores=0, gente=0); casas_de = {}
    casas_de['Vila Serena'] = [next(a for a in T['Becos/Casa Condominio casa %d' % (k + 1)] if a.get_actor_label() == 'Casa Condominio casa %d' % (k + 1)).get_actor_transform() for k in range(8)]; fila = fontes[:]; random.shuffle(fila)
    for c in K.SITIOS:
        g = math.degrees(c['ang']); pasta = '%s/%s' % (PASTA, c['nome']); zc = max(raio(*K.xy(c, a, b))[0] for a in range(0, 75, 3) for b in range(-22, 23, 4)) + .05; X = unreal.Transform(V(c['x'], c['y'], zc), R(g), unreal.Vector(1, 1, 1)); casas_de[c['nome']] = []
        for q in leva(moldes, XV, X, pasta, ('Vila Serena', c['nome'])):
            if isinstance(q, unreal.TextRenderActor): q.text_render.set_text('CONDOMÍNIO ' + c['nome'].upper())
        rz = [raio(*K.xy(c, x, 0), [a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == pasta])[0] - zc for x in (-1.2, -2.6, -3.6, -4.6, -5.4)]; rz = [max(v, rz[4] * x / 5.4 - .04) for v, x in zip(rz, (1.2, 2.6, 3.6, 4.6, 5.4))]; RA = malha.Malha(); ps = [(0.0, .0)] + [(x, v + .04) for x, v in zip((-1.2, -2.6, -3.6, -4.6), rz)] + [(-5.4, rz[4] - .02)]; log(c['nome'], 'altura', round(zc, 2), 'rampa', [round(v, 2) for v in rz])
        for (x1, z1), (x2, z2) in zip(ps, ps[1:]): RA.face([(x1, -4.0, z1), (x1, 4.0, z1), (x2, 4.0, z2), (x2, -4.0, z2)], 'asfalto', (0, 0, 1))
        m = 'condominio_rampa_' + c['nome'].lower().replace(' ', '_'); malha.salvar(RA, PM + m, mat, nanite=False); a = AS.spawn_actor_from_class(unreal.StaticMeshActor, X.translation, R(g), False); a.set_actor_label('Rampa do condominio'); a.set_folder_path(pasta); a.static_mesh_component.set_static_mesh(A(PM + m))
        for k, (x, y, an) in enumerate(K.casas(c)):
            f = fila.pop(); nv = '%s casa %d' % (c['nome'], k + 1); po = [a for a in T['Becos/Casa ' + f['nome']] if not (a.get_class().get_name() == 'BP_Coisa_C' and a.get_editor_property('Tipo') == 40)]; h = next(a for a in po if a.get_actor_label() == 'Casa ' + f['nome']); ge = T.get('Cidade/Pessoas nos locais/' + f['nome'], [])
            H = unreal.Transform(V(x, y, zc + .02), R(math.degrees(an)), h.get_actor_scale3d()); leva(po + ge, h.get_actor_transform(), H, pasta + '/' + nv, (f['nome'], nv)); casas_de[c['nome']].append(H); conta['casas'] += 1; conta['atores'] += len(po); conta['gente'] += len(ge)
        portarias.append((X.translation, g, c['nome'], X)); log(c['nome'], 'pronto', round(time.time() - t0))
    # ---- portao e carros dos moradores nos quatro
    for p, g, nome, X in portarias:
        at = lambda x, y, z: ML.transform_location(X, unreal.Vector(x * 100, y * 100, z * 100)); a = AS.spawn_actor_from_class(CO, at(.64, 0, .03), R(g), False); a.set_actor_label('Portao ' + nome); a.set_folder_path(PASTA + '/Portoes')
        for k, v in dict(Tipo=48, Nome='Portão do condomínio', Centro=at(.64, 0, 1.2), SoRoubo=False, Ativo=False, Alcance=0.0, Abre=-862.0).items(): a.set_editor_property(k, v)
        q = malha_(a); q.set_static_mesh(A(PM + 'portao_condominio')); q.set_editor_property('can_ever_affect_navigation', False)
        for i, k in enumerate(VAGAS):
            H = casas_de[nome][k]; z0 = X.translation.z; v = ML.transform_location(unreal.Transform(H.translation, H.rotation.rotator(), unreal.Vector(1, 1, 1)), unreal.Vector(495 if k < 4 else 470, -785, 0)); v.z = z0 + 4.5
            frota.setdefault(CARROS[(i + len(nome)) % 4], []).append(unreal.Transform(v, R(H.rotation.rotator().yaw - 90), unreal.Vector(1, 1, 1)))      # de frente para a rua
    MED = json.load(open(os.path.join(os.path.dirname(A0), 'modelos', 'pronto', 'medidas.json'), encoding='utf-8')); PINTURA = eval(re.search(r'^PINTURA = (dict\(.*?\))', open(os.path.join(os.path.dirname(A0), 'cidade', '3_povoar.py'), encoding='utf-8').read(), re.M).group(1)); MO = '/Game/Modelos/'
    rodas = lambda c: [unreal.Transform(unreal.Vector(100 * q[0], 100 * q[2], 100 * q[1]), R(0 if k[1] == 'D' else 180), unreal.Vector(1, 1, 1)) for k in ('TD', 'FD', 'TE', 'FE') for q in [MED[c]['rodas'][k]]]
    def parados(nome, m, rels, base, colide, mats, tags):      # igual a cidade/9_luxo.py
        a = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), R(0), False); a.set_actor_label('Morador_' + nome); a.set_folder_path(PASTA + '/Carros'); a.tags = list(tags)
        p = unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(a)[0]); p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent); SO.add_new_subobject(p); h = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        h.set_static_mesh(A(m)); h.set_cull_distances(16000, 21000); [h.set_material(i, q) for i, q in mats]; h.set_collision_profile_name('BlockAll' if colide else 'NoCollision'); h.set_editor_property('can_ever_affect_navigation', False); h.add_instances([q.multiply(t) for t in base for q in rels], False, True)
    for (c, k), base in frota.items():
        sm = A(MO + '%s/SM_%s' % (c, c)); ns = [re.sub(r'[^A-Za-z0-9\-]', '_', str(q.material_slot_name)) for q in sm.static_materials]; mt = A(MO + 'Base/Tintas/MI_%s_%s_%s' % (c, PINTURA[c][0], k)); parados('%s_%s' % (c, k), MO + '%s/SM_%s' % (c, c), [unreal.Transform()], base, True, [(ns.index(q), mt) for q in PINTURA[c]], ('Parado', c, 'Morador'))
    for c in {c for c, _ in frota}: parados(c + '_rodas', MO + '%s_roda/SM_%s_roda' % (c, c), rodas(c), [t for (q, _), b in frota.items() if q == c for t in b], False, [], (c + '_rodas',))
    # ---- mapa da tela M e pessoas que entravam nas casas que sairam
    for a in AS.get_all_level_actors():
        cl = a.get_class().get_name()
        if cl == 'BP_Mundo_C':
            g_ = lambda k: list(a.get_editor_property(k)); no, po, ti, va, vo = (g_(k) for k in ('Lugar', 'LugarPos', 'LugarTipo', 'LugarVal', 'LugarVolta')); nv = ['Condomínio ' + c['nome'] for c in K.SITIOS]; fica = [i for i in range(len(no)) if str(no[i]) not in nv]; assert fica == list(range(len(fica)))
            for k, v in dict(Lugar=[no[i] for i in fica] + nv, LugarPos=[po[i] for i in fica] + [V(*K.xy(c, 37, 0), 5) for c in K.SITIOS], LugarTipo=[ti[i] for i in fica] + [4] * 3, LugarVal=[0] * (len(fica) + 3), LugarVolta=[0.0] * (len(fica) + 3)).items(): a.set_editor_property(k, v)
            log('lugares no mapa', len(fica) + 3)
        if cl == 'BP_Cidade_C':
            P, C, T_ = (list(a.get_editor_property(k)) for k in ('CsP', 'CsC', 'CsT')); f = [i for i in range(len(P)) if not K.dentro(*xy_(P[i]), 2) and not K.dentro(*xy_(C[i]), 2)]; log('portas da rotina', len(P), 'ficam', len(f)); [a.set_editor_property(k, [q[i] for i in f]) for k, q in (('CsP', P), ('CsC', C), ('CsT', T_))]
    log('condominios ok', conta, 'carros', sum(map(len, frota.values())), 'salvo', unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'), round(time.time() - t0), 's')


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); t0 = time.time()


def chao_pronto():      # enquanto o terreno nao responde, o raio acerta a camada de seguranca que fica por baixo ('Camada ..')
    import condo35 as K; W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); L = json.load(open(MAPA + '/layout.json', encoding='utf-8')); ox, oy = L['tam'][0] / 2, L['tam'][1] / 2
    for c in K.SITIOS:
        for a, b in ((-3, 0), (70, -20), (70, 20), (37, 0)):
            x, y = K.xy(c, a, b); h = unreal.SystemLibrary.line_trace_single(W, unreal.Vector((x - ox) * 100, (y - oy) * 100, 6000), unreal.Vector((x - ox) * 100, (y - oy) * 100, -500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
            if not h or not h.to_tuple()[9] or h.to_tuple()[9].get_actor_label().startswith('Camada'): return False
    return True


def depois(dt):
    if time.time() - t0 < 5: return          # as colisoes do mapa so respondem alguns segundos depois de abrir
    if time.time() - t0 < 90 and not chao_pronto(): return
    unreal.unregister_slate_post_tick_callback(h_)
    try: faz()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(depois)