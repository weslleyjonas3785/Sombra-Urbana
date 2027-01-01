# -*- coding: utf-8 -*-
"""ROUBO 3k (rodar.ps1 roubo/3k_lojas.py -Editor): poe no mapa os lugares de NOVOS (4 lojas de departamentos, 3 lotericas, 1 imobiliaria, 3 desmanches) no lugar de casas comuns de frente para a rua.
Escreve cada lugar em mapa/layout.json (locais; os desmanches em 'desmanches') e troca o predio no nivel. Lugar que ja esta no layout nao e mexido.
Depois rode, nesta ordem: cidade/3_povoar.py, roubo/3_becos.py, 3p_lojas, 3b_caixas, 3c_assenta, 3d_banco, 3e_lanches, 3f_inicio, 3i_extras (gente, fundos, caixas, placas e mapa saem do layout)."""
import json, math, os, sys, time, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA)
import malha
if not globals().get('_PRONTO'):          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='lojas'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
# (nome, tema, perto de x, y em metros do layout)
NOVOS = [('LOJA DE DEPARTAMENTOS', 'depart', 850, 440), ('LOJA DE DEPARTAMENTOS', 'depart', 330, 640), ('LOJA DE DEPARTAMENTOS', 'depart', 1500, 420), ('LOJA DE DEPARTAMENTOS', 'depart', 1800, 640),
         ('LOTÉRICA', 'loterica', 690, 170), ('LOTÉRICA', 'loterica', 660, 830), ('LOTÉRICA', 'loterica', 1620, 620), ('IMOBILIÁRIA', 'imob', 600, 360),
         ('OFICINA CLANDESTINA', 'desmanche', 930, 620), ('OFICINA CLANDESTINA', 'desmanche', 1740, 300), ('OFICINA CLANDESTINA', 'desmanche', 1600, 860), ('OFICINA CLANDESTINA', 'desmanche', 290, 720)]
LJ = os.path.join(MAPA, 'layout.json'); L = json.load(open(LJ, encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; L.setdefault('desmanches', [])
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda g: unreal.Rotator(0, 0, g); A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p))
mat = lambda n: A('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja'}.get(n, 'MI_' + n)); PM = '/Game/Roubo/Modelos/SM_'; TR = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; nomeb = {b['id']: b['nome'] for b in L['bairros']}


def desmanche():      # patio de 15 x 11 com galpao no fundo; frente (portao aberto) em -y
    M = malha.Malha(); M.caixa(0, 0, -1.6, 15.0, 11.0, 1.68, 'concreto')
    for q in (-1, 1): M.caixa(q * 7.4, 0, .08, .12, 11.0, 2.4, 'chapa', fundo=True); M.caixa(q * 6.0, -5.44, .08, 3.0, .12, 2.4, 'chapa', fundo=True)
    M.caixa(0, 5.44, .08, 15.0, .12, 4.0, 'chapa', fundo=True); M.caixa(0, 3.2, 3.9, 15.0, 4.8, .16, 'chapa', fundo=True); M.caixa(0, .75, 3.3, 15.0, .14, .75, 'cont_laranja', fundo=True)
    for x in (-7.2, -2.4, 2.4, 7.2): M.caixa(x, .85, .08, .2, .2, 3.85, 'escuro')
    M.caixa(5.4, 4.7, .08, 3.4, .9, .9, 'madeira'); M.caixa(5.4, 5.3, 1.3, 3.2, .06, 1.2, 'porta', fundo=True)      # bancada e painel de ferramentas
    for k in range(7): M.caixa(4.1 + k * .42, 5.24, 1.5 + .08 * (k % 3), .07, .05, .6, 'cobre' if k % 2 else 'escuro', fundo=True)
    for x, y, n in ((-6.7, -4.4, 4), (-6.7, -3.6, 3), (6.7, -4.3, 5), (6.6, -3.4, 2)):      # pilhas de pneus
        for k in range(n): M.cilindro(x, y, .08 + k * .24, .36, .22, 'escuro', 14)
    for x, y, m in ((6.7, -1.6, 'vermelho'), (6.7, -.9, 'azul_claro'), (-6.8, 4.8, 'cont_azul')): M.cilindro(x, y, .08, .3, .9, m, 14)
    for q in (-1, 1): M.caixa(-4.4 + q * 1.5, 3.0, .08, .22, .22, 3.6, 'amarelo', fundo=True)      # elevador do carro
    M.caixa(-4.4, 3.0, 3.5, 3.2, .2, .18, 'amarelo', fundo=True)
    for x in (-4, 4): M.caixa(x, 3.4, 3.8, 1.8, .3, .08, 'luz', fundo=True)
    return M


malha.salvar(desmanche(), PM + 'desmanche', mat, nanite=True)
SEGS = [(a, b, r['larg'] / 2) for r in L['ruas'] for a, b in zip(r['p'], r['p'][1:])]


