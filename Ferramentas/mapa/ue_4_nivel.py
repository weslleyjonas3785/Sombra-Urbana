# -*- coding: utf-8 -*-
"""Passo 5 (dentro da Unreal): monta o nivel /Game/Mapa/Ilhas com tudo no lugar.
ATENCAO: recria o nivel do zero. O que for mexido a mao em 'Ilhas' se perde se rodar de novo."""
import json, math, os, sys, time, random
import unreal
AQUI = os.path.dirname(os.path.abspath(__file__))
random.seed(3)
E = unreal.EditorAssetLibrary
L = json.load(open(os.path.join(AQUI, 'layout.json'), encoding='utf-8'))
OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(str(x) for x in a))
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/PCGBiomeSample', '/Engine/EngineSky', '/Game'], True)
NIVEL = '/Game/Mapa/Ilhas'
mundo = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
_c = {}


sys.path.insert(0, AQUI); import escala      # tamanho de cada predio (f) e a conta que leva a planta para o tamanho real

def A(p):
    if p not in _c:
        _c[p] = unreal.load_asset(p)
        assert _c[p], p
    return _c[p]


mat = lambda n: A('/Game/Mapa/Materiais/' + (n if n.startswith('M_') else 'MI_' + n))
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100)
R = lambda yaw: unreal.Rotator(0, 0, yaw)        # (roll, pitch, yaw)


def por(malha, x, y, z, ang, nome, pasta, esc=1.0):
    a = AS.spawn_actor_from_class(unreal.StaticMeshActor, V(x, y, z), R(math.degrees(ang)), False)
    c = a.static_mesh_component
    c.set_static_mesh(malha)
    if esc != 1.0: a.set_actor_scale3d(unreal.Vector(esc, esc, esc))
    a.set_actor_label(nome)
    a.set_folder_path(pasta)
    return a


def troca(a, slot, material):
    c = a.static_mesh_component
    i = c.get_material_index(slot)
    if i >= 0: c.set_material(i, material)


def texto(s, x, y, z, yaw, tam, cor, nome, pasta):
    a = AS.spawn_actor_from_class(unreal.TextRenderActor, V(x, y, z), R(yaw), False)
    t = a.text_render
    t.set_text(s)
    t.set_world_size(tam)
    t.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    t.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    t.set_text_render_color(unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255))
    t.set_editor_property('cast_shadow', False)
    a.set_actor_label(nome)
    a.set_folder_path(pasta)
    return a


def instancias(nome, malha, trs, pasta, colisao=True, sombra=True, corte=0):
    a = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), R(0), False)
    h = SO.k2_gather_subobject_data_for_instance(a)[0]
    p = unreal.AddNewSubobjectParams()
    p.set_editor_property('parent_handle', h)
    p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent)
    novo, erro = SO.add_new_subobject(p)
    c = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    assert c, 'HISM: %s' % erro
    c.set_static_mesh(malha)
    c.set_editor_property('cast_shadow', sombra)
    if corte: c.set_cull_distances(int(corte * .8), corte)
    c.set_collision_profile_name('BlockAll' if colisao else 'NoCollision')
    c.add_instances(trs, False, True)
    a.set_actor_label(nome)
    a.set_folder_path(pasta)
    return c


def T(x, y, z, yaw, e=1.0): return unreal.Transform(V(x, y, z), R(yaw), unreal.Vector(e, e, e))


# ------------------------------------------------------------------ ceu e luz
sol = AS.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 30000), unreal.Rotator(0, -47, 38), False)
s = sol.light_component
s.set_mobility(unreal.ComponentMobility.MOVABLE)
for k, v in dict(intensity=9.0, atmosphere_sun_light=True, dynamic_shadow_distance_movable_light=60000.0, light_source_angle=.6).items(): s.set_editor_property(k, v)
at = AS.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0), R(0), False)
cl = AS.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 20000), R(0), False)
cl.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
cl.light_component.set_editor_property('real_time_capture', True)
nv = AS.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector(0, 0, 0), R(0), False)
nev = AS.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0), R(0), False)
nc = nev.get_component_by_class(unreal.ExponentialHeightFogComponent)
nc.set_editor_property('fog_density', .012); nc.set_editor_property('fog_height_falloff', .03); nc.set_editor_property('start_distance', 30000.0); nc.set_editor_property('fog_max_opacity', .96)
at.get_component_by_class(unreal.SkyAtmosphereComponent).set_editor_property('aerial_pespective_view_distance_scale', .35)
pp = AS.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), R(0), False)
pp.set_editor_property('unbound', True)
st = pp.get_editor_property('settings')
for k, v in dict(auto_exposure_min_brightness=0.5, auto_exposure_max_brightness=3.5, auto_exposure_bias=.6, bloom_intensity=.35, vignette_intensity=.25, motion_blur_amount=.15).items():
    st.set_editor_property('override_' + k, True); st.set_editor_property(k, v)
