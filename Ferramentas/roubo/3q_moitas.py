# -*- coding: utf-8 -*-
"""ROUBO 3q (rodar.ps1 roubo/3q_moitas.py -Editor; depois de 3_becos.py): moitas para se esconder. Apaga e refaz so 'Moitas' (e a pasta antiga 'Becos/Moitas').
Em volta do banco e das lotericas nao fica planta nenhuma que sirva de esconderijo (LIMPO metros); os esconderijos do assalto ficam num anel longe (ANEL). Vale para qualquer lugar cujo tema esteja em ALVO."""
import json, math, os, random, sys, time
import unreal
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='moitas'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
LIMPO = dict(banco=90.0, loterica=35.0); ALVO = tuple(LIMPO); ANEL, N_ANEL = (95.0, 160.0), 10; TOTAL, POR_LUGAR = 230, 4
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A0), 'cidade')); import relevo as r
random.seed(18); E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = r.L; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) in ('Moitas', 'Becos/Moitas')]); V = lambda x, y, z: unreal.Vector((x - r.OX) * 100, (y - r.OY) * 100, z * 100)
CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); MOITA = E.load_asset('/Game/Mapa/Arvores/arv_moita/SM_arv_moita'); assert MOITA; alvos = [l for l in L['locais'] if l['tema'] in ALVO]; feitas = []
perto = lambda x, y: any(math.dist((x, y), (l['x'], l['y'])) < LIMPO[l['tema']] for l in alvos)

# plantas baixas do cenario perto do banco e da loterica
n = 0
for a in AS.get_all_level_actors():
    for h in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m = h.static_mesh
        if not m or not any(q in m.get_name().lower() for q in ('moita', 'arbusto')): continue
        ids = []
        for i in range(h.get_instance_count()):
            t = h.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t
            if perto(t.translation.x / 100 + r.OX, t.translation.y / 100 + r.OY): ids.append(i)
        if ids: a.modify(); h.modify(); h.remove_instances(ids); n += len(ids)
log('plantas baixas tiradas de perto do banco e das lotericas', n)


def raio(x, y):
    h = unreal.SystemLibrary.line_trace_single(mundo, V(x, y, 60), V(x, y, -3), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t = h.to_tuple(); return (t[9].get_actor_label() if t[9] else '?'), t[4].z / 100


def moita(x, y):
    if perto(x, y) or any(math.dist((x, y), q) < 9 for q in feitas) or r.dist_rua(x, y) < r.CALC + 1.2: return False
    hs = [raio(x + a, y + c) for a, c in ((0, 0), (1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3))]
    if not all(h and h[0].startswith('Terreno') and 'Frente' not in h[0] for h in hs) or max(h[1] for h in hs) - min(h[1] for h in hs) > .6 or min(h[1] for h in hs) < .8: return False
    p = V(x, y, min(h[1] for h in hs) - .05); a = AS.spawn_actor_from_class(CO, p, unreal.Rotator(0, 0, random.uniform(0, 360)), False); a.set_actor_label('Moita %d' % len(feitas)); a.set_folder_path('Moitas'); e = random.uniform(1.12, 1.3); a.set_actor_scale3d(unreal.Vector(e, e, e))
    c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); c.set_static_mesh(MOITA); c.set_collision_profile_name('NoCollision')
    for k, w in dict(Tipo=15, Nome='Moita', Centro=p + unreal.Vector(0, 0, 15), Ativo=False, SoRoubo=False, Alcance=0.0).items(): a.set_editor_property(k, w)
    feitas.append((x, y)); return True


def em_volta(l, d0, d1, quer, tenta):
    k = 0
    for _ in range(tenta):
        if k == quer: break
        a, d = random.uniform(0, 6.283), random.uniform(d0, d1); k += moita(l['x'] + d * math.cos(a), l['y'] + d * math.sin(a))
    return k


for l in alvos: log('esconderijos longe de', l['nome'], em_volta(l, LIMPO[l['tema']] + ANEL[0] - 90, LIMPO[l['tema']] + ANEL[1] - 90, N_ANEL if l['tema'] == 'banco' else POR_LUGAR, 900))
for l in [q for q in L['locais'] if q['tema'] not in ALVO] + r.CASA_ROUBO: em_volta(l, 13, 42, POR_LUGAR, 160)
for t in random.sample(L['arvores'], min(400, len(L['arvores']))):
    if len(feitas) >= TOTAL: break
    moita(t[0] + random.uniform(-3, 3), t[1] + random.uniform(-3, 3))
log('moitas', len(feitas)); log('salvo', unreal.EditorLoadingAndSavingUtils.save_map(mundo, '/Game/Mapa/Ilhas'))