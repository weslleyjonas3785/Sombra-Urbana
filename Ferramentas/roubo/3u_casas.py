# -*- coding: utf-8 -*-
"""ROUBO 3u (rodar.ps1 roubo/3u_casas.py -Editor; depois de 2_blueprints.py, 3_becos.py, 3i_extras.py e cidade/3_povoar.py; pode repetir): as 30 casas da imobiliaria e os 4 negocios.
Le roubo/imoveis.json (cidade/imoveis.py). Cada casa ganha a porta (BP_Coisa 28) com preco, classe e vagas; por dentro ha tres interiores prontos (planta22.py), um por classe, no alto do mapa, e jogador.bp leva o jogador ate eles.
Negocios: totem com BP_Coisa 34 (Imovel = numero do negocio); pintura e motor: BP_Coisa 35 nas oficinas; lava-jato novo no mapa."""
import json, math, os, sys, time, unreal
if not globals().get('_PRONTO'):          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='casas22'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A0, os.path.join(os.path.dirname(A0), 'mapa')]; import importlib, malha as ML, planta22 as PL; importlib.reload(PL)
L = json.load(open(os.path.join(os.path.dirname(A0), 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; D = json.load(open(os.path.join(A0, 'imoveis.json'), encoding='utf-8'))
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda g: unreal.Rotator(0, 0, g); A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p))
PM = '/Game/Roubo/Modelos/SM_'; MO = lambda n: A('/Game/Modelos/%s/SM_%s' % (n, n)); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); PASTA = 'Imoveis'; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NADA = unreal.DrawDebugTrace.NONE
fora = [a for a in AS.get_all_level_actors() if a and str(a.get_folder_path()) == PASTA]; log('tirados', len(fora)); AS.destroy_actors(fora)
mats = lambda n: A('/Game/Mapa/Materiais/MI_' + n)
for c in PL.P: ML.salvar(PL.casa(c), PM + 'imovel_%d' % c, mats, nanite=False)
ML.salvar(PL.totem(), PM + 'totem_negocio', mats, nanite=False); ML.salvar(PL.lavajato(), PM + 'lavajato', mats, nanite=False)


def poe(a, nome): a.set_actor_label(nome); a.set_folder_path(PASTA); return a


def malha(m, p, g, nome, esc=1.0, colide=True):
    a = poe(AS.spawn_actor_from_class(unreal.StaticMeshActor, p, R(g), False), nome); a.static_mesh_component.set_static_mesh(m); a.set_actor_scale3d(unreal.Vector(esc, esc, esc))
    if not colide: a.static_mesh_component.set_collision_profile_name('NoCollision')
    return a


def coisa(tipo, nome, m, p, g, centro, rot, esc=1.0, colide=False, **k):
    a = poe(AS.spawn_actor_from_class(CO, p, R(g), False), rot); c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); a.set_actor_scale3d(unreal.Vector(esc, esc, esc))
    if m: c.set_static_mesh(m)
    if not colide: c.set_collision_profile_name('NoCollision')
    for q, w in dict(Tipo=tipo, Nome=nome, Centro=centro, SoRoubo=False, Casa=-1, **k).items(): a.set_editor_property(q, w)
    return a


# ---- os quatro interiores, no alto e longe um do outro
for c, (w, d, gx, sy, qx) in PL.P.items():
    a, b = w / 2, d / 2; o = unreal.Vector((c - 2) * PL.VAO * 100, 0, PL.ALTO * 100); at = lambda x, y, z=0: o + unreal.Vector(x * 100, y * 100, z * 100); n = 'classe %d' % c
    t = poe(AS.spawn_actor_from_class(unreal.TargetPoint, o, R(0), False), 'Interior ' + n); t.tags = ['Interior%d' % c]; malha(A(PM + 'imovel_%d' % c), o, 0, 'Casa por dentro ' + n)
    px, py = PL.PORTA[c]; coisa(29, 'Sair de casa', None, at(px, py, 1), 0, at(px, py + .25, 1.2), 'Saida ' + n, Alcance=230.0)
    kx, ky = (-a + qx) / 2, (sy + b) / 2 - .4; sx, my = (-a + gx) / 2 - .5, (-b + sy) / 2
    # cozinha encostada na parede do fundo, longe da mesa; notebook em cima da mesa
    malha(A(PM + 'cozinha'), at(-a + 1.7, b - .36), 0, 'Cozinha ' + n); coisa(7, 'Notebook', MO('notebook'), at(kx, ky, .77), 180, at(kx, ky, .95), 'Notebook ' + n, esc=1.3, Alcance=240.0)
    malha(MO('sofa'), at(sx, my - .3 - (1.1 if c > 1 else .9)), 0, 'Sofa ' + n); malha(A(PM + 'tv_led'), at(sx, sy - .4, .51), 0, 'TV ' + n)
    cx, cy = PL.cama(c)
    if c < 3: coisa(12, 'Cama', MO('cama'), at(cx, cy), 0, at(cx, cy, .6), 'Cama ' + n, colide=True, Alcance=260.0)
    else: coisa(12, 'Cama', None, at(cx, cy, .6), 0, at(cx, cy, .6), 'Cama ' + n, Alcance=290.0)
    if c > 1:
        x, y, g = PL.bancada(c); coisa(11, 'Bancada', MO('bancada'), at(x, y), g, at(x, y, .75), 'Bancada ' + n, colide=True, Alcance=235.0)
        coisa(31, 'Pegar água e comida', MO('maquina'), at(-a + .55, sy + 1.2), -90, at(-a + .75, sy + 1.2, 1.1), 'Maquina ' + n, colide=True, Alcance=230.0)
        coisa(30, 'Usar o caixa eletrônico', A(PM + 'caixa_eletronico'), at(-a + .36, -b + 3.4), 90, at(-a + .7, -b + 3.4, 1.1), 'Caixa eletronico ' + n, colide=True, Alcance=230.0)
    if c == 4:      # garagem da mansao: painel que personaliza os carros
        coisa(35, 'Personalizar os carros', A(PM + 'totem_negocio'), at(gx + .75, 1.2), 90, at(gx + .95, 1.2, 1.2), 'Personalizar ' + n, colide=True, Imovel=9, Alcance=260.0)
    for x, y in PL.luzes(c):
        q = poe(AS.spawn_actor_from_class(unreal.PointLight, at(x, y, PL.PE - .5), R(0), False), 'Luz ' + n).point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=22.0, attenuation_radius=1100.0, cast_shadows=False, max_draw_distance=5000.0, max_distance_fade_range=800.0, light_color=unreal.Color(r=255, g=236, b=208, a=255)).items(): q.set_editor_property(k, v)