def dist_rua(p):
    m = 99
    for a, b, l in SEGS:
        if min(a[0], b[0]) - 60 > p[0] or max(a[0], b[0]) + 60 < p[0]: continue
        dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-6, dx * dx + dy * dy))); m = min(m, math.dist(p, (a[0] + dx * t, a[1] + dy * t)) - l)
    return m


def xy(p, x, y): c, s = math.cos(p['ang']), math.sin(p['ang']); return p['x'] + x * c - y * s, p['y'] + x * s + y * c
def inv(p, x, y): c, s = math.cos(p['ang']), math.sin(p['ang']); return (x - p['x']) * c + (y - p['y']) * s, -(x - p['x']) * s + (y - p['y']) * c
def pontos(p): w, d = [q * p.get('f', 1.0) for q in L['tam_predios'][p['tipo']]]; return [xy(p, a, b) for a in (-w / 2, 0, w / 2) for b in (-d / 2, 0, d / 2)]
T = [a for a in AS.get_all_level_actors() if a]; por_xy = {(round(a.get_actor_location().x), round(a.get_actor_location().y)): a for a in T if isinstance(a, unreal.StaticMeshActor) and not str(a.get_folder_path()).startswith('Becos')}
def ator(p): v = V(p['x'], p['y'], 0); return por_xy.get((round(v.x), round(v.y)))
def raio(x, y, z, ig):
    h = unreal.SystemLibrary.line_trace_single(W, V(x, y, z + 3), V(x, y, z - 5), TR, True, ig, unreal.DrawDebugTrace.NONE, True)
    return (h.to_tuple()[4].z / 100 - z, h.to_tuple()[9].get_actor_label() if h.to_tuple()[9] else '?') if h else None


