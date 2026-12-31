# -*- coding: utf-8 -*-
"""ROUBO 3i (rodar.ps1 roubo/3i_extras.py -Editor; depois de 3_becos.py e cidade/3_povoar.py, pode repetir): dois receptadores em cada ilha, os mais longe um do outro, cada um
na casa dele, longe das lojas (lugares guardados em receptadores.json; apague o arquivo para sortear outros), com simbolo no mapa; o balconista de cada loja vigia a porta de dentro (Balc); e a vaga na frente da concessionaria para quem compra carro sem ter casa (VagaLoja)."""
import json, math, os, sys, time, unreal
if not globals().get('_PRONTO'):          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='extras'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A0), 'mapa')); import escala; L = json.load(open(os.path.join(os.path.dirname(A0), 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda g: unreal.Rotator(0, 0, g); A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p))
T = [a for a in AS.get_all_level_actors() if a]; PM = '/Game/Roubo/Modelos/SM_'; MO = lambda n: A('/Game/Modelos/%s/SM_%s' % (n, n)); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa')


class Local:
    def __init__(s, l): s.l = l; s.ca, s.sa = math.cos(l['ang']), math.sin(l['ang']); s.g = math.degrees(l['ang']); s.nome = '%s %s' % (l['nome'], l['bairro'] or 'Orla')
    def v(s, x, y, z): x, y = escala.ida(s.l, x, y); return V(s.l['x'] + x * s.ca - y * s.sa, s.l['y'] + x * s.sa + y * s.ca, s.l['z'] + z)
    def dentro(s, p): x, y = p.x / 100 + OX - s.l['x'], p.y / 100 + OY - s.l['y']; return escala.vinda(s.l, x * s.ca + y * s.sa, -x * s.sa + y * s.ca)


def poe(a, nome, pasta): a.set_actor_label(nome); a.set_folder_path(pasta); return a


def malha(o, m, x, y, z, giro, nome, pasta, colide=True):
    a = poe(AS.spawn_actor_from_class(unreal.StaticMeshActor, o.v(x, y, z), R(o.g + giro), False), nome, pasta); a.static_mesh_component.set_static_mesh(m)
    if not colide: a.static_mesh_component.set_collision_profile_name('NoCollision')
    return a


def moveis():
    """balcao e prateleiras da sala do receptador, no eixo da casa (malha.casa_nossa): sala x -6,8 a 2,3 e y -4,8 a 1,1; o balcao deixa passagem para o quarto e a garagem"""
    sys.path.insert(0, os.path.join(os.path.dirname(A0), 'mapa')); import malha
    M = malha.Malha(); z = .15
    M.caixa(-3.85, -1.4, z, 5.7, .6, .82, 'porta', fundo=True); M.caixa(-3.85, -1.4, z + .82, 5.8, .72, .05, 'madeira_clara', fundo=True)
    for h in (.45, 1.05, 1.65): M.caixa(-3.9, .88, z + h, 5.0, .4, .04, 'madeira_clara', fundo=True)
    for x in (-6.4, -3.9, -1.4): M.caixa(x, .88, z, .05, .4, 2.1, 'escuro', fundo=True)
    malha.salvar(M, PM + 'receptador_moveis', lambda n: A('/Game/Mapa/Materiais/MI_' + n), nanite=False)


moveis()
# ---- tira os receptadores antigos (e o que estava na mesa deles)
mesas = [a.get_actor_location() for a in T if a.get_actor_label() == 'Mesa do receptador']
fora = [a for a in T if a.get_actor_label().startswith(('RECEPTADOR', 'Receptador', 'Mesa do receptador')) or str(a.get_folder_path()) == 'Receptadores' or a.actor_has_tag('VagaLoja') or (a.get_actor_label().startswith('Mostruario') and any((a.get_actor_location() - m).length() < 200 for m in mesas))]
log('tirados', len(fora)); AS.destroy_actors(fora); T = [a for a in AS.get_all_level_actors() if a]
becos = {a.get_actor_label()[5:]: a.get_actor_location().z / 100 for a in T if a.get_actor_label().startswith('Beco ')}
cand = [(o, becos[o.nome] - l['z']) for l in L['locais'] for o in [Local(l)] if l['tipo'] == 'loja' and o.nome in becos]
# ---- a casa de cada um: troca uma casa comum, longe das lojas, por uma em que se entra
SEGS = [(a, b, r['larg'] / 2) for r in L['ruas'] for a, b in zip(r['p'], r['p'][1:])]


def dist_rua(p):
    m = 99
    for a, b, l in SEGS: dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-6, dx * dx + dy * dy))); m = min(m, math.dist(p, (a[0] + dx * t, a[1] + dy * t)) - l)
    return m


