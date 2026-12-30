# -*- coding: utf-8 -*-
"""ROUBO 3p (rodar.ps1 roubo/3p_lojas.py -Editor, depois de 3_becos.py e ANTES de 3b_caixas.py): mobilia o interior das lojas, um ambiente por tipo (tema), com as pecas
gratis da Fab em /Game/Lojas (modelos/ue_8_lojas.py). Apaga e refaz so a pasta 'Interiores' do Outliner. SO_PREPARA=1 so acerta colisao e Nanite das pecas.
Medidas em metros no eixo da loja: x = largura (-6,7 a 6,7), y = fundo (porta da rua em -5,2; parede do fundo em 5,2), chao em z .12, forro em TETO (mapa/escala.py). As medidas sao da planta; Loja.v leva para o tamanho de cada loja e as pecas grandes crescem junto (poe).
Balcao (mapa/malha.py): x -2 a 5, y 2,1 a 3,1. Porta dos fundos: x -3,5 a -2,5. Deixe livre: y -5,2 a 2 em x -1,3 a 1,3; o caminho dos clientes (cidade/3_povoar.py) e o lado esquerdo do balcao."""
import collections, json, math, os, random, sys, time, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA); import malha, escala
E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); SE = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a))); PM = '/Game/Roubo/Modelos/SM_'; V3 = unreal.Vector
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
Z, TETO, X, Y = .12, escala.TETO, 6.7, 5.2
_mc = {}


def mat(n):
    if n not in _mc: _mc[n] = E.load_asset(n if n.startswith('/') else '/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja'}.get(n, 'MI_' + n)); assert _mc[n], n
    return _mc[n]


PECA = {}
for a in E.list_assets('/Game/Lojas', True):
    n = a.split('.')[-1]
    for pre, k in (('SM_Supermarket_', 'm:'), ('SM_F15_', 'p:'), ('SM_F14_', 'd:')):
        if n.startswith(pre) and 'convcol' not in n: PECA[k + n[len(pre):]] = a.split('.')[0]
_pc = {}
SOLTAS = ('AisleSign', 'Pendant', 'Clock', 'Poster', 'Print_', 'Menu_Board', 'Shelf', 'Doormat', 'DoorMat', 'Neon', 'Sign', 'Mirror', 'Splash', 'Hood', 'Coat', 'Board', 'Light', 'Wall_', 'Mat_', 'Rail', 'Device')      # penduradas ou finas: sem colisao


def peca(n):
    """modelo com colisao de caixa (so as que ficam no chao) e Nanite quando nao tem vidro"""
    if n in _pc: return _pc[n]
    m = E.load_asset(PECA[n]); b = m.get_bounding_box(); _pc[n] = (m, b); mexeu = False
    if b.max.z - b.min.z > 45 and not any(q in n for q in SOLTAS) and SE.get_simple_collision_count(m) != 1: SE.remove_collisions(m); SE.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX); mexeu = True
    s = SE.get_nanite_settings(m); vidro = any('Vidro' in q.material_interface.get_name() for q in m.static_materials if q.material_interface); quer = m.get_num_triangles(0) > 1500 and not vidro
    if s.enabled != quer: s.enabled = quer; SE.set_nanite_settings(m, s, True); mexeu = True
    if mexeu: E.save_loaded_asset(m, False)
    return _pc[n]


_gr = {}
def grande(m, esc=1.0):
    """peca de 1 m ou mais no chao cresce junto com a loja (senao abriria fresta entre as estantes); as pequenas ficam no tamanho delas"""
    k = m.get_path_name()
    if k not in _gr: b = m.get_bounding_box(); _gr[k] = max(b.max.x - b.min.x, b.max.y - b.min.y) / 100
    return _gr[k] * esc >= 1.0 and not any(q in k for q in ('SM_ak47', 'SM_escopeta'))


class Loja:
    def __init__(s, l): s.l = l; s.ca, s.sa = math.cos(l['ang']), math.sin(l['ang']); s.g = math.degrees(l['ang']); s.nome = '%s %s' % (l['nome'], l['bairro'] or 'Orla'); s.n = 0; s.rnd = random.Random(int(l['x'] * 7 + l['y']))
    def v(s, x, y, z): x, y = escala.ida(s.l, x, y); return V3((s.l['x'] + x * s.ca - y * s.sa - OX) * 100, (s.l['y'] + x * s.sa + y * s.ca - OY) * 100, (s.l['z'] + z) * 100)

    def poe(s, m, x, y, z, giro, nome, esc=1.0, colide=False, corte=3600.0):
        a = AS.spawn_actor_from_class(unreal.StaticMeshActor, s.v(x, y, z), unreal.Rotator(0, 0, s.g + giro), False); c = a.static_mesh_component; c.set_static_mesh(m); a.set_actor_label(nome); a.set_folder_path('Interiores/' + s.nome); s.n += 1
        if esc != 1.0: a.set_actor_scale3d(V3(esc, esc, esc))
        if grande(m, esc): escala.cresce(a, s.l)
        if not colide: c.set_collision_profile_name('NoCollision')
        c.set_editor_property('ld_max_draw_distance', corte); return a

    def p(s, n, x, y, olha=-90, z=0.0, anc='c', esc=1.0, topo=False):
        """peca n com a frente virada para 'olha' (0 = +x, 90 = fundo, -90 = rua). anc 'b': x,y e o meio das costas (encostada na parede); 'c': o meio da peca. z acima do chao; topo: pendurada no forro"""
        m, b = peca(n); fr = next((v for k, v in FRENTE.items() if n.startswith('m:' + k)), -90) if n[0] == 'm' else 90; g = olha - fr; r = math.radians(g); mx = (b.min.x + b.max.x) / 200; my = ((b.max.y if fr == -90 else b.min.y) if anc == 'b' else (b.min.y + b.max.y) / 2) / 100
        zz = TETO - b.max.z / 100 * esc if topo else Z + z - (b.min.z / 100 * esc if anc != 'z' else 0); dx, dy = mx * esc * math.cos(r) - my * esc * math.sin(r), mx * esc * math.sin(r) + my * esc * math.cos(r)
        alto = (b.max.z - b.min.z) / 100 * esc; k = 1.0 if grande(m, esc) else 1 / escala.f(s.l); return s.poe(m, x - dx * k, y - dy * k, zz, g, n[2:], esc, alto > .45 and z < .3 and not topo and not any(q in n for q in SOLTAS), 3600.0 if alto > .4 else 2200.0)

    def luz(s, x, y, z, forca, raio, cor, corte=4200.0):
        z, forca, raio = z + escala.SOBE, forca * 1.4, raio * 1.25      # o forro subiu e a loja cresceu
        q = AS.spawn_actor_from_class(unreal.PointLight, s.v(x, y, z), unreal.Rotator(0, 0, 0), False); q.set_actor_label('Luz do salao'); q.set_folder_path('Interiores/' + s.nome); c = q.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=forca, attenuation_radius=raio, cast_shadows=False, max_draw_distance=corte, max_distance_fade_range=800.0, light_color=unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255)).items(): c.set_editor_property(k, v)


