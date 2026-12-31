# -*- coding: utf-8 -*-
"""CIDADE 3 (dentro da Unreal, Ferramentas/rodar.ps1 cidade/3_povoar.py -Editor): poe a vida no nivel /Game/Mapa/Ilhas.
Pode rodar quantas vezes quiser: apaga so o que esta na pasta 'Cidade' do Outliner e refaz.
O que mexer aqui: quantidades (N_*), elenco (HOMENS/MULHERES), quem fica em cada loja (secao LOCAIS), cores dos carros."""
import json, math, os, random, re, sys, time, collections
import unreal
AQUI = os.path.dirname(os.path.abspath(__file__))
MAPA = os.path.join(os.path.dirname(AQUI), 'mapa')
sys.path.insert(0, MAPA)
import malha
import escala

# 1a passada: so abre o nivel. O resto roda 4 s depois, quando a fisica (raios no chao) ja esta pronta.
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas')
    _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='povoar'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit

N_PEDESTRES, N_CARROS, N_POLICIA, N_PM_A_PE = 45, 27, 7, 6      # de noite so os policiais a pe ficam na rua (Coruja)
HOMENS = ['Male_Adult_01', 'Male_Adult_02', 'Male_Adult_18', 'Male_Adult_04', 'Male_Adult_10', 'Male_Adult_12', 'Male_Adult_14', 'Business_Male_01']
MULHERES = ['Female_Adult_01', 'Female_Adult_03', 'Female_Adult_05', 'Female_Adult_07', 'Business_Female_01']
PMS = ['Police_Male_01', 'Police_Male_03']      # guarda de bairro e policia normal; a forte (Police_Male_02) so vem de picape. Depois rode roubo/3o_delegacia.py
VIATURAS = ['pol_crown', 'pol_charger', 'pol_ranger', 'pol_crown', 'pol_ranger', 'pol_crown', 'pol_charger']      # ranger = picape, desce com 4
CIVIS = {'sedan2010': ['prata', 'preto', 'branco', 'azul'], 'mazda3': ['vermelho', 'grafite', 'branco'], 'sedan83': ['bege', 'verde', 'vinho'], 'sedan80s': ['azul', 'prata', 'branco'], 'japones86': ['vermelho', 'branco', 'preto'],
         'jipe_g': ['preto', 'grafite'], 'picape_jp': ['laranja', 'branco', 'azul'], 'picape78': ['verde', 'vermelho', 'bege'], 'ranger': [''], 'van': ['branco', 'grafite']}
BANCO = dict(jipe_g=(.05, .78), picape_jp=(.35, .62), picape78=(.2, .5), ranger=(.3, .82), van=(1.2, .95), pol_ranger=(.3, .82), pol_suv=(.1, .72))      # quadril do motorista: x, altura (m); padrao (.02, .47)
CORES = dict(branco=(.8, .8, .78), preto=(.015, .015, .018), prata=(.35, .37, .4), vermelho=(.45, .015, .015), azul=(.02, .08, .4), amarelo=(.75, .42, .02), verde=(.02, .2, .08))
PRECO = dict(sedan2010=4500, mazda3=7000, sedan83=1800, sedan80s=2200, japones86=3800, jipe_g=14000, picape_jp=4200, picape78=3000, ranger=6500, van=3500, luxo_laranja=60000, luxo_azul=48000, luxo_jdm=26000)      # quanto o desmanche paga pelo carro inteiro
DE24H = ('burger', 'pizza', 'bebida')            # abertas a noite toda; as outras fecham
COMIDA = ('pizza', 'lanche', 'burger', 'restaurante', 'mar')

random.seed(11)
E, ML = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(str(x) for x in a))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/PCGBiomeSample', '/Game'], True)
L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8'))
RT = json.load(open(os.path.join(AQUI, 'rotas.json')))
OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100)
R = lambda yaw: unreal.Rotator(0, 0, yaw)
_c = {}


def A(p):
    if p not in _c:
        _c[p] = unreal.load_asset(p); assert _c[p], p
    return _c[p]