pp.set_editor_property('settings', st)
for a, n in ((sol, 'Sol'), (at, 'Atmosfera'), (cl, 'LuzDoCeu'), (nv, 'Nuvens'), (nev, 'Neblina'), (pp, 'PosProcesso')):
    a.set_actor_label(n); a.set_folder_path('Ceu')

# ------------------------------------------------------------------ mundo
PECAS = set(json.load(open(os.path.join(AQUI, 'mundo_pecas.json')))); VELHAS = []      # escrita por ue_3_mundo.py
for p in sorted(E.list_assets('/Game/Mapa/Mundo', False)):
    if p.split('.')[0] not in PECAS: VELHAS.append(p.split('.')[0]); continue
    n = p.split('.')[-1][3:]
    pasta = 'Mundo/' + n.split('_')[0]
    a = por(A(p.split('.')[0]), OX, OY, 0, 0, n, pasta)
    if n.startswith(('Mar', 'Lago', 'Faixas')):
        a.static_mesh_component.set_collision_profile_name('NoCollision')
        a.static_mesh_component.set_editor_property('cast_shadow', False)
log('mundo no lugar; pecas', len(PECAS), 'da cidade antiga', len(VELHAS))

# ------------------------------------------------------------------ construcoes
nomeb = {b['id']: b['nome'] for b in L['bairros']}
toldos = ['toldo', 'toldo_generico', 'toldo_carro', 'toldo_restaurante', 'toldo_surf', 'toldo_oficina']
cont = {}
for p in L['predios']:
    b = nomeb.get(p['bairro'], 'Orla')
    k = (b, p['tipo'])
    cont[k] = cont.get(k, 0) + 1
    a = por(A('/Game/Mapa/Modelos/SM_' + p['tipo']), p['x'], p['y'], p['z'], p['ang'], '%s_%s_%03d' % (p['tipo'], b.replace(' ', ''), cont[k]), 'Bairros/%s/Construcoes' % b)
    if p.get('f', 1.0) != 1.0: a.set_actor_scale3d(unreal.Vector(p['f'], p['f'], escala.fz(p)))
    troca(a, 'parede', mat('parede_%d' % p['cor']))
    troca(a, 'toldo', mat(toldos[p['cor']]))
log('construcoes', len(L['predios']))
for i, l in enumerate(L['locais']):
    b = nomeb.get(l['bairro'], 'Orla')
    pasta = 'Bairros/%s/Locais' % b
    a = por(A('/Game/Mapa/Modelos/SM_' + l['tipo']), *escala.centro(l), l['z'], l['ang'], '%s - %s' % (l['nome'], b), pasta)
    a.tags = ['Local', l['tema']]; escala.cresce(a, l)
    troca(a, 'parede', mat('parede_%d' % dict(depart=0, loterica=1, imob=3).get(l['tema'], i % 6)))
    tm = '/Game/Mapa/Materiais/MI_toldo_' + l['tema']
    if E.does_asset_exist(tm): troca(a, 'toldo', A(tm))
    elif l['tema'] in ('depart', 'loterica', 'imob'): troca(a, 'toldo', mat(dict(depart='toldo', loterica='toldo_generico', imob='toldo_surf')[l['tema']]))
    ca, sa = math.cos(l['ang']), math.sin(l['ang'])
    fy, z, tam = dict(loja=(-5.85, 4.42, 100), banco=(-8.35, 9.92, 66), hospital=(-9.95, 3.7, 80), posto=(-7.62, 5.45, 48), concessionaria=(-5.76, 6.25, 105), hotel=(-10.95, 4.0, 70), fabrica=(-13.4, 7.6, 170), marina=(-2.32, 3.15, 62)).get(l['tipo'], (None, 0, 0))
    if l['tipo'] == 'loja' and len(l['nome']) > 13: tam = 66
    if fy is not None:
        fy = escala.ida(l, 0, fy)[1]
        px = {'marina': -2, 'concessionaria': -2, 'fabrica': 4}.get(l['tipo'], 0)
        texto(l['nome'], l['x'] + px * ca - fy * sa, l['y'] + px * sa + fy * ca, l['z'] + z, math.degrees(l['ang']) - 90, tam, (20, 20, 22) if l['tipo'] == 'banco' else (255, 246, 225), 'Placa ' + l['nome'], pasta)
    if l['tipo'] == 'loja':
        lz = AS.spawn_actor_from_class(unreal.PointLight, V(*escala.centro(l), l['z'] + 3.5 + escala.SOBE), R(0), False)
        lc = lz.point_light_component
        lc.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=45.0, attenuation_radius=1300.0, source_length=300.0, cast_shadows=False, max_draw_distance=9000.0, max_distance_fade_range=1500.0, light_color=unreal.Color(r=255, g=236, b=205, a=255)).items(): lc.set_editor_property(k, v)
        lz.set_actor_label('Luz ' + l['nome']); lz.set_folder_path(pasta)
    if l['tema'] == 'casa':
        fr = -8.5
        ini = AS.spawn_actor_from_class(unreal.PlayerStart, V(l['x'] - fr * sa, l['y'] + fr * ca, l['z'] + 1.3), R(math.degrees(l['ang']) - 90), False)
        ini.set_actor_label('InicioDoJogador')
    if l['tema'] == 'carro':
        for k, x in enumerate((-8, 0)):
            c = T(l['x'] + x * ca + 3.6 * sa, l['y'] + x * sa - 3.6 * ca, l['z'] + .3, math.degrees(l['ang']) + 25)
            L.setdefault('vitrine', []).append(c)
