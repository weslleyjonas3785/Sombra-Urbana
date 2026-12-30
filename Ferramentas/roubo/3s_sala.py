# -*- coding: utf-8 -*-
"""ROUBO 3s (rodar.ps1 roubo/3s_sala.py -Editor; depois de 3_becos.py, cidade/3_povoar.py, 3p_lojas.py e 3b_caixas.py): sala do cofre das lotericas.
Canto do fundo, a esquerda (x -6,7 a -2,15, y 1,1 a 5,2), fechada do chao ao forro. Unica porta: a da parede da direita, atras do balcao; la so se chega pela frente da loja,
dando a volta pela ponta direita do balcao. Porta com Reforco 4 (chave do recepcionista daquela loterica, ou qualquer ferramenta). O computador do balcao (Tipo 27) e o alarme da sala, do cofre e das cameras.
Dinheiro: so dentro do cofre (pedido do usuario). O sorteio vai de 0,7 a 1,4 e sair sem alarde rende 1,4 vez (jogador.bp, Saque): COFRE_V x 1,96 + o resto do cofre nao passa de 100 mil.
Apaga e refaz so a pasta 'Sala da loterica' do Outliner. Medidas em metros no eixo da loja (as mesmas de 3p_lojas.py)."""
import json, math, os, sys, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA); import malha, escala
Z = .12                                        # chao da loja
COFRE_V, COFRE_ESC = 47000, 1.25
X0, X1, Y0, Y1 = -6.75, -2.15, 1.1, 5.25       # paredes de fora da sala (entram um pouco nas da loja, para nao sobrar fresta)
PORTA = dict(y0=3.91, y1=4.95, h=2.13)         # vao na parede da direita
COFRE = (-4.6, 4.64)
PC = (.9, 2.86)                                # em cima do balcao, virado para o funcionario


def sala():
    M = malha.Malha(); t = .15; T = escala.TETO + .05; h = T - .1; m = 'branco'; xd = X1 - t / 2; p = PORTA
    M.caixa((X0 + X1) / 2, Y0 + t / 2, .1, X1 - X0, t, h, m, fundo=True)                                          # frente
    M.caixa(xd, (Y0 + p['y0']) / 2, .1, t, p['y0'] - Y0, h, m, fundo=True); M.caixa(xd, (p['y1'] + Y1) / 2, .1, t, Y1 - p['y1'], h, m, fundo=True)      # direita, dos dois lados da porta
    M.caixa(xd, (p['y0'] + p['y1']) / 2, Z + p['h'], t, p['y1'] - p['y0'], T - Z - p['h'], m, fundo=True)      # em cima da porta
    M.caixa(X0 + .065, (Y0 + Y1) / 2, .1, .13, Y1 - Y0, h, m, fundo=True); M.caixa((X0 + X1) / 2, Y1 - .065, .1, X1 - X0, .13, h, m, fundo=True)        # forro por dentro das paredes da loja
    M.caixa((X0 + X1) / 2, (Y0 + Y1) / 2, T - .12, X1 - X0 - .1, Y1 - Y0 - .1, .05, m, fundo=True); M.caixa(-4.5, 3.2, T - .15, 1.6, .32, .03, 'luz', fundo=True)      # teto e luminaria
    M.caixa(-2.07, 2.75, .1, .18, .5, 1.07, 'cont_verde', fundo=True)                                             # une a parede a ponta do balcao
    # batente do lado de fora: cobre a folga da folha
    for y in (p['y0'], p['y1']): M.caixa(-2.15, y, .1, .06, .1, p['h'] + .07, 'aco', fundo=True)
    M.caixa(-2.15, (p['y0'] + p['y1']) / 2, Z + p['h'] - .05, .06, p['y1'] - p['y0'] + .1, .1, 'aco', fundo=True); M.caixa(-2.2, (p['y0'] + p['y1']) / 2, .1, .16, p['y1'] - p['y0'], .03, 'aco', fundo=True)
    M.caixa((X0 + X1) / 2, Y0 - .012, Z, X1 - X0, .024, .12, 'escuro', fundo=True); M.caixa((X0 + X1) / 2, Y0 - .012, 1.2, X1 - X0, .024, .07, 'amarelo', fundo=True)
    # arquivo morto: prateleira de aco com caixas de papelao na parede da esquerda; o dinheiro fica so no cofre
    for y, z, a in ((1.75, .45, .34), (2.3, .45, .3), (2.85, .45, .34), (1.95, 1.0, .3), (2.75, 1.0, .34), (1.7, 1.45, .3), (2.3, 1.45, .26)): M.caixa(-6.38, y, Z + z, .36, .42, a, 'madeira_clara', fundo=True); M.caixa(-6.38, y, Z + z + a, .39, .45, .035, 'branco', fundo=True)
    for cx, cy, w, d in ((-6.38, 2.3, .44, 1.8),):
        for z in (.45, 1.0, 1.45): M.caixa(cx, cy, Z + z - .03, w, d, .03, 'chapa', fundo=True)
        for a in (-1, 1):
            for b in (-1, 1): M.caixa(cx + a * (w / 2 - .02), cy + b * (d / 2 - .02), Z, .04, .04, 1.6, 'aco', fundo=True)
    return M


