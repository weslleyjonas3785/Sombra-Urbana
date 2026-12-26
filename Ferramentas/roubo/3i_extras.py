# -*- coding: utf-8 -*-
"""ROUBO 3i (rodar.ps1 roubo/3i_extras.py -Editor; depois de 3_becos.py e cidade/3_povoar.py, pode repetir): dois receptadores em cada ilha, os mais longe um do outro, com
simbolo no mapa; o balconista de cada loja vigia a porta de dentro (Balc); e a vaga na frente da concessionaria para quem compra carro sem ter casa (VagaLoja)."""
import json, math, os, time, unreal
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
A0 = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(os.path.dirname(A0), 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda g: unreal.Rotator(0, 0, g); A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p))
T = [a for a in AS.get_all_level_actors() if a]; PM = '/Game/Roubo/Modelos/SM_'; MO = lambda n: A('/Game/Modelos/%s/SM_%s' % (n, n)); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa')


class Local:
    def __init__(s, l): s.l = l; s.ca, s.sa = math.cos(l['ang']), math.sin(l['ang']); s.g = math.degrees(l['ang']); s.nome = '%s %s' % (l['nome'], l['bairro'] or 'Orla')
    def v(s, x, y, z): return V(s.l['x'] + x * s.ca - y * s.sa, s.l['y'] + x * s.sa + y * s.ca, s.l['z'] + z)
    def dentro(s, p): x, y = p.x / 100 + OX - s.l['x'], p.y / 100 + OY - s.l['y']; return x * s.ca + y * s.sa, -x * s.sa + y * s.ca


def poe(a, nome, pasta): a.set_actor_label(nome); a.set_folder_path(pasta); return a


def malha(o, m, x, y, z, giro, nome, pasta, colide=True):
    a = poe(AS.spawn_actor_from_class(unreal.StaticMeshActor, o.v(x, y, z), R(o.g + giro), False), nome, pasta); a.static_mesh_component.set_static_mesh(m)
    if not colide: a.static_mesh_component.set_collision_profile_name('NoCollision')


# ---- tira os receptadores antigos (e o que estava na mesa deles)
mesas = [a.get_actor_location() for a in T if a.get_actor_label() == 'Mesa do receptador']
fora = [a for a in T if a.get_actor_label().startswith(('RECEPTADOR', 'Receptador', 'Mesa do receptador')) or str(a.get_folder_path()) == 'Receptadores' or a.actor_has_tag('VagaLoja') or (a.get_actor_label().startswith('Mostruario') and any((a.get_actor_location() - m).length() < 200 for m in mesas))]
log('tirados', len(fora)); AS.destroy_actors(fora); T = [a for a in AS.get_all_level_actors() if a]
# ---- em cada ilha, os dois becos mais longe um do outro
becos = {a.get_actor_label()[5:]: a.get_actor_location().z / 100 for a in T if a.get_actor_label().startswith('Beco ')}
cand = [(o, becos[o.nome] - l['z']) for l in L['locais'] for o in [Local(l)] if l['tipo'] == 'loja' and o.nome in becos]; novos = []
for ilha in (lambda x: x < 1200, lambda x: x >= 1200):
    c = [q for q in cand if ilha(q[0].l['x'])]; par = max(((math.dist((a[0].l['x'], a[0].l['y']), (b[0].l['x'], b[0].l['y'])), i, j) for i, a in enumerate(c) for j, b in enumerate(c) if i < j)); log('ilha com', len(c), 'becos; os dois a', round(par[0]), 'm'); novos += [c[par[1]], c[par[2]]]
for o, zb in novos:
    p = 'Receptadores'; malha(o, A(PM + 'mesa_receptador'), -6.0, 13.3, zb, 0, 'Mesa do receptador', p); malha(o, MO('colar'), -5.6, 13.3, zb + .85, 0, 'Mostruario', p, False)
    a = poe(AS.spawn_actor_from_class(CO, o.v(-6.0, 13.6, zb + 1), R(o.g), False), 'RECEPTADOR ' + o.nome, p)
    for k, x in dict(Tipo=5, Nome='RECEPTADOR', Centro=o.v(-5.3, 13.7, zb + 1.2), SoRoubo=False, Loja=3, Alcance=260.0).items(): a.set_editor_property(k, x)
    a = poe(AS.spawn_actor_from_class(CO, o.v(-6.55, 13.3, zb + .85), R(o.g + 180), False), 'NOTEBOOK DO RECEPTADOR ' + o.nome, p); c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); c.set_static_mesh(MO('notebook')); a.set_actor_scale3d(unreal.Vector(1.45, 1.45, 1.45)); c.set_collision_profile_name('NoCollision')
    for k, x in dict(Tipo=23, Nome='Notebook do receptador', Centro=o.v(-6.9, 13.7, zb + 1.1), SoRoubo=False, Alcance=230.0).items(): a.set_editor_property(k, x)
    a = poe(AS.spawn_actor_from_class(unreal.SkeletalMeshActor, o.v(-6.0, 12.5, zb), R(o.g), False), 'Receptador', p); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_Male_Adult_18')); c.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    c.set_editor_property('animation_data', unreal.SingleAnimationPlayData(A('/Game/Pessoas/Animacoes/A_m_idle_waiting_01'), True, True, 0, 1)); c.set_editor_property('ld_max_draw_distance', 6000.0)
    lz = poe(AS.spawn_actor_from_class(unreal.PointLight, o.v(-6.0, 13.6, zb + 2.6), R(0), False), 'Luz do receptador', p); q = lz.point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, x in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=16.0, attenuation_radius=700.0, cast_shadows=False, max_draw_distance=5000.0, max_distance_fade_range=1000.0, light_color=unreal.Color(r=255, g=200, b=130, a=255)).items(): q.set_editor_property(k, x)
    log('receptador', o.nome, round(o.l['x']), round(o.l['y']))
# ---- mapa: simbolo dos receptadores e o nome da casa que agora se compra
m = next(a for a in T if a.get_actor_label() == 'Mundo'); q = {k: list(m.get_editor_property(k)) for k in ('Lugar', 'LugarPos', 'LugarTipo', 'LugarVal', 'LugarVolta')}
f = [i for i, t in enumerate(q['LugarTipo']) if t != 7]; q = {k: [v[i] for i in f] for k, v in q.items()}
q['Lugar'] = ['Casa dos Pinheiros' if str(n).startswith('MINHA CASA') else str(n) for n in q['Lugar']]
for o, zb in novos: [q[k].append(x) for k, x in dict(Lugar='Receptador', LugarPos=o.v(-6.0, 13.6, 0), LugarTipo=7, LugarVal=0, LugarVolta=0.0).items()]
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