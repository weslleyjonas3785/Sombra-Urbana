# -*- coding: utf-8 -*-
"""ROTEIROS DE JOGO (roda dentro do jogo; use jogar.ps1 <roteiro>). Cada roteiro e uma funcao que devolve segundos de espera (yield).
As teclas vao por mensagem so para a janela do jogo; o resto usa as mesmas variaveis e funcoes dos Blueprints."""
import ctypes, json, math, os, time, unreal
from ctypes import wintypes
P = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')).replace(chr(92), '/') + '/'; SAI = os.environ['JOGO_SAIDA']
L = json.load(open(P + 'Ferramentas/mapa/layout.json', encoding='utf-8')); G = unreal.GameplayStatics; U = ctypes.windll.user32
U.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
VK = dict(E=0x45, G=0x47, R=0x52, Q=0x51, F=0x46, M=0x4D, W=0x57, P=0x50, TAB=9, SHIFT=0x10, C=0x43, B=0x42); VK.update({str(i): 0x30 + i for i in range(10)})
MOUSE = dict(ESQ=(0x201, 0x202, 1), DIR=(0x204, 0x205, 2))


def diz(*a):
    with open(SAI, 'a', encoding='utf-8') as f: f.write(' '.join(str(x) for x in a) + '\n')


def janela():
    acha = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def f(h, _):
        q = wintypes.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(q))
        if q.value == os.getpid() and U.IsWindowVisible(h): acha.append(h)
        return True
    U.EnumWindows(f, 0); return acha[0]


NOME = dict(TAB='Bolsa', P='Pausa', SHIFT='Corre', C='Agacha', B='Bau', W='Frente', S='Tras', A='Esq', D='Dir', ESQ='Tiro', DIR='Mira'); NOME.update(zip('012345', ('Zero', 'Um', 'Dois', 'Tres', 'Quatro', 'Cinco')))


TECLAS = [q.split('=')[0] for l in open(P + 'Ferramentas/roubo/jogador.bp', encoding='utf-8') if l.startswith('teclas') for q in l.split()[1:]]


def baixa(k): chama('Finge', TECLAS.index(NOME.get(k, k)), True)      # o Blueprint acha que a tecla esta apertada; o teclado e o mouse de verdade ficam livres
def solta(k): chama('Finge', TECLAS.index(NOME.get(k, k)), False)
def aperta(k, t=.12): baixa(k); yield t; solta(k); yield .15


def clique(k, x, y):
    chama('FingeMouse', float(x), float(y), o=PC.get_hud()); yield .15; yield from aperta(k, .06)

H = [0]; J = W = PC = None
g = lambda n, o=None: (o or J).get_editor_property(n)
# nunca use set_editor_property no jogador durante o teste: a Unreal remonta o ator e solta a mascara e a arma
chama = lambda n, *a, o=None: (o or J).call_method(n, a)
V = lambda x, y, z: unreal.Vector((x - 1008) * 100, (y - 567) * 100, z)
todos = lambda c: G.get_all_actors_of_class(W, unreal.load_class(None, '%s.%s_C' % (c, c.split('/')[-1])))
PED, CAR, POL, COI = '/Game/Cidade/BP_Pedestre', '/Game/Cidade/BP_Carro', '/Game/Roubo/BP_Policial', '/Game/Roubo/BP_Coisa'
dist = lambda a, b=None: (a.get_actor_location() - (b or J).get_actor_location()).length() / 100


def foto(n): diz('FOTO ' + n); unreal.SystemLibrary.execute_console_command(W, 'shot showui'); yield .6


def olha(alvo, baixo=-8):
    d = (alvo if isinstance(alvo, unreal.Vector) else alvo.get_actor_location()) - J.get_actor_location(); PC.set_control_rotation(unreal.Rotator(0, baixo, math.degrees(math.atan2(d.y, d.x))))


def vai(p, z=100): J.set_actor_location(p + unreal.Vector(0, 0, z), False, True)