def cofre(k):      # 0 fechado, 1 aberto com dinheiro, 2 aberto e vazio. ,9 x ,7 x 1,2 m, frente em -Y, origem no chao
    M = malha.Malha(); w, d, h, e = .9, .7, 1.2, .06
    if k == 0:
        M.caixa(0, 0, 0, w, d, h, 'aco', fundo=True); M.caixa(0, -d / 2 - .02, .08, w - .1, .05, h - .16, 'chapa', fundo=True); M.caixa(.2, -d / 2 - .06, .66, .16, .04, .16, 'escuro', fundo=True)
        for a in (0, math.pi / 3, 2 * math.pi / 3): M.viga((-.12 - .12 * math.cos(a), -d / 2 - .09, .62 - .12 * math.sin(a)), (-.12 + .12 * math.cos(a), -d / 2 - .09, .62 + .12 * math.sin(a)), .025, 'cobre')
        M.caixa(-.12, -d / 2 - .06, .6, .04, .06, .04, 'cobre', fundo=True); return M
    for q in (-1, 1): M.caixa(q * (w / 2 - e / 2), 0, 0, e, d, h, 'aco', fundo=True)
    M.caixa(0, d / 2 - e / 2, 0, w, e, h, 'aco', fundo=True)
    for z in (0, .4, .78, h - e): M.caixa(0, 0, z, w, d, e if z in (0, h - e) else .025, 'aco', fundo=True)
    M.caixa(-w / 2 - .02, -d / 2 - .4, .08, .05, .8, h - .16, 'chapa', fundo=True)                                # porta aberta para a esquerda
    if k == 1:
        for z in (.06, .425, .805):
            for i in range(5):
                for j in range(2): x, y, n = -.31 + i * .155, -.2 + j * .24, .1 + .05 * ((i * 3 + j) % 4); M.caixa(x, y, z, .13, .2, n, 'nota', fundo=True); M.caixa(x, y, z, .134, .05, n + .002, 'branco', fundo=True)
    return M


# ------------------------------------------------ nivel
E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; PM = '/Game/Roubo/Modelos/SM_'
A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); mat = lambda n: A('/Game/Mapa/Materiais/MI_' + n)
# notas de dinheiro: verde liso (antes usava a textura de grama das plantas)
MT = '/Game/Mapa/Materiais'; ML = unreal.MaterialEditingLibrary
if not E.does_asset_exist(MT + '/MI_nota'): E.duplicate_asset(MT + '/MI_azul_claro', MT + '/MI_nota')
nota = A(MT + '/MI_nota'); ML.set_material_instance_vector_parameter_value(nota, 'Cor', unreal.LinearColor(.2, .42, .2, 1)); ML.set_material_instance_scalar_parameter_value(nota, 'ForcaRelevo', .1); ML.update_material_instance(nota); E.save_loaded_asset(nota, False)
for p in E.list_assets('/Game/Roubo/Modelos'):
    n = p.split('.')[-1]
    if n.startswith(('SM_tijolo', 'SM_registradora', 'SM_caixa_eletronico')):
        m = A(p.split('.')[0]); k = [i for i, q in enumerate(m.get_editor_property('static_materials')) if q.material_interface and q.material_interface.get_name() == 'MI_folha_clara']
        for i in k: m.set_material(i, nota)
        if k: E.save_loaded_asset(m, False); log('notas', n)
