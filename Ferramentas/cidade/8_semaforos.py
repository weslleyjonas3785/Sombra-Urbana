# -*- coding: utf-8 -*-
"""CIDADE 8b (rodar.ps1 cidade/8_semaforos.py -Editor): poe os semaforos nos cruzamentos de semaforos.json (8_semaforos_plano.py), diz ao BP_Mundo onde cada rota para e grava farois e lanternas em cada carro (modelos/8_farois.py).
Ciclo de 28 s: verde 11, amarelo 2, vermelho 15. A fase e so conta de tempo: hora do jogo + SinFase. A mesma conta esta no material M_Sinal e em viatura.bp (Sinal). Rode de novo depois de 3_povoar.py ou 3_becos.py. SO_MAT=1 so cria os materiais (antes da primeira compilacao)."""
import json, math, os, sys, time, unreal
if not globals().get('_PRONTO'):      # espera 4 s: logo depois de abrir o mapa ainda nao ha colisao
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='semaforos'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit

A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); MAPA = A + '/../mapa'; sys.path.insert(0, MAPA)
import malha
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
L = json.load(open(MAPA + '/layout.json', encoding='utf-8')); C = json.load(open(A + '/semaforos.json')); FA = json.load(open(A + '/../modelos/pronto/farois.json')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda yaw: unreal.Rotator(0, 0, yaw); P = '/Game/Mapa/Sinais'; W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
if not E.does_directory_exist(P): E.make_directory(P)


# ------------------------------------------------ material das lentes: acende sozinho pela hora do jogo
def material(n, emissivo):
    c = P + '/' + n; m = E.load_asset(c) if E.does_asset_exist(c) else AT.create_asset(n, P, unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m); ex = lambda k, x, y, **a: [e := ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + k), x, y), [e.set_editor_property(q, v) for q, v in a.items()]][0]
    emissivo(m, ex); r = ex('Constant', -200, 300, r=.35); ML.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    for u in ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'):
        try: ML.set_material_usage(m, getattr(unreal.MaterialUsage, u))
        except Exception as e: log('uso', u, e)
    ML.recompile_material(m); E.save_loaded_asset(m, False); return m


def lente(m, ex):
    cor = ex('VectorParameter', -900, 0, parameter_name='Cor', default_value=unreal.LinearColor(1, 0, 0, 1)); fase = ex('ScalarParameter', -900, 220, parameter_name='Fase', default_value=0.0); de = ex('ScalarParameter', -900, 320, parameter_name='De', default_value=0.0); ate = ex('ScalarParameter', -900, 420, parameter_name='Ate', default_value=11.0); t = ex('Time', -900, 520)
    c = ex('Custom', -500, 100, code='float f = fmod(T + Fase, 28.0); float on = (f >= De && f < Ate) ? 1.0 : 0.0; return Cor.rgb * lerp(0.03, 9.0, on);', output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description='lente'); l = []
    for k in ('T', 'Fase', 'De', 'Ate', 'Cor'): q = unreal.CustomInput(); q.set_editor_property('input_name', k); l.append(q)
    c.set_editor_property('inputs', l)
    for k, e in zip(('T', 'Fase', 'De', 'Ate', 'Cor'), (t, fase, de, ate, cor)): assert ML.connect_material_expressions(e, '', c, k), k
    ML.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR); b = ex('Constant', -200, 200, r=.02); ML.connect_material_property(b, '', unreal.MaterialProperty.MP_BASE_COLOR)


def brilho(cor):
    def f(m, ex): c = ex('Constant3Vector', -400, 0, constant=unreal.LinearColor(*cor, 1)); ML.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    return f


ms = material('M_Sinal', lente); material('M_FarolB', brilho((14, 12.6, 10))); material('M_FarolV', brilho((5, .05, .03)))
if os.environ.get('SO_MAT') == '1': log('materiais ok'); raise SystemExit


def inst(n, **k):
    c = P + '/' + n; mi = E.load_asset(c) if E.does_asset_exist(c) else AT.create_asset(n, P, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(mi, ms); ML.set_material_instance_vector_parameter_value(mi, 'Cor', unreal.LinearColor(*k.pop('cor'), 1))
    for q, v in k.items(): ML.set_material_instance_scalar_parameter_value(mi, q, float(v))
    ML.update_material_instance(mi); E.save_loaded_asset(mi, False); return mi


LEN = dict(r=((1, .02, .01), 13, 28), a=((1, .45, .02), 11, 13), v=((.02, 1, .25), 0, 11)); MI = {(n, f): inst('MI_sinal_%s_%d' % (n, f), cor=c, De=a, Ate=b, Fase=f) for n, (c, a, b) in LEN.items() for f in (0, 7, 14, 21)}


# ------------------------------------------------ o poste: +x = de onde vem o carro; o braco sai para +y, por cima da pista
def caixa_luz(M, x, y, z):
    M.caixa(x, y, z, .26, .38, 1.12, 'escuro', fundo=True)
    for k, n in enumerate(('sinal_v', 'sinal_a', 'sinal_r')):
        cz = z + .2 + .36 * k; pts = [(x + .15, y + .135 * math.cos(q * math.pi / 8), cz + .135 * math.sin(q * math.pi / 8)) for q in range(16)]; M.face(pts, n, (1, 0, 0)); M.caixa(x + .2, y, cz + .14, .16, .3, .025, 'escuro', fundo=True)


S = malha.Malha(); S.cilindro(0, 0, -.6, .16, .85, 'escuro', 10); S.cilindro(0, 0, .2, .085, 5.6, 'escuro', 10, .06); S.viga((0, 0, 5.65), (0, 3.6, 5.95), .09, 'escuro'); caixa_luz(S, 0, 3.6, 4.85); caixa_luz(S, .2, 0, 2.5)
mat = lambda n: MI[n[6:], 0] if n.startswith('sinal_') else E.load_asset('/Game/Mapa/Materiais/MI_' + n); sm = malha.salvar(S, P + '/SM_semaforo', mat, nanite=False); slot = {str(s.material_slot_name): i for i, s in enumerate(sm.static_materials)}; log('poste', slot)

for a in AS.get_all_level_actors():
    if str(a.get_folder_path()) == 'Semaforos': AS.destroy_actor(a)
at = AS.get_all_level_actors(); ig = [a for a in at if a.get_class().get_name().startswith(('BP_Carro', 'BP_Pedestre', 'BP_Policial'))]
plantas = [c.get_instance_transform(i, True) for a in at for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent) if c.static_mesh and 'arv_' in c.static_mesh.get_name() for i in range(c.get_instance_count())]; plantas = [(t[-1] if isinstance(t, tuple) else t).translation for t in plantas]; plantas = [(p.x / 100 + OX, p.y / 100 + OY) for p in plantas]