# ------------------------------------------------ casca: piso, paredes, forro e luzes, com as cores de cada tipo
# piso (um ou dois materiais em xadrez, lado do quadro), parede de baixo, friso, parede de cima, forro, corpo e tampo do balcao
LM = '/Game/Lojas/mercado/Supermarket_All/Materials/M_Supermarket_'
CASCA = dict(
    diner=(('branco', 'escuro', .45), 'vermelho', 'aco', 'branco', 'branco', 'cont_vermelho', 'aco'),
    padaria=(('madeira_clara', None, 0), 'cont_verde', 'madeira_clara', 'marmore', 'branco', 'porta', 'marmore'),
    mar=(('madeira_clara', None, 0), 'azul_claro', 'branco', 'marmore', 'branco', 'cont_azul', 'marmore'),
    mercado=(('marmore', None, 0), 'marmore', 'cont_verde', 'branco', 'branco', 'cont_verde', 'marmore'),
    farmacia=(('branco', None, 0), 'branco', 'azul_claro', 'branco', 'branco', 'branco', 'azul_claro'),
    luxo=(('escuro', 'marmore', .9), 'azul_navio', 'ouro', 'marmore', 'branco', 'azul_navio', 'marmore'),
    armas=(('concreto', None, 0), 'madeira', 'escuro', 'concreto', 'escuro', 'madeira', 'aco'),
    roupa=(('madeira_clara', None, 0), 'branco', 'madeira_clara', 'marmore', 'branco', 'madeira_clara', 'branco'),
    oficina=(('concreto', None, 0), 'cont_azul', 'amarelo', 'concreto', 'escuro', 'chapa', 'aco'),
    loterica=(('branco', 'azul_claro', .9), 'cont_verde', 'amarelo', 'branco', 'branco', 'cont_verde', 'marmore'),
    escritorio=(('madeira_clara', None, 0), 'azul_navio', 'madeira_clara', 'branco', 'branco', 'porta', 'marmore'))


def casca(k, fundos):
    """so faces finas por cima da loja (malha.loja); origem = origem da loja"""
    (p1, p2, q), baixo, friso, cima, forro, _, _ = CASCA[k]; M = malha.Malha()
    if p2:
        nx, ny = round(2 * X / q), round(2 * Y / q); w, d = 2 * X / nx, 2 * Y / ny
        for i in range(nx):
            for j in range(ny): x, y = -X + w * i, -Y + d * j; M.face([(x, y, Z + .012), (x + w, y, Z + .012), (x + w, y + d, Z + .012), (x, y + d, Z + .012)], p2 if (i + j) % 2 else p1, (0, 0, 1))
    else: M.face([(-X, -Y, Z + .012), (X, -Y, Z + .012), (X, Y, Z + .012), (-X, Y, Z + .012)], p1, (0, 0, 1))

    def pano(a, b, za, zb, m, e=.015):      # trecho de parede de a ate b (pontos no chao), entre za e zb, saindo e para dentro da loja
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; lado = abs(a[0] - b[0]) < 1e-6; q = -1 if (cx if lado else cy) > 0 else 1
        M.caixa(cx + (q * e / 2 if lado else 0), cy + (0 if lado else q * e / 2), za, e if lado else abs(b[0] - a[0]), abs(b[1] - a[1]) if lado else e, zb - za, m, fundo=True)
    fund = [((-X, Y), (-3.56, Y)), ((-2.44, Y), (X, Y))] if fundos else [((-X, Y), (X, Y))]
    for a, b in [((-X, -Y), (-X, Y)), ((X, -Y), (X, Y))] + fund: pano(a, b, Z, .24, 'escuro', .03); pano(a, b, .24, 1.2, baixo); pano(a, b, 1.2, 1.27, friso, .035); pano(a, b, 1.27, TETO, cima); pano(a, b, 3.3, 3.36, friso, .03); pano(a, b, TETO - .1, TETO, friso, .05)
    if fundos: pano((-3.56, Y), (-2.44, Y), 2.28, TETO, cima)
    for c in (-1, 1): pano((c * 1.68, -Y), (c * X, -Y), Z, .82, baixo)
    pano((-X, -Y), (X, -Y), 3.12, TETO, cima)
    M.caixa(0, 0, TETO, 2 * X, 2 * Y, .05, forro, fundo=True)
    for i in range(1, 11): M.caixa(-X + 2 * X * i / 11, 0, TETO - .012, .025, 2 * Y, .012, 'chapa', fundo=True)
    for j in range(1, 9): M.caixa(0, -Y + 2 * Y * j / 9, TETO - .012, 2 * X, .025, .012, 'chapa', fundo=True)
    for x in (-4.3, 0, 4.3):
        for y in (-3.0, .3, 3.9): M.caixa(x, y, TETO - .03, 1.3, .32, .03, 'luz', fundo=True)
    return M


# ------------------------------------------------ moveis simples que nao vieram nos pacotes
def vitrine(w=2.0, d=.62, h=.95, corpo='madeira', borda='ouro'):      # balcao de vidro; frente em -Y, tampo em h
    M = malha.Malha(); M.caixa(0, 0, 0, w, d, .08, 'escuro'); M.caixa(0, 0, .08, w, d, .4, corpo); M.caixa(0, 0, .48, w - .04, d - .04, .02, 'branco')
    for x in (-w / 2 + .015, 0, w / 2 - .015):
        for y in (-d / 2 + .015, d / 2 - .015): M.caixa(x, y, .48, .03, .03, h - .51, borda)
    for q in (-1, 1): M.caixa(0, q * (d / 2 - .015), h - .06, w, .03, .04, borda, fundo=True)
    M.caixa(0, 0, .7, w - .06, d - .1, .012, 'vidro_loja', fundo=True); M.caixa(0, 0, h - .02, w, d, .02, 'vidro_loja', fundo=True); M.caixa(0, -d / 2 + .012, .5, w - .06, .008, h - .56, 'vidro_loja', fundo=True); M.caixa(0, 0, h - .05, w - .1, .04, .02, 'luz', fundo=True); return M


CORES = ('vermelho', 'azul_claro', 'branco', 'escuro', 'amarelo', 'cont_verde', 'azul_navio', 'cont_laranja')


def camisa(M, x, y, z, m, g=0.0):      # pendurada, largura em y
    M.caixa(x, y, z - .72, .035, .42, .62, m, fundo=True)
    for q in (-1, 1): M.viga((x, y + q * .18, z - .13), (x, y + q * .34, z - .36), .07, m)
    M.viga((x, y - .2, z - .1), (x, y, z - .03), .015, 'madeira'); M.viga((x, y + .2, z - .1), (x, y, z - .03), .015, 'madeira'); M.viga((x, y, z - .03), (x, y, z + .02), .01, 'aco')


