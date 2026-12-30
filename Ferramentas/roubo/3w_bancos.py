# -*- coding: utf-8 -*-
"""ROUBO 3w (rodar.ps1 roubo/3w_bancos.py -Editor; pode repetir): bancos para sentar. Usa os bancos do parque e poe outros na beira das calcadas (so onde ha espaco, longe de porta e da rua).
Cada lugar e um TargetPoint com a marca Assento (onde fica o corpo; a frente do ponto e para onde a pessoa olha). Quem senta: pessoa.bp (QuerSentar, Sentado); a lista fica em jogador.bp (AsP, AsF, AsUso)."""
import json, math, os, random, sys, time, unreal
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='bancos'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc()); unreal.log('MAPA ERRO ' + traceback.format_exc().replace('\n', ' | '))
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
A0 = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(A0 + '/../mapa/layout.json', encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; random.seed(25)
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
SL, CH, ND = unreal.SystemLibrary, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, unreal.DrawDebugTrace.NONE; V = unreal.Vector; PASTA = 'Bancos'; AFASTA, LADO, QUER = 6.0, 45.0, 70      # corpo a frente do meio do banco; meia distancia entre os dois lugares; quantos bancos novos
AS.destroy_actors([a for a in AS.get_all_level_actors() if a and str(a.get_folder_path()) == PASTA]); SM = unreal.load_asset('/Game/Mapa/Modelos/SM_banco_praca'); assert SM; todos = [a for a in AS.get_all_level_actors() if a]


def chao(x, y, z):
    h = SL.line_trace_single(W, V(x, y, z + 120), V(x, y, z - 120), CH, True, [], ND, True); return h.to_tuple()[4].z if h else None


def lugares(p, g):      # p = meio do banco no chao; g = giro dele. A frente do modelo e -Y
    fx, fy = math.sin(math.radians(g)), -math.cos(math.radians(g)); n = 0
    for s in (-1, 1):
        q = V(p.x + fx * AFASTA - fy * LADO * s, p.y + fy * AFASTA + fx * LADO * s, p.z); z = chao(q.x + fx * 45, q.y + fy * 45, p.z)
        if z is None or abs(z - p.z) > 12: continue
        a = AS.spawn_actor_from_class(unreal.TargetPoint, V(q.x, q.y, z), unreal.Rotator(0, 0, math.degrees(math.atan2(fy, fx))), False); a.tags = ['Assento']; a.set_actor_label('Assento'); a.set_folder_path(PASTA); n += 1
    return n


ja, n = [], 0
for a in todos:
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if c.static_mesh == SM:
            for i in range(c.get_instance_count()): t = c.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t; p = t.translation; ja.append(p); n += lugares(p, t.rotation.rotator().yaw)
log('bancos do parque', len(ja), 'lugares', n)
portas = [a.get_actor_location() for a in todos if a.get_class().get_name() == 'BP_Coisa_C']; RU = [(r['larg'] / 2, [(q[0], q[1]) for q in r['p']]) for r in L['ruas']]


def rua(x, y):      # metros ate a beira da rua mais perto
    x, y = x / 100 + OX, y / 100 + OY; m = 99
    for l, P in RU:
        for (a, b), (c, d) in zip(P, P[1:]):
            if min(a, c) - 25 > x or max(a, c) + 25 < x or min(b, d) - 25 > y or max(b, d) + 25 < y: continue
            k = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2 + 1e-9))); m = min(m, math.hypot(x - a - (c - a) * k, y - b - (d - b) * k) - l)
    return m


cand = []
for a in todos:
    if not a.actor_has_tag('RotaPedestre'): continue
    s = a.get_component_by_class(unreal.SplineComponent); c = s.get_spline_length(); d = random.uniform(0, 1500)
    while d < c: cand.append((s, d)); d += 1500
random.shuffle(cand); novos, porque = [], {}; nao = lambda k: porque.__setitem__(k, porque.get(k, 0) + 1); WS = unreal.SplineCoordinateSpace.WORLD
for s, d in cand:
    if len(novos) >= QUER: break
    p, r = s.get_location_at_distance_along_spline(d, WS), s.get_right_vector_at_distance_along_spline(d, WS)
    if any((p - q).length() < 5500 for q in ja): nao('perto de outro'); continue
    if any((p - q).length() < 700 for q in portas): nao('porta'); continue
    k = 1 if rua(p.x + r.x * 200, p.y + r.y * 200) > rua(p.x - r.x * 200, p.y - r.y * 200) else -1; ok = None
    for f in (175, 150, 130):
        q = V(p.x + r.x * k * f, p.y + r.y * k * f, p.z); g = math.degrees(math.atan2(-r.x * k * -1, -r.y * k * -1)); fx, fy = -r.x * k, -r.y * k; g = math.degrees(math.atan2(fx, -fy)); zs = [chao(q.x + fx * i - fy * j, q.y + fy * i + fx * j, p.z) for i in (-25, 0, 50) for j in (-100, 0, 100)]
        if None in zs or max(zs) - min(zs) > 7: continue
        q.z = sum(zs) / len(zs)
        if rua(q.x, q.y) < 1.6: continue
        if SL.box_trace_single(W, q + V(0, 0, 75), q + V(0, 0, 80), V(125, 45, 55), unreal.Rotator(0, 0, g), CH, False, [], ND, True): continue
        ok = q; break
    if ok is None: nao('sem espaco'); continue
    b = AS.spawn_actor_from_class(unreal.StaticMeshActor, ok, unreal.Rotator(0, 0, g), False); b.static_mesh_component.set_static_mesh(SM); b.set_actor_label('Banco %02d' % len(novos)); b.set_folder_path(PASTA); b.static_mesh_component.set_editor_property('ld_max_draw_distance', 15000.0); ja.append(ok); novos.append(ok); n += lugares(ok, g)
log('bancos novos', len(novos), 'lugares', n, 'recusados', porque)
unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'); log('bancos prontos')