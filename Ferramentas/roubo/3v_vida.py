# -*- coding: utf-8 -*-
"""ROUBO 3v (rodar.ps1 roubo/3v_vida.py -Editor; pode repetir): poe a cidade viva no mapa e preenche BP_Cidade (roubo/cidade.bp) com vida33.json.
Pasta 'CidadeViva': palco do show na praca, faixas SOB NOVA DIRECAO, carga e vigias do porto, informantes, lugares de pesca. Rode vida33.py antes se o layout mudou."""
import json, math, os, random, sys, time, unreal
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='vida'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc()); unreal.log('MAPA ERRO ' + traceback.format_exc().replace('\n', ' | '))
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A0 + '/../mapa'); import escala
L = json.load(open(A0 + '/../mapa/layout.json', encoding='utf-8')); S = json.load(open(A0 + '/vida33.json', encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; random.seed(33)
E = unreal.EditorAssetLibrary; A = E.load_asset; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
ML, MP = unreal.MaterialEditingLibrary, unreal.MaterialProperty; SL, CH, ND = unreal.SystemLibrary, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, unreal.DrawDebugTrace.NONE; V = unreal.Vector; R = lambda y: unreal.Rotator(0, 0, y); WS = unreal.SplineCoordinateSpace.WORLD; PASTA = 'CidadeViva'
P = lambda x, y, z: V((x - OX) * 100, (y - OY) * 100, z * 100)
AS.destroy_actors([a for a in AS.get_all_level_actors() if a and str(a.get_folder_path()) == PASTA]); todos = [a for a in AS.get_all_level_actors() if a]


def material(n, faz):
    c = '/Game/Roubo/Modelos/' + n
    m = A(c) if E.does_asset_exist(c) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, '/Game/Roubo/Modelos', unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m); faz(m); ML.recompile_material(m); E.save_asset(c)
    return A(c)


def _anel(m):
    for k, v in dict(blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True).items(): m.set_editor_property(k, v)
    c = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0); c.set_editor_property('constant', unreal.LinearColor(.9, .55, .03, 1)); ML.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR)
    o = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 200); o.set_editor_property('r', .3); ML.connect_material_property(o, '', MP.MP_OPACITY)


def _faixa(m):
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = A0 + '/faixa33.png', '/Game/Roubo/Fx', 'T_Faixa33'; t.automated = t.replace_existing = True; t.save = True; unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    x = ML.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, 0); x.set_editor_property('texture', A('/Game/Roubo/Fx/T_Faixa33')); ML.connect_material_property(x, 'RGB', MP.MP_BASE_COLOR)
    r = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 300); r.set_editor_property('r', .8); ML.connect_material_property(r, '', MP.MP_ROUGHNESS)


ANEL, FAIXA = material('M_anel33', _anel), material('M_faixa33', _faixa); CUBO, CIL = A('/Engine/BasicShapes/Cube'), A('/Engine/BasicShapes/Cylinder'); MI = lambda n: A('/Game/Mapa/Materiais/MI_' + n)


def chao(x, y, z, cima=400, baixo=400):
    h = SL.line_trace_single(W, V(x, y, z + cima), V(x, y, z - baixo), CH, True, [], ND, True); return h.to_tuple()[4].z if h else None


def poe(cls, p, g, nome, tags=()): a = AS.spawn_actor_from_class(cls, p, R(g), False); a.set_actor_label(nome); a.set_folder_path(PASTA); a.tags = list(tags); return a


def malha(m, p, g, nome, esc=(1, 1, 1), mat=None, colide=True, longe=12000.0):
    a = poe(unreal.StaticMeshActor, p, g, nome); c = a.static_mesh_component; c.set_static_mesh(m); a.set_actor_scale3d(V(*esc)); mat and c.set_material(0, mat); c.set_editor_property('ld_max_draw_distance', longe)
    if not colide: c.set_collision_profile_name('NoCollision')
    return a


def livre(p, r=45, fora=()): return not SL.box_trace_single(W, p + V(0, 0, 95), p + V(0, 0, 100), V(r, r, 70), R(0), CH, False, list(fora), ND, True)


CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa')


def coisa(p, g, nome, m=None, **k):
    a = poe(CO, p, g, nome, ['CidadeViva']); c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha')
    for q, w in k.items(): a.set_editor_property(q, w)
    c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha')
    if m: c.set_static_mesh(m)
    return a