malha.salvar(sala(), PM + 'sala_loterica', mat, nanite=False)
for k in range(3): malha.salvar(cofre(k), PM + 'cofre_loterica_%d' % k, mat, nanite=False)
LE.load_level('/Game/Mapa/Ilhas'); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); al = AS.get_all_level_actors()
AS.destroy_actors([a for a in al if str(a.get_folder_path()).startswith('Sala da loterica')]); al = AS.get_all_level_actors(); n = 0
for i, l in [(i, q) for i, q in enumerate(L['locais']) if q['tema'] == 'loterica']:
    ca, sa, g = math.cos(l['ang']), math.sin(l['ang']), math.degrees(l['ang'])
    def v(x, y, z): x, y = escala.ida(l, x, y); return unreal.Vector((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + z) * 100)

    def poe(classe, x, y, z, giro, nome): a = AS.spawn_actor_from_class(classe, v(x, y, z), unreal.Rotator(0, 0, g + giro), False); a.set_actor_label(nome); a.set_folder_path('Sala da loterica/%s %s' % (l['nome'], l['bairro'] or 'Orla')); return a

    def coisa(tipo, nome, m, x, y, z, giro, centro, colide=True, esc=1.0, **k):
        a = poe(CO, x, y, z, giro, nome); c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); c.set_static_mesh(A(PM + m)); a.set_actor_scale3d(unreal.Vector(esc, esc, esc))
        if tipo == 2: escala.cresce(a, l)
        if not colide: c.set_collision_profile_name('NoCollision')
        for p, w in dict(Tipo=tipo, Nome=nome, Centro=v(*centro), Local=i, **k).items(): a.set_editor_property(p, w)
        return a
    s = poe(unreal.StaticMeshActor, 0, 0, 0, 0, 'Sala do cofre'); s.static_mesh_component.set_static_mesh(A(PM + 'sala_loterica')); escala.cresce(s, l)
    # Centro do computador puxado para o lado do funcionario e alcance curto: do lado do cliente nao da para usar
    pc = coisa(27, 'Computador do recepcionista', 'computador', PC[0], PC[1], 1.24, 180, (PC[0], 3.25, 1.35), Alcance=125.0)
    coisa(2, 'Porta da sala do cofre', 'porta_interna', X1 - .075, 4.93, Z + .015, -90, (X1 - .05, 4.43, 1.2), Trancada=True, Reforco=4, SoRoubo=False, Alcance=170.0, Abre=-95.0, Alarme=pc)
    coisa(3, 'Cofre', 'cofre_loterica_0', COFRE[0], COFRE[1], Z, 0, (COFRE[0], COFRE[1] - .65, 1.0), esc=COFRE_ESC, Valor=COFRE_V, Alarme=pc, CofMalhas=[A(PM + 'cofre_loterica_%d' % k) for k in range(3)])
    q = poe(unreal.PointLight, -4.5, 3.2, escala.TETO - .5, 0, 'Luz da sala').point_light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE)
    for p, w in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=28.0, attenuation_radius=700.0, cast_shadows=False, max_draw_distance=3000.0, max_distance_fade_range=600.0, light_color=unreal.Color(r=255, g=244, b=225, a=255)).items(): q.set_editor_property(p, w)
    q = poe(unreal.TextRenderActor, X1 + .035, 4.43, 2.45, 0, 'Letreiro da sala').text_render
    for p, w in dict(text='SALA DO COFRE', world_size=13.0, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=20, g=90, b=50, a=255), ld_max_draw_distance=2500.0).items(): q.set_editor_property(p, w)
    cams = [a for a in al if a.get_class().get_name() == 'BP_Coisa_C' and a.get_editor_property('Tipo') == 17 and (a.get_actor_location() - v(0, 0, 2)).length() < 1050]
    for a in cams: a.modify(); a.set_editor_property('Alarme', pc)
    chave = [a for a in al if a.get_class().get_name() == 'BP_Pedestre_C' and a.get_editor_property('ChaveSala') and a.get_editor_property('Recinto') == i]
    if len(chave) != 1: unreal.log_error('MAPA %s: %d recepcionistas com a chave (rode cidade/3_povoar.py antes)' % (l['nome'], len(chave)))
    n += 1; log('sala', l['nome'], l['bairro'], 'cameras', len(cams), 'maximo R$', round(COFRE_V * 1.96 + 7000))
log('salas', n, 'salvo', LE.save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()