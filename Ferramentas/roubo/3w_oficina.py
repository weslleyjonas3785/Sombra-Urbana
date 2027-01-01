# -*- coding: utf-8 -*-
"""ROUBO 3w (passos.ps1 roubo/3w_oficina.py): OFICINA CLANDESTINA (predio fechado, circulo no chao e mecanico que compra o carro), maquina de bebidas nas lojas de comida, garagem do receptador trancada,
grama parada no condominio e lixeiras com a frente para o beco. Apaga e refaz so a pasta 'Oficina'. Rode depois de 3k_lojas, 3_becos e 3i_extras."""
import json, math, os, sys, time, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA)
import malha, escala
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PM = '/Game/Roubo/Modelos/SM_'; PASTA = 'Oficina'; NOME = 'OFICINA CLANDESTINA'
CIRC = (0.0, -1.0); BALCAO = (5.2, .2)


def predio():      # 15 x 11, frente em -y com portao de 6 m sempre aberto
    M = malha.Malha(); M.caixa(0, 0, -1.6, 15.0, 11.0, 1.68, 'concreto')
    for q in (-1, 1): M.caixa(q * 7.35, 0, .08, .3, 11.0, 4.0, 'parede_2', fundo=True); M.caixa(q * 5.175, -5.35, .08, 4.35, .3, 4.0, 'parede_2', fundo=True); M.caixa(q * 3.08, -5.42, .08, .18, .5, 3.3, 'amarelo')
    M.caixa(0, 5.35, .08, 15.0, .3, 4.0, 'parede_2', fundo=True); M.caixa(0, -5.35, 3.3, 6.0, .3, .78, 'parede_2', fundo=True); M.caixa(0, -5.1, 3.0, 5.9, .4, .42, 'chapa', fundo=True)      # porta de enrolar recolhida
    M.caixa(0, 0, 4.08, 15.0, 11.0, .2, 'concreto', fundo=True)
    for x, y, w, d in ((0, -5.4, 15.0, .2), (0, 5.4, 15.0, .2), (-7.4, 0, .2, 11.0), (7.4, 0, .2, 11.0)): M.caixa(x, y, 4.28, w, d, .7, 'parede_2')
    M.caixa(0, -5.62, 3.72, 11.0, .2, 1.15, 'escuro', fundo=True)      # placa
    for q in (-1, 1): M.caixa(q * 5.2, -5.53, 1.3, 2.2, .06, 1.2, 'escuro', fundo=True); M.caixa(q * 5.2, -5.53, 1.22, 2.4, .12, .08, 'concreto', fundo=True)
    bx, by = BALCAO; M.caixa(bx, by, .08, 2.8, .6, .95, 'madeira'); M.caixa(bx, by - .05, 1.03, 3.0, .8, .06, 'escuro', fundo=True)      # balcao do mecanico
    M.caixa(5.0, 4.7, .08, 4.2, .9, .9, 'madeira'); M.caixa(5.0, 5.16, 1.3, 4.0, .06, 1.2, 'porta', fundo=True)      # bancada e painel de ferramentas
    for k in range(9): M.caixa(3.3 + k * .42, 5.1, 1.5 + .08 * (k % 3), .07, .05, .6, 'cobre' if k % 2 else 'escuro', fundo=True)
    for x, y, n in ((-6.7, -4.5, 4), (-6.7, -3.7, 3), (6.7, -4.5, 5), (6.7, -3.7, 2)):      # pilhas de pneus
        for k in range(n): M.cilindro(x, y, .08 + k * .24, .36, .22, 'escuro', 14)
    for x, y, m in ((-6.75, -1.2, 'vermelho'), (-6.75, -.5, 'azul_claro'), (-6.75, 4.7, 'cont_azul')): M.cilindro(x, y, .08, .3, .9, m, 14)
    for q in (-1, 1): M.caixa(-4.6 + q * 1.5, 3.0, .08, .22, .22, 3.6, 'amarelo', fundo=True)      # elevador do carro
    M.caixa(-4.6, 3.0, 3.5, 3.2, .2, .18, 'amarelo', fundo=True)
    for x in (-4, 0, 4):
        for y in (-3, 1.6): M.caixa(x, y, 3.98, 1.8, .3, .08, 'luz', fundo=True)
    return M