log('locais', len(L['locais']))

# ------------------------------------------------------------------ marcos
S = lambda n: A('/Game/Mapa/Modelos/SM_' + n)
f = L.get('farol')
if f: por(S('farol'), f[0], f[1], f[2], math.pi, 'Farol', 'Marcos')
r = L['rotatorias'][0]
por(S('monumento'), *r['c'], r['z'], 0, 'Monumento da Praca', 'Marcos')
for i, (x, y, z, a) in enumerate(L['guindastes']): por(S('guindaste'), x, y, z if y > 100 else 3.9, math.radians(a), 'Guindaste_%d' % i, 'Marcos/Porto')
por(S('navio'), 1904, 40, 0, math.radians(175), 'Navio_1', 'Marcos/Porto')
por(S('navio'), 1696, 1104, 0, math.radians(92), 'Navio_2', 'Marcos/Porto')
bs = [(20, 348, 80), (56, 330, 100), (110, 384, 75), (1460, 1026, 92), (1484, 1062, 88), (1532, 1032, 95), (1574, 1044, 85), (1628, 66, 20), (1664, 1020, 92), (1712, 1044, 95), (1790, 1026, 88), (1826, 1056, 80), (1952, 174, 10), (1982, 222, 5)]      # agua funda ao lado dos pieres
instancias('Barcos', S('barco'), [T(x, y, 0, a) for x, y, a in bs], 'Marcos')
l = L['lagos'][0]
instancias('BarcosDoLago', S('barco'), [T(l['c'][0] + 14, l['c'][1] + 8, l['z'], 30), T(l['c'][0] - 8, l['c'][1] - 6, l['z'], 140)], 'Marcos')
pq, bc = L['parque'], []
for i in range(10):
    a = 2 * math.pi * i / 10
    bc.append((pq['c'][0] + pq['r'][0] * .55 * math.cos(a), pq['c'][1] + pq['r'][1] * .55 * math.sin(a), a))
# letreiros de entrada dos bairros
cores = dict(amarelo='amarelo', vermelho='vermelho', azul='azul_claro')
for b in L['bairros']:
    q = min(L['postes'], key=lambda p: math.dist(p[:2], b['rot']))
    t = texto(b['nome'].upper(), b['rot'][0], b['rot'][1], q[2] + 26, 0, 900, dict(amarelo=(255, 205, 30), vermelho=(255, 60, 50), azul=(70, 150, 255))[b['cor']], 'Nome ' + b['nome'], 'Bairros/' + b['nome'])
    t.set_actor_rotation(unreal.Rotator(0, 90, -90), False)
    t.set_actor_hidden_in_game(True)         # visivel so no editor, visto de cima
    m = AS.spawn_actor_from_class(unreal.TargetPoint, V(b['rot'][0], b['rot'][1], q[2] + 1), R(0), False)
    m.set_actor_label('Centro ' + b['nome']); m.set_folder_path('Bairros/' + b['nome']); m.tags = ['Bairro']

# ------------------------------------------------------------------ natureza e rua
PCG = '/Game/Mapa/Pedra/'  # copia da pedra do PCGBiomeSample (ue_5_pedra.py)
# pedras: encolhe ou tira as que invadiriam rua, ponte ou construcao
rocha = A(PCG + 'PCG_Boulder_01')
bb = rocha.get_bounding_box()
raio = max(math.hypot(x, y) for x in (bb.min.x, bb.max.x) for y in (bb.min.y, bb.max.y)) / 100 * .85
segs = [(a, b, r['larg'] / 2 + L['calcada']) for r in L['ruas'] for a, b in zip(r['p'], r['p'][1:])] + [(p['a'], p['b'], 11.0) for p in L['pontes']] + [(p['a'], p['b'], p['larg'] / 2) for p in L['pieres']]


