# -*- coding: utf-8 -*-
"""CIDADE 9 (rodar.ps1 cidade/9_luxo.py -Editor; depois de 10_calcada.py e de 3_povoar.py): carros de luxo nos bairros nobres, na entrada da garagem das casas ricas ou no meio-fio em frente.
Sao carros parados de verdade (da para arrombar): marca 'Luxo' faz valer 1,8 vez (BP_Carro.Luxo, posto por TiraParado em jogador.bp). Atores 'Luxo_*' na pasta 'Luxo' (apaga e refaz).
Para usar outro modelo: acrescente em MODELOS um que ja esteja em CIVIS de 3_povoar.py. Sem a Unreal (python 9_luxo.py) mostra so as vagas."""
import collections, json, math, os, random, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import relevo as r
N_GARAGEM, N_RUA = 46, 14; SEMENTE = 18
MODELOS = [('jipe_g', 'preto'), ('jipe_g', 'grafite'), ('mazda3', 'grafite'), ('jipe_g', 'preto'), ('sedan2010', 'preto')]      # os mais caros que o jogo tem
GARAGEM = dict(casa_2=(4.7, -4.75), casa_4=(5.7, -5.55), mansao=(7.7, -6.0))      # meio do portao em x e a parede em y (mapa/malha.py)
MEIO, LADO = 2.36, 1.0      # metade do comprimento e da largura do carro
_im = os.path.join(os.path.dirname(AQUI), 'roubo', 'imoveis.json'); IMOVEIS = [q[:2] for f in json.load(open(_im, encoding='utf-8'))['casas'] for q in f['vagas']] if os.path.exists(_im) else []      # garagem das casas a venda fica livre
NOBRE = {b[k] for b in r.L['bairros'] if b.get('tipo') == 'nobre' for k in ('id', 'nome')}


def livre(x, y, ang, dono, postas):
    """os 4 cantos, o meio e os lados fora de casas, postes e outros carros"""
    ca, sa = math.cos(ang), math.sin(ang); pt = [(x + a * ca - b * sa, y + a * sa + b * ca) for a in (-MEIO, 0, MEIO) for b in (-LADO, 0, LADO)]
    if any(r.predio_em(*q, .15, dono) for q in pt) or any(math.dist((x, y), c[:2]) < 5.6 for c in postas + IMOVEIS) or any(math.dist((x, y), c[:2]) < 6.2 for c in r.L['carros']): return False
    for q in r.L['postes']:
        dx, dy = q[0] - x, q[1] - y; u, v = dx * ca + dy * sa, -dx * sa + dy * ca
        if abs(u) < MEIO + .5 and abs(v) < LADO + .45: return False
    return True


def vagas():
    """[(x, y, angulo, onde)]"""
    rnd = random.Random(SEMENTE); casas = [p for p in r.L['predios'] if p.get('bairro') in NOBRE]; rnd.shuffle(casas); sai = []
    for p in casas:
        if len(sai) == N_GARAGEM: break
        if p['modelo'] not in GARAGEM: continue
        gx, gy = GARAGEM[p['modelo']]; e = r.Eixo(p); y = gy - .55 - MEIO; a = p['ang'] + rnd.choice((-1, 1)) * math.pi / 2; q = e.xy(gx, y)
        if r.dist_rua(*e.xy(gx, y - MEIO)) < r.CALC - .3 or not livre(*q, a, p, sai): continue      # nao fecha a passagem da calcada
        sai.append((*q, a, 'garagem'))
    n = 0; rnd.shuffle(casas)
    for p in casas:
        if n == N_RUA: break
        e = r.Eixo(p); gx = GARAGEM.get(p['modelo'], (99, 0))[0]
        for x in (-5.0, 0.0, -2.5):
            if abs(x - gx) < 5.2: continue
            y = -4.0
            while y > -22 and r.dist_rua(*e.xy(x, y)) > -.35: y -= .05
            q = e.xy(x, y)
            if y <= -22: continue
            ps = [(d, r.dist_rua(q[0] + MEIO * math.cos(d), q[1] + MEIO * math.sin(d)), r.dist_rua(q[0] - MEIO * math.cos(d), q[1] - MEIO * math.sin(d))) for d in [math.pi * k / 90 for k in range(90)]]
            d, u, v = min(ps, key=lambda k: abs(k[1] + .35) + abs(k[2] + .35))      # paralelo ao meio-fio
            if max(abs(u + .35), abs(v + .35)) > .12 or any(r.dist_rua(q[0] + k * math.cos(d), q[1] + k * math.sin(d)) < -.8 for k in (-9, 9)) or not livre(*q, d, None, sai): continue
            sai.append((*q, d + rnd.choice((0, math.pi)), 'rua')); n += 1; break
    return sai