def cantos(p, w, d): w, d = w * p.get('f', 1.0), d * p.get('f', 1.0); c, s = math.cos(p['ang']), math.sin(p['ang']); return [(p['x'] + a * c - b * s, p['y'] + a * s + b * c) for a in (-w / 2, 0, w / 2) for b in (-d / 2, 0, d / 2)]
def no_eixo(p, x, y): c, s = math.cos(p['ang']), math.sin(p['ang']); return (x - p['x']) * c + (y - p['y']) * s, -(x - p['x']) * s + (y - p['y']) * c


chave = lambda p: (round((p['x'] - OX) * 100), round((p['y'] - OY) * 100)); por_xy = {(round(a.get_actor_location().x), round(a.get_actor_location().y)): a for a in T if isinstance(a, unreal.StaticMeshActor) and not str(a.get_folder_path()).startswith('Becos')}
CASAS = json.load(open(os.path.join(A0, 'casas.json'), encoding='utf-8')); ARQ = os.path.join(A0, 'receptadores.json'); COM = [(q['x'], q['y']) for q in L['locais'] if q['tema'] != 'casa'] + [(q['x'], q['y']) for q in L.get('desmanches', [])]
loja = lambda p: min(math.dist((p['x'], p['y']), q) for q in COM)


def serve(p):
    if p['tipo'] != 'casa_2' or 'nome' in p or chave(p) not in por_xy or min(math.dist((p['x'], p['y']), (q['x'], q['y'])) for q in CASAS) < 45: return False
    o = Local(dict(p, nome='')); xy = lambda x, y: (p['x'] + x * o.ca - y * o.sa, p['y'] + x * o.sa + y * o.ca)
    if not 0 < dist_rua(xy(4.7, -8.6)) < 6: return False
    if any(q is not p and math.dist((p['x'], p['y']), (q['x'], q['y'])) < 26 and any(-7.6 < a < 7.6 and -10 < b < 5.4 for a, b in (no_eixo(p, *c) for c in cantos(q, *L['tam_predios'][q['tipo']]))) for q in L['predios'] + L['locais']): return False
    ig = [por_xy[chave(p)]]; b = unreal.SystemLibrary.box_trace_single(W, o.v(-3.5, -7.2, 1.6), o.v(-3.5, -9.6, 1.6), unreal.Vector(70, 30, 80), R(o.g), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ig, unreal.DrawDebugTrace.NONE, True)
    return b is None


if os.path.exists(ARQ): novos = json.load(open(ARQ, encoding='utf-8'))
else:
    boas = [p for p in L['predios'] if serve(p)]; novos = []; log('casas que servem', len(boas))
    for ilha in (lambda x: x < 1200, lambda x: x >= 1200):
        for lim in (110, 95, 80, 65, 50):
            c = [p for p in boas if ilha(p['x']) and loja(p) >= lim]; pares = [(math.dist((a['x'], a['y']), (b['x'], b['y'])), i, j) for i, a in enumerate(c) for j, b in enumerate(c) if i < j]
            if pares and max(pares)[0] > 300: break
        m_ = max(pares); novos += [c[m_[1]], c[m_[2]]]; log('ilha com', len(c), 'casas a mais de', lim, 'm de loja; as duas a', round(m_[0]), 'm')
    json.dump(novos, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
novos = [Local(dict(p, nome='receptador %d' % (i + 1))) for i, p in enumerate(novos)]


def coisa(o, tipo, nome, m, x, y, z, giro, centro, esc=1.0, colide=False, rot=None, **k):
    a = poe(AS.spawn_actor_from_class(CO, o.v(x, y, z), R(o.g + giro), False), rot or nome, 'Receptadores'); c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); a.set_actor_scale3d(unreal.Vector(esc, esc, esc))
    if m: c.set_static_mesh(m)
    if not colide: c.set_collision_profile_name('NoCollision')
    for q, w in dict(Tipo=tipo, Nome=nome, Centro=o.v(*centro), SoRoubo=False, **k).items(): a.set_editor_property(q, w)