def gente(molde, p, g, nome):      # copia uma pessoa pronta (corpo, voz e animacoes) e a leva para outro lugar
    a = AS.duplicate_actor(molde, W, V(0, 0, 0)); a.set_actor_location_and_rotation(p, R(g), False, False); a.set_actor_label(nome); a.set_folder_path(PASTA); a.tags = ['CidadeViva']
    r = min(ped, key=lambda s: (s.find_location_closest_to_world_location(p, WS) - p).length())
    for k, v in dict(Fixo=True, Recinto=-1, Fecha=False, ChegaH=0.0, Abridor=False, ChaveSala=False, Caminho=[], Saida1=p, Saida2=r.find_location_closest_to_world_location(p, WS), RotaFuga=r.get_owner(), Fora=True).items(): a.set_editor_property(k, v)
    return a


curva = lambda a: a.get_component_by_class(unreal.SplineComponent)
ped = [curva(a) for a in todos if a.actor_has_tag('RotaPedestre')]; car = {a.get_actor_label(): a for a in todos if a.actor_has_tag('RotaCarro')}
pessoas = [a for a in todos if a.get_class().get_name().startswith('BP_Pedestre')]; corpo = lambda a: next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Corpo').get_skeletal_mesh_asset().get_name()
VIG = next(a for a in pessoas if a.get_editor_property('Banco') == 3); INF = next(a for a in pessoas if a.get_editor_property('Fixo') and a.get_editor_property('Banco') == 0 and corpo(a).startswith('SKM_Male_Adult'))
dist = lambda s, p: s.get_distance_along_spline_at_spline_input_key(s.find_input_key_closest_to_world_location(p))
K = {}
# ---- lojas, casas e vagas
K['LjP'] = [P(*q) for l in S['lojas'] for q in l['pts']]; K['LjO'] = [P(*l['olha']) for l in S['lojas']]; K['LjL'] = [l['local'] for l in S['lojas']]; K['LjN'] = [l['nome'] for l in S['lojas']]; K['LjC'] = [l['tema'] in ('burger', 'lanche', 'pizza', 'restaurante', 'mar') for l in S['lojas']]
PT, mal = [], [0, 0]
sys.path.insert(0, A0); import condo35
for q in [q for q in S['portas'] if not condo35.dentro(*q['c'][:2], 2)]:       # so portas aonde se chega andando; encurta ate onde da para encostar
    a_, b_ = P(*q['c']), P(*q['p']); za = chao(a_.x, a_.y, a_.z, 150, 150)
    if za is None or not livre(V(a_.x, a_.y, za), 30): mal[0] += 1; continue
    a_.z = za; zb = chao(b_.x, b_.y, za, 60, 120); b_.z = za if zb is None or abs(zb - za) > 50 else zb; h = SL.sphere_trace_single(W, a_ + V(0, 0, 95), V(b_.x, b_.y, za + 95), 32, CH, False, [], ND, True)
    if h:
        w = h.to_tuple()[4]; falta = math.hypot(w.x - b_.x, w.y - b_.y)
        if falta > 120: mal[1] += 1; continue
        b_ = V(w.x, w.y, b_.z)
    PT.append((b_, a_, q['t']))