# ------------------------------------------------ materiais do carro de policia e pinturas
def giro(nome, cor, fase):
    p = '/Game/Mapa/Materiais/' + nome
    if E.does_asset_exist(p): return E.load_asset(p)
    m = AT.create_asset(nome, '/Game/Mapa/Materiais', unreal.Material, unreal.MaterialFactoryNew())
    e = lambda c, y, **k: [x := ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + c), -700, y), [x.set_editor_property(a, b) for a, b in k.items()]][0]
    t, s, f, k = e('Time', 0), e('Add', 100, const_b=fase), e('Sine', 200, period=.55), e('Constant3Vector', 300, constant=unreal.LinearColor(*cor, 1))
    ML.connect_material_expressions(t, '', s, 'A'); ML.connect_material_expressions(s, '', f, '')
    cl, mu, m2 = e('Clamp', 400), e('Multiply', 500), e('Multiply', 600, const_b=40.0)
    ML.connect_material_expressions(f, '', cl, ''); ML.connect_material_expressions(cl, '', mu, 'A'); ML.connect_material_expressions(k, '', mu, 'B'); ML.connect_material_expressions(mu, '', m2, 'A')
    ML.connect_material_property(k, '', unreal.MaterialProperty.MP_BASE_COLOR); ML.connect_material_property(m2, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    ML.recompile_material(m); E.save_loaded_asset(m, False)
    return m


giros = dict(giro_vermelho=giro('M_GiroVermelho', (1, .02, .02), 0), giro_azul=giro('M_GiroAzul', (.02, .08, 1), .275))
if not E.does_asset_exist('/Game/Mapa/Modelos/SM_giroflex'):
    malha.salvar(malha.giroflex(), '/Game/Mapa/Modelos/SM_giroflex', lambda n: giros.get(n) or A('/Game/Mapa/Materiais/MI_' + n), nanite=False, colisao=False)
MO = '/Game/Modelos/'
MED = json.load(open(os.path.join(os.path.dirname(AQUI), 'modelos', 'pronto', 'medidas.json'), encoding='utf-8'))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'modelos'))
PINTURA = dict(sedan2010=['solar_body'], sedan83=['body'], sedan80s=['Bodycolor'], japones86=['Bodycolor'], mazda3=['Clearcoat'], jipe_g=['Material_001'], picape_jp=['body', 'doorshut'], picape78=['Bodycolour'], van=['Carrosserie'], luxo_laranja=['Material_217'], luxo_azul=['COLORR8'], luxo_jdm=['Gallo99_Bodymat'])      # igual a modelos/ue_3_materiais.py


def tinta(carro, cor):
    # devolve ([posicoes dos materiais da lataria], material da cor)
    sm = A(MO + '%s/SM_%s' % (carro, carro)); n = [re.sub(r'[^A-Za-z0-9\\-]', '_', str(x.material_slot_name)) for x in sm.static_materials]
    if not cor or carro not in PINTURA: return [], None
    s = [n.index(q) for q in PINTURA[carro]]
    return s, A(MO + 'Base/Tintas/MI_%s_%s_%s' % (carro, PINTURA[carro][0], cor))


def rodas(carro):
    # [(x, y, altura, giro)] em cm, na ordem TD, FD, TE, FE (Roda1..4)
    return [(100 * MED[carro]['rodas'][k][0], 100 * MED[carro]['rodas'][k][2], 100 * MED[carro]['rodas'][k][1], 0 if k[1] == 'D' else 180) for k in ('TD', 'FD', 'TE', 'FE')]


# ------------------------------------------------ abre o nivel e limpa so o que e daqui
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
fora = [a for a in AS.get_all_level_actors() if str(a.get_folder_path()).startswith('Cidade') or a.get_actor_label().startswith('Carros_')]
AS.destroy_actors(fora)
atores = AS.get_all_level_actors()
log('nivel aberto; removidos', len(fora), 'restam', len(atores))


def guarda(a, nome, pasta):
    a.set_actor_label(nome); a.set_folder_path('Cidade/' + pasta)
    return a


def comp(a, classe):
    p = unreal.AddNewSubobjectParams()
    p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(a)[0]); p.set_editor_property('new_class', classe)
    SO.add_new_subobject(p)
    return a.get_component_by_class(classe)


# ------------------------------------------------ carros parados, com duas rodas na calcada (que fica na altura da rua: carro reto)
frota = collections.defaultdict(list); tipos = [(c, k) for c, v in CIVIS.items() for k in v]; fila = []
for x, y, z, a, k, c in L['carros']:
    q = L['delegacia']; dx, dy, ca, sa = x - q['x'], y - q['y'], math.cos(q['ang']), math.sin(q['ang'])
    if abs(dx * ca + dy * sa) < 25 and abs(-dx * sa + dy * ca + 16.3) < 10: continue      # frente da delegacia
    q = L['condominio']; dx, dy, ca, sa = x - q['x'], y - q['y'], math.cos(q['ang']), math.sin(q['ang'])
    if abs(dx * ca + dy * sa + 4.1) < 9 and abs(-dx * sa + dy * ca) < 9: continue      # entrada do condominio
    o = .8                                  # quanto sobe na calcada em relacao ao layout, para o transito passar
    if not fila: fila = random.sample(tipos, len(tipos))
    frota[fila.pop()].append(unreal.Transform(V(x - math.sin(a) * o, y + math.cos(a) * o, z + .045), unreal.Rotator(0, 0, math.degrees(a)), unreal.Vector(1, 1, 1)))
for l in L['locais']:
    if l['tema'] == 'carro':
        ca, sa = math.cos(l['ang']), math.sin(l['ang'])
        for x, q in ((-8, ('mazda3', 'vermelho')), (0, ('sedan2010', 'preto'))): frota[q].append(unreal.Transform(V(l['x'] + x * ca + 3.6 * sa, l['y'] + x * sa - 3.6 * ca, l['z'] + .3), R(math.degrees(l['ang']) + 25), unreal.Vector(1, 1, 1)))
rel = lambda x, y, z, yaw=0: unreal.Transform(unreal.Vector(x, y, z), R(yaw), unreal.Vector(1, 1, 1))
AS.destroy_actors([a for a in atores if a.get_actor_label().startswith('Carros_')])


