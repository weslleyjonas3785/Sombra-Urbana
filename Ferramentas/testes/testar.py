# -*- coding: utf-8 -*-
"""TESTE (roda dentro do jogo; use testar.ps1): visita lugares, mede quadros por segundo, confere pedestres e transito e tira fotos.
CENAS: nome, x, y (metros do layout), olhar em graus, segundos parado, anda? (True = o jogador caminha para a frente)."""
import json, math, os, time, unreal
P = 'E:/jogo da Unreal engine de roubar/'
A = os.environ['JOGO_SAIDA']
L = json.load(open(P + 'Ferramentas/mapa/layout.json', encoding='utf-8'))


def diz(*a):
    with open(A, 'a', encoding='utf-8') as f: f.write(' '.join(str(x) for x in a) + '\n')


def local(tema, lx, ly, olha, k=0):
    l = [q for q in L['locais'] if q['tema'] == tema][k]
    c, s = math.cos(l['ang']), math.sin(l['ang'])
    return l['x'] + lx * c - ly * s, l['y'] + lx * s + ly * c, math.degrees(l['ang']) + olha


CENAS = [('rua_da_casa', None, None, None, 9, True), ('pizzaria', *local('pizza', .3, -2.6, 118), 3, False), ('banco', *local('banco', 2, -3.0, 100), 3, False), ('museu', *local('museu', 0, -2.6, 90), 3, False),
         ('loja', *local('roupa', 0, -3.6, 60), 14, False), ('centro', 780, 607, 0, 12, False), ('avenida', 650, 136, 0, 12, False)]
# cenas de camera: ('nome', 'segue', classe, filtro, (atras, lado, alto), segundos) e ('nome', 'fixa', de, para, None, segundos)
_a = local('pizza', -2.6, -4.6, 0); _b = local('pizza', -4.7, -1.1, 0); _z = next(l['z'] for l in L['locais'] if l['tema'] == 'pizza')
CENAS += [('viatura', 'segue', 'BP_Carro', 'Policia', (150, 620, 190), 6), ('viatura_esq', 'segue', 'BP_Carro', 'Policia', (120, -560, 190), 4), ('viatura_topo', 'segue', 'BP_Carro', 'Policia', (150, 420, 640), 4), ('pedestre', 'segue', 'BP_Pedestre', 'Rua', (330, 190, 160), 6), ('comendo', 'fixa', (_a[0], _a[1], _z + 1.75), (_b[0], _b[1], _z + .85), None, 5)]
CENAS += [('entrar_banco', *local('banco', 0, -13.5, 90), 4, True), ('entrar_museu', *local('museu', 0, -13.5, 90), 4, True), ('entrar_pizzaria', *local('pizza', 0, -9.0, 90), 2, True), ('frear', 650, 136, 0, 13, False)]
so = os.environ.get('CENAS', '')
if so: CENAS = [c for c in CENAS if c[0] in so.split(',')]
e = dict(t0=time.time(), fase=0, i=-1, dts=[])


def mundo():
    for w in unreal.ObjectIterator(unreal.World):
        if w.get_name() == 'Ilhas' and unreal.GameplayStatics.get_player_pawn(w, 0): return w


def anota():
    w, p = e['w'], e['p'].get_actor_location()
    r = {}
    for n, k in (('pedestres', 'BP_Pedestre'), ('carros', 'BP_Carro')):
        lst = unreal.GameplayStatics.get_all_actors_of_class(w, e[k])
        r[n] = {a.get_name(): (a.get_actor_location(), a.get_editor_property('Interno') if n == 'pedestres' else False) for a in lst}
    return p, r