log('portas boas', len(PT), 'sem espaco na frente', mal[0], 'tapadas', mal[1], 'trabalho', sum(p[2] for p in PT)); K['CsP'] = [p[0] for p in PT]; K['CsC'] = [p[1] for p in PT]; K['CsT'] = [p[2] for p in PT]; K['BrT'] = [b[1] for b in S['bairros']]
vg = [(v, car['RotaCarro_%03d' % v['rota']], P(*v['p'])) for v in S['vagas'] if 'RotaCarro_%03d' % v['rota'] in car]
K['VgL'] = [v['loja'] for v, a, p in vg]; K['VgR'] = [a for v, a, p in vg]; K['VgD'] = [dist(curva(a), p) for v, a, p in vg]; K['VgP'] = [p for v, a, p in vg]; log('vagas', len(vg), 'erro da rota (cm)', max(round((curva(a).get_location_at_distance_along_spline(d, WS) - p).length_squared() ** .5) for (v, a, p), d in zip(vg, K['VgD'])))
# ---- faixa na frente de cada loja (some enquanto o dono e o de sempre)
fx = []
for l in S['lojas']:
    o = L['locais'][l['local']]; g = math.degrees(o['ang']); x, y = escala.ida(o, 0, -5.32); c, s = math.cos(o['ang']), math.sin(o['ang'])
    # pendurada na beira do toldo: a parte da fachada que mais avanca entre 2,8 e 4 m de altura
    fr, bt = V(s * 100, -c * 100, 0), []; b0 = P(o['x'], o['y'], o['z'])
    for zz in range(280, 400, 6):
        h = SL.line_trace_single(W, b0 + fr * 13 + V(0, 0, zz), b0 + V(0, 0, zz), CH, True, [], ND, True)
        if h: w = h.to_tuple()[4] - b0; bt.append((round((w.x * s - w.y * c) / 6), zz))
    fd, zt = max(bt) if bt else (90, 330); a = malha(CUBO, b0 + fr * ((fd * 6 + 9) / 100) + V(0, 0, max(zt - 12, 292)), g, 'Faixa ' + l['nome'], (3.4, .04, .62), FAIXA, False); a.set_editor_property('hidden', True); a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE); fx.append(a)
K['Faixa'] = fx
# ---- racha: comeca no trecho mais reto
rr = [r for r in S['racha'] if 'RotaCarro_%03d' % r['rota'] in car][:4]; ini = []
for r in rr:
    s = curva(car['RotaCarro_%03d' % r['rota']]); c = s.get_spline_length(); D = lambda d: s.get_direction_at_distance_along_spline(d % c, WS)
    ini.append(max((min(D(d).dot(D(d + k)) for k in range(-600, 4200, 400)), -d) for d in range(0, int(c), 500))); log('racha', r['rota'], 'volta', round(c / 100), 'm; reta', round(ini[-1][0], 3), 'em', -ini[-1][1])
K['RcR'] = [car['RotaCarro_%03d' % r['rota']] for r in rr]; K['RcI'] = [float(-i[1]) for i in ini]
# ---- show: palco na beira da praca, virado para o meio
px, py, pr = json.load(open(A0 + '/../cidade/verde.json', encoding='utf-8'))['praca']; m0 = P(px, py, 0); melhor = None; POSTES = [P(k[0], k[1], 0) for k in [*json.load(open(A0 + '/../cidade/verde.json', encoding='utf-8'))['postes'], *L['postes'], *L['arvores'], *json.load(open(A0 + '/../cidade/verde.json', encoding='utf-8'))['arvores']]]
for g in range(0, 360, 15):
    for rd in (9, 11, 13):
        a = math.radians(g); q = V(m0.x + math.cos(a) * rd * 100, m0.y + math.sin(a) * rd * 100, 500)
        if any(math.hypot(q.x - e.x, q.y - e.y) < 420 for e in POSTES): continue
        z = chao(q.x, q.y, 500, 1500, 1500)
        if z is None: continue
        q.z = z; t = [chao(q.x + i, q.y + j, z) for i in (-180, 180) for j in (-180, 180)]
        if None in t or max(t) - min(t) > 25 or SL.box_trace_single(W, q + V(0, 0, 130), q + V(0, 0, 135), V(230, 230, 90), R(g), CH, False, [], ND, True): continue
        pub = []
        for k in range(3, 9):
            for j in range(-4, 5):
                w = V(q.x - math.cos(a) * k * 115 - math.sin(a) * j * 125 + random.uniform(-25, 25), q.y - math.sin(a) * k * 115 + math.cos(a) * j * 125 + random.uniform(-25, 25), z); h = chao(w.x, w.y, z, 150, 150)
                if h is not None and abs(h - z) < 45 and livre(V(w.x, w.y, h)): pub.append(V(w.x, w.y, h))
        nota = len(pub) - 6 * sum(-250 < (q.x - e.x) * math.cos(a) + (q.y - e.y) * math.sin(a) < 1150 and abs((q.y - e.y) * math.cos(a) - (q.x - e.x) * math.sin(a)) < 650 for e in POSTES)      # arvore ou poste na frente atrapalha
        if melhor is None or nota > melhor[3]: melhor = (q, g, pub, nota)