def arara(cor=0):      # 1,8 m de comprido em x
    M = malha.Malha(); M.viga((-.9, 0, 1.45), (.9, 0, 1.45), .035, 'aco')
    for q in (-1, 1): M.viga((q * .9, 0, .03), (q * .9, 0, 1.45), .035, 'aco'); M.caixa(q * .9, 0, 0, .06, .6, .04, 'aco')
    for i in range(12): camisa(M, -.77 + i * .14, 0, 1.45, CORES[(i // 3 + cor) % len(CORES)])
    M.caixa(0, 0, .16, 1.7, .4, .03, 'madeira_clara', fundo=True)
    for i in range(4): M.caixa(-.6 + i * .4, 0, .19, .28, .12, .1, CORES[(i + cor) % 8]); M.caixa(-.6 + i * .4, -.03, .29, .28, .1, .05, 'branco')
    return M


def estante():      # roupa dobrada; costas em y=0, frente em -Y, 2 x 2,2 m
    M = malha.Malha()
    for x in (-1, 0, 1): M.caixa(x * .98, -.2, 0, .04, .4, 2.2, 'madeira_clara', fundo=True)
    M.caixa(0, -.01, 0, 2, .02, 2.2, 'branco', fundo=True); r = random.Random(4)
    for k, z in enumerate((.1, .5, .9, 1.3, 1.7, 2.16)):
        M.caixa(0, -.2, z, 1.96, .4, .03, 'madeira_clara', fundo=True)
        if k < 5:
            for i in range(5):
                x = -.8 + i * .4; c = r.choice(CORES)
                for j in range(r.randint(2, 4)): M.caixa(x, -.2, z + .03 + j * .055, .3, .27, .05, c, fundo=True)
    return M


def painel():      # painel de ferramentas na parede: costas em y=0, 2 x 1,2 m
    M = malha.Malha(); M.caixa(0, -.015, 0, 2, .03, 1.2, 'escuro', fundo=True)
    for x in (-1, 1): M.caixa(x, -.02, 0, .04, .05, 1.2, 'amarelo', fundo=True)
    for i in range(9):
        x = -.85 + i * .2; h = .3 + .06 * (i % 3); M.viga((x, -.05, .15), (x, -.05, .15 + h), .025, 'aco'); M.caixa(x, -.05, .15 + h, .1 if i % 2 else .05, .03, .06, 'aco', fundo=True); M.caixa(x, -.05, .1, .04, .04, .14, ('vermelho', 'azul_claro', 'amarelo')[i % 3], fundo=True)
    for i in range(6): x = -.75 + i * .3; M.cilindro(x, -.06, .75 + .03 * (i % 2), .035, .28, ('cont_laranja', 'chapa', 'vermelho')[i % 3], 10, fundo=True); M.caixa(x, -.06, 1.03, .16, .06, .05, 'escuro', fundo=True)
    return M


def escrivaninha():      # mesa de atendimento: 1,5 x ,7, cliente do lado -Y
    M = malha.Malha(); M.caixa(0, 0, .7, 1.5, .7, .05, 'madeira_clara', fundo=True); M.caixa(0, -.25, .1, 1.4, .03, .6, 'azul_navio', fundo=True)
    for q in (-1, 1): M.caixa(q * .7, 0, 0, .05, .6, .7, 'madeira_clara')
    M.caixa(-.35, .05, .75, .22, .16, .02, 'escuro'); M.caixa(-.35, .06, .77, .04, .04, .14, 'escuro'); M.caixa(-.35, .05, .86, .52, .03, .32, 'escuro', fundo=True); M.caixa(-.35, .068, .885, .48, .004, .27, 'azul_claro', fundo=True); M.caixa(-.35, .24, .75, .42, .14, .02, 'escuro')
    M.caixa(.35, 0, .75, .21, .3, .02, 'branco'); M.caixa(.6, .1, .75, .21, .3, .04, 'azul_claro'); return M


def pneus():
    M = malha.Malha()
    for i in range(4): M.cilindro(0, 0, .22 * i, .33, .2, 'escuro', 20); M.cilindro(0, 0, .22 * i + .2, .2, .003, 'aco', 16)
    return M


def moldura(borda, fundo, w=.9, h=1.2):
    M = malha.Malha(); M.caixa(0, -.015, 0, w, .03, h, borda, fundo=True); M.caixa(0, -.034, .05, w - .1, .008, h - .1, fundo, fundo=True); return M


def plano(M, pts, m, y=-.042): M.face([(x, y, z) for x, z in pts], m, (0, -1, 0))


def quadro_joia():      # diamante
    M = moldura('ouro', 'azul_navio'); x = [(-.28, .72), (-.16, .86), (.16, .86), (.28, .72)]; plano(M, x, 'branco'); plano(M, [(-.28, .7), (-.1, .7), (0, .36)], 'azul_claro'); plano(M, [(-.08, .7), (.08, .7), (0, .36)], 'branco'); plano(M, [(.1, .7), (.28, .7), (0, .36)], 'azul_claro'); M.caixa(0, -.042, .2, .5, .006, .03, 'ouro', fundo=True); return M


def quadro_casas():     # anuncios de casas a venda
    M = moldura('madeira_clara', 'branco', 1.0, 1.25)
    for i in range(6):
        x, z = -.24 + .48 * (i % 2), .12 + .37 * (i // 2); M.caixa(x, -.04, z, .4, .004, .3, 'azul_claro', fundo=True); M.caixa(x, -.043, z + .07, .2, .006, .11, ('branco', 'amarelo', 'marmore')[i % 3], fundo=True); plano(M, [(x - .14, z + .18), (x + .14, z + .18), (x, z + .27)], ('vermelho', 'cont_laranja', 'escuro')[i // 2], -.048); M.caixa(x, -.047, z + .07, .04, .004, .07, 'madeira', fundo=True); M.caixa(x - .05, -.043, z + .02, .24, .006, .025, 'escuro', fundo=True)
    return M


def quadro_loteria():   # bolas numeradas e faixa de premio
    M = moldura('aco', 'cont_verde'); M.caixa(0, -.042, .92, .7, .006, .14, 'amarelo', fundo=True)
    for i in range(6):
        x, z = -.22 + .22 * (i % 3), .68 - .24 * (i // 3); plano(M, [(x + .09 * math.cos(math.pi * k / 8), z + .09 * math.sin(math.pi * k / 8)) for k in range(16)], ('branco', 'amarelo', 'vermelho', 'azul_claro', 'branco', 'cont_laranja')[i]); M.caixa(x, -.047, z - .035, .03, .004, .07, 'escuro', fundo=True)
    M.caixa(0, -.042, .16, .6, .006, .05, 'branco', fundo=True); return M


def quadro_moda():      # camisa
    M = moldura('escuro', 'marmore'); plano(M, [(-.14, .3), (.14, .3), (.14, .8), (-.14, .8)], 'azul_navio'); plano(M, [(-.14, .8), (-.3, .62), (-.22, .54), (-.14, .64)], 'azul_navio'); plano(M, [(.14, .8), (.3, .62), (.22, .54), (.14, .64)], 'azul_navio'); plano(M, [(-.06, .8), (.06, .8), (0, .7)], 'branco', -.046); M.caixa(0, -.042, .17, .5, .006, .03, 'escuro', fundo=True); return M


def adega():            # garrafas deitadas em pe na prateleira: costas em y=0, 1,6 x 2,3 m
    M = malha.Malha(); r = random.Random(9); M.caixa(0, -.01, 0, 1.6, .02, 2.3, 'madeira', fundo=True)
    for q in (-1, 1): M.caixa(q * .78, -.17, 0, .04, .34, 2.3, 'madeira', fundo=True)
    for k, z in enumerate((.08, .52, .96, 1.4, 1.84, 2.26)):
        M.caixa(0, -.17, z, 1.52, .34, .03, 'madeira', fundo=True)
        if k == 5: continue
        for i in range(12):
            x = -.69 + i * .125; c = r.choice(('cont_verde', 'escuro', 'vermelho', 'escuro')); M.cilindro(x, -.2, z + .03, .038, .2, c, 8); M.cilindro(x, -.2, z + .23, .014, .09, c, 6); M.cilindro(x, -.2, z + .09, .0395, .07, 'branco', 8)
    return M


def gondola_ferragem(): # ilha de dois lados, 1,2 x 2,9 m ao longo de y, 1,7 de altura: latas de tinta, caixas e ferramentas
    M = malha.Malha(); r = random.Random(3); M.caixa(0, 0, 0, 1.2, 2.9, .12, 'azul_navio'); M.caixa(0, 0, .12, .04, 2.86, 1.6, 'chapa', fundo=True)
    for y in (-1.42, 0, 1.42): M.caixa(0, y, .12, .08, .05, 1.65, 'amarelo', fundo=True)
    for q in (-1, 1):
        for k, z in enumerate((.12, .56, 1.0, 1.4)):
            f = .56 - .05 * k; M.caixa(q * f / 2, 0, z, f, 2.86, .03, 'aco', fundo=True); M.caixa(q * f, 0, z - .01, .015, 2.86, .05, 'amarelo', fundo=True)
            for i in range(9):
                y = -1.25 + i * .31; x = q * (f - .17); t = (k + i // 3 + (q > 0)) % 4; c = CORES[(i // 3 * 2 + k) % 8]
                if t == 0:
                    M.cilindro(x, y, z + .03, .09, .2, c, 12); M.cilindro(x, y, z + .23, .092, .015, 'aco', 12)
                    if k < 2: M.cilindro(x, y, z + .245, .09, .1, 'branco', 12)
                elif t == 1: M.caixa(x, y, z + .03, .26, .24, .2, c); M.caixa(x, y, z + .23, .2, .05, .04, 'escuro')
                elif t == 2: M.caixa(x, y, z + .03, .22, .26, .12 + .06 * (i % 3), 'cont_laranja' if i % 2 else 'amarelo'); M.caixa(x + q * .112, y, z + .06, .004, .16, .06, 'escuro', fundo=True)
                else: M.cilindro(x, y - .05, z + .03, .035, .24, c, 8); M.cilindro(x, y + .06, z + .03, .035, .24, 'escuro', 8)
    return M


def quadro(s, n, x, y, olha, z=1.45): s.poe(MOV['quadro_' + n], x, y, Z + z, olha + 90, 'Quadro')


def salva(nome, M, nan=False, col=False): return malha.salvar(M, PM + nome, mat, nanite=nan, colisao=col)


MOV = {}
FRENTE = {'Gondola_B': 90, 'Fridge_': 90, 'PrintRack_': 90, 'VendingMachine_': 90, 'SelfCheckout_': 90, 'Bench_': 90, 'GondolaEnd_': 0}      # lado da frente das pecas do mercado que nao olham para -Y


def faz_modelos():
    for k in CASCA:
        for f in (0, 1): salva('casca_%s_%d' % (k, f), casca(k, bool(f)))
    for n, M in (('vitrine_luxo', vitrine(corpo='azul_navio')), ('vitrine', vitrine(borda='aco')), ('arara_0', arara(0)), ('arara_1', arara(3)), ('estante_roupa', estante()), ('painel_ferramentas', painel()), ('escrivaninha', escrivaninha()), ('pneus', pneus()), ('quadro_joia', quadro_joia()), ('quadro_casas', quadro_casas()), ('quadro_loteria', quadro_loteria()), ('quadro_moda', quadro_moda()), ('adega', adega()), ('gondola_ferragem', gondola_ferragem()), ('guiche_1', guiche(1)), ('guiche_2', guiche(2)), ('guiche_3', guiche(3)), ('corda_amarela', corda('amarelo', FILA_Y[1] - FILA_Y[0])), ('corda_azul', corda('azul_claro', FILA_Y[1] - FILA_Y[0]))): MOV[n] = salva(n, M, col=True)
    log('modelos ok')


# ------------------------------------------------ conjuntos
ALT_A, ALT_B = (.17, .60, 1.03, 1.47), (.17, .59, 1.01, 1.44, 1.87)
GRANDES = dict(bebida='CMNKA', farmacia='FNG', geral='ABCEFGKLMNO', ferragem='AEKM'); PEQ = 'DHIJPQRS'


def enche(s, x, y, olha, alturas, tipo, k0, w=1.0):
    """mercadoria nas prateleiras: costas em x,y; as pecas de 1,9 m sao encaixadas certinho na largura"""
    ls = GRANDES[tipo]
    for k, h in enumerate(alturas): s.p('m:ShelfFill_' + ls[(k + k0) % len(ls)], x, y, olha, h + .006, 'b')


def gondola(s, x, y, tipo, k0=0):
    """ilha de 2 lados ao longo de y, com ponta dos dois lados: ocupa 1,2 x 2,9 m"""
    s.p('m:Gondola_A', x, y, 0)
    for q in (-1, 1): enche(s, x + q * .06, y, 0 if q > 0 else 180, ALT_A, tipo, k0 + (q > 0) * 3)
    for q in (-1, 1):
        s.p('m:GondolaEnd_A', x, y + q * 1.21, 90 * q)
        for k, h in enumerate((.17, .60, 1.03, 1.47)): s.p('m:ShelfFill_' + PEQ[(k0 + k + (q > 0) * 4) % 8], x, y + q * 1.03, 90 * q, h + .006, 'b')


def parede_gondola(s, q, y, tipo, k0=0):
    """estante de parede (q = -1 esquerda, 1 direita)"""
    s.p('m:Gondola_B', q * (X - .03), y, 180 if q > 0 else 0, 0, 'b'); enche(s, q * (X - .09), y, 180 if q > 0 else 0, ALT_B, tipo, k0)


def mercado(s, tipo):
    for x in (-2.75, 2.75):
        if tipo == 'ferragem': s.poe(MOV['gondola_ferragem'], x, -1.2, Z, 0, 'Ilha', colide=True)
        else: gondola(s, x, -1.2, tipo, 0 if x < 0 else 5)
    for x, n in ((-2.75, 'A'), (2.75, 'C')): s.p('m:AisleSign_' + n, x, -1.2, -90, topo=True)
    s.p('m:BasketStand_A', 1.75, -4.7, 90); s.p('m:DoorMat_A', 0, -4.6)
    for x in (-1.45, 1.45): s.p('m:SecurityGate_A', x, -4.95, 90)
    s.p('m:FireExtinguisher_A', X - .05, 2.6, 180, .75, 'b'); s.p('m:WallClock_A', 5.9, Y - .05, -90, 2.45, 'b')
    s.luz(-3.4, -1.5, 3.0, 26, 900, (255, 246, 232)); s.luz(3.4, -1.5, 3.0, 26, 900, (255, 246, 232)); s.luz(1.5, 3.4, 3.0, 20, 700, (255, 246, 232))


def atras(s, tipo, k0=0):      # parede atras do balcao: tres estantes cheias
    for i, x in enumerate((-1.05, .98, 3.01)): s.p('m:Gondola_B', x, Y - .03, -90, 0, 'b'); enche(s, x, Y - .09, -90, ALT_B, tipo, k0 + 2 * i)


# ------------------------------------------------ um ambiente por tipo de loja
def t_bebida(s):
    mercado(s, 'bebida'); atras(s, 'bebida')
    for i, y in enumerate((-3.6, -1.58, .44)): s.p('m:Fridge_' + 'AB'[i % 2], X - .03, y, 180, 0, 'b')
    for i, y in enumerate((-3.0, -.98)): parede_gondola(s, -1, y, 'bebida', i * 2)
    s.p('m:CrateStack_B', -4.4, -4.6, 20); s.p('m:CrateStack_C', -5.1, -4.7, -10); s.p('m:CrateStack_A', 5.6, 3.6, 0); s.p('m:NeonSign_A', 5.75, Y - .03, -90, 1.5, 'b')


def t_farmacia(s):
    mercado(s, 'farmacia'); atras(s, 'farmacia'); s.poe(MOV['vitrine'], 6.32, -1.95, Z, -90, 'Vitrine', colide=True); s.poe(MOV['vitrine'], -6.32, -1.95, Z, 90, 'Vitrine', colide=True); parede_gondola(s, 1, .25, 'farmacia', 1); parede_gondola(s, -1, .25, 'farmacia', 3)
    s.p('m:FirstAidBox_A', 5.9, Y - .05, -90, 1.6, 'b'); s.p('p:Plant_Aspidistra_Pot', -5.9, -4.5, 60, esc=.8); s.p('m:Bench_A', 4.3, -4.6, 90)


def t_depart(s):
    mercado(s, 'geral'); atras(s, 'geral'); s.p('m:SelfCheckout_A', -6.3, 1.0, 0)
    for i, y in enumerate((-3.6, -1.58)): parede_gondola(s, -1, y, 'geral', i * 3); parede_gondola(s, 1, y, 'geral', i * 3 + 5)
    s.p('m:ProduceStand_A', X - .1, .55, 180, 0, 'b'); s.p('m:ShoppingCart_A', 4.2, -4.6, 0); s.p('m:ShoppingCart_A', 4.75, -4.6, 0); s.p('m:PrintRack_C', -4.4, -4.95, 90, 0, 'b'); s.p('m:Poster_A', 5.9, Y - .03, -90, 1.4, 'b')


def t_ferragem(s):
    mercado(s, 'ferragem')
    for x in (-1.05, .98, 3.01): s.p('m:StorageRack_A', x, Y - .05, -90, 0, 'b')
    for q in (-1, 1): s.poe(MOV['vitrine'], q * 6.32, -1.95, Z, -90 * q, 'Vitrine', colide=True); s.poe(MOV['painel_ferramentas'], q * (X - .02), -1.95, Z + 1.35, -90 * q, 'Painel'); s.p('m:StorageRack_A', q * (X - .05), .35, 180 if q > 0 else 0, 0, 'b')
    s.p('m:StepLadder_A', -5.6, -4.5, 60); s.p('m:CardboardBoxes_A', 5.7, -4.6, 100); s.p('m:TrafficCone_A', 4.8, -4.7); s.p('m:CardboardBoxes_B', 5.8, 3.8, -90)


def t_oficina(s):
    for q in (-1, 1): s.poe(MOV['vitrine'], q * 6.32, -1.95, Z, -90 * q, 'Vitrine', colide=True); s.poe(MOV['painel_ferramentas'], q * (X - .02), -1.95, Z + 1.35, -90 * q, 'Painel'); s.p('m:StorageRack_A', q * (X - .05), .35, 180 if q > 0 else 0, 0, 'b')
    for i, x in enumerate((-1.05, .98, 3.01)): s.p('m:StorageRack_A', x, Y - .05, -90, 0, 'b')
    for x, y in ((-3.2, -4.6), (-3.95, -4.6), (-3.6, -3.95), (3.4, -4.6), (4.15, -4.6)): s.poe(MOV['pneus'], x, y, Z, 0, 'Pneus', colide=True)
    s.p('m:PalletJack_A', 3.0, -1.0, 20); s.p('m:TrafficCone_A', -2.2, -4.7); s.p('m:StepLadder_A', 5.8, -4.4, 150); s.p('d:Refrigerator_Round_Shoulder', 5.8, Y - .06, -90, 0, 'b'); s.p('d:Calendar_Wall', 4.6, Y - .03, -90, 1.5, 'b')
    s.p('m:WetFloorSign_A', -3.0, .4, 40); s.luz(-3.4, -1.5, 3.0, 24, 900, (225, 238, 255)); s.luz(3.4, -1.5, 3.0, 24, 900, (225, 238, 255)); s.luz(1.5, 3.4, 3.0, 18, 700, (225, 238, 255))


def t_joia(s):
    for q in (-1, 1):
        s.poe(MOV['vitrine_luxo'], q * 6.32, -1.95, Z, -90 * q, 'Vitrine', colide=True); s.poe(MOV['vitrine_luxo'], q * 6.32, .2, Z, -90 * q, 'Vitrine', colide=True); s.poe(MOV['vitrine_luxo'], q * 2.75, -1.3, Z, -90 * q, 'Vitrine', colide=True)
        s.p('p:Plant_Aspidistra_Pot', q * 5.9, -4.5, 90, esc=.85); s.p('m:ConvexMirror_A', q * (X - .05), -.9, 180 if q > 0 else 0, 1.7, 'b')
        for y in (-3.0, .1): s.p('p:Pendant_Globe_Opal', q * 2.75, y - .1, topo=True)
    for x in (-.6, 1.5, 3.6): s.poe(MOV['vitrine_luxo'], x, Y - .34, Z, 0, 'Vitrine', colide=True); quadro(s, 'joia', x, Y - .03, -90)
    s.p('p:Clock_Wall_Brass_600', 5.8, Y - .03, -90, 2.2, 'b'); s.p('p:Doormat_Brass_Edge', 0, -4.5); s.luz(-3.2, -1.3, 2.9, 30, 850, (255, 226, 180)); s.luz(3.2, -1.3, 2.9, 30, 850, (255, 226, 180)); s.luz(1.5, 3.6, 2.9, 22, 700, (255, 226, 180))


def t_armas(s):
    AK, ES = E.load_asset('/Game/Modelos/ak47/SM_ak47'), E.load_asset('/Game/Modelos/escopeta2/SM_escopeta2'); b = AK.get_bounding_box(); comp = b.max.x - b.min.x > b.max.y - b.min.y
    for q in (-1, 1):
        s.poe(MOV['vitrine'], q * 6.32, -1.95, Z, -90 * q, 'Vitrine', colide=True); s.poe(MOV['vitrine'], q * 6.32, .2, Z, -90 * q, 'Vitrine', colide=True); s.poe(MOV['vitrine'], q * 2.75, -1.3, Z, -90 * q, 'Vitrine', colide=True)
        s.poe(MOV['painel_ferramentas'], q * (X - .02), .2, Z + 1.35, -90 * q, 'Painel')
    for i, x in enumerate((-.9, 1.3, 3.5)):
        s.p('m:Gondola_B', x if i else -1.05, Y - .03, -90, 0, 'b')
        for h in (1.14, 1.57, 2.0): s.poe((AK, ES)[(i + int(h)) % 2], x, Y - .22, Z + h, 0 if comp else 90, 'Arma na parede')
    s.p('m:RollCage_A', -5.9, -4.5, 0); s.p('m:CrateStack_A', 5.8, -4.5, 0); s.p('m:CrateStack_C', 5.8, 3.8, 0); s.p('m:NoticeBoard_A', 5.7, Y - .03, -90, 1.4, 'b'); s.p('m:DoorMat_A', 0, -4.6)
    s.luz(-3.2, -1.3, 2.9, 24, 850, (255, 220, 175)); s.luz(3.2, -1.3, 2.9, 24, 850, (255, 220, 175)); s.luz(1.5, 3.6, 2.9, 22, 700, (255, 220, 175))


def t_roupa(s):
    for q in (-1, 1):
        s.poe(MOV['vitrine'], q * 6.32, -1.95, Z, -90 * q, 'Vitrine', colide=True); s.poe(MOV['estante_roupa'], q * (X - .03), .3, Z, -90 * q, 'Estante', colide=True)
        for i, y in enumerate((-2.4, -.2)): s.poe(MOV['arara_%d' % ((i + (q > 0)) % 2)], q * 2.75, y, Z, 90, 'Arara', colide=True)
        s.p('p:Plant_Aspidistra_Pot', q * 5.9, -4.5, 90, esc=.85); s.p('d:Coat_Rail_Hat_Coat', q * (X - .03), -1.95, 180 if q > 0 else 0, 1.35, 'b', .8)
    for x in (-1.0, 1.05, 3.1): s.poe(MOV['estante_roupa'], x, Y - .03, Z, 0, 'Estante', colide=True)
    s.p('p:Doormat_Brass_Edge', 0, -4.5); s.p('m:Bench_A', -4.3, -4.6, 90); quadro(s, 'moda', 5.2, Y - .03, -90); quadro(s, 'moda', 6.15, Y - .03, -90); s.luz(-3.2, -1.3, 2.9, 28, 850, (255, 236, 210)); s.luz(3.2, -1.3, 2.9, 28, 850, (255, 236, 210)); s.luz(1.5, 3.6, 2.9, 20, 700, (255, 236, 210))


# loterica: 3 guiches no balcao, fila comum e preferencial separadas por cordas, caixas eletronicos na parede esquerda (3b_caixas.py). As pessoas estao em cidade/3_povoar.py (LOTERICA)
GUICHES, CORDAS, FILA_Y = (-.83, 1.5, 3.83), (1.55, 2.55, 3.55), (-3.0, .6)


def guiche(n):          # vidro do guiche em cima do balcao, com o numero: 2,2 m de largura, origem no tampo; frente em -Y
    M = malha.Malha(); w, h = 2.2, 1.0
    for q in (-1, 1): M.caixa(q * w / 2, 0, 0, .05, .5, h + .32, 'cont_verde', fundo=True); M.caixa(q * .72, 0, .2, .74, .02, h - .2, 'vidro_loja', fundo=True)
    M.caixa(0, 0, h, w, .1, .32, 'cont_verde', fundo=True); M.caixa(0, 0, .5, .7, .02, h - .5, 'vidro_loja', fundo=True)
    for i in range(n): M.caixa(-.09 * (n - 1) + .18 * i, -.06, h + .07, .07, .02, .18, 'amarelo', fundo=True)
    M.caixa(-.72, -.06, h + .1, .3, .02, .12, 'luz', fundo=True); return M


def corda(cor, comp):   # separador de fila ao longo de y: pedestais a cada 1,2 m
    M = malha.Malha(); n = round(comp / 1.2)
    for i in range(n + 1):
        y = comp * i / n; M.cilindro(0, y, 0, .15, .03, 'escuro', 14); M.cilindro(0, y, .03, .025, .9, 'aco', 10); M.cilindro(0, y, .93, .04, .06, 'aco', 10)
        if i < n: M.caixa(0, y + comp / n / 2, .84, .01, comp / n, .06, cor, fundo=True)
    return M


def letreiro(s, texto, x, y, z, olha, tam, cor):
    q = AS.spawn_actor_from_class(unreal.TextRenderActor, s.v(x, y, z), unreal.Rotator(0, 0, s.g + olha), False); q.set_actor_label('Letreiro ' + texto); q.set_folder_path('Interiores/' + s.nome)
    for k, v in dict(text=texto, world_size=tam, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255)).items(): q.text_render.set_editor_property(k, v)
    q.text_render.set_editor_property('ld_max_draw_distance', 3500.0)


def t_loterica(s):
    for i, x in enumerate(GUICHES): s.poe(MOV['guiche_%d' % (i + 1)], x, 2.45, 1.125, 0, 'Guiche', colide=True); letreiro(s, 'CAIXA %d' % (i + 1), x, 2.3, 2.62, -90, 17.0, (20, 110, 60))
    for i, x in enumerate(CORDAS): s.poe(MOV['corda_%s' % ('azul' if i == 2 else 'amarela')], x, FILA_Y[0], Z, 0, 'Separador da fila', colide=True)
    letreiro(s, 'FILA COMUM', (CORDAS[0] + CORDAS[1]) / 2, FILA_Y[0], 2.75, -90, 13.0, (200, 120, 0)); letreiro(s, 'PREFERENCIAL', (CORDAS[1] + CORDAS[2]) / 2, FILA_Y[0], 2.75, -90, 13.0, (20, 70, 170))
    letreiro(s, 'CAIXA ELETRÔNICO', -X + .04, -1.9, 2.75, 0, 20.0, (20, 70, 170))
    for y in (-3.3, -1.2): s.p('m:Bench_A', X - .5, y, 180)
    for y in (-2.25, .4): quadro(s, 'loteria', X - .03, y, 180)
    quadro(s, 'loteria', -X + .03, .45, 0)
    for x in (-1.0, .33, 2.67, 4.6): quadro(s, 'loteria', x, Y - .03, -90, 1.75)
    for x in (-4.1, -2.9): s.p('m:PrintRack_A', x, 1.06, -90, 0, 'b')      # na parede da sala do cofre (3s_sala.py); atras do balcao fica livre para chegar na porta dela
    s.p('m:NoticeBoard_A', 5.8, Y - .03, -90, 1.4, 'b'); s.p('m:VendingMachine_A', -3.0, -4.95, 90, 0, 'b'); s.p('m:TrashBin_A', -4.1, -4.9, 90); s.p('p:Plant_Aspidistra_Pot', 5.9, -4.7, 90, esc=.8)
    s.p('m:WallClock_A', 5.8, Y - .05, -90, 2.45, 'b'); s.p('m:DoorMat_A', 0, -4.6); s.luz(-3.2, -1.3, 2.9, 28, 850, (255, 250, 238)); s.luz(3.2, -1.3, 2.9, 28, 850, (255, 250, 238)); s.luz(1.5, 3.6, 2.9, 20, 700, (255, 250, 238))


def t_imob(s):
    for q in (-1, 1):
        for y in (-3.2, -.6): s.poe(MOV['escrivaninha'], q * 4.6, y, Z, 90 * q, 'Mesa de atendimento', colide=True); s.p('p:Chair_Bentwood_Cane', q * 3.85, y, 0 if q > 0 else 180); s.p('p:Chair_Bentwood_Cane', q * 5.4, y, 180 if q > 0 else 0)
        s.p('p:Plant_Aspidistra_Pot', q * 6.0, 1.3, 90, esc=.85)
        for y, n in ((-3.2, 'Print_Framed_Loaves'), (-.6, 'Print_Framed_Wheat')): quadro(s, 'casas', q * (X - .03), y, 180 if q > 0 else 0, 1.3)
    for x in (-1.2, .4, 2.0, 3.6): quadro(s, 'casas', x, Y - .03, -90)
    s.p('d:Coffee_Urn_Chrome', 4.6, 2.75, -90, 1.12); s.p('p:Clock_Wall_Brass_600', 5.8, Y - .03, -90, 2.2, 'b'); s.p('p:Doormat_Brass_Edge', 0, -4.5); s.luz(-3.4, -1.6, 2.9, 26, 850, (255, 238, 214)); s.luz(3.4, -1.6, 2.9, 26, 850, (255, 238, 214)); s.luz(1.5, 3.6, 2.9, 18, 700, (255, 238, 214))


def mesas(s, mesa, cadeira, dist, lampada, fechada):
    for x, y in malha.MESAS:
        s.p(mesa, x, y, 90)
        for q in (-1, 1): s.p(cadeira, x + q * dist, y, 180 if q > 0 else 0)
        s.p(lampada, x, y, topo=True)


def t_diner(s):
    mesas(s, 'd:Table_Booth_Laminate', 'd:Bench_Booth_Red', .80, 'd:Pendant_Enamel_Red', True)
    for x in (2.2, 3.0, 3.8, 4.6): s.p('d:Stool_Counter_Chrome_Red', x, 1.68)
    s.p('d:Back_Bar_Cabinet_4m', .05, Y - .03, -90, 0, 'b'); s.p('d:Splash_Quilted_Steel_4m', .05, Y - .02, -90, .97, 'b'); s.p('d:Range_Griddle_Steel_1m5', 2.9, Y - .03, -90, 0, 'b'); s.p('d:Hood_Canopy_Steel_1m7', 2.9, Y - .02, -90, 2.05, 'b'); s.p('d:Refrigerator_Round_Shoulder', 4.2, Y - .03, -90, 0, 'b'); s.p('d:Sink_Double_Bowl_Steel', 5.6, Y - .03, -90, 0, 'b')
    for n, x in (('Coffee_Urn_Chrome', -1.6), ('Milkshake_Mixer_Jade', -1.15), ('Soda_Fountain_Three_Tap', -.6), ('Toaster_Two_Slot_Chrome', -.05), ('Stack_Cups_China', .4), ('Stack_Plates_China', .75), ('Pie_Case_Glass_Three_Shelf', 1.45)): s.p('d:' + n, x, 4.86, -90, .966)
    s.p('d:Shelf_Ware_Chrome_2m9', -.3, Y - .03, -90, 1.72, 'b')
    for i in range(7): s.p('d:' + ('Stack_Plates_China', 'Stack_Cups_China', 'Tray_Tumblers_Glass')[i % 3], -1.5 + i * .4, Y - .17, -90, 1.902 + .003)
    for n, x in (('Breakfast', -1.45), ('Grill', -.1), ('Fountain', 1.25)): s.p('d:Menu_Board_' + n, x, Y - .03, -90, 2.4, 'b')
    for x in (2.45, 3.25): s.p('d:Napkin_Dispenser_Chrome', x, 2.35, -90, 1.122); s.p('d:Bottle_Ketchup_Glass', x + .15, 2.33, -90, 1.122); s.p('d:Bottle_Mustard_Glass', x + .23, 2.36, -90, 1.122)
    s.p('d:Pie_Dome_Cherry', 4.75, 2.45, -90, 1.122); s.p('d:Jukebox_Starlane_40', X - .06, .75, 180, 0, 'b'); s.p('d:Gumball_Machine_Red', -1.75, -4.8); s.p('d:Bin_Swing_Top_Red', 1.75, -4.8); s.p('d:Doormat_Rubber_Ribbed', 0, -4.6, esc=1.6); s.p('d:Coat_Rail_Hat_Coat', -X + .03, .2, 0, .69, 'b')
    for x, y, g, n in ((-X + .03, -2.35, 0, 'Milk_Shakes'), (X - .03, -2.35, 180, 'Fresh_Pie'), (X - .03, 1.95, 180, 'Sock_Hop')): s.p('d:Poster_' + n, x, y, g, 1.4, 'b')
    s.p('d:Clock_Wall_Neon', 4.6, Y - .03, -90, 2.35, 'b'); s.p('d:Payphone_Wall_Three_Slot', -4.6, Y - .03, -90, 1.2, 'b')
    for x in (-.5, 1.5, 3.5): s.p('d:Pendant_Globe_Opal_Chrome', x, 2.5, topo=True)
    for x, y in malha.MESAS: s.p('d:Napkin_Dispenser_Chrome', x, y + .52, 90, .746); s.p('d:Shakers_Salt_Pepper', x + .12, y + .54, 90, .746); s.p('d:Menu_Card_Holder', x - .13, y + .54, 90, .746)
    s.luz(-4.6, -1.2, 2.5, 26, 750, (255, 214, 160)); s.luz(4.6, -2.0, 2.5, 26, 750, (255, 214, 160)); s.luz(1.4, 3.2, 2.9, 26, 800, (255, 232, 205)); s.luz(0, -2.0, 3.0, 14, 700, (255, 225, 190))


def t_padaria(s, forno=True, peixe=False):
    mesas(s, 'p:Table_Cafe_Marble_Iron', 'p:Chair_Bentwood_Cane', .70, 'p:Pendant_Enamel_Green', False)
    if forno: s.p('p:Oven_Three_Deck', 5.68, Y - .03, -90, 0, 'b'); s.p('p:Rack_Trolley_Nine', 5.9, 3.0, -90); s.p('p:Peel_Wood', 4.55, Y - .1, -90, 0, 'b')
    else: s.p('d:Range_Griddle_Steel_1m5', 5.75, Y - .03, -90, 0, 'b'); s.p('d:Hood_Canopy_Steel_1m7', 5.75, Y - .02, -90, 2.05, 'b')
    for x in (-1.25, .4): s.p('p:Bread_Wall_Oak_1600', x, Y - .03, -90, 0, 'b') if forno else s.poe(MOV['adega'], x, Y - .03, Z, 0, 'Adega', colide=True)
    if forno:      # paes nas prateleiras inclinadas nao ficam em pe sozinhos: ficam nos cestos de baixo
        for i, x in enumerate((-1.75, -1.25, -.75, -.1, .4, .9)): s.p('p:Basket_Bread_Oval', x, Y - .3, -90, .422, esc=.95); s.p('p:' + ('Loaf_Round_A', 'Loaf_Round_B', 'Loaf_Round_C')[i % 3], x, Y - .3, 20 * i, .45); [s.p('p:Loaf_Round_' + 'ABC'[(i + k) % 3], x, Y - .22, 40 * i, h + .02, esc=.9) for k, h in enumerate((.98, 1.34, 1.70))]
    s.p('p:Board_Prices_Chalk', -.4, Y - .03, -90, 2.68, 'b'); s.p('p:Shelf_Wall_Maple_1250', 2.2, Y - .03, -90, 1.5, 'b'); s.p('p:Shelf_Wall_Maple_1250', 3.6, Y - .03, -90, 1.5, 'b'); s.p('d:Table_Prep_Steel_1m8', 2.9, Y - .05, -90, 0, 'b')
    for i in range(8): s.p('p:' + ('Jar_Glass_Flour', 'Jar_Glass_Grain', 'Jar_Glass_Sugar')[i % 3], 1.75 + i * .33 + (.1 if i > 3 else 0), Y - .16, -90, 1.732)
    for n, x in (('Scale_Dough_Dial', 2.3), ('Bowl_Mixing_White', 2.75), ('Dough_Ball_A', 3.15), ('Dough_Ball_B', 3.4), ('Rolling_Pin_Maple', 3.0)): s.p('p:' + n, x, Y - (.6 if 'Pin' in n else .35), -90, .905)
    for x in (1.35, 2.95): s.p('p:Pastry_Case_Oak_Brass_1500', X - .42, .2 if x < 2 else 1.75, 180) if x < 2 or not peixe else None
    s.p('p:Plant_Aspidistra_Pot', -3.0, -4.6, 90, esc=.8); s.p('p:Plant_Aspidistra_Pot', 3.0, -4.6, 90, esc=.8); s.p('p:Doormat_Brass_Edge', 0, -4.5); s.p('p:Waste_Bin_Brass', 1.75, -4.9); s.p('p:Pavement_Board_Chalk', -1.75, -4.4, -90)
    for x, y, g, n in ((-X + .03, -2.35, 0, 'Loaves'), (-X + .03, .15, 0, 'Wheat'), (X - .03, -2.35, 180, 'Wheat')): s.p('p:Print_Framed_' + n, x, y, g, 1.4, 'b')
    s.p('p:Clock_Wall_Brass_600', -5.0, Y - .03, -90, 2.2, 'b')
    for x in (-.5, 1.5, 3.5): s.p('p:Pendant_Globe_Opal', x, 2.5, topo=True)
    for n, x in (('Cake_Stand_Porcelain', 2.3), ('Vase_Daisies', 1.95), ('Scale_Counter_Brass_Pans', 4.75)): s.p('p:' + n, x, 2.45, -90, 1.122)
    s.p('p:Cake_Layer_Chocolate', 2.3, 2.45, -90, 1.252); s.p('p:Cake_Dome_Glass', 2.3, 2.45, -90, 1.25)
    if forno: s.p('p:Sack_Flour_Open_Scoop', 4.6, 3.7, -90); s.p('p:Basket_Floor_Round_Tall', -4.9, 4.6, -90)
    for i, (x, y) in enumerate(malha.MESAS):
        s.p('p:Vase_Daisies', x, y + .16, 90, .752, esc=.8)
        for q in (-1, 1): s.p('p:Cup_Coffee_Saucer', x + q * .17, y - .12, 90, .752); s.p('p:Plate_Dessert', x + q * .14, y + .07, 90, .752, esc=.8) if i % 2 else None
    s.luz(-4.6, -1.2, 2.5, 26, 750, (255, 212, 160)); s.luz(4.6, -2.0, 2.5, 26, 750, (255, 212, 160)); s.luz(1.4, 3.2, 2.9, 24, 800, (255, 226, 190)); s.luz(0, -2.0, 3.0, 14, 700, (255, 222, 185))


TEMA = dict(burger=('diner', t_diner), lanche=('diner', t_diner), pizza=('padaria', t_padaria), restaurante=('padaria', lambda s: t_padaria(s, False)), mar=('mar', lambda s: t_padaria(s, False, True)), bebida=('mercado', t_bebida), farmacia=('farmacia', t_farmacia), depart=('mercado', t_depart),
            ferragem=('oficina', t_ferragem), oficina=('oficina', t_oficina), joia=('luxo', t_joia), armas=('armas', t_armas), roupa=('roupa', t_roupa), loterica=('loterica', t_loterica), imob=('escritorio', t_imob))

try:
    faz_modelos()
    if os.environ.get('SO_PREPARA'): [peca(n) for n in PECA]; raise SystemExit
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); al = AS.get_all_level_actors(); AS.destroy_actors([a for a in al if str(a.get_folder_path()).startswith('Interiores')])
    pred = {(round(a.get_actor_location().x), round(a.get_actor_location().y)): a for a in al if isinstance(a, unreal.StaticMeshActor) and a.actor_has_tag('Local')}; soma = collections.Counter(); lamp = [a for a in al if isinstance(a, unreal.PointLight) and not str(a.get_folder_path()).startswith('Interiores')]; mexidas = 0
    for l in L['locais']:
        if l['tipo'] != 'loja': continue
        s = Loja(l); cx, cy = escala.centro(l); a = pred.get((round((cx - OX) * 100), round((cy - OY) * 100)))
        if a is None: log('SEM PREDIO', s.nome); continue
        c = a.static_mesh_component; fundos = 'fundos' in c.static_mesh.get_name(); k, f = TEMA.get(l['tema'], ('escritorio', t_imob)); s.poe(E.load_asset(PM + 'casca_%s_%d' % (k, fundos)), 0, 0, 0, 0, 'Interior', corte=5000.0)
        for slot, m in (('porta', CASCA[k][5]), ('marmore', CASCA[k][6])):
            i = c.get_material_index(slot)
            if i >= 0: c.set_material(i, mat(m))
        f(s); soma[l['tema']] += s.n
        for q in lamp:      # lampada antiga da loja (mapa/ue_4_nivel.py, 3k_lojas.py): o tubo de 3 m aparecia refletido na vitrine como um risco branco
            if q.get_distance_to(a) < 620: c = q.point_light_component; c.set_editor_property('source_length', 0.0); c.set_editor_property('intensity', 14.0); mexidas += 1
    log('lampadas antigas', mexidas); log('interiores', len(soma), 'pecas', sum(soma.values()), dict(soma)); log('salvo', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
except SystemExit: pass
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