for o in novos:
    p = 'Receptadores'; k = chave(o.l)
    if k in por_xy: AS.destroy_actor(por_xy.pop(k))
    malha(o, A(PM + 'casa'), 0, 0, 0, 0, 'Casa do receptador', p); malha(o, A(PM + 'receptador_moveis'), 0, 0, 0, 0, 'Balcao do receptador', p)
    coisa(o, 2, 'Porta', A(PM + 'porta_casa'), -4, -4.9, .16, 0, (-3.5, -5.0, 1.2), colide=True, rot='Porta do receptador', Abre=100.0); coisa(o, 2, 'Porta', A(PM + 'porta_garagem'), 2.9, -4.95, .16, 0, (4.7, -5.0, 1.2), colide=True, rot='Garagem do receptador', Abre=-100.0, Alcance=300.0)
    coisa(o, 5, 'RECEPTADOR', None, -3.4, -1.4, 1.15, 0, (-3.4, -1.7, 1.3), rot='RECEPTADOR ' + o.l['nome'], Loja=3, Alcance=260.0); coisa(o, 23, 'Notebook do receptador', MO('notebook'), -5.7, -1.4, 1.03, 180, (-5.7, -1.7, 1.25), esc=1.3, rot='NOTEBOOK DO RECEPTADOR ' + o.l['nome'], Alcance=230.0)
    for n_, x, y, z, g, e in (('tv', -5.6, .85, 1.85, 0, 1), ('notebook', -2.2, .85, 1.25, 180, 1.1), ('mala', -5.8, .85, .65, 0, .6), ('mala', -2.0, .85, .65, 0, .6), ('celular', -3.2, .85, 1.25, 0, 1), ('furadeira', -5.8, .85, 1.25, 0, 1), ('tv', -2.6, .85, 1.85, 0, 1), ('colar', -4.6, -1.4, 1.03, 0, 1), ('tv', 6.0, 4.2, .16, 0, 1), ('mala', 3.2, 4.3, .16, 0, 1), ('mala', 3.3, 3.5, .16, 40, .9)):
        q = malha(o, A(PM + 'tv_led') if n_ == 'tv' else MO(n_), x, y, z, g, 'Mercadoria do receptador', p, False); q.set_actor_scale3d(unreal.Vector(e, e, e))
    for n_, x, y, z, g in (('sofa', .6, -4.1, .16, -90), ('cama', -5.7, 3.2, .16, 0), ('caixa', 5.9, 2.6, .16, 10), ('caixa', 4.9, 4.2, .16, -8)): malha(o, MO(n_), x, y, z, g, 'Movel do receptador', p)
    a = poe(AS.spawn_actor_from_class(unreal.SkeletalMeshActor, o.v(-3.4, -.55, .17), R(o.g + 180), False), 'Receptador', p); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_Male_Adult_18')); c.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    c.set_editor_property('animation_data', unreal.SingleAnimationPlayData(A('/Game/Pessoas/Animacoes/A_m_idle_waiting_01'), True, True, 0, 1)); c.set_editor_property('ld_max_draw_distance', 6000.0)
    for x, y in ((-2.3, -1.9), (-2.3, 3.1), (4.7, 0)):
        q = poe(AS.spawn_actor_from_class(unreal.PointLight, o.v(x, y, escala.H_CASA - .4), R(0), False), 'Luz do receptador', p).point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=20.0, attenuation_radius=950.0, cast_shadows=False, max_draw_distance=4000.0, max_distance_fade_range=800.0, light_color=unreal.Color(r=255, g=232, b=200, a=255)).items(): q.set_editor_property(k, v)
    log(o.l['nome'], o.l['bairro'], round(o.l['x']), round(o.l['y']), 'loja mais perto a', round(loja(o.l)), 'm')
