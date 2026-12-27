# -*- coding: utf-8 -*-
"""CIDADE 7 (rodar.ps1 cidade/7_arvores.py -Editor): nenhuma planta atravessa telhado, parede ou muro.
Mede a copa inteira de cada arvore (raio por altura em mapa/arvores/copas.json) contra tudo o que e construcao. Se bate: muda de lugar (ate 6 m), diminui ou, em ultimo caso, sai.
Rode por ultimo, depois de roubo/3_becos.py. SO_MEDE=1 so conta."""
import collections, json, math, os, time, unreal
if not globals().get('_PRONTO'):      # espera 4 s: logo depois de abrir o mapa as casas ainda nao tem colisao e nada bate nelas
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='arvores'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); SL = unreal.SystemLibrary; NO = unreal.DrawDebugTrace.NONE; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; V = unreal.Vector
SO = os.environ.get('SO_MEDE') == '1'; COPA = json.load(open(B + '/mapa/arvores/copas.json')); t0 = time.time()
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); atores = AS.get_all_level_actors()
nome = lambda c: c.static_mesh.get_name()[3:] if c.static_mesh and c.static_mesh.get_name().startswith('SM_arv_') else None
plantas = [(a, c) for a in atores for c in a.get_components_by_class(unreal.StaticMeshComponent) if nome(c)]
mexe = lambda a: a.get_class().get_name().startswith(('BP_Carro', 'BP_Pedestre', 'BP_Policial', 'BP_Ladrao')) or a.get_actor_label().startswith(('Poste', 'Pedras'))
IG = list({a for a, _ in plantas} | {a for a in atores if mexe(a)}); TERR = [a for a in atores if a.get_actor_label().startswith('Terreno')]; IG2 = IG + TERR; log('plantas', len(plantas), 'ignora', len(IG), 'terreno', len(TERR)); assert TERR
D = [(math.cos(k * math.pi / 5), math.sin(k * math.pi / 5)) for k in range(10)]


def bate(a, b, ig=IG2):
    h = SL.line_trace_single(W, a, b, CH, True, ig, NO, True); return h.to_tuple() if h else None


def ruim(p, n, s):
    """nome do que a planta atravessa, ou None"""
    c = COPA[n]; H = c['H'] * s * 100
    h = bate(p + V(0, 0, H + 2500), p + V(0, 0, 40))
    if h: return h[9].get_actor_label() if h[9] else '?'
    for k, r in enumerate(c['r']):
        r = r * s * 100 + 20
        if r < 45 and k: continue
        z = p + V(0, 0, max(35.0, H * (k + .5) / 10))
        for x, y in D:
            q = z + V(x * r, y * r, 0); h = bate(z, q) or bate(q, z)
            if h: return h[9].get_actor_label() if h[9] else '?'


# prova de que as casas tem colisao: um raio de cima tem de parar no telhado
_c = [a for a in atores if a.get_actor_label().startswith('casa_')][:60]; _n = sum(bool(bate(a.get_actor_bounds(False)[0] + V(150, 90, 3000), a.get_actor_bounds(False)[0])) for a in _c); log('casas que param o raio', _n, 'de', len(_c)); assert _n > 50


def chao(p):
    h = bate(p + V(0, 0, 400), p - V(0, 0, 400), IG)
    return h[4] if h and h[9] and h[9].get_actor_label().startswith('Terreno') else None


def novo(p, n, s):
    for d, e in ((0, .85), (100, 1), (200, 1), (0, .7), (300, 1), (200, .8), (400, 1), (500, 1), (400, .75), (600, 1), (600, .75)):
        for x, y in D if d else D[:1]:
            q = p + V(x * d, y * d, 0)
            if d:
                g = chao(q)
                if not g or abs(g.z - p.z) > 120 or any((q - o).length() < 220 for o in perto(q)): continue
                q = V(q.x, q.y, g.z - 10)
            if not ruim(q, n, s * e): return q, s * e, d
    return None


GR = collections.defaultdict(list); cel = lambda p: (int(p.x // 600), int(p.y // 600)); perto = lambda q: [o for i in (-1, 0, 1) for j in (-1, 0, 1) for o in GR[(cel(q)[0] + i, cel(q)[1] + j)]]; todas = []
for a, c in plantas:
    if isinstance(c, unreal.InstancedStaticMeshComponent):
        for i in range(c.get_instance_count()): t = c.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t; todas.append((a, c, i, t))
    else: todas.append((a, c, None, c.get_world_transform()))
for x in todas: GR[cel(x[3].translation)].append(x[3].translation)
log('arvores e moitas', len(todas)); mal = collections.Counter(); fez = collections.Counter(); tira = collections.defaultdict(list); ex = []
for a, c, i, t in todas:
    n = nome(c); s = t.scale3d.z; p = t.translation; r = ruim(p, n, s)
    if not r: continue
    mal[(n, r.split(' ')[0])] += 1; ex.append((round(p.x), round(p.y), round(p.z), n, r))
    if SO: continue
    q = novo(p, n, s)
    if not q:
        fez['retirada ' + n] += 1
        if i is None: AS.destroy_actor(a)
        else: tira[c].append(i)
        continue
    fez['movida' if q[2] else 'diminuida'] += 1; GR[cel(q[0])].append(q[0])
    if i is None: a.set_actor_location(a.get_actor_location() + (q[0] - p), False, True); a.set_actor_scale3d(a.get_actor_scale3d() * (q[1] / s))
    else: c.update_instance_transform(i, unreal.Transform(q[0], t.rotation.rotator(), V(q[1], q[1], q[1])), True, False, True)
for c, ids in tira.items(): c.remove_instances(ids)
log('atravessavam', sum(mal.values()), 'de', len(todas)); [log('  ', k, v) for k, v in mal.most_common(25)]; log('feito', dict(fez)); json.dump(ex, open(B + '/testes/arvores.json', 'w'))
if not SO:
    sobra = 0
    for a, c in [(a, c) for a in AS.get_all_level_actors() for c in a.get_components_by_class(unreal.StaticMeshComponent) if nome(c)]:
        L = [c.get_instance_transform(i, True) for i in range(c.get_instance_count())] if isinstance(c, unreal.InstancedStaticMeshComponent) else [c.get_world_transform()]
        for t in L: t = t[-1] if isinstance(t, tuple) else t; sobra += bool(ruim(t.translation, nome(c), t.scale3d.z))
    log('ainda atravessam', sobra); unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas')
log('arvores no lugar ok', round(time.time() - t0), 's')