def circulo():      # anel amarelo de 5,4 m pintado no chao, fora da conta de colisao
    M = malha.Malha(); n = 48; p = lambda r, a: (r * math.cos(a), r * math.sin(a), 0)
    for r1, r2, m in ((2.35, 2.7, 'amarelo'), (0, 2.35, 'escuro')):
        for k in range(n):
            a, b = [2 * math.pi * (k + q) / n for q in (0, 1)]; M.face([p(r1, a), p(r2, a), p(r2, b), p(r1, b)] if r1 else [(0, 0, 0), p(r2, a), p(r2, b)], m, (0, 0, 1))
    return M


def faz():
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
    A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); mat = lambda n: A('/Game/Mapa/Materiais/MI_' + n); R = lambda g: unreal.Rotator(0, 0, g); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); MO = lambda n: A('/Game/Modelos/%s/SM_%s' % (n, n)); CHAO = unreal.Vector
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == PASTA]); al = AS.get_all_level_actors()

    class Lugar:
        def __init__(s, l): s.l = l; s.c, s.s, s.g = math.cos(l['ang']), math.sin(l['ang']), math.degrees(l['ang'])
        def v(s, x, y, z): return unreal.Vector((s.l['x'] + x * s.c - y * s.s - OX) * 100, (s.l['y'] + x * s.s + y * s.c - OY) * 100, (s.l['z'] + z) * 100)
    def g_(a, n): a.set_actor_label(n); a.set_folder_path(PASTA); return a
    def malha_em(o, m, x, y, z, g, n, solido=True):
        a = g_(AS.spawn_actor_from_class(unreal.StaticMeshActor, o.v(x, y, z), R(o.g + g), False), n); c = a.static_mesh_component; c.set_static_mesh(m); c.set_collision_profile_name('BlockAll' if solido else 'NoCollision'); return a
    def coisa(o, tipo, nome, m, x, y, z, g, centro, colide=False, **k):
        a = g_(AS.spawn_actor_from_class(CO, o.v(x, y, z), R(o.g + g), False), nome); c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha')
        if m: c.set_static_mesh(m)
        if not colide: c.set_collision_profile_name('NoCollision')
        for q, w in dict(Tipo=tipo, Nome=nome, Centro=o.v(*centro), SoRoubo=False, **k).items(): a.set_editor_property(q, w)
        return a
    # ---- oficina
    PR = malha.salvar(predio(), PM + 'desmanche', mat, nanite=True); CI = malha.salvar(circulo(), PM + 'circulo_oficina', mat, nanite=False, colisao=False)
    pts = [a for a in al if a.actor_has_tag('Desmanche')]
    for d in L['desmanches']:
        o = Lugar(d); c0 = o.v(0, 0, 0); perto = lambda a, r=1100: (a.get_actor_location() - c0).length() < r
        alvo = min(pts, key=lambda a: (a.get_actor_location() - c0).length()); alvo.set_actor_location(o.v(*CIRC, .6), False, True)
        for a in [a for a in al if a.get_actor_label() == 'Carcaca' and perto(a)]:
            if (a.get_actor_location() - o.v(-4.6, 3.0, 1.8)).length() < 200: a.set_actor_location(o.v(-4.6, 3.0, 1.83), False, True)      # so a do elevador fica
            else: al.remove(a); AS.destroy_actor(a)
        for a in al:
            if isinstance(a, unreal.TextRenderActor) and a.get_actor_label().startswith('Placa ') and perto(a, 900) and a.get_actor_label()[6:] in ('DESMANCHE VEICULAR', NOME): a.set_actor_location(o.v(0, -5.76, 4.3), False, True); a.text_render.set_text(NOME); a.text_render.set_world_size(74); a.set_actor_label('Placa ' + NOME)
        malha_em(o, CI, *CIRC, .1, 0, 'Circulo da oficina', False)
        a = g_(AS.spawn_actor_from_class(unreal.SkeletalMeshActor, o.v(BALCAO[0], BALCAO[1] + .85, .09), R(o.g + 180), False), 'Mecanico'); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_Male_Adult_18')); c.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_editor_property('animation_data', unreal.SingleAnimationPlayData(A('/Game/Pessoas/Animacoes/A_m_idle_waiting_01'), True, True, 0, 1)); c.set_editor_property('ld_max_draw_distance', 6000.0)
        coisa(o, 49, 'Falar com o mecânico', None, BALCAO[0], BALCAO[1], 1.2, 0, (BALCAO[0], BALCAO[1] - .1, 1.25), Alcance=270.0)
        lz = g_(AS.spawn_actor_from_class(unreal.PointLight, o.v(1.5, -2.6, 3.5), R(0), False), 'Luz da oficina'); q = lz.point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=45.0, attenuation_radius=1300.0, source_length=200.0, cast_shadows=False, max_draw_distance=8000.0, max_distance_fade_range=1500.0, light_color=unreal.Color(r=255, g=232, b=200, a=255)).items(): q.set_editor_property(k, v)
    log('oficinas', len(L['desmanches']), 'pontos', len(pts), 'placas', sum(a.get_actor_label() == 'Placa ' + NOME for a in AS.get_all_level_actors()))
    for a in al:
        if a.get_class().get_name() == 'BP_Mundo_C': n = [str(x).replace('Desmanche veicular', 'Oficina clandestina') for x in a.get_editor_property('Lugar')]; a.set_editor_property('Lugar', n); log('no mapa', sum(x == 'Oficina clandestina' for x in n))
    # ---- maquina de bebidas: canto de dentro, encostada na parede da direita, entre a mesa e o balcao (a frente do modelo e +y)
    mq = MO('maquina'); b = mq.get_bounding_box(); log('maquina', [round(v) for v in b.min.to_tuple()], [round(v) for v in b.max.to_tuple()]); n = 0
    for l in L['locais']:
        if l['tema'] not in ('lanche', 'burger', 'pizza'): continue
        # encostada numa parede, no primeiro canto livre (com 90 cm livres na frente); nunca atras do balcao nem na porta dos fundos
        o = Lugar(l); X1, Y1 = escala.ida(l, 6.7, 5.2); X1, Y1 = X1 - .5, Y1 - .5; T_ = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]; cand = []
        for k in range(26): y = Y1 - .15 - k * .3; cand += [(-X1, y, -90, 1, 0)] + ([(X1, y, 90, -1, 0)] if y < escala.ida(l, 0, 1.3)[1] else [])
        cand += [(-X1 + .3 * k, Y1, 180, 0, -1) for k in range(5) if -X1 + .3 * k < escala.ida(l, -4.3, 0)[0]]; cand.sort(key=lambda q: -q[1]); m = None; quem = []
        def livre(x, y, a, b): h = [q for q in unreal.SystemLibrary.box_overlap_actors(W, o.v(x, y, 1.15), unreal.Vector(a, b, 85), T_, None, []) or [] if q.get_class().get_name() != 'BP_Pedestre_C' and not q.get_actor_label().startswith(l['nome'] + ' - ')]; quem.extend((round(x, 1), round(y, 1), q.get_actor_label()) for q in h[:1]); return not h
        for x, y, g, dx, dy in cand:
            if livre(x, y, 46, 46) and livre(x + dx * .9, y + dy * .9, 34, 34): m = coisa(o, 5, 'Comprar bebidas', mq, x, y, .12, g, (x + dx * .55, y + dy * .55, 1.2), colide=True, SoPaz=True, Loja=31, Alcance=230.0); n += 1; break
        log('  maquina', l['nome'], l['bairro'], [round(v, 2) for v in (x, y)] if m else ('SEM LUGAR', quem[:8]), 'parede', round(X1, 2))
    log('maquinas', n)
    # ---- garagem do receptador: a porta fica no lugar e nao abre
    gs = [a for a in al if a.get_actor_label().startswith('Garagem do receptador')]; [a.set_editor_property('Ativo', False) for a in gs]; log('garagens trancadas', len(gs))
    # ---- grama do condominio parada
    m = A(PM + 'condominio'); gr = A('/Game/Mapa/Materiais/M_Gramado'); k = [i for i, q in enumerate(m.static_materials) if q.material_interface and q.material_interface.get_name() == 'MI_folha_clara']; [m.set_material(i, gr) for i in k]; E.save_loaded_asset(m, False)
    for a in al:
        if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh == m: log('condominio', [q.get_name() for q in a.static_mesh_component.get_materials()])
    # ---- lixeiras: o ator ja aponta para o beco (saida dele e lugar do policial usam essa frente); so o modelo estava de costas
    li = [a for a in al if a.get_class().get_name() == 'BP_Coisa_C' and a.get_editor_property('Tipo') == 4]
    for a in li: next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha').set_relative_rotation(R(180), False, True)
    log('lixeiras viradas', len(li), sorted({round(next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha').get_editor_property('relative_rotation').yaw) for a in li}))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); log('oficina ok')


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); t0 = time.time()


def tick(dt):
    if time.time() - t0 < 5: return          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.unregister_slate_post_tick_callback(h_)
    try: faz()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)