def parados(nome, m, rels, base, colide, mats=(), tags=()):
    if not base: return
    a = guarda(AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), R(0), False), 'Carros_' + nome, 'CarrosParados'); a.tags = list(tags)
    h = comp(a, unreal.HierarchicalInstancedStaticMeshComponent)
    h.set_static_mesh(A(m)); h.set_cull_distances(16000, 21000)
    for i, k in mats: h.set_material(i, k)
    h.set_collision_profile_name('BlockAll' if colide else 'NoCollision'); h.set_editor_property('can_ever_affect_navigation', False)
    h.add_instances([r.multiply(t) for t in base for r in rels], False, True)


for (c, k), base in frota.items():
    ss, mt = tinta(c, k); parados('%s_%s' % (c, k), MO + '%s/SM_%s' % (c, c), [rel(0, 0, 0)], base, True, [(i, mt) for i in ss], ('Parado', c))
for c in CIVIS:
    base = [t for (n, _), b in frota.items() if n == c for t in b]
    parados(c + '_rodas', MO + '%s_roda/SM_%s_roda' % (c, c), [rel(*q) for q in rodas(c)], base, False, (), (c + '_rodas',))
log('carros parados', sum(map(len, frota.values())), 'tipos', len(frota))

# ------------------------------------------------ rotas: assenta cada ponto no chao e cria a curva
CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
ND = unreal.DrawDebugTrace.NONE


def raio(x, y, z0, z1):
    h = unreal.SystemLibrary.line_trace_single(mundo, V(x, y, z0), V(x, y, z1), CH, True, [], ND, True)
    if not h: return None
    t = h.to_tuple()
    return (t[9].get_actor_label() if t[9] else '?'), t[4].z / 100


CHAO = ('Rua', 'Ponte', 'Calc', 'Passeio', 'Terreno')
chao = collections.Counter(); obst = collections.Counter(); onde = {}


def assenta(p):
    z = None; r = []
    for x, y in p:                          # primeiro ponto com chao visivel de cima
        h = raio(x, y, 60, -5)
        if h and h[0].startswith(CHAO[:4]): z = h[1]; break
    if z is None: return None
    ordem = p + p
    i0 = p.index((x, y))
    for x, y in ordem[i0:i0 + len(p)]:
        h = raio(x, y, z + 2.0, z - 4)
        if h: chao[h[0].split('_')[0]] += 1
        else: chao['nada'] += 1
        if h and h[0].startswith(CHAO): z = h[1]
        r.append((x, y, z))
    return r


def enxuga(p, tol):
    """Douglas-Peucker em 3D: so guarda os pontos que fazem diferenca"""
    fica = {0, len(p) - 1}; pil = [(0, len(p) - 1)]
    while pil:
        a, b = pil.pop()
        d = [p[b][k] - p[a][k] for k in range(3)]; dd = sum(v * v for v in d) or 1e-9
        m, im = 0, None
        for i in range(a + 1, b):
            q = [p[i][k] - p[a][k] for k in range(3)]; t = max(0, min(1, sum(q[k] * d[k] for k in range(3)) / dd))
            e = math.dist(q, [d[k] * t for k in range(3)])
            if e > m: m, im = e, i
        if m > tol: fica.add(im); pil += [(a, im), (im, b)]
    return [p[i] for i in sorted(fica)]


def rota(pts, nome, tag, pasta):
    a = guarda(AS.spawn_actor_from_class(unreal.Actor, V(*pts[0]), R(0), False), nome, pasta)
    a.tags = [tag]
    s = comp(a, unreal.SplineComponent)
    s.clear_spline_points(False)
    z = unreal.Vector(0, 0, 0)
    s.add_points([unreal.SplinePoint(float(i), V(*q) - V(*pts[0]), z, z, R(0), unreal.Vector(1, 1, 1), unreal.SplinePointType.LINEAR) for i, q in enumerate(pts)], False)
    s.set_closed_loop(True, True)
    return a, s