q, g, pub, nota = melhor; log('palco nota', nota, q, 'giro', g, 'lugares do publico', len(pub)); a = math.radians(g)
malha(CUBO, q + V(0, 0, 18), g, 'Palco', (3.6, 4.6, .4), MI('madeira'))
for s in (-1, 1):
    c = q + V(-math.sin(a) * 190 * s + math.cos(a) * 100, math.cos(a) * 190 * s + math.sin(a) * 100, 0); malha(CUBO, c + V(0, 0, 100), g, 'Caixa de som', (.6, .65, 1.25), MI('escuro'))
    for z, r in ((75, .42), (125, .42)): malha(CIL, c + V(-math.cos(a) * 31, -math.sin(a) * 31, z), g, 'Alto-falante', (r, r, .04), MI('chapa'), False, 5000.0).set_actor_rotation(unreal.Rotator(0, 90, g), False)
pub = sorted(pub, key=lambda w: (w - q).length() + random.uniform(0, 250))[:17]; K['ShP'] = [q + V(0, 0, 38), *pub]; K['ShC'] = q + V(-math.cos(a) * 300, -math.sin(a) * 300, 38)
# ---- carga no porto: 4 caixas e 2 vigias entre os conteineres
cx = []; CAIXA = A('/Game/Modelos/caixa/SM_caixa'); PORTO = [p for p in L['predios'] if p['tipo'] == 'conteineres' and p['x'] > 1450]; b = CAIXA.get_bounding_box(); log('caixa', b.min, b.max)
for alvo in PORTO:
    vz = [p for p in PORTO if math.hypot(p['x'] - alvo['x'], p['y'] - alvo['y']) < 60]; lug = []
    for p in vz:
        for lx, ly in ((9.2, 0), (-9.2, 0), (0, 6.6), (0, -6.6), (5, 6.6), (-5, -6.6)):
            c, s = math.cos(p['ang']), math.sin(p['ang']); w = P(p['x'] + lx * c - ly * s, p['y'] + lx * s + ly * c, p['z']); z = chao(w.x, w.y, w.z, 200, 200)
            if z is not None and abs(z - w.z) < 60 and livre(V(w.x, w.y, z), 60) and all((V(w.x, w.y, z) - o).length() > 500 for o in lug): lug.append(V(w.x, w.y, z))
    if len(lug) > len(cx): cx = lug
random.shuffle(cx); assert len(cx) >= 6, len(cx); meio = V(sum(p.x for p in cx[:4]) / 4, sum(p.y for p in cx[:4]) / 4, cx[0].z)
for i, p in enumerate(cx[:4]): coisa(p + V(0, 0, -b.min.z), random.uniform(0, 90), 'Carga %d' % (i + 1), CAIXA, Tipo=0, Nome='Carga importada', Valor=2400, Centro=p + V(0, 0, 45), SoRoubo=True).set_actor_scale3d(V(1.7, 1.7, 1.7))
for i, p in enumerate(cx[4:6]): gente(VIG, p, math.degrees(math.atan2(meio.y - p.y, meio.x - p.x)), 'Vigia do porto %d' % (i + 1)).set_editor_property('Coruja', True)
log('carga em', round(meio.x / 100 + OX), round(meio.y / 100 + OY), 'lugares', len(cx))
# ---- informante: tres pontos na beira da calcada, um por dia
inf = []; bp = {b['nome']: b for b in L['bairros']}; cand = []
for s in ped:
    for d in range(0, int(s.get_spline_length()), 700): cand.append((s, d))