def tick(dt):
    try:
        n = time.time(); e['dts'].append(dt)
        if e['fase'] == 0:
            w = mundo()
            if not w: return
            e.setdefault('v', n)
            if n - e['v'] < 12: return
            e['w'], e['p'], e['pc'] = w, unreal.GameplayStatics.get_player_pawn(w, 0), unreal.GameplayStatics.get_player_controller(w, 0)
            for k in ('BP_Pedestre', 'BP_Carro'): e[k] = unreal.load_class(None, '/Game/Cidade/%s.%s_C' % (k, k))
            e['fase'] = 1; e['t'] = 0
        c = CENAS[e['i']] if e['i'] >= 0 else None
        if c and c[1] in ('segue', 'fixa'):
            cam = e.get('cam')
            if n - e['t'] < c[5]:
                if not cam:
                    # o jogo nao deixa criar atores por Python: usa o ator invisivel do resgate do mar como camera
                    e['cam'] = cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(e['w'], unreal.Actor) if x.get_class().get_name() == 'BP_ResgateDoMar_C')
                    e['pc'].set_view_target_with_blend(cam, 0)
                if c[1] == 'fixa': de, para = [unreal.Vector((q[0] - 1008) * 100, (q[1] - 567) * 100, q[2] * 100) for q in c[2:4]]
                else:
                    if not e.get('alvo'):
                        pj = e['p'].get_actor_location()
                        e['alvo'] = min((x for x in unreal.GameplayStatics.get_all_actors_of_class(e['w'], e[c[2]]) if (x.get_editor_property('Policia') if c[3] == 'Policia' else not x.get_editor_property('Interno'))), key=lambda x: (x.get_actor_location() - pj).length())
                    x = e['alvo']; para = x.get_actor_location() + unreal.Vector(0, 0, 95 if c[2] == 'BP_Pedestre' else 60)
                    de = para + x.get_actor_forward_vector() * c[4][0] + x.get_actor_right_vector() * c[4][1] + unreal.Vector(0, 0, c[4][2] - 95)
                cam.set_actor_location_and_rotation(de, unreal.MathLibrary.find_look_at_rotation(de, para), False, True); return
            if not e.get('fim'):
                e['fim'] = 1; e['t2'] = n; diz(c[0] + ':', 'alvo a %.1f km/h' % ((e['alvo'].get_editor_property('Vel') * .036) if c[0] == 'viatura' else 0)); unreal.SystemLibrary.execute_console_command(e['w'], 'shot showui'); return
            if n - e['t2'] < .7: return
            e['alvo'] = None; c = None
        if c and c[5] and n - e['t'] < c[4]: e['p'].add_movement_input(unreal.Vector(math.cos(e['yaw']), math.sin(e['yaw']), 0), 1.0)
        if c and c[0] == 'loja' and int(n * 4) != e.get('am'):
            e['am'] = int(n * 4); l = next(q for q in L['locais'] if q['tema'] == 'roupa'); ca, sa = math.cos(l['ang']), math.sin(l['ang'])
            for x in unreal.GameplayStatics.get_all_actors_of_class(e['w'], e['BP_Pedestre']):
                q = x.get_actor_location(); dx, dy = q.x - (l['x'] - 1008) * 100, q.y - (l['y'] - 567) * 100
                if x.get_editor_property('Interno') and math.hypot(dx, dy) < 800 and x.get_editor_property('Estado') == 1:
                    fx = x.get_actor_forward_vector(); e.setdefault('fr', set()).add((x.get_name()[-2:], round((dx * ca + dy * sa) / 100), round((dy * ca - dx * sa) / 100), round(fx.x * ca + fx.y * sa), round(fx.y * ca - fx.x * sa)))
        if c and c[0] == 'frear' and n - e['t'] > 6:      # entra na frente de um carro e ve se ele para sem encostar
            if not e.get('vit'):
                pj = e['p'].get_actor_location()
                cs = [x for x in unreal.GameplayStatics.get_all_actors_of_class(e['w'], e['BP_Carro']) if x.get_editor_property('Vel') > 700]
                e['vit'] = x = min(cs, key=lambda x: (x.get_actor_location() - pj).length()); e['v0'] = x.get_editor_property('Vel')
                e['p'].set_actor_location(x.get_actor_location() + x.get_actor_forward_vector() * 1500 + unreal.Vector(0, 0, 110), False, True)
            x = e['vit']; e['frear'] = 'carro vinha a %.0f km/h, agora %.0f km/h, a %.1f m do jogador' % (e['v0'] * .036, x.get_editor_property('Vel') * .036, (x.get_actor_location() - e['p'].get_actor_location()).length() / 100)
        if c and not e.get('meio') and n - e['t'] > c[4] - 2: e['meio'] = anota(); e['tm'] = n
        if c and n - e['t'] < c[4]: return
        if c and not e.get('fim'):
            e['fim'] = 1
            d = sorted(e['dts'][len(e['dts']) // 3:]); (p0, a), (p, b) = e['meio'], anota(); dt2 = n - e['tm']
            t = '%s: %.0f fps, pior %.0f ms, jogador z %.2f vel %.0f' % (c[0], len(d) / sum(d), d[-1] * 1000, p.z / 100, e['p'].get_velocity().length())
            for k in ('pedestres', 'carros'):
                v = [((q - a[k][m][0]).length() / dt2, (q - p).length() / 100) for m, (q, i) in b[k].items() if not i]
                v = [x for x in v if x[0] < 3000]
                t += ' | %s: %d a menos de 100 m, %d a 200 m, andando %d de %d, media %.1f km/h' % (k, sum(x[1] < 100 for x in v), sum(x[1] < 200 for x in v), sum(x[0] > 15 for x in v), len(v), sum(x[0] for x in v) / max(1, len(v)) * .036)
            cs = [q for q, i in b['carros'].values()]
            perto = [(x - y).length() / 100 for i, x in enumerate(cs) for y in cs[:i]]
            mn = ' | menor distancia entre carros %.1f m' % min(perto, default=99); t += mn
            if c[0] == 'frear': t += ' | ' + e['frear']
            if c[0].startswith('entrar'):
                l = next(q for q in L['locais'] if q['tema'] == {'banco': 'banco', 'museu': 'museu', 'pizzaria': 'pizza'}[c[0][7:]]); dx, dy = p.x / 100 + 1008 - l['x'], p.y / 100 + 567 - l['y']
                t += ' | dentro do predio: %.1f m alem da porta' % (dy * math.cos(l['ang']) - dx * math.sin(l['ang']) + 5.5)
            if c[0] == 'loja': t += ' | fregues parado (quem, x, y, olha x, olha y): %s' % sorted(e.get('fr', ()))
            diz(t)
            unreal.SystemLibrary.execute_console_command(e['w'], 'shot showui'); e['t2'] = n; return
        if c and n - e['t2'] < .7: return
        e['i'] += 1; e['meio'] = e['fim'] = None; e['dts'] = []; e['t'] = n
        if e['i'] >= len(CENAS):
            diz('FIM'); unreal.unregister_slate_post_tick_callback(h); unreal.SystemLibrary.execute_console_command(e['w'], 'quit'); return
        c = CENAS[e['i']]
        if c[1] in ('segue', 'fixa'): return
        if c[1] is None: e['yaw'] = math.radians(e['pc'].get_control_rotation().yaw); return
        v = lambda z: unreal.Vector((c[1] - 1008) * 100, (c[2] - 567) * 100, z)
        z = min((l['z'] for l in L['locais'] if math.dist((l['x'], l['y']), c[1:3]) < 14), default=None)
        r = unreal.SystemLibrary.line_trace_single(e['w'], v(9000 if z is None else z * 100 + 300), v(-3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        e['p'].set_actor_location(v((r.to_tuple()[4].z if r else 3000) + 110), False, True)
        e['yaw'] = math.radians(c[3]); e['pc'].set_control_rotation(unreal.Rotator(0, -10, c[3]))
    except Exception:
        import traceback
        diz('ERRO', traceback.format_exc()); unreal.unregister_slate_post_tick_callback(h); unreal.SystemLibrary.execute_console_command(None, 'quit')


h = unreal.register_slate_post_tick_callback(tick)