casas = json.load(open(os.path.join(A0, 'casas.json'), encoding='utf-8')); condo = (L['condominio']['x'], L['condominio']['y']); dele = (L['delegacia']['x'], L['delegacia']['y'])
gente = [a for a in T if str(a.get_folder_path()).startswith('Cidade')]
def longe(x, y): return all(math.dist((x, y), (q['x'], q['y'])) > 44 for q in L['locais'] + casas + L['desmanches']) and not (condo[0] - 14 < x < condo[0] + 92 and abs(y - condo[1]) < 42) and math.dist((x, y), dele) > 42
tenho = [(q['tema'], q.get('pedido')) for q in L['locais'] + L['desmanches']]; feitos = 0
for nome, tema, ax, ay in NOVOS:
    ja = next((q for q in L['locais'] + L['desmanches'] if (q['tema'], q.get('pedido')) == (tema, [ax, ay])), None)
    if ja and (tema != 'desmanche' or any(q.actor_has_tag('PatioDesmanche') and (q.get_actor_location() - V(ja['x'], ja['y'], ja['z'])).length() < 300 for q in T)): log('ja existe', nome, ax, ay); continue
    if ja: p = n = ja; a, b, z, viz = ja['x'], ja['y'], 0.0, []      # o layout ja escolheu o lugar: so monta o patio
    if not ja:
        fundo = 16.6 if tema in ('depart', 'imob') else 6.2; por_que = {}
        for p in sorted((p for p in L['predios'] if p['tipo'] in ('casa_1', 'casa_2', 'casa_3', 'casa_4', 'sobrado')), key=lambda p: math.dist((p['x'], p['y']), (ax, ay)))[:170]:
            def nao(m): por_que[m] = por_que.get(m, 0) + 1
            if ator(p) is None: nao('ja tirada'); continue
            d = L['tam_predios'][p['tipo']][1]; fr = dist_rua(xy(p, 0, -d / 2)); a, b = xy(p, 0, -(fr - 5.0) - (d / 2 - 5.5)); n = dict(x=a, y=b, ang=p['ang'], z=p['z'], tipo='loja')
            if fr > 12 or not longe(a, b): nao('longe da rua ou perto de outro local'); continue
            if not 4.6 < dist_rua(xy(n, -6, -5.5)) < 5.6 or not 4.6 < dist_rua(xy(n, 6, -5.5)) < 5.6: nao('rua torta'); continue
            if min(dist_rua(xy(n, x, y)) for x in (-8.5, 0, 8.5) for y in (0, 6, fundo)) < 1.0: nao('fundo na rua'); continue
            viz = [q for q in L['predios'] if abs(q['x'] - a) < 40 and abs(q['y'] - b) < 40 and ator(q) is not None and (any(abs(inv(n, *c)[0]) < 8.3 and -7 < inv(n, *c)[1] < fundo for c in pontos(q)) or any(abs(inv(q, *xy(n, x, y))[0]) < L['tam_predios'][q['tipo']][0] / 2 + .3 and abs(inv(q, *xy(n, x, y))[1]) < L['tam_predios'][q['tipo']][1] / 2 + .3 for x in (-8, -4, 0, 4, 8) for y in (-5.5, 0, 6, fundo - 3, fundo)))]
            if len(viz) > (4 if fundo > 7 else 3): nao('muita casa'); continue
            ig = [ator(q) for q in viz] + gente; hs = [raio(*xy(n, x, y), p['z'], ig) for x in (-7, 0, 7) for y in (-6.4, 0, 5.5)]; hf = [raio(*xy(n, x, y), p['z'], ig) for x in (-7, 0, 7) for y in (9, 12, 16)] if fundo > 7 else []
            if not all(hs) or not all(hf): nao('sem chao'); continue
            fz = [h[0] for h in hs[::3]]; z = max(fz) + .03       # piso na altura da calcada
            if max(fz) - min(fz) > .3 or max(h[0] for h in hs) - z > .3 or min(h[0] for h in hs) - z < -1.4 or (hf and (max(h[0] for h in hf) - z > .3 or min(h[0] for h in hf) - z < -1.4)): nao('ladeira'); continue
            break
        else: log('SEM LUGAR', nome, ax, ay, por_que); continue
    b_ = nomeb.get(p['bairro'], 'Orla'); novo = ja or dict(nome=nome, tipo='loja', tema=tema, x=a, y=b, ang=p['ang'], bairro=p['bairro'], erro=0.0, z=p['z'] + z, pedido=[ax, ay]); pasta = 'Bairros/%s/Locais' % b_
    AS.destroy_actors([ator(q) for q in viz]); L['predios'] = [q for q in L['predios'] if q not in viz]; por_xy = {k: v for k, v in por_xy.items() if v and unreal.SystemLibrary.is_valid(v)}
    o = AS.spawn_actor_from_class(unreal.StaticMeshActor, V(a, b, novo['z']), R(math.degrees(p['ang'])), False); c = o.static_mesh_component; o.set_actor_label('%s - %s' % (nome, b_)); o.set_folder_path(pasta)
    c.set_static_mesh(A(PM + 'desmanche') if tema == 'desmanche' else A('/Game/Mapa/Modelos/SM_loja')); o.tags = ['PatioDesmanche'] if tema == 'desmanche' else ['Local', tema]
    if tema != 'desmanche':
        c.set_material(c.get_material_index('parede'), mat('parede_%d' % dict(depart=0, loterica=1, imob=3)[tema])); c.set_material(c.get_material_index('toldo'), mat(dict(depart='toldo', loterica='toldo_generico', imob='toldo_surf')[tema]))
        lz = AS.spawn_actor_from_class(unreal.PointLight, V(a, b, novo['z'] + 3.5), R(0), False); q = lz.point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE); lz.set_actor_label('Luz ' + nome); lz.set_folder_path(pasta)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=45.0, attenuation_radius=1300.0, source_length=300.0, cast_shadows=False, max_draw_distance=9000.0, max_distance_fade_range=1500.0, light_color=unreal.Color(r=255, g=236, b=205, a=255)).items(): q.set_editor_property(k, v)
    fy, tz, tam = (.66, 3.68, 78) if tema == 'desmanche' else (-5.85, 4.42, 100 if len(nome) < 14 else 66)
    if tema == 'desmanche':          # carcacas: carros de verdade sem rodas, um no elevador
        for m, x, y, h, g in (('sedan83', -4.4, 3.0, 1.75, 90), ('sedan80s', 3.6, 2.6, .0, 80), ('picape78', 5.2, -3.6, .0, 178)):
            k = AS.spawn_actor_from_class(unreal.StaticMeshActor, V(*xy(n, x, y), novo['z'] + .08 + h), R(math.degrees(p['ang']) + g), False); k.static_mesh_component.set_static_mesh(A('/Game/Modelos/%s/SM_%s' % (m, m))); k.set_actor_label('Carcaca'); k.set_folder_path(pasta)
    t = AS.spawn_actor_from_class(unreal.TextRenderActor, V(*xy(n, 0, fy), novo['z'] + tz), R(math.degrees(p['ang']) - 90), False); t.set_actor_label('Placa ' + nome); t.set_folder_path(pasta); t.text_render.set_text(nome); t.text_render.set_world_size(tam)
    for k, v in dict(horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=255, g=246, b=225, a=255), cast_shadow=False).items(): t.text_render.set_editor_property(k, v)
    if not ja: (L['desmanches'] if tema == 'desmanche' else L['locais']).append(novo)
    feitos += 1; log(nome, b_, round(a), round(b), 'a', round(math.dist((a, b), (ax, ay))), 'm do pedido; casas tiradas', len(viz), 'altura', round(z, 2))
unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'); json.dump(L, open(LJ, 'w', encoding='utf-8'), ensure_ascii=False); log('lugares novos', feitos)