def raio(x, y):
    h = unreal.SystemLibrary.line_trace_single(W, V(x, y, 60), V(x, y, -5), CH, True, ig, unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t = h.to_tuple(); return (t[9].get_actor_label() if t[9] else '?'), t[4].z / 100


TR = {0: [], 7: [], 14: [], 21: []}; sem = 0; onde = []
for i, c in enumerate(C):
    c['off'] = 7 * (i % 4)
    for b in c['bracos']:
        a = math.radians(b['g']); f = (c['off'] + 14 * b['grupo']) % 28; ok = None
        for ao, la in ((11, .7), (12, .7), (11, 1.2), (13, .7), (12, 1.3), (10, 1.0), (14, 1.0), (13, 1.8), (11, 2.2), (9, 1.2), (15, .8), (16, 1.2), (12, 2.8), (9, 2.4), (18, 1.0), (8, 2.0), (14, 2.6), (20, 1.2), (10, 3.2)):
            y = -(b['larg'] / 2 + la); x, yy = c['p'][0] + ao * math.cos(a) - y * math.sin(a), c['p'][1] + ao * math.sin(a) + y * math.cos(a); h = raio(x, yy)
            if not h or not h[0].startswith(('Calc', 'Passeio', 'Terreno')) or any(math.dist((x, yy), p[:2]) < 1.3 for p in L['postes']) or any(math.dist((x, yy), p) < 1.6 for p in plantas): continue
            ok = (x, yy, h[1]); break
        if not ok: sem += 1; log('  sem lugar', [round(v) for v in c['p']], round(b['g']), 'chao', h and h[0], 'parada nele', sum(q['braco'] == c['bracos'].index(b) for q in c['paradas'])); continue
        TR[f].append(unreal.Transform(V(*ok), R(b['g']), unreal.Vector(1, 1, 1))); onde.append([round(v, 2) for v in ok] + [round(b['g'], 1), f])
SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for f, tr in TR.items():
    a = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), R(0), False); a.set_actor_label('Semaforos fase %d' % f); a.set_folder_path('Semaforos'); p = unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(a)[0]); p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent); SO.add_new_subobject(p); c = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    c.set_static_mesh(sm); c.set_collision_profile_name('BlockAll'); c.set_cull_distances(22000, 26000); c.add_instances(tr, False, True)
    for n in 'rav': c.set_material(slot['sinal_' + n], MI[n, f])
log('semaforos', sum(map(len, TR.values())), 'sem lugar', sem); json.dump(onde, open(A + '/../testes/semaforos_postes.json', 'w'))

# ------------------------------------------------ onde cada rota para
rotas = {a.get_actor_label(): a for a in at if a.get_actor_label().startswith('RotaCarro_')}; mundo = next(a for a in at if a.get_actor_label() == 'Mundo'); ro, di, fa = [], [], []
for c in C:
    for q in c['paradas']:
        r = rotas.get('RotaCarro_%03d' % q['rota'])
        if not r: continue
        s = r.get_component_by_class(unreal.SplineComponent); p = s.find_location_closest_to_world_location(V(q['x'], q['y'], r.get_actor_location().z / 100), unreal.SplineCoordinateSpace.WORLD); ro.append(r); di.append(s.get_distance_along_spline_at_location(p, unreal.SplineCoordinateSpace.WORLD)); fa.append(float((c['off'] + 14 * q['grupo']) % 28))
for k, v in dict(SinRota=ro, SinDist=di, SinFase=fa).items(): mundo.set_editor_property(k, v)
log('paradas', len(ro))

# ------------------------------------------------ farois e lanternas; de noite so um terco dos carros comuns
n = civ = 0
for a in at:
    if not a.get_class().get_name().startswith('BP_Carro'): continue
    f = FA.get(str(a.get_editor_property('Modelo')))
    if not f: log('sem farol', a.get_editor_property('Modelo')); continue
    q = {x.get_name(): x for x in a.get_components_by_class(unreal.SceneComponent)}; a.modify(); (fx, fy, fz), (tx, ty, tz) = f['F'], f['T']
    for k, p in (('Fa1', (fx, -fy, fz)), ('Fa2', (fx, fy, fz)), ('La1', (tx, -ty, tz)), ('La2', (tx, ty, tz)), ('Farol', (fx + 12, 0, fz))): q[k].set_relative_location(unreal.Vector(*p), False, False)
    if a.get_actor_label().startswith('Carro_'): a.set_editor_property('Coruja', civ % 3 == 0); civ += 1
    n += 1
log('carros com farol', n, 'comuns', civ, 'na rua de noite', (civ + 2) // 3)
unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'); log('semaforos ok')