# ---- mapa: simbolo dos receptadores e o nome da casa que agora se compra
m = next(a for a in T if a.get_actor_label() == 'Mundo'); q = {k: list(m.get_editor_property(k)) for k in ('Lugar', 'LugarPos', 'LugarTipo', 'LugarVal', 'LugarVolta')}
f = [i for i, t in enumerate(q['LugarTipo']) if t != 7]; q = {k: [v[i] for i in f] for k, v in q.items()}
q['Lugar'] = ['Casa dos Pinheiros' if str(n).startswith('MINHA CASA') else str(n) for n in q['Lugar']]
for o in novos: [q[k].append(x) for k, x in dict(Lugar='Receptador', LugarPos=o.v(-3.5, -7.5, 0), LugarTipo=7, LugarVal=0, LugarVolta=0.0).items()]
for k, v in q.items(): m.set_editor_property(k, v)
log('lugares no mapa', len(q['Lugar']), q['Lugar'][2], q['Lugar'][-4:])
# ---- balconista mais perto da porta de dentro
gente = [a for a in T if a.get_class().get_name().startswith('BP_Pedestre') and a.get_editor_property('Fixo')]; n = 0; sem = []
for o, _ in cand:
    d = [a for a in T if a.get_actor_label() == 'Porta da frente ' + o.l['nome'] and str(a.get_folder_path()) == 'Becos/' + o.nome]
    b = [(abs(x + 3.5), i) for i, a in enumerate(gente) for x, y in [o.dentro(a.get_actor_location())] if 3.2 < y < 4.3 and abs(x) < 3.2 and abs(a.get_actor_location().z / 100 - o.l['z']) < 2]
    if not d or not b: sem.append((o.nome, len(d), len(b))); continue
    d[0].set_editor_property('Balc', gente[min(b)[1]]); n += 1
log('portas com balconista', n, 'sem', sem)
# ---- vaga da concessionaria: primeiro lugar livre e plano na frente dela
o = Local(next(l for l in L['locais'] if l['tema'] == 'carro')); CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; feito = False
for x, y in [(x, y) for y in (-9.5, -11.0, -8.0, -12.5, -14.0, -15.5, -17.0) for x in (7, -7, 9, -9, 5, -5, 11, -11, 13, -13, 15, -15, 17, -17, 20, -20, 3, -3, 0)]:
    hs = [unreal.SystemLibrary.line_trace_single(W, o.v(x + a, y + b, 4), o.v(x + a, y + b, -3), CH, True, [], unreal.DrawDebugTrace.NONE, True) for a in (-2.4, 0, 2.4) for b in (-1, 1)]
    if not all(hs): log('vaga?', x, y, 'sem chao'); continue
    zs = [h.to_tuple()[4].z / 100 - o.l['z'] for h in hs]
    if max(zs) - min(zs) > .22: log('vaga?', x, y, 'degrau', round(max(zs) - min(zs), 2)); continue
    c = o.v(x, y, max(zs) + 1.1); h = unreal.SystemLibrary.box_trace_single(W, c, c + unreal.Vector(0, 0, 5), unreal.Vector(270, 120, 75), R(o.g), CH, False, [], unreal.DrawDebugTrace.NONE, True)
    if h: log('vaga?', x, y, 'bate em', h.to_tuple()[9].get_actor_label() if h.to_tuple()[9] else '?'); continue
    t = poe(AS.spawn_actor_from_class(unreal.TargetPoint, o.v(x, y, sum(zs) / len(zs) + .05), R(o.g), False), 'Vaga da concessionaria', 'Jogo'); t.tags = ['VagaLoja']; log('vaga', x, y, [round(z, 2) for z in zs]); feito = True; break
assert feito, 'sem vaga livre'
unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'); log('extras prontos')