_r = raio(L['ruas'][0]['p'][3][0], L['ruas'][0]['p'][3][1], 60, -5)
log('raio de teste', _r)
assert _r, 'sem fisica: rode com -Editor'
grupos = {}
for chave, tag, tol in (('pedestres', 'RotaPedestre', .06), ('carros', 'RotaCarro', .05)):
    lst = []
    for i, p in enumerate(RT[chave]):
        q = assenta([tuple(v) for v in p])
        if not q: obst['rota sem chao'] += 1; continue
        if chave == 'pedestres':            # tem algo no caminho? confere a cada passo, na altura do peito
            ruim = 0
            for a, b in zip(q, q[1:]):
                h = unreal.SystemLibrary.sphere_trace_single(mundo, V(a[0], a[1], a[2] + 1.0), V(b[0], b[1], b[2] + 1.0), 30, CH, True, [], ND, True)
                if h:
                    n = h.to_tuple()[9].get_actor_label(); obst[n.split('_')[0].split(' - ')[0]] += 1; onde.setdefault(n.split('_')[0], (round(a[0]), round(a[1]))); ruim += 1
        r = enxuga(q, tol)
        if len(r) < 4: r = q[::max(1, len(q) // 8)]
        lst.append((rota(r, '%s_%03d' % (tag, i), tag, 'Rotas/' + chave), q))
    grupos[chave] = lst
    log(chave, 'rotas', len(lst), 'pontos', sum(len(q) for _, q in lst), '->', sum(s.get_number_of_spline_points() for (_, s), _ in lst))
log('chao', dict(chao)); log('no caminho', dict(obst), onde)

# ------------------------------------------------ gente
VN = {}                                     # velocidade natural de cada caminhada (medida em personagens/ue_2_ajustar.py)
VN.update(m_walk_neutral=140, m_walk_fast_01=150, m_walk_stroll_01=69, f_walk_neutral=129, f_walk_fast_01=153, f_walk_stroll_01=93)
anim = lambda g, n: A('/Game/Pessoas/Animacoes/A_%s_%s' % (g, n))
corpo = lambda n: A('/Game/Pessoas/Modelos/SKM_' + n)
sexo = lambda n: 'f' if 'Female' in n else 'm'
_bar = []


def alguem():
    """sorteia sem repetir ate esgotar o elenco"""
    if not _bar: _bar.extend(random.sample(HOMENS + MULHERES, len(HOMENS + MULHERES)))
    return _bar.pop()


ini = next(a for a in atores if a.get_actor_label() == 'InicioDoJogador').get_actor_location()
ix, iy = ini.x / 100 + OX, ini.y / 100 + OY
BP_P, BP_C = E.load_blueprint_class('/Game/Cidade/BP_Pedestre'), E.load_blueprint_class('/Game/Cidade/BP_Carro')


def dist_na_rota(s, x, y, z): return s.get_distance_along_spline_at_location(V(x, y, z), unreal.SplineCoordinateSpace.WORLD)


def nomeado(a, nome): return next(c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == nome)


def jeito(a, quem):
    # reacoes e vozes de cada pessoa (ver roubo/pessoa.bp)
    g = sexo(quem); v = random.choice('12'); som = lambda n: A('/Game/Roubo/Sons/voz_%s_%s%s_%s' % (n, g, random.choice('12'), v))
    v = random.choice('12'); a.set_editor_property('SonsPapo', [A('/Game/Roubo/Sons/voz_papo_%s%s_%d' % (g, v, i)) for i in range(10)]); o = '/Game/Roubo/Sons/voz_ouviu_%s%s' % (g, v)
    if E.does_asset_exist(o): a.set_editor_property('SomOuviu', A(o))
    else: log('FALTA A VOZ', o)
    # frases ao esbarrar, desconfiar, ver a mascara e no bairro pesado; policial homem tem as dele
    lista = lambda n, q: [A(o) for o in ('/Game/Roubo/Sons/voz_%s_%s%s_%d' % (n, g, v, i) for i in range(q)) if E.does_asset_exist(o)]
    fr = dict(SonsEsb=lista('esb', 7 if g == 'm' else 6), SonsSusp=lista('susp', 5), SonsMasc=lista('masc', 4), SonsBravo=lista('bravo', 4))
    if 'Police' in quem and g == 'm': pf = lista('policia_rua', 4); fr.update(SonsEsb=pf[:3], SonsSusp=pf[1:], SonsBravo=pf[:3])
    fr['SonsLiga'] = lista('liga', 4)      # o que diz ao 190: mascara, pistola, escopeta, fuzil
    for k, x in fr.items(): a.set_editor_property(k, x)
    if not all(fr.values()): log('FALTAM FRASES', quem, v)
    a.set_editor_property('Coruja', 'Police' in quem)      # quem continua na rua de noite: so os guardas
    for k, x in dict(Mulher=g == 'f', Pm='Police' in quem, AnMaos=anim(g, 'maos_ao_alto'), AnDeita=anim(g, 'deitar'), AnMedo=anim(g, 'medo'), AnCorre=anim(g, 'run_fast_01'), AnLiga=anim(g, 'cell_phone_talk_01'), AnMorre=A('/Game/Roubo/Anim/MM_Death_Back_01_RB') if g == 'm' else anim(g, 'deitar'),
                     SomSocorro=som('socorro'), SomMedo=som('medo'), SomLiga=som('ligar'), VelCorre=584.0 if g == 'm' else 538.0).items(): a.set_editor_property(k, x)


def fuga(a, l=None, z=0.0):
    # por onde a pessoa sai correndo: porta (Saida1), calcada (Saida2) e a rota de pedestre mais perto
    if l:
        ca, sa = math.cos(l['ang']), math.sin(l['ang']); px = l.get('porta', 0); ID = lambda y: escala.ida(l, px, y); p = lambda y, h: V(l['x'] + ID(y)[0] * ca - ID(y)[1] * sa, l['y'] + ID(y)[0] * sa + ID(y)[1] * ca, l['z'] + h)
        s1, s2 = (p(-4.6, z), p(-7.4, z)) if l['tipo'] == 'loja' else (p(-4.6, z), p(-7.0, z))
    else: s1 = s2 = a.get_actor_location()
    r = min(grupos['pedestres'], key=lambda g: (g[0][1].find_location_closest_to_world_location(s2, unreal.SplineCoordinateSpace.WORLD) - s2).length())[0][0]
    for k, x in dict(Saida1=s1, Saida2=s2, RotaFuga=r).items(): a.set_editor_property(k, x)


def pedestre(ra, s, x, y, z, quem, nome, pasta, interno=False, olha=1.0, passo=None, para=None):
    g = sexo(quem)
    a = guarda(AS.spawn_actor_from_class(BP_P, V(x, y, z), R(random.uniform(0, 360)), False), nome, pasta)
    passo = passo or random.choice(('walk_neutral', 'walk_neutral', 'walk_fast_01', 'walk_stroll_01'))
    vn = VN['%s_%s' % (g, passo)]
    for k, v in dict(Rota=ra, Dist=dist_na_rota(s, x, y, z), VelNatural=float(vn), VelBase=vn * random.uniform(.92, 1.1), Sentido=1.0 if interno else random.choice((-1.0, 1.0)), Lado=0.0 if interno else random.uniform(.22, .42) * 100, Fator=1.0,
                     Interno=interno, OlhaPara=olha, Relogio=random.uniform(0, .3), Indice=-1, AnimAnda=anim(g, passo), AnimPara=anim(g, para or random.choice(('cell_phone_textmessage', 'idle_look_around_01', 'idle_waiting_01', 'idle_neutral_01')))).items(): a.set_editor_property(k, v)
    c = nomeado(a, 'Corpo')
    c.set_skeletal_mesh_asset(corpo(quem))
    jeito(a, quem)
    if interno: c.set_editor_property('ld_max_draw_distance', 7000.0)
    return a


def sorteia(lst, n, d0, d1, sep):
    """n pontos das rotas, entre d0 e d1 metros do inicio do jogador, sem encostar um no outro"""
    c = [(r, p) for r, q in lst for p in q if d0 < math.dist(p[:2], (ix, iy)) < d1]
    random.shuffle(c); u = []
    for r, p in c:
        if len(u) == n: break
        if all(math.dist(p, o[1]) > sep for o in u): u.append((r, p))
    return u


pts = sorteia(grupos['pedestres'], N_PEDESTRES + N_PM_A_PE, 8, 125, 2.5)
for i, ((ra, s), p) in enumerate(pts):
    pm = i >= len(pts) - N_PM_A_PE
    pedestre(ra, s, *p, random.choice(PMS) if pm else alguem(), '%s_%02d' % ('Policial' if pm else 'Pedestre', i), 'Pedestres', para='idle_look_around_01' if pm else None, passo='walk_neutral' if pm else None)
log('pedestres', len(pts))

def quadril(g, an):
    # onde fica o quadril na pose (cm, no eixo do carro)
    T, b = None, 'Bip01-Pelvis'; q = anim(g, an); SK = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); m = corpo('Male_Adult_01' if g == 'm' else 'Female_Adult_01')
    while b and b != 'None':
        x = unreal.AnimationLibrary.get_bone_pose_for_frame(q, b, 0, False); T = x if T is None else unreal.MathLibrary.compose_transforms(T, x); b = str(SK.get_bone_parent(m, b))
    p = T.translation; return p.y, -p.x, p.z        # o corpo olha para +y; no carro ele e girado -90


QUADRIL = {(g, an): quadril(g, an) for g in 'mf' for an in ('dirigindo', 'passageiro')}
log('quadril', {k: [round(x) for x in v] for k, v in QUADRIL.items()})


def bota_dentro(a, nome, carro, lado, quem, an):
    bx, bz = BANCO.get(carro, (.02, .47)); g = sexo(quem); q = QUADRIL[g, an]; c = nomeado(a, nome)
    c.set_skeletal_mesh_asset(corpo(quem)); c.set_editor_property('animation_data', unreal.SingleAnimationPlayData(anim(g, an), True, True, 0, 1))
    c.set_relative_location_and_rotation(unreal.Vector(bx * 100 - q[0], lado * 37 - q[1], bz * 100 - q[2]), R(-90), False, False)


def carro_bp(p, carro, cor, nome, pasta, pol=False, **k):
    """um BP_Carro com o modelo, as rodas, a pintura e a caixa de colisao"""
    a = guarda(AS.spawn_actor_from_class(BP_C, V(*p), R(0), False), nome, pasta); rs = rodas(carro); m = MED[carro]
    for q, v in dict(Raio=rs[0][2], Meio=(rs[1][0] - rs[0][0]) / 2, Policia=pol, Modelo=carro, PrecoC=PRECO.get(carro, 2500), Relogio=random.uniform(0, .15), **k).items(): a.set_editor_property(q, v)
    pe = lambda n, m, x, y, z, yaw=0: [c := nomeado(a, n), c.set_static_mesh(A(m)), c.set_relative_location_and_rotation(unreal.Vector(x, y, z), R(yaw), False, False)][0]
    pe('Carroceria', MO + '%s/SM_%s' % (carro, carro), 0, 0, 0)
    ss, mt = tinta(carro, cor)
    if ss: a.set_editor_property('Slots', ss); a.set_editor_property('Pintura', mt)
    for i, q in enumerate(rs): pe('Roda%d' % (i + 1), MO + '%s_roda/SM_%s_roda' % (carro, carro), *q)
    alt = 100 * m['max'][1]; cx = nomeado(a, 'Caixa'); cx.set_box_extent(unreal.Vector(100 * m['max'][0] - 5, 100 * m['max'][2] - 8, alt / 2 - 12), False); cx.set_relative_location(unreal.Vector(0, 0, alt / 2 + 6), False, False)
    for n, y in (('LuzA', -40), ('LuzB', 40)): nomeado(a, n).set_relative_location(unreal.Vector(0, y, alt + 25), False, False)
    return a


pts = sorteia(grupos['carros'], N_CARROS + N_POLICIA, 18, 165, 13)
random.shuffle(pts); fila = []
for i, ((ra, s), p) in enumerate(pts):
    pol = i < N_POLICIA
    if not fila: fila = random.sample(tipos, len(tipos))
    carro, cor = (VIATURAS[i % len(VIATURAS)], '') if pol else fila.pop()
    vm = random.uniform(1000, 1200) if pol else random.uniform(780, 1080)
    a = carro_bp(p, carro, cor, ('Viatura_%02d_%s' if pol else 'Carro_%02d_%s') % (i, carro), 'Transito', pol, Rota=ra, Dist=dist_na_rota(s, *p), Vel=vm * .6, VelAlvo=vm * .6, VelMax=vm, Ocupantes=4 if carro == 'pol_ranger' else 2, Coruja=pol or i % 3 == 0)
    q = random.sample(PMS, 2) if pol else [alguem(), alguem()]
    bota_dentro(a, 'Motorista', carro, -1, q[0], 'dirigindo')
    if pol or random.random() < .4: bota_dentro(a, 'Carona', carro, 1, q[1], 'passageiro')
# moldes escondidos: um por modelo (carro roubado do meio-fio) e os quatro que a concessionaria vende (Numero 1 a 4)
for i, c in enumerate(CIVIS): carro_bp((ix + 8 * i, iy, -25), c, '', 'Molde_' + c, 'Moldes', Origem=1)
for i, (c, k) in enumerate((('sedan80s', 'azul'), ('picape78', 'vermelho'), ('mazda3', 'vermelho'), ('jipe_g', 'preto'))): carro_bp((ix + 8 * i, iy + 12, -25), c, k, 'Comprado_' + c, 'Moldes', Origem=2, Numero=i + 1)
log('transito', len(pts))


# ------------------------------------------------ LOCAIS: quem trabalha e quem esta la dentro
def parado(l, lx, ly, lz, olha, quem, an, pasta, corte=6500.0):
    """pessoa fixa no local l, em coordenadas do predio; olha = graus (0 = +x, 90 = fundo, -90 = porta)"""
    ca, sa = math.cos(l['ang']), math.sin(l['ang']); lx, ly = escala.ida(l, lx, ly)
    x, y, z = l['x'] + lx * ca - ly * sa, l['y'] + lx * sa + ly * ca, l['z'] + lz
    if lz < 0:                              # na rua: procura o chao
        h = raio(x, y, l['z'] + 2.2, l['z'] - 3); z = h[1] if h else l['z']
    a = guarda(AS.spawn_actor_from_class(BP_P, V(x, y, z), R(math.degrees(l['ang']) + olha), False), 'Pessoa %s %s' % (l['nome'], an), pasta)
    g = sexo(quem); vn = VN[g + '_walk_neutral']
    for k, v in dict(Fixo=True, AnimFixo=anim(g, an), VelNatural=float(vn), VelBase=float(vn), Sentido=random.choice((-1.0, 1.0)), Lado=random.uniform(22, 42), Fator=1.0, Relogio=random.uniform(0, .3), Indice=-1, AnimAnda=anim(g, 'walk_neutral'), AnimPara=anim(g, 'idle_look_around_01')).items(): a.set_editor_property(k, v)
    jeito(a, quem); fuga(a, l if lz >= 0 else None, lz)
    c = nomeado(a, 'Corpo'); c.set_skeletal_mesh_asset(corpo(quem)); c.set_editor_property('ld_max_draw_distance', corte)
    return a


def volta(l, pts, z, nome, quantos, olha, pasta):
    ca, sa = math.cos(l['ang']), math.sin(l['ang'])
    q = [(l['x'] + x * ca - y * sa, l['y'] + x * sa + y * ca, l['z'] + z) for x, y in [escala.ida(l, *k) for k in pts]]
    ra, s = rota(q, nome, 'RotaInterna', pasta); quantos = quantos if l['tema'] == 'banco' else (quantos + 1) // 2      # menos gente nas lojas
    for i in range(quantos):
        a = pedestre(ra, s, *q[i * len(q) // quantos], alguem(), 'Cliente %s %d' % (l['nome'], i + 1), pasta, True, olha, 'walk_stroll_01', random.choice(('idle_look_around_01', 'documents_idle', 'idle_waiting_01')))
        fuga(a, l, z); a.set_editor_property('Lado', 0.0); a.set_editor_property('Fecha', l['tema'] not in DE24H)


# loterica (moveis em roubo/3p_lojas.py): lugar x, y, para onde olha, quem, animacao, hora em que chega, caminho por dentro, abre a porta?
_ATRAS = lambda x: [(0, -3.9), (4.75, -3.9), (4.75, .9), (5.8, 1.9), (5.8, 4.2), (x, 4.2)]      # pela ponta direita do balcao: na esquerda fica a sala do cofre (roubo/3s_sala.py)
_FILA = lambda x, y: [(x, -3.9), (x, y - .4)]
LOTERICA = [(1.5, 3.7, -90, 'Business_Female_01', 'idle_neutral_01', 7.93, _ATRAS(1.5), True), (-.83, 3.7, -90, 'Female_Adult_05', 'gestic_talk_neutral_01', 8.03, _ATRAS(-.83), False), (3.83, 3.7, -90, 'Business_Male_01', 'idle_neutral_01', 8.06, _ATRAS(3.83), False),
            (-.83, 1.55, 90, None, 'gestic_listen_neutral_01', 8.16, [(-.83, -3.0)], False), (3.95, 1.55, 90, None, 'gestic_talk_neutral_01', 8.22, [(4.3, -3.7), (4.3, .8)], False),
            (2.05, .3, 90, None, 'idle_waiting_01', 8.30, _FILA(2.05, .3), False), (2.05, -.7, 90, None, 'cell_phone_textmessage', 8.38, _FILA(2.05, -.7), False), (2.05, -1.7, 90, None, 'idle_look_around_01', 8.52, _FILA(2.05, -1.7), False),
            (3.05, .3, 90, None, 'idle_waiting_01', 8.45, _FILA(3.05, .3), False), (3.05, -.7, 90, None, 'documents_idle', 8.60, _FILA(3.05, -.7), False), (-5.15, -1.9, 180, None, 'documents_idle', 8.34, [(-2.6, -2.6)], False)]


def monta_loterica(l, ind, pasta):
    ca, sa = math.cos(l['ang']), math.sin(l['ang']); g = lambda q0: (lambda q: V(l['x'] + q[0] * ca - q[1] * sa, l['y'] + q[0] * sa + q[1] * ca, l['z'] + .12))(escala.ida(l, *q0))
    for x, y, olha, quem, an, chega, via, abre in LOTERICA:
        a = parado(l, x, y, .12, olha, quem or alguem(), an, pasta)
        for k, w in dict(Fecha=True, Recinto=ind, ChegaH=chega, Abridor=abre, ChaveSala=abre, Caminho=[g(q) for q in via]).items(): a.set_editor_property(k, w)
    a = parado(l, -1.8, -4.6, .12, 60, 'Security_Male_01', 'idle_look_around_01', pasta); a.set_editor_property('Banco', 3); a.set_editor_property('Recinto', ind); return len(LOTERICA) + 1


def troca_malha(a, nova):
    """troca o modelo mantendo as cores escolhidas para cada parte"""
    c = a.static_mesh_component
    sm = c.static_mesh
    cor = {str(n): c.get_material(c.get_material_index(n)) for n in c.get_material_slot_names() if str(n) in ('parede', 'toldo')}
    c.set_editor_property('override_materials', [])
    c.set_static_mesh(A(nova))
    for n, m in cor.items():
        i = c.get_material_index(n)
        if i >= 0: c.set_material(i, m)


por_nome = {}
for a in atores:
    if 'Local' in [str(t) for t in a.tags]: por_nome[(round(a.get_actor_location().x), round(a.get_actor_location().y))] = a
feitos = collections.Counter()
for l in L['locais']:
    v = V(*escala.centro(l), 0); a = por_nome.get((round(v.x), round(v.y)))
    if a is None and l['tema'] == 'casa': continue      # virou casa de verdade em roubo/3_becos.py
    pasta = 'Pessoas nos locais/%s %s' % (l['nome'], l['bairro'] or 'Orla')
    fecha = l['tema'] not in DE24H
    P = lambda *k, **w: (parado(l, *k, pasta, **w).set_editor_property('Fecha', fecha and k[4] != 'Security_Male_01'), feitos.update([l['tema']]))
    if l['tipo'] == 'loja' and l['tema'] in COMIDA:
        troca_malha(a, '/Game/Mapa/Modelos/SM_loja_comida' + ('_fundos' if a.actor_has_tag('Fundos') else ''))
        P(2.6, 3.7, .12, -90, 'Chef_Female_01', 'idle_neutral_01')
        P(-.6, 3.7, .12, -90, random.choice(HOMENS[:7]), 'gestic_talk_neutral_01')
        P(-.6, 1.75, .12, 90, alguem(), 'gestic_listen_neutral_01')
        if random.random() < .6: P(-.7, .7, .12, 90, alguem(), 'cell_phone_textmessage')
        for x, y in malha.MESAS:
            for q in (-1, 1):
                if random.random() < .72: P(x + q * malha.CADEIRA, y, .12, 180 if q > 0 else 0, alguem(), random.choice(('sit_comendo', 'sit_comendo', 'sit_table_idle_neutral_01', 'sit_table_idle_look_around')))
    elif l['tema'] == 'loterica':
        a.tags = [t for t in a.tags if str(t) != 'Fundos']; troca_malha(a, '/Game/Mapa/Modelos/SM_loja')      # nunca tem porta dos fundos
        feitos['loterica'] += monta_loterica(l, L['locais'].index(l), pasta)
    elif l['tipo'] == 'loja':
        troca_malha(a, '/Game/Mapa/Modelos/SM_loja' + ('_fundos' if a.actor_has_tag('Fundos') else ''))
        P(1.5, 3.7, .12, -90, alguem(), 'idle_neutral_01')
        if random.random() < .7: P(1.5, 1.75, .12, 90, alguem(), 'gestic_talk_neutral_01')
        volta(l, [(4.6, -3.4), (4.6, -.8), (4.6, 1.2), (0, 1.3), (-4.6, 1.2), (-4.6, -.8), (-4.6, -3.4), (0, -3.6)], .12, 'RotaInterna ' + l['nome'], 2, -1.0, pasta)
        feitos[l['tema']] += 2
    elif l['tema'] == 'banco':
        z = 1.22
        for x in (-6, -2, 2, 6): P(x, 6.4, z, -90, random.choice(('Business_Male_01', 'Business_Female_01', 'Female_Adult_05')), random.choice(('idle_neutral_01', 'documents_idle')))
        for x in (-6, 2, 6): P(x, 4.25, z, 90, alguem(), random.choice(('gestic_talk_neutral_01', 'idle_waiting_01')))
        for x in (.8, -.6, -2.0, -3.4): P(x, 1.4, z, 0, alguem(), random.choice(('cell_phone_textmessage', 'idle_waiting_01', 'idle_look_around_01')))
        for y in (-3.0, .6): P(12.55, y, z, 180, alguem(), 'sit_table_idle_neutral_01')
        for y in (-3.6, -.6): P(-13.0, y, z, 180, alguem(), 'documents_idle')
        P(2.6, -4.3, z, 90, 'Security_Male_01', 'idle_look_around_01'); P(-3.2, 8.9, z, -90, 'Security_Male_01', 'idle_neutral_01')
        P(3.4, -6.5, z, -90, 'Police_Male_03', 'idle_look_around_01', corte=12000.0)
    elif l['tema'] == 'museu':
        z = 1.22
        troca_malha(a, '/Game/Mapa/Modelos/SM_museu')
        P(5.5, -2.2, z, -90, 'Business_Female_01', 'idle_neutral_01'); P(-2.6, -4.3, z, 90, 'Security_Male_01', 'idle_look_around_01'); P(12.8, 8.6, z, -135, 'Security_Male_01', 'idle_neutral_01')
        for x, an in ((-7.2, 'idle_look_around_01'), (2.2, 'documents_idle')): P(x, 8.6, z, 90, alguem(), an)
        P(-2.2, 1.0, z, 30, alguem(), 'gestic_talk_neutral_01'); P(-1.0, .9, z, 170, alguem(), 'gestic_listen_neutral_01')
        volta(l, [(-11.5, 8.0), (-2.3, 8.0), (6.9, 8.0), (13.0, 5.5), (13.0, -1.5), (0, -2.0), (-13.0, -1.5), (-13.0, 5.5)], z, 'RotaInterna MUSEU', 3, 1.0, pasta)
        feitos['museu'] += 3
    if l['tipo'] == 'loja' and random.random() < .45:      # conversa na porta
        P(3.0, -6.4, -1, 0, alguem(), 'gestic_talk_neutral_01', corte=13000.0); P(4.0, -6.4, -1, 180, alguem(), 'gestic_listen_neutral_01', corte=13000.0)
    if l['tipo'] == 'banco':
        ca, sa = math.cos(l['ang']), math.sin(l['ang'])
        for x in (-8, 0, 8):
            q = guarda(AS.spawn_actor_from_class(unreal.PointLight, V(l['x'] + x * ca - 2.2 * sa, l['y'] + x * sa + 2.2 * ca, l['z'] + 5.4), R(0), False), 'Luz ' + l['nome'], pasta)
            c = q.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
            for k, vv in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=70.0, attenuation_radius=1500.0, source_length=300.0, cast_shadows=False, max_draw_distance=9000.0, max_distance_fade_range=1500.0, light_color=unreal.Color(r=255, g=240, b=215, a=255)).items(): c.set_editor_property(k, vv)
# moradores das casas que da para roubar (lista feita por roubo/3_becos.py)
_f = os.path.join(os.path.dirname(AQUI), 'roubo', 'casas.json')
for l in (json.load(open(_f, encoding='utf-8')) if os.path.exists(_f) else []):
    if l['casa'] >= 0 or l.get('vazia'): continue
    l = dict(l, tipo='casa', porta=-3.5); pasta = 'Pessoas nos locais/' + l['nome']
    for x, y, o, an in random.sample([(-5.4, -.4, 175, 'idle_look_around_01'), (1.3, 3.9, 60, 'cell_phone_textmessage'), (-3.0, 3.6, 100, 'idle_waiting_01')], 1 + (random.random() < .5)): parado(l, x, y, .16, o, alguem(), an, pasta, corte=4000.0); feitos['moradores'] += 1
log('pessoas nos locais', sum(feitos.values()), dict(feitos))
unreal.EditorLoadingAndSavingUtils.save_map(mundo, '/Game/Mapa/Ilhas')
log('cidade pronta, atores no nivel:', len(AS.get_all_level_actors()))