# ---- as casas a venda: chao medido no mapa de verdade; a vaga que estiver tapada aparece no registro
def chao(x, y, z, ig=()):
    h = unreal.SystemLibrary.line_trace_single(W, V(x, y, z + 2.5), V(x, y, z - 3), CH, True, list(ig), NADA, True); return h.to_tuple()[4].z / 100 if h else None


ruins = []
for f in D['casas']:
    g = math.degrees(f['ang']); vg = []; nome = 'imovel %02d' % f['n']
    for i, (x, y, z) in enumerate(f['vagas']):
        cs, sn = math.cos(f['ang']), math.sin(f['ang']); zs = [chao(x + a * cs - b * sn, y + a * sn + b * cs, z) for a in (-.9, 0, .9) for b in (-2.1, 0, 2.1)]; zs = [q for q in zs if q is not None]
        z1 = max(zs) if zs else z; p = V(x, y, z1 + .04); h = unreal.SystemLibrary.box_trace_single(W, p + unreal.Vector(0, 0, 105), p + unreal.Vector(0, 0, 110), unreal.Vector(225, 95, 60), R(g - 90), CH, False, [], NADA, True)
        if h or not zs or max(zs) - min(zs) > .9: ruins.append((nome, i + 1, h.to_tuple()[9].get_actor_label() if h and h.to_tuple()[9] else 'chao %s' % [round(q, 2) for q in zs]))
        vg.append(p)
    x, y, z = f['pe']; z = chao(x, y, z) or z; por = V(*f['porta'])
    if unreal.SystemLibrary.sphere_trace_single(W, V(x, y, z + 1.0), V(x, y, z + 1.1), 38.0, CH, False, [], NADA, True): ruins.append((nome, 'porta', 'tapada'))
    coisa(28, 'Casa em ' + f['bairro'], None, por, g, por, 'PORTA ' + nome, Imovel=f['n'], Classe=f['classe'], Preco=f['preco'], Rot=f['rotulo'], Vg1=vg[0], Vg2=vg[-1], VgG=g - 90.0, Pe=V(x, y, z), Alcance=250.0)
log('casas', len(D['casas']), 'com problema', ruins)
coisa(8, 'Caixa', MO('caixa'), unreal.Vector(0, 0, PL.ALTO * 100 - 3000), 0, unreal.Vector(0, 0, PL.ALTO * 100 - 3000), 'Encomenda dos imoveis', Imovel=99, Ativo=False).set_editor_property('Casa', 0)

# ---- negocios e oficinas
q = D['lavajato']; malha(A(PM + 'lavajato'), V(q['x'], q['y'], q['z']), math.degrees(q['ang']), 'Lava-jato')
for i, q in enumerate(D['negocios'] + D['oficinas']):
    z = chao(q['x'], q['y'], q['z']) or q['z']; p = V(q['x'], q['y'], z); of = i >= len(D['negocios'])
    coisa(35 if of else 34, 'Pintura e motor' if of else ('Lava-jato', 'Lanchonete', 'Posto de gasolina', 'Oficina')[i] + ': ver o negócio', A(PM + 'totem_negocio'), p, math.degrees(q['ang']), p + unreal.Vector(0, 0, 120), ('OFICINA %d' if of else 'NEGOCIO %d') % i, colide=True, Imovel=i, Alcance=230.0)
m = next(a for a in AS.get_all_level_actors() if a and a.get_actor_label() == 'Mundo'); k = ('Lugar', 'LugarPos', 'LugarTipo', 'LugarVal', 'LugarVolta'); q = {n: list(m.get_editor_property(n)) for n in k}; f = [i for i, n in enumerate(q['Lugar']) if str(n) != 'LAVA-JATO']
for n, v in zip(k, ('LAVA-JATO', V(D['negocios'][0]['x'], D['negocios'][0]['y'], D['negocios'][0]['z']), 1, 0, 0.0)): m.set_editor_property(n, [q[n][i] for i in f] + [v])
unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'); log('casas22 prontas')