random.shuffle(cand); alvos = [(1100, 420), (692, 470), (1650, 230)]
alvos = [next((l['x'], l['y']) for l in L['locais'] if l.get('bairro') == n) for n in ('Centro Histórico', 'Distrito Comercial', 'Zona Industrial') if any(l.get('bairro') == n for l in L['locais'])] or alvos
for ax, ay in alvos:
    m = P(ax, ay, 0); perto = sorted(cand, key=lambda t: (lambda q: math.hypot(q.x - m.x, q.y - m.y))(t[0].get_location_at_distance_along_spline(t[1], WS)))[:700]
    for s, d in perto:
        p, r = s.get_location_at_distance_along_spline(d, WS), s.get_right_vector_at_distance_along_spline(d, WS); ok = None
        for k in (170, -170, 140, -140, 210, -210, 250, -250):
            q = V(p.x + r.x * k, p.y + r.y * k, p.z); z = chao(q.x, q.y, p.z, 100, 100); t = V(q.x + r.x * (140 if k > 0 else -140), q.y + r.y * (140 if k > 0 else -140), p.z)
            # encostado numa parede: do outro lado do ponto tem de haver algo
            if z is not None and abs(z - p.z) < 14 and livre(V(q.x, q.y, z), 32) and SL.line_trace_single(W, V(q.x, q.y, z + 120), V(t.x, t.y, z + 120), CH, True, [], ND, True): ok = (V(q.x, q.y, z), math.degrees(math.atan2(-r.y * k, -r.x * k))); break
        if ok and all((ok[0] - o).length() > 3000 for o in inf):
            i = len(inf); inf.append(ok[0]); gente(INF, ok[0], ok[1], 'Informante %d' % (i + 1)); coisa(ok[0], ok[1], 'Informante lugar %d' % (i + 1), None, Tipo=46, Nome='Comprar uma dica do informante (R$ 400)', Centro=ok[0] + V(0, 0, 110), SoRoubo=False, Alcance=260.0); break
log('informantes', [(round(p.x / 100 + OX), round(p.y / 100 + OY)) for p in inf])
# ---- pesca: na ponta de cada pier
n = 0
for i, q in enumerate(L['pieres']):
    (ax, ay), (bx, by) = q['a'], q['b']; u = math.hypot(bx - ax, by - ay); dx, dy = (bx - ax) / u, (by - ay) / u; ok = None
    for r in (1.0, 1.6, 2.4, 3.4, 5):
        for lado in (0, .25, -.25):
            w = P(bx - dx * r - dy * q['larg'] * lado, by - dy * r + dx * q['larg'] * lado, 5); z = chao(w.x, w.y, 300, 500, 400)
            if z is None or not livre(V(w.x, w.y, z), 40): continue
            f = chao(w.x + dx * 100 * (r + 2), w.y + dy * 100 * (r + 2), 300, 500, 300)
            if f is None or f < z - 60: ok = V(w.x, w.y, z); break
        if ok: break
    if not ok: log('pier sem lugar', i); continue
    g = math.degrees(math.atan2(dy, dx)); n += 1; lat = V(-dy * 55, dx * 55, 0)
    coisa(ok, g, 'Pesca %d' % n, None, Tipo=47, Nome='Pescar', Centro=ok + V(dx * 30, dy * 30, 60), SoRoubo=False, Alcance=260.0).tags = []
    malha(CIL, ok + lat + V(0, 0, 17), g, 'Balde', (.32, .32, .34), MI('chapa'), False, 6000.0); malha(CIL, ok + lat * 1.7 + V(dx * 60, dy * 60, 120), g, 'Vara de pescar', (.03, .03, 2.7), MI('madeira'), False, 6000.0).set_actor_rotation(unreal.Rotator(0, -35, g), False)
log('lugares de pesca', n)
# ---- o comando
K['AtP'] = [q, meio, P(0, 0, 0), inf[0]]
c = poe(E.load_blueprint_class('/Game/Roubo/BP_Cidade'), q, g, 'Cidade viva')
for k, v in K.items(): c.set_editor_property(k, v)
nome = lambda n: next(o for o in c.get_components_by_class(unreal.SceneComponent) if o.get_name() == n)
for n_, x, y in (('Lu1', 40, -170), ('Lu2', 40, 170), ('Lu3', -160, 0)): nome(n_).set_relative_location(V(x, y, 330), False, False)
nome('Anel').set_material(0, ANEL); s = nome('SomShow'); s.set_editor_property('sound', A('/Game/Roubo/Sons/musica_adrenalina_loop')); s.set_editor_property('pitch_multiplier', .86); s.set_editor_property('volume_multiplier', 1.5)
s.set_editor_property('allow_spatialization', True); s.set_editor_property('override_attenuation', True); t = s.get_editor_property('attenuation_overrides'); t.set_editor_property('attenuation_shape_extents', V(700, 0, 0)); t.set_editor_property('falloff_distance', 7500.0); s.set_editor_property('attenuation_overrides', t)
log('cidade viva', {k: len(v) for k, v in K.items() if hasattr(v, '__len__')}); unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'); log('vida pronta')