def perto(p, m, ang=None):
    """poe o jogador a m metros da pessoa, na frente dela"""
    f = p.get_actor_forward_vector() if ang is None else unreal.Vector(math.cos(ang), math.sin(ang), 0); q = p.get_actor_location() + f * m * 100
    r = unreal.SystemLibrary.line_trace_single(W, q + unreal.Vector(0, 0, 150), q - unreal.Vector(0, 0, 400), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    vai(unreal.Vector(q.x, q.y, r.to_tuple()[4].z if r else q.z)); olha(p)


def local(tema, x, y, z=0, k=0):
    l = [q for q in L['locais'] if q['tema'] == tema][k]; c, q = math.cos(l['ang']), math.sin(l['ang']); return V(l['x'] + x * c - y * q, l['y'] + x * q + y * c, (l['z'] + z) * 100)


def estado(t): diz('  %-26s tela %d modo %s arma %d acao %d procurado %d forca %d vida %.0f R$ %d itens %s dica "%s" aviso "%s"' % (t, g('Tela'), g('Modo'), g('Arma'), g('Acao'), g('Procurado'), g('Forca'), g('Vida'), g('Dinheiro'), list(g('ItNome')), g('Dica') if g('TemAlvo') else '', g('Aviso')))


def pega_arma(n):
    if n > 1 and g('RapArma') != n: chama('PoeRapido', list(g('GrId')).index(n + 4), 2); yield .2
    if g('Arma') != n: yield from aperta('1' if n == 1 else '2'); yield .5


def espera_acao(m=20):
    t0 = time.time()
    while g('Acao') and time.time() - t0 < m: yield .1
    yield .3


V0 = unreal.Vector


def comeca(modo=True, arma=None, rico=True):
    """comeca partida nova num jogo salvo so de teste (nao mexe no do jogador)"""
    chama('UsaSlot', 'Teste'); chama('Clica', 0); yield 2.5
    if rico: chama('Trapaca')
    if modo:
        yield from aperta('G', 1.0); yield 6.4
        if not g('Modo'): diz('FALHOU: G nao ligou o modo roubo'); chama('BotaMascara', True); yield .3
    if arma:
        yield from pega_arma(arma)
        diz('arma', g('Arma'))


def chao(x, y, alto=9000):
    r = unreal.SystemLibrary.line_trace_single(W, V(x, y, alto), V(x, y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); return V(x, y, r.to_tuple()[4].z if r else 0)


def anda(seg, frente=True):
    """anda para onde a camera olha"""
    a0 = math.radians(PC.get_control_rotation().yaw); d = unreal.Vector(math.cos(a0), math.sin(a0), 0); t1 = time.time()
    while time.time() - t1 < seg: J.add_movement_input(d, 1.0 if frente else -1.0); yield 0


def osso(b, a=None): return (a or J).get_component_by_class(unreal.SkeletalMeshComponent).get_socket_location(b)
mundo = lambda: todos('/Game/Roubo/BP_Mundo')[0]


# ------------------------------------------------------------------ roteiros
def menu():
    estado('inicio'); yield from foto('menu'); yield 2.2; yield from foto('menu_depois')
    chama('UsaSlot', 'Teste'); chama('MudaTela', 2); yield .4; yield from foto('menu_ajustes'); ls = list(g('Linhas')); chama('Clica', 4); yield 1; diz('idioma', g('Idioma'), list(g('Linhas'))[4]); yield from foto('menu_ingles'); chama('Clica', 4); yield .6; yield from foto('menu_espanhol'); chama('Clica', 4); yield .3; diz('voltou', g('Idioma')); chama('MudaTela', 0); yield .3
    yield from comeca(False, None, False); estado('partida nova: sem nada'); yield from foto('jogador_sem_mascara')
    PC.set_control_rotation(unreal.Rotator(0, -5, PC.get_control_rotation().yaw + 160)); yield .5; yield from foto('jogador_frente')
    chama('Trapaca'); baixa('G'); yield .5; yield from foto('barra_g'); solta('G'); yield 6.5; estado('depois do G'); yield from foto('mascara_frente')
    for i in range(4): yield from pega_arma(i + 1); diz('arma', g('Arma')); yield from foto('arma_%d' % g('Arma'))
    baixa('DIR'); yield 1; diz('mirando', g('Mirando')); yield from foto('mirando'); solta('DIR'); yield .3
    yield from anda(1.2); yield from foto('correndo'); J.jump(); yield .35; yield from foto('pulo'); yield .8; yield from aperta('M'); yield .6; estado('mapa'); p = mundo(); diz('lugares', len(g('Lugar', p)), list(g('LugarVal', p)))
    chama('FingeMouse', 640.0, 300.0, o=PC.get_hud()); yield .2; yield from foto('mapa'); yield from aperta('M'); yield .3


def mochila():
    """vira bandido (abaixa, mochila no chao, balaclava, levanta), anda furtivo, espacos 1 a 4, Tab com arrastar e desvira"""
    yield from comeca(False, None, False); yaw = PC.get_control_rotation().yaw; PC.set_control_rotation(unreal.Rotator(0, -8, yaw + 205)); yield 1; yield from foto('cena_0'); baixa('G'); t0 = time.time()
    while g('Acao') != 20 and time.time() - t0 < 3: yield .02
    solta('G'); diz('cena', g('Acao')); ini = t0 = time.time(); fala = lambda: 'pe E %.0f D %.0f' % tuple(osso('Bip01-%s-Foot' % q).z - J.get_actor_location().z for q in 'LR')
    for k, q in enumerate((.9, 1.6, 2.6, 3.5, 4.0, 4.7, 5.6)):
        while g('AcaoT') < q and g('Acao') == 20: yield 0
        diz('t %.2f' % g('AcaoT'), 'passo', g('CenaP'), 'modo', g('Modo'), 'mochila', g('MocOnde'), fala()); unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO cena_%d' % (k + 1)); yield 0
    yield 1.4; estado('virou bandido'); diz('mochila', g('MocOnde')); yield from foto('furtivo_parado')
    a0 = math.radians(PC.get_control_rotation().yaw + 60); d = unreal.Vector(math.cos(a0), math.sin(a0), 0); t1 = time.time()
    while time.time() - t1 < 1.1: J.add_movement_input(d, 1.0); yield 0
    unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO furtivo_andando')
    while time.time() - t1 < 1.8: J.add_movement_input(d, 1.0); yield 0
    diz('velocidade furtivo', round(J.get_velocity().length()), fala()); yield .5
    for k in '1234': yield from aperta(k); yield .2; diz('vazio', k, g('Aviso'))
    chama('Trapaca'); yield .4; diz('rapidos', g('RapArma'), g('RapCom'), g('RapCura'), 'grade', list(zip(g('GrNome'), g('GrTam'), g('GrQt'))), 'usado', g('Usado')); yield from foto('slots_cheios')
    yield from aperta('2'); yield .6; diz('tecla 2: arma', g('Arma'), 'mochila', g('MocOnde')); yield from foto('arma_longa_mochila_costas'); yield from aperta('1'); yield .5; diz('tecla 1: arma', g('Arma')); yield from aperta('1'); yield .5; diz('guardou', g('Arma'))
    yield from aperta('TAB'); yield .5; diz('tela', g('Tela')); yield from foto('tab')
    ids = list(g('GrId')); tam = list(g('GrTam')); M = lambda x, y: chama('FingeMouse', x / 1.5, y / 1.5, o=PC.get_hud())
    def arrasta(id, n, nome=None):
        ids = list(g('GrId')); c = sum(list(g('GrTam'))[:ids.index(id)]); M(980 + 67 * (c % 9) + 30, 204 + 67 * (c // 9) + 30); yield .2; baixa('ESQ'); yield .2; M(600, (456, 556, 656, 786)[n - 1]); yield .25
        if nome: yield from foto(nome)
        solta('ESQ'); yield .3
    yield from arrasta(8, 2, 'arrastando'); diz('fuzil no 2:', g('RapArma')); yield from arrasta(14, 3); diz('energetico no 3:', g('RapCom')); yield from arrasta(23, 4); diz('kit no 4:', g('RapCura')); yield from arrasta(0, 4); diz('gazua no 4 recusa:', g('RapCura'), g('Aviso')); yield from foto('tab_depois'); yield from aperta('TAB'); yield .3; diz('fechou', g('Tela'))
    yield from aperta('3'); yield 1.2; estado('bebendo'); yield from foto('bebendo'); yield 2.4; chama('Ferir', 40.0); yield .2; yield from aperta('4'); yield 1.5; estado('kit'); yield from foto('kit'); yield 4; estado('curado')
    baixa('G'); yield 1.1; solta('G')
    for k, q in enumerate((1.2, 2.0, 3.0)):
        while g('AcaoT') < q and g('Acao') == 21: yield 0
        unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO volta_%d' % k); yield 0
    yield 2.4; estado('voltou ao normal'); yield from foto('normal')


def dinheiro():
    """macos de 260 mil, saldo so no notebook, caixa eletronico com cada ferramenta, registradora e cofre"""
    yield from comeca(True, None, False); zera = lambda: [chama('Muda', i, -99) for i in (0, 1, 24)]; grade = lambda: [(n, q) for n, i, q in zip(g('GrNome'), g('GrId'), g('GrQt')) if i == 50]
    T = todos(COI); at = [k for k in T if g('Tipo', k) == 18]; re = [k for k in T if g('Tipo', k) == 19]; diz('caixas eletronicos', len(at), 'registradoras', len(re)); estado('sem dinheiro'); yield from foto('d_tela')
    def frente(k, m=1.0): f = k.get_actor_forward_vector(); r = unreal.Vector(f.y, -f.x, 0); vai(k.get_actor_location() + r * m * 100, 100); olha(k, -10)
    fora = max(at, key=lambda k: min((k.get_actor_location() - b.get_actor_location()).length() for b in at if b != k))
    for id, k, n in ((-1, at[0], 'sem_nada'), (0, at[0], 'gazua'), (1, at[1], 'furadeira'), (24, fora, 'macarico')):
        zera(); yield .1
        if id >= 0: chama('Ganha', id)
        frente(k, .95); yield .8; estado(n); d0 = g('Dinheiro'); t0 = time.time(); yield from aperta('E'); yield 1.2
        if id < 0: diz('sem ferramenta:', g('Aviso')); yield from foto('d_atm'); continue
        diz(n, 'segundos', round(g('AcaoDur'), 1), g('BarraNome')); yield from foto('d_' + n)
        while g('Acao') == 3 and time.time() - t0 < 30: yield .05
        diz('abriu em %.1f s' % (time.time() - t0), 'acao', g('Acao'), g('BarraNome'), 'ferramenta sobrou', chama('Tenho', id)); yield 1.0; yield from foto('d_coleta_' + n); yield from espera_acao(); diz('ganhou R$', g('Dinheiro') - d0, 'tela', g('Tela'), 'grade', grade(), 'estado', g('Estado', k), 'ativo', g('Ativo', k))
    chama('Ganha', 1); k = re[0]; f = k.get_actor_forward_vector(); r = unreal.Vector(f.y, -f.x, 0); vai(k.get_actor_location() - r * 130, 0); olha(k, -10); yield .8; estado('registradora'); yield from aperta('E'); yield 1; yield from foto('d_registradora'); yield from espera_acao(); d0 = g('Dinheiro'); yield from espera_acao(); diz('registradora: tinha', d0, 'agora', g('Dinheiro'), 'tela', g('Tela')); yield from foto('d_registradora_aberta')
    chama('Ganha', 24); k = next(k for k in T if g('Tipo', k) == 3); frente(k, 1.0); yield .8; estado('cofre'); d0 = g('Dinheiro'); yield from aperta('E'); yield 6.6; estado('cofre aberto'); yield from espera_acao(); diz('cofre: R$', g('Dinheiro') - d0, 'tela', g('Tela'), 'resto', list(g('VeNome')) if g('Tela') == 4 else ''); yield .3
    if g('Tela') == 4: yield from aperta('E'); yield .3
    for v in (200000, 100000, 300000): diz('guardou', v, chama('Guarda', 'Dinheiro', v), grade(), 'usado', g('Usado'))
    yield from aperta('TAB'); yield .4; chama('FingeMouse', 1010 / 1.5, 234 / 1.5, o=PC.get_hud()); yield .3; yield from foto('d_mochila'); yield from aperta('TAB'); yield .3
    chama('Muda', 0, 1); b = local('ferragem', .5, .6); vai(b); olha(local('ferragem', .5, 3)); yield 1; yield from aperta('E'); yield .5; diz('loja', list(g('Linhas'))); yield from foto('d_ferragens'); n = chama('Tenho', 24); chama('Clica', 5); yield .2; diz('comprou macarico', n, '->', chama('Tenho', 24)); yield from aperta('E'); yield .3
    k = next(k for k in T if g('Tipo', k) == 7 and g('Casa', k) == 0); chama('BotaMascara', False); frente(k, 1.2); yield .8; estado('notebook'); yield from aperta('E'); yield .5; yield from foto('d_notebook')


def rob():
    """jeito do ROB RUN: chave abre cofre, vendedor sem ninguem apontando pega o celular"""
    yield from comeca(False, None, False); T = todos(COI); yield .3
    chama('Guarda', 'Chave de cofre', 0); yield .2; diz('chaves', chama('Tenho', 25), g('Aviso')); chama('BotaMascara', True); yield .3; k = next(k for k in T if g('Tipo', k) == 3); f = k.get_actor_forward_vector(); vai(k.get_actor_location() + unreal.Vector(f.y, -f.x, 0) * 100, 100); olha(k, -10); yield .8; yield from aperta('E'); yield .5; diz('cofre com chave:', g('BarraNome'), round(g('AcaoDur'), 1)); yield 1.6; diz('abriu', g('Estado', k), 'chaves', chama('Tenho', 25)); yield from espera_acao()
    if g('Tela') == 4: yield from aperta('E'); yield .3
    chama('Trapaca'); vs = [p for p in todos(PED) if (g('Fixo', p) or g('Interno', p)) and not g('Pm', p) and g('Estado', p) < 2]; v = min(vs, key=lambda p: (p.get_actor_location() - local('ferragem', 0, 0)).length()); perto(v, 2.6); olha(v); yield .3; chama('Ameaca', o=v); yield .3; diz('vendedor estado', g('Estado', v)); t0 = time.time(); u = 2
    while time.time() - t0 < 12:
        if g('Estado', v) != u: u = g('Estado', v); diz('sem apontar %.1f s: estado' % (time.time() - t0), u, 'ligando', g('Ligando')); yield from foto('r_vendedor_%d' % u)
        yield .1
    chama('Ameaca', o=v); yield .3; diz('apontou de novo: estado', g('Estado', v), 'ligando', g('Ligando'))

def ferramentas(prova=os.environ.get('PROVA') == '1'):
    """cada item na mao, visto por uma camera solta. PROVA=1 calcula o encaixe de roubo/pega.json na hora (para acertar antes de gravar no jogador.bp)"""
    yield from comeca(True, None, False); vai(chao(640, 212)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1; ML = unreal.MathLibrary; Q = json.load(open(P + 'Ferramentas/roubo/pega.json', encoding='utf-8'))
    c = [a for a in G.get_all_actors_with_tag(W, 'CameraMenu')][0]; m = next(q for q in J.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'NaMao'); c.root_component.set_mobility(unreal.ComponentMobility.MOVABLE); AN = '/Game/Pessoas/Animacoes/A_m_'
    for n, q in Q.items():
        if n == '_': continue
        chama('Trabalha', 3, 9.0, n, None); x = unreal.load_asset(q['m'])
        J.get_component_by_class(unreal.SkeletalMeshComponent).play_animation(unreal.load_asset(AN + q['a']), True)
        if prova:
            R = ML.make_rot_from_xz(V0(*q['x']), V0(*q['z'])); L_ = V0(8.5, .5, 1.5 + q['r']) - ML.greater_greater_vector_rotator(V0(*q['g']) * q['s'], R); m.set_static_mesh(x); m.set_relative_location_and_rotation(L_, R, False, True); m.set_relative_scale3d(V0(q['s'], q['s'], q['s'])); m.set_visibility(True); diz('ENCAIXE', n, [round(v, 2) for v in L_.to_tuple()], [round(R.roll, 1), round(R.pitch, 1), round(R.yaw, 1)], q['s'])
        else: chama('NaPalma', n)
        yield .7; p = J.get_actor_location(); fr = J.get_actor_forward_vector(); ld = J.get_actor_right_vector(); h = osso('Bip01-R-Hand') + fr * 8
        for s, d in (('d', ld * 62 + fr * 25 + V0(0, 0, 12)), ('e', fr * 62 + ld * 12 + V0(0, 0, 25))):
            h = osso('Bip01-R-Hand') + fr * 8 + V0(0, 0, 8); c.set_actor_location(h + d, False, True); c.set_actor_rotation(ML.find_look_at_rotation(h + d, h), True); PC.set_view_target_with_blend(c, 0.0); yield .3; yield from foto('f_%s_%s' % (n, s))
        chama('ParaAcao'); yield .2

def camera():
    """anda em circulo sem mexer o mouse: a camera tem de acabar atras do jogador"""
    yield from comeca(False); vai(chao(640, 212)); yield 1; PC.set_control_rotation(unreal.Rotator(0, -10, 0)); cam = lambda: PC.player_camera_manager.get_camera_rotation().yaw
    for ang in (90, 180, -90):
        d = unreal.Vector(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0); t1 = time.time(); s = []
        while time.time() - t1 < 3.2:
            J.add_movement_input(d, 1.0)
            if len(s) < (time.time() - t1) / .4: s.append(round((J.get_actor_rotation().yaw - cam() + 180) % 360 - 180))
            yield 0
        diz('andando para', ang, 'diferenca corpo e camera', s, 'vel', round(J.get_velocity().length())); yield from foto('cam_%d' % (ang % 360))
    yield from aperta('G', 1.0); yield 6.6; t1 = time.time(); d = J.get_actor_forward_vector()
    while time.time() - t1 < 1.6: J.add_movement_input(d, 1.0); yield 0
    diz('modo roubo: vel', round(J.get_velocity().length()), 'mochila', g('MocOnde'), 'agachado', g('Agachado')); unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO cam_roubo'); t1 = time.time()
    while time.time() - t1 < .4: J.add_movement_input(d, 1.0); yield 0


def ligacao():
    """quem viu o crime digita, chama, a atendente responde e a pessoa fala; so depois vem a policia"""
    yield from comeca(False); som_ = lambda q: (lambda s: s.get_name() if s else '')(q.get_components_by_class(unreal.AudioComponent)[0].get_editor_property('sound')); vai(chao(640, 212)); yield 1
    for m in (True, False):
        p = min((q for q in todos(PED) if g('Estado', q) in (0, 1) and not g('Interno', q) and not g('Fixo', q) and not g('Pm', q) and g('Mulher', q) == m), key=dist); vai(p.get_actor_location() + p.get_actor_forward_vector() * 260, 100); olha(p, -6); yield .3; chama('Ouve', o=p); t0 = time.time(); u = None
        while time.time() - t0 < 16:
            v = (g('Estado', p), g('LigEt', p), som_(p))
            if v != u: u = v; diz('%.1f s' % (time.time() - t0), 'estado', v[0], 'etapa', v[1], 'som', v[2], 'procurado', g('Procurado')); olha(p, -6); yield from foto('lig_%s_%d' % ('f' if m else 'm', v[1]))
            yield .05
        chama('Despistou'); yield 1


def horas():
    """a tela inicial segue a hora e a chuva do jogo salvo"""
    yield from comeca(False); m = mundo(); chama('MudaTela', 0); yield .5
    for n, h, c in (('dia', 12.0, 0.0), ('tarde', 18.0, 0.0), ('noite', 23.0, 0.0), ('chuva', 12.0, 1.0)):
        chama('UsaSlot', 'Teste'); chama('PoeHora', h, o=m); chama('PoeChuva', c, o=m); chama('SalvaJogo', True); chama('PoeHora', 3.0, o=m); chama('PoeChuva', 0.0, o=m); chama('HoraMenu'); yield 1.2; diz(n, 'hora %.1f chuva %.1f noite %.1f' % (g('Hora', m), g('Chuva', m), g('Noite', m))); yield from foto('menu_' + n)
    chama('Clica', 0 if g('TemSave') else 0); yield 1.5; diz('partida nova', 'hora %.1f chuva %.1f' % (g('Hora', m), g('Chuva', m)))

def rua():
    yield from comeca(True, 1)
    ps = [p for p in todos(PED) if not g('Interno', p) and not g('Fixo', p) and not g('Pm', p) and g('Mulher', p)]; pol = [c for c in todos(CAR) if g('Policia', c)] + [q for q in todos(PED) if g('Pm', q)]; p = max(ps, key=lambda q: min(80, min(dist(q, c) for c in pol)) - dist(q) / 20); diz('policia mais perto a %.0f m' % min(dist(p, c) for c in pol))
    perto(p, 7); yield .3; olha(p); baixa('DIR'); yield 1.2; olha(p, -4); yield 1; diz('vitima estado', g('Estado', p), 'mirando', g('Mirando'), 'dist %.1f' % dist(p)); yield from foto('maos_ao_alto')
    solta('DIR'); perto(p, 1.5); yield .6; estado('perto'); yield from foto('aviso_roubar')
    yield from aperta('E'); yield .4; estado('bolso'); yield from foto('bolso'); yield from aperta('E'); yield .4; estado('roubou')
    perto(p, 9, math.radians(p.get_actor_rotation().yaw)); z = p.get_actor_location(); yield 2.5; diz('vitima estado', g('Estado', p), 'correu %.1f m' % ((p.get_actor_location() - z).length() / 100)); olha(p); yield from foto('fugindo')
    lig = None
    for i in range(60):
        yield .4
        v = [q for q in todos(PED) if g('Estado', q) == 4]
        if v and not lig:
            lig = v[0]; diz('ligando: mulher', g('Mulher', lig), '%.0f m' % dist(lig), 'procurado', g('Procurado')); perto(lig, 3.2, math.radians(lig.get_actor_rotation().yaw + 25)); olha(lig); yield 1; yield from foto('ligando')
            a = [c for c in lig.get_components_by_class(unreal.AudioComponent)]; yield 1.5; diz('som', [(c.get_name(), str(c.get_editor_property('sound')).split('/')[-1][:30], c.is_playing()) for c in a])
        if g('Procurado'): diz('policia chamada depois de %.0f s' % (i * .4)); break
    estado('depois da ligacao')


def malha_de(k): return next(str(c.static_mesh.get_name()) for c in k.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Malha')
def coisa_em(tipo, p, m=4.0):
    """a coisa daquele tipo mais perto do ponto"""
    l = [k for k in todos(COI) if g('Tipo', k) == tipo and (k.get_actor_location() - p).length() < m * 100]; return min(l, key=lambda k: (k.get_actor_location() - p).length()) if l else None


def caminha(pontos, tema, z=0.0, m=9.0):
    """anda de verdade por pontos do local; diz onde travou"""
    for x, y in pontos:
        a = local(tema, x, y, z); t0 = time.time()
        while time.time() - t0 < m:
            q = a - J.get_actor_location(); q.z = 0
            if q.length() < 45: break
            olha(a, -6); J.add_movement_input(q.normal(), 1.0); yield 0
        else: diz('  TRAVOU indo para (%.1f, %.1f), faltavam %.1f m' % (x, y, q.length() / 100)); return
    diz('  caminho livre ate (%.1f, %.1f)' % pontos[-1])


def loja():
    """alarme fechado/aberto, aviso fora do modo roubo, corredor, salas e saida na frente"""
    yield from comeca(False); T = 'lanche'; al = coisa_em(1, local(T, -1.9, 11.5, 1.3)); pf = coisa_em(2, local(T, -2.5, 11.4, 1), 1.5); diz('alarme', malha_de(al), 'porta trancada', g('Trancada', pf), 'pontos so roubo', sum(1 for k in todos(COI) if g('SoRoubo', k)))
    vai(local(T, -1.8, 13.2)); olha(local(T, -1.9, 11)); yield 1.2; estado('sem mascara'); yield from foto('l_alarme_fechado'); yield from aperta('E'); yield .4; estado('apertou E'); yield from foto('l_aviso_modo')
    yield from aperta('G', 1.0); yield 6.4; olha(local(T, -1.9, 11)); yield .5; estado('com mascara'); yield from aperta('E'); yield 2; yield from foto('l_mexendo_alarme'); yield from espera_acao(); yield .6; diz('alarme', malha_de(al), 'estado', g('Estado', al)); yield from foto('l_alarme_aberto')
    vai(local(T, -3, 12.8)); olha(local(T, -3, 11)); yield .7; estado('porta'); yield from aperta('E'); yield from espera_acao(); yield 1.4; diz('porta aberta', g('Estado', pf)); yield from foto('l_porta_aberta')
    yield from caminha([(-3, 10.4), (-3, 8.4)], T); olha(local(T, -3, 5)); yield .5; yield from foto('l_corredor')
    for n, a, b in (('estoque', (-4.9, 7.3), (-6, 5.9)), ('copa', (-4.6, 9.4), (-6, 11)), ('deposito', (.6, 7), (-.8, 5.6)), ('oficina', (.4, 9.8), (.8, 11.4)), ('escritorio', (4.3, 8), (6, 6))): vai(local(T, *a)); olha(local(T, *b), -16); yield .8; yield from foto('l_' + n)
    ps = [k for k in todos(COI) if g('Tipo', k) == 2 and not g('Trancada', k) and (k.get_actor_location() - local(T, 0, 8.5, 1)).length() < 900]; diz('portas de dentro', len(ps)); vai(local(T, 1.6, 8.4)); olha(local(T, 2.7, 8.4)); yield .7; estado('porta do escritorio'); yield from aperta('E'); yield 1.6; yield from caminha([(4, 8.4)], T)
    c = coisa_em(3, local(T, 6.3, 6.1, .5)); diz('cofre no escritorio', bool(c)); yield from (abre_cofre(c) if c else ())
    vai(local(T, -3, 6.1)); olha(local(T, -3, 5)); yield .7; estado('porta da frente'); yield from aperta('E'); yield 1.6; yield from caminha([(-3, 5), (-3, 3.9)], T); olha(local(T, 0, -4)); yield .5; yield from foto('l_saiu_na_frente')
    vai(local(T, 4.6, 13.2)); olha(local(T, 4.6, 16)); yield .8; estado('lixeira'); vai(local(T, 3.3, 14.2)); yield .5; yield from aperta('E'); yield 1; diz('escondido', g('Escondido')); yield from aperta('E'); yield .6; diz('saiu', not g('Escondido'))
    vai(local(T, 0, 0)); olha(local(T, -6, .5), -12); yield .7; yield from foto('l_salao'); vai(local('joia', 0, -1.5)); olha(local('joia', 0, 5), -12); yield 1; yield from foto('l_joias'); vai(local('ferragem', -3, -.5)); olha(local('ferragem', -6.3, -.8), -12); yield 1; yield from foto('l_prateleira')


def abre_cofre(c):
    f = c.get_actor_forward_vector(); vai(c.get_actor_location() + unreal.Vector(f.y, -f.x, 0) * 100, 100); olha(c, -20); yield .7; estado('cofre'); yield from foto('l_cofre'); yield from aperta('E'); yield from espera_acao(); estado('cofre feito')
    if g('Tela') == 4: yield from aperta('E'); yield .3


def banco():
    """so entra pela frente; saguao, porta dos funcionarios, antessala, porta gigante que gira e a sala do dinheiro"""
    B = 'banco'; z = 1.22; ks = [k for k in todos(COI) if (k.get_actor_location() - local(B, 5, 8, 2)).length() < 1700]; diz('banco: portas trancadas', [k.get_actor_label() for k in ks if g('Tipo', k) == 2 and g('Trancada', k)], 'cameras', sum(g('Tipo', k) == 17 for k in ks))
    yield from comeca(True, 4); vai(local(B, 0, -7, z)); olha(local(B, 0, 5)); yield 1.2; yield from foto('b_entrada'); [chama('Quebra', o=k) for k in ks if g('Tipo', k) == 17]; yield .5; diz('cameras quebradas', sum(g('Estado', k) > 0 for k in ks if g('Tipo', k) == 17))
    yield from aperta('F'); yield 2.5; diz('estados no banco', sorted(g('Estado', p) for p in todos(PED) if dist(p) < 14)); yield from foto('b_no_chao')
    vai(local(B, 9.5, 3.6, z)); olha(local(B, 9.5, 6)); yield .8; estado('porta dos funcionarios'); yield from aperta('E'); yield 1.6; yield from caminha([(9.5, 6.4), (9.5, 9.0)], B, z); olha(local(B, 9.5, 12)); yield .6; estado('porta da antessala'); yield from aperta('E'); yield 1.6; yield from caminha([(9.5, 11.8), (8.2, 12.6)], B, z)
    vai(local(B, 7.4, 14.2, z)); olha(local(B, 7.4, 16)); yield .8; estado('alarme do banco'); yield from aperta('E'); yield from espera_acao(); vai(local(B, 9.4, 12.4, z)); olha(local(B, 4, 12.4), -4); yield .7; yield from foto('b_cofre_fechado')
    c = coisa_em(6, local(B, 5, 12.4, 2), 6); vai(local(B, 6.9, 12.4, z)); olha(local(B, 4, 12.4)); yield .7; estado('cofre'); yield from aperta('E'); yield 4.5; vai(local(B, 9.0, 13.6, z)); olha(local(B, 4.5, 12.4), -4); yield 1; yield from foto('b_broca'); diz('furando', g('Furando')); r0 = [q.get_world_rotation().yaw for q in c.get_components_by_class(unreal.StaticMeshComponent)]
    con = lambda x: unreal.SystemLibrary.execute_console_command(W, x); con('slomo 6'); t0 = time.time()
    while g('Furando') and time.time() - t0 < 25: yield .05
    con('slomo 1'); diz('broca acabou em %.1f s' % (time.time() - t0), 'brocas', chama('Tenho', 3)); yield 1.4; yield from foto('b_porta_girando'); yield 4.5; diz('giro da porta', [round(q.get_world_rotation().yaw - a) for q, a in zip(c.get_components_by_class(unreal.StaticMeshComponent), r0)]); yield from foto('b_cofre_aberto')
    vai(local(B, 6.6, 12.4, z)); yield from caminha([(3.2, 12.4), (2.6, 11.7)], B, z); olha(local(B, -3, 13.2), -14); yield .8; yield from foto('b_sala_do_cofre'); vai(local(B, 2.6, 14.0, z)); olha(local(B, -3, 11.5), -14); yield .7; yield from foto('b_sala_do_cofre2'); vai(local(B, .9, 11.7, z)); olha(local(B, .4, 12.6), -25); yield .6; estado('dinheiro')
    for _ in range(5): yield from aperta('E'); yield .5
    estado('pegou'); vai(local(B, 11.6, 12.3, z)); olha(local(B, 14.5, 12.9), -10); yield .8; yield from foto('b_gerencia'); yield from museu()


def museu():
    T = 'museu'
    if not [q for q in L['locais'] if q['tema'] == T]: return
    vai(local(T, 9.5, 18.6, -.9)); olha(local(T, 9.5, 15.4, 2)); yield 1; estado('porta do museu'); yield from foto('b_museu_fundos'); vai(local(T, 9.5, 11.3, 1.22)); olha(local(T, 9.5, 15.4, 2)); yield .8; yield from foto('b_museu_corredor'); vai(local(T, 7.8, 12.4, 1.22)); olha(local(T, 5.5, 10.8), -14); yield .8; yield from foto('b_museu_sala')


def nado():
    yield from comeca(False); vai(V(846, 246, 0), 450); yield 1.5; estado('no lago'); diz('nadando', g('Nadando'), 'folego %.0f' % g('Folego')); olha(V(900, 260, 0)); yield from anda(3); yield from foto('nadando'); diz('folego %.0f' % g('Folego'), 'z', J.get_actor_location().z, 'agua', g('NivelAgua'))
    unreal.SystemLibrary.execute_console_command(W, 'slomo 6'); yield from anda(7, False); unreal.SystemLibrary.execute_console_command(W, 'slomo 1'); diz('folego %.0f vida %.0f' % (g('Folego'), g('Vida')))
    vai(V(345, 1012, 0), 300); yield 1.5; diz('rio: nadando', g('Nadando'), J.get_actor_location().z, 'agua', g('NivelAgua')); yield from foto('rio')
    vai(V(345, 1012, 0), -2500); yield 1.5; diz('limbo: voltou para z', J.get_actor_location().z)


def furtivo():
    yield from comeca(True); vai(chao(554, 130), 100); yield .5; yield from aperta('C'); yield .6; diz('agachado', g('Agachado'), 'cabeca %.0f' % (osso('Bip01-Head').z - J.get_actor_location().z), 'pes %.0f %.0f' % (osso('Bip01-L-Foot').z - J.get_actor_location().z, osso('Bip01-R-Foot').z - J.get_actor_location().z)); yield from foto('agachado')
    a0 = math.radians(PC.get_control_rotation().yaw); d = unreal.Vector(math.cos(a0), math.sin(a0), 0); t1 = time.time()
    while time.time() - t1 < 1: J.add_movement_input(d, 1.0); yield 0
    unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO agachado_andando', ); 
    while time.time() - t1 < 1.6: J.add_movement_input(d, 1.0); yield 0
    diz('velocidade agachado', round(J.get_velocity().length()))
    ms = [c for c in todos(COI) if g('Tipo', c) == 15]; diz('moitas', len(ms)); m = min(ms, key=dist); q = m.get_actor_location(); vai(q + unreal.Vector(420, 0, 60), 100); olha(m); yield 1; yield from foto('moita_de_fora'); vai(q + unreal.Vector(0, 0, 15), 100); yield 1; diz('na moita', g('NaMoita'), 'oculto', g('Oculto')); yield from foto('dentro_da_moita')
    vai(q + unreal.Vector(420, 0, 60), 100); yield .6; diz('saiu', not g('NaMoita')); yield from aperta('C'); yield .3; diz('em pe', not g('Agachado'))
    T = 'lanche'; vai(local(T, 4, 8)); yield 1; diz('orelha', g('Orelha'), 'dist %.0f' % g('OuvD')); yield from aperta('C'); olha(local(T, 5, 11)); yield from anda(2.5); olha(local(T, 4, 6)); yield from anda(1.5); diz('agachado: barulho %.0f' % g('Ouvido')); yield from foto('orelha_verde'); yield from aperta('C')
    for i in range(8):
        olha(local(T, 5, 11) if i % 2 else local(T, 4, 5.8)); yield from anda(1.0)
        if g('Ouvido') > 60 and not e.get('am'): e['am'] = 1; yield from foto('orelha_amarela')
        if g('OuvidoEm') > 0: break
    diz('barulho %.0f' % g('Ouvido'), 'ouvido em', g('OuvidoEm')); v = [p for p in todos(PED) if g('Estado', p) == 4]; diz('ligando', len(v)); yield from foto('orelha_vermelha')
    if v:
        yield from aperta('1'); yield .4; perto(v[0], 3.5); baixa('DIR'); yield 1; olha(v[0], -3); yield 1.2; diz('apontou: estado', g('Estado', v[0]), 'ligando', g('Ligando'), 'procurado', g('Procurado')); yield from foto('soltou_o_celular'); solta('DIR')


def carro():
    yield from comeca(True); ps = [a for a in todos('/Script/Engine.Actor'.replace('/Script/Engine.Actor', COI))][:0]
    at = [a for a in G.get_all_actors_with_tag(W, 'Parado')]; H2 = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in at]; diz('tipos parados', len(at), sum(h.get_instance_count() for _, h in H2))
    pol = [c for c in todos(CAR) if g('Policia', c)]; op = []
    for a, h in H2:
        for i in range(0, h.get_instance_count(), 3):
            r = h.get_instance_transform(i, True); r = r[-1] if isinstance(r, tuple) else r; op.append((abs((r.translation - J.get_actor_location()).length() - 9000), i, a, r))
    _, i, a, r = min(op, key=lambda q: q[0]); y = r.rotation.rotator().yaw if hasattr(r.rotation, 'rotator') else unreal.MathLibrary.quat_rotator(r.rotation).yaw; diz('carro', a.get_actor_label(), i)
    for lado in (-1, 1):
        k = math.radians(y + 90 * lado); vai(r.translation + unreal.Vector(math.cos(k) * 175, math.sin(k) * 175, 20), 100); yield .3; PC.set_control_rotation(unreal.Rotator(0, -10, y + 90 * lado + 180)); J.set_actor_rotation(unreal.Rotator(0, 0, y + 90 * lado + 180), True); yield .7; estado('lado %d' % lado)
        if g('TemAlvo') == 4: break
    ms = list(g('Moldes')); diz('moldes', [(m.get_actor_label(), g('Modelo', m), g('Origem', m), g('Modo', m), round(dist(m) / 100)) for m in ms], 'tags', [str(q) for q in a.tags]); yield from aperta('E'); yield 1.5; yield from foto('destravando'); yield 3.4; estado('destravado'); yield from foto('destravado'); yield from aperta('E'); yield 1; estado('fios'); diz('dentro', g('Dirigindo')); yield from foto('fios')
    for k in range(4): chama('LigaFio', 0, k); chama('LigaFio', 1, list(g('FioOrdem')).index(k)); yield .25
    yield .6; estado('ligou'); c = g('Carro'); diz('dirigindo', g('Dirigindo'), 'modelo', g('Modelo', c), 'vale', chama('Vale', o=c)); yield from foto('dirigindo')
    q = min((q for q in todos(CAR) if g('Modo', q) == 0 and not g('Policia', q) and not g('Origem', q)), key=dist); tr = q.get_actor_transform(); chama('Recicla', o=q); c.set_actor_transform(tr, False, True); yield .5; p0 = c.get_actor_location(); baixa('W'); yield 3; diz('vel %.0f km/h' % (g('Vel', c) * .036), 'andou %.0f m' % ((c.get_actor_location() - p0).length() / 100), 'roda', [round(q.get_world_location().z - chao(q.get_world_location().x / 100 + 1008, q.get_world_location().y / 100 + 567, q.get_world_location().z + 40).z - g('Raio', c), 1) for q in c.get_components_by_class(unreal.StaticMeshComponent) if q.get_name().startswith('Roda')]); yield from foto('dirigindo_rapido'); yield 3; solta('W'); diz('vida do carro %.0f' % g('VidaC', c), 'vale', chama('Vale', o=c)); yield 2
    chama('Danifica', max(0.0, g('VidaC', c) - 40), o=c); yield 1.5; yield from foto('carro_fumando'); d = [a for a in G.get_all_actors_with_tag(W, 'Desmanche')][0]; c.set_actor_location(d.get_actor_location() + unreal.Vector(0, 0, 30), False, True); yield 1.5; diz('no desmanche', g('NoDesmanche'), 'vale', chama('Vale', o=c)); yield from foto('desmanche'); m0 = g('Dinheiro'); yield from aperta('E'); yield 1.2; diz('vendeu por', g('Dinheiro') - m0, 'a pe', not g('Dirigindo'))
    q = min((q for q in todos(CAR) if g('Modo', q) == 0 and not g('Policia', q) and not g('Origem', q)), key=dist); vai(q.get_actor_location() + unreal.Vector(900, 900, 0), 150); yield .5; chama('Danifica', 200.0, o=q); olha(q); yield 1.5; yield from foto('carro_fogo'); yield 6; olha(q); yield from foto('carro_explodiu'); diz('modo', g('Modo', q), 'minha vida %.0f' % g('Vida'))


def fio_errado():
    """erra um fio de proposito: alarme, porta aberta, jogador fora do carro e policia"""
    yield from comeca(True); ps = [a for a in todos('/Script/Engine.Actor'.replace('/Script/Engine.Actor', COI))][:0]
    at = [a for a in G.get_all_actors_with_tag(W, 'Parado')]; H2 = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in at]; diz('tipos parados', len(at), sum(h.get_instance_count() for _, h in H2))
    pol = [c for c in todos(CAR) if g('Policia', c)]; op = []
    for a, h in H2:
        for i in range(0, h.get_instance_count(), 3):
            r = h.get_instance_transform(i, True); r = r[-1] if isinstance(r, tuple) else r; op.append((abs((r.translation - J.get_actor_location()).length() - 9000), i, a, r))
    _, i, a, r = min(op, key=lambda q: q[0]); y = r.rotation.rotator().yaw if hasattr(r.rotation, 'rotator') else unreal.MathLibrary.quat_rotator(r.rotation).yaw; diz('carro', a.get_actor_label(), i)
    for lado in (-1, 1):
        k = math.radians(y + 90 * lado); vai(r.translation + unreal.Vector(math.cos(k) * 175, math.sin(k) * 175, 20), 100); yield .3; PC.set_control_rotation(unreal.Rotator(0, -10, y + 90 * lado + 180)); J.set_actor_rotation(unreal.Rotator(0, 0, y + 90 * lado + 180), True); yield .7; estado('lado %d' % lado)
        if g('TemAlvo') == 4: break
    ms = list(g('Moldes')); diz('moldes', [(m.get_actor_label(), g('Modelo', m), g('Origem', m), g('Modo', m), round(dist(m) / 100)) for m in ms], 'tags', [str(q) for q in a.tags]); yield from aperta('E'); yield 1.5; yield from foto('destravando'); yield 3.4; estado('destravado'); yield from foto('destravado'); yield from aperta('E'); yield 1; estado('fios'); diz('dentro', g('Dirigindo')); yield from foto('fios')
    c = g('Carro'); certo = list(g('FioOrdem')).index(0); chama('LigaFio', 0, 0); chama('LigaFio', 1, (certo + 1) % 4); yield .6; estado('errou'); yield from foto('fio_errado')
    yield 1.2; diz('fora do carro', not g('Dirigindo'), 'tela', g('Tela'), 'alarme ate', g('AlarmeAte', c) if c else None, 'dist %.1f m' % (dist(c) if c else -1)); yield from foto('fio_errado_fora')
    for i in range(20):
        yield 1
        if g('Procurado'): break
    diz('procurado', g('Procurado'), 'depois de %d s' % (i + 1)); baixa('W'); yield 2; solta('W'); estado('correu')


def casa():
    C = json.load(open(P + 'Ferramentas/roubo/casas.json', encoding='utf-8'))[0]; c, q = math.cos(C['ang']), math.sin(C['ang']); o = lambda x, y, z=0: V(C['x'] + x * c - y * q, C['y'] + x * q + y * c, (C['z'] + z) * 100)
    yield from comeca(False); vai(o(-3.5, -11)); olha(o(-1, 0), 0); yield 1; yield from foto('casa_frente'); vai(o(-3.5, -6.2, .2)); olha(o(-3.5, 0)); yield .8; estado('porta'); yield from aperta('E'); yield 1.2; yield from anda(1.6); diz('entrou', [round(v) for v in (J.get_actor_location() - o(0, 0)).to_tuple()]); yield from foto('sala')
    vai(o(-1.2, .4, .2)); olha(o(-.5, -.9), -15); yield .8; estado('notebook'); yield from aperta('E'); yield .5; estado('tela notebook'); yield from foto('notebook'); chama('Clica', 0); yield .4; yield from foto('notebook_ferramentas'); chama('Clica', 0); yield .4; estado('comprou'); chama('MudaTela', 1); yield 1
    unreal.SystemLibrary.execute_console_command(W, 'slomo 6'); yield 6; unreal.SystemLibrary.execute_console_command(W, 'slomo 1'); estado('campainha'); cx = [k for k in todos(COI) if g('Tipo', k) == 8 and g('Ativo', k)]; diz('caixas na calcada', len(cx))
    if cx:
        p = cx[0].get_actor_location(); vai(p + (o(-1.2, -10.2) - o(-1.2, -8.2)), 100); olha(p, -20); yield .8; yield from foto('caixa_na_calcada'); estado('caixa'); yield from aperta('E'); yield .9; yield from foto('pegando_caixa'); yield 1.4; yield from anda(1); yield from foto('carregando_caixa'); vai(o(-1.5, -2.5, .2)); yield .8; n0 = chama('Tenho', 0); yield from aperta('E'); yield .6; estado('abriu a caixa'); diz('gazuas', n0, '->', chama('Tenho', 0))
    vai(o(5.4, 2.2, .2)); olha(o(6.4, 3.3)); yield .8; estado('bancada'); yield from aperta('E'); yield .5; yield from foto('bancada'); chama('MudaTela', 1); chama('Ganha', 17); yield 1; vai(o(3.2, 3.2, .2)); olha(o(4.7, -1), -12); yield .8; yield from foto('garagem'); diz('meu carro', g('CarroMeu')); vai(o(-3.2, 3, .2)); olha(o(-5.7, 3.2)); yield .7; estado('cama'); yield from foto('quarto')
    chama('SalvaJogo', True); yield .6; estado('salvou'); d0 = (g('Dinheiro'), len(g('ItNome'))); diz('tem save', g('TemSave')); chama('CarregaJogo'); yield 1; diz('carregou igual', d0 == (g('Dinheiro'), len(g('ItNome'))))


def condominio():
    """espacos da mochila, porta-malas, casa do condominio e perder tudo"""
    c = json.load(open(P + 'Ferramentas/roubo/casas.json', encoding='utf-8')); q = [k for k in c if k.get('condo')]; diz('casas do condominio', len(q)); C = q[1]
    ca, sa = math.cos(C['ang']), math.sin(C['ang']); o = lambda x, y, z=0: V(C['x'] + x * ca - y * sa, C['y'] + x * sa + y * ca, (C['z'] + z) * 100)
    yield from comeca(True); vai(V(650, 454.7, 0), 700); olha(V(690, 454.7, 700)); yield 1.5; yield from foto('condominio_entrada'); vai(V(664, 454.7, 0), 650); olha(V(730, 454.7, 650)); yield 1; yield from foto('condominio_rua')
    diz('mochila', g('Usado'), '/', g('Mochila')); vai(o(-3.5, -6.0, .2)); olha(o(-3.5, 0)); yield .8; estado('porta'); yield from aperta('E'); yield 6; yield from anda(1.5); diz('entrou', [round(v) for v in (J.get_actor_location() - o(0, 0)).to_tuple()]); yield from foto('condominio_sala')
    def pega(x, y, alvo, z=.2): vai(o(x, y, z)); olha(o(*alvo), -10)
    for nome, a, b in (('TV', (-5.2, -.5), (-5.2, .75)), ('Notebook', (-.5, .1), (-.5, -.9)), ('Micro-ondas', (1.45, -3.4), (1.45, -4.45))):
        pega(*a, b); yield .7; diz(nome, 'dica:', g('Dica'), 'alvo', g('TemAlvo')); yield from aperta('E'); yield .4; diz('mochila', g('Usado'), '/', g('Mochila'), '| ', g('Aviso'))
    yield from aperta('TAB'); yield .3; yield from foto('mochila_cheia'); yield from aperta('TAB'); pega(1.0, 2.0, (2.0, 2.0)); yield .8; estado('cofre do quarto'); yield from foto('condominio_quarto'); yield from aperta('E'); yield 9.8; estado('cofre aberto'); diz('dentro', list(g('VeNome')), list(g('VeValor'))); yield from foto('cofre_dentro'); chama('MudaTela', 1)
    chama('Ganha', 17); yield .5; k = [z for z in todos(CAR) if g('Origem', z) == 2 and g('Numero', z) == 1][0]; k.set_actor_location_and_rotation(o(4.7, -12.5, .2), unreal.Rotator(0, 0, k.get_actor_rotation().yaw), False, True); yield .5; chama('EntraCarro', k); yield .4; chama('SaiCarro'); yield .5; f = k.get_actor_forward_vector(); vai(k.get_actor_location() - f * 345, 100); yield .4; olha(k); J.set_actor_rotation(unreal.Rotator(0, 0, PC.get_control_rotation().yaw), True); yield 1.2; diz('alvo', g('TemAlvo'), 'dica', g('Dica')); n0 = len(g('ItNome')); yield from aperta('E'); yield .5; estado('porta-malas'); yield from foto('porta_malas'); chama('Clica', 0); yield .3; diz('passou uma coisa:', n0, '->', len(g('ItNome')), 'carro', list(g('BauNome')), g('UsadoBau')); chama('Clica', 100); yield .3; diz('voltou:', len(g('ItNome')), list(g('BauNome'))); chama('Clica', 0); yield .3; yield from foto('porta_malas_2'); yield from aperta('E'); yield .4; estado('fechou')
    pega(1.45, -3.4, (1.45, -4.45)); yield .7; yield from aperta('E'); yield .4; diz('mochila', g('Usado'), g('Aviso')); chama('Ganha', 21); diz('media', g('Mochila')); chama('Ganha', 22); diz('grande', g('Mochila')); yield from aperta('TAB'); yield .3; yield from foto('mochila_grande'); yield from aperta('TAB')
    chama('SalvaJogo', True); chama('Ferir', 900.0); yield 11.5; estado('morreu'); diz('perdeu: mochila', g('Usado'), '/', g('Mochila'), 'armas', list(g('Tem')), 'carteira', g('Dinheiro'), 'gazuas', chama('Tenho', 0))


def reboque():
    """preso perto do carro: revista, apreensao, saida na delegacia, conta e retirada do carro"""
    yield from comeca(True); chama('Ganha', 17); yield .5; k = [z for z in todos(CAR) if g('Origem', z) == 2 and g('Numero', z) == 1][0]; vai(V(640, 206, 700)); p = chao(640, 212); k.set_actor_location(p, False, True); yield .4; chama('EntraCarro', k); yield .4; chama('SaiCarro'); yield .4
    chama('Guarda', 'Colar de perolas', 2000); chama('NoBau', 'TV', 900); diz('no carro', list(g('BauNome')), 'perto', chama('PertoBau')); chama('ChamaPolicia', J.get_actor_location())
    for i in range(140):
        yield .25; ps = todos(POL)
        if g('OrdemEm') > 0 and not g('Rendido'): chama('Responde', 1); diz('rendeu em %.0f s' % (i * .25))
        if g('FasePrisao') == 1 and i % 12 == 0: diz('esperando algema', [(g('Estado', q), round(dist(q), 1), g('Ve', q), [round(v) for v in (q.get_actor_location() - J.get_actor_location()).to_tuple()]) for q in ps]); yield from foto('algema_%d' % (i % 5))
        if g('FasePrisao') == 3 and i % 8 == 0: diz('levado; revista', g('Revista'), 'policiais no porta-malas', [round((q.get_actor_location() - g('BauPos')).length()) for q in ps]); olha(k); yield from foto('revista_%d' % (i % 3))
        if g('Tela') == 6: yield 1; yield from foto('preso_reboque'); break
    yield 6.5; estado('saiu'); diz('apreendidos', len(g('ApCarros')), list(g('ApValor')), 'porta-malas', list(g('BauNome')), 'modo do carro', g('Modo', k)); yield from foto('delegacia_saida'); s = [a for a in G.get_all_actors_with_tag(W, 'SaidaDelegacia')][0].get_actor_location(); diz('distancia da saida %.1f m' % ((J.get_actor_location() - s).length() / 100)); vai(s + unreal.Vector(1300, -1900, 0), 200); olha(s + unreal.Vector(900, 900, 0), 3); yield 1.2; yield from foto('delegacia_frente')
    vai(s + unreal.Vector(2450, 500, 0), 0); olha(s + unreal.Vector(2600, 1300, 0), 0); yield 1; yield from foto('reboque_dentro'); vai(s + unreal.Vector(2600, 1050, 0), 0); olha(s + unreal.Vector(2600, 1400, 0)); yield .8; estado('balcao'); yield from aperta('E'); yield .5; diz('linhas', list(g('Linhas'))); yield from foto('reboque_conta'); chama('Clica', 0); yield .4; estado('sem dinheiro'); chama('Guarda', 'Dinheiro', 5000); chama('Clica', 0); yield 1; estado('pagou'); diz('apreendidos', len(g('ApCarros')), 'modo do carro', g('Modo', k), 'dist %.0f m' % dist(k))
    vai(k.get_actor_location() + unreal.Vector(-320, -500, 0), 120); olha(k); yield 1; yield from foto('carro_no_patio'); vai(k.get_actor_location() + k.get_actor_right_vector() * 200, 100); olha(k); J.set_actor_rotation(unreal.Rotator(0, 0, PC.get_control_rotation().yaw), True); yield .8; estado('ao lado do carro'); yield from aperta('E'); yield 1; diz('dirigindo', g('Dirigindo')); baixa('W'); yield 2.5; solta('W'); yield from foto('saindo_do_patio')


def seguranca():
    """gazua em cofre e armario, Shift + clique, camera de seguranca e medo do tiro"""
    yield from comeca(True, 1); T = todos(COI); tp = lambda n: [k for k in T if g('Tipo', k) == n]; diz('cameras', len(tp(17)), 'armarios', len(tp(16)), 'cofres', len(tp(3))); [chama('Ganha', 0) for _ in range(4)]
    def frente(k, m=1.1): f = k.get_actor_forward_vector(); r = unreal.Vector(f.y, -f.x, 0); vai(k.get_actor_location() + r * m * 100, 100); olha(k, -10)
    for nome, k in (('armario trancado', next(k for k in tp(16) if g('Trancada', k))), ('armario comum', next(k for k in tp(16) if not g('Trancada', k)))):
        frente(k); yield .8; n0 = chama('Tenho', 0); estado(nome); yield from aperta('E'); yield 1; yield from foto('abrindo_' + nome.split()[1]); yield 5; estado('abriu'); diz('gazuas', n0, '->', chama('Tenho', 0), 'dentro', list(g('VeNome')), list(g('VeValor'))); yield from foto('dentro_' + nome.split()[1])
        n = len(g('VeNome'))
        if n: chama('Clica', 0); yield .3; diz('clique, 0,3 s depois:', len(g('VeNome')), 'de', n); yield .9; diz('1,2 s depois:', len(g('VeNome')))
        if g('Tela') == 4: baixa('SHIFT'); yield .1; n = len(g('VeNome')); chama('Clica', 0); diz('shift + clique na hora:', n, '->', len(g('VeNome')) if g('Tela') == 4 else 0); solta('SHIFT'); yield .2
        if g('Tela') == 4: yield from aperta('E'); yield .3
        estado('pegou'); yield .4
    c = min(tp(17), key=lambda k: k.get_actor_location().z); f = c.get_actor_forward_vector(); p = c.get_actor_location() + f * 380; vai(unreal.Vector(p.x, p.y, c.get_actor_location().z - 275), 100); olha(c, 18)
    for i in range(5): yield .7; diz('camera %.2f' % g('CamT'), 'nova', g('CamNova'), 'procurado', g('Procurado')); yield from (foto('camera_%d' % i) if i in (1, 3) else ())
    yield 1; estado('depois da camera'); chama('Quebra', o=c); yield .4; diz('estado', g('Estado', c)); yield from foto('camera_quebrada'); yield 1.5; diz('quebrada nao ve: %.2f' % g('CamT'))
    p = min((q for q in todos(PED) if not g('Interno', q) and g('Estado', q) in (0, 1)), key=dist); perto(p, 4); chama('Ameaca', o=p); yield 1; diz('ameacada, estado', g('Estado', p)); yield from foto('maos_ao_alto')
    baixa('DIR'); yield .5; olha(p.get_actor_location() + unreal.Vector(0, 0, 900), 40); yield from aperta('ESQ'); solta('DIR'); yield .8; diz('depois do tiro, estado', g('Estado', p), 'municao'); olha(p); yield .4; yield from foto('medo_do_tiro')


def fluxo():
    """pedestres e transito andam? (carros parados agora sao solidos) e quadros por segundo"""
    yield from comeca(False); vai(chao(640, 212)); ps = [p for p in todos(PED) if not g('Interno', p) and not g('Fixo', p)]; cs = [c for c in todos(CAR) if g('Modo', c) == 0]; yield 1
    a = [p.get_actor_location() for p in ps]; b = [c.get_actor_location() for c in cs]; q = [0, time.time()]; an = [0.0] * len(ps); ac = [0.0] * len(cs)
    for k in range(8):
        t1 = time.time(); n = 0
        while time.time() - t1 < 5: n += 1; yield 0
        for i, p in enumerate(ps): d = p.get_actor_location(); an[i] += (d - a[i]).length() / 100; a[i] = d
        for i, c in enumerate(cs): d = c.get_actor_location(); ac[i] += (d - b[i]).length() / 100; b[i] = d
        q[0] += n; diz('fps %.0f' % (n / 5))
    diz('pedestres', len(ps), 'parados (<3 m em 40 s)', sum(x < 3 for x in an), 'carros', len(cs), 'parados (<8 m)', sum(x < 8 for x in ac)); yield from foto('fluxo')
    chama('PoeHora', 22.0, o=mundo()); yield 1; yield from foto('rua_noite'); diz('luzes', sum(c.is_visible() for c in mundo().get_components_by_class(unreal.PointLightComponent)))


def frases():
    """esbarrar normal, sujo, bairro pesado; mascara assusta, a pessoa se afasta e liga"""
    yield from comeca(False); som_ = lambda q: (lambda s: s.get_name() if s else '')(q.get_components_by_class(unreal.AudioComponent)[0].get_editor_property('sound'))
    for nome, faz in (('normal', lambda: None), ('sujo', lambda: J.set_editor_property('SujoAte', 99999.0))):
        faz(); yield .3
        p = min((q for q in todos(PED) if g('Estado', q) == 0 and not g('Interno', q) and not g('Pm', q)), key=dist); f = p.get_actor_forward_vector(); diz(nome, 'frases da pessoa', [len(g(k, p)) for k in ('SonsEsb', 'SonsSusp', 'SonsMasc', 'SonsBravo')]); vai(p.get_actor_location() + f * 260 + V0(0, 0, 100), 100); olha(p); yield .2; t0 = time.time(); w0 = g('ProxEsb', p)
        while g('ProxEsb', p) == w0 and time.time() - t0 < 6:
            olha(p); d_ = p.get_actor_location() - J.get_actor_location(); d_.z = 0; J.add_movement_input(d_.normal(), 1.0); yield 0
            if int((time.time() - t0) * 2) != int((time.time() - t0 - .06) * 2): diz('  tmpe %.0f' % g('TmpE', p), 'vel %.0f' % J.get_velocity().length(), 'quer %.1f' % J.get_last_movement_input_vector().length(), 'd', [round(v) for v in (J.get_actor_location() - p.get_actor_location()).to_tuple()], 'estado', g('Estado', p), 'agora %.1f prox %.1f' % (g('Agora'), g('ProxEsb', p)), 'tick %.2f' % p.get_actor_tick_interval())
        diz(nome, 'reclamou' if g('ProxEsb', p) != w0 else 'NADA', 'em %.1f s' % (time.time() - t0), 'som', som_(p), 'sujo', g('Sujo'), 'vermelha', g('Vermelha'), 'estado', g('Estado', p)); yield .6; yield from foto('esbarrao_' + nome); yield 3
    J.set_editor_property('SujoAte', 0.0); p = min((q for q in todos(PED) if g('Estado', q) == 0 and not g('Interno', q) and not g('Pm', q)), key=dist); vai(p.get_actor_location() + p.get_actor_forward_vector() * 400 + V0(0, 0, 100), 100); t0 = time.time(); m = 9999
    while time.time() - t0 < 12: d_ = p.get_actor_location() - J.get_actor_location(); m = min(m, math.hypot(d_.x, d_.y)); yield .05
    diz('jogador parado: a pessoa chegou a no minimo %.0f cm, agora a %.0f m' % (m, dist(p)))
    for i in range(4): chama('Frase', i, o=p); diz('direto', i, som_(p)); yield .3
    vai(p.get_actor_location() + p.get_actor_forward_vector() * 600 + V0(0, 0, 100), 100); olha(p); chama('BotaMascara', True); t0 = time.time(); u = None; ouviu = {}
    while time.time() - t0 < 24:
        if g('Estado', p) != u: u = g('Estado', p); vz = p.get_components_by_class(unreal.AudioComponent)[0].get_editor_property('sound'); diz('mascara %.1f s' % (time.time() - t0), 'estado', u, 'som', vz and vz.get_name(), 'procurado', g('Procurado')); yield from foto('mascara_%d' % u)
        for q in todos(PED):
            if 'voz_masc' in som_(q) and q not in ouviu: ouviu[q] = 1; diz('susto falou %.1f s' % (time.time() - t0), som_(q), 'estado', g('Estado', q), 'a %.0f m' % (dist(q)))
        olha(p); yield .1


def noite():
    yield from comeca(False); m = mundo(); vai(chao(700, 480), 100); olha(V(795, 519, 0)); yield 1; yield from foto('praca_dia'); chama('PoeChuva', 1.0, o=m); yield 3; yield from foto('praca_chuva'); est = lambda: [sum(g('Estado', p) == k for p in todos(PED) if not g('Fixo', p) and not g('Interno', p)) for k in range(13)]; diz('chuva', est()); yield 6; diz('chuva', est())
    chama('PoeChuva', 0.0, o=m); chama('PoeHora', 22.0, o=m); yield 7; diz('noite', est(), 'noite %.1f' % g('Noite', m)); yield from foto('praca_noite'); T = 'roupa'; vai(local(T, 0, -10)); olha(local(T, 0, 0)); yield 5.5; yield from foto('loja_fechada'); T = 'burger'; vai(local(T, 0, -10)); olha(local(T, 0, 0)); yield 5.5; yield from foto('loja_24h'); T = 'joia'; vai(local(T, 0, -10)); olha(local(T, 0, 0)); yield 1


def passeio():
    """fotos da cidade para conferir o visual, e quadros por segundo"""
    yield from comeca(False)
    for n, x, y, a, b in (('arvores_1', 700, 500, 20, -3), ('arvores_2', 600, 330, 60, 0), ('praia', 596, 850, 60, 0), ('rua_1', 420, 150, 0, -4), ('parque', 1530, 333, 0, -4), ('lago', 800, 246, 0, -4), ('rua_2', 1650, 560, 30, -2)):
        vai(chao(x, y), 100); PC.set_control_rotation(unreal.Rotator(0, b, a)); yield 2.5; t1 = time.time(); q0 = unreal.SystemLibrary.get_frame_count(); yield 1.5; diz(n, 'fps %.0f' % ((unreal.SystemLibrary.get_frame_count() - q0) / (time.time() - t1))); yield from foto('passeio_' + n)


def policia(xinga=False):
    yield from comeca(True, 2); vai(V(640, 212, 0), 0)
    r = unreal.SystemLibrary.line_trace_single(W, V(640, 212, 9000), V(640, 212, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); vai(V(640, 212, r.to_tuple()[4].z)); yield 1
    chama('ChamaPolicia', J.get_actor_location()); t0 = time.time(); estado('chamada'); carro = None; tirou = False
    while time.time() - t0 < 45:
        yield .5; vs = [c for c in todos(CAR) if g('Policia', c) and g('Modo', c)]
        if vs:
            carro = min(vs, key=dist)
            if not tirou and dist(carro) < 45: tirou = True; olha(carro); yield .3; diz('viatura a %.0f m, %.0f km/h' % (dist(carro), g('Vel', carro) * .036)); yield from foto('viatura_chegando')
        if g('OrdemEm') > 0: break
    ps = todos(POL); diz('%.0fs: policiais %d, dist %s, ordem %.1f' % (time.time() - t0, len(ps), ['%.0f' % dist(p) for p in ps], g('OrdemEm')))
    if not ps: return
    q = min(ps, key=dist); olha(q); yield 1; yield from foto('abordagem'); estado('abordagem')
    baixa('Q'); yield .6; diz('roda aberta', g('RodaAberta')); yield from foto('roda_q'); yield from aperta('3' if xinga else '1'); yield .2; diz('opcao', g('RodaOp')); solta('Q'); yield .5
    if xinga:
        for i in range(25):
            yield 1
            if i in (2, 6): q = min(todos(POL), key=dist); olha(q); yield .2; yield from foto('tiroteio_%d' % i)
            if i % 5 == 0: estado('tiroteio')
            if g('FasePrisao') == 5: break
        yield 4; estado('caiu'); yield from foto('hospital_tela'); yield 6; estado('hospital'); yield from foto('hospital'); return
    for i in range(7):
        yield .28; m = lambda p, b: round(p.get_component_by_class(unreal.SkeletalMeshComponent).get_socket_location(b).z - J.get_actor_location().z)
        diz([(m(p, 'Bip01-Pelvis'), m(p, 'Bip01-L-Foot'), m(p, 'Bip01-R-Foot'), round(p.get_actor_location().z - J.get_actor_location().z), round(p.get_velocity().length()), str(p.get_component_by_class(unreal.CharacterMovementComponent).get_editor_property('movement_mode'))[13:22]) for p in todos(POL)])
    for c in todos(COI):
        if g('Tipo', c) == 9: m = c.get_component_by_class(unreal.StaticMeshComponent); diz('largada', m.static_mesh.get_name(), c.get_actor_rotation(), [round(v) for v in (c.get_actor_location() - J.get_actor_location()).to_tuple()], [round(v) for v in c.get_actor_bounds(False)[1].to_tuple()])
    yield from foto('rendido'); diz('fase', g('FasePrisao')); fase = 0
    for i in range(80):
        yield .5
        if g('FasePrisao') != fase:
            fase = g('FasePrisao'); diz('fase', fase, '%.0fs' % (time.time() - t0))
            if fase in (2, 3): yield 1; yield from foto('prisao_%d' % fase)
            if fase == 4: yield 3; yield from foto('preso')
            if fase == 0: break
    yield 1.5; estado('solto'); yield from foto('solto')


def grava(n, seg):
    """grava o que sai na caixa de som em Saved/Som/<n>.wav"""
    A = unreal.AudioMixerLibrary if hasattr(unreal, 'AudioMixerLibrary') else unreal.AudioMixerBlueprintLibrary
    A.start_recording_output(W, seg); yield seg; A.stop_recording_output(W, unreal.AudioRecordingExportType.WAV_FILE, n, P + 'Saved/Som'); yield .4; diz('gravou', n)


def som():
    os.makedirs(P + 'Saved/Som', exist_ok=True); yield from grava('menu', 3)
    yield from comeca(True, 4); yield from grava('rua', 5); baixa('DIR'); yield .8; baixa('ESQ'); yield from grava('tiros', 2); solta('ESQ'); solta('DIR'); chama('ChamaPolicia', J.get_actor_location()); yield 3; yield from grava('sirene', 5)


def capuz():
    yield from comeca(True, 1); yaw = PC.get_control_rotation().yaw; b = g('Braco')
    for i, a in enumerate((0, 90, 180, 270)):
        PC.set_control_rotation(unreal.Rotator(0, -12, yaw + a)); yield .7; unreal.SystemLibrary.execute_console_command(W, 'r.MotionBlurQuality 0'); yield .05; yield from foto('capuz_%d' % i)
    cs = todos(CAR); diz('carros', len(cs))
    vai(V(640, 212, 0), 0); r = unreal.SystemLibrary.line_trace_single(W, V(640, 212, 9000), V(640, 212, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); vai(V(640, 212, r.to_tuple()[4].z)); chama('ChamaPolicia', J.get_actor_location())
    chao = J.get_actor_location().z
    for i in range(100):
        yield .25; ps = todos(POL)
        if g('OrdemEm') > 0 and not g('Rendido'): chama('Responde', 1)
        if g('FasePrisao') == 1 and not e.get('an'):
            e['an'] = 1; yield .8; yield from foto('policial_andando')
            c = min(ps, key=dist).get_component_by_class(unreal.SkeletalMeshComponent); diz('malha', c.get_editor_property('relative_location'), 'pe', c.get_socket_location('Bip01-R-Foot').z - J.get_actor_location().z, 'quadril', c.get_socket_location('Bip01-Pelvis').z - J.get_actor_location().z, 'corpo', c.get_world_location().z - J.get_actor_location().z)
        if ps: diz([(round(p.get_actor_location().z - J.get_actor_location().z), round(dist(p), 1), str(p.get_component_by_class(unreal.CharacterMovementComponent).get_editor_property('movement_mode')).split('.')[-1][:12], round(p.get_velocity().z), round(p.get_velocity().length())) for p in ps], g('FasePrisao'))
        if g('FasePrisao') > 1: break


def chuva():
    """chuva em volta, respingo no chao e nada de chuva embaixo de telhado"""
    yield from comeca(False); M = mundo(); M.set_editor_property('Hora', 15.0) if 'Hora' in dir(M) else None
    import re as _r; nomes = _r.findall(r'^var (\w+)', open(P + 'Ferramentas/roubo/mundo.bp', encoding='utf-8').read(), _r.M); diz('mundo', nomes)
    def molha(): [M.set_editor_property(n, v) for n, v in (('Chuva', 1.0), ('ChuvaAlvo', 1.0)) if n in nomes]
    for i in range(12): molha(); yield .4
    diz('chuva', g('Chuva', M)); yield from foto('c_rua'); olha(J.get_actor_location() + unreal.Vector(900, 0, 0), -35); molha(); yield .6; yield from foto('c_chao'); vai(local('lanche', 0, 0)); olha(local('lanche', 0, -9), -4); molha(); yield 1.2; yield from foto('c_dentro')


def pernas():
    """as pernas se mexem ao andar de lado e de costas mirando? amplitude do pe em relacao ao corpo"""
    yield from comeca(True); vai(chao(640, 212)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1.5
    for n in (1, 2, 4):
        yield from pega_arma(n); yield .8
        for mira in (False, True):
            if mira: baixa('DIR'); yield 1; yield from foto('p_arma%d_mira' % n)
            for ang in (0, 90, 180, -90):
                a0 = math.radians(PC.get_control_rotation().yaw + ang); d0 = unreal.Vector(math.cos(a0), math.sin(a0), 0); fr = []; la = []; t0 = time.time()
                while time.time() - t0 < 2.2:
                    J.add_movement_input(d0, 1.0)
                    if time.time() - t0 > 1.0: q = J.get_actor_transform().inverse_transform_location(osso('Bip01-L-Foot')); fr.append(q.x); la.append(q.y)
                    yield 0
                v = J.get_velocity(); diz('arma %d mira %s ang %4d vel %3.0f passo frente %.0f lado %.0f' % (n, g('Mirando'), ang, math.hypot(v.x, v.y), max(fr) - min(fr), max(la) - min(la)))
                if mira and ang in (0, 90): PC.set_control_rotation(unreal.Rotator(0, -10, PC.get_control_rotation().yaw)); yield from foto('p_arma%d_%d' % (n, ang))
            if mira: solta('DIR'); yield .4

def movimento():
    """parado, andando, correndo e agachado, de lado; mede se o pe escorrega"""
    yield from comeca(False); vai(chao(640, 212)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1.5
    def mede(nome, tecla=None, seg=1.8, ang=0):
        a0 = math.radians(PC.get_control_rotation().yaw + ang); d0 = unreal.Vector(math.cos(a0), math.sin(a0), 0)
        if tecla: baixa(tecla)
        t0 = time.time(); vs = []; u = None; fez = False
        while time.time() - t0 < 1.2: J.add_movement_input(d0, 1.0); yield 0
        t0 = time.time()
        while time.time() - t0 < seg:
            J.add_movement_input(d0, 1.0); q = {l: osso('Bip01-%s-Foot' % l) for l in 'LR'}; n = time.time()
            if u:
                vs.append(min(math.hypot((q[l] - u[0][l]).x, (q[l] - u[0][l]).y) for l in 'LR') / max(.001, n - u[1]))
            u = (q, n)
            if not fez and n - t0 > 1.0: fez = True; PC.set_control_rotation(unreal.Rotator(0, -8, math.degrees(a0) + 75)) if not g('Mirando') else None; unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO m_' + nome); u = None
            yield 0
        vs.sort(); v = J.get_velocity(); diz('%-12s velocidade %.0f  pe no chao escorrega %.0f cm/s (mediana)' % (nome, math.hypot(v.x, v.y), vs[len(vs) // 2] if vs else -1)); PC.set_control_rotation(unreal.Rotator(0, -10, math.degrees(a0) - ang))
        if tecla: solta(tecla)
        yield .5
    yield 1; yield from foto('m_parado'); yield from mede('andando'); yield from mede('correndo', 'SHIFT'); yield from aperta('C'); yield .8; yield from foto('m_agachado'); yield from mede('agachado_anda'); yield from aperta('C'); yield .8
    chama('Trapaca'); yield from aperta('G', 1.0); yield 6.4; yield from foto('m_mascara')
    for n, k in ((1, 'pistola'), (2, 'fuzil')): yield from pega_arma(n); yield .8; yield from foto('m_%s_parado' % k); yield from mede(k + '_anda'); yield from mede(k + '_corre', 'SHIFT'); baixa('DIR'); yield 1; yield from foto('m_%s_mira' % k); yield from mede(k + '_lado', None, 1.4, 90); yield from mede(k + '_costas', None, 1.4, 180); solta('DIR'); yield .4


def tiro(): yield from policia(True)


e = dict(t=0, n=0, r=None)


def tick(dt):
    global J, W, PC
    try:
        n = time.time()
        if n < e['t']: return
        if not e['r']:
            W = next((w for w in unreal.ObjectIterator(unreal.World) if w.get_name() == 'Ilhas' and G.get_player_pawn(w, 0)), None)
            if not W: e['t'] = n + .5; return
            J, PC = G.get_player_pawn(W, 0), G.get_player_controller(W, 0); unreal.log('jogo'); H[0] = janela(); U.SetWindowPos(wintypes.HWND(H[0]), wintypes.HWND(1), 0, 0, 0, 0, 0x13); e['r'] = globals()[os.environ['ROTEIRO']](); e['t'] = n + 9; diz('jogador', J.get_class().get_name()); return
        e['t'] = n + next(e['r'])
    except StopIteration: fim('FIM')
    except Exception:
        import traceback
        fim('ERRO ' + traceback.format_exc())


def fim(x): diz(x); unreal.unregister_slate_post_tick_callback(h); unreal.SystemLibrary.execute_console_command(W, 'quit')


h = unreal.register_slate_post_tick_callback(tick)