def unreal_faz():
    import unreal
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); MO = '/Game/Modelos/'
    A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); MED = json.load(open(os.path.join(os.path.dirname(AQUI), 'modelos', 'pronto', 'medidas.json'), encoding='utf-8'))
    fonte = open(os.path.join(AQUI, '3_povoar.py'), encoding='utf-8').read(); PINTURA = eval(re.search(r'^PINTURA = (dict\(.*?\))', fonte, re.M).group(1))
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == 'Luxo']); mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    rodas = lambda c: [unreal.Transform(unreal.Vector(100 * q[0], 100 * q[2], 100 * q[1]), unreal.Rotator(0, 0, 0 if k[1] == 'D' else 180), unreal.Vector(1, 1, 1)) for k in ('TD', 'FD', 'TE', 'FE') for q in [MED[c]['rodas'][k]]]
    V = lambda x, y, z: unreal.Vector((x - r.OX) * 100, (y - r.OY) * 100, z * 100)

    def chao(x, y):
        z = r.superficie(x, y); h = unreal.SystemLibrary.line_trace_single(mundo, V(x, y, z + 1.0), V(x, y, z - 1.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); return h.to_tuple()[4].z / 100 if h else z
    frota = collections.defaultdict(list); torto = 0; onde = collections.Counter()
    for i, (x, y, a, o) in enumerate(vagas()):
        c, k = MODELOS[i % len(MODELOS)]; ca, sa = math.cos(a), math.sin(a); f = MED[c]['rodas']; ex, lx = f['FD'][0], f['FD'][2]; z = {(u, v): chao(x + u * ex * ca - v * lx * sa, y + u * ex * sa + v * lx * ca) for u in (-1, 1) for v in (-1, 1)}
        if max(z.values()) - min(z.values()) > .7: torto += 1; continue
        pitch = math.degrees(math.atan2(z[1, 1] + z[1, -1] - z[-1, 1] - z[-1, -1], 4 * ex)); roll = -math.degrees(math.atan2(z[1, 1] + z[-1, 1] - z[1, -1] - z[-1, -1], 4 * lx))      # roda direita mais alta = roll negativo
        frota[c, k].append(unreal.Transform(V(x, y, sum(z.values()) / 4 + .01), unreal.Rotator(roll, pitch, math.degrees(a)), unreal.Vector(1, 1, 1))); onde[o] += 1

    def parados(nome, m, rels, base, colide, mats, tags):
        a = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), False); a.set_actor_label('Luxo_' + nome); a.set_folder_path('Luxo'); a.tags = list(tags)
        p = unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(a)[0]); p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent); SO.add_new_subobject(p); h = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        h.set_static_mesh(A(m)); h.set_cull_distances(16000, 21000); [h.set_material(i, q) for i, q in mats]; h.set_collision_profile_name('BlockAll' if colide else 'NoCollision'); h.set_editor_property('can_ever_affect_navigation', False); h.add_instances([q.multiply(t) for t in base for q in rels], False, True)
    for (c, k), base in frota.items():
        sm = A(MO + '%s/SM_%s' % (c, c)); n = [re.sub(r'[^A-Za-z0-9\-]', '_', str(q.material_slot_name)) for q in sm.static_materials]; mt = A(MO + 'Base/Tintas/MI_%s_%s_%s' % (c, PINTURA[c][0], k))
        parados('%s_%s' % (c, k), MO + '%s/SM_%s' % (c, c), [unreal.Transform()], base, True, [(n.index(q), mt) for q in PINTURA[c]], ('Parado', c, 'Luxo'))
    for c in {c for c, _ in frota}: parados(c + '_rodas', MO + '%s_roda/SM_%s_roda' % (c, c), rodas(c), [t for (q, _), b in frota.items() if q == c for t in b], False, [], (c + '_rodas',))
    log('carros de luxo', dict(onde), {k: len(v) for k, v in frota.items()}, 'terreno torto', torto); log('salvo', unreal.EditorLoadingAndSavingUtils.save_map(mundo, '/Game/Mapa/Ilhas'))


try: import unreal
except ImportError: v = vagas(); print(collections.Counter(q[3] for q in v)); print('mais perto entre si %.1f m' % min(math.dist(a[:2], b[:2]) for i, a in enumerate(v) for b in v[:i])); print([tuple(round(k, 1) for k in q[:3]) for q in v[:6]])
else:
    # raios no chao so funcionam uns segundos depois de abrir o mapa
    import time, traceback
    if not globals().get('_PRONTO'):
        unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

        def _depois(dt):
            if time.time() - _t < 4: return
            unreal.unregister_slate_post_tick_callback(_h)
            try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='luxo'))
            except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
            if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
        _h = unreal.register_slate_post_tick_callback(_depois)
    else: unreal_faz()