def folga(x, y, predios=True):
    m = 99.0
    for a, b, l in segs:
        if abs(x - (a[0] + b[0]) / 2) > abs(a[0] - b[0]) / 2 + 30 or abs(y - (a[1] + b[1]) / 2) > abs(a[1] - b[1]) / 2 + 30: continue
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / max(1e-6, dx * dx + dy * dy)))
        m = min(m, math.dist((x, y), (a[0] + dx * t, a[1] + dy * t)) - l)
    for q in (L['predios'] + L['locais']) if predios else ():
        if abs(q['x'] - x) < 40 and abs(q['y'] - y) < 40: m = min(m, math.dist((x, y), (q['x'], q['y'])) - math.hypot(*L['tam_predios'][q['tipo']]) * q.get('f', 1.0) / 2)
    return m


arv = {0: ('Arvore_A', S('arvore_1'), 1.0), 1: ('Arvore_B', S('arvore_2'), 1.0), 2: ('Pinheiro', S('pinheiro'), 1.0), 3: ('Coqueiro', S('coqueiro'), 1.0), 4: ('Arbusto', S('arbusto'), 1.0)}
for k, (n, sm, e) in arv.items():
    trs = [T(x, y, z - .1, random.uniform(0, 360), e * es) for x, y, z, t, es in L['arvores'] if t == k and folga(x, y, False) > .5]
    if trs: instancias(n, sm, trs, 'Natureza')
    log(n, len(trs))
pd, fora_p = [], 0
for x, y, z, e, g in L['pedras']:
    e2 = min(e, (folga(x, y) - .4) / raio)
    if e2 < .3: fora_p += 1
    else: pd.append(T(x, y, z - .35 * e2, g, e2))
log('pedras', len(pd), 'retiradas', fora_p, 'raio %.1f' % raio)
instancias('Pedras', rocha, pd, 'Natureza')


def na_porta(x, y):
    for q in L['locais']:
        dx, dy = x - q['x'], y - q['y']
        ca, sa = math.cos(q['ang']), math.sin(q['ang'])
        if q['tipo'] == 'loja' and abs(dx * ca + dy * sa) < 1.6 and -13 < -dx * sa + dy * ca < 0: return True
    return False


instancias('Postes', S('poste'), [T(x, y, z + .05, math.degrees(a)) for x, y, z, a in L['postes'] if not na_porta(x, y)], 'Rua')
zp = min(L['postes'], key=lambda p: math.dist(p[:2], pq['c']))[2]
instancias('BancosDoParque', S('banco_praca'), [T(x, y, zp, math.degrees(a) + 90) for x, y, a in bc], 'Rua')
for q in ('SportsCar/Materials/M_SportsCar_Lights', 'SportsCar/Materials/M_SportsCar_Wheel', 'SportsCar/Materials/M_SportsCarBase', 'SportsCar/Materials/M_SportsCarChasis', 'OffroadCar/Materials/M_OffroadCar_Wheel'):
    mm = A('/Game/Vehicles/' + q).get_base_material()
    if not mm.get_editor_property('used_with_instanced_static_meshes'):
        mm.set_editor_property('used_with_instanced_static_meshes', True)
        unreal.MaterialEditingLibrary.recompile_material(mm)
        E.save_loaded_asset(mm, False)
# carros parados: carroceria + rodas (assets do template de veiculos da Epic)
VE = '/Game/Vehicles/'
esp, jip = [], []
for x, y, z, a, k, c in L['carros']: (jip if k else esp).append(T(x, y, z + .03, math.degrees(a)))
esp += L.get('vitrine', [])


def comp(rel, base): return rel.multiply(base)


rel = lambda x, y, z, yaw=0: unreal.Transform(unreal.Vector(x, y, z), R(yaw), unreal.Vector(1, 1, 1))
# os carros parados sao criados por Ferramentas/cidade/3_povoar.py (rode depois deste)
log('carros', len(esp), len(jip))

unreal.EditorLoadingAndSavingUtils.save_map(mundo, NIVEL)
log('nivel salvo, atores:', len(AS.get_all_level_actors()))
# pecas da cidade antiga (ruas, calcadas, terreno): fora do nivel novo, saem tambem da pasta
for v in VELHAS:
    if v.startswith('/Game/Mapa/Mundo/SM_'): E.delete_asset(v)
log('pecas antigas apagadas', len(VELHAS))
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
