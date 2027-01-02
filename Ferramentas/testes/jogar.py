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


NOME = dict(TAB='Bolsa', P='Pausa', SHIFT='Corre', C='Agacha', B='Bau', W='Frente', S='Tras', A='Esq', D='Dir', ESQ='Tiro', DIR='Mira', Seis='Seis'); NOME.update(zip('012345', ('Zero', 'Um', 'Dois', 'Tres', 'Quatro', 'Cinco')))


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


def mirar(p, seg=1.2):
    """poe a mira da tela no peito da pessoa (a camera fica ao lado do ombro)"""
    t1 = time.time()
    while time.time() - t1 < seg: PC.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(PC.get_editor_property('player_camera_manager').get_camera_location(), osso('Bip01-Spine2', p))); yield 0


def vai(p, z=100): J.set_actor_location(p + unreal.Vector(0, 0, z), False, True)


def perto(p, m, ang=None):
    """poe o jogador a m metros da pessoa, na frente dela"""
    f = p.get_actor_forward_vector() if ang is None else unreal.Vector(math.cos(ang), math.sin(ang), 0); q = p.get_actor_location() + f * m * 100
    r = unreal.SystemLibrary.line_trace_single(W, q + unreal.Vector(0, 0, 150), q - unreal.Vector(0, 0, 400), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    vai(unreal.Vector(q.x, q.y, r.to_tuple()[4].z if r else q.z)); olha(p)


def local(tema, x, y, z=0, k=0):
    l = [q for q in L['locais'] if q['tema'] == tema][k]; c, q = math.cos(l['ang']), math.sin(l['ang']); e = l.get('f', 1.0); x, y = (x * e, (y + 5.5) * e - 5.5) if l['tipo'] == 'loja' else (x, y); return V(l['x'] + x * c - y * q, l['y'] + x * q + y * c, (l['z'] + z) * 100)


def estado(t): diz('  %-26s tela %d modo %s arma %d acao %d procurado %d forca %d vida %.0f R$ %d itens %s dica "%s" aviso "%s"' % (t, g('Tela'), g('Modo'), g('Arma'), g('Acao'), g('Procurado'), g('Forca'), g('Vida'), g('Dinheiro'), list(g('ItNome')), g('Dica') if g('TemAlvo') else '', g('Aviso')))


def poe_var(n, v): J.set_editor_property(n, v, unreal.PropertyAccessChangeNotifyMode.NEVER)      # sem avisar o editor: o aviso remonta o personagem e solta mochila e arma


def usa(id):
    """usa o produto pela roda (poe na casa 6 se nao estiver em nenhuma)"""
    if id not in list(g('Rd')): chama('PoeRoda', id, 6); yield .1
    chama('UsaRoda', list(g('Rd')).index(id))


def pega_arma(n):
    if n == 0: chama('TrocaArma', 0); yield .8; return
    if g('Arma') != n: yield from usa(n + 4); yield .5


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
    for i in (0, 1, 3): yield from pega_arma(i + 1); diz('arma', g('Arma')); yield from foto('arma_%d' % g('Arma'))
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
    chama('Trapaca'); yield .4; diz('roda', list(g('Rd')), 'grade', list(zip(g('GrNome'), g('GrTam'), g('GrQt'))), 'usado', g('Usado')); yield from foto('slots_cheios')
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
    yield from comeca(True, None, False); vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1; ML = unreal.MathLibrary; Q = json.load(open(P + 'Ferramentas/roubo/pega.json', encoding='utf-8'))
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
    yield from comeca(False); vai(chao(650, 136)); yield 1; PC.set_control_rotation(unreal.Rotator(0, -10, 0)); cam = lambda: PC.player_camera_manager.get_camera_rotation().yaw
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
    yield from comeca(False); som_ = lambda q: (lambda s: s.get_name() if s else '')(q.get_components_by_class(unreal.AudioComponent)[0].get_editor_property('sound')); vai(chao(650, 136)); yield 1
    for m in (True, False):
        p = min((q for q in todos(PED) if g('Estado', q) in (0, 1) and not g('Interno', q) and not g('Fixo', q) and not g('Pm', q) and g('Mulher', q) == m), key=dist); vai(p.get_actor_location() + p.get_actor_forward_vector() * 260, 100); olha(p, -6); yield .3; chama('Ouve', o=p); t0 = time.time(); u = None
        while time.time() - t0 < 18:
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
    for n, a, b in (('estoque', (-4.9, 7.5), (-6, 5.9)), ('copa', (-4.8, 9.4), (-6, 11)), ('deposito', (1.3, 7.9), (-.8, 5.6)), ('bancada', (-.6, 6.9), (2.3, 7.6)), ('corredor2', (2.0, 10.6), (-3, 9.4)), ('escritorio', (4.3, 8), (6, 6))): vai(local(T, *a)); olha(local(T, *b), -16); yield .8; yield from foto('l_' + n)
    ps = [k for k in todos(COI) if g('Tipo', k) == 2 and not g('Trancada', k) and (k.get_actor_location() - local(T, 0, 8.5, 1)).length() < 900]; diz('portas de dentro', len(ps)); vai(local(T, 1.6, 9.9)); olha(local(T, 2.7, 9.9)); yield .7; estado('porta do escritorio'); yield from aperta('E'); yield 1.6; yield from caminha([(3.6, 9.7), (4, 8.6)], T)
    c = coisa_em(3, local(T, 6.3, 6.1, .5)); diz('cofre no escritorio', bool(c)); yield from (abre_cofre(c) if c else ())
    vai(local(T, -3, 6.1)); olha(local(T, -3, 5)); yield .7; estado('porta da frente'); yield from aperta('E'); yield 1.6; yield from caminha([(-3, 5), (-3, 3.9)], T); olha(local(T, 0, -4)); yield .5; yield from foto('l_saiu_na_frente')
    vai(local(T, 4.6, 13.2)); olha(local(T, 4.6, 16)); yield .8; estado('lixeira'); vai(local(T, 3.3, 14.2)); yield .5; yield from aperta('E'); yield 1; diz('escondido', g('Escondido')); yield from aperta('E'); yield .6; diz('saiu', not g('Escondido'))
    vai(local(T, 0, 0)); olha(local(T, -6, .5), -12); yield .7; yield from foto('l_salao'); vai(local('joia', 0, -1.5)); olha(local('joia', 0, 5), -12); yield 1; yield from foto('l_joias'); vai(local('ferragem', -3, -.5)); olha(local('ferragem', -6.3, -.8), -12); yield 1; yield from foto('l_prateleira')


def _reta(a, b, ig=()):
    r = unreal.SystemLibrary.line_trace_single(W, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, list(ig), unreal.DrawDebugTrace.NONE, True); return r.to_tuple() if r else None


def camera30():
    """toda camera de seguranca presa no teto ou na parede"""
    yield from comeca(False, None, False); cs = [c for c in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.load_class(None, COI + '.BP_Coisa_C')) if c.get_editor_property('Tipo') == 17]; ruim = 0; sup = [a for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.StaticMeshActor) if a.static_mesh_component.static_mesh and 'suporte_camera' in a.static_mesh_component.static_mesh.get_name()]
    for c in cs:
        tem = [a for a in sup if (a.get_actor_location() - c.get_actor_location()).length() < 60]; p, d = c.get_actor_location(), c.get_actor_forward_vector(); q = p + unreal.Vector(0, 0, 17); teto = _reta(p, p + unreal.Vector(0, 0, 500), [c, J] + sup); d = tem[0].get_actor_forward_vector() if tem else d; par = _reta(q, q - d * 100, [c, J] + sup); ok = bool(par and abs(par[3] - 72) < 9) if tem else bool(teto and (teto[3] < 24 or abs(teto[3] - 107) < 4))      # 107: loja, presa no forro, que nao tem colisao (escala.TETO)
        if tem and not ok: ok = any(a.get_actor_label() == 'Poste da camera' and abs((a.get_actor_location() - p).length_2d() - 77) < 9 for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.StaticMeshActor)) if hasattr(p, 'length_2d') else any(abs(math.hypot(a.get_actor_location().x - p.x, a.get_actor_location().y - p.y) - 77) < 9 and 'Cylinder' in a.static_mesh_component.static_mesh.get_name() for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.StaticMeshActor) if a.static_mesh_component.static_mesh)
        if not ok: ruim += 1
        if not ok or os.environ.get('TUDO30'): diz('SOLTA' if not ok else 'presa', [round(v) for v in p.to_tuple()], 'giro', round(c.get_actor_rotation().yaw), 'suporte', len(tem), 'teto', teto and (round(teto[3]), str(teto[9].get_actor_label())[:20] if teto[9] else ''), 'parede', par and round(par[3]))
    diz('cameras', len(cs), 'soltas', ruim, 'ok' if not ruim else 'FALHOU')


def _pneus(c):
    """de cada roda: quanto a parte de baixo dela esta acima (+) ou abaixo (-) do chao que se ve, em cm"""
    r = []; ig = [c, J]
    for q in c.get_components_by_class(unreal.StaticMeshComponent):
        if q.get_name() in ('Roda1', 'Roda2', 'Roda3', 'Roda4') and q.static_mesh:
            raio = c.get_editor_property('Raio'); o = q.get_world_location(); h = _reta(o + unreal.Vector(0, 0, 25), o - unreal.Vector(0, 0, 200), ig); r.append((round(o.z - raio - h[4].z, 1), str(h[9].get_actor_label() if h[9] else '')[:22]) if h else (None, 'NADA'))
    return r


def parados30():
    """carros estacionados do cenario (malhas soltas): o pneu encosta no chao que se ve"""
    yield from comeca(False, None, False); K = unreal.load_class(None, CAR + '.BP_Carro_C'); e = []; ig0 = [a for a in unreal.GameplayStatics.get_all_actors_of_class(W, K)] + [J] + list(unreal.GameplayStatics.get_all_actors_with_tag(W, 'Parado'))
    for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor):
        if isinstance(a, unreal.Pawn) or a in ig0: continue
        for q in a.get_components_by_class(unreal.StaticMeshComponent):
            m = q.static_mesh
            if not m or '/Carros' not in m.get_path_name() and '_roda' not in m.get_name(): continue
            b = m.get_bounds(); roda = '_roda' in m.get_name(); ts = [q.get_instance_transform(k, True) for k in range(q.get_instance_count())] if isinstance(q, unreal.InstancedStaticMeshComponent) else [q.get_world_transform()]
            for x in ts:
                o = x.transform_location(b.origin); base = o.z - b.box_extent.z * abs(x.scale3d.z)
                if o.z > 30000 or o.z < -500: continue
                h = _reta(unreal.Vector(o.x, o.y, base + 60), unreal.Vector(o.x, o.y, base - 200), ig0 + [a]); e.append((round(base - h[4].z, 1) if h else -999, m.get_name(), str(h[9].get_actor_label())[:22] if h and h[9] else 'NADA', a.get_actor_label()[:24], [round(z / 100) for z in o.to_tuple()], roda))
    diz('pecas de carro parado', len(e)); r = {}
    for x in e: r.setdefault(x[1], []).append(x[0])
    for k, v in sorted(r.items()): v.sort(); diz('  ', k, len(v), 'min', v[0], 'meio', v[len(v) // 2], 'max', v[-1])
    for x in sorted(e)[:14]: diz('   ', x)


def afunda30():
    """nenhum pneu do transito dentro do asfalto: o jogador vai atras dos carros pela cidade"""
    yield from comeca(False, None, False); K = unreal.load_class(None, CAR + '.BP_Carro_C'); E = {'perto': [], 'longe': []}; tc = [c for c in unreal.GameplayStatics.get_all_actors_of_class(W, K) if c.get_editor_property('Modo') < 4]; t0 = time.time(); k = 0
    while time.time() - t0 < 60 and k < 24:
        al = tc[(k * 7) % len(tc)]; k += 1; vai(al.get_actor_location() + al.get_actor_right_vector() * 700, 150); yield 1.5
        for n in range(3):
            for c in tc:
                if c.get_editor_property('Modo') > 3: continue
                d = (c.get_actor_location() - J.get_actor_location()).length() / 100
                for i, (v, nome) in enumerate(_pneus(c)): E['perto' if d < 115 else 'longe'].append((v if v is not None else -999, i, round(d), str(c.get_editor_property('Modelo')), nome, [round(z / 100) for z in c.get_actor_location().to_tuple()], round(c.get_actor_rotation().pitch), round(c.get_actor_rotation().roll)))
            yield .3
    for k, e in E.items():
        a = [x for x in e if x[0] < -3]; b = [x for x in e if x[0] > 5]; diz(k, 'medidas', len(e), 'afundadas', len(a), 'no ar', len(b), 'ok' if len(a) + len(b) < len(e) * .01 else 'FALHOU')
        for x in sorted(a)[::max(1, len(a) // 12)][:13] + sorted(b)[-4:]: diz('   ', x)


def fotos30():
    """fotos: galeria do museu com as obras, cameras presas e carros na rua"""
    yield from comeca(False, None, False); K = unreal.load_class(None, CAR + '.BP_Carro_C'); A = [k for k in todos(COI) if str(g('Nome', k)).startswith(('Quadro', 'Vaso', 'Ta'))]; k = [a for a in A if 'sol no mar' in str(g('Nome', a))][0]; p = k.get_actor_location(); d = k.get_actor_right_vector() * -1; r = k.get_actor_forward_vector(); UZ = unreal.Vector(0, 0, 1)
    vai(p + d * 600 - UZ * 120, 0); yield 2
    for n, de, pa in (('a30_galeria', p + d * 1250 + r * 500 + UZ * 130, p + r * 900 + d * 200), ('a30_quadros', p + d * 420 + r * 700 + UZ * 40, p + r * 700 + UZ * 50)): volta = foto_de(de, pa); yield 1.2; yield from foto(n)
    vs = [a for a in A if str(g('Nome', a)).startswith('Vaso')]; v = min(vs, key=lambda a: (a.get_actor_location() - p).length()).get_actor_location(); volta = foto_de(v + d * 330 + UZ * 70, v + UZ * 20); yield 1; yield from foto('a30_vaso')
    for i, c in enumerate([c for c in todos(COI) if g('Tipo', c) == 17 and str(c.get_actor_label()).split()[1] in ('MUSEU', 'BANCO', 'Condominio')] or [c for c in todos(COI) if g('Tipo', c) == 17 and any((c.get_actor_location() - unreal.Vector(*q)).length() < 40 for q in ((-55949, -45730, 1705), (-57567, -44496, 1705), (-23796, -17248, 890), (-43020, -11740, 845), (-39360, -10830, 930)))]):
        q = c.get_actor_location(); w = c.get_actor_forward_vector(); vai(q + w * 500 - UZ * 200, 0); volta = foto_de(q + w * 380 + c.get_actor_right_vector() * 230 - UZ * 90, q - w * 40); yield 1.3; yield from foto('c30_%d' % i)
        if i > 4: break
    tc = [c for c in todos(CAR) if g('Modo', c) == 0]
    for i, c in enumerate(tc[:3]): vai(c.get_actor_location() + c.get_actor_right_vector() * 900, 100); yield 2; q = c.get_actor_location() + c.get_actor_forward_vector() * 500; volta = foto_de(q + c.get_actor_right_vector() * 420 + UZ * 90, q + UZ * 30); yield .35; yield from foto('r30_%d' % i)
    volta()


def arte30():
    """obras do museu: limite por mochila, todas ao alcance, so no porta-malas, testemunha descreve o carro, patrulha reconhece e venda so de carro"""
    yield from comeca(False); AN = [str(x) for x in g('ArNome')]; A = [k for k in todos(COI) if str(g('Nome', k)) in AN]; diz('obras no mapa', len(A), 'ok' if len(A) == 32 or len(A) == 16 else 'FALHOU')
    for m, q in ((15, 1), (25, 2), (45, 3)):
        poe_var('Mochila', m); poe_var('ItNome', []); poe_var('ItValor', []); poe_var('Dinheiro', 0); chama('Conta'); r = [chama('Guarda', AN[i], 1000) for i in range(4)]; diz('mochila', m, 'coube', r.count(True), 'aviso', g('Aviso'), 'ok' if r.count(True) == q else 'FALHOU')
    poe_var('Mochila', 15); poe_var('ItNome', []); poe_var('ItValor', []); chama('Conta'); ruim = []
    for k in A:
        c = g('Centro', k); bom = False
        for ang in range(0, 360, 45):
            for dd in (120, 170):
                p = c + unreal.Vector(math.cos(math.radians(ang)) * dd, math.sin(math.radians(ang)) * dd, 0); h = _reta(p, p - unreal.Vector(0, 0, 400), [J, k])
                if not h or unreal.SystemLibrary.capsule_trace_single(W, h[4] + unreal.Vector(0, 0, 98), h[4] + unreal.Vector(0, 0, 99), 34, 88, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J], unreal.DrawDebugTrace.NONE, True): continue
                J.set_actor_location(h[4] + unreal.Vector(0, 0, 98), False, True); d = c - p; J.set_actor_rotation(unreal.Rotator(0, 0, math.degrees(math.atan2(d.y, d.x))), True)
                if chama('Alcanca', k): bom = True; break
            if bom: break
        if not bom: ruim.append(str(k.get_actor_label()))
        yield 0
    diz('ao alcance', len(A) - len(ruim), 'de', len(A), 'ok' if not ruim else 'FALHOU', ruim[:6]); k = A[2]; chama('Guarda', AN[2], 5500)
    # porta-malas e testemunha
    ca = [q for q in todos(CAR) if g('Origem', q)][0]; o = chao(650, 136); ca.set_actor_location(o + unreal.Vector(300, 0, 0), False, True); ca.set_editor_property('Modo', 4); poe_var('Procurado', 0); poe_var('Ligando', False); vai(o); yield 1
    poe_var('TemAlvo', 4); chama('UsaCarro'); diz('entrar com a obra:', g('Aviso'), 'ok' if not g('Dirigindo') and g('Acao') == 0 and 'porta-malas' in str(g('Aviso')) else 'FALHOU')
    poe_var('AlvoCarro', ca); ps = [p for p in g('Pessoas') if not g('Pm', p) and not g('Fixo', p) and not g('Interno', p) and g('Estado', p) < 2]
    for p in ps: (p.get_actor_location() - J.get_actor_location()).length() < 4000 and p.set_actor_location(p.get_actor_location() + unreal.Vector(0, 0, 0), False, True)
    poe_var('DescAte', 0.); chama('UsaBau'); yield 1.2; diz('porta-malas aberto', g('MalaAb'), 'tela', g('Tela')); chama('Passa', 0); diz('no carro', list(g('BauNome')), 'na mochila', list(g('ItNome')), 'ok' if len(g('BauNome')) == 1 and not len(g('ItNome')) else 'FALHOU'); yield from foto('a30_bau')
    p = ps[0]; _c = J.get_actor_location(); _an = [a_ for a_ in range(0, 360, 20) if not _reta(_c + unreal.Vector(0, 0, 60), _c + unreal.Vector(math.cos(math.radians(a_)) * 650, math.sin(math.radians(a_)) * 650, 70), [J])]; diz('  lados livres', _an); _v = unreal.Vector(math.cos(math.radians(_an[0])) * 600, math.sin(math.radians(_an[0])) * 600, 0); p.set_actor_location(_c + _v, False, True); p.set_actor_rotation(unreal.Rotator(0, 0, _an[0] + 180), True); p.set_editor_property('Estado', 0); t1 = time.time()
    diz('  antes: estado', g('Estado', p), 'vida', g('Vida', p), 'procurado', g('Procurado'), 'obra', g('ArTem'), g('MalaAb'))
    while time.time() - t1 < 9 and g('Estado', p) != 4: p.set_actor_location(_c + _v, False, True); p.set_actor_rotation(unreal.Rotator(0, 0, _an[0] + 180), True); yield 0
    _e = p.get_actor_location() + unreal.Vector(0, 0, 160); _h = _reta(_e, J.get_actor_location() + unreal.Vector(0, 0, 60), [J, p]); diz('  por que', 'estado', g('Estado', p), 'dist', round(dist(p)), 'de frente', round(p.get_actor_forward_vector().dot((J.get_actor_location() - p.get_actor_location()).normal()), 2), 'tapado por', _h and str(_h[9]), 'MalaAb', g('MalaAb'), 'na lista', p in list(g('Pessoas')), 'viu', chama('VeArte', o=p))
    diz('testemunha ligou', g('Estado', p) == 4, 'de quantos s', round(time.time() - t1, 1), 'Ligando', g('Ligando'), 'ok' if g('Ligando') else 'FALHOU'); t1 = time.time()
    while time.time() - t1 < 22 and g('DescAte') <= 0: yield .2
    diz('carro descrito', g('DescAte') > 0, g('DescC') == ca, 'marcado', g('TemVisto'), 'aviso', g('Aviso'), 'procurado', g('Procurado'), 'ok' if g('DescAte') > 0 and g('DescC') == ca and g('Procurado') > 0 else 'FALHOU')
    # mochila pequena: tira do carro so 1
    poe_var('BauNome', [AN[0], AN[3], AN[12], AN[13]]); poe_var('BauValor', [1, 2, 3, 4]); chama('Conta'); yield .3; yield from foto('a30_bau2'); poe_var('ItNome', []); poe_var('ItValor', []); chama('Conta'); chama('Passa', 100); chama('Passa', 100); diz('do carro para a mochila', len(g('ItNome')), g('Aviso'), 'ok' if len(g('ItNome')) == 1 else 'FALHOU'); chama('FechaMala'); chama('MudaTela', 1); yield .5
    # venda: longe do carro nao, perto do carro sim
    pode = lambda: chama('PodeSel', 0); a = pode(); ca.set_actor_location(o + unreal.Vector(9000, 0, 0), False, True); b = pode(); diz('receptador: carro perto', a, 'longe', b, 'ok' if a and not b else 'FALHOU')
    # patrulha: dirigindo o carro descrito, sem mascara
    chama('Despistou'); chama('BotaMascara', False); poe_var('Crime', 0.); poe_var('ItNome', []); poe_var('ItValor', []); v = [q for q in g('Viaturas') if g('Modo', q) == 0][0]; ca.set_actor_location(v.get_actor_location() + v.get_actor_right_vector() * 900 + v.get_actor_forward_vector() * 500, False, True); vai(ca.get_actor_location() + unreal.Vector(0, 250, 0)); chama('EntraCarro', ca); poe_var('RoupaVista', False); n = 0; t1 = time.time()
    while time.time() - t1 < 8 and not n: n = g('Procurado') or g('Alerta', v); yield .1
    diz('  dirigindo', g('Dirigindo'), 'carro certo', g('Carro') == g('DescC'), 'falta', round(g('DescAte') - unreal.GameplayStatics.get_time_seconds(W)), 'distancia', round(dist(v)), 'modo dela', g('Modo', v), 'escondido', g('Escondido'), g('Oculto'), 'NoBanco', round(g('NoBanco')))
    diz('patrulha reconheceu', g('Aviso'), 'alerta', g('Alerta', v), 'procurado', g('Procurado'), 'ok' if g('Alerta', v) or n else 'FALHOU'); yield from foto('a30_patrulha')


def figura30():
    """o que a tela recebe para desenhar as obras"""
    yield from comeca(False, None, False); H = PC.get_hud(); X = [(n, unreal.load_asset('/Game/Roubo/Fx/' + n)) for n in ('T_Arte', 'T_Quadros', 'T_Cartao', 'T_Procurado', 'T_Fotos', 'T_LojaFotos')]
    for k in range(5): diz('tamanhos', [(n, q.blueprint_get_size_x()) for n, q in X]); yield 3
    a = list(g('ArNm', H)); diz('ArNm', len(a), a[:2]); t = unreal.load_asset('/Game/Roubo/Fx/T_Arte'); diz('textura', t and (t.blueprint_get_size_x(), str(t.get_editor_property('compression_settings')), t.get_path_name())); poe_var('ItNome', list(g('ArNome'))[:1] + ['Cartão de crédito']); poe_var('ItValor', [1, 2]); poe_var('Loja', 3); chama('Conta'); chama('MudaTela', 5); yield 1; yield from foto('f30_recept'); chama('MudaTela', 1); yield .3; yield from aperta('TAB'); yield .8; yield from foto('f30_mochila')


def _c32():
    import sys; sys.path.insert(0, 'E:/jogo da Unreal engine de roubar/Ferramentas/roubo'); import casas32 as K; q = K.casas()
    def lc(c, x, y, z=0.0): a, b = math.cos(c['ang']), math.sin(c['ang']); return V(c['x'] + x * a - y * b, c['y'] + x * b + y * a, (c['z'] + z) * 100)
    cs = todos(COI)
    def dentro(c): return [k for k in cs if (lambda d: abs(d.x) < 1150 and abs(d.y) < 1150 and abs(d.z) < 420 and abs(d.x * math.cos(c['ang']) + d.y * math.sin(c['ang'])) < 705 and abs(-d.x * math.sin(c['ang']) + d.y * math.cos(c['ang'])) < 505)(g('Centro', k) - lc(c, 0, 0, 1))]
    return K, q, lc, dentro


def casas32():
    """as 24 casas por dentro: anda da porta ate cada coisa (de verdade, com o corpo do jogador), nada flutua, moradores no lugar"""
    yield from comeca(True); K, q, lc, dentro = _c32(); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE; S = .25; ruim, n, tot, muda = [], 0, [], set(); raio = J.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_radius(); J.set_actor_enable_collision(False)
    for c in q:
        meus = dentro(c); gente = [p for p in todos(PED) if (p.get_actor_location() - lc(c, 0, 0, 1)).length() < 900]; tp = [g('Tipo', k) for k in meus]; tot.append((tp.count(0), tp.count(16), tp.count(3), tp.count(40), tp.count(41))); fora = [J] + gente + [k for k in meus if g('Tipo', k) == 2]
        M = lambda x, y: lc(c, x, y, K.Z) + unreal.Vector(0, 0, 97); livre = lambda x, y: not unreal.SystemLibrary.capsule_trace_single(W, M(x, y), M(x, y) + unreal.Vector(0, 0, 1), raio, 86, TT, False, fora, ND, True); vis, fila = {(0, 0)}, [(0, 0)]
        while fila:
            i, j = fila.pop()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                h = (i + a, j + b); x, y = -3.5 + h[0] * S, -4.2 + h[1] * S
                if h in vis or not (-6.7 < x < 6.7 and -4.7 < y < 4.7) or not livre(x, y): continue
                vis.add(h); fila.append(h)
        cel = [M(-3.5 + i * S, -4.2 + j * S) for i, j in vis]; at = [(k, g('Ativo', k)) for k in meus]
        for k, a in at:
            if g('Tipo', k) == 2: continue
            k.set_editor_property('Ativo', True); p = g('Centro', k); n += 1; ok = False
            for v in sorted(cel, key=lambda v: (v - p).length())[:12]:
                if (v - p).length() > min(215, g('Alcance', k)): break
                J.set_actor_location(v, False, True); d = p - v; J.set_actor_rotation(unreal.Rotator(0, 0, math.degrees(math.atan2(d.y, d.x))), True)
                if chama('Alcanca', k): ok = True; break
            k.set_editor_property('Ativo', a)
            if not ok: ruim.append((c['nome'], c['planta'], K.TEMAS[c['tema']]['nome'], str(g('Nome', k)), round(min((v - p).length() for v in cel))))
        for p in gente:
            v = p.get_actor_location(); r = unreal.SystemLibrary.capsule_trace_single(W, unreal.Vector(v.x, v.y, lc(c, 0, 0, K.Z).z + 95), unreal.Vector(v.x, v.y, lc(c, 0, 0, K.Z).z + 96), 24, 80, TT, False, [J] + gente, ND, True)
            if r: ruim.append(('GENTE PRESA', c['nome'], r.to_tuple()[9].get_actor_label()))
        muda.add((c['tema'], c['planta'])); yield 0
    J.set_actor_enable_collision(True); confere17('coisas que nao da para pegar', [q for q in ruim if 'Porta da garagem' not in q], []); diz('coisas', n, 'combinacoes diferentes', len(muda), 'por casa (roubar, armario, cofre, pagina, esconderijo)', sorted(set(tot))); confere17('em toda casa', all(b[1:] == (2, 2, 1, 1) for b in tot), True)


def fotos32():
    """uma casa de cada tema por dentro: sala, quarto e garagem"""
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); K, q, lc, dentro = _c32()
    VI = {0: ((-6.4, -4.3, -2, 1.1), (-6.4, 1.6, -1, 4.6), (2.0, -4.4, .5, 1.1)), 1: ((-6.4, -4.4, -2, .3), (-6.4, 4.5, -2.4, .8), (2.0, 4.5, -1.6, 1.0)), 2: ((-6.5, -4.4, -3, 1), (-6.5, 1.5, -2.3, 4.6), (2.1, -4.5, -1.6, .5))}
    for t in range(6):
        for k in ((t, t),):
            c = [x for x in q if x['tema'] == t and x['pag'] == t % 2 * 2][0]; vai(lc(c, -3.5, -3.9)); yield 1.4
            for i, (x, y, a, b) in enumerate(VI[c['planta']]): r = foto_de(lc(c, x, y, 2.5), lc(c, a, b, .9)); yield .7; yield from foto('c32_%d_%s' % (t, 'abc'[i])); r()


def hist32():
    """historia: quatro paginas, tela, marca no mapa, cofre com senha, item raro, estante, album, trofeus, salva e carrega"""
    yield from rua17b(); K, q, lc, dentro = _c32(); ks = todos(COI); h = 1; pg = sorted((k for k in ks if g('Tipo', k) == 40 and g('Hist', k) == h), key=lambda k: g('Pag', k)); co = [k for k in ks if g('Tipo', k) == 3 and g('Hist', k) == h]; confere17('paginas e cofre', (len(pg), len(co)), (4, 1)); co = co[0]; se = [k for k in ks if g('Tipo', k) == 41 and g('Par', k) == co][0]
    confere17('cofre comeca escondido', g('Ativo', co), False); casa = lambda k: min(q, key=lambda c: (lc(c, 0, 0, 1) - g('Centro', k)).length())
    def perto(k):
        c = casa(k); p = g('Centro', k); best = None
        for r_ in (70, 90, 110, 130):
            for a in range(0, 360, 30):
                v = unreal.Vector(p.x + r_ * math.cos(math.radians(a)), p.y + r_ * math.sin(math.radians(a)), lc(c, 0, 0, K.Z).z + 98)
                if unreal.SystemLibrary.capsule_trace_single(W, v, v + unreal.Vector(0, 0, 1), 36, 86, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J], unreal.DrawDebugTrace.NONE, True): continue
                J.set_actor_location(v, False, True); J.set_actor_rotation(unreal.Rotator(0, 0, a + 180), True)
                if chama('Alcanca', k): return True
        return False
    def usa(k, t=1.6): ok = perto(k); yield .4; olha(g('Centro', k), -14); yield .5; d = g('Dica'); a = g('AlvoCoisa') == k; yield from aperta('E'); yield t; diz('usou', g('Nome', k), 'chegou', ok, 'alvo', a, 'dica', d)
    def moradores(k): [p.set_actor_location(p.get_actor_location() - unreal.Vector(0, 0, 3000), False, True) for p in todos(PED) if (p.get_actor_location() - g('Centro', k)).length() < 1000]
    for i, k in enumerate(pg[:3]): yield from usa(k, .8); confere17('leu %d' % (i + 1), (g('Tela'), g('HsT')[4 * h + i], chama('HsLidas', h)), (14, True, i + 1)); yield from foto('h32_pag%d' % i); confere17('marcou a proxima', (g('Marca') - g('Centro', pg[i + 1])).length() < 5, True); yield from aperta('E'); yield .4; confere17('fechou', g('Tela'), 1)
    chama('BotaMascara', True); poe_var('Modo', True); moradores(se); yield .5; yield from usa(se, 2.2); confere17('achou o cofre', (g('Ativo', co), g('Ativo', se)), (True, False)); r = foto_de(g('Centro', co) + (J.get_actor_location() - g('Centro', co)) * .9 + unreal.Vector(0, 0, 40), g('Centro', co)); J.set_actor_hidden_in_game(True); yield .8; yield from foto('h32_cofre'); J.set_actor_hidden_in_game(False); r()
    yield from usa(co, 2.6); confere17('sem a historia nao abre', g('Estado', co), 0); yield from foto('h32_semsenha'); poe_var('Modo', False); chama('BotaMascara', False); limpa17b(); yield from usa(pg[3], .8); yield from foto('h32_pag3'); yield from aperta('E'); yield .4; confere17('marcou o cofre', (g('Marca') - g('Centro', co)).length() < 5, True)
    chama('BotaMascara', True); poe_var('Modo', True); yield .5; m0 = g('Dinheiro'); yield from usa(co, 7.5); confere17('abriu com a senha', g('Estado', co), 1); yield from foto('h32_aberto'); chama('PegaTudo'); yield .4; confere17('ganhou o raro', (g('RrT')[h], 'Retrato da condessa' in [str(x) for x in g('ItNome')]), (True, False)); yield from foto('h32_raro'); chama('MudaTela', 1)
    J.set_editor_property('Modo', False); chama('BotaMascara', False); limpa17b(); yield 9; diz('trofeus', [str(n) for n, t in zip(g('TrNm'), g('TrT')) if t]); confere17('trofeu historia e raro', (g('TrT')[6], g('TrT')[8]), (True, True))
    poe_var('AbaI', 2) if False else None; yield from aperta('TAB'); yield .5; PC.get_hud().set_editor_property('AbaI', 2); yield .5; yield from foto('h32_album'); chama('MarcaHist', 4); yield .4; confere17('botao marcar', (g('Marca') - [g('Centro', k) for k in ks if g('Tipo', k) == 40 and g('Hist', k) == 4 and g('Pag', k) == 0][0]).length() < 5, True); yield from aperta('TAB'); yield .4
    es = [k for k in ks if g('Tipo', k) == 44]; confere17('estante', (len(es), sum(not k.get_editor_property('hidden') for k in es), {g('Raro', k) for k in es if not k.get_editor_property('hidden')}), (40, 4, {h})); a = [k for k in es if g('Raro', k) == h]; T = [True] * 10; b = list(g('RrT')); poe_var('RrT', T); chama('MostraRaros')
    for i, k in enumerate(a): vai(k.get_actor_location() + unreal.Vector(0, 200, -140)); yield 1.2; p = k.get_actor_location(); r = foto_de(p + unreal.Vector(-20, 260, 10), p + unreal.Vector(-20, 0, -15)); J.set_actor_hidden_in_game(True); yield .6; yield from foto('h32_estante%d' % i); J.set_actor_hidden_in_game(False); r()
    poe_var('RrT', b); chama('MostraRaros'); vai(chao(650, 136)); yield .5; v = [list(g(n)) for n in ('CrT', 'RpT', 'RrT', 'HsT', 'TrT')]; chama('SalvaJogo', False); yield .5; [poe_var(n, [False] * len(x)) for n, x in zip(('CrT', 'RpT', 'RrT', 'HsT', 'TrT'), v)]; chama('CarregaJogo'); yield .3; tem = [list(g(n)) for n in ('CrT', 'RpT', 'RrT', 'HsT', 'TrT')]; confere17('voltou do jogo salvo', all(all(y or not x for x, y in zip(a_, b_)) for a_, b_ in zip(v, tem)) and any(tem[3]) and any(tem[2]), True)
    c = [c for c in todos(CAR) if str(g('Modelo', c)) == 'sedan83'][:1]; [chama('EntraCarro', c[0]) for _ in range(len(c))]; yield 1; confere17('carro no album', g('CrT')[2], True)


def cartao29():
    """o cartao de credito aparece com a figura dele no receptador, na mochila e no bolso da vitima; documentos continuam iguais"""
    yield from comeca(False, None, False); C = 'Cartão de crédito'; poe_var('ItNome', [C, 'Documentos valiosos', 'Celular', C]); r0 = list(g('Rd')); q0 = list(g('Qtd')); poe_var('ItValor', [1208, 500, 400, 300]); chama('Conta'); H = PC.get_hud(); chama('FingeMouse', 5., 5., o=H)
    poe_var('Loja', 3); chama('MudaTela', 5); yield .6; diz(g('Titulo'), list(g('ItNome')), 'ok' if g('Titulo') == 'RECEPTADOR' else 'FALHOU'); yield from foto('c29_recept'); chama('MudaTela', 1); yield .3
    yield from aperta('TAB'); yield .7; diz('mochila: tela', g('Tela'), 'nada caiu', 'ok' if list(g('Rd')) == r0 and list(g('Qtd')) == q0 else 'FALHOU'); yield from foto('c29_mochila'); yield from aperta('TAB'); yield .3


def menu28():
    """pagina inicial da versao 28: fotos de todas as telas e idiomas, movimento da cena e clique em cada botao"""
    H = PC.get_hud(); chama('UsaSlot', 'Teste'); X, Y = g('X', H), g('Y', H); u = Y / 941.; diz('tela', X, Y)
    def mouse(i): chama('FingeMouse', u * 300, u * (386 + 81.3 * i + 30), o=H)
    def clica(i): mouse(i); yield .2; diz('  mouse no botao', i, 'escolhido', g('Sel', H), 'ok' if g('Sel', H) == i else 'FALHOU'); yield from aperta('Tiro', .05); yield .4
    poe_var('TemSave', True); chama('MudaTela', 0); chama('FingeMouse', 5., 5., o=H); yield 1; yield from foto('i28_a'); yield 3; yield from foto('i28_b')
    M = mundo()
    for n, h, c in (('noite', 23., 0), ('noite_chuva', 23., 1), ('dia', 12., 0), ('dia_chuva', 12., 1), ('tarde', 17.6, 0)): chama('PoeHora', h, o=M); M.set_editor_property('Chuva', float(c), unreal.PropertyAccessChangeNotifyMode.NEVER); yield .3; M.set_editor_property('Chuva', float(c), unreal.PropertyAccessChangeNotifyMode.NEVER); diz(n, 'hora %.1f noite %.2f chuva %.2f' % (g('Hora', M), g('Noite', M), g('Chuva', M))); yield from foto('i28_%s' % n)
    chama('PoeHora', 23., o=M)
    for i in range(len(g('Linhas'))): mouse(i); yield .3; diz('botao', i, list(g('Linhas'))[i], 'ok' if g('Sel', H) == i else 'FALHOU'); yield from foto('i28_bot%d' % i)
    yield from clica(2); diz('Configuracoes: tela', g('Tela'), 'ok' if g('Tela') == 2 else 'FALHOU'); yield from foto('i28_ajustes'); v0 = g('Volume'); yield from clica(0); diz('volume', v0, '->', g('Volume'), 'ok' if g('Volume') != v0 else 'FALHOU'); poe_var('Volume', v0)
    for k in (1, 2): poe_var('Idioma', k); chama('MudaTela', 0); chama('FingeMouse', 5., 5., o=H); yield .5; yield from foto('i28_idioma%d' % k); chama('MudaTela', 2); yield .4; yield from foto('i28_aj_idioma%d' % k)
    poe_var('Idioma', 0); chama('MudaTela', 2); yield .3; yield from clica(5); diz('Voltar: tela', g('Tela'), 'ok' if g('Tela') == 0 else 'FALHOU')
    yield from clica(3); diz('Creditos: tela', g('Tela'), 'ok' if g('Tela') == 8 else 'FALHOU'); yield from foto('i28_creditos'); yield from clica(0); diz('Voltar: tela', g('Tela'), 'ok' if g('Tela') == 0 else 'FALHOU')
    poe_var('TemSave', False); chama('MudaTela', 0); chama('FingeMouse', 5., 5., o=H); yield .4; diz('sem jogo salvo:', list(g('Linhas'))); yield from foto('i28_sem_save')
    yield from clica(0); yield 3; diz('Criar partida: tela', g('Tela'), 'ok' if g('Tela') not in (0, 2, 8) else 'FALHOU'); yield from foto('i28_jogando')
    chama('MudaTela', 3); yield .4; diz('pausa', list(g('Linhas'))); mouse(3); yield .2; yield from foto('i28_pausa'); yield from clica(2); diz('ajustes na pausa: tela', g('Tela'), 'ok' if g('Tela') == 2 else 'FALHOU'); yield from foto('i28_pausa_ajustes'); yield from clica(5); diz('Voltar: tela', g('Tela'), 'ok' if g('Tela') == 3 else 'FALHOU'); yield from clica(0); diz('Continuar: tela', g('Tela'), 'ok' if g('Tela') not in (0, 2, 3, 8) else 'FALHOU')

def menu14():
    """menu das lojas no desenho do usuario: clicar escolhe, Comprar compra; municao separada; avisos; as outras lojas usam a mesma tela"""
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); poe_var('Dinheiro', 9000); poe_var('Mochila', 45); chama('Conta'); H = J.get_controller().get_hud()
    def abre(n): chama('MudaTela', 1); yield .2; poe_var('Net', False); poe_var('Loja', n); chama('MudaTela', 5); yield .4
    def clica(x, y): X, Y, u = (g(k, H) for k in ('LjX', 'LjY', 'LjU')); chama('FingeMouse', X + u * x, Y + u * y, o=H); yield .15; yield from aperta('Tiro', .05); yield .25
    yield from abre(2); diz(g('Titulo'), list(g('Linhas'))); chama('FingeMouse', 5, 5, o=H); yield .2; yield from foto('m14_armas')
    yield from clica(300, 240); diz('clicou na 2a linha: escolhida', g('LjSel'), g('LjNome')[g('LjSel')], 'dinheiro', g('Dinheiro'), 'ESPERADO 1 e 9000'); yield from foto('m14_escopeta')
    yield from clica(1080, 715); diz('Comprar: dinheiro', g('Dinheiro'), 'ESPERADO 5800, escopeta', list(g('Tem')), 'linha', g('LjVal')[1], g('LjAcao')[1] == ''); yield from foto('m14_comprada'); yield from clica(1080, 715); diz('de novo: dinheiro', g('Dinheiro'), 'ESPERADO 5800')
    r0 = list(g('Reserva'))
    for m, x in enumerate((200, 640, 1080)): yield from clica(x, 930); diz('caixa das municoes', m, 'escolhida', g('LjSel')); yield from clica(1080, 715); diz('   reserva', r0, '->', list(g('Reserva')), 'dinheiro', g('Dinheiro'), g('Aviso'))
    yield from foto('m14_municao'); yield from clica(300, 320); yield from clica(1080, 715); diz('sem dinheiro para o fuzil:', g('Dinheiro'), list(g('Tem')), g('Aviso')); yield from foto('m14_sem_dinheiro')
    poe_var('Dinheiro', 90000); chama('Conta'); yield 5; poe_var('ApCarros', []); poe_var('DividaM', 750)
    for n in (1, 4, 5, 6, 7, 8, 12, 18, 19, 20, 26, 27): yield from abre(n); chama('FingeMouse', 5, 5, o=H); yield .5; yield from foto('m14_l%d' % n); diz(n, g('Titulo'), list(g('Linhas')))
    d0 = g('Dinheiro'); yield from clica(1080, 715); diz('pagou a multa:', d0, '->', g('Dinheiro'), 'multa', g('DividaM')); yield from abre(4); d0 = g('Dinheiro'); yield from clica(1080, 715); diz('farmacia:', d0, '->', g('Dinheiro'), 'bandagens', g('Qtd')[11])
    poe_var('Idioma', 1); yield from abre(2); yield .3; yield from foto('m14_ingles'); poe_var('Idioma', 0); poe_var('Banco', 5000); poe_var('Loja', 21); chama('PoeAba', 1); chama('MudaTela', 12); yield .5; yield from foto('m14_internet'); yield from aperta('Esc'); yield .3; diz('Esc: tela', g('Tela'))


def portas14():
    """porta proibida de cara limpa: abre, o atendente manda sair; saiu = nada acontece; ficou = ele liga para a policia"""
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); ps = [c for c in todos(COI) if g('Tipo', c) == 2 and g('Balc', c) and g('Banco', g('Balc', c)) != 3]; diz('portas com atendente', len(ps)); d = ps[0]; b = g('Balc', d); ce = g('Centro', d); r = d.get_actor_right_vector(); z = b.get_actor_location().z
    lado = lambda m: unreal.Vector(ce.x + r.x * m, ce.y + r.y * m, z); vai(lado(-110), 100); olha(ce, -5); yield 2.5; estado('na porta'); yield from aperta('E'); yield .8; diz('abriu', g('Aberta', d), 'aviso', g('Aviso'), 'fase', g('PrF')); yield from foto('p14_aviso'); vai(lado(130), 100); olha(lado(400)); yield 3; diz('3 s la dentro: tempo', round(g('PrT'), 1), 'procurado', g('Procurado'), 'ligando', g('Ligando'))
    vai(lado(-420), 100); yield 1.5; diz('saiu: fase', g('PrF'), 'porta aberta', g('Aberta', d), 'ligando', g('Ligando'), 'ESPERADO 0 False False'); vai(lado(-110), 100); olha(ce, -5); yield 1; yield from aperta('E'); yield .8; vai(lado(130), 100); t0 = time.time()
    while not g('Ligando') and time.time() - t0 < 15: yield .3
    diz('ficou la dentro: ligou em %.0fs' % (time.time() - t0), g('Ligando'), g('Aviso'), 'atendente', g('Estado', b)); t0 = time.time()
    while not g('Procurado') and time.time() - t0 < 35: yield .5
    diz('policia em %.0fs' % (time.time() - t0), g('Procurado'))


def no_meio(p):
    a = p.get_actor_location() + unreal.Vector(0, 0, 65); b = J.get_actor_location() + unreal.Vector(0, 0, 45); r = unreal.SystemLibrary.line_trace_single(W, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J, p], unreal.DrawDebugTrace.NONE, True)
    if not r: return None
    q = r.to_tuple(); return [str(x.get_name()) for x in q if isinstance(x, unreal.Object) and x], [m.get_name() for x in q if isinstance(x, unreal.StaticMeshComponent) for m in [x.get_editor_property('static_mesh')] if m]


def portas14b():
    """banco de cara limpa: o seguranca manda voltar; quem insiste fica na mira e ouve a ordem de ajoelhar; depois ele volta ao posto"""
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); ps = [c for c in todos(COI) if g('Tipo', c) == 2 and g('Balc', c) and g('Banco', g('Balc', c)) == 3]; diz('portas de banco com seguranca', len(ps)); d = min(ps, key=lambda c: (g('Centro', c) - local('banco', 9.5, 5.2, 2.2)).length()); b = g('Balc', d); ce = g('Centro', d); r = d.get_actor_right_vector()
    B, z = 'banco', 1.22; diz('a mesma porta do assalto', d == coisa_em(2, local(B, 9, 5.2, 2.2), 2.0), 'centro da porta a', round((ce - local(B, 9.5, 5.2, 2.2)).length() / 100, 1)); ce = local(B, 9.5, 8, z); vai(local(B, 9.5, 4.0, z)); olha(ce); yield 2.5; estado('na porta'); yield from aperta('E'); yield .8; diz('fase', g('PrF'), 'aviso', g('Aviso'), 'aberta', g('Aberta', d)); yield from foto('p14_banco'); vai(local(B, 4, 2, z)); yield 7; diz('voltou: fase', g('PrF'), 'procurado', g('Procurado'), 'seguranca', g('Estado', b), 'ESPERADO 0 0 10')
    vai(local(B, 9.5, 4.0, z)); olha(ce); yield 1; yield from aperta('E'); t0 = time.time()
    while not todos('/Game/Roubo/BP_Policial') and time.time() - t0 < 15: yield .3
    po = todos('/Game/Roubo/BP_Policial'); diz('insistiu: na mira em %.0fs' % (time.time() - t0), len(po), 'procurado', g('Procurado'))
    for k in range(12 if po else 0):
        olha(po[0], 0); yield .8; diz('  ve', g('Ve', po[0]), 'distancia', round(dist(po[0]), 1), 'ordem', round(g('OrdemEm'), 1), 'no caminho', no_meio(po[0]), 'guarda em', [round(v / 100, 1) for v in (po[0].get_actor_location() - ce).to_tuple()], 'eu', [round(v / 100, 1) for v in (J.get_actor_location() - ce).to_tuple()], 'oculto', g('Oculto'), g('Escondido'))
        if g('OrdemEm') > 0: yield .5; olha(po[0], 0); yield .4; yield from foto('p14_mira'); break
    if po: chama('Responde', 1); yield 2.5; diz('respondeu que se rende: rendido', g('Rendido'), 'fase da prisao', g('FasePrisao')); poe_var('Rendido', False); poe_var('FasePrisao', 0)
    vai(b.get_actor_location() + unreal.Vector(12000, 0, 0), 9000); poe_var('Procurado', 0); yield 3; diz('longe e sem procura: seguranca', g('Estado', b), 'escondido', b.get_editor_property('hidden'), 'ESPERADO 10 False')


def musica14():
    """musica do modo roubo: entra com a mascara, some aos poucos sem ela"""
    yield from comeca(False, None, False); som = lambda: (round(g('AdrV'), 2), g('SomAdr').is_playing(), g('SomAdr').get_editor_property('sound').get_name() if g('SomAdr').get_editor_property('sound') else None); diz('antes', som()); chama('BotaMascara', True); yield 2.5; diz('com a mascara', som()); chama('BotaMascara', False)
    for k in range(6): yield 1; diz('sem a mascara, %d s' % (k + 1), som())

def vigia21(seg):
    """acompanha e diz na hora em que virou procurado, com o aviso e as viaturas perto"""
    t0 = time.time(); a, p = g('Aviso'), g('Procurado')
    while time.time() - t0 < seg:
        if (g('Aviso'), g('Procurado')) != (a, p): a, p = g('Aviso'), g('Procurado'); diz('  %.1f s' % (time.time() - t0), 'procurado', p, 'aviso', a, 'ligando', g('Ligando'), 'viaturas', [(round((v.get_actor_location() - J.get_actor_location()).length() / 100), round(g('SuspT', v), 1)) for v in todos('/Game/Roubo/BP_Viatura')][:4])
        yield .1


def alarme14():
    """caixa desligada = cameras apagadas e nenhuma sirene; com a caixa ligada a camera ainda denuncia; a escolha continua depois de carregar"""
    yield from comeca(True, None); [p.set_actor_tick_enabled(False) for p in todos(PED) + list(g('Viaturas'))]; T = 'lanche'; al = coisa_em(1, local(T, -1.9, 11.5, 1.3)); cs = [c for c in todos(COI) if g('Tipo', c) == 17 and g('Alarme', c) == al]; diz('cameras ligadas a caixa', len(cs), 'de', sum(g('Tipo', c) == 17 for c in todos(COI)))
    vai(local(T, -1.9, 12.9)); olha(al, -5); yield .8; estado('caixa'); yield from aperta('E'); yield from espera_acao(); yield .8; diz('caixa', g('Estado', al), 'cameras', [g('Estado', c) for c in cs], g('Aviso')); yield from foto('a14_desligado')
    pf = coisa_em(2, local(T, -2.5, 11.4, 1), 1.5); vai(local(T, -3, 12.8)); olha(local(T, -3, 11)); yield .7; yield from aperta('E'); yield from vigia21(9); diz('porta dos fundos', g('Estado', pf), g('Aberta', pf))
    for c in cs:
        q = c.get_actor_location(); f = c.get_actor_forward_vector(); vai(unreal.Vector(q.x + f.x * 260, q.y + f.y * 260, local(T, 0, 0, .12).z)); olha(c, 5); yield from vigia21(6); diz('6 s na frente da camera: procurado', g('Procurado'), 'camera', g('Estado', c)); yield from foto('a14_camera_%d' % cs.index(c))
    diz('sirene tocando', [str(c.get_editor_property('Som').get_editor_property('sound')) for c in [al] + cs][:1], 'ESPERADO procurado 0:', g('Procurado'))
    T = 'roupa'; al = coisa_em(1, local(T, -1.9, 11.5, 1.3)); c = next(k for k in todos(COI) if g('Tipo', k) == 17 and g('Alarme', k) == al); q = c.get_actor_location(); f = c.get_actor_forward_vector(); vai(unreal.Vector(q.x + f.x * 260, q.y + f.y * 260, local(T, 0, 0, .12).z)); olha(c, 5); t0 = time.time()
    while time.time() - t0 < 14 and g('Estado', c) == 0: yield .3
    diz('controle, caixa LIGADA: camera', g('Estado', c), 'em %.0fs' % (time.time() - t0), 'procurado', g('Procurado'), g('Aviso')); yield from foto('a14_controle')


def quem23():
    """caixa desligada = cameras apagadas e nenhuma sirene; com a caixa ligada a camera ainda denuncia; a escolha continua depois de carregar"""
    yield from comeca(True, None); [p.set_actor_tick_enabled(False) for p in todos(PED)]; vs = list(g('Viaturas')); diz('viaturas', len(vs), 'a m', sorted(round(dist(v)) for v in vs)[:6]); T = 'lanche'; al = coisa_em(1, local(T, -1.9, 11.5, 1.3)); cs = [c for c in todos(COI) if g('Tipo', c) == 17 and g('Alarme', c) == al]; diz('cameras ligadas a caixa', len(cs), 'de', sum(g('Tipo', c) == 17 for c in todos(COI)))
    vai(local(T, -1.9, 12.9)); olha(al, -5); yield .8; estado('caixa'); yield from aperta('E'); yield from espera_acao(); yield .8; diz('caixa', g('Estado', al), 'cameras', [g('Estado', c) for c in cs], g('Aviso')); yield from foto('a14_desligado')
    pf = coisa_em(2, local(T, -2.5, 11.4, 1), 1.5); vai(local(T, -3, 12.8)); olha(local(T, -3, 11)); yield .7; yield from aperta('E'); yield from quem_(9, vs); diz('porta dos fundos', g('Estado', pf), g('Aberta', pf))
    diz('agora sem viaturas'); [v.set_actor_tick_enabled(False) for v in vs]; chama('SaiProcurado') if False else None; poe_var('Procurado', 0); poe_var('Forca', 0); [x.destroy_actor() for x in todos('/Game/Roubo/BP_Policial')]; poe_var('Crime', g('Agora') + 3); yield from quem_(9, vs); diz('com viaturas paradas: procurado', g('Procurado'))


def quem_(seg, vs):
    t0 = time.time(); fim = False
    while time.time() - t0 < seg:
        if g('Procurado') and not fim: fim = True; diz('PROCURADO aos %.1f s' % (time.time() - t0), 'crime ate', round(g('Crime') - g('Agora'), 1), 'viaturas (m, susp)', sorted((round(dist(v)), round(g('SuspT', v), 2)) for v in vs)[:5], 'gente andando perto', [(round(dist(p)), g('Estado', p), g('Olho', p), g('Pm', p)) for p in sorted(todos(PED), key=dist)[:5] if p.is_actor_tick_enabled()], 'cameras e caixas perto', [(c.get_actor_label(), g('Tipo', c), g('Estado', c)) for c in todos(COI) if g('Tipo', c) in (1, 17) and dist(c) < 25], g('Aviso'))
        yield .1

def lojas14():
    """uma foto de cada tipo de loja por dentro, da porta e de tras do balcao; e mede se da para andar"""
    yield from comeca(False, None, False); vistos = set()
    for i, l in enumerate(L['locais']):
        if l['tipo'] != 'loja' or l['tema'] in vistos: continue
        vistos.add(l['tema']); T = l['tema']; vai(local(T, 0, -4.7)); olha(local(T, .6, 3), -7); yield 1.6; yield from foto('i_%s_a' % T); vai(local(T, -5.2, 2.0)); olha(local(T, 3.5, -3.4), -9); yield .8; yield from foto('i_%s_b' % T)
        vai(local(T, 0, -4.6)); a = J.get_actor_location(); q = 3.2 if T in ('pizza', 'lanche', 'burger', 'restaurante', 'mar', 'imob') else 4.4; yield from caminha([(0, -.4 if q < 4 else 1.3), (-q, -.4 if q < 4 else 1.3), (-q, -3.9), (q, -3.9), (q, 1.2)], T); p = J.get_actor_location(); diz(T, 'andou, faltou %.1f m' % ((p - local(T, q, 1.2, 1)).length() / 100))


def abre_cofre(c):
    f = c.get_actor_forward_vector(); vai(c.get_actor_location() + unreal.Vector(f.y, -f.x, 0) * 100, 100); olha(c, -20); yield .7; estado('cofre'); yield from foto('l_cofre'); yield from aperta('E'); yield from espera_acao(); estado('cofre feito')
    if g('Tela') == 4: yield from aperta('E'); yield .3


def banco():
    """so entra pela frente; saguao, porta dos funcionarios, antessala, porta gigante que gira e a sala do dinheiro"""
    B = 'banco'; z = 1.22; ks = [k for k in todos(COI) if (k.get_actor_location() - local(B, 5, 8, 2)).length() < 1700]; diz('banco: portas trancadas', [k.get_actor_label() for k in ks if g('Tipo', k) == 2 and g('Trancada', k)], 'cameras', sum(g('Tipo', k) == 17 for k in ks))
    yield from comeca(True, 4); vai(local(B, 0, -7, z)); olha(local(B, 0, 5)); yield 1.2; yield from foto('b_entrada'); [chama('Quebra', o=k) for k in ks if g('Tipo', k) == 17]; yield .5; diz('cameras quebradas', sum(g('Estado', k) > 0 for k in ks if g('Tipo', k) == 17))
    yield from aperta('F'); yield 2.5; diz('estados no banco', sorted(g('Estado', p) for p in todos(PED) if dist(p) < 14)); yield from foto('b_no_chao')
    vai(local(B, 9.5, 3.6, z)); olha(local(B, 9.5, 6)); yield .8; estado('porta dos funcionarios'); yield from aperta('E'); yield 1.6; yield from caminha([(9.5, 6.4), (9.5, 9.0)], B, z); olha(local(B, 9.5, 12)); yield .6; estado('porta da antessala'); yield from aperta('E'); yield 1.6; yield from caminha([(9.5, 11.8), (8.2, 12.6)], B, z)
    vai(local(B, 7.4, 14.2, z)); olha(local(B, 7.4, 16)); yield .8; estado('alarme do banco'); yield from aperta('E'); yield from espera_acao(); vai(local(B, 9.4, 13.4, z)); olha(local(B, 4, 13.4), -4); yield .7; yield from foto('b_cofre_fechado')
    c = coisa_em(6, local(B, 5, 13.4, 2), 6); vai(local(B, 6.9, 13.4, z)); olha(local(B, 4, 13.4)); yield .7; estado('cofre'); yield from aperta('E'); yield 4.5; vai(local(B, 9.0, 13.6, z)); olha(local(B, 4.5, 12.4), -4); yield 1; yield from foto('b_broca'); diz('furando', g('Furando')); r0 = [q.get_world_rotation().yaw for q in c.get_components_by_class(unreal.StaticMeshComponent)]
    con = lambda x: unreal.SystemLibrary.execute_console_command(W, x); con('slomo 6'); t0 = time.time()
    while g('Furando') and time.time() - t0 < 25: yield .05
    con('slomo 1'); diz('broca acabou em %.1f s' % (time.time() - t0), 'brocas', chama('Tenho', 3)); yield 1.4; yield from foto('b_porta_girando'); yield 4.5; diz('giro da porta', [round(q.get_world_rotation().yaw - a) for q, a in zip(c.get_components_by_class(unreal.StaticMeshComponent), r0)]); yield from foto('b_cofre_aberto')
    vai(local(B, 6.6, 13.4, z)); yield from caminha([(3.2, 13.4), (2.6, 11.9)], B, z); olha(local(B, -3, 13.2), -14); yield .8; yield from foto('b_sala_do_cofre'); vai(local(B, 2.6, 14.0, z)); olha(local(B, -3, 11.5), -14); yield .7; yield from foto('b_sala_do_cofre2'); vai(local(B, .9, 11.7, z)); olha(local(B, .4, 12.6), -25); yield .6; estado('dinheiro')
    for _ in range(5): yield from aperta('E'); yield .5
    estado('pegou'); vai(local(B, 11.6, 12.3, z)); olha(local(B, 14.5, 12.9), -10); yield .8; yield from foto('b_gerencia'); yield from museu()


def museu():
    T = 'museu'
    if not [q for q in L['locais'] if q['tema'] == T]: return
    vai(local(T, 9.5, 18.6, -.9)); olha(local(T, 9.5, 15.4, 2)); yield 1; estado('porta do museu'); yield from foto('b_museu_fundos'); vai(local(T, 9.5, 11.3, 1.22)); olha(local(T, 9.5, 15.4, 2)); yield .8; yield from foto('b_museu_corredor'); vai(local(T, 7.8, 12.4, 1.22)); olha(local(T, 5.5, 10.8), -14); yield .8; yield from foto('b_museu_sala')


def nado():
    yield from comeca(False); vai(V(866, 226, 0), 450); yield 1.5; estado('no lago'); diz('nadando', g('Nadando'), 'folego %.0f' % g('Folego')); olha(V(900, 226, 0)); yield from anda(3); yield from foto('nadando'); diz('folego %.0f' % g('Folego'), 'z', J.get_actor_location().z, 'agua', g('NivelAgua'))
    unreal.SystemLibrary.execute_console_command(W, 'slomo 6'); yield from anda(7, False); unreal.SystemLibrary.execute_console_command(W, 'slomo 1'); diz('folego %.0f vida %.0f' % (g('Folego'), g('Vida')))
    vai(V(1180, 700, 0), 300); yield 1.5; diz('rio: nadando', g('Nadando'), J.get_actor_location().z, 'agua', g('NivelAgua')); yield from foto('rio')
    vai(V(1180, 700, 0), -2500); yield 1.5; diz('limbo: voltou para z', J.get_actor_location().z)


def furtivo():
    yield from comeca(True); vai(chao(600, 120), 100); yield .5; yield from aperta('C'); yield .6; diz('agachado', g('Agachado'), 'cabeca %.0f' % (osso('Bip01-Head').z - J.get_actor_location().z), 'pes %.0f %.0f' % (osso('Bip01-L-Foot').z - J.get_actor_location().z, osso('Bip01-R-Foot').z - J.get_actor_location().z)); yield from foto('agachado')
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
        yield from pega_arma(1); yield .4; c0 = v[0].get_actor_location(); livre_ = lambda k, m: unreal.SystemLibrary.line_trace_single(W, c0 + unreal.Vector(0, 0, 60), c0 + unreal.Vector(math.cos(k) * (m + .8) * 100, math.sin(k) * (m + .8) * 100, 60), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [v[0]], unreal.DrawDebugTrace.NONE, True) is None; ops = [(k * math.pi / 8, m) for m in (3.0, 2.2, 1.6) for k in range(16) if livre_(k * math.pi / 8, m)]; diz('lados livres', len(ops)); perto(v[0], ops[0][1] if ops else 1.5, ops[0][0] if ops else None); baixa('DIR'); yield .6; yield from mirar(v[0]); yield .3; diz('apontou: estado', g('Estado', v[0]), 'ligando', g('Ligando'), 'procurado', g('Procurado')); yield from foto('soltou_o_celular'); solta('DIR')


def carro():
    yield from comeca(True); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [c for c in g('Viaturas') if g('Policia', c)]]; ps = [a for a in todos('/Script/Engine.Actor'.replace('/Script/Engine.Actor', COI))][:0]
    at = [a for a in G.get_all_actors_with_tag(W, 'Parado')]; H2 = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in at]; diz('tipos parados', len(at), sum(h.get_instance_count() for _, h in H2))
    pol = [c for c in todos(CAR) if g('Policia', c)]; op = []
    for a, h in H2:
        for i in range(0, h.get_instance_count(), 3):
            r = h.get_instance_transform(i, True); r = r[-1] if isinstance(r, tuple) else r; op.append((abs((r.translation - J.get_actor_location()).length() - 9000), i, a, r))
    _, i, a, r = min(op, key=lambda q: q[0]); y = r.rotation.rotator().yaw if hasattr(r.rotation, 'rotator') else unreal.MathLibrary.quat_rotator(r.rotation).yaw; diz('carro', a.get_actor_label(), i)
    for lado in (-1, 1):
        k = math.radians(y + 90 * lado); vai(r.translation + unreal.Vector(math.cos(k) * 175, math.sin(k) * 175, 20), 100); yield .3; PC.set_control_rotation(unreal.Rotator(0, -10, y + 90 * lado + 180)); J.set_actor_rotation(unreal.Rotator(0, 0, y + 90 * lado + 180), True); yield .7; estado('lado %d' % lado)
        if g('TemAlvo') == 4: break
    ms = list(g('Moldes')); diz('moldes', [(m.get_actor_label(), g('Modelo', m), g('Origem', m), g('Modo', m), round(dist(m) / 100)) for m in ms], 'tags', [str(q) for q in a.tags]); yield from aperta('E'); yield 1.5; yield from foto('destravando'); yield 3.4; estado('destravado'); yield from foto('destravado'); yield 1.5; diz('alvo', g('TemAlvo'), g('Dica')); yield from aperta('E'); yield .5; diz('cena', g('CenaC')); yield 3.2; estado('fios'); diz('dentro', g('Dirigindo')); yield from foto('fios')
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
    ms = list(g('Moldes')); diz('moldes', [(m.get_actor_label(), g('Modelo', m), g('Origem', m), g('Modo', m), round(dist(m) / 100)) for m in ms], 'tags', [str(q) for q in a.tags]); yield from aperta('E'); yield 1.5; yield from foto('destravando'); yield 3.4; estado('destravado'); yield from foto('destravado'); yield 1.5; diz('alvo', g('TemAlvo'), g('Dica')); yield from aperta('E'); yield .5; diz('cena', g('CenaC')); yield 3.2; estado('fios'); diz('dentro', g('Dirigindo')); yield from foto('fios')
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
    yield from comeca(True); vai(V(565, 453.6, 0), 700); olha(V(605, 453.6, 700)); yield 1.5; yield from foto('condominio_entrada'); vai(V(579, 453.6, 0), 650); olha(V(645, 453.6, 650)); yield 1; yield from foto('condominio_rua')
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
    yield from comeca(True); chama('Ganha', 17); yield .5; k = [z for z in todos(CAR) if g('Origem', z) == 2 and g('Numero', z) == 1][0]; vai(V(650, 128, 700)); p = chao(650, 136); k.set_actor_location(p, False, True); yield .4; chama('EntraCarro', k); yield .4; chama('SaiCarro'); yield .4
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
    yield from comeca(False); vai(chao(650, 136)); ps = [p for p in todos(PED) if not g('Interno', p) and not g('Fixo', p)]; cs = [c for c in todos(CAR) if g('Modo', c) == 0]; yield 1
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
    for nome, faz in (('normal', lambda: None), ('sujo', lambda: poe_var('SujoAte', 99999.0))):
        faz(); yield .3
        p = min((q for q in todos(PED) if g('Estado', q) == 0 and not g('Interno', q) and not g('Pm', q)), key=dist); f = p.get_actor_forward_vector(); diz(nome, 'frases da pessoa', [len(g(k, p)) for k in ('SonsEsb', 'SonsSusp', 'SonsMasc', 'SonsBravo')]); vai(p.get_actor_location() + f * 260 + V0(0, 0, 100), 100); olha(p); yield .2; t0 = time.time(); w0 = g('ProxEsb', p)
        while g('ProxEsb', p) == w0 and time.time() - t0 < 6:
            olha(p); d_ = p.get_actor_location() - J.get_actor_location(); d_.z = 0; J.add_movement_input(d_.normal(), 1.0); yield 0
            if int((time.time() - t0) * 2) != int((time.time() - t0 - .06) * 2): diz('  tmpe %.0f' % g('TmpE', p), 'vel %.0f' % J.get_velocity().length(), 'quer %.1f' % J.get_last_movement_input_vector().length(), 'd', [round(v) for v in (J.get_actor_location() - p.get_actor_location()).to_tuple()], 'estado', g('Estado', p), 'agora %.1f prox %.1f' % (g('Agora'), g('ProxEsb', p)), 'tick %.2f' % p.get_actor_tick_interval())
        diz(nome, 'reclamou' if g('ProxEsb', p) != w0 else 'NADA', 'em %.1f s' % (time.time() - t0), 'som', som_(p), 'sujo', g('Sujo'), 'vermelha', g('Vermelha'), 'estado', g('Estado', p)); yield .6; yield from foto('esbarrao_' + nome); yield 3
    poe_var('SujoAte', 0.0); p = min((q for q in todos(PED) if g('Estado', q) == 0 and not g('Interno', q) and not g('Pm', q)), key=dist); vai(p.get_actor_location() + p.get_actor_forward_vector() * 400 + V0(0, 0, 100), 100); t0 = time.time(); m = 9999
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
    yield from comeca(False); m = mundo(); vai(chao(740, 540), 100); olha(V(793.8, 499, 0)); yield 1; yield from foto('praca_dia'); chama('PoeChuva', 1.0, o=m); yield 3; yield from foto('praca_chuva'); est = lambda: [sum(g('Estado', p) == k for p in todos(PED) if not g('Fixo', p) and not g('Interno', p)) for k in range(13)]; diz('chuva', est()); yield 6; diz('chuva', est())
    chama('PoeChuva', 0.0, o=m); chama('PoeHora', 22.0, o=m); yield 7; diz('noite', est(), 'noite %.1f' % g('Noite', m)); yield from foto('praca_noite'); T = 'roupa'; vai(local(T, 0, -10)); olha(local(T, 0, 0)); yield 5.5; yield from foto('loja_fechada'); T = 'burger'; vai(local(T, 0, -10)); olha(local(T, 0, 0)); yield 5.5; yield from foto('loja_24h'); T = 'joia'; vai(local(T, 0, -10)); olha(local(T, 0, 0)); yield 1


def passeio():
    """fotos da cidade para conferir o visual, e quadros por segundo"""
    yield from comeca(False)
    for n, x, y, a, b in (('arvores_1', 700, 500, 20, -3), ('arvores_2', 600, 330, 60, 0), ('praia', 596, 850, 60, 0), ('rua_1', 420, 150, 0, -4), ('parque', 1530, 333, 0, -4), ('lago', 800, 246, 0, -4), ('rua_2', 1650, 560, 30, -2)):
        vai(chao(x, y), 100); PC.set_control_rotation(unreal.Rotator(0, b, a)); yield 2.5; t1 = time.time(); q0 = unreal.SystemLibrary.get_frame_count(); yield 1.5; diz(n, 'fps %.0f' % ((unreal.SystemLibrary.get_frame_count() - q0) / (time.time() - t1))); yield from foto('passeio_' + n)


def policia(xinga=False):
    yield from comeca(True, 2); vai(V(650, 136, 0), 0)
    r = unreal.SystemLibrary.line_trace_single(W, V(650, 136, 9000), V(650, 136, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); vai(V(650, 136, r.to_tuple()[4].z)); yield 1
    chama('ChamaPolicia', J.get_actor_location()); t0 = time.time(); estado('chamada'); carro = None; tirou = False
    while time.time() - t0 < 30:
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
    vai(V(650, 136, 0), 0); r = unreal.SystemLibrary.line_trace_single(W, V(650, 136, 9000), V(650, 136, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); vai(V(650, 136, r.to_tuple()[4].z)); chama('ChamaPolicia', J.get_actor_location())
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
    yield from comeca(True); vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1.5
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
    yield from comeca(False); vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1.5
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


def firme():
    """mirando e andando para os quatro lados: a arma aponta para onde a camera olha? os pes pisam no lugar?"""
    yield from comeca(True); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; vai(chao(650, 136)); chama('Muda', 12, -99); con = lambda x: unreal.SystemLibrary.execute_console_command(W, x); ML = unreal.MathLibrary
    PC.set_control_rotation(unreal.Rotator(0, -6, 0)); yield 1.5
    k = [a for a in G.get_all_actors_with_tag(W, 'CameraMenu')][0]; k.root_component.set_mobility(unreal.ComponentMobility.MOVABLE); arma = next(q for q in J.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'MalhaArma')
    for n in (1, 4, 0):
        yield from pega_arma(n); yield .6
        for mira in ((True, False) if n else (False,)):
            if mira: baixa('DIR'); yield .8
            for ang, nome in ((0, 'frente'), (90, 'direita'), (180, 'costas'), (-90, 'esquerda')):
                if not mira and ang: continue
                yaw0 = PC.get_control_rotation().yaw; a0 = math.radians(yaw0 + ang); d0 = unreal.Vector(math.cos(a0), math.sin(a0), 0); q0 = J.get_actor_location(); br = []; pe = []; ub = None; t0 = time.time(); fez = 0
                while time.time() - t0 < 2.4:
                    poe_var('Procurado', 0); poe_var('Crime', -1.0); poe_var('Vida', 100.0); J.add_movement_input(d0, 1.0); t = time.time() - t0; c0 = math.radians(PC.get_control_rotation().yaw)
                    if t > .8:
                        a, b = osso('Bip01-R-UpperArm'), osso('Bip01-R-Hand'); v = b - a; br.append((math.degrees(math.atan2(v.y, v.x) - c0) + 180) % 360 - 180)
                        tm = G.get_time_seconds(W); fs = [osso('Bip01-%s-Foot' % l) for l in 'LR']
                        if ub and tm > ub[0]: pe.append(tuple(round(((x - y).x * d0.x + (x - y).y * d0.y) / (tm - ub[0])) for x, y in zip(fs, ub[1])))
                        ub = (tm, fs)
                    if t > 1.2 and not fez: fez = 1; e = J.get_actor_location(); o = J.get_actor_forward_vector(); s = J.get_actor_right_vector(); k.set_actor_location(e + o * 210 + s * 150 + unreal.Vector(0, 0, 60), False, True); k.set_actor_rotation(ML.find_look_at_rotation(k.get_actor_location(), e + unreal.Vector(0, 0, 25)), True); PC.set_view_target_with_blend(k, 0.0)
                    elif fez == 1 and t > 1.32: fez = 2; e = J.get_actor_location(); k.set_actor_location(e + o * 210 + s * 150 + unreal.Vector(0, 0, 60), False, True); con('shot showui'); diz('FOTO f_%d_%s_%s' % (n, 'mira' if mira else 'anda', nome))
                    elif fez == 2 and t > 1.7: fez = 3; PC.set_view_target_with_blend(J, 0.0)
                    yield 0
                m = sorted(min(abs(a), abs(b)) for a, b in pe); diz('arma %d %-5s %-9s braco %.0f a %.0f graus  pe firme %d cm/s de %.0f  serie %s' % (n, 'mira' if mira else 'anda', nome, min(br), max(br), m[len(m) // 2], J.get_velocity().length(), pe[4:40:5])); yield .5; vai(chao(650, 136)); yield .4
            if mira: solta('DIR'); yield .5

def punho():
    """rende so com a mira na pessoa; algemado com as maos para tras; policial aponta para o jogador"""
    PE = list(g('Pessoas')); yield from comeca(True, 1); vai(chao(650, 136)); yield 1; con = lambda x: unreal.SystemLibrary.execute_console_command(W, x)
    feito = set()
    for p in sorted(PE, key=dist):
        m = g('Mulher', p)
        if m in feito or g('Estado', p) not in (0, 1) or g('Pm', p): continue
        feito.add(m); q = p.get_actor_location(); poe_var('Procurado', 0); f = p.get_actor_right_vector(); J.set_actor_location(q + f * 420 + unreal.Vector(0, 0, 100), False, True); yield .4; CM = G.get_player_camera_manager(W, 0)
        def mira(lado):
            for _ in range(3): alvo = p.get_actor_location() + unreal.Vector(0, 0, 125); d = alvo - CM.get_camera_location(); lat = unreal.MathLibrary.get_right_vector(CM.get_camera_rotation()); PC.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(CM.get_camera_location(), alvo + lat * lado)); yield .08
        yield from mira(260); yield from mira(260); baixa('DIR'); t0 = time.time()
        while time.time() - t0 < 1.2: yield from mira(260)
        t0 = time.time()
        while time.time() - t0 < 1.0: yield from mira(80)
        a = g('Estado', p); yield from mira(0); yield .1; yield from mira(0); yield .4; yield from mira(0); b = g('Estado', p); diz('mulher' if m else 'homem', 'mira 90 cm ao lado: estado', a, ' mira na pessoa: estado', b); yield from foto('rende_%s' % ('f' if m else 'm'))
        solta('DIR'); chama('Algema', o=p); yield 1.6; e = p.get_actor_location(); o = p.get_actor_forward_vector(); s = p.get_actor_right_vector(); c = p.get_component_by_class(unreal.SkeletalMeshComponent); h = c.get_socket_location('Bip01-R-Hand'); dd = c.get_socket_location('Bip01-Head') - c.get_socket_location('Bip01-Pelvis'); diz('estado', g('Estado', p), 'maos', [round(v) for v in (c.get_socket_location('Bip01-L-Hand') - h).to_tuple()])
        for i, k in enumerate((o * -120 + s * 60, o * 120 + s * 90, s * -130)): v = foto_de(h + k + unreal.Vector(0, 0, 45), h); yield .3; yield from foto('algema_%s_%d' % ('f' if m else 'm', i)); v()
        if len(feito) == 2: break
    vai(chao(650, 136)); yield 1; poe_var('Procurado', 0); poe_var('Forca', 0); chama('ChamaPolicia', J.get_actor_location()); t0 = time.time()
    while time.time() - t0 < 60 and g('OrdemEm') == 0: poe_var('Vida', 100.0); yield .3
    for rodada in range(2):
        yield 1.2; ps = sorted(todos(POL), key=dist)
        for q in ps[:3]:
            a = next(x for x in q.get_components_by_class(unreal.StaticMeshComponent) if x.get_name() == 'Pistola'); mt = unreal.MathLibrary; cano = mt.get_forward_vector(mt.compose_rotators(unreal.Rotator(0, 0, 90), a.get_world_rotation())); al = J.get_actor_location() + unreal.Vector(0, 0, 25) - a.get_world_location(); al.normalize(); diz('policial a %.0f m ve %s estado %d: cano a %.0f graus do jogador, corpo a %.0f' % (dist(q), g('Ve', q), g('Estado', q), math.degrees(math.acos(max(-1, min(1, cano.dot(al))))), math.degrees(math.acos(max(-1, min(1, q.get_actor_forward_vector().dot(al)))))))
        if ps: q = ps[0]; e = q.get_actor_location() + unreal.Vector(0, 0, 45); o = q.get_actor_forward_vector(); s = q.get_actor_right_vector(); h = q.get_component_by_class(unreal.SkeletalMeshComponent).get_socket_location('Bip01-R-Hand')
        for i, (de, pa) in enumerate(((e - o * 190 + s * 90, e + o * 300), (h + s * 75 + o * 20, h), (h - s * 70 + o * 25 + unreal.Vector(0, 0, 25), h))): v = foto_de(de, pa); yield .25; yield from foto('pol_%d_%d' % (rodada, i)); v()
        poe_var('Forca', 2); poe_var('Vida', 100.0)

medida_mao = {}


def mao():
    """fotos de perto de cada arma na mao do jogador, dos dois lados, mirando"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -4, 0)); yield 1; nomes = {1: 'pistola', 2: 'escopeta', 4: 'fuzil'}
    for n in nomes:
        yield from pega_arma(n); yield .5; baixa('DIR'); yield 1.2; poe_var('Procurado', 0); poe_var('Crime', -1.0); h = osso('Bip01-R-Hand'); o = J.get_actor_forward_vector(); s = J.get_actor_right_vector(); z = unreal.Vector(0, 0, 1); c0 = J.get_component_by_class(unreal.SkeletalMeshComponent); td, te_ = (c0.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_WORLD) for b in ('Bip01-R-Hand', 'Bip01-L-Hand')); re_ = unreal.MathLibrary.make_relative_transform(te_, td); q_ = re_.rotation if isinstance(re_.rotation, unreal.Quat) else re_.rotation.quaternion(); medida_mao[{1: 'pistola', 2: 'escopeta', 3: 'submetralhadora', 4: 'fuzil'}[n]] = (re_.translation.to_tuple(), (q_.x, q_.y, q_.z, q_.w)); json.dump(medida_mao, open('E:/jogo da Unreal engine de roubar/Ferramentas/testes/medida_mao.json', 'w')); lon = 62 if n == 1 else 95; c = h + o * (0 if n == 1 else 14)
        for i, k in enumerate((s * lon + z * 8, s * -lon + z * 12 + o * 20)): v = foto_de(c + k, c); yield .3; yield from foto('mao_%d_%d' % (n, i)); v()
        yield .4; yield from foto('mao_%d_2' % n); solta('DIR'); yield .5; yield from foto('mao_%d_3' % n)

def pes():
    """na camera normal do jogo: a pose anda junto com o corpo?"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -4, 0)); yield 1; m = J.get_component_by_class(unreal.SkeletalMeshComponent); diz(m.get_editor_property('visibility_based_anim_tick_option'), m.get_editor_property('enable_update_rate_optimizations'))
    for arma, mira, ang in ((1, 0, 0), (1, 1, 0), (1, 1, 90), (4, 1, 90), (4, 0, 90), (0, 0, 0)):
        yield from pega_arma(arma); yield .5
        if mira: baixa('DIR'); yield .8
        a0 = math.radians(PC.get_control_rotation().yaw + ang); d0 = unreal.Vector(math.cos(a0), math.sin(a0), 0); t0 = time.time(); z = []; fez = 0
        while time.time() - t0 < 2.2:
            poe_var('Procurado', 0); poe_var('Crime', -1.0); J.add_movement_input(d0, 1.0); e = J.get_actor_location(); z.append([round((osso('Bip01-%s-Foot' % l) - e).dot(d0)) for l in 'LR'])
            if not fez and time.time() - t0 > 1.4: fez = 1; unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO pes_%d_%d_%d' % (arma, mira, ang))
            yield 0
        q = z[len(z) // 2:]; diz('arma %d mira %d ang %d vel %.0f renderizado %s: pe esq vai de %d a %d, dir de %d a %d' % (arma, mira, ang, J.get_velocity().length(), m.was_recently_rendered(.2), min(a for a, _ in q), max(a for a, _ in q), min(b for _, b in q), max(b for _, b in q)), q[:30:3])
        if mira: solta('DIR')
        vai(chao(650, 136)); yield .6

def fone():
    """de perto: o celular na mao de quem liga, digitando e falando"""
    yield from comeca(False); vai(chao(650, 136)); yield 1
    for m in (True, False):
        p = min((q for q in todos(PED) if g('Estado', q) in (0, 1) and not g('Interno', q) and not g('Fixo', q) and not g('Pm', q) and g('Mulher', q) == m), key=dist); vai(p.get_actor_location() - p.get_actor_forward_vector() * 500, 100); chama('Ouve', o=p); t0 = time.time(); fe = set()
        while time.time() - t0 < 12 and len(fe) < 2:
            et = g('LigEt', p)
            if g('Estado', p) == 4 and ((et == 0 and time.time() - t0 > 1.6) or et == 2) and et not in fe:
                fe.add(et); h = osso('Bip01-Head', p); r = p.get_actor_right_vector(); d = p.get_actor_forward_vector()
                for k, v in (('frente', d * 95 + r * 40), ('lado', r * 100 + d * 15)):
                    volta_ = foto_de(h + v + unreal.Vector(0, 0, 5), h - unreal.Vector(0, 0, 12)); yield .12; yield from foto('fone_%s_%d_%s' % ('f' if m else 'm', et, k)); volta_()
            yield .05
        diz('mulher' if m else 'homem', fe, g('Fone', p).is_visible()); chama('Despistou'); yield 1


def cabecas():
    """motorista dentro de cada modelo de carro: um do transito e o jogador nos que se pode roubar"""
    yield from comeca(True); vi = {}
    for c in todos(CAR): vi.setdefault((g('Modelo', c), 'j' if g('Origem', c) else 't'), c)
    q = chao(710, 132)
    for (mo, o), c in sorted(vi.items()):
        if g('Origem', c): c.set_actor_transform(unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), False, True); chama('Estaciona', c.get_actor_transform(), o=c); chama('EntraCarro', c); yield .8
        M = g('Motorista', c); h = M.get_socket_location('Bip01-Head'); T = c.get_actor_transform(); l = unreal.MathLibrary.inverse_transform_location(T, h); e_ = g('Ext', c); diz(mo, o, 'cabeca', [round(v) for v in l.to_tuple()], 'ext', [round(v) for v in e_.to_tuple()], 'malha', M.get_skeletal_mesh_asset().get_name(), 'rel', [round(v) for v in M.get_editor_property('relative_location').to_tuple()], 'vel', round(g('Vel', c)))
        d, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); b = c.get_actor_location() + unreal.Vector(0, 0, 100); v_ = foto_de(b - r * 330 + d * 250 + unreal.Vector(0, 0, 110), b); yield .08; yield from foto('cab_%s_%s' % (mo, o)); v_()
        if g('Dirigindo'): chama('SaiCarro'); chama('Guarda', o=c); yield .3

def volante():
    """maos no volante: reto, tudo para a esquerda e tudo para a direita, visto pelo para-brisa e pela janela"""
    yield from comeca(True); q = chao(710, 132); c = next(c for c in g('Moldes') if g('Modelo', c) == 'sedan2010'); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); chama('EntraCarro', c); yield 1
    for n, k in (('reto', None), ('esq', 'A'), ('dir', 'D')):
        if k: baixa(k)
        yield .8; M = g('Motorista', c); T = c.get_actor_transform(); diz(n, 'volante %.2f' % g('Volante', c), 'cabeca/maos', [[round(v) for v in unreal.MathLibrary.inverse_transform_location(T, M.get_socket_location(b)).to_tuple()] for b in ('Bip01-Head', 'Bip01-L-Hand', 'Bip01-R-Hand')]); h = M.get_socket_location('Bip01-Head'); d, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); g('Vidros', c).set_visibility(False)
        for z, v in (('frente', d * 170 + r * 20 + unreal.Vector(0, 0, 15)), ('lado', r * -110 + d * 60 + unreal.Vector(0, 0, 5))): v_ = foto_de(h + v, h + d * 20 - unreal.Vector(0, 0, 25)); yield .12; yield from foto('vol_%s_%s' % (n, z)); v_()
        g('Vidros', c).set_visibility(True)
        if k: solta(k); yield .5

def dirige():
    """o carro obedece? velocidade a cada meio segundo, em ruas diferentes, e o que bateu"""
    yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'mazda3'); ro = [c_ for c_ in todos(CAR) if g('Modo', c_) == 0 and not g('Policia', c_) and not g('Origem', c_)]
    for q in ro[:3]:
        tr = q.get_actor_transform(); q.set_actor_location(tr.translation + unreal.Vector(0, 0, -5000), False, True); chama('Guarda', o=q); chama('Estaciona', tr, o=c); chama('EntraCarro', c); yield .6; p0 = c.get_actor_location(); baixa('W'); t0 = time.time(); r = []
        while time.time() - t0 < 6: r.append((round(time.time() - t0, 1), round(g('Vel', c) * .036), round((c.get_actor_location() - p0).length() / 100), round(g('VidaC', c)))); yield .5
        solta('W'); diz('(s, km/h, m, vida)', r, 'gas', g('Gas', c), 'motor', g('MotorOn', c)); yield from foto('dirige'); chama('SaiCarro'); chama('Guarda', o=c); yield .5

def volta():
    """sai no meio da rua com casa, dinheiro, arma, coisas e carro roubado; ao continuar, tudo volta no mesmo lugar"""
    yield from comeca(True, 1); at = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in G.get_all_actors_with_tag(W, 'Parado')]; a, h = next((a, h) for a, h in at if h.get_instance_count() > 3); r = h.get_instance_transform(1, True); r = r[-1] if isinstance(r, tuple) else r
    vai(r.translation, 250); yield .5; diz('tirou o carro', chama('TiraParado', a, 1)); c = g('Molde'); poe_var('Casas', [True, True, False, False]); poe_var('Banco', 7777); chama('Guarda', 'Colar de ouro', 900); chama('EntraCarro', c); yield 1; c.set_editor_property('VidaC', 80.0); chama('NoBau', 'TV', 1500)
    q = chao(710, 132); c.set_actor_location(q + unreal.Vector(0, 0, 5), False, True); yield 1.5; f = lambda: (g('Dinheiro'), g('Banco'), list(g('ItNome')), list(g('BauNome')), list(g('Casas')), list(g('Tem')), list(g('Reserva')), g('Mochila'), [x for x in g('Qtd')][:27]); A1 = f(); pc = c.get_actor_location(); mo = g('Modelo', c); yield from foto('volta_antes'); chama('SalvaJogo', False)
    chama('SaiCarro'); chama('Solta'); c.set_actor_location(chao(400, 330), False, True); c.set_editor_property('Modelo', mo); poe_var('Casas', [True, False, False, False]); poe_var('Banco', 0); poe_var('TemBau', False); yield 1; chama('CarregaJogo'); yield 1.5; A2 = f()
    for n, x, y in zip('dinheiro banco coisas porta-malas casas armas municao mochila produtos'.split(), A1, A2): diz(n, 'IGUAL' if x == y else 'DIFERENTE', x, '' if x == y else y)
    d = g('CarroS'); diz('carro', mo, g('Modelo', d), 'a %.1f m de onde ficou' % ((d.get_actor_location() - pc).length() / 100), 'vida', g('VidaC', d), 'ligado', g('Ligado', d), 'jogador a %.1f m do carro' % dist(d), 'dirigindo', g('Dirigindo')); olha(d); yield 1; yield from foto('volta_depois')


def inicio():
    """partida nova: comeca dentro da casa 0, que e do jogador; a porta abre e da para sair andando"""
    chama('UsaSlot', 'Teste'); poe_var('TemSave', False); chama('Clica', 0); yield 3; p = J.get_actor_location(); diz('lugar', [round(v) for v in p.to_tuple()], 'aviso', g('Aviso'), 'marca', g('TemMarca'), 'dinheiro', g('Dinheiro')); diz('casas', list(g('Casas'))); yield from foto('inicio_1'); PC.set_control_rotation(unreal.Rotator(0, -5, PC.get_control_rotation().yaw + 180)); yield 1; yield from foto('inicio_2'); PC.set_control_rotation(unreal.Rotator(0, -5, PC.get_control_rotation().yaw + 180)); yield .6; estado('porta'); yield from aperta('E'); yield 1.6; yield from anda(3.5); yield .4; diz('saiu andando %.1f m' % ((J.get_actor_location() - p).length() / 100)); yield from foto('inicio_3'); yield from aperta('M'); yield .8; yield from foto('inicio_mapa'); m = mundo()
    for l in sorted(L['locais'], key=lambda l: (V(l['x'], l['y'], 0) - p).length())[:5]: diz(l['nome'], '%.0f m' % ((V(l['x'], l['y'], p.z) - p).length() / 100))

def trava():
    """com a policia atras, segurar G avisa e nao tira a mascara; despistou, tira"""
    yield from comeca(True, 1); vai(chao(650, 136)); yield 1; [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]
    for pr in (1, 0):
        poe_var('Procurado', pr); poe_var('VistoEm', g('Agora')); poe_var('Forca', pr); baixa('G'); yield 1.3; diz('procurado', g('Procurado'), 'modo', g('Modo'), 'acao', g('Acao'), 'aviso', g('Aviso')); yield from foto('trava_%d' % pr); solta('G'); yield 5.5; diz('  depois: modo', g('Modo'))

def algemar():
    """algema: de longe nao, sem algema nao, de perto com E sim e gasta uma; depois E revista a pessoa"""
    yield from comeca(True, 1); it = lambda: list(g('Qtd'))[26]; poe = lambda k: chama('Muda', 26, k - it()); PE = [p for p in g('Pessoas') if g('Estado', p) in (0, 1) and not g('Pm', p) and not g('Banco', p)]; vai(chao(650, 136)); yield 1; p = min(PE, key=dist); [q.set_actor_tick_enabled(False) for q in list(PE) + list(g('Viaturas')) if q != p]
    def fica(d): f = p.get_actor_forward_vector(); J.set_actor_location(p.get_actor_location() + f * d + unreal.Vector(0, 0, 5), False, True); PC.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(J.get_actor_location(), p.get_actor_location()))
    def ve(n): diz('%-22s algemas %d estado da pessoa %d acao %d dica "%s" aviso "%s"' % (n, it(), g('Estado', p), g('Acao'), g('Dica') if g('TemAlvo') else '', g('Aviso')))
    chama('Ameaca', o=p); yield .3
    for nome, d, k in (('longe com algema', 210, 1), ('perto sem algema', 115, 0), ('perto com algema', 115, 1)):
        poe(k); chama('Ameaca', o=p); fica(d); yield .6; ve(nome)
        if nome == 'perto sem algema': continue
        yield from aperta('E'); yield .6; ve('apertou E'); yield from foto('alg_%d_%d' % (d, k))
        if d < 150: yield 3.4; ve('terminou'); yield from foto('alg_fim'); yield from aperta('E'); yield .6; diz('tela', g('Tela'), 'itens da pessoa', list(g('ItNomes', p))); yield from foto('alg_revista')


def agacha_pose():
    """agachado: parado e quatro momentos da passada, de lado e de frente, com a camera parada"""
    yield from comeca(False); vai(chao(650, 136)); yield 1; yield from aperta('C'); yield 1; M = J.mesh; A_ = '/Game/Roubo/Anim/Mocap/'
    for n, an, ts in (('para', 'A_j_agacha', (0.2,)), ('anda', 'A_j_agacha_anda', (0.0, .3, .6, .9))):
        x = unreal.load_asset(A_ + an); M.play_animation(x, True); M.set_play_rate(0.0)
        for i, t in enumerate(ts):
            M.set_position(t, False); yield .25; c = J.get_actor_location(); f, d = J.get_actor_forward_vector(), J.get_actor_right_vector(); chao_ = c.z - 90
            diz(n, i, 'cabeca %.0f pes %.0f %.0f' % tuple(osso('Bip01-' + b).z - chao_ for b in ('Head', 'L-Foot', 'R-Foot')))
            for z, v in (('lado', d * 300), ('frente', f * 270 + d * 130)): v_ = foto_de(c + v + unreal.Vector(0, 0, 20), c + unreal.Vector(0, 0, -25)); yield .15; yield from foto('ag_%s%d_%s' % (n, i, z)); v_()


def v5():
    """o que o personagem novo tem; Tab em fileiras de 5; ESC em cada tela; quem fala perto abaixa o som da cidade"""
    chama('UsaSlot', 'Teste'); poe_var('TemSave', False); chama('Clica', 0); yield 2.5; q = list(g('Qtd')); diz('hamburguer', q[27], 'refrigerante', q[30], 'dinheiro', g('Dinheiro'), 'roda', list(g('Rd')), 'outros', [i for i, v in enumerate(q) if v and i not in (27, 30)], g('Aviso')); yield from foto('v5_novo')
    yield from aperta('TAB'); yield .5; yield from foto('v5_tab_novo'); yield from aperta('Esc'); yield .3; diz('ESC no Tab: tela', g('Tela'))
    chama('Trapaca'); yield .3; yield from aperta('TAB'); yield .5; chama('FingeMouse', (980 + 70) / 1.5, (204 + 30) / 1.5, o=PC.get_hud()); yield .3; yield from foto('v5_tab_cheio'); yield from aperta('Esc'); yield .3
    yield from aperta('Esc'); yield .4; diz('ESC jogando: tela', g('Tela'), list(g('Linhas'))); yield from foto('v5_esc'); chama('Clica', 2); yield .4; diz('configuracoes: tela', g('Tela'), list(g('Linhas'))); yield from foto('v5_config'); yield from aperta('Esc'); yield .3; diz('ESC nas configuracoes: tela', g('Tela')); yield from aperta('Esc'); yield .3; diz('ESC na pausa: tela', g('Tela'))
    yield from aperta('M'); yield .4; a_ = g('Tela'); yield from aperta('Esc'); yield .3; diz('mapa', a_, 'ESC ->', g('Tela'))
    M = mundo(); chama('PoeChuva', 0.0, o=M); yield 1; ps = sorted((p for p in todos(PED) if not g('Interno', p)), key=dist); p = ps[0]; vai(p.get_actor_location() + unreal.Vector(300, 0, 60), 100); yield .3; n0 = g('Abafa'); som = [c for c in J.get_components_by_class(unreal.AudioComponent)]
    v = unreal.load_asset('/Game/Roubo/Sons/voz_papo_m1_0'); at = unreal.load_asset('/Game/Roubo/Sons/Alcance/SA_voz_papo').get_editor_property('attenuation'); rg = unreal.AssetRegistryHelpers.get_asset_registry(); diz('a voz usa', [str(x) for x in rg.get_dependencies('/Game/Roubo/Sons/voz_papo_m1_0', unreal.AssetRegistryDependencyOptions())]); chama('Fala', v, o=p); yield 1.2; diz('cidade antes %.2f, com alguem falando %.2f' % (n0, g('Abafa')), 'volume da voz', v.get_editor_property('volume'), 'cheio ate', at.get_editor_property('attenuation_shape_extents').x, 'some em', at.get_editor_property('falloff_distance')); yield 6; diz('depois %.2f' % g('Abafa'))
    abertos = lambda: sum(g('GC', x) for x in todos(PED)); chama('PoeChuva', 1.0, o=M); yield 3; diz('chovendo: guarda-chuvas', abertos()); chama('PoeChuva', 0.0, o=M); yield 5; b = [x for x in todos(PED) if g('GC', x)]; diz('parou: abertos', len(b), 'estados', [g('Estado', x) for x in b][:10])


def atropela():
    """atropelamento: jogador cai, rola, levanta; carro freia, buzina e xinga; pedestre idem; e a morte"""
    yield from comeca(False); chama('PoeChuva', 0.0, o=mundo())
    def fotos(alvo, n, ts, t0):
        for t in ts:
            while time.time() - t0 < t: yield 0
            c = alvo.get_actor_location(); d = alvo.get_actor_right_vector(); v_ = foto_de(c + d * 420 + V0(0, 0, 120), c + V0(0, 0, -40)); yield .1
            diz('%s %.1fs cabeca %.0f quadril %.0f' % (n, t, osso('Bip01-Head', alvo).z - c.z + 90, osso('Bip01-Pelvis', alvo).z - c.z + 90)); yield from foto('at_%s_%d' % (n, int(t * 10))); v_()
    def tem(c):
        try: g('XingaEm', c); return True
        except Exception: return False
    c = next(x for x in sorted(todos(CAR), key=dist) if g('Modo', x) == 0 and not g('Policia', x) and g('Vel', x) > 700)
    f = c.get_actor_forward_vector(); vm = g('Vel', c); vai(c.get_actor_location() + f * 330, 60); t0 = time.time()      # bem na frente: nao da tempo de frear
    while time.time() - t0 < 6 and g('CaidoAte') == 0: yield 0
    q0 = J.get_actor_location()
    t0 = time.time(); diz('jogador atropelado', g('CaidoAte') > 0, 'carro vinha a %.0f' % vm, 'vida %.0f' % g('Vida'), 'freia por %.1f' % (g('FreiaAte', c) - g('Agora')) if tem(c) else '', 'xinga', tem(c) and g('XingaEm', c) > 0)
    yield from fotos(J, 'jog', (.4, .9, 1.5, 2.6, 3.8, 4.6), t0); diz('carro agora a %.0f' % g('Vel', c), 'xingou', tem(c) and g('XingaEm', c) == 0)
    while time.time() - t0 < 5.6: yield 0
    diz('rolou %.0f cm' % (J.get_actor_location() - q0).length(), 'caido', g('CaidoAte')); a = J.get_actor_location(); yield from anda(1.2); diz('anda depois: %.0f cm' % (J.get_actor_location() - a).length())
    for w, nome in ((False, 'homem'), (True, 'mulher')):
        for morre in (False, True):
            p = next(x for x in sorted(todos(PED), key=dist) if g('Mulher', x) == w and not g('Interno', x) and g('Vida', x) > 0 and g('Estado', x) == 0); vai(p.get_actor_location() + V0(700, 0, 0)); yield .3
            if morre: p.set_editor_property('Vida', 1.0, unreal.PropertyAccessChangeNotifyMode.NEVER)
            t0 = time.time(); chama('Atropelado', c, 900.0, o=p); yield .05; diz(nome, 'morre' if morre else 'vive', 'estado', g('Estado', p), 'vida %.0f' % g('Vida', p))
            yield from fotos(p, nome + ('_m' if morre else ''), (.6, 1.4, 3.0) if morre else (.6, 1.4, 3.6), t0)
            while time.time() - t0 < 5.4: yield 0
            diz(nome, 'depois: estado', g('Estado', p))
    poe_var('Vida', 1.0); t0 = time.time(); chama('Atropelado', c, 1200.0); yield .1; yield from fotos(J, 'jog_morte', (.8, 1.8, 2.6), t0); diz('vida', g('Vida'), 'fase', g('FasePrisao'))


def passos6():
    """as animacoes que o usuario mandou: parado, andando, correndo, agachado, com arma, recarregando"""
    yield from comeca(False); vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1.2
    def lado(n): c = J.get_actor_location(); v_ = foto_de(c + J.get_actor_right_vector() * 330 + J.get_actor_forward_vector() * 120 + V0(0, 0, 20), c + V0(0, 0, -10)); yield .1; yield from foto('p6_' + n); v_()
    def move(n, tecla=None):
        if tecla: baixa(tecla)
        yield from anda(1.5); v = J.get_velocity(); diz(n, 'velocidade %.0f' % math.hypot(v.x, v.y)); d = J.get_actor_forward_vector(); c = J.get_actor_location(); v_ = foto_de(c + J.get_actor_right_vector() * 380 + d * 150, c + d * 60); t1 = time.time()
        unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO p6_' + n)
        while time.time() - t1 < .5: J.add_movement_input(d, 1.0); yield 0
        v_()
        if tecla: solta(tecla)
        yield .5
    yield from lado('parado'); yield from move('anda'); yield from move('corre', 'SHIFT'); yield from aperta('C'); yield .7; yield from lado('agachado'); yield from move('agachado_anda'); yield from aperta('C'); yield .6
    chama('Trapaca'); yield from aperta('G', 1.0); yield 6.4
    for n, k in ((1, 'pistola'), (2, 'escopeta'), (4, 'fuzil')):
        if os.environ.get('ARMA') and nome not in os.environ['ARMA']: continue
        vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield from pega_arma(n); yield .8; diz('arma', g('Arma')); yield from lado(k); yield from move(k + '_corre', 'SHIFT')
        baixa('DIR'); yield .9; yield from lado(k + '_mira'); solta('DIR'); yield .3
        q = list(g('Pente')); q[n] = 1; poe_var('Pente', q); yield from aperta('R'); yield .9; diz('recarregando', g('Recarregando')); yield from lado(k + '_recarrega'); yield 2
        if n == 1: yield from aperta('C'); yield .7; yield from lado('pistola_agachado'); yield from aperta('C'); yield .5


def armas6():
    """so pistola, escopeta e fuzil: loja, internet, jogo salvo antigo com submetralhadora; e a morte com tiro"""
    yield from comeca(False, rico=False); poe_var('Dinheiro', 200000); poe_var('Mochila', 45)
    for loja in (2, 14):
        poe_var('Loja', loja); chama('MudaTela', 5); yield .5; ls = [str(x) for x in g('Linhas')]; diz('loja', loja, ls); yield from foto('a6_loja%d' % loja)
        if loja == 2:
            for i in range(len(ls)): chama('IdLinha', i)
            chama('Clica', 2); yield .4; diz('comprou a linha 3:', list(g('Tem')), g('Aviso')); chama('Clica', 0); yield .3; chama('Clica', 3); yield .3; diz('pistola e municao', list(g('Tem')), list(g('Reserva')))
    chama('MudaTela', 1); yield .3
    poe_var('Tem', [True, True, False, True, False]); poe_var('Reserva', [0, 10, 0, 50, 7]); poe_var('Pente', [0, 12, 6, 30, 30]); poe_var('Encomenda', [7]); chama('SalvaJogo', False); yield .5
    chama('CarregaJogo'); yield 1; diz('jogo antigo: tem', list(g('Tem')), 'reserva', list(g('Reserva')), 'encomenda', list(g('Encomenda')), 'roda', list(g('Rd')))
    vai(chao(650, 136)); yield 1; poe_var('Colete', 0.0); c = J.get_actor_location(); d = J.get_actor_right_vector(); v_ = foto_de(c + d * 420 + J.get_actor_forward_vector() * 60 + V0(0, 0, 60), c + J.get_actor_forward_vector() * 60 + V0(0, 0, -40)); chama('FerirPor', 500.0, 2); t0 = time.time()
    for k in (.3, .9, 1.5, 2.1, 2.8, 4.2):
        while time.time() - t0 < k: yield 0
        yield from foto('a6_morte_%d' % (k * 10))
    v_(); yield 6.5; diz('depois do hospital: vida %.0f fase %d tem' % (g('Vida'), g('FasePrisao')), list(g('Tem')))


def foto_de(de, para):
    ML = unreal.MathLibrary; c = [a for a in G.get_all_actors_with_tag(W, 'CameraMenu')][0]; c.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_actor_location(de, False, True); c.set_actor_rotation(ML.find_look_at_rotation(de, para), True); PC.set_view_target_with_blend(c, 0.0)
    return lambda: PC.set_view_target_with_blend(J, 0.0)


def assalto():
    """assalto completo: algemar, cameras, computadores, chave, corredor, broca com refens, 2 minutos, alarme, cerco e busca"""
    B, z = 'banco', 1.22; con = lambda x: unreal.SystemLibrary.execute_console_command(W, x); yield from comeca(True, 4); vai(local(B, 0, -7, z)); olha(local(B, 0, 5)); yield 2
    A_ = min(todos('/Game/Roubo/BP_Assalto'), key=dist); ge = list(g('Gente', A_)); st = lambda t: diz('  %-22s fase %d t %.0f controle %.0f procurado %d aviso "%s"' % (t, g('Fase', A_), g('T', A_), g('Controle', A_), g('Procurado'), g('Aviso')))
    diz('gente', sorted(g('Banco', p) for p in ge), 'computadores', len(g('PCs', A_)), 'certo', g('Certo', A_), 'chave com', g('Chave', A_)); yield from foto('a_entrada'); st('entrada')
    if g('TemSave') is None: return
    [chama('Muda', i, 1) for i in (3, 26)]; s = next(p for p in ge if g('Banco', p) == 3); perto(s, 1.45); olha(s, -4); baixa('DIR'); yield 1.4; solta('DIR'); diz('seguranca estado', g('Estado', s)); yield .4; estado('seguranca'); yield from foto('a_seguranca'); yield from aperta('E'); yield 1.2; yield from foto('a_algemando'); yield from espera_acao(); diz('seguranca estado', g('Estado', s)); st('algemou'); yield 2.6; perto(s, 3.2); olha(s, -10); yield .4; yield from foto('a_algemado')
    ks = [k for k in todos(COI) if g('Tipo', k) == 17 and dist(k) < 30]; [chama('Quebra', o=k) for k in ks]; diz('cameras', len(ks)); vai(local(B, 0, 0, z)); yield from aperta('F'); yield 2; diz('estados', sorted(g('Estado', p) for p in ge)); st('rendidos'); yield from foto('a_rendidos')
    for i in range(len(g('PCs', A_))):
        k = list(g('PCs', A_))[(g('Certo', A_) + 1 + i) % 4]; p = k.get_actor_location(); x = [-5.3, -1.3, 2.7, 6.7][i]; vai(p + (local(B, 0, 6.6) - local(B, 0, 5.75)), 0); olha(p, -20); yield .7; estado('computador'); yield from aperta('E'); yield 1
        if i == 0: yield from foto('a_computador')
        yield from espera_acao(); st('computador %d' % i); [chama('Ameaca', o=p) for p in ge if g('Banco', p) < 3]
    fs = [p for p in ge if g('Banco', p) == 2]
    for p in fs:
        perto(p, 1.3); olha(p, -10); yield .7; estado('funcionario'); yield from aperta('E'); yield .6
        if g('Tela'): diz('bolso', list(g('VeNome'))); yield from (foto('a_revista') if p == fs[0] else ()); yield from aperta('E'); yield .4
    diz('itens', list(g('ItNome')), list(g('GrNome'))); d = coisa_em(2, local(B, 9, 10.3, 2.2), 2.0); vai(local(B, 9.5, 9.0, z)); olha(local(B, 9.5, 12)); yield .8; diz('porta', g('Nome', d), g('Trancada', d)); estado('corredor'); yield from aperta('E'); yield 1; yield from espera_acao(); yield 1.6; diz('porta trancada', g('Trancada', d), 'aberta', g('Aberta', d))
    if not g('Aberta', d): yield from aperta('E')
    yield 1.6; yield from caminha([(9.5, 11.8), (9.3, 14.6), (7.0, 14.6), (6.6, 13.5)], B, z); olha(local(B, 4, 13.4)); yield .7; estado('cofre'); yield from foto('a_corredor'); yield from aperta('E'); yield 2; yield from foto('a_instala'); yield from espera_acao(30); st('broca'); vai(local(B, 7.2, 13.6, z)); olha(local(B, 4.8, 12.4, 1)); yield 1; cc = J.get_actor_location(); vai(local(B, 0, 0, z)); fc = foto_de(local(B, 7.0, 13.9, 2.7), local(B, 4.9, 12.4, 2.3)); yield .5; yield from foto('a_faiscas'); yield .7; yield from foto('a_faiscas2'); fc()
    vai(local(B, 0, 0, z)); olha(local(B, 0, 8)); yield .3; yield from aperta('F'); yield .5; con('slomo 5'); t0 = tf = time.time(); visto = False
    while g('Furando') and time.time() - t0 < 60:
        if g('Controle', A_) < 60: [chama('Rende', 100.0, o=A_)]
        if time.time() - tf > 2: tf = time.time(); yield from aperta('F')
        if g('Procurado') and not visto: visto = True; diz('DENUNCIA fase %d controle %.0f quadro %.3f s aviso "%s"' % (g('Fase', A_), g('Controle', A_), unreal.GameplayStatics.get_world_delta_seconds(W), g('Aviso')), [(g('Estado', p), g('Banco', p), round(dist(p))) for p in todos(PED) if g('Estado', p) in (3, 4) and dist(p) < 90][:8], 'viaturas', [round(dist(c)) for c in todos(CAR) if g('Policia', c) and dist(c) < 90])
        yield .1
    con('slomo 1'); yield .4; st('cofre abriu'); yield from foto('a_cofre_aberto'); vai(local(B, 2.6, 14.0, z)); olha(local(B, -3, 11.5), -14); yield 1.5; yield from foto('a_dinheiro'); con('slomo 8')
    t0 = time.time()
    while g('Fase', A_) == 4 and g('T', A_) > 27 and time.time() - t0 < 40: chama('Rende', 100.0, o=A_); yield .1
    con('slomo 1'); yield .3; st('faltam 30'); yield from foto('a_vermelho'); con('slomo 6'); t0 = time.time()
    while g('Fase', A_) == 4 and time.time() - t0 < 30: chama('Rende', 100.0, o=A_); yield .1
    con('slomo 1'); st('alarme'); yield from foto('a_alarme'); vai(local(B, 0, 1, z)); yield 1.5; yield from foto('a_saida'); m_ = min([k for k in todos(COI) if g('Tipo', k) == 15 and 55 < k.get_distance_to(A_) / 100], key=lambda k: k.get_distance_to(A_)); vai(m_.get_actor_location(), 60); yield .6; yield from aperta('C'); yield .6; diz('escondido a %.0f m do banco, oculto %s' % (dist(A_), g('Oculto'))); con('slomo 4'); t0 = time.time(); u = None
    while time.time() - t0 < 30:
        ps = [p for p in todos(POL)]; v = (g('Fase', A_), len(ps) // 2, sum(abs((p.get_actor_location() - local(B, 0, 5, z)).x) < 1500 and abs((p.get_actor_location() - local(B, 0, 5, z)).y) < 1300 for p in ps))
        if v != u: u = v; diz('fase %d policiais %d dentro %d procurado %d t %.0f' % (v[0], len(ps), v[2], g('Procurado'), g('T', A_)), 'vida %.0f perto %.0f m' % (g('Vida'), min([dist(p) for p in ps] or [999])))
        yield .4
        if time.time() - t0 > 14 and not H[0] == -1: H[0] = -1; con('slomo 1'); fc = foto_de(local(B, 16, -26, 9), local(B, 0, -8, 1)); yield .4; yield from foto('a_cerco'); fc(); con('slomo 4')
    con('slomo 1'); yield .3; st('busca'); yield from foto('a_busca'); ps = todos(POL); foto_de(local(B, 22, -30, 12), local(B, 0, -8, 1)); yield .5; yield from foto('a_banco_cercado')


def chuvas():
    """chove: as pessoas abrem guarda-chuva; ceu com nuvens de dia, tarde e noite"""
    yield from comeca(False); M = mundo(); vai(chao(650, 136)); yield 1
    for n, h in (('dia', 13.0), ('tarde', 18.0), ('noite', 23.0)): chama('PoeHora', h, o=M); chama('PoeChuva', 0.0, o=M); PC.set_control_rotation(unreal.Rotator(0, 22, 200)); yield 1.5; yield from foto('u_ceu_' + n)
    chama('PoeHora', 13.0, o=M); yield 7; chama('PoeChuva', 1.0, o=M); yield 3; PC.set_control_rotation(unreal.Rotator(0, -6, 200)); yield .6; yield from foto('u_chuva')
    ps = [p for p in todos(PED) if not g('Interno', p) and not g('Fixo', p) and not g('Pm', p)]; diz('com guarda-chuva', sum(g('GC', p) for p in ps), 'de', len(ps))
    for s in (6, 8, 10): yield s; q_ = [p for p in ps if dist(p) < 6000]; diz('mais', s, 's: abertos', sum(g('GC', p) for p in ps), 'de', len(ps), '| ate 60 m', sum(g('GC', p) for p in q_), 'de', len(q_), '| chuva %.2f jogador %.2f' % (g('Chuva', M), g('Chuva')), 'estados', sorted(g('Estado', p) for p in ps), 'dist', sorted(round(dist(p)) for p in ps)[:12])
    for m in (False, True):
        l = [p for p in ps if g('GC', p) and g('Mulher', p) == m]
        if l: p = min(l, key=dist); perto(p, 3.2); olha(p, -4); yield .8; olha(p, -4); diz('mulher', m, 'estado', g('Estado', p)); yield from foto('u_guarda_%s' % ('f' if m else 'm')); perto(p, 2.6, math.radians(p.get_actor_rotation().yaw + 80)); olha(p, -4); yield .3; yield from foto('u_guarda_lado_%s' % ('f' if m else 'm'))
    chama('PoeChuva', 0.0, o=M); yield 6; diz('sem chuva, abertos', sum(g('GC', p) for p in ps))


def tela():
    """vida, estamina, sede e fome, colete com barras brancas, minimapa, sem municao, lanchonete, mochilas e colete no corpo"""
    yield from comeca(False, None, False); yield from foto('t_limpo'); diz('fome %.0f sede %.0f' % (g('Fome'), g('Sede'))); con = lambda x: unreal.SystemLibrary.execute_console_command(W, x)
    f0, s0 = g('Fome'), g('Sede'); con('slomo 8'); yield 8; con('slomo 1'); diz('parado 1 min: fome', round(f0 - g('Fome'), 2), 'sede', round(s0 - g('Sede'), 2)); f0, s0 = g('Fome'), g('Sede'); baixa('SHIFT'); yield from anda(8); solta('SHIFT'); diz('correndo 8 s: fome', round(f0 - g('Fome'), 2), 'sede', round(s0 - g('Sede'), 2))
    c = [a for a in G.get_all_actors_with_tag(W, 'CameraMenu')][0]; c.root_component.set_mobility(unreal.ComponentMobility.MOVABLE); ML = unreal.MathLibrary; vai(chao(650, 136)); yield 1
    def volta(n):
        for s, k in (('frente', 1), ('costas', -1), ('lado', 0)):
            p = J.get_actor_location() + V0(0, 0, 45); q = p + (J.get_actor_forward_vector() * 190 * k if k else J.get_actor_right_vector() * 190) + V0(0, 0, 10); c.set_actor_location(q, False, True); c.set_actor_rotation(ML.find_look_at_rotation(q, p), True); PC.set_view_target_with_blend(c, 0.0); yield .4; yield from foto('t_%s_%s' % (n, s))
        PC.set_view_target_with_blend(J, 0.0)
    for i in range(3): (chama('Ganha', 20 + i) if i else None); yield .2; yield from volta('mochila%d' % i)
    for i in (1, 2, 3): chama('Ganha', (10, 33, 34)[i - 1]); yield .4; diz('colete', i, g('ColTipo')); yield from foto('t_colete%d' % i)
    for i, n in ((27, 'hamburguer'), (28, 'xbacon'), (29, 'batata'), (30, 'lata')):
        [chama('Muda', k, -99) for k in range(12, 33)]; chama('Ganha', i); yield .3; yield from usa(i); yield 1.1; p = osso('Bip01-R-Hand'); q = p + J.get_actor_forward_vector() * 85 + J.get_actor_right_vector() * 45 + V0(0, 0, 12); c.set_actor_location(q, False, True); c.set_actor_rotation(ML.find_look_at_rotation(q, p), True); PC.set_view_target_with_blend(c, 0.0); diz('comendo', n, 'acao', g('Acao'), 'roda', list(g('Rd')), 'fome %.0f sede %.0f' % (g('Fome'), g('Sede'))); yield .3; yield from foto('t_come_' + n); PC.set_view_target_with_blend(J, 0.0); yield from espera_acao()
    yield from volta('colete'); chama('Ferir', 45.0); yield .3; yield from foto('t_colete_gasto'); [chama('Ferir', 45.0) for _ in range(3)]; yield .4; diz('colete depois dos tiros', g('ColTipo'), 'vida', g('Vida'), g('Aviso'))
    vai(local('lanche', -2.6, -2.6)); olha(local('lanche', -4.7, -1.1, 0), -22); yield 1.2; yield from foto('t_mesa'); vai(local('lanche', .7, .9)); olha(local('lanche', .7, 3), -18); yield .8; yield from foto('t_balcao')
    l = [q for q in L['locais'] if q['tema'] == 'lanche'][0]; v = min([p for p in todos(PED) if g('Interno', p) or g('Fixo', p)], key=lambda p: (p.get_actor_location() - local('lanche', 0, 3)).length()); perto(v, 1.7); olha(v); yield 1; estado('balcao'); yield from aperta('E'); yield .6; diz('cardapio', g('Tela'), list(g('Linhas'))); yield from foto('t_cardapio')

# ------------------------------------------------------------------ versao 7
TELA = lambda x, y: chama('FingeMouse', x / 1.5, y / 1.5, o=PC.get_hud())
CASA = lambda s: (610 + 168 * math.sin(math.radians(60 * (s - 1))), 672 - 168 * math.cos(math.radians(60 * (s - 1))))


def livre(tag='', m=60): return [a for a in todos(PED) if not a.get_editor_property('hidden') and dist(a) < m]


def comeco7():
    """partida nova: sem casa, 2 hamburgueres, 3 refrigerantes, R$ 1000; toque no Tab; mapa com receptadores"""
    yield from comeca(False, None, False); q = list(g('Qtd')); diz('casas', list(g('Casas')), 'dinheiro', g('Dinheiro'), 'produtos', {i: v for i, v in enumerate(q) if v}, 'armas', list(g('Tem')), 'roda', list(g('Rd')), 'mochila', g('Mochila')); yield from foto('c7_comeco')
    yield from aperta('TAB', .1); yield .4; diz('toque no Tab: tela', g('Tela')); yield from foto('c7_mochila'); yield from aperta('Esc'); yield .3; m = mundo(); L_ = [str(x) for x in g('Lugar', m)]; diz('lugares', len(L_), [(n, k) for n, k in zip(L_, g('LugarTipo', m)) if k == 7 or 'asa' in n])
    yield from aperta('M'); yield .6; yield from foto('c7_mapa'); yield from aperta('M'); yield .3



def ehcom7():
    yield from comeca(True, None)
    for i in (11, 12, 13, 27, 28, 30, 32, 35): diz(i, 'EhCom', chama('EhCom', i), 'Cabe', chama('Cabe', i))

def roda7():
    """segura Tab: roda no meio, clique usa; arrastar na mochila; placa de colete"""
    yield from comeca(True, None); diz('roda cheia', list(g('Rd'))); baixa('TAB'); yield .5; diz('aberta', g('RodaI'), 'tela', g('Tela')); s = list(g('Rd')).index(5); an = math.radians(60 * (s - 1)); poe_var('RiX', 70 * math.sin(an)); poe_var('RiY', 70 * math.cos(an)); yield .15; diz('casa acesa', g('RiS'), 'esperada', s); yield from foto('r7_roda'); yield from aperta('ESQ'); diz('arma na mao', g('Arma'), 'fechou', not g('RodaI')); yield .2; diz('atirou sem querer?', list(g('Pente'))); solta('TAB'); yield .4; diz('tela depois', g('Tela')); yield from foto('r7_pistola')
    yield from aperta('TAB', .1); yield .4; diz('tela', g('Tela'), 'grade', list(zip(g('GrNome'), g('GrTam'), g('GrP')))); yield from foto('r7_mochila')
    def arrasta(de, para, n=None): TELA(*de); yield .2; baixa('ESQ'); yield .2; TELA(*para); yield .25; (yield from foto(n)) if n else None; solta('ESQ'); yield .3
    cel = lambda c: (980 + 67 * (c % 5) + 30, 206 + 67 * (c // 5) + 30); a = list(g('Rd')); i = next(k for k, x in enumerate(g('GrId')) if x == 27) if 27 in list(g('GrId')) else None
    if i is not None: yield from arrasta(cel(list(g('GrP'))[i]), CASA(6), 'r7_arrasta'); diz('hamburguer no 6:', a, '->', list(g('Rd')))
    a = list(g('Rd')); yield from arrasta(CASA(1), CASA(3)); diz('troca 1 e 3:', a, '->', list(g('Rd'))); a = list(g('Rd')); yield from arrasta(CASA(2), (300, 950)); diz('tira do 2:', a, '->', list(g('Rd')), g('Aviso')); yield from aperta('Esc'); yield .3
    chama('Ganha', 33); chama('Ganha', 35); yield .2; diz('colete', g('ColTipo'), g('Colete')); chama('Ferir', 45.0); yield .2; diz('levou tiro', g('Colete'), g('Vida')); yield from usa(35); yield 1.5; diz('acao', g('Acao'), g('Aviso')); yield from foto('r7_placa'); yield from espera_acao(); diz('colete depois da placa', g('Colete'), 'placas', list(g('Qtd'))[35]); yield from usa(35); yield .2; diz('de novo:', g('Aviso'))


def itens7():
    """coisas de verdade na mochila: a TV ocupa 2 x 2"""
    yield from comeca(True, None, False); chama('Ganha', 22)
    for n, v in (('TV', 1500), ('Notebook', 2400), ('Colar de perolas', 900), ('Micro-ondas', 500), ('Barra de ouro', 9000), ('Celular', 700), ('Mala de couro', 300), ('Tablet', 800), ('Perfume', 90)): diz(n, 'coube' if chama('Guarda', n, v) else 'NAO COUBE')
    yield .2; T_ = list(zip(g('GrNome'), g('GrTam'), g('GrP'))); diz(T_, 'usado', g('Usado')); oc = []
    for n, t, p in T_: oc += [p + d for d in {1: (0,), 2: (0, 1), 3: (0, 1, 2), 4: (0, 1, 5, 6)}[t]]
    diz('casas repetidas', len(oc) - len(set(oc)), 'fora da linha', [n for n, t, p in T_ if p % 5 + {1: 1, 2: 2, 3: 3, 4: 2}[t] > 5]); yield from aperta('TAB', .1); yield .3; TELA(1010, 236); yield .2; yield from foto('i7_mochila'); yield from aperta('Esc'); n = 0
    while chama('Guarda', 'TV', 1500) and n < 20: n += 1
    diz('TVs a mais ate encher', n, g('Aviso'), 'usado', g('Usado'))


def balcao7():
    """a porta de dentro da loja: o balconista barra e liga para a policia; armado, ele deixa"""
    yield from comeca(False, None, False); ps = [c for c in todos(COI) if g('Tipo', c) == 2 and g('Balc', c)]; diz('portas com balconista', len(ps)); d = ps[0]; b = g('Balc', d); ce = g('Centro', d); r = d.get_actor_right_vector(); q = ce - r * 110; vai(unreal.Vector(q.x, q.y, b.get_actor_location().z), 100); olha(ce, -5); yield 2.5; estado('na porta'); diz('nome', g('Nome', d)); yield from aperta('E'); yield .5; diz('aberta', g('Aberta', d), 'aviso', g('Aviso'), 'balconista estado', g('Estado', b)); yield from foto('b7_barrou'); yield from aperta('E'); yield .3; diz('insistiu: aberta', g('Aberta', d), g('Aviso')); t0 = time.time()
    while not g('Procurado') and time.time() - t0 < 40: yield .5
    diz('policia chamada em %.0fs' % (time.time() - t0), g('Procurado'))


def recept7():
    yield from comeca(False, None, False); rs = [c for c in todos(COI) if g('Nome', c) == 'RECEPTADOR']; p = [c.get_actor_location() for c in rs]; diz('receptadores', len(rs), [(round(v.x / 100 + 1008), round(v.y / 100 + 567)) for v in p]); chama('Guarda', 'Colar de ouro', 900)
    for i, c in enumerate(rs):
        ce = g('Centro', c); q = ce + c.get_actor_right_vector() * 170; vai(q, 20); olha(ce, -12); yield 2.2; estado('receptador %d' % i); yield from foto('rc7_%d' % i)
        if i == 0: yield from aperta('E'); yield .5; diz('tela', g('Tela'), list(g('Linhas'))); yield from foto('rc7_loja'); yield from aperta('Esc'); yield .3
    v = G.get_all_actors_with_tag(W, 'VagaLoja'); diz('vagas', len(v)); yield 0


def sirene7():
    """mascara no rosto perto da viatura: liga giroflex e sirene antes de perseguir"""
    yield from comeca(True, None); vai(chao(650, 136)); yield 1; vs = [c for c in todos(CAR) if g('Policia', c)]; diz('viaturas', len(vs), [('%.0f m' % dist(c), g('Modo', c)) for c in vs]); c = min(vs, key=dist); f = c.get_actor_forward_vector(); q = c.get_actor_location() + f * 1300; vai(chao(q.x / 100 + 1008, q.y / 100 + 567)); olha(c, -5); t0 = time.time(); v = None
    while time.time() - t0 < 14:
        yield .25
        if g('Alerta', c) and v is None: v = time.time() - t0; diz('ligou em %.1fs' % v, 'modo', g('Modo', c), 'vel', round(g('Vel', c)), 'sirene tocando', g('Sirene', c).is_playing(), g('Aviso')); olha(c, -5); yield .2; yield from foto('s7_sirene')
        if g('Procurado'): diz('virou perseguicao em %.1fs' % (time.time() - t0)); break
    diz('alerta', g('Alerta', c), 'procurado', g('Procurado')); yield from foto('s7_depois')


def tiros7():
    """tiro nao passa por parede, muro, arvore, pedra nem carro (dele e da policia)"""
    yield from comeca(True, 1); vai(chao(650, 136)); yield 1; cls = unreal.load_class(None, POL + '.BP_Policial_C'); ML = unreal.MathLibrary; TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    alvos = {}
    for a in G.get_all_actors_of_class(W, unreal.Actor):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.static_mesh; n = m.get_name() if m else ''
            for k in ('arv_', 'ped', 'Ped', 'rvore', 'ree', 'edra', 'ock', 'uro', 'erca', 'pine', 'oak', 'almeira'):
                if k in n and c.get_instance_count(): alvos.setdefault(n, c)
    diz('modelos de arvore, pedra e muro', len(alvos), list(alvos)[:40]); vaza = []
    for n, c in alvos.items():
        r = c.get_instance_transform(0, True); r = r[-1] if isinstance(r, tuple) else r; p = r.translation; b = c.static_mesh.get_bounding_box(); R_ = max(b.max.x - b.min.x, b.max.y - b.min.y) * r.scale3d.x; passou = 0
        for an in range(0, 180, 20):
            d = unreal.Vector(math.cos(math.radians(an)), math.sin(math.radians(an)), 0) * (R_ / 2 + 150); h = unreal.Vector(0, 0, min(110, (b.max.z + b.min.z) * .5 * r.scale3d.z if (b.max.z - b.min.z) * r.scale3d.z < 220 else 110)); x = unreal.SystemLibrary.line_trace_single(W, p - d + h, p + d + h, TQ, False, [J], unreal.DrawDebugTrace.NONE, True); passou += x is None
        if passou > 4: vaza.append((n, passou))
    diz('deixam o tiro passar:', vaza or 'nenhum')
    # policial atirando com um muro no meio
    q = J.get_actor_location(); mal = unreal.load_asset('/Engine/BasicShapes/Cube')
    pol = chama('MandaViatura') if False else None; chama('ChamaPolicia', q); t0 = time.time()
    while not todos(POL) and time.time() - t0 < 60: yield .5
    ps = todos(POL); diz('policiais', len(ps))
    if ps:
        p = min(ps, key=dist); chama('Responde', 3); yield .5; vai(p.get_actor_location() + p.get_actor_forward_vector() * 700, 60); yield .5
        # conta 40 tiros a descoberto e 40 atras de uma parede de verdade
        def rajada():
            v0 = g('Vida')
            n = 0
            for _ in range(40):
                poe_var('Vida', 100.0); poe_var('Colete', 0.0); chama('Atira', o=p); n += g('Vida') < 100; yield .02
            diz('acertos em 40:', n)
        diz('a descoberto', '%.0f m' % dist(p)); yield from rajada(); m = [a for a in G.get_all_actors_of_class(W, unreal.StaticMeshActor) if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name().startswith('SM_Predios')]
        l = local('lanche', 0, 5); p.set_actor_location(local('lanche', 0, -7) + V0(0, 0, 100), False, True); vai(l); yield .3; diz('com a loja no meio', '%.0f m' % dist(p)); yield from rajada()


def gente7():
    """gente na calcada: conta quem esta dentro de outro durante 40 s"""
    yield from comeca(False, None, False); vai(chao(650, 136)); yield 3; t0 = time.time(); pares = {}; tot = 0; pior = 999; n = 0
    while time.time() - t0 < 40:
        yield .5; ps = [p for p in todos(PED) if dist(p) < 70 and not p.get_editor_property('hidden') and not g('Interno', p)]; n += 1; tot += len(ps)
        for i, a in enumerate(ps):
            for b in ps[i + 1:]:
                d = (a.get_actor_location() - b.get_actor_location()).length() / 100
                if d < .45: pares[(a.get_name(), b.get_name())] = pares.get((a.get_name(), b.get_name()), 0) + 1
    diz('media de gente', round(tot / n, 1), 'pares grudados', len(pares), 'por mais de 2 s:', [(k, v / 2, g('Estado', next(p for p in todos(PED) if p.get_name() == k[0]))) for k, v in pares.items() if v > 4])
    ps = sorted([p for p in todos(PED) if not p.get_editor_property('hidden') and g('Estado', p) == 0], key=dist)[:12]
    for p in ps:
        z = p.get_actor_location(); r = unreal.SystemLibrary.line_trace_single(W, z + V0(0, 0, 60), z - V0(0, 0, 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True); pe = min(osso('Bip01-%s-Foot' % q, p).z for q in 'LR'); diz('pe acima do chao %.0f cm' % (pe - r.to_tuple()[4].z) if r else 'sem chao')
    if ps: perto(ps[0], 5); yield .6; yield from foto('g7_rua')


def ate(c, d=150, alto=20):          # chega na frente de uma coisa (do lado de onde o Centro dela aponta) e olha para ela
    ce = g('Centro', c); p = c.get_actor_location(); v = V0(ce.x - p.x, ce.y - p.y, 0); v = v.normal() if v.length() > 8 else c.get_actor_right_vector() * -1; q = ce + v * d; vai(q, alto); olha(ce, -12)


def coisas8(tipo, nome=None): return [c for c in todos(COI) if g('Tipo', c) == tipo and (nome is None or nome in g('Nome', c))]


def banco8():
    """sacar e depositar: caixa eletronico (5000 e contagem), loterica (15000) e banco; de noite so o caixa eletronico"""
    yield from comeca(False, None, False); poe_var('Dinheiro', 60000); chama('Conta'); val = lambda c, v: (poe_var('BcCampo', c), [chama('Digita', int(x)) for x in str(v)])
    a = coisas8(18)[0]; ate(a); yield 1.2; estado('caixa eletronico'); yield from aperta('E'); yield .5; diz('tela', g('Tela'), 'tipo', g('BcTipo')); val(1, 6000); yield .2; yield from foto('b8_atm'); chama('BcFaz', 1); diz('6000:', g('Aviso'), g('Dinheiro'), g('Banco')); chama('BcTudo', 1); chama('BcFaz', 1); diz('TUDO:', g('Aviso'), g('Dinheiro'), g('Banco')); val(1, 10); chama('BcFaz', 1); diz('mais 10:', g('Aviso')); val(0, 700); chama('BcFaz', 0); diz('saque', g('Aviso'), g('Dinheiro'), g('Banco')); yield from aperta('Esc'); yield .6; diz('fechou, tela', g('Tela')); yield from foto('b8_contagem')
    for nome, tp in (('LOTÉRICA', 24), ('BANCO', 23)):
        cs = [c for c in coisas8(5) if g('Loja', c) == tp]; diz(nome, len(cs)); c = cs[0]; ate(c, -150); yield 1.6; estado(nome); yield from aperta('E'); yield .6; diz('tela', g('Tela'), 'tipo', g('BcTipo')); yield from foto('b8_%d' % tp); chama('BcTudo', 1); chama('BcFaz', 1); diz(g('Aviso'), g('Dinheiro'), g('Banco')); yield from aperta('Esc'); yield .4
    mundo().set_editor_property('Hora', 22.0, unreal.PropertyAccessChangeNotifyMode.NEVER); yield .5; yield from aperta('E'); yield .5; diz('de noite, tela', g('Tela'), g('Aviso'))


def assalta15():
    """assaltar civil sem arma: por tras (nao liga) e de frente (liga e descreve a roupa); a mochila dele abre sozinha"""
    yield from comeca(False, None, False); vai(chao(650, 136)); yield 2; mu = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeHora', 12.0, o=mu)
    [q.set_editor_property('Pm', False) for q in todos(PED) if g('Pm', q)]; [c.set_editor_property('Policia', False) for c in todos(CAR) if g('Policia', c)]
    for lado in os.environ.get('LADO', 'tras,frente').split(','):
        chama('Despistou'); poe_var('Crime', 0.0); poe_var('Dinheiro', 0); poe_var('ItNome', []); poe_var('ItValor', []); poe_var('Modo', False); chama('Conta'); yield 1; p = rua9()[0]; sg = 1 if lado == 'frente' else -1
        chama('BotaMascara', True); vai(p.get_actor_location() + p.get_actor_forward_vector() * 130 * sg, 100); olha(p, -4); yield .35; estado(lado + ': chegou'); yield from foto('as15_%s_0' % lado); vai(p.get_actor_location() + p.get_actor_forward_vector() * 130 * sg, 100); olha(p, -4); yield .15; yield from aperta('E'); yield .2
        diz('  apertou E: estado', g('Estado', p), 'de costas', g('DeCosta'), 'frente', g('DeFrente', p), 'AssT %.1f' % g('AssT')); t0 = time.time(); yield 1; olha(p, -4); yield from foto('as15_%s_1' % lado)
        while g('Tela') != 4 and time.time() - t0 < 5: yield .05
        diz('  menu em %.1f s: tela' % (time.time() - t0), g('Tela'), list(g('Linhas')), 'itens dele', list(g('ItNomes', p)), list(g('ItValores', p))); yield .5; yield from foto('as15_%s_menu' % lado)
        yield 3; diz('  3 s com o menu aberto: estado', g('Estado', p)); chama('PegaDaVitima', -1); yield .4; estado(lado + ': pegou tudo'); diz('  roubado', g('Roubado', p), 'procurado', g('Procurado')); l0 = p.get_actor_location(); vai(p.get_actor_location() - p.get_actor_forward_vector() * 1500, 100); t0 = time.time(); viu = []; out = set()
        while time.time() - t0 < (45 if lado == 'frente' else 30):
            e = g('Estado', p)
            if not viu or viu[-1][1] != e: viu.append((round(time.time() - t0, 1), e))
            out |= {q for q in todos(PED) if g('Estado', q) == 4 and q != p}
            if g('Procurado'): break
            yield .1
        diz('  estados da vitima', viu, '| outros que ligaram', len(out), '| procurado', g('Procurado'), 'aos %.0f s' % (time.time() - t0), 'RoupaVista', g('RoupaVista'), g('Aviso'), 'ESPERADO', 'vitima liga (4), procurado e roupa vista' if lado == 'frente' else 'vitima foge (3) e nao liga'); yield from foto('as15_%s_fim' % lado)
        poe_var('RoupaVista', False)


def roupa15():
    """policia conhece a roupa: patrulha e guarda reconhecem sem mascara; comprar outra na loja 8 resolve; salva e carrega"""
    yield from comeca(False, None, False); mu = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeHora', 12.0, o=mu); poe_var('Dinheiro', 5000); chama('Conta'); vai(chao(650, 136)); yield 2
    pm = [q for q in todos(PED) if g('Pm', q) and g('Estado', q) in (0, 1) and not g('Interno', q) and not q.get_editor_property('hidden')]; diz('guardas', len(pm)); p = min(pm, key=dist)
    def frente(d): vai(p.get_actor_location() + p.get_actor_forward_vector() * d, 100); olha(p, -4)
    frente(600); yield 5; diz('roupa desconhecida, 5 s na frente do guarda: procurado', g('Procurado'), 'ESPERADO 0'); poe_var('RoupaVista', True); frente(600); yield 1.2; diz('conhecida:', g('Aviso'), 'RecT %.1f' % g('RecT', p)); yield from foto('r15_guarda'); t0 = time.time()
    while not g('Procurado') and time.time() - t0 < 8: olha(p, -4); yield .1
    diz('procurado', g('Procurado'), 'em %.1f s' % (time.time() - t0), 'modo', g('Modo'), 'ESPERADO 1'); yield 2; yield from foto('r15_preso'); vai(chao(740, 540)); chama('Despistou'); diz(g('Aviso')); yield 1.5; yield from foto('r15_aviso'); [o.destroy_actor() for o in todos(POL)]
    H = J.get_controller().get_hud(); poe_var('Loja', 8); poe_var('Net', False); chama('MudaTela', 5); yield .6; diz(list(g('Linhas'))); yield from foto('r15_loja')
    m = lambda: J.get_component_by_class(unreal.SkeletalMeshComponent).get_material(g('CorpoI')).get_name()
    for ab in range(4): chama('PoeAba8', ab); yield .4; diz('aba', ab, list(g('Linhas'))); yield from foto('r15_aba%d' % ab)
    poe_var('RoupaVista', True); poe_var('SujoAte', 99999.0); n = 0
    for ab, i in ((2, 1), (0, 1), (1, 1), (0, 2), (1, 2), (2, 2), (0, 3), (1, 3), (2, 0), (0, 4), (1, 4), (2, 1), (0, 5), (1, 5), (2, 3)):
        if g('Tela') != 5: chama('MudaTela', 5)
        chama('PoeAba8', ab); poe_var('Dinheiro', 5000); poe_var('LjSel', i); a = m(); chama('Clica', i); yield .4; diz('comprou', g('LjNome')[i], 5000 - g('Dinheiro'), a, '->', m(), 'vista', g('RoupaVista'), 'linha', g('LjVal')[i], g('Aviso')); n += 1
        if n == 2: chama('MudaTela', 1); yield .5; yield from foto('r15_falta'); 
        if n % 3 == 0: chama('MudaTela', 1); yield .3; PC.set_control_rotation(unreal.Rotator(0, -6, J.get_actor_rotation().yaw + 180)); yield .9; yield from foto('r15_v%d' % (n // 3))
    fim = m(); chama('BotaMascara', True); yield .6; yield from foto('r15_mascara'); diz('com mascara', m()); chama('BotaMascara', False); poe_var('RoupaVista', True); chama('SalvaJogo', False); poe_var('RoupaK', 0); poe_var('RoupaVista', False); chama('Veste', False); a = m(); chama('CarregaJogo'); yield 1; diz('carregou:', a, '->', m(), 'vista', g('RoupaVista'), 'ESPERADO', fim, True)
    # viatura de patrulha
    poe_var('RoupaVista', True); vai(chao(650, 136)); yield 3; vs = [c for c in todos(CAR) if g('Policia', c) and g('Modo', c) == 0]; diz('patrulhas', len(vs)); c = min(vs, key=dist); t0 = time.time(); av = ''
    while not g('Procurado') and time.time() - t0 < 14: vai(c.get_actor_location() + c.get_actor_forward_vector() * 900 + c.get_actor_right_vector() * 420, 100) if time.time() - t0 < 1 or dist(c) > 15 else None; av = av or (g('Aviso') if g('Alerta', c) else ''); yield .2
    diz('patrulha:', av, 'procurado', g('Procurado'), 'em %.1f s' % (time.time() - t0)); yield from foto('r15_viatura'); chama('Despistou')


def carro15():
    """o jogador ao volante usa a roupa comprada; quem dirige depois usa a dele"""
    yield from comeca(False, None, False); poe_var('RoupaK', 52); chama('Veste', False); yield .3; q = chao(710, 132); c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); mt = lambda: [str(x.get_name()) for x in c.get_components_by_class(unreal.SkeletalMeshComponent) if x.get_name() == 'Motorista' for x in x.get_materials() if x]
    vai(c.get_actor_location() - c.get_actor_right_vector() * 190 + c.get_actor_forward_vector() * 30, 100); J.set_actor_rotation(unreal.Rotator(0, 0, 90), True); PC.set_control_rotation(unreal.Rotator(0, -10, 90)); yield 1; estado('carro'); yield from aperta('E'); yield 6; diz('dirigindo', g('Dirigindo'), mt()); yield from foto('c15_dentro'); yield from aperta('E'); yield 6; diz('saiu', g('Dirigindo'), mt()); yield from foto('c15_fora')


def prende15():
    """cerco e prisao: uns avancam e outros ficam atras da viatura; na rendicao todos apontam menos quem algema; depois abaixam, um abre a porta e o preso entra algemado. ARMA = 0..4"""
    yield from comeca(True, None, False); vai(chao(650, 136)); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); yield 2; poe_var('Arma', int(os.environ.get('ARMA', '2'))); chama('ChamaPolicia', J.get_actor_location()); poe_var('Arma', 0); t0 = time.time(); vs = []
    while time.time() - t0 < 50:
        yield .25; poe_var('Vida', 100.0); poe_var('OrdemEm', 0.0); poe_var('Forca', 1); vs = [c for c in todos(CAR) if g('Policia', c) and g('Modo', c) == 2]
        if len(vs) >= 2 or (vs and time.time() - t0 > 40): break
    t0 = time.time()
    while time.time() - t0 < 9: yield .25; poe_var('Vida', 100.0); poe_var('OrdemEm', 0.0); poe_var('Forca', 1)
    def lista(txt):
        diz(txt)
        for p in todos(POL):
            c = g('Carro', p); r = unreal.MathLibrary.inverse_transform_location(c.get_actor_transform(), p.get_actor_location()) if c else None; j = unreal.MathLibrary.inverse_transform_location(c.get_actor_transform(), J.get_actor_location()) if c else None; f = p.get_actor_forward_vector(); d = J.get_actor_location() - p.get_actor_location()
            diz('   cobre', g('Cobre', p), 'abrigado', g('EmAbr', p), 've', g('Ve', p), 'pose', g('Pose', p), 'baixou', g('Baixou', p), 'olha para mim', round((f.x * d.x + f.y * d.y) / max(1, math.hypot(d.x, d.y)), 2), 'dist %.1f' % (dist(p)), 'conduz', g('Policial') == p, 'no carro', [round(r.x), round(r.y)] if r else None, 'eu no carro', [round(j.x), round(j.y)] if j else None, 'estado', g('Estado', p))
    def cena(n):
        vs_ = [c for c in todos(CAR) if g('Policia', c) and g('Modo', c) == 2]; c = min(vs_, key=dist) if vs_ else J; m = (c.get_actor_location() + J.get_actor_location()) * .5; e = c.get_actor_location() - J.get_actor_location(); k = max(1, math.hypot(e.x, e.y)); a = V0(-e.y / k, e.x / k, 0); v = foto_de(m + a * max(750, k * .8) + V0(0, 0, 420), m); yield .3; yield from foto('pr_' + n); v()
    lista('cerco: viaturas %d' % len(vs)); yield from cena('cerco'); olha(vs[0], -4) if vs else None; yield .5; yield from foto('pr_cerco_eu')
    chama('Responde', 1); t0 = time.time(); fase = -1; ent = 0; ult = 0
    while time.time() - t0 < 60:
        yield .1; k = g('FasePrisao'); e = g('PresoEnt')
        if k != fase: fase = k; diz('%.1f s fase' % (time.time() - t0), k); yield 1.0 if k in (1, 2, 3) else 0; lista('fase %d' % k) if k in (1, 2, 3) else None; yield from cena('fase%d' % k) if k in (1, 2, 3) else foto('pr_f%d' % k); continue
        if k == 3 and time.time() - ult > 2.5 and e <= 0: ult = time.time(); diz('   %.1f s na porta' % (time.time() - t0), g('NoCarroPol'), 'porta aberta', g('PortaPreso'), 'gesto', g('GesN', g('Policial')), 'angulos', [round(x) for x in g('PortaAng', g('Carro', g('Policial')))])
        if e > 0 and ent < 6 and e > (.05, .8, 1.5, 2.2, 2.9, 3.6)[ent]:
            c = g('Carro', g('Policial')); l = g('PresoLado'); T = c.get_actor_transform(); v = foto_de(unreal.MathLibrary.transform_location(T, V0(-420, l * 430, 230)), unreal.MathLibrary.transform_location(T, V0(-80, l * 80, 95))) if ent == 0 else v; diz('   entrando %.2f' % e, 'lado', l, 'angulos', [round(x) for x in g('PortaAng', c)], 'algema visivel', g('Algemas').is_visible()); yield from foto('pr_entra%d' % ent); ent += 1
        if k == 4 and g('Tela') == 6: break
    diz('fim %.1f s' % (time.time() - t0), 'tela', g('Tela'), 'fotos entrando', ent); yield from foto('pr_tela'); yield 8; diz('solto: fase', g('FasePrisao'), 'escala', J.mesh.relative_scale3d.x, 'colisao', J.get_actor_enable_collision(), 'costas', g('Costas').is_visible(), 'z', round(J.get_actor_location().z)); yield from foto('pr_solto')


def teto15():
    """teto da delegacia e do hospital por dentro e por fora: tres fotos seguidas de cada, para ver se pisca"""
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); yield 1
    for n, a in (('deleg', [x for x in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.StaticMeshActor) if x.static_mesh_component.static_mesh and x.static_mesh_component.static_mesh.get_name() == 'SM_delegacia']), ('hosp', [x for x in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.StaticMeshActor) if x.static_mesh_component.static_mesh and x.static_mesh_component.static_mesh.get_name() == 'SM_hospital'])):
        diz(n, len(a))
        if not a: continue
        T = a[0].get_actor_transform(); w = lambda x, y, z: unreal.MathLibrary.transform_location(T, V0(x, y, z)); vai(w(0, -300, 110), 0); yield 1.5
        for m, (o, q) in (('dentro', ((300, -540, 130), (-200, -100, 330))), ('fora', ((900, -2600, 1500), (0, -300, 500)))):
            v = foto_de(w(*o), w(*q)); yield .8
            for i in range(3): J.add_controller_yaw_input(.02); yield from foto('teto_%s_%s_%d' % (n, m, i)); yield .13
            v()


def cofre15():
    """porta do cofre: abre para a direita, para perto da parede sem encostar, e da para entrar e sair andando"""
    yield from comeca(True, None, False); z = 1.22; n = len([q for q in L['locais'] if q['tema'] == 'banco']); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE
    for k in range(n):
        o = lambda x, y, h, k=k: local('banco', x, y, z + h, k); vai(o(7.0, 14.3, 1.0)); yield 2; c = min((c for c in todos(COI) if g('Tipo', c) == 6), key=dist); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas'))]
        fe = sum(1 for j in range(24) for i in range(26) if not unreal.SystemLibrary.line_trace_single(W, o(6.9, 12.2 + j * .1, .05 + i * .1), o(1.5, 12.2 + j * .1, .05 + i * .1), TT, True, [J], ND, True)); v = foto_de(o(7.8, 14.6, 1.9), o(4.2, 12.8, 1.2)); yield .5; yield from foto('co%d_fechado' % k); c.set_editor_property('Aberta', True); c.set_actor_tick_enabled(True); yield 2.2; yield from foto('co%d_meio' % k); yield 3.2; yield from foto('co%d_aberto' % k); v()
        v = foto_de(o(1.2, 14.0, 1.8), o(5.5, 12.2, 1.2)); yield .4; yield from foto('co%d_de_dentro' % k); v(); m = next(x for x in c.get_components_by_class(unreal.StaticMeshComponent) if x.get_name() == 'Malha'); q = unreal.SystemLibrary.line_trace_single(W, o(5.6, 12.9, 1.2), o(5.6, 10.0, 1.2), TT, True, [J], ND, True); d = (q.to_tuple()[4] - o(5.6, 12.9, 1.2)).length() / 100 if q else None
        r = []
        for al in ((3.0, 13.4), (1.6, 14.2), (3.0, 13.4), (6.9, 14.2)):
            t0 = time.time(); a = o(al[0], al[1], 1.0)
            while time.time() - t0 < 5:
                p = J.get_actor_location(); e = a - p; e.z = 0
                if e.length() < 45: break
                J.add_movement_input(e.normal(), 1.0); yield 0
            r.append((al, 'chegou' if e.length() < 45 else 'PRESO a %.0f cm' % e.length(), '%.1f s' % (time.time() - t0)))
        diz('banco', k, 'giro', g('Giro', c), 'frestas fechado', fe, 'porta aberta a %.2f m do meio do vao' % d if d else 'sem porta no caminho', r)


def mascara15():
    """poe a mascara e fotografa em sequencia o instante da troca (nenhum corpo de policia pode aparecer); depois entra e sai do carro sem colete e com colete"""
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); q = chao(710, 132); vai(q); yield 1; f = J.get_actor_forward_vector(); p = J.get_actor_location(); v = foto_de(p + f * 230 + V0(0, 0, 60), p + V0(0, 0, 10)); chama('Cena', True); t0 = time.time(); n = 0
    while time.time() - t0 < 6.2:
        a = g('AcaoT')
        if 4.15 < a < 4.9 and n < 14: con_('shot showui'); diz('FOTO ma_%02d' % n); n += 1
        yield 0
    T = g('Touca'); diz('modo', g('Modo'), 'touca', T.get_skeletal_mesh_asset().get_name(), round(T.relative_scale3d.x, 3), 'fotos', n, 'colete a vista', g('ColeteM').is_visible(), 'tipo', g('ColTipo')); yield from foto('ma_pronto'); v()
    c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); c.set_editor_property('Ligado', True); IT = unreal.MathLibrary.inverse_transform_location
    for col in (0, 2):
        poe_var('ColTipo', col); chama('PoeColete'); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); yield .3; b = c.get_actor_location(); r = c.get_actor_right_vector(); d = c.get_actor_forward_vector(); vai(b - r * 190 + d * 30, 100); yield .8; v = foto_de(b - r * 420 + d * 250 + V0(0, 0, 170), b - r * 60 + V0(0, 0, 90)); yield .2; chama('CenaEntrar', c, False); t0 = time.time(); alto = 0; k = 0; M = g('Motorista', c)
        while time.time() - t0 < 5:
            if M.is_visible(): alto = max(alto, IT(c.get_actor_transform(), M.get_socket_location('Bip01-Head')).z)
            if g('CenaC') == 0 and k < 6: con_('shot showui'); diz('FOTO mb%d_%d' % (col, k)); k += 1
            yield 0
        h = IT(c.get_actor_transform(), M.get_socket_location('Bip01-Pelvis')); diz('colete', col, 'dirigindo', g('Dirigindo'), 'cabeca mais alta %.0f cm' % alto, 'quadril %.0f' % h.z, 'touca', g('Touca', c).is_visible()); chama('CenaSair'); yield 1.6; yield from foto('mb%d_sai' % col); yield 3; yield from foto('mb%d_saiu' % col); diz('   saiu: colete a vista', g('ColeteM').is_visible(), 'algema', g('Algemas').is_visible()); v()


def broca15():
    """broca gigante no cofre: o corpo fica parado, so a ponta gira e entra; faiscas e som; abre no fim"""
    yield from comeca(True, None, False); cs = coisas8(6); diz('cofres gigantes', len(cs)); c = cs[0]; T = c.get_actor_transform(); w = lambda x, y, z: unreal.MathLibrary.transform_location(T, unreal.Vector(x, y, z)); vai(w(120, -260, 100), 0); yield 1.5
    q = {x.get_name(): x for x in c.get_components_by_class(unreal.SceneComponent)}; chama('Fura', o=c); v_ = foto_de(w(150, -190, 190), w(0, -90, 135)); yield 1; gs = []
    for i in range(4):
        yield .23; gs.append(([round(v) for v in q['Extra'].get_editor_property('relative_rotation').to_tuple()], round(q['Ponta'].get_editor_property('relative_rotation').yaw), round(q['Extra'].get_editor_property('relative_location').y, 1), q['Som'].is_playing())); yield from foto('br_%d' % i)
    f_ = q['Fagulha']; diz('faisca', f_.static_mesh.get_name() if f_.static_mesh else None, f_.is_visible(), f_.get_world_location(), 'caixa', f_.static_mesh.get_bounding_box().min, f_.static_mesh.get_bounding_box().max); diz('corpo, ponta, avanco, som', gs); c.set_editor_property('FuraT', 3.0); yield 1.5; yield from foto('br_fim'); yield 2; diz('aberta', g('Aberta', c), 'broca visivel', q['Extra'].is_visible(), 'som', q['Som'].is_playing()); v_()


def sai15():
    """policiais saindo da viatura: porta abre, corpo sai com a animacao, porta fecha, so depois aponta a arma. MOD = pol_crown,pol_ranger... NOC = quantos vem"""
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); vai(chao(650, 136)); yield 2; vs = {}
    for c in todos(CAR):
        if g('Policia', c): vs.setdefault(g('Modelo', c), c)
    diz('modelos', {m: len(g('Folhas', c)) for m, c in vs.items()})
    for m, c in sorted(vs.items()):
        if os.environ.get('MOD') and m not in os.environ['MOD']: continue
        q = chao(710, 132); vai(q + unreal.Vector(1500, 900, 0), 100); chama('Fardas', o=c); c.set_editor_property('Ocupantes', 4 if m == 'pol_ranger' else 2); c.set_editor_property('Vel', 0.0); c.set_editor_property('Modo', 2); c.set_actor_transform(unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), False, True); yield .3; b = c.get_actor_location(); v_ = foto_de(b + unreal.Vector(560, 90, 330), b + unreal.Vector(-30, 0, 60)); yield .3; poe_var('Procurado', 1); poe_var('VistoEm', g('Agora')); poe_var('UltimoVisto', J.get_actor_location()); chama('Desembarca', o=c); t0 = time.time(); k = 0; mx = {}; est = []
        while time.time() - t0 < (7.5 if m == 'pol_ranger' else 4.5):
            for i, a in enumerate(g('PortaAng', c)): mx[i] = max(mx.get(i, 0), round(a))
            ps = [p for p in todos(POL) if g('Carro', p) == c]; e = [(g('SaiK', p), g('Estado', p)) for p in ps]
            if not est or est[-1][1] != e: est.append((round(time.time() - t0, 1), e))
            if time.time() - t0 > (.5, 1.0, 1.6, 2.2, 3.2, 5.0, 99)[k]: yield from foto('sai_%s_%d' % (m, k)); k += 1
            yield .03
        diz(m, 'portas abriram ate', mx, 'agora', [round(a) for a in g('PortaAng', c)], 'estados', est); [diz('   ', [round(v) for v in unreal.MathLibrary.inverse_transform_location(c.get_actor_transform(), p.get_actor_location()).to_tuple()], 'escala', p.mesh.relative_scale3d.x, 'arma', g('Pistola', p).is_visible()) for p in ps]; v_(); yield from foto('sai_%s_fim' % m); [p.destroy_actor() for p in ps]; chama('Despistou'); c.set_actor_location(b + unreal.Vector(-6000, 0, 0), False, True)


def loja8():
    """loja de departamentos: produtos e precos; imobiliaria e concessionaria com dinheiro vivo"""
    yield from comeca(False, None, False); poe_var('Dinheiro', 400000); chama('Conta')
    for lj, n in ((20, 'depart'), (12, 'imob'), (7, 'carro')):
        cs = [c for c in coisas8(5) if g('Loja', c) == lj]; diz(n, len(cs)); c = cs[0]; ate(c, -150 if lj != 7 else 120); yield 1.6; estado(n); yield from foto('l8_%s_dentro' % n); yield from aperta('E'); yield .6; diz('tela', g('Tela')); [diz('  ', x) for x in g('Linhas')]; yield from foto('l8_' + n); yield from aperta('Esc'); yield .4
    i = 0
    for l in [q for q in L['locais'] if q['tema'] in ('depart', 'loterica', 'imob')] + L.get('desmanches', []):
        ca, sa = math.cos(l['ang']), math.sin(l['ang']); p = chao(l['x'] + 13 * sa + 5 * ca, l['y'] - 13 * ca + 5 * sa); vai(p); olha(V((l['x']), l['y'], l['z'] + 2.2), -2); yield 1.4; yield from foto('l8_rua%02d' % i); i += 1; diz(l['nome'], round(l['x']), round(l['y']))


def pen8():
    """pendrive: invade o computador da loja e passa o dinheiro no notebook do receptador"""
    yield from comeca(True, None, False); chama('Muda', 37, 1); c = coisas8(22)[0]; diz('computadores', len(coisas8(22)), 'valor', g('Valor', c)); ate(c, 100); yield 1.2; estado('computador'); yield from foto('p8_pc'); b0 = g('Banco'); yield from aperta('E'); yield .4; diz('acao', g('Acao'), g('BarraNome')); yield from espera_acao(30); yield .3; diz(g('Aviso'), list(g('ItNome')), list(g('ItValor')), 'pendrives', g('Qtd')[37]); chama('BotaMascara', False); yield .4
    r = coisas8(23); diz('notebooks de receptador', len(r)); ate(r[0], 120); yield 1.2; estado('receptador'); yield from foto('p8_receptador'); yield from aperta('E'); yield .4; diz('acao', g('Acao'), g('BarraNome')); yield from espera_acao(30); yield .3; diz(g('Aviso'), 'banco', b0, '->', g('Banco'), 'pendrives', g('Qtd')[37], list(g('ItNome')))


def casa8():
    """internet com 3 abas, campainha e caixa, escolher local da bancada, armario e bau, fabricar com material guardado, salvar e voltar"""
    yield from comeca(False, None, False); poe_var('Banco', 900000); poe_var('Dinheiro', 0); chama('Conta'); poe_var('TempoSolto', 0.0) if False else None
    chama('PoeAba', 0); chama('NetClica', 1); diz('comprou casa:', g('Aviso'), list(g('Casas')), g('Banco')); n = [c for c in coisas8(7) if g('Casa', c) == 1][0]; ate(n, 120); yield 1.6; estado('notebook'); yield from foto('c8_mesa'); yield from aperta('E'); yield .5; diz('tela', g('Tela'))
    for a in (0, 2, 1): chama('PoeAba', a); yield .3; yield from foto('c8_aba%d' % a)
    chama('Ganha', 21) if False else None
    for id in (22, 16, 38, 39): chama('NetPede', id); diz('pedido', id, g('Aviso'), 'banco', g('Banco'))
    diz('encomenda', list(g('Encomenda'))); yield from aperta('Esc'); t0 = time.time()
    while time.time() - t0 < 12 and 'tocou' not in g('Aviso'): yield .2
    diz('depois de %.0fs' % (time.time() - t0), g('Aviso')); cx = [c for c in coisas8(8) if g('Casa', c) == 1][0]; ate(cx, 120); yield 1.2; estado('caixa'); yield from foto('c8_caixa'); yield from aperta('E'); yield 3; diz('carregando', g('Carregando')); ate(n, 110); yield 1; estado('com a caixa'); yield from aperta('E'); yield 4; diz(g('Aviso'), {i: v for i, v in enumerate(g('Qtd')) if v}, 'resta', list(g('Encomenda')), 'mochila', g('Mochila'))
    vai(n.get_actor_location() + n.get_actor_right_vector() * -230, 20); yield .6
    for k, id in enumerate((16, 38, 39)):
        if not g('Qtd')[id]: chama('Muda', id, 1)
        chama('Posiciona', id); base = n.get_actor_location(); ok = False
        for an in range(0, 360, 20):
            PC.set_control_rotation(unreal.Rotator(0, -10, an)); yield .12
            if an == 0: yield from foto('c8_fantasma%d' % k)
            if g('PosOk'): ok = True; yield from foto('c8_pode%d' % k); break
        diz('lugar para', id, ok, 'angulo', an); yield from aperta('ESQ'); yield .3; diz(g('Aviso'), 'moveis', len(g('Moveis'))); vai(J.get_actor_location() + J.get_actor_forward_vector() * -40, 5)
    yield from foto('c8_moveis'); mv = list(g('Moveis')); diz('moveis', [(g('Tipo', c), g('Nome', c)) for c in mv])
    for id, q in ((36, 5), (1, 1), (2, 4)): chama('Muda', id, q)
    ar = [c for c in mv if g('Tipo', c) == 24]
    if ar:
        chama('MudaTela', 1); ate(ar[0], 110); yield 1; estado('armario'); yield from aperta('E'); yield .5; diz('tela', g('Tela'), g('BauTit'), g('BauCabe')); [chama('Clica', 1000 + 36) for _ in range(3)]; chama('Clica', 1000 + 2); yield .3; diz('guardou', list(g('BauNome')), list(g('BauValor')), 'na mochila', g('Qtd')[36], g('Qtd')[2]); yield from foto('c8_armario'); yield from aperta('Esc'); yield .4
    bn = [c for c in mv if g('Tipo', c) == 11]
    if bn:
        ate(bn[0], 110); yield 1; estado('bancada'); yield from aperta('E'); yield .5; diz('tela', g('Tela')); [diz('  ', x) for x in g('Linhas')]; yield from foto('c8_bancada'); q0 = list(g('Qtd')); chama('Clica', 0); yield .3; diz(g('Aviso'), 'gazuas', q0[0], '->', g('Qtd')[0]); chama('Clica', 1); yield .3; diz(g('Aviso'), 'brocas', q0[3], '->', g('Qtd')[3], 'chaves', g('Qtd')[36]); chama('Ganha', 36); chama('Ganha', 36); chama('Clica', 1); yield .3; diz(g('Aviso'), 'brocas', g('Qtd')[3], 'chaves', g('Qtd')[36], 'alicates', g('Qtd')[2], 'furadeiras', g('Qtd')[1]); yield from aperta('Esc'); yield .3
    bu = [c for c in mv if g('Tipo', c) == 25][0]; chama('MudaTela', 1); chama('Muda', 36, 3); chama('Guarda', 'Colar de ouro', 900); ate(bu, 110); yield 1; estado('bau'); yield from aperta('E'); yield .5; diz('tela', g('Tela'), g('BauTit')); chama('Clica', 1000 + 36); ids = list(g('GrId')); chama('Clica', next(x for x in ids if x >= 100) - 100); yield .3; diz('no bau', list(g('BauNome')), list(g('BauValor')), 'na mochila', list(g('ItNome'))); yield from foto('c8_bau'); yield from aperta('Esc'); yield .4
    ve = lambda: [(g('Tipo', c), g('Nome', c), list(g('ItNomes', c)), list(g('ItValores', c)), [round(x) for x in (c.get_actor_location().x, c.get_actor_location().y, c.get_actor_location().z)]) for c in g('Moveis')]
    chama('SalvaJogo', True); yield .5; m0, q0, b0 = ve(), list(g('Qtd')), g('Banco'); [c.destroy_actor() for c in list(g('Moveis'))]; poe_var('Moveis', []); poe_var('MvId', []); poe_var('Banco', 0); poe_var('Casas', [False] * 4); poe_var('Qtd', [0] * len(q0)); chama('CarregaJogo'); yield 1.5
    diz('voltou igual', ve() == m0, q0 == list(g('Qtd')), b0 == g('Banco'), list(g('Casas')), ve()); yield from foto('c8_voltou')
    ate([c for c in g('Moveis') if g('Tipo', c) == 11][0], 110); chama('MudaTela', 1); yield 1; yield from aperta('E'); yield .5; diz('recolher', [x for x in g('Linhas')][-1]); chama('Clica', len(g('Linhas')) - 1); yield .4; diz(g('Aviso'), 'bancadas', g('Qtd')[16], 'moveis', len(g('Moveis')))


def desm8():
    """leva um carro roubado a cada desmanche"""
    yield from comeca(False, None, False); ds = G.get_all_actors_with_tag(W, 'Desmanche'); diz('desmanches', len(ds), len(g('Desmanches')))
    for n_, d in enumerate(ds):
        p = d.get_actor_location(); c = next(x for x in sorted(todos(CAR), key=dist) if g('Modo', x) == 0 and not g('Policia', x)); chama('EntraCarro', c); yield .5; c.set_actor_location(p + V0(0, 0, 20), False, True); yield 1.2; m0 = g('Dinheiro'); diz(round(p.x / 100 + 1008), round(p.y / 100 + 567), 'dirigindo', g('Dirigindo'), 'no desmanche', g('NoDesmanche'), g('Dica'), 'jogador a', [round((q - J.get_actor_location()).length()) for q in g('Desmanches')], 'carro a', round((p - g('Carro').get_actor_location()).length())); yield from foto('d8_%d' % n_); yield from aperta('E'); yield 1; diz('vendeu:', g('Aviso'), g('Dinheiro') - m0, 'dirigindo', g('Dirigindo'))

def note8():
    """fotos de perto do notebook do receptador e do notebook de casa"""
    yield from comeca(False, None, False); poe_var('Casas', [True] * 4)
    for nome, c in (('receptador', coisas8(23)[0]), ('receptador2', coisas8(23)[2]), ('casa', coisas8(7)[0]), ('casa2', coisas8(7)[2])):
        ate(c, 260); yield 1; p = g('Centro', c)
        for k, d in enumerate((V0(130, 90, 90), V0(-130, -90, 90))): v_ = foto_de(p + d, p); yield .4; yield from foto('n8_%s%d' % (nome, k)); v_()
        perto = [(a.get_actor_label() if hasattr(a, 'get_actor_label') else a.get_name(), m.static_mesh.get_name(), [round(x) for x in (a.get_actor_location() - p).to_tuple()], round(a.get_actor_scale3d().x, 2)) for a in G.get_all_actors_of_class(W, unreal.StaticMeshActor) for m in [a.static_mesh_component] if m.static_mesh and (a.get_actor_location() - p).length() < 200]; diz(nome, g('Casa', c), perto)


def rua9(m=2): return sorted((q for q in todos(PED) if g('Estado', q) in (0, 1) and not g('Interno', q) and not g('Fixo', q) and not g('Pm', q) and not q.get_editor_property('hidden')), key=dist)


def olho9():
    """modo roubo na frente de alguem: olho enche do branco ao vermelho, a pessoa pega o celular; saindo da vista esvazia; sem mascara nao aparece; de longe demora mais"""
    yield from comeca(False, None, False); vai(chao(650, 136)); yield 2
    [q.set_editor_property('Pm', False) for q in todos(PED) if g('Pm', q)]; [c.set_editor_property('Policia', False) for c in todos(CAR) if g('Policia', c)]      # sem guardas por perto, so para medir as pessoas comuns
    def frente9(p, d): vai(p.get_actor_location() + p.get_actor_forward_vector() * d, 100); olha(p, -4)
    p = rua9()[0]; frente9(p, 500); yield 2.5; diz('sem mascara olho %.2f estado %d' % (g('Olho', p), g('Estado', p)))
    for nome, d in (('perto', 400), ('longe', 1500)):
        poe_var('Modo', False); chama('Despistou'); yield 1; ps = [q for q in rua9() if g('Olho', q) == 0]; p = ps[0]; frente9(p, d); yield .4; chama('BotaMascara', True); t0 = time.time(); marca = [.3, .7]; fim_ = None
        while time.time() - t0 < 9:
            k = g('Olho', p); olha(p, -4)
            if marca and k >= marca[0]: marca.pop(0); diz(nome, '%.1f s olho %.2f a %.0f m estado %d' % (time.time() - t0, k, dist(p), g('Estado', p))); yield from foto('olho_%s_%d' % (nome, len(marca)))
            q = next((q for q in todos(PED) if g('Estado', q) == 4), None)
            if q: fim_ = q; break
            yield .05
        diz(nome, 'ligando em %.1f s' % (time.time() - t0) if fim_ else 'NINGUEM LIGOU', 'foi a mesma pessoa', fim_ == p, 'Ligando', g('Ligando'), 'procurado', g('Procurado'))
        if fim_: yield 2.6; olha(fim_, -4); yield from foto('olho_%s_liga' % nome); chama('Ameaca', o=fim_); yield .5; diz('apontou a arma: estado', g('Estado', fim_), 'Ligando', g('Ligando'))
    poe_var('Modo', False); chama('Despistou'); yield 1; p = rua9()[0]; frente9(p, 600); yield .4; chama('BotaMascara', True); t0 = time.time()
    while g('Olho', p) < .4 and time.time() - t0 < 5: olha(p, -4); yield .05
    a = g('Olho', p); vai(p.get_actor_location() - p.get_actor_forward_vector() * 2600, 100); yield 1.5; b = g('Olho', p); yield 3; diz('saiu da vista: olho %.2f -> %.2f -> %.2f' % (a, b, g('Olho', p)), 'estado', g('Estado', p))


def calibre9():
    """cada arma: a frase dita ao 190, quantas viaturas e policiais vem, e se mais alguem tenta ligar"""
    som_ = lambda q: (lambda s: s.get_name() if s else '')(q.get_components_by_class(unreal.AudioComponent)[0].get_editor_property('sound')); yield from comeca(False, None, False)
    for arma, nome in ((0, 'mascara'), (1, 'pistola'), (2, 'escopeta'), (4, 'fuzil')):
        if os.environ.get('ARMA') and nome not in os.environ['ARMA']: continue
        vai(chao(650, 136)); yield 2; p = rua9()[0]; vai(p.get_actor_location() + p.get_actor_forward_vector() * 500, 100); olha(p, -4); poe_var('Arma', arma); poe_var('Modo', True); t0 = time.time(); liga = set(); frase = ''; vs = {}; no = 0; no5 = -1; chamada = None
        while time.time() - t0 < (60 if arma < 4 else 75):
            yield .1; poe_var('Vida', 100.0); poe_var('Modo', True); l = [q for q in todos(PED) if g('Estado', q) == 4]; liga |= set(l); no = max(no, len(l))
            for q in l:
                if 'voz_liga_' in som_(q) and not frase: frase = som_(q); yield from foto('cal_' + nome)
            if g('Procurado') and not chamada: chamada = time.time() - t0
            for c in todos(CAR):
                if g('Policia', c) and g('Modo', c) == 1 and c not in vs: vs[c] = (g('Modelo', c), g('Ocupantes', c), round(time.time() - t0))
            if chamada and int(time.time() - t0) % 5 == 0 and int(time.time() - t0) != no5: no5 = int(time.time() - t0); diz('   %d s' % no5, 'procurado', g('Procurado'), 'frota', g('Frota'), 'npol', g('NPol'), 'visto ha %.0f' % (g('Agora') - g('VistoEm')), [(g('Modelo', c), g('Modo', c), round(dist(c)), round(g('Vel', c) * .036)) for c in vs])
            if chamada and time.time() - t0 - chamada > (24 if arma < 4 else 45): break
        diz(nome, 'frase', frase, '| ligaram ao todo', len(liga), 'ao mesmo tempo', no, '| chamada aos %.0f s' % (chamada or -1), '| viaturas', len(vs), list(vs.values()), '| policiais na rua', len(todos(POL)), 'calibre', g('Calibre')); yield from foto('cal_%s_pol' % nome)
        poe_var('Arma', 0); poe_var('Modo', False); chama('Despistou'); vai(chao(740, 540)); yield 6; [o.destroy_actor() for o in todos(POL)]; yield 14


def vaga9():
    """tres viaturas (fuzil): cada uma na sua vaga; na rendicao os policiais abaixam a arma e saem do caminho ate a viatura"""
    for volta_, (x, y) in enumerate(((650, 136), (740, 540))):
        if os.environ.get('LUGAR', str(volta_)) != str(volta_): continue
        if volta_ == 0 or 'LUGAR' in os.environ: yield from comeca(True, None, False)
        else: poe_var('Modo', True)
        vai(chao(x, y)); yield 2; poe_var('Arma', 4); chama('ChamaPolicia', J.get_actor_location()); t0 = time.time(); poe_var('Arma', 0); vs = set()
        while time.time() - t0 < 30:
            yield .5; poe_var('Vida', 100.0); poe_var('OrdemEm', 0.0); poe_var('Forca', 1); vs |= {c for c in todos(CAR) if g('Policia', c) and g('Modo', c) == 1}
            if len(vs) >= 3 and all(g('Modo', c) == 2 for c in vs): break
        par = [c for c in todos(CAR) if g('Policia', c) and g('Modo', c) == 2]; perto = [c for c in todos(CAR) if c not in par and dist(c) < 60 and not c.get_editor_property('hidden')]
        dd = lambda a, b: (a.get_actor_location() - b.get_actor_location()).length() / 100
        diz('lugar', volta_, 'viaturas paradas', len(par), 'em %.0f s' % (time.time() - t0), 'distancias entre elas', [round(dd(a, b), 1) for i, a in enumerate(par) for b in par[i + 1:]], 'outro carro mais perto de uma viatura', round(min([dd(a, b) for a in par for b in perto] or [99]), 1), 'policiais', len(todos(POL)))
        if par: olha(min(par, key=dist), -6); yield .6; yield from foto('vaga_%d' % volta_); m = sum((c.get_actor_location() for c in par), V0(0, 0, 0)) / len(par); v_ = foto_de(m + V0(900, 700, 900), m); yield .5; yield from foto('vaga_alto_%d' % volta_); v_()
        yield 2; chama('Responde', 1); t0 = time.time(); fase = -1; ini = J.get_actor_location()
        while time.time() - t0 < 40:
            yield .25; k = g('FasePrisao'); p = g('Policial')
            if k != fase or (k == 3 and int(time.time() * 4) % 6 == 0):
                novo = k != fase; fase = k; ps = todos(POL); fr = J.get_actor_forward_vector(); outros = [q for q in ps if q != p]
                na = [q for q in outros if 0 < (lambda d: d.x * fr.x + d.y * fr.y)(q.get_actor_location() - J.get_actor_location()) < 500 and abs((lambda d: d.x * -fr.y + d.y * fr.x)(q.get_actor_location() - J.get_actor_location())) < 90] if k == 3 else []
                diz('  %.1f s fase %d' % (time.time() - t0, k), 'poses', [g('Pose', q) for q in ps], 'na frente', len(na), 'andou %.1f m' % ((J.get_actor_location() - ini).length() / 100), 'na porta', g('NoCarroPol'), 'ate a viatura %.1f m' % (dd(J, g('Carro', p)) if p and g('Carro', p) else -1))
                if novo and k in (1, 2, 3): yield 1.2; yield from foto('rende_%d_%d' % (volta_, k))
            if k == 4: break
        yield from foto('rende_%d_fim' % volta_); yield 14; diz('solto: fase', g('FasePrisao'), 'policiais', len(todos(POL)))


def pulo10():
    """pulo com espaco: agachado parado, agachado andando, em pe; altura, animacao e onde para"""
    yield from comeca(False); vai(chao(650, 136)); yield 1; PC.set_control_rotation(unreal.Rotator(0, -8, 90)); yield .5
    for n, agachado, anda_ in (('agachado', True, False), ('agachado_andando', True, True), ('em_pe', False, False), ('correndo', False, True)):
        if g('Agachado') != agachado: yield from aperta('C'); yield .8
        a0 = math.radians(PC.get_control_rotation().yaw); d = unreal.Vector(math.cos(a0), math.sin(a0), 0); t0 = time.time()
        while anda_ and time.time() - t0 < 1.0: J.add_movement_input(d, 1.0); yield 0
        p0 = J.get_actor_location(); alto = 0; baixo = 999; fs = []; baixa('Freio'); t0 = time.time(); feitas = 0; v_ = None if anda_ else foto_de(p0 + J.get_actor_right_vector() * 330 + unreal.Vector(0, 0, 30), p0 + unreal.Vector(0, 0, 10))
        while time.time() - t0 < 1.9:
            if anda_: J.add_movement_input(d, 1.0)
            if time.time() - t0 > .15: solta('Freio')
            z = J.get_actor_location().z - p0.z; alto = max(alto, z); pe = min(osso('Bip01-L-Toe0').z, osso('Bip01-R-Toe0').z) - (J.get_actor_location().z - 90); baixo = min(baixo, pe); k = g('PuloF')
            if not fs or fs[-1][1] != k: fs.append((round(time.time() - t0, 2), k))
            if not anda_ and feitas < 6 and time.time() - t0 > (.12, .3, .5, .72, .98, 1.2)[feitas]: feitas += 1; unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO pulo_%s_%d' % (n, feitas))
            yield 0
        if v_: v_()
        p1 = J.get_actor_location(); diz(n, 'subiu %.0f cm' % alto, 'fases', fs, 'pe mais baixo %.0f' % baixo, 'andou %.0f' % math.hypot(p1.x - p0.x, p1.y - p0.y), 'continua agachado', g('Agachado'), 'folego %.0f' % g('Folego')); yield .5


def noite10():
    """porta de aco das lojas: de noite fecha com o jogador na rua, nao abre por fora, abre por dentro e fecha de novo quando ele sai; as de 24 horas ficam abertas"""
    yield from comeca(False); M = mundo(); T = 'farmacia'; ps = [c for c in todos(COI) if g('Tipo', c) == 14]; diz('portas de aco', len(ps)); vai(local(T, 0, -11)); yield 1; pt_ = min(ps, key=dist); olha(pt_, -4); diz('de dia: fechada', g('Ativo', pt_)); yield from foto('n10_dia')
    chama('PoeHora', 23.0, o=M); yield 6.5; diz('de noite, na rua: fechadas', sum(g('Ativo', c) for c in ps), 'de', len(ps)); olha(pt_, -4); yield from foto('n10_noite')
    for modo in (False, True):
        poe_var('Modo', modo); vai(local(T, 0, -5.7)); olha(pt_, -4); yield .8; diz('modo roubo', modo, 'dica', g('Dica'), 'alvo', g('TemAlvo')); yield from aperta('E'); yield .5; diz('  apertou E: fechada', g('Ativo', pt_), g('Aviso')); yield from foto('n10_fora_%d' % modo)
    poe_var('Modo', False); vai(local(T, 0, -3.8)); olha(pt_, -4); yield .8; diz('por dentro: dica', g('Dica')); yield from aperta('E'); yield 6; diz('  levantou, ele dentro: fechada', g('Ativo', pt_)); vai(local(T, 0, -11)); yield 6; diz('  saiu: fechada', g('Ativo', pt_))
    ab = []
    for l in L['locais']:
        if l['tipo'] != 'loja': continue
        c, q = math.cos(l['ang']), math.sin(l['ang']); o = lambda x, y, z: V(l['x'] + x * c - y * q, l['y'] + x * q + y * c, (l['z'] + z) * 100); h = unreal.SystemLibrary.capsule_trace_single(W, o(0, -8, 1.3), o(0, -3.6, 1.3), 34, 88, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, todos(PED) + todos(CAR), unreal.DrawDebugTrace.NONE, True)
        if not h: ab.append(l['tema'])
    diz('entradas livres de noite', len(ab), sorted(set(ab)))
    chama('PoeHora', 9.0, o=M); yield 6; diz('de manha: fechadas', sum(g('Ativo', c) for c in ps))


def nuvem10():
    """o ceu fecha antes de chover e so abre depois"""
    yield from comeca(False); M = mundo(); vai(chao(650, 136)); chama('PoeHora', 12.0, o=M); chama('PoeChuva', 0.0, o=M); PC.set_control_rotation(unreal.Rotator(0, 16, 200)); yield 2; yield from foto('nv_0'); M.set_editor_property('ProxClima', 0.0); t0 = time.time(); k = 1; caiu = None
    while time.time() - t0 < 66:
        yield 1; c, n = g('Chuva', M), g('Nublado', M)
        if caiu is None and c > .02: caiu = time.time() - t0; diz('comecou a chover aos %.0f s com o ceu %.2f fechado' % (caiu, n)); yield from foto('nv_gota')
        if k <= 4 and time.time() - t0 > (12, 24, 36, 62)[k - 1]: diz('%.0f s ceu %.2f chuva %.2f' % (time.time() - t0, n, c)); yield from foto('nv_%d' % k); k += 1
    M.set_editor_property('ProxClima', 0.0); t0 = time.time(); m = []
    while time.time() - t0 < 30: yield 5; m.append((round(g('Chuva', M), 2), round(g('Nublado', M), 2)))
    diz('parando (chuva, ceu)', m)


def recept13():
    """casa do receptador: por fora, longe das lojas, abre a porta, entra andando, vende e usa o notebook; da para chegar da rua"""
    yield from comeca(False, None, False); rs = [c for c in todos(COI) if g('Nome', c) == 'RECEPTADOR']; diz('receptadores', len(rs)); chama('Guarda', 'Colar de ouro', 900); poe_var('Modo', False); chama('PoeChuva', 0.0, o=todos('/Game/Roubo/BP_Mundo')[0]); [p.set_actor_tick_enabled(False) for p in g('Pessoas')]
    lj = [c for c in todos(COI) if g('Tipo', c) == 5 and g('Loja', c) not in (3, 0)]
    for i, c in enumerate(rs):
        d, f = c.get_actor_forward_vector(), c.get_actor_right_vector(); o = c.get_actor_location(); em = lambda x, y, z=0: o + d * (x + 3.4) * 100 + f * (y + 1.4) * 100 + unreal.Vector(0, 0, z * 100 - 115)
        diz(i, 'balcao de loja mais perto a %.0f m' % min((q.get_actor_location() - o).length() / 100 for q in lj)); vai(em(-3.5, -9.2), 130); olha(em(-3.5, -5, 1.4), 0); yield 1.2; v_ = foto_de(em(-9, -17, 5), em(0, -2, 1.2)); yield .6; yield from foto('rk%d_fora' % i); v_()
        n = unreal.NavigationSystemV1.find_path_to_location_synchronously(W, em(4.7, -10.5, -.4), em(-3.5, -8.0, -.4)); diz('  da rua ate a porta', n.is_valid() and not n.is_partial() if n else None)
        po = min((q for q in todos(COI) if g('Tipo', q) == 2), key=lambda q: (g('Centro', q) - em(-3.5, -5, 1.2)).length()); vai(em(-3.5, -6.2), 130); olha(em(-3.5, -5, 1.2), 0); yield .9; diz('  porta: dica', g('Dica')); yield from aperta('E'); yield 1.2; diz('  aberta', g('Aberta', po)); t0 = time.time()
        while time.time() - t0 < 2.2: J.add_movement_input(f, 1.0); yield 0
        r = J.get_actor_location() - o; diz('  entrou: x %.1f y %.1f' % ((r.x * d.x + r.y * d.y) / 100 - 3.4, (r.x * f.x + r.y * f.y) / 100 - 1.4)); olha(em(-3.4, -.55, 1.4), -4); yield 1; estado('dentro'); yield from foto('rk%d_dentro' % i)
        yield from aperta('E'); yield .5; diz('  tela', g('Tela'), g('Titulo'), list(g('Linhas'))[:3]); chama('MudaTela', 1); yield .3
        vai(em(-5.7, -2.4), 110); olha(em(-5.7, -1.4, .9), -20); yield .8; diz('  notebook: dica', g('Dica')); v_ = foto_de(em(1.8, -4.3, 2.4), em(-4.2, -.2, 1.0)); yield .6; yield from foto('rk%d_sala' % i); v_()


def vende13():
    """tela do receptador: mostra a mochila, escolhe duas coisas, VENDER vende so elas; vender tudo limpa a mochila; o porta-malas do lado nao entra; pendrive com dados fica"""
    yield from comeca(False, None, False); c = [c for c in todos(COI) if g('Nome', c) == 'RECEPTADOR'][0]; o = c.get_actor_location(); vai(o - c.get_actor_right_vector() * 100, 0); olha(o, -4); poe_var('Mochila', 45); [chama('Guarda', n, v) for n, v in (('Colar de ouro', 900), ('Celular', 610), ('Celular', 540), ('Notebook', 1200), ('TV', 900), ('Relógio', 350), ('Anel', 700), ('Pulseira de ouro', 1500), ('Mala', 700), ('Furadeira da vitrine', 500), ('Pendrive com dados', 3000), ('Colar de perolas', 2100))]
    ca = [q for q in todos(CAR) if g('Origem', q)][0]; poe_var('TemBau', True); poe_var('BauCarro', ca); ca.set_actor_location(o + unreal.Vector(900, 900, 0), False, True); poe_var('BauNome', ['TV']); poe_var('BauValor', [5000]); yield .8
    yield from aperta('E'); yield .6; diz('tela', g('Tela'), g('Titulo'), 'tudo vale', g('Multa'), 'coisas', len(g('ItNome')), 'sem o porta-malas', g('Multa') == sum(v for n, v in zip(g('ItNome'), g('ItValor')) if n != 'Pendrive com dados')); yield from foto('ve_abre'); H = J.get_controller().get_hud(); d0 = g('Dinheiro')
    X, Y, E_, RX, RY, RG = (g(n, H) for n in ('X', 'Y', 'E', 'RcX', 'RcY', 'RcG')); diz('tamanho', X, Y, 'painel', RX, RY, RG)
    def clica(x, y): chama('FingeMouse', RX + E_ * x, RY + E_ * y, o=H); yield .15; yield from aperta('Tiro', .05); yield .25
    for k in (1, 7): yield from clica(30 + 78.75 * (k % 9) + 35, 322 + 78.75 * (k // 9) + 35)
    diz('escolhidos', [n for n, s in zip(g('ItNome'), g('VSel')) if s], 'soma', g('VSoma')); yield from foto('ve_escolhe'); k = 10; yield from clica(30 + 78.75 * (k % 9) + 35, 322 + 78.75 * (k // 9) + 35); diz('pendrive escolhido?', g('VSel')[10]); yield from clica(380, 411 + RG); diz('vendeu escolhidos: dinheiro', d0, '->', g('Dinheiro'), 'restam', len(g('ItNome')), 'tela', g('Tela'))
    chama('FingeMouse', RX + E_ * 300, RY + E_ * 240, o=H); yield .2; yield from foto('ve_tudo'); d1, m = g('Dinheiro'), g('Multa'); RY = g('RcY', H); yield from clica(300, 240); diz('vendeu tudo:', d1, '+', m, '->', g('Dinheiro'), 'sobrou', list(g('ItNome')), 'porta-malas', list(g('BauNome'))); yield from foto('ve_vazio'); poe_var('Idioma', 1); yield .4; yield from foto('ve_ingles'); poe_var('Idioma', 0); yield from aperta('Esc'); yield .3; diz('Esc: tela', g('Tela'))


def falas13():
    """voz de quem nao esta em cena: de noite, em loja fechada, ninguem escondido fala, mesmo com o jogador encostando; de dia a conversa so sai de dupla visivel"""
    yield from comeca(False); MU = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeChuva', 0.0, o=MU); PE = list(g('Pessoas')); toca = lambda p: g('Voz', p).get_editor_property('sound') is not None; cala = lambda: [g('Voz', p).set_sound(None) for p in PE]; mudo = lambda p: g('Estado', p) == 12 or p.get_editor_property('hidden')
    chama('PoeHora', 23.0, o=MU); poe_var('Modo', False); cs = [p for p in PE if g('Fixo', p) and g('Fecha', p)]; vai(cs[0].get_actor_location() + unreal.Vector(30000, 0, 0), 9000); yield 8
    es = [p for p in cs if g('Estado', p) == 12]; diz('atendentes', len(cs), 'escondidos de noite', len(es)); fant = 0; n = 0; cala()
    for p in es[:14]:
        vai(p.get_actor_location(), 95); poe_var('Sujo', True); t0 = time.time()
        while time.time() - t0 < 1.8: J.add_movement_input(p.get_actor_forward_vector(), 1.0); n += 1; fant += any(toca(q) and mudo(q) for q in PE if (q.get_actor_location() - J.get_actor_location()).length() < 1600); yield .1
        chama('Fala', g('SomMedo', p), o=p); yield 0; fant += toca(p) and g('Estado', p) == 12
    diz('noite: amostras', n, 'voz de gente escondida', fant); poe_var('Sujo', False); chama('PoeHora', 12.0, o=MU); yield 1; ouviu = tap = 0; visto = set(); cala(); du = [p for p in PE if g('Fixo', p) and not mudo(p) and any(q != p and not mudo(q) and g('Estado', q) in (1, 10) and 0 < (v := q.get_actor_location() - p.get_actor_location()).length() < 230 and p.get_actor_forward_vector().dot(v.normal()) > .4 and q.get_actor_forward_vector().dot(v.normal()) < -.4 for q in PE) and len(g('SonsPapo', p))]; diz('de frente um para o outro, de dia', len(du))
    for p in du[:12]:
        q0 = p.get_actor_location(); vai(q0 + p.get_actor_right_vector() * 220 + p.get_actor_forward_vector() * 70, 95); poe_var('ProxPapo', 0.0); poe_var('FalaAte', 0.0); t0 = time.time()
        while time.time() - t0 < 4:
            for q in PE:
                if toca(q) and q not in visto and (q.get_actor_location() - J.get_actor_location()).length() < 1200:
                    visto.add(q); ouviu += 1; h = unreal.SystemLibrary.line_trace_single(W, q.get_actor_location() + unreal.Vector(0, 0, 160), J.get_actor_location() + unreal.Vector(0, 0, 55), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J, q], unreal.DrawDebugTrace.NONE, True); tap += h is not None; mudo(q) and diz('  FANTASMA', q.get_actor_label())
            yield .1
    diz('dia: falas ouvidas', ouviu, 'atras de parede', tap)


CAB_ = json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/modelos/pronto/cabelos.json'))


def cabeca10():
    """todos os carros do mapa: folga entre o alto da cabeca e a lataria (positivo = dentro), motorista e carona, e o jogador ao volante dos carros roubaveis; foto dos piores"""
    yield from comeca(True); R_ = {}; IT = unreal.MathLibrary.inverse_transform_location
    TE = json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/modelos/pronto/tetos.json'))
    def folga(c, M):
        h = IT(c.get_actor_transform(), M.get_socket_location('Bip01-Head')); e_ = M.get_editor_property('relative_scale3d').z; tt = TE[g('Modelo', c)]; v = [100 * w for k, w in tt.items() if abs(int(k) * 10 - h.x) <= 11]; return (min(v) if v else 999) - h.z - CAB_.get(M.get_skeletal_mesh_asset().get_name(), 24) * e_, h
    def ve(c, qual):
        for n in ('Motorista', 'Carona'):
            M = g(n, c)
            if not M.is_visible() or not M.get_skeletal_mesh_asset(): continue
            fo, h = folga(c, M); k = (g('Modelo', c), qual + n[0]); v = R_.setdefault(k, []); v.append((round(fo), M.get_skeletal_mesh_asset().get_name(), [round(x) for x in h.to_tuple()], round(M.get_editor_property('relative_scale3d').z, 2), c))
    for i, c in enumerate(todos(CAR)):
        if not g('Origem', c): c.set_actor_tick_enabled(False); ve(c, 't')
        if i % 25 == 0: yield 0
    q = chao(710, 132)
    for c in [x for x in todos(CAR) if g('Origem', x)]:
        chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); chama('EntraCarro', c); yield .5; ve(c, 'j'); d, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); b = c.get_actor_location() + unreal.Vector(0, 0, 110); v_ = foto_de(b - r * 300 + d * 160 + unreal.Vector(0, 0, 90), b); yield .1; yield from foto('kj_' + g('Modelo', c)); v_(); chama('SaiCarro'); chama('Guarda', o=c); yield .2
    for k, v in sorted(R_.items()): v.sort(key=lambda x: x[0]); diz(k[0], k[1], 'n', len(v), 'folga pior', v[0][:4], 'melhor', v[-1][0])
    for k, v in sorted(R_.items()):
        if k[1][0] == 'j': continue
        c = v[0][4]; d, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); b = c.get_actor_location() + unreal.Vector(0, 0, 110); l = -1 if k[1][1] == 'M' else 1; v_ = foto_de(b + r * 280 * l + d * 160 + unreal.Vector(0, 0, 90), b); yield .06; yield from foto('kt_%s_%s' % k); v_()


def carros16():
    """todos os carros do mapa, de dia e de noite: motorista no banco (lado esquerdo) e com a cabeca abaixo do teto, farol na frente, lanterna atras, rodas em pe"""
    yield from comeca(True); IT = unreal.MathLibrary.inverse_transform_location; TE = json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/modelos/pronto/tetos.json')); mu = todos('/Game/Roubo/BP_Mundo')[0]
    for hora in (12.0, 23.0):
        chama('PoeHora', hora, o=mu); yield 6; ruim = {}; n = 0
        for i, c in enumerate(todos(CAR)):
            if i % 30 == 0: yield 0
            if g('Modo', c) > 2: continue
            n += 1; m = str(g('Modelo', c)); M = g('Motorista', c); tc = c.get_actor_transform(); e = []
            if M.is_visible() and M.get_skeletal_mesh_asset():
                h = IT(tc, M.get_socket_location('Bip01-Head')); esc = M.get_editor_property('relative_scale3d').z; tt = min([100 * w for k, w in TE[m].items() if abs(int(k) * 10 - h.x) <= 11] or [999])
                if h.y > -20: e.append('motorista y %.0f' % h.y)
                hz = h.z + CAB_.get(M.get_skeletal_mesh_asset().get_name(), 24) * esc; hz > tt and e.append('cabeca %.0f teto %.0f' % (hz, tt))
            for k, s_ in (('Farol', 1), ('Fa1', 1), ('La1', -1)):
                p = g(k, c).get_editor_property('relative_location')
                if p.x * s_ < 100 or p.z < 40: e.append('%s em %s' % (k, [round(x) for x in p.to_tuple()]))
            for k in range(1, 5):
                R_ = g('Roda%d' % k, c); up = R_.get_right_vector(); a = up.dot(c.get_actor_up_vector())
                if abs(a) > .03: e.append('Roda%d inclinada %.0f' % (k, math.degrees(math.asin(a))))
                if k in (1, 3) and abs(up.dot(c.get_actor_forward_vector())) > .03: e.append('Roda%d virada' % k)
            if e: ruim.setdefault((m, ' ; '.join(e)), []).append((c.get_name(), g('Modo', c), round(g('EscM', c), 2)))
        diz('hora', hora, 'carros', n, 'com defeito', sum(map(len, ruim.values())))
        for k, v in sorted(ruim.items(), key=lambda x: -len(x[1]))[:25]: diz('  ', len(v), k[0], k[1], v[0])

def parede16():
    """tudo que se rouba: da rua (sem teto) nada debaixo de teto pode ser alcancado; por dentro cada coisa precisa ter pelo menos um lugar de onde se alcanca"""
    yield from comeca(True); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE; U3 = unreal.Vector; linha = lambda a, b: unreal.SystemLibrary.line_trace_single(W, a, b, TT, False, [J], ND, True)
    fora, sem, n, tot = {}, [], 0, 0; J.set_actor_enable_collision(False)
    for i, c in enumerate(todos(COI)):
        tp = g('Tipo', c)
        if tp in (2, 4, 6, 8, 14, 15, 17) or not g('Ativo', c) or not (g('SoRoubo', c) or tp in (1, 3, 5, 18, 22)): continue
        p = g('Centro', c); al = min(230, g('Alcance', c)); coberto = bool(linha(p + U3(0, 0, 40), p + U3(0, 0, 1500))); n += 1; ok = 0; rua = 0
        for R_ in (70, 120, 170, 210):
            if R_ > al: continue
            for k in range(12):
                a = k * math.pi / 6; q = p + U3(R_ * math.cos(a), R_ * math.sin(a), 0); h = linha(q + U3(0, 0, 60), q - U3(0, 0, 330))
                if not h: continue
                z = h.to_tuple()[4].z; pe = U3(q.x, q.y, z + 95)
                if (pe - p).length() > al or abs(z + 95 - p.z) > 150: continue
                if unreal.SystemLibrary.sphere_trace_single(W, pe, pe + U3(0, 0, 1), 28, TT, False, [J], ND, True): continue
                J.set_actor_location(pe, False, True); J.set_actor_rotation(unreal.Rotator(0, 0, math.degrees(a) + 180), True); v = chama('Alcanca', c); aberto = not linha(pe, pe + U3(0, 0, 1500)); tot += 1
                if v and not aberto: ok += 1
                if v and aberto and coberto: rua += 1
        if rua: fora.setdefault((tp, g('Nome', c)), []).append((c.get_name(), rua))
        if not ok and coberto: sem.append((tp, g('Nome', c), c.get_name()))
        if i % 12 == 0: yield 0
    J.set_actor_enable_collision(True); diz('coisas', n, 'lugares testados', tot, 'alcancadas da rua', sum(map(len, fora.values())), 'sem lugar nenhum por dentro', len(sem))
    for k, v in list(fora.items())[:20]: diz('  da rua', k, len(v), v[:3])
    from collections import Counter
    for k, v in Counter((a, b) for a, b, _ in sem).most_common(20): diz('  sem lugar', k, v, [x[2] for x in sem if x[:2] == k][:3])


def lado15(n, w=430):
    p = J.get_actor_location(); v_ = foto_de(p + J.get_actor_right_vector() * w + J.get_actor_forward_vector() * 90 + unreal.Vector(0, 0, 40), p); yield .05; yield from foto(n); v_()


ANDANDO_ = [None]
def segue(lado=None):
    """anda sem parar (0 para a frente da camera, 1 para a direita) enquanto o teste faz outra coisa; sem nada, para"""
    if ANDANDO_[0]: unreal.unregister_slate_pre_tick_callback(ANDANDO_[0]); ANDANDO_[0] = None
    if lado is None: return
    def passo(dt):
        a = math.radians(PC.get_control_rotation().yaw + 90 * lado); J.add_movement_input(unreal.Vector(math.cos(a), math.sin(a), 0), 1.0)
    ANDANDO_[0] = unreal.register_slate_pre_tick_callback(passo)


def para22():
    """correr/andar e soltar a tecla: quanto o corpo ainda anda, por quanto tempo, e quanto os pes escorregam no chao enquanto isso"""
    yield from comeca(True, None); quieto17(); vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield 1
    A_ = lambda: J.get_component_by_class(unreal.SkeletalMeshComponent).get_anim_instance()
    def le(k):
        for q in (k, 'b' + k):
            try: return A_().get_editor_property(q)
            except Exception: pass
        return None
    def solta_(nome, corre):
        vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -10, 0)); yield .4
        if corre: baixa('SHIFT')
        segue(0); yield 2.6; v0 = J.get_velocity().length(); segue()
        if corre: solta('SHIFT')
        p0 = J.get_actor_location(); t0 = unreal.SystemLibrary.get_game_time_in_seconds(W); L = []; u = None
        while True:
            p = J.get_actor_location(); a = unreal.SystemLibrary.get_game_time_in_seconds(W) - t0; q = [osso('Bip01-%s-Foot' % l) for l in 'LR']; v = J.get_velocity().length()
            if u is None or a > u[0]:
                L.append((a, v, math.hypot(p.x - p0.x, p.y - p0.y), min(math.hypot((x - y).x, (x - y).y) for x, y in zip(q, u[1])) if u else 0.0, le('ShouldMove'))); u = (a, q)
            if a > 1.2: break
            yield 0
        fim = next((x[0] for x in L if x[1] < 5), None); mexe = [x for x in L if x[4] is False]; diz('%-14s soltou a %.0f cm/s: anda mais %.0f cm em %.2f s; os dois pes arrastam %.0f cm; pose de parado comeca aos %s s; quadros %d' % (nome, v0, L[-1][2], fim or -1, sum(x[3] for x in L), round(mexe[0][0], 2) if mexe else None, len(L)))
        confere17(nome + ': para em ate 60 cm e 0,3 s', L[-1][2] <= 60 and fim is not None and fim <= .3, True); confere17(nome + ': pes arrastam ate 40 cm', sum(x[3] for x in L) <= 40, True)
        for x in L[::max(1, len(L) // 14)]: diz('   %.2f s vel %.0f andou %.0f pes %.1f move %s' % x)
    yield from solta_('correndo', True); yield from solta_('andando', False)
    for a, k in ((1, 'pistola'), (4, 'fuzil')): yield from pega_arma(a); yield .6; yield from solta_('corre ' + k, True)
    chama('TrocaArma', 0); yield .4; baixa('SHIFT'); vai(chao(650, 136)); segue(0); yield 2.4; segue(); solta('SHIFT')
    for i in range(3): yield from lado15('p22_%d' % i); yield .03

def placa22():
    """o que e a placa de concreto torta perto do muro (712,116)"""
    yield from comeca(False, None, False); quieto17(); vai(chao(712, 116)); yield 1; o = J.get_actor_location(); perto_ = []
    for a in G.get_all_actors_of_class(W, unreal.StaticMeshActor):
        c, e = a.get_actor_bounds(False); d = math.hypot(max(0, abs(c.x - o.x) - e.x), max(0, abs(c.y - o.y) - e.y)); m = a.static_mesh_component.static_mesh
        if d < 700 and m: perto_.append((round(d), a.get_actor_label(), m.get_name(), [round(v / 100, 1) for v in (e.x * 2, e.y * 2, e.z * 2)]))
    for x in sorted(perto_)[:30]: diz(x)
    vistos = set()
    for i in range(-12, 13):
        for j in range(-12, 13):
            p = unreal.Vector(o.x + i * 60, o.y + j * 60, o.z + 400); r = unreal.SystemLibrary.line_trace_single(W, p, p - unreal.Vector(0, 0, 900), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [J], unreal.DrawDebugTrace.NONE, True)
            if r: h = r.to_tuple(); vistos.add((h[9].get_actor_label() if h[9] else '?', str(h[10].get_name()) if h[10] else '?'))
    diz('pisos por perto', sorted(vistos))
    for k, (dx, dy) in enumerate(((0, 0), (500, 500), (-500, 500), (500, -500))): v_ = foto_de(o + unreal.Vector(dx, dy, 350), o + unreal.Vector(0, 0, -60)) if k else foto_de(o + unreal.Vector(10, 0, 1500), o); yield .2; yield from foto('pl22_%d' % k); v_()

def rampas23():
    """rampas dos becos: vao entre a rampa e o chao na ponta; desce e sobe andando as que foram refeitas; fotos"""
    yield from comeca(False, None, False); quieto17(); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ML_ = unreal.MathLibrary; B = [a for a in G.get_all_actors_of_class(W, unreal.StaticMeshActor) if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name().startswith('SM_beco')]; confere17('becos', len(B) > 30, True); ruins = []
    def pisa(p, ig):
        r = unreal.SystemLibrary.line_trace_single(W, p + unreal.Vector(0, 0, 150), p - unreal.Vector(0, 0, 450), TT, True, ig, unreal.DrawDebugTrace.NONE, True); h = r.to_tuple() if r else None; return (h[4].z, h[9].get_actor_label() if h[9] else '?') if h else (None, None)
    for a in B:
        t = a.get_actor_transform()
        for q in (-1, 1):
            u = ML_.normal(ML_.transform_direction(t, unreal.Vector(q, 0, 0)))
            for y in (1160, 1400, 1640):
                p0 = ML_.transform_location(t, unreal.Vector(q * 895, y, 0)); ant = None; fim = None
                for i in range(2, 40):
                    p = p0 + u * (25 * i); z, n = pisa(p, [J])
                    if z is None: break
                    if n == a.get_actor_label(): ant = z
                    else: fim = (z, n); break
                if ant is not None and fim and ant - fim[0] > 25: ruins.append((a.get_actor_label(), q, y, 'degrau de %d cm' % (ant - fim[0]), fim[1]))
        yield 0
    confere17('degrau no fim da rampa', ruins, []); k = 0
    for a in B:
        if a.static_mesh_component.static_mesh.get_name() == 'SM_beco': continue
        t = a.get_actor_transform()
        for q in (-1, 1):
            u = ML_.normal(ML_.transform_direction(t, unreal.Vector(q, 0, 0))); s = ML_.transform_location(t, unreal.Vector(q * 700, 1400, 100)); vai(s); g_ = math.degrees(math.atan2(u.y, u.x)); PC.set_control_rotation(unreal.Rotator(0, -10, g_)); yield .4; yield from anda(4.2); p = J.get_actor_location(); d1 = (p - s).dot(u)
            PC.set_control_rotation(unreal.Rotator(0, -10, g_ + 180)); yield .3; yield from anda(4.6); d2 = (J.get_actor_location() - s).dot(u); confere17('%s lado %d desce e sobe' % (a.get_actor_label(), q), d1 > 480 and d2 < d1 - 480, True); diz('  desceu ate', round(d1), 'altura', round(p.z - s.z), 'voltou a', round(d2), 'altura', round(J.get_actor_location().z - s.z))
            m_ = ML_.transform_location(t, unreal.Vector(q * 1150, 1400, -60)); l_ = ML_.normal(ML_.transform_direction(t, unreal.Vector(0, -1, 0))); v_ = foto_de(m_ + u * 180 + l_ * 520 + unreal.Vector(0, 0, 260), m_ + unreal.Vector(0, 0, -40)); yield .3; yield from foto('r23_%d' % k); v_(); k += 1


def ceu24():
    """varre a cidade: pecas pequenas paradas no ar, sem nada encostado nem embaixo; fotos das primeiras"""
    yield from comeca(False, None, False); quieto17(); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NO = unreal.DrawDebugTrace.NONE; L_ = []; cont = 0; t0 = time.time()
    tr = lambda a, b, ig: unreal.SystemLibrary.line_trace_single(W, a, b, TT, True, ig, NO, True)
    def solta(c, e, dono, nome, ig):
        fundo = unreal.Vector(c.x, c.y, c.z - e.z); h = tr(c, c - unreal.Vector(0, 0, 60000), ig)
        alt = (fundo.z - h.to_tuple()[4].z) / 100 if h else 999.0
        if alt < 2.5: return
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0)):
            q = unreal.Vector(d[0] * (e.x + 90), d[1] * (e.y + 90), d[2] * (e.z + 90))
            if tr(c, c + q, ig) or tr(c + q, c, ig): return
        L_.append((nome, dono.get_actor_label(), [round(c.x), round(c.y), round(c.z)], [round(v / 50, 1) for v in (e.x, e.y, e.z)], round(alt, 1)))
    for a in G.get_all_actors_of_class(W, unreal.Actor):
        if a == J or isinstance(a, unreal.Pawn): continue
        for k in a.get_components_by_class(unreal.StaticMeshComponent):
            m = k.static_mesh
            if not m or not k.is_visible() or a.get_editor_property('hidden'): continue
            if isinstance(k, unreal.InstancedStaticMeshComponent):
                b = m.get_bounds(); e0 = b.box_extent
                if max(e0.x, e0.y, e0.z) > 500: continue
                for i in range(k.get_instance_count()):
                    x = k.get_instance_transform(i, True); x = x[-1] if isinstance(x, tuple) else x
                    if x: s_ = x.scale3d; solta(unreal.MathLibrary.transform_location(x, b.origin), unreal.Vector(e0.x * s_.x, e0.y * s_.y, e0.z * s_.z), a, m.get_name(), [J, a]); cont += 1
            else:
                o, e, _ = unreal.SystemLibrary.get_component_bounds(k)
                if max(e.x, e.y, e.z) > 500: continue
                solta(o, e, a, m.get_name(), [J, a]); cont += 1
            if cont % 150 == 0: yield 0
    diz('pecas olhadas', cont, 'em %.0f s' % (time.time() - t0), 'no ar', len(L_)); por = {}
    for x in L_: por.setdefault(x[0], []).append(x)
    for k, v in sorted(por.items(), key=lambda q: -len(q[1])): diz(k, len(v), v[:6])
    n = 0
    for k, v in list(por.items())[:8]:
        c = unreal.Vector(*v[0][2]); v_ = foto_de(c + unreal.Vector(500, 500, -250), c); yield 1.2; yield from foto('ceu_%d' % n); v_(); n += 1

def alto24():
    """interiores guardados a 600 m: nada deles aparece visto da rua. Fotos antes (_com) e depois (_sem) de tres pontos"""
    yield from comeca(False, None, False); quieto17(); poe_var('Modo', False); ks = [k for a in G.get_all_actors_of_class(W, unreal.Actor) if a.get_actor_location().z > 30000 for k in a.get_components_by_class(unreal.MeshComponent) if k.is_visible()]
    ruim = [(k.get_owner().get_actor_label(), k.get_name(), k.get_editor_property('ld_max_draw_distance')) for k in ks if not 0 < k.get_editor_property('ld_max_draw_distance') <= 20000]; confere17('tudo no alto some de longe', (len(ks) > 10, ruim[:6]), (True, []))
    alvo = g('InP')[2]
    for i, (x, y) in enumerate(((-45000, 0), (0, 38000), (30000, -25000))):
        p = unreal.Vector(x, y, 4000); v = foto_de(p, alvo)
        for k in ks: k.set_cull_distance(0)
        yield 1.0; yield from foto('alto_%d_com' % i)
        for k in ks: k.set_cull_distance(15000)
        yield 1.0; yield from foto('alto_%d_sem' % i); v()

def mapa24():
    """casas compradas viram casinha no mapa grande e no pequeno; as outras nao"""
    yield from rua17b(); cs = ims22(); poe_var('ImTem', [False] * 34); chama('MudaTela', 7); yield .6; yield from foto('c24_antes'); chama('MudaTela', 1)
    T = [False] * 34; T[0] = T[10] = T[20] = True; poe_var('ImTem', T); chama('AplicaIm'); chama('MudaTela', 7); yield .6; yield from foto('c24_depois'); chama('MudaTela', 1)
    for i in (0, 10, 20): J.set_actor_location(g('Pe', cs[i]) + unreal.Vector(0, 0, 100), False, True); yield .6; yield from foto('c24_mini%d' % i)
    vai22(0); yield .8; yield from foto('c24_dentro'); chama('SaiDeCasa'); yield .4; poe_var('ImTem', [False] * 34); chama('AplicaIm')


def bau24():
    """armario e bau: cada coisa ocupa os seus espacos; cheio nao aceita; volta para a mochila"""
    yield from rua17b(); o = J.get_actor_location(); poe_var('Mochila', 45); poe_var('ItNome', []); poe_var('ItValor', [])
    for id, cabe, nome in ((38, 45, 'armario'), (39, 30, 'bau')):
        chama('CriaMovel', id, o + unreal.Vector(150, 0, -90), 0.0); m = list(g('Moveis'))[-1]; poe_var('AlvoCoisa', m); chama('AbreMovel'); yield .3; confere17(nome + ' abriu', (g('Tela'), g('BauCabe'), g('UsadoBau')), (10, cabe, 0)); soma = 0
        for n, v, t_ in (('TV', 900, 6), ('Escopeta da vitrine', 500, 3), ('Pistola da vitrine', 400, 3), ('Mala', 300, 4), ('Notebook', 700, 2), ('Colar de ouro', 900, 1)):
            chama('Guarda', n, v); i = len(g('ItNome')) - 1; chama('Clica', i); soma += t_; confere17('%s: %s ocupa %d' % (nome, n, t_), (g('UsadoBau'), len(g('ItNome'))), (soma, 0))
        T = list(g('Tem')); T[1] = T[3] = True; poe_var('Tem', T); chama('Conta')
        for id2 in (5, 7): chama('PassaP', id2); soma += 3; confere17('%s: arma %d ocupa 3' % (nome, id2), (g('UsadoBau'), g('Tem')[id2 - 4]), (soma, False))
        p = list(g('BaP')); confere17('tudo tem lugar', -1 in p, False); yield .3; yield from foto('b24_' + nome)
        q = list(g('BauNome')).index('TV'); u0 = g('Usado'); chama('Clica', 100 + q); confere17('TV volta: 6 na mochila', (g('Usado') - u0, g('UsadoBau')), (6, soma - 6)); chama('Clica', len(g('ItNome')) - 1)
        k = 0
        while k < 12 and chama('NoBau', 'TV', 900): k += 1
        confere17(nome + ' cheio nao passa do limite', (g('UsadoBau') <= cabe, chama('NoBau', 'TV', 900), -1 in list(g('BaP'))), (True, False, False)); diz('  TVs a mais', k, 'usado', g('UsadoBau'), 'de', cabe); yield from foto('b24_%s_cheio' % nome)
        chama('FechaMovel'); chama('MudaTela', 1); yield .3; confere17(nome + ' guardou', len(m.get_editor_property('ItNomes')) >= 8, True)


def furto24():
    """em pe da tao certo quanto agachado: 12 pessoas em cada jeito"""
    yield from rua17b(); R = {}
    for agacha in (False, True):
        certo = visto = tent = 0
        for p in [q for q in rua9() if chama('DaParaFurtar', o=q)][:12]:
            if not chama('DaParaFurtar', o=p): continue
            tent += 1; limpa17b(); n = len(g('ItNomes', p)); yield from segura17b(p, 8, 1.0, agacha)
            certo += len(g('ItNomes', p)) < n; visto += g('Estado', p) == 17
        R[agacha] = (certo, visto, tent); diz('tentou', tent, 'agachado' if agacha else 'em pe', 'certo', certo, 'percebido', visto)
    confere17('em pe quase sempre da certo', R[False][2] >= 5 and R[False][0] >= .7 * R[False][2], True)
    p = rua9()[0]; limpa17b(); atras17b(p); yield .4; yield from foto('f24_dica')

def bancos25():
    """pessoas vao sentar sozinhas, ficam sentadas e levantam; da para furtar por tras; susto tira do banco"""
    yield from comeca(False, None, False); poe_var('Modo', False); A = list(g('AsP')); F = list(g('AsF')); confere17('lugares no mapa', len(A) > 60, True); diz('lugares', len(A))
    R_ = [a.get_component_by_class(unreal.SplineComponent) for a in G.get_all_actors_with_tag(W, 'RotaPedestre')]; WS = unreal.SplineCoordinateSpace.WORLD
    perto_ = lambda q: min((s.find_location_closest_to_world_location(q, WS) - q).length() for s in R_); ds = sorted(range(len(A)), key=lambda k: perto_(A[k])); vistos = {}; fez = 0
    for k in ds[:40:8]:
        q, f = A[k], F[k]; J.set_actor_location(q + f * 900 + unreal.Vector(0, 0, 120), False, True); yield 1.0; ps = [p for p in g('Pessoas') if g('Estado', p) < 2 and not g('Interno', p) and not g('Fixo', p) and not g('Pm', p)]
        p = min(ps, key=lambda p: (p.get_actor_location() - q).length()); s = min(R_, key=lambda s: (s.find_location_closest_to_world_location(q, WS) - q).length()); chama('PegaCurva', s.get_owner(), o=p); d = s.get_distance_along_spline_at_location(q, WS); p.set_editor_property('Dist', max(0, d - 350)); c = s.get_location_at_distance_along_spline(max(0, d - 350), WS); p.set_actor_location(c, False, True); p.set_editor_property('Estado', 0); yield .3
        chama('QuerSentar', o=p); e0 = g('Estado', p); t0 = time.time(); L_ = []; cam = foto_de(q + f * 330 + unreal.Vector(-f.y * 180, f.x * 180, 150), q + unreal.Vector(0, 0, 60))
        while time.time() - t0 < 24 and g('Estado', p) == 19 and g('AsE', p) < 3:
            e = g('AsE', p)
            if e not in L_: L_.append(e); vistos[(k, e)] = time.time() - t0
            if e == 2 and fez < 2 and g('T', p) < .6: yield from foto('s25_%d_meio' % fez)
            yield .05
        diz('lugar', k, 'comecou', e0, 'passou por', L_, 'chegou em %.0f s' % (time.time() - t0), 'estado', g('Estado', p), g('AsE', p)); sentou = g('Estado', p) == 19 and g('AsE', p) == 3
        if sentou:
            yield .5; yield from foto('s25_%d_sentada' % fez); co = p.get_component_by_class(unreal.SkeletalMeshComponent); z = co.get_socket_location('Bip01-Pelvis').z - q.z; diz('  quadril a %.0f cm do chao, pes a %.0f' % (z, co.get_socket_location('Bip01-L-Foot').z - q.z))
            if fez == 0: p.set_editor_property('T', -1.0); yield .7; yield from foto('s25_levanta'); yield 1.6; confere17('levantou e voltou a andar', g('Estado', p) in (0, 1), True); yield 1; yield from foto('s25_andou')
            if fez == 1: confere17('da para furtar sentada', chama('DaParaFurtar', o=p), True); chama('Foge', True, o=p); yield 1.2; confere17('susto: saiu correndo', g('Estado', p), 3); yield from foto('s25_susto')
            fez += 1
        cam()
    confere17('sentaram', fez >= 3, True); [p.set_editor_property('ProxSenta', 0.0) for p in g('Pessoas')]; tot = set(); t0 = time.time(); J.set_actor_location(A[ds[0]] + F[ds[0]] * 700 + unreal.Vector(0, 0, 120), False, True)
    while time.time() - t0 < 45: tot |= {p.get_name() for p in g('Pessoas') if g('Estado', p) == 19}; yield .5
    diz('sozinhas em 45 s, quiseram sentar', len(tot))


def busca25():
    """furto e assalto: a vitima fica parada e o jogador chega perto e procura nos bolsos"""
    yield from rua17b(); m = lambda: J.get_component_by_class(unreal.SkeletalMeshComponent); foi = 0; plano = lambda a, b: math.hypot(a.x - b.x, a.y - b.y)
    for p in rua9()[:12]:
        if foi == 2: break
        limpa17b()
        if g('Estado', p) > 1 or not chama('DaParaFurtar', o=p): continue
        atras17b(p, 2.0, False); yield .3; baixa('Furta'); yield .1
        if not g('FtAtivo'): solta('Furta'); continue
        a = p.get_actor_location(); f = p.get_actor_forward_vector(); k = unreal.Vector(-f.y, f.x, 0); cam = foto_de(a + k * 330 + unreal.Vector(0, 0, 130), a + unreal.Vector(0, 0, 95)); yield 1.4
        b = p.get_actor_location(); diz('vitima andou %.0f cm' % plano(a, b), 'jogador a %.0f cm' % plano(J.get_actor_location(), b), 'procura', g('Revistando'), g('MvI')); confere17('vitima parada', plano(a, b) < 12, True); confere17('jogador encostou', plano(J.get_actor_location(), b) < 125, True); confere17('procurando', g('Revistando'), True)
        yield from foto('b25_furto_%d' % foi); yield 2.5; solta('Furta'); yield .3; cam(); confere17('acabou e soltou', (g('Revistando'), G.is_move_input_ignored() if hasattr(G, 'is_move_input_ignored') else False), (False, False)); foi += 1; a = J.get_actor_location(); d = J.get_actor_forward_vector() * -1; t0 = time.time()
        while time.time() - t0 < 1.0: J.add_movement_input(d, 1.0); yield 0
        confere17('depois do furto volta a andar', plano(a, J.get_actor_location()) > 60, True)
    confere17('furtos vistos', foi, 2); p = next(q for q in rua9() if g('Estado', q) < 2 and chama('DaParaAssaltar', o=q)); limpa17b(); poe_var('Modo', True); perto(p, 2.0); poe_var('AlvoPessoa', p); chama('Aborda'); yield .3
    a = p.get_actor_location(); f = p.get_actor_forward_vector(); cam = foto_de(a + unreal.Vector(-f.y, f.x, 0) * 330 + unreal.Vector(0, 0, 130), a + unreal.Vector(0, 0, 95)); yield 1.4; b = p.get_actor_location()
    diz('assalto: vitima', g('Estado', p), 'andou %.0f' % plano(a, b), 'jogador a %.0f' % plano(J.get_actor_location(), b)); confere17('assalto: vitima parada e jogador procurando', (plano(a, b) < 12, g('Revistando')), (True, True)); yield from foto('b25_assalto'); yield 1.4; confere17('abriu a mochila dela', g('Tela'), 4); yield from foto('b25_mochila')
    chama('MudaTela', 1); yield .4; confere17('fechou: volta ao normal', (g('Revistando'), g('MvI')), (False, -1)); cam(); a = J.get_actor_location(); d = J.get_actor_forward_vector() * -1; t0 = time.time()
    while time.time() - t0 < 1.0: J.add_movement_input(d, 1.0); yield 0
    confere17('volta a andar', plano(a, J.get_actor_location()) > 60, True)


def salas27():
    """fundos de toda loja, banco e museu: andando a pe pelas portas da para chegar e pegar cada coisa; fotos dos notebooks e das mesas"""
    yield from comeca(True); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE; cap = J.get_component_by_class(unreal.CapsuleComponent); raio = cap.get_scaled_capsule_radius(); S = .2; J.set_actor_enable_collision(False); ruim, n, areas = [], 0, []
    todas = todos(COI); ps = [k for k in todas if g('Tipo', k) == 2 and str(g('Nome', k)) in ('Porta do estoque', 'Porta da copa', 'Porta do deposito', 'Porta do escritorio', 'Porta')]
    for k in ps: k.set_editor_property('Aberta', True); k.set_actor_tick_enabled(True)
    yield 2.5; diz('portas abertas', len(ps), 'raio do jogador %.0f' % raio); itens = [k for k in todas if g('Tipo', k) == 0 and g('Ativo', k)]
    for l in L['locais']:
        tp = l['tema'] if l['tema'] in ('banco', 'museu') else 'loja' if l['tipo'] == 'loja' else None
        if not tp: continue
        e = l.get('f', 1.0) if tp == 'loja' else 1.0; c, q = math.cos(l['ang']), math.sin(l['ang']); z0 = l['z'] + (.12 if tp == 'loja' else 1.22)
        def mundo(x, y): x, y = x * e, ((y + 5.5) * e - 5.5 if tp == 'loja' else y); return V(l['x'] + x * c - y * q, l['y'] + x * q + y * c, z0 * 100 + 96)
        O = mundo(0, 0)
        def planta(p): d = p - O; x, y = (d.x * c + d.y * q) / 100, (-d.x * q + d.y * c) / 100; return x / e, y / e
        X0, X1, Y0, Y1, ini = dict(loja=(-6.9, 6.9, 5.5, 11.4, (-2.8, 8.0)), banco=(10.6, 14.9, 10.4, 15.4, (8.6, 12.2)), museu=(4.3, 14.9, 10.4, 15.4, (9.5, 12.8)))[tp]
        meus = [k for k in itens if (lambda r: X0 < r[0] < X1 and Y0 < r[1] < Y1)(planta(g('Centro', k))) and abs(g('Centro', k).z - z0 * 100) < 300]
        if not meus: continue
        livre = lambda x, y: not unreal.SystemLibrary.capsule_trace_single(W, mundo(x, y), mundo(x, y) + unreal.Vector(0, 0, 1), raio, 80, TT, False, [J], ND, True); vis, fila = {(0, 0)}, [(0, 0)]
        while fila:
            i, j = fila.pop()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                h = (i + a, j + b); x, y = ini[0] + h[0] * S, ini[1] + h[1] * S
                if h in vis or not ((X0 if tp != 'banco' else 5.0) < x < X1 and Y0 < y < Y1) or not livre(x, y): continue
                vis.add(h); fila.append(h)
        cel = [mundo(ini[0] + i * S, ini[1] + j * S) for i, j in vis]; areas.append((l['nome'], round(len(vis) * S * S * e * e)))
        for k in meus:
            p = g('Centro', k); n += 1; ok = False
            for v in sorted(cel, key=lambda v: (v - p).length())[:14]:
                if (v - p).length() > min(215, g('Alcance', k)): break
                J.set_actor_location(v, False, True); d = p - v; J.set_actor_rotation(unreal.Rotator(0, 0, math.degrees(math.atan2(d.y, d.x))), True)
                if chama('Alcanca', k): ok = True; break
            if not ok: ruim.append((l['nome'], l['bairro'], str(g('Nome', k)), [round(w, 1) for w in planta(p)], round(min((v - p).length() for v in cel))))
        yield 0
    J.set_actor_enable_collision(True); confere17('salas medidas', len(areas) > 40, True); confere17('coisas que nao da para pegar', len(ruim), 0); diz('coisas', n, 'ruins', ruim[:12], 'area livre m2', areas[:4], [q for q in areas if q[0] in ('BANCO', 'MUSEU')])
    p1 = [k for k in itens if str(g('Nome', k)) in ('Dinheiro', 'Notebook', 'Tablet') and (g('Centro', k) - local('lanche', 0, 8.5, 1)).length() < 800]      # pega de verdade com o E
    for k in p1:
        p = g('Centro', k); w = local('lanche', 0, 8.5, 0); q = [local('lanche', x, y, .12) for x, y in ((-4.9, 9.95), (4.3, 9.8), (1.45, 6.9), (-1.2, 6.7), (4.85, 9.8))]; 
        for v in sorted(q, key=lambda v: (v - p).length()):
            vai(v, 95); olha(p); J.set_actor_rotation(unreal.Rotator(0, 0, PC.get_control_rotation().yaw), False); yield .5
            if g('AlvoCoisa') == k: break
        a0 = g('Dica'); m0 = len(g('ItNome')), g('Dinheiro'); alvo = g('AlvoCoisa'); yield from aperta('E'); yield 1.8
        diz('pegou', g('Nome', k), 'dica', a0, 'alvo certo', alvo == k, 'antes', m0, 'depois', (len(g('ItNome')), g('Dinheiro')), 'sumiu', not g('Ativo', k))
    confere17('pegou com o E', sum(not g('Ativo', k) for k in p1), len(p1))
    for n_, T_, z, a, b in (('dep', 'lanche', .12, (-1.2, 9.0, 2.6), (1.6, 6.3, .5)), ('note', 'lanche', .12, (.6, 7.4, 1.9), (2.3, 6.8, .8)), ('copa', 'lanche', .12, (-4.2, 6.2, 2.7), (-5.6, 10.4, .4)), ('esc', 'lanche', .12, (3.2, 7.2, 2.6), (5.2, 10.4, .5)), ('banco', 'banco', 1.22, (11.0, 14.6, 2.9), (13.6, 11.2, .4)), ('museu', 'museu', 1.22, (8.2, 14.6, 2.9), (5.4, 11.2, .4)), ('perto', 'museu', 1.22, (6.2, 12.0, 1.75), (5.6, 11.0, .85))):
        vai(local(T_, *((-2.8, 8.0) if T_ == 'lanche' else (8.6, 12.2) if T_ == 'banco' else (9.5, 12.8)), z)); r = foto_de(local(T_, a[0], a[1], z + a[2] - .12), local(T_, b[0], b[1], z + b[2])); yield 1.2; yield from foto('s27_' + n_); r()

def poses27():
    """compara no personagem as poses de agachado que existem no projeto: de lado e como a camera do jogo ve"""
    yield from comeca(False, None, False); vai(chao(650, 136)); yield 1; yield from aperta('C'); yield 1; M = J.mesh; R0 = '/Game/Roubo/Anim/'
    for n, an, ts in (('0atual', 'V6/A6_agacha', (.2,)), ('0anda', 'V6/A6_agacha_anda', (.2, .6)), ('1mob', 'Mocap/MOB1_Crouch_Idle_V2_RB', (.2,)), ('1anda', 'Mocap/MOB1_CrouchWalk_F_RB', (.2, .6)), ('2moti', 'V6/crouch_walk_forward_RB', (.2, .8)), ('3fuzil', 'Mocap/M_Neutral_Crouch_Idle_Loop_Rifle_RB', (.2,)), ('3pist', 'Mocap/M_Neutral_Crouch_Idle_Loop_Pistol_RB', (.2,)), ('4j', 'Mocap/A_j_agacha', (.2,)), ('4anda', 'Mocap/A_j_agacha_anda', (.2,))):
        x = unreal.load_asset(R0 + an)
        for i, t in enumerate(ts):
            M.play_animation(x, True); M.set_play_rate(0.0); M.set_position(t, False); yield .25; c = J.get_actor_location(); f, d = J.get_actor_forward_vector(), J.get_actor_right_vector()
            for z, v in (('lado', d * 260), ('tras', f * -230 + d * 90 + unreal.Vector(0, 0, 60))): v_ = foto_de(c + v + unreal.Vector(0, 0, 10), c + unreal.Vector(0, 0, -30)); yield .15; yield from foto('p27_%s%d_%s' % (n, i, z)); v_()

def agacha27():
    """agachado novo no jogo: parado, andando e levantando; pontas dos pes no chao; fotos de lado e da camera do jogo"""
    yield from comeca(False, None, False); vai(chao(650, 136)); yield 1; [k.destroy_actor() for k in todos(CAR) if dist(k) < 6000 and not g('Origem', k)]; M = J.mesh; o = J.get_actor_location(); yield from aperta('C'); yield 1.2; HH = J.get_component_by_class(unreal.CapsuleComponent).get_scaled_capsule_half_height()
    pes = lambda: min(osso('Bip01-%s-Toe0' % l).z for l in 'LR') - (J.get_actor_location().z - HH)
    def de_lado(n): c = J.get_actor_location(); v_ = foto_de(c + J.get_actor_right_vector() * 270 + J.get_actor_forward_vector() * 60, c + unreal.Vector(0, 0, -30)); yield .1; yield from foto(n); v_()
    diz('parado: agachado', g('Agachado'), 'ponta do pe %.1f' % pes()); p0 = pes(); yield from de_lado('ag27_para_lado'); yield from foto('ag27_para_jogo'); f = J.get_actor_forward_vector(); ps_ = []; o = J.get_actor_location()
    for k in range(4):
        t0 = time.time()
        while time.time() - t0 < .55: J.add_movement_input(f, 1.0); ps_.append(pes()); yield 0
        x = J.get_actor_location(); v_ = foto_de(x + J.get_actor_right_vector() * 280 + f * 90, x + unreal.Vector(0, 0, -30)); t0 = time.time(); unreal.SystemLibrary.execute_console_command(W, 'shot showui'); diz('FOTO ag27_anda%d' % k)
        while time.time() - t0 < .3: J.add_movement_input(f, 1.0); yield 0
        v_()
        yield .15
    diz('andou %.0f cm' % (J.get_actor_location() - o).length(), 'ponta do pe de %.1f a %.1f' % (min(ps_), max(ps_))); confere17('pe no chao parado', -5 < p0 < 6, True); confere17('pe nao entra no chao andando', min(ps_) > -5, True); yield .6; yield from de_lado('ag27_parou'); yield from aperta('C'); yield .8; confere17('levantou', g('Agachado'), False); yield from foto('ag27_em_pe')

def agacha27b():
    """andando agachado: altura do quadril, animacao tocando e fotos com o relogio do jogo devagar"""
    yield from comeca(False, None, False); vai(chao(650, 136)); yield 1; [k.destroy_actor() for k in todos(CAR) if dist(k) < 6000 and not g('Origem', k)]; yield from aperta('C'); yield 1.2; M = J.mesh; so = lambda: osso('Bip01-Pelvis').z - J.get_actor_location().z
    def an():
        i = M.get_anim_instance(); s_ = M.get_editor_property('animation_data').anim_to_play; return (s_.get_name() if s_ else None, type(i).__name__, str(M.get_editor_property('animation_mode')), round(M.get_position(), 2))
    diz('parado quadril %.0f' % so(), an()); segue(0); t0 = time.time(); hs = []
    for k in range(5): yield .45; hs.append(so()); diz('andando %.1f s quadril %.0f vel %.0f' % (time.time() - t0, hs[-1], J.get_velocity().length()), an(), 'pulo', g('PuloF'), 'acao', g('Acao'))
    for k in range(4):
        x = J.get_actor_location(); f = J.get_actor_forward_vector(); v_ = foto_de(x + J.get_actor_right_vector() * 280 + f * 120, x + f * 40 + unreal.Vector(0, 0, -30)); yield .12; unreal.GameplayStatics.set_global_time_dilation(W, .02); yield .35; diz('na foto', an(), round(so())); yield from foto('ag27_anda%d' % k); unreal.GameplayStatics.set_global_time_dilation(W, 1.0); v_(); yield .22
    segue(); confere17('anda agachado de verdade', max(hs) < -10, True)

def revista27b(): yield from revista27(('banco',))


def revista27(so=('loja', 'fora', 'banco', 'banco_fora')):
    """circulo vermelho: escondido dentro dele a policia acha revistando; fora dele despista; o mesmo no cerco ao banco"""
    yield from comeca(True); a = chao(710, 132); POL = '/Game/Roubo/BP_Policial'; d2 = unreal.MathLibrary.vector_distance2d
    lix = [k for k in todos(COI) if g('Tipo', k) == 4]
    def entra(l): perto(l, 1.2); poe_var('AlvoCoisa', l); chama('Esconde', True)
    def rodada(nome, centro, banco, dentro, lim):
        [x.destroy_actor() for x in todos(POL)]; poe_var('Procurado', 0); poe_var('SabeEsc', False); poe_var('Vida', 100.0); vai(centro); yield .5
        chama('Cerco', centro, 150.0) if banco else chama('ChamaPolicia', centro); yield 1.2; R_ = g('AreaR'); es = g('Escs'); ls = sorted([l for l in lix if (d2(l.get_actor_location(), centro) < R_ - 200) == dentro and (dentro or d2(l.get_actor_location(), centro) > R_ + 600)], key=lambda l: d2(l.get_actor_location(), centro))
        diz(nome, 'esconderijos no circulo', len(es), 'lixeiras', len(ls))
        if not ls: ls = sorted([k for k in es if g('Tipo', k) == 15], key=lambda l: d2(l.get_actor_location(), centro)); diz('  sem lixeira aqui: usa moita', len(ls))
        l = ls[len(ls) // 2] if dentro else ls[0]; moita = g('Tipo', l) == 15; vai(l.get_actor_location() + unreal.Vector(0, 0, 100)) if moita else perto(l, 1.2); yield 1.2
        if not moita: entra(l)
        yield .6; diz('  na moita', g('NaMoita')) if moita else None; diz('  escondido a %.0f m do centro' % (d2(l.get_actor_location(), centro) / 100), 'na area', g('NaArea'), 'aviso:', g('Aviso')); yield from foto('r27_%s_mini' % nome)
        if nome == 'loja': yield from aperta('M'); yield .5; yield from foto('r27_mapa'); yield from aperta('M')
        t0 = time.time(); olh = set(); f_ = False
        while time.time() - t0 < lim and not g('SabeEsc') and g('Procurado') > 0:
            yield .3; poe_var('Vida', 100.0)
            for x in todos(POL):
                if g('RevE', x) and g('RevT', x) > 0:
                    olh.add(g('Rev', x))
                    if not f_: f_ = True; q = g('Rev', x).get_actor_location(); e_ = x.get_actor_location(); v_ = foto_de(e_ + unreal.Vector(280, 260, 150), (q + e_) * .5); yield .2; yield from foto('r27_%s_revista' % nome); v_()
        ach = g('SabeEsc'); diz('  %.0f s' % (time.time() - t0), 'policiais', len(todos(POL)), 'olharam', len(olh), 'acharam', ach, 'procurado', g('Procurado'), 'tempo escondido na area %.0f' % g('EscT'))
        confere17(nome + (': acharam revistando' if dentro else ': despistou fora do circulo'), (ach and len(olh) > 0) if dentro else (g('Procurado') == 0 and not ach), True)
        if g('Escondido'): chama('Esconde', False)
        yield .3
    if 'loja' in so: yield from rodada('loja', a, False, True, 110)
    if 'fora' in so: yield from rodada('fora', a, False, False, 90)
    bc = next(k for k in todos(COI) if g('Tipo', k) == 5 and g('Nome', k) == 'BANCO').get_actor_location(); yield from rodada('banco', bc, True, True, 150)
    if 'banco_fora' in so: yield from rodada('banco_fora', bc, True, False, 200)

def vira26():
    """transito e viaturas: as rodas da frente viram para o lado da curva e ficam retas na reta; o carro do jogador tambem"""
    yield from comeca(False, None, False); CAR = '/Game/Cidade/BP_Carro'; vai(chao(710, 132)); yield 2; H = {}; certo = errado = reta = torta = 0; mx = 0; fez = 0; lados = set()
    cs = [c for c in todos(CAR) if g('Modo', c) == 0]; diz('carros no transito', len(cs), 'sem rota', len([c for c in cs if not isinstance(g('Rota', c), unreal.Actor)]), 'girando 1 passo', [(round(g('Dobrado', c), 1), round(g('DobQ', c), 1), round(g('Vel', c))) for c in cs[:8]])
    dif = lambda a, b: (a - b + 180) % 360 - 180; t0 = time.time()
    while time.time() - t0 < 50:
        ag = time.time()
        for c in todos(CAR):
            if g('Modo', c) != 0 or c.get_editor_property('hidden'): continue
            h = H.setdefault(c, []); po = c.get_actor_location(); h[:] = h if h and (po - h[-1][4]).length() < 500 else []; h.append((ag, c.get_actor_rotation().yaw, g('Vel', c), g('Dobrado', c), po)); h[:] = [q for q in h if ag - q[0] < .8]
            if ag - h[0][0] < .6 or min(q[2] for q in h) < 150: continue
            giro = dif(h[-1][1], h[0][1]); d = h[len(h) // 2 + 1 if len(h) > 2 else -1][3]; mx = max(mx, abs(d))
            if abs(giro) > 14:
                if d * giro > 0 and abs(d) > 5: certo += 1; lados.add(d > 0)
                else:
                    errado += 1
                    if errado % 200 == 1: diz('  errado', g('Modelo', c), 'girou %.0f' % giro, 'rodas', [round(q[3]) for q in h[::max(1, len(h) // 6)]], 'giros', [round(q[1]) for q in h[::max(1, len(h) // 6)]], 'vel', round(g('Vel', c)), 'guina', round(g('Guina', c), 2), 'desvio', round(g('Desvio', c)), 'amostras', len(h))
                if fez < 4 and abs(d) > 18 and dist(c) < 7000: q = c.get_actor_location(); f = c.get_actor_forward_vector(); r = c.get_actor_right_vector(); cam = foto_de(q + f * 480 + r * (260 if d > 0 else -260) + unreal.Vector(0, 0, 130), q + unreal.Vector(0, 0, 50)); yield from foto('v26_%d' % fez); cam(); fez += 1; H.clear(); break
            elif max(abs(dif(q[1], h[0][1])) for q in h) < .3:
                if abs(h[-1][3]) < 1.5: reta += 1
                else: torta += 1
        yield .08
    diz('curvas: certas', certo, 'erradas', errado, 'lados', lados, 'maximo', round(mx), 'graus. retas', reta, 'tortas', torta); confere17('viram para o lado da curva', certo > 15 and certo >= 9 * errado, True); confere17('retas na reta', reta > 100 and torta <= .03 * reta, True); confere17('os dois lados', len(lados), 2)
    c = sorted([c for c in todos(CAR) if g('Modo', c) == 0 and not g('Policia', c) and not c.get_editor_property('hidden')], key=dist)[0]; c.set_editor_property('Ligado', True); chama('Estaciona', c.get_actor_transform(), o=c); c.set_editor_property('Ligado', True); yield .3; chama('EntraCarro', c); yield 1.5; t0 = time.time()
    while time.time() - t0 < 1.0: poe_var('sEsq', True); yield 0
    diz('jogador parado, esquerda', round(g('Dobrado', c))); confere17('carro do jogador vira', g('Dobrado', c) < -30, True); yield from foto('v26_jogador'); poe_var('sEsq', False); yield 1; confere17('solta: volta reto', round(g('Dobrado', c)), 0)


def movimento15():
    """camera so no mouse; andar enquanto come, passa bandagem e recarrega; pegar do chao; armario junta iguais; loja abre as 6h"""
    yield from comeca(True); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; vai(chao(710, 132)); yield 1; PC.set_control_rotation(unreal.Rotator(0, -10, 20)); yield .3; y0 = PC.get_control_rotation().yaw; vel = lambda: round(J.get_velocity().length())
    segue(1); baixa('SHIFT'); yield 2; diz('camera girou sozinha', round(PC.get_control_rotation().yaw - y0, 2), 'ESPERADO 0, correndo a', vel()); yield from lado15('m15_corre'); solta('SHIFT'); yield 1; yield from lado15('m15_anda'); segue(); yield .4
    chama('Agacha', True); yield .6; yield from lado15('m15_agachado'); segue(0); yield .8; yield from lado15('m15_agachado_anda'); segue(); chama('Agacha', False); yield .5
    vai(chao(710, 132)); yield .3; poe_var('Vida', 50.0); q = list(g('Qtd')); q[27] = 2; q[11] = 2; poe_var('Qtd', q); rd = list(g('Rd')); rd[3], rd[5] = 27, 11; poe_var('Rd', rd)
    for k, nome in ((3, 'come'), (5, 'bandagem')):
        chama('UsaRoda', k); yield .5; yield from lado15('m15_%s_parado' % nome); segue(0); yield .8; diz(nome, 'acao', g('Acao'), 'velocidade', vel(), 'ESPERADO 130, pernas andando', g('MvAnda')); yield from lado15('m15_%s_anda' % nome); yield 2.6; diz('  fim: acao', g('Acao'), 'velocidade', vel(), 'vida', round(g('Vida'))); segue(); yield .4
    chama('BotaMascara', True); yield .6
    for a, nome in ((1, 'pistola'), (2, 'escopeta'), (4, 'fuzil')):
        yield from pega_arma(a); yield .5; x = list(g('Pente')); x[a] = 1; poe_var('Pente', x); x = list(g('Reserva')); x[a] = 60; poe_var('Reserva', x); segue(0); yield .6; chama('Recarrega'); yield .7; diz('recarrega', nome, g('Recarregando'), 'velocidade', vel(), 'andando', g('MvAnda')); yield from lado15('m15_rec_' + nome); t0 = time.time()
        while g('Recarregando') and time.time() - t0 < 8: yield .1
        diz('  pente', list(g('Pente'))[a], 'velocidade depois', vel()); segue(); yield .4; vai(chao(710, 132))
    chama('TrocaArma', 0); yield .3; c = next(c for c in todos(COI) if g('Tipo', c) == 0 and g('Ativo', c)); d0 = len(g('ItNome')), g('Dinheiro'); poe_var('AlvoCoisa', c); poe_var('TemAlvo', 2); chama('UsaCoisa'); yield .55; diz('pegando: acao', g('Acao'), 'ja pegou', g('PegouJa')); yield from lado15('m15_pega'); yield 1.2; diz('pegou', d0, '->', (len(g('ItNome')), g('Dinheiro')), 'coisa ativa', g('Ativo', c), 'acao', g('Acao'))
    poe_var('NoMovel', True); poe_var('BauCabe', 45); poe_var('BauNome', ['Gazua', 'Gazua', 'Pistola', 'Gazua']); poe_var('BauValor', [-1, -1, -6, -1]); chama('JuntaMov'); q = list(g('Qtd')); q[0] = 2; poe_var('Qtd', q); chama('Conta'); chama('PassaP', 0); diz('armario', list(g('BauNome')), list(g('BauValor')), 'ESPERADO [Gazua, Pistola] [-301, -6]'); chama('VoltaP', 0); diz('  tirou uma', list(g('BauValor')), 'na mochila', list(g('Qtd'))[0], 'ESPERADO -201 e 2'); chama('MudaTela', 10); yield .4; yield from foto('m15_armario'); poe_var('NoMovel', False); poe_var('BauNome', []); poe_var('BauValor', []); chama('MudaTela', 1)
    mu = todos('/Game/Roubo/BP_Mundo')[0]; P14 = [c for c in todos(COI) if g('Tipo', c) == 14]
    for h in (5.0, 5.97, 6.02, 18.97, 19.02): chama('PoeHora', h, o=mu); yield 3.2; diz('hora %.2f' % g('Hora', mu), 'portas de aco fechadas', sum(g('Ativo', c) for c in P14), 'de', len(P14))


def loja16():
    """loja assaltada lembra da roupa: volta igual, reconhecem e ligam; troca so a camisa, ainda reconhecem; troca as duas, nao"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in g('Viaturas')]; v = min([p for p in g('Pessoas') if g('Fixo', p) and g('Banco', p) == 0 and g('Estado', p) in (0, 1, 10, 11) and not g('Pm', p)], key=dist); perto(v, 2.2); olha(v, -5); yield 1; r0 = g('RoupaK'); chama('Ameaca', o=v); yield .5
    diz('assaltou: lojas lembradas', len(g('RlOnde')), 'roupa', list(g('RlRoupa')), 'ESPERADO 1', [r0]); lugar = J.get_actor_location(); longe = chao(710, 132)
    def limpa():
        poe_var('Procurado', 0); poe_var('Ligando', False); poe_var('Rendido', False); poe_var('RoupaVista', False); chama('BotaMascara', False); chama('TrocaArma', 0); [chama('Esquece', o=p) for p in g('Pessoas')]; [x.destroy_actor() for x in todos('/Game/Roubo/BP_Policial')]
    limpa(); vai(longe); yield 1.5; diz('longe: LojaRec', g('LojaRec'), 'ESPERADO False')
    for nome, k, sim in (('mesma roupa', r0, True), ('outra camisa', (r0 + 24) % 144, True), ('outra camisa e calca', ((r0 // 24 + 1) % 6) * 24 + ((r0 % 24 // 4 + 1) % 6) * 4, False)):
        limpa(); poe_var('RoupaK', k); chama('Veste', False); yield .3; vai(lugar, 0); olha(v, -5); t0 = time.time(); ligou = None; viu_ = False
        while time.time() - t0 < 6 and ligou is None:
            yield .2; rec = g('LojaRec'); viu_ = viu_ or rec; ligou = round(time.time() - t0, 1) if g('Ligando') or g('Procurado') else None
        diz(nome, 'ligaram em', ligou, 's ESPERADO', 'ligar' if sim else 'nao ligar', 'reconhecido', viu_, 'RoupaK', g('RoupaK'), 'gravada', list(g('RlRoupa')), 'a m', round(unreal.MathLibrary.vector_distance(J.get_actor_location(), g('RlOnde')[0]) / 100, 1) if len(g('RlOnde')) else None, 'modo', g('Modo'), 'proc', g('Procurado'), 'vendedor', g('Estado', v), round(dist(v)), g('RecT', v), 'aviso', g('Aviso')); yield from foto('l16_' + nome.replace(' ', '_')); limpa(); vai(longe); yield 1.2
    n = len(g('RlOnde')); chama('SalvaJogo', False); yield .3; diz('guardou no jogo salvo', n)


def sangue16():
    """de perto: respingo do tiro e mancha no chao"""
    yield from comeca(True); a = chao(710, 132); vai(a); yield 1; con = lambda x: unreal.SystemLibrary.execute_console_command(W, x); p = J.get_actor_location(); r, f = J.get_actor_right_vector(), J.get_actor_forward_vector(); v_ = foto_de(p + r * 260 + f * 160 + unreal.Vector(0, 0, 30), p); yield .3; con('slomo 0.1')
    for i in range(3): chama('Sangra', p + f * 900 + r * (300 * i)); yield .9; yield from foto('s16_%d' % i)
    con('slomo 1'); yield 1.6; yield from foto('s16_chao'); v_()


def vende16():
    """5 barras de ouro: o primeiro receptador compra 3, recusa o resto no mesmo dia; o segundo compra as outras 2"""
    yield from comeca(False, None, False); rs = [c for c in todos(COI) if g('Nome', c) == 'RECEPTADOR'][:2]; poe_var('Mochila', 45); [chama('Guarda', 'Barra de ouro', 4000) for _ in range(5)]; chama('Guarda', 'Celular', 600); H = J.get_controller().get_hud()
    for vez, c in ((1, rs[0]), (2, rs[0]), (3, rs[1])):
        o = c.get_actor_location(); vai(o - c.get_actor_right_vector() * 100, 0); olha(o, -4); yield .8; yield from aperta('E'); yield .6; d0 = g('Dinheiro'); X, Y, E_, RX, RY, RG = (g(n, H) for n in ('X', 'Y', 'E', 'RcX', 'RcY', 'RcG')); chama('FingeMouse', RX + E_ * 300, RY + E_ * 240, o=H); yield .2; yield from foto('v16_%d' % vez); yield from aperta('Tiro', .05); yield .4
        diz('visita', vez, 'tela', g('Tela'), 'dinheiro', d0, '->', g('Dinheiro'), 'sobrou', list(g('ItNome')), 'ESPERADO', {1: '2 barras', 2: '2 barras', 3: 'nada'}[vez], 'aviso', g('Aviso')); yield from aperta('Esc'); yield .3

def area16():
    """area vermelha parada no lugar do crime; fora dela despista, dentro nao; carrinho no mapa"""
    yield from comeca(True); a = chao(710, 132); vai(a); yield .5; chama('ChamaPolicia', a); yield 1; c0 = g('AreaC'); diz('area no crime', round(unreal.MathLibrary.vector_distance2d(c0, a)), 'dentro', g('NaArea')); fora = chao(650, 136); vai(fora); yield 1.5; c1 = g('AreaC'); diz('andou ate', round(unreal.MathLibrary.vector_distance2d(fora, a)), 'a area mexeu', round(unreal.MathLibrary.vector_distance2d(c0, c1)), 'ESPERADO 0; dentro', g('NaArea'), 'ESPERADO False'); yield from foto('a16_fora')
    for nome, p in (('dentro', a), ('fora', fora)):
        vai(p); [x.destroy_actor() for x in todos('/Game/Roubo/BP_Policial')]; poe_var('Procurado', 1); poe_var('VistoEm', g('Agora') - 60); poe_var('BuscaAte', g('Agora') - 1); poe_var('Oculto', True); yield 1.2; diz(nome, 'procurado', g('Procurado'), 'ESPERADO', 1 if nome == 'dentro' else 0)
    chama('BotaMascara', False); c = meu_carro() if [z for z in todos(CAR) if g('Origem', z) == 2 and g('Numero', z) == 1] else next(z for z in todos(CAR) if g('Origem', z)); chama('Estaciona', unreal.Transform(a + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); vai(a); chama('EntraCarro', c); yield 1; diz('dirigindo: carrinho', J.call_method('CarroFora'), 'ESPERADO False'); chama('SaiCarro'); yield .6; vai(a + unreal.Vector(1800, 900, 100)); yield 1; diz('saiu: carrinho', J.call_method('CarroFora'), 'ESPERADO True'); yield from foto('a16_mini'); yield from aperta('M'); yield .6; yield from foto('a16_mapa'); yield from aperta('M')


def esconde16():
    """esconder com a policia vendo: manda sair, depois tira e algema; correr da ordem: atiram; sangue, gemido e bala; camera na prisao"""
    yield from comeca(True); a = chao(710, 132); vai(a); chama('ChamaPolicia', a); t0 = time.time()
    while time.time() - t0 < 60 and not g('Vistos'): yield .25; poe_var('Vida', 100.0)
    diz('policia viu em %.0f s' % (time.time() - t0)); lx = min([k for k in todos(COI) if 'ixeira' in g('Nome', k)], key=dist); chama('Responde', 3) if g('Rendido') else None; perto(lx, 1.2); poe_var('AlvoCoisa', lx); poe_var('OrdemEm', 0.0); chama('Esconde', True); yield .3; diz('escondido', g('Escondido'), 'policia sabe', g('SabeEsc'), 'aviso', g('Aviso')); t0 = time.time(); ord_ = None
    while time.time() - t0 < 60 and g('FasePrisao') == 0:
        yield .2; poe_var('Vida', 100.0)
        if g('ArrancaEm') > 0 and ord_ is None:
            ord_ = time.time(); fr = lx.get_actor_location() + lx.get_actor_forward_vector() * 230; diz('mandou sair em %.1f s' % (ord_ - t0), g('Aviso'), 'policiais a m da frente', sorted(round(unreal.MathLibrary.vector_distance2d(x.get_actor_location(), fr) / 100, 1) for x in todos('/Game/Roubo/BP_Policial'))); yield from foto('e16_ordem'); yield 3; o_ = lx.get_actor_location(); v_ = foto_de(o_ + lx.get_actor_forward_vector() * 330 + lx.get_actor_right_vector() * 420 + unreal.Vector(0, 0, 260), o_ + lx.get_actor_forward_vector() * 150 + unreal.Vector(0, 0, 60)); yield .4; yield from foto('e16_mira'); diz('com a arma abaixada', [g('Baixou', x) for x in todos('/Game/Roubo/BP_Policial')]); v_()
    diz('tirado e preso: fase', g('FasePrisao'), 'escondido', g('Escondido'), 'espera depois da ordem %.1f s ESPERADO perto de 7' % (time.time() - (ord_ or t0)))
    for i in range(12):
        yield .8; cam = PC.player_camera_manager.get_camera_location(); d = min([unreal.MathLibrary.vector_distance(cam, x.get_actor_location() + unreal.Vector(0, 0, 60)) for x in todos('/Game/Roubo/BP_Policial') if not x.get_editor_property('hidden')] or [999]); diz('  camera na prisao: policial visivel mais perto %.0f cm, fase %d' % (d, g('FasePrisao')), 't %.1f' % g('FaseT'), 'arma abaixada', [g('Baixou', x) for x in todos('/Game/Roubo/BP_Policial')]); yield from foto('e16_preso_%d' % i)


def tiro16():
    """fugir da ordem: atiram; sangue, gemido, bala visivel; dirigir com som do motor"""
    yield from comeca(True); a = chao(710, 132); vai(a); chama('ChamaPolicia', a); t0 = time.time()
    while time.time() - t0 < 60 and g('OrdemEm') <= 0: yield .2; poe_var('Vida', 100.0)
    diz('ordem em %.0f s' % (time.time() - t0)); segue(0); baixa('SHIFT'); t0 = time.time(); fer = None; mx = [0, 0]; n = 0
    while time.time() - t0 < 14:
        yield .1; s_, b_ = len(todos('/Game/Roubo/BP_Sangue')), len(todos('/Game/Roubo/BP_Bala')); mx = [max(mx[0], s_), max(mx[1], b_)]
        if g('Vida') < 100 and fer is None: fer = time.time() - t0
        if s_ and n < 2: n += 1; yield from lado15('t16_sangue_%d' % n)
        if g('Vida') < 60: poe_var('Vida', 100.0)
    segue(); solta('SHIFT'); diz('correu: ferido em', fer and round(fer, 1), 's; sangue', mx[0], 'balas', mx[1], 'geme ate', g('ProxGeme') > 0)
    [x.destroy_actor() for x in todos('/Game/Roubo/BP_Policial')]; poe_var('Procurado', 0); c = next(z for z in todos(CAR) if g('Origem', z)); chama('Estaciona', unreal.Transform(a + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); vai(a); chama('EntraCarro', c); poe = c.set_editor_property; yield 1
    m = g('Motor', c); baixa('W')
    for i in range(6): yield .8; diz('  motor', m.get_editor_property('sound').get_name(), 'tocando', m.is_playing(), 'tom %.2f' % m.get_editor_property('pitch_multiplier'), 'vel', round(g('Vel', c)))
    solta('W'); chama('SaiCarro')


def ouro16():
    """cada receptador compra ate 3 barras de ouro por dia; quanto ha no cofre"""
    yield from comeca(True); cs = [k for k in todos(COI)]; nm = lambda k: str(g('Nome', k)); ou = [k for k in cs if 'arra de ouro' in nm(k)]; diz('barras de ouro no mapa', len(ou), 'notebooks', sorted({round(k.get_actor_scale3d().x, 2) for k in cs if 'otebook' in nm(k)})); din = [(nm(k), g('Valor', k)) for k in cs if g('Tipo', k) == 0 and g('Valor', k) >= 60000]; diz('macos do cofre', len(din), 'soma', sum(v for _, v in din))


def frestas10():
    """cofre do banco com a porta fechada: raios da antessala para dentro (nenhum pode passar) e de dentro para todos os lados; fotos"""
    yield from comeca(False); z = 1.22; bs = [q for q in L['locais'] if q['tema'] == 'banco']; diz('bancos', len(bs)); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE
    for k in range(len(bs)):
        o = lambda x, y, zz, k=k: local('banco', x, y, z + zz, k); vai(o(7.4, 12.6, 0)); yield 2; d = min((c for c in todos(COI) if g('Tipo', c) == 6), key=dist); diz('banco', k, 'porta', g('Nome', d), 'aberta', g('Aberta', d)); fora = {}
        for j in range(48):
            for i in range(33):
                y, h = 10.55 + j * .1, .02 + i * .1; q = unreal.SystemLibrary.line_trace_single(W, o(6.2, y, h), o(-3.2, y, h), TT, True, [J], ND, True); x = None if not q else round(6.2 - q.to_tuple()[2] / 100, 1) if isinstance(q.to_tuple()[2], float) else None
                if q: p = q.to_tuple()[4]; a = o(6.2, y, h); x = 6.2 - (p - a).length() / 100
                if x is None or x < 3.6: fora.setdefault(round(h, 1), []).append(round(y, 2))
            if j % 12 == 0: yield 0
        diz('  passam', sum(len(v) for v in fora.values()), {h: (v[0], v[-1], len(v)) for h, v in sorted(fora.items())}); m = {}
        for i in range(1500):
            u = 1 - 2 * (i + .5) / 1500; a = i * 2.39996; s_ = math.sqrt(1 - u * u); q = unreal.SystemLibrary.line_trace_single(W, o(1.6, 12.9, 1.9), o(1.6 + 30 * s_ * math.cos(a), 12.9 + 30 * s_ * math.sin(a), 1.9 + 30 * u), TT, True, [J], ND, True); D_ = 99 if not q else (q.to_tuple()[4] - o(1.6, 12.9, 1.9)).length() / 100
            if D_ > 6.4: m[(round(s_ * math.cos(a), 1), round(s_ * math.sin(a), 1), round(u, 1))] = round(D_, 1)
        diz('  de dentro para fora', len(m), list(m.items())[:12])
        if k < 2:
            for n, a, b in (('frente', (7.6, 12.6, 1.6), (4, 12.4, 1.4)), ('esq', (6.2, 14.8, 1.8), (4.1, 12.6, 1.3)), ('dir', (6.2, 10.9, 1.8), (4.1, 12.8, 1.3)), ('alto', (5.4, 12.4, 1.2), (4.0, 12.4, 2.9)), ('dentro', (.8, 12.6, 1.8), (3.9, 12.4, 1.4)), ('dentro2', (2.4, 14.4, 1.7), (3.9, 11.6, 1.5))): v_ = foto_de(o(*a), o(*b)); yield .5; yield from foto('fr%d_%s' % (k, n)); v_()


con_ = lambda x: unreal.SystemLibrary.execute_console_command(W, x)


def cima10():
    """arma na mao olhando para baixo, reto e para cima: quanto a mao esquerda sai do lugar em relacao a arma, e fotos dos dois lados"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; vai(chao(650, 136)); yield 1; arma = next(q for q in J.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'MalhaArma'); IT = unreal.MathLibrary.inverse_transform_location
    for n in (1, 2, 4):
        yield from pega_arma(n); yield .5
        for mira in (True, False):
            if mira: baixa('DIR')
            base = None; r = []
            for p in (0, -40, -20, 20, 35, 50, 70):
                poe_var('Procurado', 0); poe_var('Crime', -1.0); PC.set_control_rotation(unreal.Rotator(0, p, 0)); yield .9; T = arma.get_world_transform(); T.scale3d = unreal.Vector(1, 1, 1); e = IT(T, osso('Bip01-L-Hand')); d = IT(T, osso('Bip01-R-Hand')); base = base or (e, d); r.append((p, round((e - base[0]).length(), 1), round((d - base[1]).length(), 1)))
                if p in (-40, 35, 70) and mira:
                    h = osso('Bip01-R-Hand'); o, s_ = J.get_actor_forward_vector(), J.get_actor_right_vector(); c = h + o * 12 + unreal.Vector(0, 0, 5 if p > 0 else -3)
                    for i, k in enumerate((s_ * 120 + o * 25, s_ * -120 + o * 25)): v_ = foto_de(c + k, c); yield .15; yield from foto('ci_%d_%d_%d' % (n, p, i)); v_()
            if mira: solta('DIR'); yield .4
            diz('arma', n, 'mirando' if mira else 'na mao', '(angulo, mao esquerda cm, mao direita cm)', r)


def vao10():
    """passa andando pelo vao redondo do cofre com a porta aberta, no meio e um pouco para cada lado, indo e voltando"""
    yield from comeca(False); z = 1.22; vai(local('banco', 7.4, 12.6, z)); yield 1; d = min((c for c in todos(COI) if g('Tipo', c) == 6), key=dist); d.set_editor_property('Aberta', True); d.set_editor_property('Ativo', False); d.set_actor_tick_enabled(True); yield 6; v_ = foto_de(local('banco', 7.6, 13.9, z + 1.7), local('banco', 4, 12.3, z + 1.2)); yield .3; yield from foto('va_aberta'); v_()
    for y in (12.1, 12.25, 12.45, 12.65, 12.8):
        for a, b in ((5.6, 1.6), (1.6, 5.6)):
            vai(local('banco', a, y, z)); yield .3; q = local('banco', b, y) - local('banco', a, y); q.z = 0; q = q.normal(); t0 = time.time()
            while time.time() - t0 < 3 and (J.get_actor_location() - local('banco', a, y)).dot(q) < 380: J.add_movement_input(q, 1.0); yield 0
            diz('y %.2f de %.1f para %.1f: andou %.0f cm em %.1f s' % (y, a, b, (J.get_actor_location() - local('banco', a, y)).dot(q), time.time() - t0))


def entrar10():
    """entrar e sair do carro apertando E, com fotos de cada fase; o quadril tem de chegar no banco; lado tapado e interrupcao (tiro, prisao) nao podem travar o jogador"""
    yield from comeca(True); IT = unreal.MathLibrary.inverse_transform_location; q = chao(710, 132); ms = {g('Modelo', c): c for c in todos(CAR) if g('Origem', c)}; diz('modelos', sorted(ms)); M0 = J.get_component_by_class(unreal.SkeletalMeshComponent)
    def lugar(c): h = IT(c.get_actor_transform(), M0.get_socket_location('Bip01-Pelvis')); return [round(v) for v in h.to_tuple()]
    for k, n in enumerate(['sedan2010'] + [m for m in sorted(ms) if m != 'sedan2010'][::3]):
        c = ms[n]; chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); d, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); b = c.get_actor_location(); vai(b - r * 190 + d * 30, 100); J.set_actor_rotation(unreal.Rotator(0, 0, 90), True); PC.set_control_rotation(unreal.Rotator(0, -10, 90)); yield .8; diz(n, 'alvo', g('TemAlvo'), g('Dica')); baixa('E'); yield .1; solta('E'); v_ = foto_de(b - r * 420 + d * 330 + unreal.Vector(0, 0, 190), b - r * 90 + unreal.Vector(0, 0, 90)) if k == 0 else None; t0 = time.time(); ft = 0; ult = None
        while time.time() - t0 < 6 and not g('Dirigindo'):
            if g('CenaC'): ult = lugar(c)
            if k == 0 and time.time() - t0 > ft * .4: con_('shot showui'); diz('FOTO en_e%d' % ft); ft += 1
            yield 0
        m = g('Motorista', c); diz(n, 'entrou', g('Dirigindo'), 'em %.1f s' % (time.time() - t0), 'quadril no fim', ult, 'no banco', [round(v) for v in IT(c.get_actor_transform(), m.get_socket_location('Bip01-Pelvis')).to_tuple()]); yield .8
        if k == 0: yield from foto('en_dentro')
        baixa('E'); yield .1; solta('E'); t0 = time.time(); ft = 0
        while time.time() - t0 < 6 and (g('Dirigindo') or g('CenaC')):
            if k == 0 and time.time() - t0 > ft * .4: con_('shot showui'); diz('FOTO en_s%d' % ft); ft += 1
            yield 0
        yield .4; p0 = J.get_actor_location(); diz(n, 'saiu em %.1f s' % (time.time() - t0), 'lugar', [round(v) for v in IT(c.get_actor_transform(), p0).to_tuple()], 'visivel', M0.is_visible())
        if v_: v_()
        t0 = time.time()
        while time.time() - t0 < .8: J.add_movement_input(r * -1, 1.0); yield 0
        diz(n, 'anda depois: %.0f cm' % (J.get_actor_location() - p0).length()); chama('Guarda', o=c); yield .3
    c = ms['sedan2010']
    for caso in ('tapado', 'preso', 'morto'):
        chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); b = c.get_actor_location(); r = c.get_actor_right_vector(); o = None
        if caso == 'tapado': o = next(x for n, x in ms.items() if n != 'sedan2010'); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5) - r * 240, unreal.Rotator(0, 0, 0)), o=o)
        vai(b + r * (190 if o else -190), 100); yield .5; chama('CenaEntrar', c, False); yield 1.0
        if caso == 'preso': poe_var('Rendido', True)
        if caso == 'morto': chama('FerirPor', 500.0, 1)
        yield 1.0; diz(caso, 'cena', g('CenaC'), 'dirigindo', g('Dirigindo'), 'fase', g('FasePrisao'), 'colisao', J.get_actor_enable_collision(), 'lugar', [round(v) for v in IT(c.get_actor_transform(), J.get_actor_location()).to_tuple()])
        if caso == 'preso': poe_var('Rendido', False)
        if g('Dirigindo'): chama('CenaSair'); yield .5; diz(caso, 'saida: cena', g('CenaC'), 'lugar', [round(v) for v in IT(c.get_actor_transform(), J.get_actor_location()).to_tuple()])
        if o: chama('Guarda', o=o)
        yield .3


def causa10():
    """de onde vem a altura do banco e o angulo da mira (diagnostico)"""
    yield from comeca(True, 1); IT = unreal.MathLibrary.inverse_transform_location; diz('comecou'); q = chao(710, 132); diz('chao')
    for n in ('sedan2010', 'picape78'):
        c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == n); diz('achou'); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); diz('estacionou'); yield .5; chama('EntraCarro', c); diz('sentou'); yield 1; diz('esperou'); M = g('Motorista', c); T = M.get_world_transform()
        diz(n, 'PosJ', g('PosJ', c).to_tuple(), 'EscJ', g('EscJ', c), 'Quadril', g('Quadril', c).to_tuple(), 'loc', M.get_editor_property('relative_location').to_tuple(), 'pai', M.get_attach_parent().get_name(), IT(c.get_actor_transform(), M.get_attach_parent().get_world_location()).to_tuple()); diz('  no componente', {b: [round(v) for v in IT(T, M.get_socket_location(b)).to_tuple()] for b in ('Bip01', 'Bip01-Pelvis', 'Bip01-Head', 'Bip01-L-Hand')}, M.get_anim_instance()); chama('SaiCarro'); chama('Guarda', o=c); yield .3
    vai(chao(650, 136)); yield from pega_arma(4); yield .5; baixa('DIR'); M = J.get_component_by_class(unreal.SkeletalMeshComponent)
    for p in (0, 40, 70):
        PC.set_control_rotation(unreal.Rotator(0, p, 0)); yield 1; a = M.get_anim_instance(); T = M.get_world_transform(); diz(p, a.get_class().get_name(), 'PitchN', [str(a.get_editor_property(k)) for k in ('PitchN',)], {b: [round(v) for v in IT(T, M.get_socket_location(b)).to_tuple()] for b in ('Bip01-Spine2', 'Bip01-Head', 'Bip01-L-Hand', 'Bip01-R-Hand')})
    solta('DIR')

def risco10():
    """jogador mascarado visto pela camera normal: lista cada peca visivel e fotografa sem ela, para achar o que flutua"""
    yield from comeca(True, 1); vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -4, 20)); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; yield 1; IT = unreal.MathLibrary.inverse_transform_location
    for q in J.get_components_by_class(unreal.PrimitiveComponent):
        m = q.get_editor_property('static_mesh') if isinstance(q, unreal.StaticMeshComponent) else q.get_skeletal_mesh_asset() if isinstance(q, unreal.SkeletalMeshComponent) else None
        diz(q.get_name(), 'visivel', q.is_visible(), m.get_name() if m else None, [round(v) for v in IT(J.get_actor_transform(), q.get_world_location()).to_tuple()], 'socket', q.get_attach_socket_name())
    ats = J.get_attached_actors(); diz('presos', [a.get_name() for a in ats]); yield from foto('ri_solta'); baixa('DIR'); yield 1; yield from foto('ri_mira')
    for q in J.get_components_by_class(unreal.PrimitiveComponent):
        if q.is_visible() and isinstance(q, (unreal.StaticMeshComponent, unreal.SkeletalMeshComponent)) and q.get_name() not in ('CharacterMesh0',): q.set_visibility(False); yield .15; yield from foto('ri_sem_' + q.get_name()); q.set_visibility(True)
    solta('DIR')


def parado10():
    """destrava um carro parado e entra nele, sem policia por perto: mostra o alvo quadro a quadro"""
    yield from comeca(True); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; ps = [a for a in todos('/Script/Engine.Actor'.replace('/Script/Engine.Actor', COI))][:0]
    at = [a for a in G.get_all_actors_with_tag(W, 'Parado')]; H2 = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in at]; diz('tipos parados', len(at), sum(h.get_instance_count() for _, h in H2))
    pol = [c for c in todos(CAR) if g('Policia', c)]; op = []
    for a, h in H2:
        for i in range(0, h.get_instance_count(), 3):
            r = h.get_instance_transform(i, True); r = r[-1] if isinstance(r, tuple) else r; op.append((abs((r.translation - J.get_actor_location()).length() - 9000), i, a, r))
    _, i, a, r = min(op, key=lambda q: q[0]); y = r.rotation.rotator().yaw if hasattr(r.rotation, 'rotator') else unreal.MathLibrary.quat_rotator(r.rotation).yaw; diz('carro', a.get_actor_label(), i)
    for lado in (-1, 1):
        k = math.radians(y + 90 * lado); vai(r.translation + unreal.Vector(math.cos(k) * 175, math.sin(k) * 175, 20), 100); yield .3; PC.set_control_rotation(unreal.Rotator(0, -10, y + 90 * lado + 180)); J.set_actor_rotation(unreal.Rotator(0, 0, y + 90 * lado + 180), True); yield .7; estado('lado %d' % lado)
        if g('TemAlvo') == 4: break
    yield from aperta('E'); yield 1.5; diz('acao', g('Acao')); yield 3.6; r_ = []; t0 = time.time()
    while time.time() - t0 < 1.5: r_.append((g('TemAlvo'), g('Dica')[:18], g('Acao'), g('Rendido'), g('Procurado'))); yield 0
    import collections
    diz('quadros', collections.Counter(r_).most_common(8)); m = min(g('Moldes'), key=dist); d = J.get_actor_location() - m.get_actor_location(); diz('molde', g('Modelo', m), 'modo', g('Modo', m), 'dist %.0f' % dist(m), 'frente do jogador para o carro %.2f' % (-d.normal().dot(J.get_actor_forward_vector())), 'aviso', g('Aviso')); yield from foto('pa_antes'); yield from aperta('E'); yield .4; diz('cena', g('CenaC'), 'alvo', g('TemAlvo')); yield 3.4; diz('dirigindo', g('Dirigindo'), 'tela', g('Tela')); yield from foto('pa_fios')
    for k in range(4): chama('LigaFio', 0, k); chama('LigaFio', 1, list(g('FioOrdem')).index(k)); yield .25
    yield .6; estado('ligou')


def angulo_porta(c, k):
    """quanto a porta esta aberta no mundo: positivo = para fora do carro"""
    return round(list(g('PortaAng', c))[k])


def tortura(c):
    """quanto o eixo de cada roda foge da linha certa (graus): [TD, FD, TE, FE] cambagem e esterco"""
    r = []; d, u = c.get_actor_forward_vector(), c.get_actor_up_vector()
    for i in range(1, 5): e = g('Roda%d' % i, c).get_right_vector() * (1 if i < 3 else -1); r.append((round(math.degrees(math.asin(max(-1, min(1, e.dot(u))))), 1), round(math.degrees(math.asin(max(-1, min(1, -e.dot(d))))), 1)))
    return r


def portas11():
    """portas: abre com E ao entrar, fecha dentro, abre e fecha ao sair, em todos os modelos"""
    yield from comeca(True); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [c for c in g('Viaturas') if g('Policia', c)]]; q = chao(710, 132); ms = {g('Modelo', c): c for c in todos(CAR) if g('Origem', c)}; lado = lambda b, c, x, y, z: b + c.get_actor_forward_vector() * x + c.get_actor_right_vector() * y + unreal.Vector(0, 0, z)
    for n in (os.environ.get('SO_CARRO', '').split(',') if os.environ.get('SO_CARRO') else sorted(ms)):
        c = ms[n]; chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); b = c.get_actor_location(); x0 = g('Quadril', c).x; vai(b - c.get_actor_right_vector() * 200 + c.get_actor_forward_vector() * x0, 100); J.set_actor_rotation(unreal.Rotator(0, 0, 90), True); PC.set_control_rotation(unreal.Rotator(0, -10, 90)); yield .6
        v_ = foto_de(lado(b, c, 330, -430, 190), lado(b, c, 0, -60, 90)); alvo = g('TemAlvo'); baixa('E'); yield .1; solta('E'); t0 = time.time(); mx = 0; fez = False
        while time.time() - t0 < 7 and not g('Dirigindo'):
            mx = max(mx, angulo_porta(c, 0))
            if mx > 60 and not fez: fez = True; con_('shot showui'); diz('FOTO pt_%s_a' % n)
            yield 0
        ent = time.time() - t0; yield .9; f1 = angulo_porta(c, 0); con_('shot showui'); diz('FOTO pt_%s_b' % n); yield .3; baixa('E'); yield .1; solta('E'); t0 = time.time(); m2 = 0
        while time.time() - t0 < 7 and (g('Dirigindo') or g('CenaC')): m2 = max(m2, angulo_porta(c, 0)); yield 0
        sai = time.time() - t0; yield .6; f2 = angulo_porta(c, 0); diz(n, 'alvo', alvo, 'entrar %.1fs porta ate %d, fechou %d | sair %.1fs porta ate %d, fechou %d' % (ent, mx, f1, sai, m2, f2), 'portas', len(g('Folhas', c)))
        for k in range(len(g('Folhas', c))): chama('Porta', k, True, o=c)
        yield .8; con_('shot showui'); diz('FOTO pt_%s_c' % n); yield .3; v_(); v_ = foto_de(lado(b, c, -330, 430, 190), lado(b, c, 0, 60, 90)); yield .3; con_('shot showui'); diz('FOTO pt_%s_d' % n); yield .3; v_(); chama('Guarda', o=c); yield .2
        diz('   guardado: angulos', [round(x) for x in g('PortaAng', c)], 'montado', g('Montado', c))


def pneus11():
    """pneus: sempre retos; so os da frente viram, e voltam. Mede o transito rodando e o carro do jogador"""
    yield from comeca(True); cs = [c for c in todos(CAR) if g('Modo', c) == 0]
    p = [(c, tortura(c)) for c in cs]
    for k in range(5): yield 4; p = [(c, tortura(c)) for c in cs]; cam = max(abs(w[0]) for _, x in p for w in x); tras = max(abs(x[i][1]) for _, x in p for i in (0, 2)); fr = [abs(x[1][1]) for _, x in p]; diz('transito %2ds: %d carros, cambagem max %.1f, esterco atras max %.1f, na frente max %.1f, virando %d' % (4 * k + 4, len(cs), cam, tras, max(fr), sum(v > 1 for v in fr)))
    c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); q = chao(710, 132); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); vai(q + unreal.Vector(0, -200, 0), 100); chama('EntraCarro', c); yield .5; diz('parado', tortura(c))
    b = c.get_actor_location(); v_ = foto_de(b + c.get_actor_forward_vector() * 480 + unreal.Vector(0, 0, 120), b + unreal.Vector(0, 0, 50))
    for te, no in (('D', 'direita'), ('A', 'esquerda')): baixa(te); yield .7; diz(no, tortura(c)); con_('shot showui'); diz('FOTO pn_' + no); yield .2; solta(te); yield .7; diz('  soltou', tortura(c))
    con_('shot showui'); diz('FOTO pn_reto'); yield .3; v_(); baixa('W'); yield 1.5; diz('andando reto', tortura(c)); baixa('D'); yield .5; diz('curva andando', tortura(c)); solta('D'); yield .8; diz('depois da curva', tortura(c)); solta('W'); chama('CenaSair'); yield .5; diz('largado', tortura(c))


def mala11():
    """porta-malas: E atras do carro levanta a tampa (van: as duas portas), abre a tela; E de novo fecha"""
    yield from comeca(False); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [c for c in g('Viaturas') if g('Policia', c)]]; q = chao(710, 132); ms = {g('Modelo', c): c for c in todos(CAR) if g('Origem', c)}
    for n in (os.environ.get('SO_CARRO', '').split(',') if os.environ.get('SO_CARRO') else sorted(ms)):
        c = ms[n]; chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); chama('EntraCarro', c); yield .2; chama('SaiCarro'); yield .3; d, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); b = c.get_actor_location(); alvo = 0
        for m in (290, 330, 370, 410):
            vai(b - d * m, 100); J.set_actor_rotation(unreal.Rotator(0, 0, c.get_actor_rotation().yaw), True); PC.set_control_rotation(unreal.Rotator(0, -12, c.get_actor_rotation().yaw)); yield .35; alvo = g('TemAlvo')
            if alvo == 5: break
        v_ = foto_de(b - d * 560 + r * 330 + unreal.Vector(0, 0, 210), b - d * 170 + unreal.Vector(0, 0, 80)); t0 = time.time(); baixa('E'); yield .1; solta('E'); mx = 0; tela = None
        while time.time() - t0 < 1.6:
            mx = max(mx, abs(g('MalaAng', c)))
            if g('Tela') == 10 and tela is None: tela = time.time() - t0
            yield 0
        PC.get_hud().set_editor_property('show_hud', False); yield .1; con_('shot'); diz('FOTO ml_%s' % n); yield .3; PC.get_hud().set_editor_property('show_hud', True); aberta = round(g('MalaAng', c)); baixa('E'); yield .1; solta('E'); yield 1.3; v_()
        diz(n, 'alvo', alvo, 'a %d cm' % m, 'pecas', len(g('MalaF', c)), 'tipo', g('MalaTipo', c), 'abriu', aberta, 'de', g('MalaG', c), 'tela em', tela and round(tela, 2), 'depois: tela', g('Tela'), 'angulo %.1f' % g('MalaAng', c), 'andar solto', not PC.is_move_input_ignored()); chama('Guarda', o=c); yield .2


def hospital11():
    """recepcao do hospital: morre, sai com divida, entra, paga (sem e com dinheiro), compra bandagem e kit medico, nao passa do balcao; a divida fica no jogo salvo"""
    yield from comeca(True); poe_var('Banco', 0); chama('FerirPor', 500.0, 2); t0 = time.time()
    while time.time() - t0 < 25 and not (g('FasePrisao') == 0 and g('Tela') == 1): yield .25
    yield 1.6; diz('alta: divida', g('Divida'), 'banco', g('Banco'), 'aviso', g('Aviso')); s = [a for a in G.get_all_actors_with_tag(W, 'SaidaHospital')][0]; f = s.get_actor_forward_vector(); p0 = s.get_actor_location(); at = lambda d: p0 - f * d
    fundo = lambda: -((J.get_actor_location() - p0).x * f.x + (J.get_actor_location() - p0).y * f.y) / 100
    olha(at(1200), 0); yield 1; yield from foto('hosp_frente'); vai(at(150), 20); olha(at(1200), 0); yield .5; yield from anda(9)
    yield .5; diz('andou para dentro %.2f m (o balcao comeca em 12.4)' % fundo()); yield from foto('hosp_balcao')
    for _ in range(4): J.jump(); yield from anda(.9)
    diz('pulando no balcao: %.2f m' % fundo()); vai(at(1150), 0); olha(at(1250), 0); yield .8; estado('balcao'); yield from aperta('E'); yield .5; diz('tela', g('Tela'), 'loja', g('Loja'), g('Titulo'), list(g('Linhas'))); yield from foto('hosp_tela')
    poe_var('Dinheiro', 0); chama('Clica', 0); yield .3; diz('sem dinheiro: divida', g('Divida'), g('Aviso')); poe_var('Dinheiro', 5000); chama('Clica', 0); yield .3; diz('pagou: divida', g('Divida'), 'dinheiro', g('Dinheiro'), g('Aviso')); chama('Clica', 0); yield .3; diz('de novo', g('Aviso'), g('Dinheiro'))
    for d_, b_ in ((0, 2000), (300, 700), (300, 200)): poe_var('Divida', 800); poe_var('Dinheiro', d_); poe_var('Banco', b_); chama('Clica', 0); yield .3; diz('divida 800, carteira', d_, 'conta', b_, '-> divida', g('Divida'), 'carteira', g('Dinheiro'), 'conta', g('Banco'), g('Aviso'))
    poe_var('Divida', 800); poe_var('DividaM', 500); poe_var('Dinheiro', 100); poe_var('Banco', 900); chama('MudaTela', 5); yield .3; diz('linha', list(g('LjD1')), list(g('LjD2'))); yield from foto('hosp_conta'); poe_var('Divida', 0); poe_var('Dinheiro', 5000)
    for i, q in ((1, 11), (2, 23)): n, m = chama('Tenho', q), g('Dinheiro'); chama('Clica', i); yield .3; diz('comprou', q, n, '->', chama('Tenho', q), 'pagou', m - g('Dinheiro'))
    chama('MudaTela', 1); yield .3; poe_var('Divida', 777); chama('SalvaJogo', False); poe_var('Divida', 0); yield .3; chama('CarregaJogo'); yield .5; diz('divida depois de salvar e carregar', g('Divida'))
    v_ = foto_de(at(400) + unreal.Vector(0, 0, 60), at(1250)); yield .6; con_('shot'); yield .8; v_()


def preso11():
    """preso levado ate a viatura: quanto anda, quando para, e se a animacao de andar para junto"""
    yield from comeca(True); vai(chao(650, 136)); chama('ChamaPolicia', J.get_actor_location()); t0 = time.time(); ult = None; n = 0; ruim = 0.0
    while time.time() - t0 < 110:
        yield .1; poe_var('Vida', 100.0)
        if g('OrdemEm') > 0 and not g('Rendido'): chama('Responde', 1)
        if g('FasePrisao') in (3, 4) and g('Tela') != 6:
            v = J.get_velocity().length(); a = g('PresoAnda'); e = (g('FasePrisao'), a, g('NoCarroPol')); n += 1
            if v < 20 and a: ruim += .1
            if e != ult: ult = e; diz('fase %d t %.1f vel %.0f' % (g('FasePrisao'), g('FaseT'), v), 'andando', a, 'chegou', g('NoCarroPol'))
            if n % 14 == 0: yield from foto('preso_%02d' % (n // 14))
        if g('Tela') == 6: break
    diz('andando no lugar por %.1f s (esperado menos de 0.6)' % ruim, 'tela', g('Tela'))


def meu_carro(numero=1):
    return [z for z in todos(CAR) if g('Origem', z) == 2 and g('Numero', z) == numero][0]


def espera_visto(seg=60):
    chama('ChamaPolicia', J.get_actor_location()); t0 = time.time()
    while time.time() - t0 < seg and not g('TemVisto') and not g('FasePrisao'): yield .25; poe_var('Vida', 100.0)
    diz('  marcado', g('TemVisto'), 'em %.0f s' % (time.time() - t0), 'aviso', g('Aviso'))


def espera_preso(seg=75, tela=True):
    t0 = time.time(); viu = False
    while time.time() - t0 < seg:
        yield .25
        if g('OrdemEm') > 0 and not g('Rendido'): chama('Responde', 1)
        viu = viu or g('Revista')
        if g('Tela') == 6: break
    diz('  preso/morto: tela', g('Tela'), 'em %.0f s' % (time.time() - t0), 'revista', viu, 'Levou', g('Levou')); yield .8


def apre_caso(k, nome, esperado):
    n = len(g('ApCarros')); diz('  %s: Levou %d (esperado %d), modo do carro %d, no reboque %d, porta-malas %s, conta %s' % (nome, g('Levou'), esperado, g('Modo', k), n, list(g('BauNome')), list(g('ApValor')))); yield from foto('ap_' + nome); yield 7; diz('  saiu: tela', g('Tela'), 'aviso', g('Aviso'))


def apreende11():
    """carro apreendido: $env:CASO = preso (carro comprado, visto) | morto (comprado, morre dentro) | roubado (morre dentro) | naovisto (preso longe da vista do carro) | largado (foge a pe) | despista"""
    caso = os.environ.get('CASO', 'preso'); yield from comeca(True); chama('Ganha', 17); yield .5; k = meu_carro(); q = chao(650, 136)
    if caso == 'roubado': k = next(c for c in todos(CAR) if g('Origem', c) == 1 and g('Modelo', c) == 'sedan2010') if any(g('Origem', c) == 1 and g('Modelo', c) == 'sedan2010' for c in todos(CAR)) else next(c for c in todos(CAR) if g('Origem', c) == 1)
    vai(q); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=k); k.set_editor_property('Ligado', True); yield .4; chama('EntraCarro', k); yield .5; chama('NoBau', 'TV', 900); chama('NoBau', 'Notebook', 700); diz(caso, 'carro', g('Modelo', k), 'origem', g('Origem', k), 'no porta-malas', list(g('BauNome')))
    if caso in ('morto', 'roubado'): chama('FerirPor', 500.0, 2); yield from espera_preso(20); yield from apre_caso(k, caso, 1 if caso == 'morto' else 2)
    if caso == 'preso':
        yield from espera_visto(); yield from espera_preso(); yield from apre_caso(k, caso, 1)
        s = [a for a in G.get_all_actors_with_tag(W, 'SaidaDelegacia')][0].get_actor_location(); vai(s + unreal.Vector(2600, 1050, 0), 0); olha(s + unreal.Vector(2600, 1400, 0)); yield .8; yield from aperta('E'); yield .5; diz('  balcao', g('Loja'), list(g('Linhas'))); yield from foto('ap_conta'); chama('Clica', 0); yield .5; diz('  sem dinheiro: no reboque', len(g('ApCarros')), g('Aviso')); chama('Guarda', 'Dinheiro', 9000); d0 = g('Dinheiro'); chama('Clica', 0); yield 1; diz('  pagou', d0 - g('Dinheiro'), 'no reboque', len(g('ApCarros')), 'modo', g('Modo', k), 'a %.0f m' % dist(k), 'porta-malas', list(g('BauNome')))
    if caso == 'naovisto':
        chama('SaiCarro'); yield .5; vai(q + unreal.Vector(0, 1500, 0), 100); chama('ChamaPolicia', J.get_actor_location()); yield from espera_preso(); yield from apre_caso(k, caso, 0)
    if caso == 'largado':
        yield from espera_visto(); chama('SaiCarro'); t0 = time.time(); longe = q + unreal.Vector(0, 6500, 0); vai(chao(650, 137 + 65)); fim = None
        while time.time() - t0 < 60 and g('TemVisto'): yield .5; poe_var('Vida', 100.0); poe_var('OrdemEm', 0.0)
        diz('  largou: marcado', g('TemVisto'), 'em %.0f s' % (time.time() - t0), 'modo do carro', g('Modo', k), 'no reboque', len(g('ApCarros')), 'porta-malas', list(g('BauNome')), 'aviso', g('Aviso'), 'dist %.0f' % dist(k)); yield from foto('ap_largado')
    if caso == 'despista':
        yield from espera_visto(); chama('Despistou'); yield 1; diz('  despistou: marcado', g('TemVisto'), 'modo', g('Modo', k), 'porta-malas', list(g('BauNome')))


def escopeta11():
    """recarga da escopeta: um cartucho de cada vez; para se atirar; acaba junto com a municao; trocar de arma cancela"""
    yield from comeca(True, 2); vai(chao(650, 136)); [p.set_actor_tick_enabled(False) for p in g('Pessoas')]; yield .5; pr = lambda: (list(g('Pente'))[2], list(g('Reserva'))[2])
    def poe(p, r): a = list(g('Pente')); a[2] = p; poe_var('Pente', a); a = list(g('Reserva')); a[2] = r; poe_var('Reserva', a)
    J.set_actor_rotation(unreal.Rotator(0, 0, 0), True); PC.set_control_rotation(unreal.Rotator(0, 0, 0)); yield .5; c = J.get_actor_location(); d, dr = J.get_actor_forward_vector(), J.get_actor_right_vector()
    v_ = foto_de(c + d * 150 - dr * 190 + unreal.Vector(0, 0, 45), c + d * 15 + unreal.Vector(0, 0, 25)); poe(0, 20); t0 = time.time(); baixa('R'); yield .1; solta('R'); ant = None; fotos = [.12, .42, .56, .70, .80, 1.02, 3.95, 4.1, 4.3]; hist = []
    while time.time() - t0 < 7 and (g('Recarregando') or time.time() - t0 < .3):
        if pr() != ant: ant = pr(); hist.append((round(time.time() - t0, 2),) + ant)
        if fotos and time.time() - t0 > fotos[0]: con_('shot'); diz('FOTO ec_%02d' % round(fotos.pop(0) * 10))
        yield 0
    diz('cheia em %.1f s' % (time.time() - t0), hist, 'cartucho na mao', g('Cartucho').is_visible()); yield .6; con_('shot'); diz('FOTO ec_fim'); yield .3; v_()
    poe(0, 2); yield from aperta('R'); t0 = time.time()
    while g('Recarregando') and time.time() - t0 < 6: yield 0
    diz('so 2 cartuchos:', pr(), 'em %.1f s' % (time.time() - t0)); yield .3
    poe(0, 10); yield from aperta('R'); yield 1.3; diz('no meio', pr()); t0 = time.time(); baixa('DIR'); baixa('ESQ'); yield .2; a = pr()
    while g('Recarregando') and time.time() - t0 < 4: yield 0
    diz('clicou para atirar: parou em %.1f s com' % (time.time() - t0), pr()); yield .5; diz('atirou', pr()); solta('ESQ'); solta('DIR'); yield .5
    poe(0, 10); yield from aperta('R'); yield .8; chama('TrocaArma', 0); yield .4; diz('trocou de arma: recarregando', g('Recarregando'), 'fase', g('CartF'), 'cartucho', g('Cartucho').is_visible(), pr())

def tirocarro11():
    """quantos tiros de verdade cada arma precisa para destruir o carro (vida 100)"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [c for c in g('Viaturas') if g('Policia', c)]]; q = chao(710, 132); c = next(c for c in todos(CAR) if g('Origem', c) == 1); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c)
    for arma, nome in ((1, 'pistola'), (2, 'escopeta'), (4, 'fuzil')):
        yield from pega_arma(arma); c.set_editor_property('VidaC', 100.0); vai(q + unreal.Vector(0, -480, 0), 100); PC.set_control_rotation(unreal.Rotator(0, -9, 90)); J.set_actor_rotation(unreal.Rotator(0, 0, 90), True); baixa('DIR'); yield .9; olha(c, -11); a = list(g('Pente')); a[arma] = g('CapPente')[arma]; poe_var('Pente', a); v = g('VidaC', c); n0 = list(g('Pente'))[arma]; t0 = time.time(); baixa('ESQ')
        while time.time() - t0 < 6 and list(g('Pente'))[arma] > n0 - 6:
            if arma < 3: solta('ESQ'); yield .1; baixa('ESQ')
            yield 0
        solta('ESQ'); n = n0 - list(g('Pente'))[arma]; per = (v - g('VidaC', c)) / max(1, n); diz(nome, n, 'tiros, vida do carro', round(v), '->', round(g('VidaC', c), 1), '= %.1f por tiro, %.0f tiros para destruir' % (per, 100 / per if per else -1)); solta('DIR'); yield .5
    yield from foto('tirocarro')

def escopeta_perto():
    """a recarga da escopeta de perto e em camera lenta"""
    yield from comeca(True, 2); vai(chao(650, 136)); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; J.set_actor_rotation(unreal.Rotator(0, 0, 0), True); PC.set_control_rotation(unreal.Rotator(0, 0, 0)); yield .5; c = J.get_actor_location(); d, dr = J.get_actor_forward_vector(), J.get_actor_right_vector()
    a = list(g('Pente')); a[2] = 4; poe_var('Pente', a); a = list(g('Reserva')); a[2] = 9; poe_var('Reserva', a); v_ = foto_de(c + d * 105 - dr * 95 + unreal.Vector(0, 0, 25), c + d * 28 + unreal.Vector(0, 0, 22)); PC.get_hud().set_editor_property('show_hud', False); yield .3; baixa('R'); yield .1; solta('R'); con_('slomo 0.1'); i = 0; ult = None; t0 = time.time()
    while g('Recarregando') and time.time() - t0 < 40:
        k = (g('CartF'), int(g('CartT') / .1))
        if k != ult and i < 16 and list(g('Pente'))[2] < 6 or k[0] == 3 and k != ult: ult = k; i += 1; diz('FOTO ep_%02d' % i, ); con_('shot'); diz('quadro', i, 'fase', k[0], 'em %.2f' % g('CartT'), 'cartucho', g('Cartucho').is_visible(), 'pente', list(g('Pente'))[2])
        yield 0
    con_('slomo 1'); yield .5; v_()

def pula11():
    """seta de GPS nos dois mapas (a pe e no carro, girando); sair do carro parado, devagar e correndo: vida perdida, rolar, o carro seguir sozinho; morrer pulando"""
    yield from comeca(True); con_ = lambda x: unreal.SystemLibrary.execute_console_command(W, x); q = chao(710, 132); c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [v for v in g('Viaturas') if g('Policia', v)]]; vai(q)
    for y in (0, 120, 225): J.set_actor_rotation(unreal.Rotator(0, 0, y), True); PC.set_control_rotation(unreal.Rotator(0, -8, y)); yield .5; yield from foto('gps_%d' % y); diz('virado para', y, 'seta', round(g('SetaG', PC.get_hud())))
    chama('MudaTela', 7); yield .5; yield from foto('gps_mapa'); chama('MudaTela', 1); yield .3
    for alvo in (100, 700, 1700, 2600):
        poe_var('Vida', 100.0); poe_var('Procurado', 0); chama('Estaciona', unreal.Transform(q + unreal.Vector(-6000 if alvo > 1000 else 0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); chama('EntraCarro', c); yield .6
        t0 = time.time(); c.set_editor_property('Vel', float(alvo)); baixa('W'); yield .25; solta('W')
        if alvo == 1700: yield from foto('gps_carro')
        v = g('Vel', c); p0 = c.get_actor_location(); yield from aperta('E'); yield .5; diz('saiu a %.0f km/h: vida %.0f, caido %s, cena %s, carro segue %s a %.0f km/h' % (v * .036, g('Vida'), g('CaidoAte') > 0, g('CenaC'), g('Solto', c), g('Vel', c) * .036)); yield from foto('pula_%d' % alvo); yield .5; yield from foto('pula_%d_b' % alvo); yield .9; yield from foto('pula_%d_c' % alvo); yield 2.6
        diz('   depois: em pe %s, carro andou %.0f m e parou %s, dirigindo %s, visivel %s' % (g('CaidoAte') == 0, (c.get_actor_location() - p0).length() / 100, abs(g('Vel', c)) < 1, g('Dirigindo'), J.get_component_by_class(unreal.SkeletalMeshComponent).is_visible())); a = J.get_actor_location(); yield from anda(.8); diz('   anda depois: %.0f cm' % (J.get_actor_location() - a).length())
    poe_var('Vida', 10.0); chama('Estaciona', unreal.Transform(q + unreal.Vector(-3000, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); chama('EntraCarro', c); yield .5; c.set_editor_property('Vel', 1700.0); yield .1; yield from aperta('E'); yield 1; diz('com vida 10: vida %.0f fase %s motivo %s' % (g('Vida'), g('FasePrisao'), g('Motivo'))); yield 5; yield from foto('pula_morte')


def sinal12():
    """de dia os carros param no vermelho e andam no verde; com tiro furam o sinal. Fotos do cruzamento"""
    yield from comeca(False); P = [q for q in json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/cidade/semaforos.json'))]; IN = J.get_actor_location(); MU = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeHora', 11.0, o=MU); chama('PoeChuva', 0.0, o=MU)
    ag = lambda: unreal.GameplayStatics.get_time_seconds(W); fase = lambda f: (ag() + f) % 28; SR, SD, SF = g('SinRota', MU), g('SinDist', MU), g('SinFase', MU); diz('paradas no mundo', len(SR)); mundo_xy = lambda p: unreal.Vector((p[0] - 1008) * 100, 0, 0); L_ = json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/mapa/layout.json', encoding='utf-8'))['tam']; wx = lambda p: ((p[0] - L_[0] / 2) * 100, (p[1] - L_[1] / 2) * 100)
    c0 = min(P, key=lambda c: math.dist(wx(c['p']), (IN.x, IN.y))); x, y = wx(c0['p']); b = math.radians(c0['bracos'][0]['g'] + 45); vai(chao(c0['p'][0] + 13 * math.cos(b), c0['p'][1] + 13 * math.sin(b))); yield 1.0
    [p.set_actor_tick_enabled(False) for p in g('Pessoas')]; cs = [c for c in todos(CAR) if not g('Origem', c)]; ant = {}; furou = passou = paradas = 0; buz = 0
    for et, dur in (('calmo', 50), ('tumulto', 22)):
        furou = passou = 0; parado = set(); t0 = time.time()
        while time.time() - t0 < dur:
            if et == 'tumulto': poe_var('Barulho', ag() + 2)
            for i, c in enumerate(cs):
                if g('Modo', c): continue
                r = g('Rota', c); d = g('Dist', c) + g('Ext', c).x; k = (i, r.get_name()); a = ant.get(k); ant[k] = d
                if a is None or not 0 <= d - a < 600: ant['n%d' % i] = (time.time(), d); continue
                for q in range(len(SR)):
                    if SR[q] == r:
                        if a < SD[q] <= d: passou += 1; f = fase(SF[q]); medo = g('MedoAte', c) > ag() or g('Alerta', c); furou += f > 13.6 and (et != 'calmo' or not medo); (f > 13.6 and et == 'calmo' and not medo) and diz('   furou', c.get_actor_label(), 'fase %.1f' % f, 'vel', round(g('Vel', c)), 'surgiu ha %.1f s e %.0f m, a %.0f m do jogador' % (time.time() - ant['n%d' % i][0], (d - ant['n%d' % i][1]) / 100, (c.get_actor_location() - J.get_actor_location()).length() / 100))
                        if 0 <= SD[q] - d < 250 and g('Vel', c) < 20: parado.add((i, q))
            if et == 'calmo' and int(time.time() - t0) in (6, 20, 34) and not ant.get(int(time.time() - t0)): ant[int(time.time() - t0)] = 1; e_ = unreal.Vector(x, y, J.get_actor_location().z + 200); v_ = foto_de(J.get_actor_location() + unreal.Vector(900 * math.cos(b), 900 * math.sin(b), 350), e_); yield .1; yield from foto('si_%d' % int(time.time() - t0)); v_()
            yield 0
        diz(et, 'procurado', g('Procurado'), ': passaram', passou, 'com sinal fechado', furou, 'pararam no vermelho', len(parado))


def poste12():
    """um semaforo visto pelo motorista nas tres cores: a foto tem de bater com a fase calculada"""
    yield from comeca(False); MU = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeHora', 11.0, o=MU); chama('PoeChuva', 0.0, o=MU); [p.set_actor_tick_enabled(False) for p in g('Pessoas')]; ag = lambda: unreal.GameplayStatics.get_time_seconds(W)
    PS = json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/testes/semaforos_postes.json')); a = min(PS, key=lambda q: math.dist(q[:2], (775, 217))); vai(chao(a[0] + 9, a[1] + 9)); yield 1
    r = math.radians(a[3]); p = V(a[0] - 0, a[1], a[2] * 100 + 380) + unreal.Vector(-math.sin(r) * 200, math.cos(r) * 200, 0); de = p + unreal.Vector(math.cos(r) * 1100, math.sin(r) * 1100, -150)
    for n, x in (('verde', 5), ('amarelo', 11.6), ('vermelho', 20)):
        while abs((ag() + a[4]) % 28 - x) > .3: yield 0
        v_ = foto_de(de, p); yield .1; diz(n, 'fase %.1f' % ((ag() + a[4]) % 28)); yield from foto('po_' + n); v_()
    chama('PoeHora', 22.0, o=MU); yield 4; v_ = foto_de(de + unreal.Vector(math.cos(r) * 900, math.sin(r) * 900, 0), p); yield .3; diz('noite fase %.1f' % ((ag() + a[4]) % 28)); yield from foto('po_noite'); v_()


def noite12():
    """de noite: quantos carros na rua, farois acesos nos que andam e apagados de dia; farol do carro do jogador. Fotos"""
    yield from comeca(True, 1); MU = todos('/Game/Roubo/BP_Mundo')[0]; q = chao(710, 132); cs = [c for c in todos(CAR) if not g('Origem', c)]; [p.set_actor_tick_enabled(False) for p in g('Pessoas')]
    def conta(n): a = [c for c in cs if g('Modo', c) < 3 and not c.get_editor_property('hidden')]; diz(n, 'carros comuns na rua', sum(not g('Policia', c) for c in a), 'viaturas', sum(g('Policia', c) for c in a), 'com farol', sum(g('Farol', c).is_visible() for c in a), 'de', len(a), 'quadros %.0f' % (1 / unreal.GameplayStatics.get_world_delta_seconds(W)))
    chama('PoeHora', 12.0, o=MU); chama('PoeChuva', 0.0, o=MU); yield 5; conta('dia:'); chama('PoeHora', 22.0, o=MU); yield 12; conta('noite, 12 s:'); yield from foto('no_rua'); perto = sorted((c for c in cs if g('Modo', c) == 0 and not c.get_editor_property('hidden')), key=lambda c: c.get_distance_to(J))[:3]
    for i, c in enumerate(perto):
        c.set_actor_tick_enabled(False); f, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); p = c.get_actor_location() + unreal.Vector(0, 0, 80); v_ = foto_de(p + f * 700 + r * 330 + unreal.Vector(0, 0, 90), p + f * 100); yield .15; yield from foto('no_frente_%d' % i); v_(); v_ = foto_de(p - f * 800 + r * 350 + unreal.Vector(0, 0, 160), p + f * 200); yield .15; yield from foto('no_tras_%d' % i); v_(); c.set_actor_tick_enabled(True); diz('  ', g('Modelo', c))
    c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); c.set_editor_property('Ligado', True); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); chama('EntraCarro', c); yield 1.0; diz('carro do jogador, farol', g('Farol', c).is_visible()); yield from foto('no_jogador'); chama('SaiCarro'); yield .6; diz('saiu, farol', g('Farol', c).is_visible()); chama('PoeHora', 12.0, o=MU); yield 14; conta('dia de novo:')


def delegacia12():
    """preso: a multa vira divida; entra na delegacia, fala com o agente, paga sem e com dinheiro; a divida fica no jogo salvo. Fotos"""
    yield from comeca(True); poe_var('Banco', 0); poe_var('Procurado', 1); poe_var('Multa', 500); poe_var('Motivo', 1); chama('Solta'); yield 2; diz('saiu: multa', g('DividaM'), 'divida do hospital', g('Divida'), g('Aviso')); [p.set_actor_tick_enabled(False) for p in g('Pessoas')]
    c = next(a for a in todos('/Game/Roubo/BP_Coisa') if g('Loja', a) == 27); f = c.get_actor_forward_vector(); f = unreal.Vector(-f.y, f.x, 0); p0 = c.get_actor_location(); at = lambda d: p0 - f * d; fundo = lambda: ((J.get_actor_location() - p0).x * f.x + (J.get_actor_location() - p0).y * f.y) / 100
    diz('nasceu a %.1f m do balcao' % -fundo()); olha(p0, 0); yield 1; yield from foto('de_frente'); yield from anda(7); yield .5; diz('andou ate %.2f m do balcao' % -fundo()); yield from foto('de_dentro')
    for _ in range(3): J.jump(); yield from anda(.9)
    diz('pulando no balcao: %.2f m' % -fundo()); vai(p0 - f * 75, 0); olha(p0 + f * 100, 0); yield .8; estado('balcao'); yield from aperta('E'); yield .5; diz('tela', g('Tela'), 'loja', g('Loja'), g('Titulo'), list(g('Linhas'))); yield from foto('de_tela')
    poe_var('Dinheiro', 0); chama('Clica', 0); yield .3; diz('sem dinheiro: multa', g('DividaM'), g('Aviso')); poe_var('Dinheiro', 2000); chama('Clica', 0); yield .3; diz('pagou: multa', g('DividaM'), 'dinheiro', g('Dinheiro'), g('Aviso')); chama('Clica', 0); yield .3; diz('de novo', g('Aviso'), g('Dinheiro'))
    chama('MudaTela', 1); yield .3; poe_var('DividaM', 777); chama('SalvaJogo', False); poe_var('DividaM', 0); yield .3; chama('CarregaJogo'); yield .5; diz('multa depois de salvar e carregar', g('DividaM')); vai(at(75), 0); v_ = foto_de(at(480) + unreal.Vector(0, 0, 90), p0 + f * 60); yield .8; yield from foto('de_agente'); v_()


def policias12():
    """as tres policias: que farda, quantos e quanta vida vem com mascara, pistola, escopeta e fuzil; nenhuma outra farda na cidade"""
    yield from comeca(True); MU = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeHora', 12.0, o=MU); chama('PoeChuva', 0.0, o=MU); nm = lambda c: str(c.get_skeletal_mesh_asset().get_name()) if c.get_skeletal_mesh_asset() else '-'; from collections import Counter
    diz('viaturas', Counter(g('Modelo', c) for c in g('Viaturas'))); diz('fardas na cidade', Counter(nm(s) for a in G.get_all_actors_of_class(W, unreal.Actor) for s in a.get_components_by_class(unreal.SkeletalMeshComponent) if 'Police' in nm(s)))
    vai(chao(710, 132)); yield .5
    for cal, n in ((0, 'mascara'), (1, 'pistola'), (2, 'escopeta'), (4, 'fuzil')):
        poe_var('Procurado', 0); poe_var('Vida', 100.0); chama('ChamaPolicia', J.get_actor_location()) if cal < 0 else None; poe_var('Calibre', cal); poe_var('Frota', {0: 1, 1: 1, 2: 2, 4: 3}[cal]); poe_var('Procurado', 1); poe_var('UltimoVisto', J.get_actor_location()); chama('MandaViatura'); v = g('Escolhida'); v.call_method('Chega', ()); yield .8
        ps = [p for p in todos(POL) if g('Carro', p) == v]; diz(n, g('Modelo', v), len(ps), Counter(nm(p.get_component_by_class(unreal.SkeletalMeshComponent)) for p in ps), 'vida', {g('Vida', p) for p in ps}, 'sentado', nm(next(s for s in v.get_components_by_class(unreal.SkeletalMeshComponent) if s.get_name() == 'Motorista')))
        c = v.get_actor_location(); fr = v.get_actor_forward_vector(); [p.set_actor_tick_enabled(False) for p in ps]; v_ = foto_de(c + fr * 750 + v.get_actor_right_vector() * 330 + unreal.Vector(0, 0, 230), c + unreal.Vector(0, 0, 60)); yield .8; yield from foto('po3_' + n); v_(); [p.destroy_actor() for p in ps]


def tela12():
    """fotos da tela do jogo: em casa, com fuzil no modo roubo, colete e aviso, dirigindo, de noite em area perigosa; confere o dia da semana"""
    yield from comeca(False); MU = todos('/Game/Roubo/BP_Mundo')[0]; [p.set_actor_tick_enabled(False) for p in g('Pessoas')]; chama('PoeHora', 12.0, o=MU); chama('PoeChuva', 0.0, o=MU); yield 1; yield from foto('te_casa')
    poe_var('ColTipo', 2); poe_var('Colete', 70.0); poe_var('Sede', 14.0); poe_var('Fome', 47.0); chama('BotaMascara', True); yield 1; yield from pega_arma(4); chama('Avisa', 'MODO ROUBO: segure Tab para escolher arma ou item. F manda deitar no chão'); yield .5; yield from foto('te_fuzil')
    yield from pega_arma(2); vai(chao(710, 132)); yield 1; yield from foto('te_escopeta'); yield from pega_arma(1); yield .4; poe_var('Procurado', 1); poe_var('Ligando', True); yield .15; yield from foto('te_procurado'); poe_var('Procurado', 0); poe_var('Ligando', False)
    c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); chama('Estaciona', unreal.Transform(chao(710, 132) + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); chama('EntraCarro', c); yield 1.5; yield from foto('te_carro'); chama('SaiCarro'); yield 1
    d0 = g('DiaS', MU); chama('PoeHora', 23.995, o=MU); yield 3; diz('dia', d0, '->', g('DiaS', MU), 'hora %.2f' % g('Hora', MU)); chama('PoeHora', 22.0, o=MU); d1 = g('DiaS', MU); chama('Dorme', o=MU); diz('dormiu 22h:', d1, '->', g('DiaS', MU), g('Hora', MU)); chama('SalvaJogo', False); d2 = g('DiaS', MU); MU.set_editor_property('DiaS', 0); chama('CarregaJogo'); diz('salvo', d2, 'carregado', g('DiaS', MU)); chama('PoeHora', 22.0, o=MU); yield 2; yield from foto('te_noite')


def senta11():
    """entra e sai do mesmo carro de todos os jeitos, so com as teclas, e mede a cabeca do motorista (em pe passa de 140). No fim, mexe em Vel por fora para ver se e isso que o poe em pe"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [v for v in g('Viaturas') if g('Policia', v)]]; q = chao(710, 132); IT = unreal.MathLibrary.inverse_transform_location
    c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); c.set_editor_property('Ligado', True)
    def ve(n):
        M = g('Motorista', c); h = IT(c.get_actor_transform(), M.get_socket_location('Bip01-Head')); diz('%-28s %.0f km/h cabeca %.0f cm %s, tocando %s, posicao %.2f, visivel %s, dirigindo %s' % (n, g('Vel', c) * .036, h.z, 'EM PE' if h.z > 140 else 'sentado', M.is_playing(), M.get_position(), M.is_visible(), g('Dirigindo')))
    for i in range(4):
        chama('Estaciona', unreal.Transform(q + unreal.Vector(-6000, 0, 5), unreal.Rotator(0, 0, 0)), o=c); poe_var('Vida', 100.0); yield .3
        if i == 3: vai(q + unreal.Vector(-6000, -230, 0)); yield .6; yield from aperta('E'); yield 5
        else: chama('EntraCarro', c); yield .3
        if not g('Ligado', c): c.set_editor_property('Ligado', True); diz('   (motor ligado por fora)')
        ve('entrou %d' % i); baixa('W'); yield 1.6; ve('   andando'); solta('W')
        if i == 0: yield from foto('se_teclas')
        if i < 3:
            yield from aperta('E'); yield 1.2; diz('   saindo: algema a vista', g('Algemas').is_visible(), 'cartucho', g('Cartucho').is_visible()); yield 3.4; diz('   saiu: algema a vista', g('Algemas').is_visible(), 'cartucho', g('Cartucho').is_visible(), 'mochila', g('Costas').is_visible())
    c.set_editor_property('Vel', 900.0); yield .3; ve('depois de mexer em Vel'); yield from foto('se_mexido')


def batida11():
    """bate de frente num muro em varias velocidades: vida perdida e morte dentro do carro"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; q = chao(710, 132); c = next(c for c in todos(CAR) if g('Origem', c) and g('Modelo', c) == 'sedan2010'); alvo = next(x for x in todos(CAR) if g('Origem', x) and g('Modelo', x) == 'van')
    for v in (900, 1400, 1700, 2100, 2500, 2700):
        poe_var('Vida', 100.0); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 90)), o=alvo); chama('Estaciona', unreal.Transform(q + unreal.Vector(-1500, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); chama('EntraCarro', c); yield .6
        c.set_editor_property('Vel', float(v)); t0 = time.time()
        while time.time() - t0 < 3 and g('Vel', c) > 0: yield 0
        yield .3; diz('%.0f km/h: vida %.0f, carro %.0f, dirigindo %s, fase %s motivo %s' % (v * .036, g('Vida'), g('VidaC', c), g('Dirigindo'), g('FasePrisao'), g('Motivo'))); yield from foto('ba_%d' % v)
        if g('FasePrisao') == 5:
            yield 4; diz('   tela', g('Tela'), 'dirigindo', g('Dirigindo')); yield from foto('ba_morte'); yield 7; diz('   hospital: vida %.0f fase %s dirigindo %s visivel %s' % (g('Vida'), g('FasePrisao'), g('Dirigindo'), J.get_component_by_class(unreal.SkeletalMeshComponent).is_visible())); yield from foto('ba_hospital'); a = J.get_actor_location(); yield from anda(1); diz('   anda %.0f cm' % (J.get_actor_location() - a).length()); break
        chama('SaiCarro'); yield .3


def ferido11():
    """menos de 30 de vida: manca, nao corre; comida nao cura; bandagem +20, kit +60; volta a correr. Fotos"""
    yield from comeca(True); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; q = chao(710, 132); vai(q); M = J.get_component_by_class(unreal.SkeletalMeshComponent); vel = lambda: J.get_velocity().length()
    def corre(nome):
        vai(q); PC.set_control_rotation(unreal.Rotator(0, -8, 0)); baixa('SHIFT'); yield from anda(1.6); v = vel(); yield from foto('fe_' + nome); solta('SHIFT'); diz(nome, 'vida %.0f manco %s correndo a %.0f cm/s com %s' % (g('Vida'), g('Manco'), v, M.get_anim_instance().get_class().get_name() if M.get_anim_instance() else None)); yield .6
    for v in (100, 31, 29): poe_var('Vida', float(v)); yield .3; yield from corre('v%d' % v)
    yield .5; yield from foto('fe_parado'); yield 8; diz('8 s sem curar: vida %.1f' % g('Vida')); Q = g('Qtd'); Q[11] = 3; Q[23] = 2; Q[12] = 1; poe_var('Qtd', Q); R_ = g('Rd'); R_[1], R_[2], R_[3] = 11, 23, 12; poe_var('Rd', R_)
    for casa, nome in ((3, 'sanduiche'), (1, 'bandagem'), (2, 'kit')):
        if nome == 'kit': poe_var('Vida', 12.0); yield .3
        a = g('Vida'); chama('UsaRoda', casa); yield 1.4
        if nome == 'bandagem':
            b = J.get_actor_location(); f = J.get_actor_forward_vector(); v_ = foto_de(b + f * 190 + unreal.Vector(0, 0, 60), b + unreal.Vector(0, 0, 30)); yield .3; unreal.SystemLibrary.execute_console_command(W, 'shot'); diz('FOTO fe_bandagem'); yield .3; v_()
        diz('   som tocando', J.get_editor_property('SomAcao').is_playing(), 'acao', g('Acao')); yield 5; diz(nome, 'vida %.0f -> %.0f, manco %s' % (a, g('Vida'), g('Manco')))
    yield from corre('curado')


def estrago11():
    """o carro ferido aos poucos (fotos dos dois lados), portas montadas, explosao, conserto; pneu furado andando: faisca, velocidade e para que lado puxa, no jogador e no transito"""
    yield from comeca(True, 1); con_ = lambda x: unreal.SystemLibrary.execute_console_command(W, x); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [v for v in g('Viaturas') if g('Policia', v)]]; q = chao(710, 132); ms = {g('Modelo', c): c for c in todos(CAR) if g('Origem', c)}; vai(q + unreal.Vector(-1500, 0, 0))
    for n in (os.environ.get('SO_CARRO') or 'sedan2010,jipe_g,van,sedan80s').split(','):
        c = ms[n]; chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); yield .3; b = c.get_actor_location(); PC.get_hud().set_editor_property('show_hud', False)
        for k, perde in ((90, 10), (60, 30), (30, 30), (8, 22)):
            chama('Danifica', float(perde), o=c)
            if k == 30: chama('MontaPortas', o=c)
            yield .2; v_ = foto_de(b + unreal.Vector(430, -330, 130), b + unreal.Vector(20, 0, 60)); yield .5; con_('shot'); diz('FOTO es_%s_%d' % (n, k)); yield .3; v_()
        diz(n, 'vida', round(g('VidaC', c), 1), 'materiais', sorted({c.get_editor_property('Carroceria').get_material(i).get_base_material().get_name() for i in range(c.get_editor_property('Carroceria').get_num_materials())}))
        chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); yield .2; diz('   novo de novo:', sorted({c.get_editor_property('Carroceria').get_material(i).get_base_material().get_name() for i in range(c.get_editor_property('Carroceria').get_num_materials())})); chama('Guarda', o=c)
    c = ms['sedan2010']; PC.get_hud().set_editor_property('show_hud', True)
    for k in (1, 3):
        chama('Estaciona', unreal.Transform(q + unreal.Vector(-6000, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); chama('EntraCarro', c); yield .5; c.set_editor_property('Vel', 1500.0); baixa('W'); yield .3; chama('Fura', k, o=c); y0 = c.get_actor_rotation().yaw; vis = 0; tot = 0; t0 = time.time()
        while time.time() - t0 < 3: tot += 1; vis += g('Faisca', c).is_visible(); yield 0
        b = c.get_actor_location(); fr, ri = c.get_actor_forward_vector(), c.get_actor_right_vector(); v_ = foto_de(b - fr * 330 + ri * (300 if k == 1 else -300) + unreal.Vector(0, 0, 90), b + unreal.Vector(0, 0, 30)); yield 0; yield 0; con_('shot'); diz('FOTO fa_%d' % k); yield 0; yield 0; v_(); diz('furou a %s da frente a 54 km/h: agora %.0f km/h, virou %.0f graus (positivo = direita), faisca em %.0f%% dos quadros' % ('direita' if k == 1 else 'esquerda', g('Vel', c) * .036, c.get_actor_rotation().yaw - y0, 100 * vis / tot)); solta('W'); chama('SaiCarro'); yield .5
    ts = sorted([x for x in todos(CAR) if g('Modo', x) == 0 and not g('Policia', x) and g('Vel', x) > 500], key=dist)[:1]
    for x in ts:
        v0 = g('Vel', x); chama('Fura', 1, o=x); t0 = time.time(); vis = tot = 0
        while time.time() - t0 < 5: vai(x.get_actor_location() - x.get_actor_right_vector() * 500, 100); tot += 1; vis += g('Faisca', x).is_visible(); yield 0
        diz('transito: %.0f km/h -> %.0f km/h, desvio %.0f cm, faisca %.0f%%' % (v0 * .036, g('Vel', x) * .036, g('Desvio', x), 100 * vis / tot))


def imagem11():
    """fotos da cidade em tres horas do dia e quadros por segundo"""
    yield from comeca(False); mu = todos('/Game/Roubo/BP_Mundo')[0]; diz('escala da imagem', unreal.SystemLibrary.get_console_variable_float_value('r.ScreenPercentage'), 'qualidade', g('Qualidade'))
    for nome, x, y, yaw in (('rua', 650, 136, 20), ('bairro', 710, 132, 200)):
        vai(chao(x, y)); PC.set_control_rotation(unreal.Rotator(0, -6, yaw)); J.set_actor_rotation(unreal.Rotator(0, 0, yaw), True)
        for h in (9.0, 14.0, 17.6, 22.0):
            mu.set_editor_property('Hora', h); mu.set_editor_property('TC', 9.0); yield 2.5; t0 = time.time(); k = 0
            while time.time() - t0 < 1.5: k += 1; yield 0
            yield from foto('im_%s_%d' % (nome, h)); diz(nome, h, 'quadros por segundo %.0f' % (k / 1.5))


def braco_mede():
    """grava testes/braco_jogo.json: onde fica cada osso (no espaco do corpo) com cada arma na mira, olhando reto. Lido por personagens/ue_20_braco.py"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; vai(chao(650, 136)); M0 = J.get_component_by_class(unreal.SkeletalMeshComponent); R = {}; CS = unreal.RelativeTransformSpace.RTS_COMPONENT; ossos = [str(M0.get_bone_name(i)) for i in range(M0.get_num_bones())]
    for n, k in ((1, 'pistola'), (2, 'escopeta'), (4, 'fuzil')):
        PC.set_control_rotation(unreal.Rotator(0, 0, 0)); yield from pega_arma(n); yield .5; baixa('DIR'); yield 1.6; R[k] = {}
        for o in ossos: x = M0.get_socket_transform(o, CS); q = x.rotation if isinstance(x.rotation, unreal.Quat) else x.rotation.quaternion(); R[k][o] = [list(x.translation.to_tuple()), [q.x, q.y, q.z, q.w]]
        solta('DIR'); yield .4
    json.dump(R, open(P + 'Ferramentas/testes/braco_jogo.json', 'w')); diz('gravou', {k: len(v) for k, v in R.items()})


def braco11():
    """o braco esquerdo de perto em cada arma: parado, andando, mirando e recarregando; mede a dobra do cotovelo e do pulso e a torcao da mao em relacao ao antebraco"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]; con_ = lambda x: unreal.SystemLibrary.execute_console_command(W, x); PC.get_hud().set_editor_property('show_hud', False); M0 = J.get_component_by_class(unreal.SkeletalMeshComponent); casa = chao(650, 136)
    def mede(t):
        o = {k: M0.get_socket_transform(n) for k, n in dict(u='Bip01-L-UpperArm', f='Bip01-L-Forearm', h='Bip01-L-Hand').items()}; u, f, h = (o[k].translation for k in 'ufh'); ex = lambda k, v: unreal.MathLibrary.transform_direction(o[k], v); a = (f - u).normal(); b = (h - f).normal(); ang = lambda p, q: round(math.degrees(math.acos(max(-1, min(1, p.dot(q))))))
        def tor(k1, k2):      # giro em volta do antebraco entre os dois ossos
            p, q = ex(k1, unreal.Vector(0, 0, 1)), ex(k2, unreal.Vector(0, 0, 1)); p = (p - b * p.dot(b)).normal(); q = (q - b * q.dot(b)).normal(); return round(math.degrees(math.atan2(p.cross(q).dot(b), p.dot(q))))
        diz('  %-20s cotovelo dobra %d  pulso dobra %d  torcao braco-antebraco %d  antebraco-mao %d' % (t, ang(a, b), ang(b, ex('h', unreal.Vector(1, 0, 0))), tor('u', 'f'), tor('f', 'h')))
    def clica(n):
        mede(n); c = osso('Bip01-L-Forearm'); fr, ri = J.get_actor_forward_vector(), J.get_actor_right_vector(); v_ = foto_de(c - ri * 105 + fr * 60 + unreal.Vector(0, 0, 10), c + ri * 10); yield 0; yield 0; con_('shot'); diz('FOTO br_' + n); yield 0; yield 0; v_()
    for n in (0, 1, 2, 4):
        vai(casa); J.set_actor_rotation(unreal.Rotator(0, 0, 0), True); PC.set_control_rotation(unreal.Rotator(0, 0, 0)); yield from pega_arma(n); yield .8; yield from clica('%d_parado' % n); t1 = time.time()
        while time.time() - t1 < 1.0: J.add_movement_input(unreal.Vector(1, 0, 0), 1.0); yield 0
        mede('%d_andando' % n); c = osso('Bip01-L-Forearm') + unreal.Vector(12, 0, 0); v_ = foto_de(c + unreal.Vector(60, -105, 10), c); t1 = time.time(); con_('shot'); diz('FOTO br_%d_andando' % n)
        while time.time() - t1 < .1: J.add_movement_input(unreal.Vector(1, 0, 0), 1.0); yield 0
        v_(); yield .6
        if n:
            PC.set_control_rotation(unreal.Rotator(0, 0, 0)); baixa('DIR'); yield 1.0; yield from clica('%d_mira' % n); solta('DIR'); yield .5; a = list(g('Pente')); a[n] = 1; poe_var('Pente', a); a = list(g('Reserva')); a[n] = 30; poe_var('Reserva', a); yield from aperta('R', .1)
            for i in range(4): yield .22; yield from clica('%d_rec%d' % (n, i))
            t1 = time.time()
            while g('Recarregando') and time.time() - t1 < 8: yield .1
    PC.get_hud().set_editor_property('show_hud', True)


def furos11():
    """atira em cada pneu (de lado, dos dois lados), num carro do cenario, e dirige com pneu furado"""
    yield from comeca(True, 1); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + [c for c in g('Viaturas') if g('Policia', c)]]; q = chao(710, 132); ms = {g('Modelo', c): c for c in todos(CAR) if g('Origem', c)}; ML = unreal.MathLibrary
    def atira(ponto):
        t1 = time.time(); baixa('DIR')
        while time.time() - t1 < 1.1: PC.set_control_rotation(ML.find_look_at_rotation(PC.get_editor_property('player_camera_manager').get_camera_location(), ponto)); yield 0
        a = list(g('Pente')); a[1] = 12; poe_var('Pente', a); baixa('ESQ'); yield .1; solta('ESQ'); yield .35; solta('DIR'); yield .2
    for n in (os.environ.get('SO_CARRO') or 'sedan2010,jipe_g,van').split(','):
        c = ms[n]; chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); b = c.get_actor_location(); r = c.get_actor_right_vector(); v0 = g('VidaC', c)
        for k in (3, 2, 1):
            w = g('Roda%d' % (k + 1), c).get_world_location(); vai(unreal.Vector(w.x - 60, w.y + (-420 if k > 1 else 420), b.z), 100); yield .3; yield from atira(w); diz(n, 'atirou na roda', k, 'furos', list(g('Furos', c)), 'malha', g('Roda%d' % (k + 1), c).static_mesh.get_name(), 'arriou frente %.1f tras %.1f' % (g('AfF', c), g('AfT', c)), 'vida', round(g('VidaC', c)))
        bx = lambda i: g('Roda%d' % i, c); diz('   fundo de cada roda acima do chao', [round(bx(i).get_world_location().z - (.74 if g('Furos', c)[i - 1] else 1) * g('Raio', c) - q.z, 1) for i in (1, 2, 3, 4)])
        PC.get_hud().set_editor_property('show_hud', False); v_ = foto_de(b - r * 430 + unreal.Vector(120, 0, 95), b + unreal.Vector(0, 0, 40)); yield .3; con_('shot'); diz('FOTO fu_%s_1' % n); yield .3; v_(); PC.get_hud().set_editor_property('show_hud', True)
        w = b + unreal.Vector(0, 0, 90); vai(unreal.Vector(b.x, b.y - 420, b.z), 100); yield .3; yield from atira(w); diz('   tiro na porta: vida', round(v0), '->', round(g('VidaC', c), 1), 'furos', sum(g('Furos', c)))
        if n == 'sedan2010':
            c.set_editor_property('Ligado', True); chama('EntraCarro', c); yield .5; y0 = c.get_actor_rotation().yaw; mx = 0; baixa('W'); t0 = time.time()
            while time.time() - t0 < 4: mx = max(mx, g('Vel', c)); yield 0
            diz('   dirigindo com 3 furados: maxima %.0f km/h, puxou %.0f graus' % (mx * .036, c.get_actor_rotation().yaw - y0)); con_('shot'); diz('FOTO fu_dirige'); solta('W'); yield .3; chama('SaiCarro'); yield 2.5; yield from pega_arma(1)
        chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); diz('   consertado: furos', sum(g('Furos', c)), g('Roda4', c).static_mesh.get_name()); chama('Guarda', o=c); yield .2
    at = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in G.get_all_actors_with_tag(W, 'Parado')]
    for a, h in [x for x in at if x[1].get_instance_count() > 3][:4]:
        r_ = h.get_instance_transform(2, True); tr = r_[-1] if isinstance(r_, tuple) else r_; mod = [str(t) for t in a.tags if str(t) != 'Parado'][0]; m = ms[mod]; w = ML.transform_location(tr, list(g('RodaP', m))[3]); fo = ML.transform_location(tr, unreal.Vector(0, -450, 0)); vai(unreal.Vector(fo.x, fo.y, w.z), 100); yield .4; yield from atira(w); m = g('Molde') or m; diz('cenario', mod, 'molde', g('Modelo', m), 'a %.1f m do lugar' % ((m.get_actor_location() - tr.translation).length() / 100), 'bala parou em', g('TiroQ') and list(g('TiroQ').tags), 'virou carro', g('Modo', m), 'furos', list(g('Furos', m)), 'vida', round(g('VidaC', m), 1))
    yield from foto('fu_cenario')

def sonda_pneu():
    """mede a conta do tiro no pneu, sem arma: chama PneuTiro direto"""
    yield from comeca(True, 1); ms = {g('Modelo', c): c for c in todos(CAR) if g('Origem', c)}; c = ms['sedan2010']; q = chao(710, 132); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); yield .3
    T = c.get_actor_transform(); ML = unreal.MathLibrary; diz('modo', g('Modo', c), 'raio', g('Raio', c), 'RodaP', [[round(x) for x in p.to_tuple()] for p in g('RodaP', c)])
    for k in range(4):
        w = g('Roda%d' % (k + 1), c).get_world_location(); diz(k, 'roda no eixo do carro', [round(x) for x in ML.inverse_transform_location(T, w).to_tuple()])
        d = unreal.Vector(0, -400 if ML.inverse_transform_location(T, w).y < 0 else 400, 60); de = w + ML.transform_direction(T, d)
        for lim in (380.0, 460.0, 9000.0): r = chama('PneuTiro', de, w - (de - w), lim, o=c); diz('   lim', lim, 'furou', r, 'RodaK', g('RodaK', c), 'TmpD', round(g('TmpD', c)), list(g('Furos', c)), 'A', [round(x) for x in g('TiA', c).to_tuple()], 'C', [round(x) for x in g('TiC', c).to_tuple()], 'W', [round(x) for x in g('TiW', c).to_tuple()], 'T %.2f N %.0f R %.1f' % (g('TiT', c), g('TiN', c), g('TiR', c)))
    for i in range(3):
        a = list(g('Pente')); a[1] = 12; poe_var('Pente', a); w = g('Roda4', c).get_world_location(); vai(unreal.Vector(w.x - 60, w.y - 420, c.get_actor_location().z), 100); yield .3; baixa('DIR'); t1 = time.time()
        while time.time() - t1 < 1.1: PC.set_control_rotation(ML.find_look_at_rotation(PC.get_editor_property('player_camera_manager').get_camera_location(), w)); yield 0
        baixa('ESQ'); yield .1; solta('ESQ'); yield .3; solta('DIR'); q_ = g('TiroQ'); diz('tiro: de', [round(x) for x in (g('TiroDe') - w).to_tuple()], 'dir', [round(x, 2) for x in g('TiroD').to_tuple()], 'L', round(g('TiroL')), 'em', q_ and q_.get_name(), 'RodaK', g('RodaK', c), 'TmpD', round(g('TmpD', c)), 'NoPneu', g('NoPneu'))


def noite9():
    """quanta gente aparece de dia e de noite (so os guardas na rua); lojas abertas de noite so com atendente"""
    yield from comeca(False, None, False); m = mundo(); chama('PoeChuva', 0.0, o=m)
    for nome, h, esp in (('dia', 13.0, 8), ('noite', 23.0, 14), ('dia2', 9.0, 8)):
        chama('PoeHora', h, o=m); vai(chao(650, 136)); yield esp
        for onde, x, y in (('rua1', 650, 136), ('rua2', 740, 540)):
            vai(chao(x, y)); yield 7; ps = [q for q in todos(PED) if not q.get_editor_property('hidden') and g('Estado', q) != 12]; rua = [q for q in ps if not g('Interno', q) and not g('Fixo', q)]
            diz(nome, onde, 'na rua a menos de 135 m', sum(dist(q) < 135 for q in rua), 'guardas', sum(dist(q) < 135 and g('Pm', q) for q in rua), 'na cidade toda', len(rua), 'guardas', sum(g('Pm', q) for q in rua), 'clientes', sum(g('Interno', q) for q in ps), 'atendentes', sum(g('Fixo', q) for q in ps)); yield from foto('n9_%s_%s' % (nome, onde))


def tiro(): yield from policia(True)


# ---------------------------------------------------------------- V17 (juntar a testes/jogar.py, antes de "e = dict(t=0"; o usa() daqui substitui o antigo)
def usa(id):
    """usa o produto pelo espaco dele (1 pistola, 2 fuzil ou escopeta, 3 e 4 comida, 5 curativo, 6 placa)"""
    if id not in list(g('Rd')): chama('PoeRoda', id, 1 if id == 5 else 2 if id in (6, 7, 8) else 5 if id in (11, 23) else 6 if id == 35 else 3); yield .1
    if id not in list(g('Rd')): diz('FALHOU: nao coube em nenhum espaco', id, list(g('Rd')), g('Aviso')); return
    chama('UsaRoda', list(g('Rd')).index(id))


def bolso17(**k):
    q = [0] * 72
    for a, n in k.items(): q[int(a[1:])] = n
    poe_var('Qtd', q); poe_var('Tem', [False] * 5); poe_var('ItNome', []); poe_var('ItValor', []); poe_var('SucQt', [0, 0, 0]); chama('ZeraRoda'); chama('EncheRoda'); chama('Conta')


def confere17(nome, tem, quer): diz('ok' if tem == quer else 'FALHOU', nome, tem, '' if tem == quer else 'ESPERADO %s' % (quer,))


def quieto17(): [p.set_actor_tick_enabled(False) for p in list(g('Pessoas')) + list(g('Viaturas'))]


def arrasta17(x0, y0, x1, y1, foto_=None):
    """em pixels da tela: aperta em x0 y0, leva ate x1 y1 e solta"""
    H = PC.get_hud(); chama('FingeMouse', float(x0), float(y0), o=H); yield .2; baixa('Tiro'); yield .15; chama('FingeMouse', float(x1), float(y1), o=H); yield .2
    if foto_: yield from foto(foto_)
    solta('Tiro'); yield .4


def mochila17():
    """espacos fixos, quadrados so com o roubado, ferramentas fora do peso, arrastar para o espaco, largar no chao e pegar de volta"""
    yield from comeca(False, None, False); quieto17(); vai(chao(710, 132)); yield .5; poe_var('Mochila', 30); bolso17(_0=3, _1=1, _2=1, _36=2, _3=1, _24=1, _37=1, _26=2, _11=2, _23=1, _27=2, _12=1, _13=3, _30=2, _35=2)
    t = list(g('Tem')); t[1] = t[2] = t[4] = True; poe_var('Tem', t); chama('ZeraRoda'); chama('EncheRoda'); chama('Conta'); r = list(g('Rd')); diz('espacos', r)
    confere17('serve', [r[1], r[2] in (6, 7, 8), r[3] in (12, 13, 14, 27, 28, 29, 30, 31), r[4] in (12, 13, 14, 27, 28, 29, 30, 31), r[5] in (11, 23), r[6]], [5, True, True, True, True, 35])
    confere17('ferramenta nos quadrados', [i for i in g('GrId') if i in (0, 1, 2, 3, 24, 26, 36, 37)], [])
    chama('PoeRoda', 5, 3); confere17('pistola no 3 recusada', list(g('Rd')), r); chama('PoeRoda', 11, 6); confere17('bandagem no 6 recusada', list(g('Rd')), r)
    for n, v in (('Colar de perolas', 900), ('Celular', 500)): chama('Guarda', n, v)
    chama('Guarda', 'Dinheiro', 1200); poe_var('SucQt', [13, 7, 20]); yield from aperta('Bolsa', .1); yield .6; confere17('tela da mochila', g('Tela'), 11); yield from foto('m17_mochila')
    H = PC.get_hud(); X, Y, E_ = (g(n, H) for n in ('X', 'Y', 'E')); xd = X / 2 + 20 * E_; diz('tela', X, Y, E_)
    ferr = lambda k: (X / 2 - 620 * E_ + (92 * k + 43) * E_, 405 * E_); esp = lambda s: (X / 2 - 336 * E_ + (116 * (s - 1) + 46) * E_, 908 * E_); quad = lambda i: (xd + (67 * (i % 5) + 31) * E_, (204 + 67 * (i // 5) + 31) * E_); fora = (60 * E_, 500 * E_)
    chama('FingeMouse', *map(float, ferr(1)), o=H); yield .3; yield from foto('m17_ferramenta')
    a, b = list(g('Rd'))[3:5]; yield from arrasta17(*esp(3), *esp(4), 'm17_arrasta'); confere17('troca 3 e 4', list(g('Rd'))[3:5], [b, a])
    n0 = len(todos(COI)); q0 = g('Qtd')[0]; yield from arrasta17(*ferr(0), *fora, 'm17_larga'); confere17('gazua largada', (g('Qtd')[0], len(todos(COI))), (q0 - 1, n0 + 1))
    nomes = list(g('ItNome')); posi = [i for i, k in enumerate(g('GrId')) if k >= 100]; diz('soltos na mochila', nomes, 'grades', list(g('GrNome')))
    chama('LargaGr', posi[0]); yield .3; confere17('colar largado', list(g('ItNome')), nomes[1:]); chama('LargaGr', list(g('GrId')).index(50)); yield .3; confere17('dinheiro largado', g('Dinheiro') < 1200, True)
    chama('LargaPr', 5); yield .3; confere17('pistola largada', (g('Tem')[1], g('Rd')[1]), (False, 0)); chama('MudaTela', 1); yield .8
    ch = [c for c in todos(COI) if g('Tipo', c) == 26]; diz('no chao', [(g('Nome', c), g('Valor', c), round(dist(c), 1)) for c in ch]); yield from foto('m17_chao'); rep = g('GolpeV')
    for c in ch:
        o = c.get_actor_location(); vai(o + unreal.Vector(-70, 0, 0), 0); olha(o, -35); yield .7; diz('dica', g('Dica') if g('TemAlvo') else 'nenhuma'); yield from aperta('E'); yield .3; yield from espera_acao(4)
    confere17('voltou tudo', (g('Qtd')[0], nomes[0] in list(g('ItNome')), g('Tem')[1], len([c for c in list(g('Coisas')) if g('Tipo', c) == 26])), (q0, True, True, 0)); confere17('nao contou como roubo', g('GolpeV'), rep); yield from foto('m17_jogo')
    poe_var('Idioma', 1); chama('MudaTela', 11); yield .5; yield from foto('m17_ingles'); poe_var('Idioma', 0); chama('MudaTela', 1)


def precos17():
    """precos na loja e na internet, broca fora da venda, quanto cada comida enche, 9 segundos do energetico, registradora por hora"""
    yield from comeca(False, None, False); quieto17(); vai(chao(710, 132)); yield .4; P_ = lambda i: chama('Preco', i)
    poe_var('Net', False); poe_var('Loja', 5); confere17('comida e bebida', [P_(i) for i in (27, 12, 28, 29, 13, 30, 14)], [28, 40, 70, 25, 15, 8, 70]); poe_var('Loja', 1); confere17('ferragens (alicate, furadeira, gazua, chave)', [P_(i) for i in (2, 1, 0, 36)], [100, 500, 30, 35])
    poe_var('Net', True); confere17('internet (alicate, furadeira, gazua, chave, pendrive)', [P_(i) for i in (2, 1, 0, 36, 37)], [180, 700, 60, 75, 200]); poe_var('Net', False); confere17('broca a venda', [x for x in g('LjP') if x % 100 == 3], [])
    for i, fo, se in ((27, 35, 0), (12, 55, 0), (28, 45, 0), (29, 15, 0), (13, 0, 60), (30, 0, 25), (14, 0, 10)): poe_var('Fome', 10.0); poe_var('Sede', 10.0); chama('Come', i); confere17(list(g('Curto'))[i], (round(g('Fome')) - 10, round(g('Sede')) - 10), (fo, se))
    yield 9.5; poe_var('Folego', 60.0); PC.set_control_rotation(unreal.Rotator(0, 0, 180)); vai(chao(706, 132), 180); segue(1); baixa('SHIFT'); yield 2; poe_var('Folego', 60.0); yield 1.5; f1 = g('Folego'); diz('correndo a', round(J.get_velocity().length())); chama('Come', 14); f2 = g('Folego'); yield 3; f3 = g('Folego'); solta('SHIFT'); segue(); diz('ok' if f1 < 60 and f3 >= f2 - .5 else 'FALHOU', 'folego correndo', round(f1), 'com energetico', round(f2), '->', round(f3))
    c = [q for q in todos(COI) if g('Tipo', q) == 19][0]
    for h_ in (6.2, 9, 12, 15, 18.8, 23): chama('PoeHora', h_, o=mundo()); yield .3; v = [(chama('ValeHora', o=c), g('Valor', c))[1] for _ in range(12)]; diz('registradora as', h_, 'de', min(v), 'a', max(v), 'ESPERADO entre 900 e 8000, subindo ate 19h')
    chama('PoeHora', 12, o=mundo()); poe_var('Loja', 5); chama('MudaTela', 5); yield .6; yield from foto('m17_lanches'); chama('MudaTela', 1)


def sucata17():
    """ganho de sucata e as 7 receitas da bancada"""
    yield from comeca(False, None, False); quieto17(); vai(chao(710, 132)); yield .4; poe_var('Mochila', 45); bolso17(); chama('GanhaSuc', 2, 3, 1, False); confere17('ganhou', list(g('SucQt')), [2, 3, 1]); chama('GanhaSuc', 30, 0, 0, False); confere17('limite', g('SucQt')[0], 20)
    ids, E_, M_, C_, F_ = (list(g(n)) for n in ('BcId', 'BcE', 'BcM', 'BcC', 'BcF'))
    for b, i in enumerate(ids):
        bolso17(_1=F_[b]); chama('FazSuc', b); confere17('sem sucata nao faz %s' % g('BcNome')[b], g('Qtd')[i], F_[b] if i == 1 else 0)
        poe_var('SucQt', [E_[b], M_[b], C_[b]]); chama('FazSuc', b); confere17('  com sucata', (g('Qtd')[i], list(g('SucQt'))), (1, [0, 0, 0]))
    poe_var('SucQt', [9, 9, 9]); poe_var('Loja', 18); chama('MudaTela', 5); yield .8; yield from foto('m17_bancada'); diz('linhas da bancada', list(g('LjNome')), list(g('LjAcao'))); chama('MudaTela', 1); yield .3
    d = [q for q in todos(COI) if g('Tipo', q) == 3][0]; poe_var('AlvoCoisa', d); poe_var('Ferr', 0); a = sum(g('SucQt')); poe_var('Acao', 3); chama('Muda', 0, 1); chama('Conclui'); poe_var('Acao', 0); confere17('cofre nao da sucata', sum(g('SucQt')), a)


def missoes17():
    """tres missoes por dia, progresso, premio, dia novo, dias seguidos, reputacao, o que ela libera, salvar e carregar"""
    yield from comeca(True, None, False); quieto17(); vai(chao(710, 132)); yield 1; poe_var('Mochila', 45); m = mundo(); diz('missoes', [chama('CtTxt', k) for k in range(3)], [chama('CtValor', k) for k in range(3)]); confere17('tres de tipos diferentes', (len(g('CtOk')), len(set(g('CtTipo')))), (3, 3))
    poe_var('CtTipo', [1, 2, 3]); poe_var('CtAlvo', ['Celular', '', '']); poe_var('CtMeta', [2, 1500, 2000]); poe_var('CtPro', [0, 0, 0]); poe_var('CtPre', [1000, 1000, 1000]); poe_var('CtOk', [False] * 3); poe_var('Rep', 0); chama('RepNiv'); poe_var('Banco', 0); chama('ComecaGolpe'); poe_var('GolpeVisto', False)
    yield from foto('m17_relogio'); chama('Guarda', 'Celular', 500); confere17('um celular', list(g('CtPro')), [1, 500, 500]); chama('Guarda', 'Celular', 500); confere17('celulares prontos', (g('CtOk')[0], g('CtSeq'), g('Banco')), (True, 1, 1100)); yield .3; yield from foto('m17_cumprida')
    chama('Guarda', 'Notebook', 1100); confere17('contra o relogio', list(g('CtOk')), [True, False, True]); chama('FimGolpe'); confere17('sem ser visto', list(g('CtOk')), [True] * 3); diz('banco', g('Banco'), 'reputacao', g('Rep'), 'nivel', g('Nivel')); yield .3; yield from foto('m17_nivel')
    chama('BotaMascara', False); yield .5; d0 = g('CtDia'); m.set_editor_property('DiaS', g('DiaS', m) + 1, unreal.PropertyAccessChangeNotifyMode.NEVER); yield 1.2; confere17('dia novo', (g('CtDia'), list(g('CtOk')), g('CtSeq')), (d0 + 1, [False] * 3, 1)); m.set_editor_property('DiaS', g('DiaS', m) + 2, unreal.PropertyAccessChangeNotifyMode.NEVER); yield 1.2; confere17('pulou um dia: sequencia', g('CtSeq'), 0)
    for r_, n_, b_ in ((0, 1, 0), (59, 1, 0), (60, 2, 5), (680, 6, 10), (2400, 10, 20), (9999, 10, 20)): poe_var('Rep', r_); chama('RepNiv'); confere17('pontos %d' % r_, (g('Nivel'), chama('Bonus')), (n_, b_))
    poe_var('Loja', 1); poe_var('Net', False); confere17('ferragens 10% a menos', chama('Preco', 1), 450); poe_var('SucQt', [4, 5, 6]); poe_var('Rep', 700); ct = [chama('CtTxt', k) for k in range(3)]; yield from aperta('Bolsa', .1); yield .5; yield from foto('m17_fama'); chama('MudaTela', 1)
    chama('SalvaJogo', False); yield .5; poe_var('Rep', 0); poe_var('SucQt', [0, 0, 0]); poe_var('CtMeta', [1, 1, 1]); chama('CarregaJogo'); yield 1; confere17('salvo', (g('Rep'), g('Nivel'), list(g('SucQt')), [chama('CtTxt', k) for k in range(3)]), (700, 6, [4, 5, 6], ct))


# ---------------------------------------------------------------- V17b: furto por tras e guardas (juntar a testes/jogar.py depois do t17.py; usa confere17). Funcoes: furto17b, flagra17b, guarda17b, semarma17b
def atras17b(p, m=1.1, agacha=True):
    """poe o jogador m metros atras da pessoa, virado para ela; ang so muda o lado"""
    f = p.get_actor_forward_vector(); perto(p, m, math.atan2(-f.y, -f.x)); chama('Agacha', agacha)


def limpa17b():
    chama('Despistou'); [poe_var(n, v) for n, v in (('Crime', 0.0), ('Modo', False), ('Ligando', False), ('RoupaVista', False), ('ItNome', []), ('ItValor', []), ('Mochila', 30))]; chama('Conta')


def rua17b():
    yield from comeca(False, None, False); chama('PoeHora', 12.0, o=todos('/Game/Roubo/BP_Mundo')[0]); vai(chao(650, 136)); yield 2; limpa17b()


def guardas17b(): return sorted((q for q in todos(PED) if g('Pm', q) and g('Estado', q) in (0, 1, 10) and g('Banco', q) == 0 and not q.get_editor_property('hidden')), key=dist)


def poe17b(o, n, v): o.set_editor_property(n, v, unreal.PropertyAccessChangeNotifyMode.NEVER)


def segura17b(p, seg, m=1.1, agacha=True):
    """segura X atras da pessoa, acompanhando se ela andar; para quando acaba, e devolve pelo FtAtivo"""
    atras17b(p, m, agacha); yield .4; baixa('Furta'); yield .1; t0 = time.time(); ligou = g('FtAtivo')
    while g('FtAtivo') and time.time() - t0 < seg: atras17b(p, m, agacha); yield .05
    solta('Furta'); yield .2; diz('  segurou X %.1f s' % (time.time() - t0), 'comecou', ligou, 'aviso', g('Aviso'), 'estado', g('Estado', p))


def furto17b():
    """dica so por tras; agachado e perto quase sempre da certo; em pe a pessoa sente bem mais; E continua sendo o assalto"""
    yield from rua17b(); p = rua9()[0]
    atras17b(p); yield .4; confere17('dica por tras', (g('FtTem'), g('FtP') == p), (True, True)); yield from foto('f17b_dica')
    perto(p, 1.1); yield .4; confere17('sem dica pela frente', g('FtTem') and g('FtP') == p, False)
    for agacha in (True, False):
        certo = visto = 0
        for p in rua9()[:12]:
            limpa17b(); n = len(g('ItNomes', p)); l = len(g('ItNome')) + g('Dinheiro'); yield from segura17b(p, 8, 1.0, agacha)
            certo += len(g('ItNomes', p)) < n; visto += g('Estado', p) == 17
        diz('agachado' if agacha else 'em pe', 'certo', certo, 'percebido', visto, 'ESPERADO quase tudo certo nos dois')
    limpa17b(); p = rua9()[0]; n = len(g('ItNomes', p)); atras17b(p); yield .4; baixa('Furta'); yield .6; yield from foto('f17b_barra'); solta('Furta'); yield .3; confere17('soltar X cancela', (g('FtAtivo'), len(g('ItNomes', p))), (False, n))
    limpa17b(); chama('BotaMascara', True); p = rua9()[0]; atras17b(p); yield .4; yield from foto('f17b_duas_dicas'); yield from aperta('E'); yield .3; confere17('E ainda assalta', (g('FtAtivo'), g('AssT') > 0), (False, True))


def flagra17b():
    """a vitima vira, reclama, grita; outra pessoa liga e so uma por vez"""
    yield from rua17b(); p = rua9()[0]; atras17b(p); yield .3; poe_var('FtP', p); chama('FurtoFlagra'); yield .5
    confere17('encara e reclama', (g('Estado', p), g('Leg')), (17, 'Que porra é essa? O que pensa que está fazendo?')); yield from foto('f17b_flagra'); yield 2.8
    confere17('grita', g('Leg'), 'Alguém liga pra polícia! Tão me roubando!'); yield from foto('f17b_grito'); mais = 0; t0 = time.time(); quem = set()
    while time.time() - t0 < 25 and not g('Procurado'):
        lig = [q for q in todos(PED) if g('Estado', q) == 4]; mais = max(mais, len(lig)); quem |= {q == p for q in lig}; yield .1
    diz('maximo ligando junto', mais, 'a vitima ligou', True in quem, 'procurado', g('Procurado'), 'aos %.0f s' % (time.time() - t0), 'ESPERADO 1, False (True so se nao havia ninguem perto), 1')


def guarda17b():
    """tira a pistola do guarda; guarda armado que ve o furto ou a mascara manda ajoelhar e depois atira"""
    yield from rua17b(); gs = guardas17b(); diz('guardas', len(gs)); p = gs[0]
    poe_var('Tem', [True, False, False, False, False]); poe_var('Reserva', [0] * 5); b = g('Balas', p); atras17b(p); yield .3; poe_var('FtP', p); chama('FurtaArma'); yield .3
    confere17('pistola com as balas dele', (g('Tem')[1], g('Pente')[1], g('Desarm', p), 5 in list(g('Rd'))), (True, b, True, True)); yield from foto('g17b_pistola')
    for caso in ('furto', 'mascara'):
        limpa17b(); q = guardas17b(); q = [x for x in q if not g('Desarm', x)][0]; n = len(todos(POL))
        if caso == 'furto': atras17b(q); yield .3; poe_var('FtP', q); chama('FurtoFlagra')
        else: perto(q, 4); chama('Agacha', False); chama('BotaMascara', True)
        yield 1.5; novos = [x for x in todos(POL) if g('Rua', x)]; confere17(caso + ': sacou', (len(novos) > 0, g('Procurado') > 0), (True, True)); yield from foto('g17b_' + caso)
        v0 = g('Vida'); f0 = g('Forca'); t0 = time.time()
        while time.time() - t0 < 14 and g('Vida') >= v0: yield .1
        diz(caso, 'parado sem obedecer: forca', f0, '->', g('Forca'), 'vida', v0, '->', g('Vida'), 'aos %.0f s' % (time.time() - t0), 'ESPERADO forca 2 e tiro depois de uns 6 s'); poe_var('Vida', 100.0)


def semarma17b():
    """guarda sem arma: ou liga pedindo reforco, ou corre gritando e os outros guardas vem"""
    yield from rua17b(); viu = {}
    for k in range(8):
        limpa17b(); gs = guardas17b()
        if not gs: diz('acabaram os guardas'); break
        p = gs[0]; poe17b(p, 'Desarm', True); perto(p, 2); chama('ViraPolicial', o=p); yield .5; e = g('Estado', p); vem = [q for q in todos(PED) if g('Estado', q) == 16]
        viu[e] = viu.get(e, 0) + 1; diz('  estado', e, 'legenda', g('Leg'), 'guardas vindo', len(vem), 'virou policial', g('Virou', p)); yield from foto('g17b_sem_%d' % e)
        if e == 4: yield 8; confere17('pede reforco', g('Leg'), 'Central, preciso de reforço! Levaram a minha arma!')
        if vem:
            t0 = time.time()
            while time.time() - t0 < 20 and not g('Procurado'): yield .1
            confere17('guarda chegou e sacou', g('Procurado') > 0, True)
    diz('reacoes', viu, 'ESPERADO 4 (liga) e 3 (corre gritando), nunca virar policial')


def volta17c():
    """fim da busca: os policiais andam ate a viatura, entram pela porta e a viatura vai embora"""
    yield from comeca(True); a = chao(710, 132); vai(a); chama('ChamaPolicia', a); PO = lambda: todos('/Game/Roubo/BP_Policial'); t0 = time.time()
    while time.time() - t0 < 60 and not (PO() and all(g('SaiK', p) < 0 for p in PO())): yield .25; poe_var('Vida', 100.0)
    yield 2; ps = PO(); cs = list({g('Carro', p) for p in ps if g('Carro', p)}); diz('policiais', len(ps), 'viaturas', len(cs)); f = chao(650, 136); vai(f); chama('Despistou'); p0 = [c.get_actor_location() for c in cs]; t0 = time.time(); foto_ = 0; ent = 0
    while time.time() - t0 < 80 and (PO() or any(g('Modo', c) == 2 for c in cs)):
        yield .2; e_ = [p for p in PO() if g('Ida', p) == 1]; ent = max(ent, len(e_))
        if e_ and foto_ < 3: foto_ += 1; o = e_[0].get_actor_location(); v_ = foto_de(o + unreal.Vector(-420, -420, 120), o); yield .4; yield from foto('i17_%d' % foto_); v_()
    diz('acabou em %.0f s' % (time.time() - t0), 'sobraram', len(PO()), 'entrando ao mesmo tempo', ent, 'modos', [g('Modo', c) for c in cs], 'ESPERADO 0 policiais e modo 0'); yield 6; diz('viaturas andaram m', [round(unreal.MathLibrary.vector_distance(c.get_actor_location(), q) / 100) for c, q in zip(cs, p0)])


def _porta18(tema, k=0): p = local(tema, 0, -5.4, 1, k); return min((c for c in todos(COI) if g('Tipo', c) == 14), key=lambda c: (c.get_actor_location() - p).length())
def _turma18(ind): return [q for q in todos(PED) if g('Recinto', q) == ind]
def _ind18(tema, k=0): return [i for i, q in enumerate(L['locais']) if q['tema'] == tema][k]


def banco18():
    """porta grande do banco: fechada 7h30, sobe as 8h com o jogador na frente, aberta 12h, fechada 19h10"""
    yield from comeca(False, None, False); m = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeChuva', 0.0, o=m); p = _porta18('banco'); diz('porta', p.get_name(), 'abre', g('AbreH', p))
    for nome, h, esp in (('fechada_7h30', 7.5, 6), ('abrindo_8h', 7.99, 5), ('meio_dia', 12.0, 5), ('fechada_19h10', 19.2, 8)):
        chama('PoeHora', h, o=m); vai(local('banco', 0, -15, 0)); olha(local('banco', 0, 5, 1)); yield esp; quer = 'fechada' in nome
        diz(nome, 'hora %.2f' % g('Hora', m), 'porta fechada', g('Ativo', p), 'OK' if g('Ativo', p) == quer else 'FALHOU', 'dica', g('Dica')); yield from foto('banco18_' + nome)
    vai(local('banco', 0, 0, 1.22)); chama('PoeHora', 18.98, o=m); yield 12; diz('jogador dentro as 19h: porta', 'FALHOU, fechou' if g('Ativo', p) else 'OK, espera sair')


def loterica18():
    """7h50 fechada e vazia; funcionario chega, levanta a porta, vai ao balcao; depois a fila enche aos poucos"""
    yield from comeca(False, None, False); m = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeChuva', 0.0, o=m); i = _ind18('loterica'); p = _porta18('loterica'); t = _turma18(i); diz('gente', len(t), 'com hora', sum(g('ChegaH', q) > 0 for q in t))
    chama('PoeHora', 6.8, o=m); vai(local('loterica', 0, 60, 0)); yield 8; vai(local('loterica', 0, -8, 0)); olha(local('loterica', 0, 0, 1)); chama('PoeHora', 7.86, o=m); yield 3
    conta = lambda: (sum(g('Estado', q) == 10 for q in t), sum(g('Estado', q) == 15 for q in t), sum(g('Estado', q) == 12 for q in t)); diz('antes: no lugar, chegando, fora', conta(), 'porta fechada', g('Ativo', p)); yield from foto('lot18_0'); ab = [q for q in t if g('Abridor', q)][0]; abriu = None
    for k in range(75):
        yield 2; h = g('Hora', m)
        if abriu is None and not g('Ativo', p): abriu = h; diz('porta aberta as %.2f' % h, 'OK' if h < 8.1 else 'so abriu pelo relogio'); yield from foto('lot18_abriu')
        if k in (8, 14, 24, 40, 60): diz('%.2f' % h, conta(), 'abridor etapa', g('EtChega', ab), [round(v) for v in ab.get_actor_location().to_tuple()]); yield from foto('lot18_%d' % k)
    longe = [q for q in t if g('Estado', q) == 10 and g('ChegaH', q) > 0 and (q.get_actor_location() - g('PosCasa', q)).length() > 60]; diz('fim', conta(), 'fora do lugar', len(longe), [(g('Banco', q), round((q.get_actor_location() - g('PosCasa', q)).length()), [round(v) for v in (q.get_actor_location() - g('PosCasa', q)).to_tuple()]) for q in longe], 'OK' if not longe and conta()[0] == len(t) else 'FALHOU')
    volta_ = None
    for n, a, b in (('fila', (-4.5, -4.3, 2.4), (3, 2, .8)), ('caixas', (2.0, -4.2, 2.2), (-6, -1.5, 1)), ('balcao', (0, -2.5, 1.9), (1.5, 4, 1.3))): volta_ = foto_de(local('loterica', *a), local('loterica', *b)); yield .8; yield from foto('lot18_' + n)
    volta_()


def deita18():
    """abordar o seguranca: todos os civis do lugar deitam com a animacao nova (banco e loterica)"""
    m = todos('/Game/Roubo/BP_Mundo')[0]; yield from comeca(True, 4); chama('PoeChuva', 0.0, o=m); chama('PoeHora', 12.0, o=m)
    for tema, z in (('banco', 1.22), ('loterica', .12)):
        i = _ind18(tema); vai(local(tema, 0, -9, 0)); yield 9; t = _turma18(i); gu = [q for q in t if g('Banco', q) == 3][0]; perto(gu, 2.2); baixa('DIR'); yield from mirar(gu, 2.5)
        civis = [q for q in t if g('Banco', q) != 3 and not g('hidden', q)]; no = sum(g('Estado', q) == 5 for q in civis); diz(tema, 'guarda estado', g('Estado', gu), 'civis', len(civis), 'no chao', no, 'OK' if civis and no >= .9 * len(civis) else 'FALHOU')
        solta('DIR'); r = foto_de(local(tema, -4.5, -4.2, z + 2.3), local(tema, 2, 3, z)); yield 1.5; yield from foto('deita18_' + tema); r()


def guarda18():
    """segundos que o guarda solto leva da ameaca ate a policia ser chamada, contra um funcionario"""
    m = todos('/Game/Roubo/BP_Mundo')[0]; yield from comeca(True, 4); chama('PoeHora', 12.0, o=m); vai(local('loterica', 0, -9, 0)); yield 9; t = _turma18(_ind18('loterica')); gu = [q for q in t if g('Banco', q) == 3][0]; perto(gu, 2.2); baixa('DIR'); yield from mirar(gu, 1.5); solta('DIR'); t0 = time.time(); lig = None
    vai(local('loterica', 4.6, -4.4, .12)); olha(local('loterica', 6, -8, 1))
    while time.time() - t0 < 45 and g('Procurado') == 0:
        if lig is None and g('Estado', gu) == 4: lig = time.time() - t0
        yield .1
    diz('guarda pegou o telefone em', lig and round(lig, 1), 's; policia chamada em %.1f s' % (time.time() - t0), 'estado', g('Estado', gu)); yield from foto('guarda18')


def dorme18():
    """cama: recusa 15h, dorme 21h e 3h, acorda 7h com menos comida e sede"""
    yield from comeca(False, None, False); m = todos('/Game/Roubo/BP_Mundo')[0]
    for h, vai_ in ((15.0, False), (21.0, True), (3.0, True)):
        chama('PoeHora', h, o=m); yield 1; d, f, s_ = g('DiaS', m), g('Fome'), g('Sede'); chama('VaiDormir'); yield 1.2; dormiu = abs(g('Hora', m) - 7) < .1
        diz('%.0fh' % h, 'hora agora %.2f' % g('Hora', m), 'dia +%d' % (g('DiaS', m) - d), 'fome %.0f>%.0f sede %.0f>%.0f' % (f, g('Fome'), s_, g('Sede')), 'aviso', g('Aviso'), 'OK' if dormiu == vai_ and (not vai_ or g('Fome') < f and g('Sede') < s_) else 'FALHOU'); yield 3
    yield from foto('dorme18')


def evento18():
    """carro-forte, entrega de joias e receptador em dobro, um de cada vez"""
    yield from comeca(False, None, False); m = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeHora', 11.0, o=m); yield 4
    for fn, tipo in (('EvCarro', 1), ('EvJoia', 2), ('EvDobro', 3)):
        chama(fn, o=m); yield 1.5; diz(fn, 'tipo', g('EvTipo', m), 'OK' if g('EvTipo', m) == tipo else 'FALHOU', 'aviso', g('Aviso')); yield from foto('ev18_%d_mini' % tipo); yield from aperta('M'); yield 1; yield from foto('ev18_%d_mapa' % tipo); yield from aperta('M'); yield .5
        if g('EvTipo', m) != tipo: continue
        if tipo == 1:
            c = g('EvCar', m); diz('malote', g('Malote', c)); r = foto_de(c.get_actor_location() + unreal.Vector(500, 500, 260), c.get_actor_location() + unreal.Vector(0, 0, 80)); yield .4; yield from foto('ev18_forte'); r(); d = g('Dinheiro'); chama('PegaMalote', c); yield 3; diz('dinheiro +', g('Dinheiro') - d, 'acabou', g('EvTipo', m) == 0, 'procurado', g('Procurado')); chama('ViraForte', False, o=c)
        elif tipo == 2: c = g('EvCoi', m); diz('caixa a vista', g('Ativo', c), 'valor', g('Valor', c)); vai(local('joia', -1.1, .6, .12)); olha(c.get_actor_location()); yield 1; yield from foto('ev18_joias'); chama('Some', o=c); yield 3; diz('acabou', g('EvTipo', m) == 0)
        else: diz('paga o dobro por', g('EvItem', m), 'receptador em', [round(v) for v in g('EvPos', m).to_tuple()])


def luxo18():
    """carros de luxo: quantos, se estao no chao, foto de alguns e o preco de um roubado"""
    yield from comeca(False, None, False); hs = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in G.get_all_actors_with_tag(W, 'Luxo')]; diz('grupos', [(str(a.tags[1]), h.get_instance_count()) for a, h in hs], 'total', sum(h.get_instance_count() for _, h in hs))
    for k, (a, h) in enumerate(hs):
        t = h.get_instance_transform(0, True); t = t[-1] if isinstance(t, tuple) else t; p = t.translation; vai(p + unreal.Vector(350, 350, 60)); yield 5; r = foto_de(p + unreal.Vector(560, 420, 260), p + unreal.Vector(0, 0, 70)); yield .8; yield from foto('luxo18_%d' % k); r()
    a = hs[0][0]; chama('TiraParado', a, 0); yield 1; c = g('Molde'); diz('tirou', g('Tirou'), 'Luxo', g('Luxo', c), 'vale', chama('Vale', o=c), 'preco do modelo', g('PrecoC', c), 'OK' if g('Luxo', c) else 'FALHOU')


def calcada18():
    """calcada na altura da rua: sobe da pista ate a porta sem degrau maior que 6 cm (lojas) e fotos"""
    yield from comeca(False, None, False); ruim = []
    for i, l in enumerate(L['locais']):
        if l['tipo'] != 'loja': continue
        c, q = math.cos(l['ang']), math.sin(l['ang']); vai(V(l['x'] + 9 * q, l['y'] - 9 * c, l['z'] * 100)); yield 2; zs = []; qm = []
        for k in range(28):
            y = -12 + .22 * k; p = V(l['x'] - y * q, l['y'] + y * c, l['z'] * 100); h = unreal.SystemLibrary.line_trace_single(W, p + unreal.Vector(0, 0, 150), p - unreal.Vector(0, 0, 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [J], unreal.DrawDebugTrace.NONE, True); zs.append(h.to_tuple()[4].z if h else None); qm.append(h.to_tuple()[9].get_actor_label() if h and h.to_tuple()[9] else '')
        d = max((abs(b - a) for a, b in zip(zs, zs[1:]) if a is not None and b is not None), default=99)
        if d > 7: ruim.append((l['nome'], l['bairro'] if 'bairro' in l else i, round(d), sorted(set(qm)), [round(z) if z is not None else None for z in zs]))
        if i % 9 == 0: r = foto_de(V(l['x'] + 13 * q + 7 * c, l['y'] - 13 * c + 7 * q, l['z'] * 100 + 330), V(l['x'], l['y'], l['z'] * 100 + 60)); yield 1; yield from foto('calc18_%d' % i); r()
    diz('degraus acima de 7 cm', ruim or 'nenhum', 'OK' if not ruim else 'OLHAR')
    p = local('banco', 0, 0, 0); m = [c for c in todos(COI) if g('Tipo', c) == 15]; d = sorted((c.get_actor_location() - p).length() / 100 for c in m); diz('moitas', len(m), 'mais perto do banco %.0f m' % d[0], 'entre 90 e 165 m', sum(90 <= q < 165 for q in d), 'OK' if d[0] > 88 else 'FALHOU')


FERR18 = ((24, 'macarico', 10), (1, 'furadeira', 15), (0, 'gazua', 25), (36, 'chave de fenda', 30), (2, 'alicate', 40))
_lot18 = lambda t, k=0: [c for c in todos(COI) if g('Tipo', c) == t and (c.get_actor_location() - local('loterica', 0, 0, 1, k)).length() < 1100]
_qtd18 = lambda: list(g('Qtd'))
def _sala18(k=0): i = [n for n, q in enumerate(L['locais']) if q['tema'] == 'loterica'][k]; return i, next(c for c in _lot18(2, k) if g('Reforco', c) == 4), _lot18(27, k)[0], next(c for c in _lot18(3, k) if len(g('CofMalhas', c)) > 2), [c for c in _lot18(0, k) if g('Local', c) == i and g('Valor', c) > 1500]


def _so18(id=None, n=1):
    """fica so com a ferramenta id (None = nenhuma), sem chave de cofre e sem o livro do chaveiro"""
    q = _qtd18()
    for f in (0, 1, 2, 3, 24, 25, 36, 40):
        if q[f]: chama('Muda', f, -q[f])
    if id is not None: chama('Muda', id, n)
    yield .1


def _tranca18(c, m=None):
    """volta a coisa ao estado trancado de fabrica, sem alarme ligado nela"""
    c.set_editor_property('Alarme', m, unreal.PropertyAccessChangeNotifyMode.NEVER); chama('Volta', o=c)


def ferramentas18b():
    """tempo de cada ferramenta em porta comum, reforcada, cadeado, armario, caixa e cofre: abre, gasta 1 e nunca passa do maximo"""
    yield from comeca(True, None); yield from _so18(); cs = todos(COI); alvos = []
    for nome, t, r in (('porta comum', 2, 0), ('porta reforcada', 2, 1), ('cadeado', 2, 2), ('corredor do banco', 2, 3), ('sala da loterica', 2, 4), ('armario', 16, None), ('caixa eletronico', 18, None), ('cofre', 3, None)):
        c = next((c for c in cs if g('Tipo', c) == t and g('Casa', c) < 0 and (r is None or g('Reforco', c) == r) and (t not in (2, 16) or g('Trancada', c))), None)
        if c: alvos.append((nome, c))
        else: diz('sem', nome, 'no mapa')
    diz('nivel', g('Nivel')); ruins = 0
    for nome, c in alvos:
        for id, fn, mx in FERR18:
            _tranca18(c); yield from _so18(id); vai(g('Centro', c), 0); yield .1; chama('DicaFerr', c); poe_var('AlvoCoisa', c); t0 = time.time(); chama('UsaCoisa'); d = g('AcaoDur'); real = None
            if id in (24, 2) and nome in ('porta comum', 'cofre'):      # quatro medidas no relogio; as outras so pela duracao da barra
                while g('Acao') in (2, 3) and time.time() - t0 < 60: yield 0
                real = time.time() - t0; ok = _qtd18()[id] == 0 and (g('Aberta', c) if g('Tipo', c) == 2 else g('Estado', c) == 1)
            else: ok = g('Acao') in (2, 3) and g('Ferr') == id
            ok = ok and d <= mx + .01 and (real is None or real <= mx + 1); ruins += not ok
            diz('%-18s %-15s barra %.1f s (max %d)' % (nome, fn, d, mx), 'relogio %.1f s' % real if real else '', 'dica', g('FrTx'), 'OK' if ok else 'FALHOU'); chama('ParaAcao'); chama('MudaTela', 1); yield .1
        _tranca18(c); yield from _so18(); poe_var('AlvoCoisa', c); chama('UsaCoisa'); diz(nome, 'sem ferramenta: acao', g('Acao'), g('Aviso'), 'OK' if g('Acao') == 0 else 'FALHOU'); chama('ParaAcao')
        yield from _so18(3); poe_var('AlvoCoisa', c); chama('UsaCoisa'); diz(nome, 'so com a broca gigante: acao', g('Acao'), 'OK' if g('Acao') == 0 else 'FALHOU'); chama('ParaAcao')
    for f in (2, 36, 0, 1, 24): chama('Muda', f, 1); yield .05; chama('MelhorFerr'); diz('acrescentei', f, 'escolhe', g('FrId'), 'OK' if g('FrId') == f else 'FALHOU')
    yield from _so18(24); gi = next(c for c in cs if g('Tipo', c) == 6); poe_var('AlvoCoisa', gi); chama('UsaCoisa'); diz('cofre gigante com todas menos a broca: acao', g('Acao'), g('Aviso'), 'OK' if g('Acao') == 0 else 'FALHOU'); chama('ParaAcao')
    yield from _so18(3); poe_var('AlvoCoisa', gi); chama('UsaCoisa'); diz('cofre gigante com a broca: acao', g('Acao'), 'OK' if g('Acao') == 6 else 'FALHOU'); chama('ParaAcao'); diz('falhas', ruins, 'OK' if not ruins else 'FALHOU')
    c = alvos[0][1]; _tranca18(c); yield from _so18(36); vai(g('Centro', c), 0); poe_var('AlvoCoisa', c); chama('UsaCoisa'); yield .6; yield from foto('ferr18b_fenda'); chama('ParaAcao')


def _limpa18(): chama('BotaMascara', True); poe_var('Procurado', 0); [c.set_editor_property('Estado', 0, unreal.PropertyAccessChangeNotifyMode.NEVER) for c in _lot18(27)]


def sala18b():
    """sala da loterica: chave certa, chave de outra, ferramenta, alarme ligado e desligado, dinheiro ate 100 mil"""
    yield from comeca(True, 4); m = todos('/Game/Roubo/BP_Mundo')[0]; chama('PoeHora', 12.0, o=m); vai(local('loterica', 0, -9, 0)); yield 8; i, porta, pc, cofre, pilhas = _sala18(); vo = [g('ValorBase', c) for c in pilhas + [cofre]]
    diz('pilhas', len(pilhas), 'maximo com o bonus R$', round(sum(vo) * 1.96), 'mais ate 7000 do resto do cofre', 'OK' if len(pilhas) == 0 and sum(vo) * 1.96 + 7000 <= 100000 else 'FALHOU'); diz('cameras no alarme', sum(g('Alarme', c) == pc for c in _lot18(17)))
    re_ = [p for p in todos(PED) if g('ChaveSala', p) and g('Recinto', p) == i]; diz('recepcionistas', len(re_), 'leva', list(g('ItNomes', re_[0])), 'OK' if len(re_) == 1 and 'Chave da sala do cofre' in list(g('ItNomes', re_[0])) else 'FALHOU'); re_ = re_[0]
    # porta: sem nada, com a chave de outra loterica
    yield from _so18(); vai(local('loterica', -1.5, 4.43, .12)); olha(local('loterica', -3, 4.43, 1)); poe_var('AlvoCoisa', porta); chama('UsaCoisa'); diz('sem nada: acao', g('Acao'), g('Aviso'), 'OK' if not g('Acao') else 'FALHOU')
    poe_var('ChaveLot', i + 1); chama('UsaCoisa'); diz('chave de outra loterica: acao', g('Acao'), 'OK' if not g('Acao') else 'FALHOU'); poe_var('ChaveLot', -1); yield .4; diz('dica', g('Dica')); yield from foto('sala18b_porta')
    # revista o recepcionista pelo caminho do jogo
    perto(re_, 1.2); chama('Ameaca', o=re_); yield .6; diz('dica do recepcionista', g('Dica')); poe_var('AlvoPessoa', re_); chama('PegaDaVitima', -1); yield .3; diz('chave', g('ChaveLot'), 'OK' if g('ChaveLot') == i else 'FALHOU')
    # alarme desligado no computador, porta com a chave: silencio
    _limpa18(); vai(local('loterica', PCX18, 3.65, .12)); olha(pc); yield .5; diz('dica do computador', g('Dica')); yield from foto('sala18b_pc'); poe_var('AlvoCoisa', pc); chama('UsaCoisa'); yield from espera_acao(); diz('alarme', g('Estado', pc), 'cameras', [g('Estado', c) for c in _lot18(17)], 'OK' if g('Estado', pc) == 1 else 'FALHOU')
    poe_var('Procurado', 0); vai(local('loterica', -1.5, 4.43, .12)); poe_var('AlvoCoisa', porta); chama('UsaCoisa'); d = g('AcaoDur'); yield from espera_acao(); yield 1; diz('com a chave: %.1f s' % d, 'aberta', g('Aberta', porta), 'chave gasta', g('ChaveLot'), 'procurado', g('Procurado'), 'OK' if g('Aberta', porta) and g('Estado', pc) == 1 and g('ChaveLot') == -1 else 'FALHOU')
    r = foto_de(local('loterica', -2.6, 1.6, 2.7), local('loterica', -5.2, 4.2, .7)); yield .8; yield from foto('sala18b_dentro'); vai(local('loterica', -4.6, 3.75, .12)); yield from _so18(24); poe_var('AlvoCoisa', cofre); chama('UsaCoisa'); yield 11; yield from foto('sala18b_cofre'); r(); diz('cofre', g('Estado', cofre), list(g('ItNomes', cofre)), 'sirene', g('Estado', pc)); chama('MudaTela', 1)
    # alarme ligado: nada durante o trabalho, toca quando a porta abre, viatura em ate 90 s
    for nome, c, a in (('sala da loterica', porta, pc),) + tuple(('fundos', c, g('Alarme', c)) for c in [c for c in todos(COI) if g('Tipo', c) == 2 and g('Nome', c) == 'Porta dos fundos' and g('Alarme', c)][:2]):
        chama('Volta', o=a); _tranca18(c, a); _limpa18(); yield from _so18(24); vai(g('Centro', c), 0); yield .3; poe_var('Procurado', 0); poe_var('AlvoCoisa', c); chama('UsaCoisa'); cedo = False; t0 = time.time()
        while g('Acao') == 2 and time.time() - t0 < 30: cedo = cedo or g('Estado', a) == 2; yield 0
        yield .2; t0 = time.time(); diz(nome, 'tocou antes de abrir', cedo, 'tocou ao abrir', g('Estado', a) == 2, 'procurado', g('Procurado'), 'OK' if not cedo and g('Estado', a) == 2 and g('Procurado') else 'FALHOU'); chama('MudaTela', 1)
        while time.time() - t0 < 100 and not [p for p in todos(POL) if dist(p) < 60]: yield .5
        diz(nome, 'policia em %.0f s' % (time.time() - t0), 'OK' if time.time() - t0 <= 90 else 'FALHOU'); yield from foto('sala18b_policia'); chama('Despistou'); yield 3


PCX18 = .9


def parede18b():
    """de fora da sala nada se alcanca; raios de dentro nao escapam; por dentro da para pegar tudo"""
    yield from comeca(True, None); vai(local('loterica', 0, -9, 0)); yield 6; i, porta, pc, cofre, pilhas = _sala18(); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; al = pilhas + [cofre]; furou = []
    for x, y in [(-6.2 + .5 * k, 2.05) for k in range(8)] + [(-1.7, 3.1 + .35 * k) for k in range(6)]:
        vai(local('loterica', x, y, .12), 95)
        for c in al: olha(g('Centro', c)); J.set_actor_rotation(unreal.Rotator(0, 0, PC.get_control_rotation().yaw), False); furou += [(round(x, 1), round(y, 1), g('Nome', c))] if chama('Alcanca', c) and dist(c) < 2.4 else []
    diz('alcancou de fora', furou or 'nada', 'OK' if not furou else 'FALHOU')
    fr = []
    for x in (-5.4, -4.2, -3.0):
        for z in (.5, 1.2, 2.0, 3.0):
            for k in range(72):
                a = math.radians(5 * k); o = local('loterica', x, 3.8, z); q = unreal.SystemLibrary.line_trace_single(W, o, local('loterica', x + 12 * math.cos(a), 3.8 + 12 * math.sin(a), z), TT, True, [J], unreal.DrawDebugTrace.NONE, True)
                if not q or (q.to_tuple()[4] - o).length() > 620: fr.append((x, z, 5 * k, round((q.to_tuple()[4] - o).length()) if q else None))
    diz('frestas', fr[:6] or 'nenhuma', 'OK' if not fr else 'FALHOU'); nao = []
    for c in pilhas:
        p = g('Centro', c); l = local('loterica', -4.6, 3.75, .12); d = unreal.Vector(l.x - p.x, l.y - p.y, 0); d = d * (110 / d.length()); vai(unreal.Vector(p.x + d.x, p.y + d.y, l.z), 95); olha(p); J.set_actor_rotation(unreal.Rotator(0, 0, PC.get_control_rotation().yaw), False); yield .1
        if not chama('Alcanca', c): nao.append(p)
    diz('por dentro nao alcanca', len(nao), 'OK' if not nao else 'FALHOU'); vai(local('loterica', 1.5, 1.6, .12)); olha(pc); J.set_actor_rotation(unreal.Rotator(0, 0, PC.get_control_rotation().yaw), False); yield .5; diz('do lado do cliente: alvo', g('TemAlvo'), g('Dica'), 'OK' if 'computador' not in g('Dica') or not g('TemAlvo') else 'FALHOU')
    r = foto_de(local('loterica', 4.6, -4.2, 2.6), local('loterica', -3.5, 3, 1.2)); yield .8; yield from foto('sala18b_salao'); r()


def pedras17():
    """pedras novas da Fab: textura em todas e fotos de perto das maiores"""
    yield from comeca(False, None, False); hs = [c for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor) for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent) if c.static_mesh and 'pedra' in c.static_mesh.get_name()]
    diz('malhas', len(hs), 'pedras', sum(c.get_instance_count() for c in hs), 'material', sorted({c.get_material(0).get_name() for c in hs}))
    for k, c in enumerate(hs[:5]):
        q = [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]; q = [a[1] if isinstance(a, tuple) else a for a in q]; m = sorted(q, key=lambda a: a.scale3d.x)[len(q) // 2]; p = m.translation; d = m.scale3d.x * 45; vai(p + unreal.Vector(500, 300, 150)); yield 3
        r = foto_de(p + unreal.Vector(d, d * .6, d * .9 + 150), p); yield 2; yield from foto('pedra17_%d' % k); r()


# ---------------------------------------------------------------- V20a (juntar a testes/jogar.py depois de t17b.py; usa confere17, limpa17b, rua17b, atras17b, poe17b). Funcoes: cartao20a, bolso20a, barulho20a, carros20a, mapa20a
def dono20a(classe): return todos(classe)[0]


def cartao20a():
    """cartao na mochila paga no site; o que falta sai da conta; o receptador nao compra; o saldo nao ganha bonus"""
    yield from rua17b(); C = 'Cartão de crédito'
    poe_var('ItNome', [C, 'Celular', C]); poe_var('ItValor', [300, 400, 250]); poe_var('Banco', 1000); poe_var('Dinheiro', 50); chama('Conta')
    chama('PoeAba', 1); chama('MudaTela', 12); yield .5; yield from foto('c20a_site'); chama('UsaCart'); yield .3; confere17('cartao escolhido', g('CartSel'), True); yield from foto('c20a_usando')
    chama('Paga', 400); confere17('400: um cartao zera, o outro fica com 150', (list(g('ItNome')), list(g('ItValor')), g('Banco'), g('Dinheiro')), (['Celular', C], [400, 150], 1000, 50))
    chama('Paga', 500); confere17('500: 150 do cartao e 350 da conta', (list(g('ItNome')), g('Banco'), g('CartSel')), (['Celular'], 650, False))
    poe_var('ItNome', [C]); poe_var('ItValor', [100]); chama('UsaCart'); chama('Paga', 5000); confere17('nem somando da: nada e gasto', (list(g('ItValor')), g('Banco')), ([100], 650))
    chama('UsaCart'); chama('Paga', 100); confere17('sem escolher o cartao: so a conta', (list(g('ItValor')), g('Banco')), ([100], 550))
    poe_var('ItNome', [C, 'Celular']); poe_var('ItValor', [100, 400]); chama('VendeTudo'); confere17('receptador nao leva o cartao', list(g('ItNome')), [C]); chama('MudaTela', 1); yield .3
    ps = todos(PED); n = sum(C in list(g('ItNomes', p)) for p in ps); diz('gente com cartao', n, 'de', len(ps), 'ESPERADO perto de 45%')


def bolso20a():
    """a mao vai ao bolso com o jogador andando; soltar o X devolve a animacao normal"""
    yield from rua17b()
    for nome, agacha in (('em_pe', False), ('agachado', True)):
        limpa17b(); p = rua9()[0]; atras17b(p, 1.2, agacha); yield .5; baixa('Furta'); yield .2; confere17(nome + ': comecou e a mao foi', (g('FtAtivo'), g('MvI')), (True, 8))
        t0 = time.time()
        while time.time() - t0 < 1.2 and g('FtAtivo'): atras17b(p, 1.2, agacha); yield .05
        yield from foto('b20a_' + nome); solta('Furta'); yield .4; confere17(nome + ': soltou', (g('FtAtivo'), g('MvI')), (False, -1)); yield from foto('b20a_%s_fim' % nome)


def barulho20a():
    """orelha, 'Mas que barulho e esse?', vai ate o barulho; vendo o ladrao, grita e liga; sem ver, volta ao lugar"""
    yield from rua17b()
    for caso in ('ve', 'nao_ve'):
        limpa17b(); chama('Agacha', False); q = [p for p in rua9() if not g('Pm', p) and g('Banco', p) == 0][0]; perto(q, 9); yield .3; onde = q.get_actor_location(); alvo = J.get_actor_location()
        if caso == 've': chama('BotaMascara', True)
        chama('VaiVer', alvo, o=q); confere17(caso + ': reclama e vai', (g('Estado', q), g('Leg')), (18, 'Mas que barulho é esse?')); yield from foto('o20a_%s_vai' % caso); t0 = time.time()
        while time.time() - t0 < 45 and g('Estado', q) == 18: yield .1
        diz(caso, 'aos %.0f s' % (time.time() - t0), 'estado', g('Estado', q), 'legenda', g('Leg'), 'a %.0f cm do lugar' % (q.get_actor_location() - onde).length(), 'ESPERADO ve: 4 (ligando) e "Que porra é essa? Socorro, polícia!"; nao_ve: 0, 1 ou 10, perto do lugar'); yield from foto('o20a_%s_fim' % caso)
    limpa17b(); chama('BotaMascara', True); q = [p for p in rua9() if not g('Pm', p)][0]; perto(q, 12); poe_var('Procurado', 0); r = {}
    for nome, ferr in (('gazua', 0), ('furadeira', 1)):
        poe_var('Ouvido', 0.0); poe_var('OuvidoEm', -999.0); poe_var('Ferr', ferr); poe_var('Acao', 2); chama('AchaOuvinte'); r[nome] = g('Orelha'); poe_var('Acao', 0)
    confere17('na rua so a furadeira e ouvida', r, {'gazua': False, 'furadeira': True})
    ps = [c for c in coisas8(2) if not g('Aberta', c) and g('Reforco', c) < 3 and g('Trancada', c)]
    if ps: c = ps[0]; chama('AbrePorta', g('Centro', c)); yield .3; confere17('abre a porta trancada do caminho', (g('Aberta', c), g('Trancada', c)), (True, False))


def carros20a():
    """3 modelos diferentes por dia; paga pelo estado do carro; nao paga duas vezes; vai no jogo salvo"""
    yield from rua17b(); chama('NovosPc'); ids = list(g('PcId')); confere17('3 modelos diferentes', (len(ids), len(set(ids)), list(g('PcOk'))), (3, 3, [False] * 3)); v = list(g('PcVal')); diz('pedidos', [(g('PcNomes')[i], x) for i, x in zip(ids, v)])
    pg = [chama('PcPaga', 0, float(x)) for x in (100, 90, 50, 39)]; diz('paga com 100, 90, 50 e 39%', pg, 'ESPERADO caindo, e 0 no ultimo'); mod = g('PcMod')[ids[0]]
    cs = [c for c in todos(CAR) if g('Modelo', c) == mod and g('Origem', c) != 2]
    if cs:
        c = cs[0]; poe_var('Carro', c); confere17('reconhece o carro', chama('PcCarro'), 0); poe17b(c, 'VidaC', 100.0); b = g('Banco'); chama('PcEntrega'); confere17('pagou na conta', (g('PcOk')[0], g('Banco') > b), (True, True)); b = g('Banco'); chama('PcEntrega'); confere17('nao paga de novo', g('Banco'), b)
    else: diz('nenhum carro do modelo', mod)
    chama('MudaTela', 11); yield .5; yield from foto('p20a_mochila'); chama('MudaTela', 1); yield .3


def mapa20a():
    """marcadores em cima dos lugares e minimapa redondo, tambem procurado e com marca longe"""
    yield from rua17b(); m = dono20a('/Game/Roubo/BP_Mundo'); chama('MudaTela', 7); yield .5; yield from foto('m20a_mapa'); chama('MudaTela', 1); yield .3
    poe_var('Marca', unreal.Vector(0, 0, 600)); poe_var('TemMarca', True); yield .3; yield from foto('m20a_mini'); poe_var('Procurado', 1); poe_var('AreaC', J.get_actor_location()); poe_var('BuscaAte', g('Agora') + 60); yield .3; yield from foto('m20a_mini_procurado'); limpa17b(); poe_var('TemMarca', False)
    diz('lugares', len(g('Lugar', m)), 'tipos', sorted(set(g('LugarTipo', m))))


# ---------------------------------------------------------------- V20b (juntar a testes/jogar.py): cidade nova. Funcoes: mapa20b, lugares20b, velho20b
def pisa20b(x, y, alto=2600):
    r = unreal.SystemLibrary.line_trace_single(W, V(x, y, alto), V(x, y, -3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True); h = r.to_tuple() if r else None
    return (h[9].get_actor_label() if h and h[9] else '?', h[4].z if h else None)


def mapa20b():
    """400 pontos cuja cor ja foi conferida na imagem: no mundo tem de ser pista onde a imagem mostra pista, e calcada onde mostra calcada. Fotos da tela M com a seta na rua e na calcada"""
    yield from comeca(False); pts = json.load(open(P + 'Ferramentas/mapa/pontos_prova.json')); cont = {}
    for i, (q, x, y) in enumerate(pts):
        n = pisa20b(x, y)[0]; k = 'rua' if n.startswith(('Rua', 'Faixas')) else 'calcada' if n.startswith('Calc') else 'coberto por ' + n.split('_')[0].split(' ')[0]; cont[q, k] = cont.get((q, k), 0) + 1
        if i % 40 == 0: yield 0
    diz('pontos', cont); certo = sum(v for (a, b), v in cont.items() if a == b); troca = sum(v for (a, b), v in cont.items() if a != b and b in ('rua', 'calcada')); diz('ok' if certo > 250 and troca <= 8 else 'FALHOU', 'mundo x imagem: certos', certo, 'trocados', troca)
    cq = next(p for p in pts if p[0] == 'calcada' and pisa20b(p[1], p[2])[0].startswith('Calc'))
    for nome, x, y in (('rua', 650, 136), ('calcada', cq[1], cq[2])):
        vai(chao(x, y)); yield 1.5; diz(nome, 'pisa em', pisa20b(x, y)[0]); yield from foto('m20b_mini_' + nome); yield from aperta('M'); yield .6; yield from foto('m20b_tela_' + nome); yield from aperta('M'); yield .5


def lugares20b():
    """cada local com chao na frente e sem terreno por cima; condominio, delegacia, vagas, desmanches; foto do alto de cada ilha"""
    yield from comeca(False); ruim = []
    for i, l in enumerate(L['locais']):
        d = L['tam_predios'][l['tipo']][1] / 2; ca, sa = math.cos(l['ang']), math.sin(l['ang']); x, y = l['x'] + (d + 2) * sa, l['y'] - (d + 2) * ca; n, z = pisa20b(x, y, l['z'] * 100 + 230)
        if z is None or abs(z / 100 - l['z']) > 1.6 or z < 60: ruim.append((i, l['nome'], n, z and round(z / 100, 1), round(l['z'], 1)))
    confere17('frente dos locais', ruim, [])
    for t, q in (('Inicio', 1), ('SaidaDelegacia', 1), ('SaidaHospital', 1), ('Vaga0', 1), ('Vaga1', 1), ('Vaga2', 1), ('Vaga3', 1), ('VagaReboque0', 1), ('VagaLoja', 1), ('Desmanche', 4), ('PatioDesmanche', 4)):
        a = list(G.get_all_actors_with_tag(W, t)); confere17(t, (len(a), all(o.get_actor_location().z > 50 for o in a)), (q, True))
    for nome, x, y, z, ax, ay in (('oeste', 560, 1000, 26000, 560, 560), ('leste', 1690, 1000, 26000, 1690, 560), ('delegacia', 683, 540, 2600, 683, 490), ('condominio', 545, 453, 1700, 600, 453), ('praca', 794, 590, 3500, 794, 500)):
        c = PC.get_editor_property('player_camera_manager'); cam = W.spawn_actor(unreal.CameraActor, unreal.Transform(V(x, y, z), unreal.MathLibrary.find_look_at_rotation(V(x, y, z), V(ax, ay, 500)))) if hasattr(W, 'spawn_actor') else None
        if cam: PC.set_view_target_with_blend(cam); yield 1.5; yield from foto('l20b_' + nome); PC.set_view_target_with_blend(J)
        else: vai(chao(ax, ay)); yield 1.5; yield from foto('l20b_' + nome)


def velho20b():
    """jogo salvo na cidade antiga, com o jogador e o carro em lugares que mudaram: volta em casa, movel no mesmo canto da casa nova"""
    yield from comeca(False); chama('CriaMovel', 16, V(549.9, 161.0, 547), 0.0); yield .3; chama('SalvaJogo', False); s = G.load_game_from_slot('Teste', 0)
    for n, v in (('MapaV', 0), ('Pos', V(1180, 700, -2000)), ('CarroMod', 'van'), ('CarroOrig', 1), ('CarroPos', V(700, 480, 480)), ('BauNome', ['TV']), ('BauValor', [900]), ('MvPos', [V(549.9, 161.0, 547)])): s.set_editor_property(n, v)
    G.save_game_to_slot(s, 'Teste', 0); vai(chao(650, 136)); yield .5; antes = len(list(g('Moveis'))); chama('CarregaJogo'); yield 1.5
    ini = G.get_all_actors_with_tag(W, 'Inicio')[0]; confere17('voltou em casa', dist(ini) < 3, True); confere17('carro roubado ficou na cidade antiga', g('TemCS'), False); confere17('porta-malas foi para a mochila', 'TV' in list(g('ItNome')), True)
    m = list(g('Moveis'))[-1]; v = G.get_all_actors_with_tag(W, 'Vaga0')[0]; c = m.get_actor_location(); d = c - v.get_actor_location(); diz('movel a', round(d.length() / 100, 2), 'm da garagem; veio', len(list(g('Moveis'))) - antes); confere17('movel dentro da casa nova', 6 < d.length() / 100 < 12 and abs(d.z) < 60, True); yield from foto('v20b_casa')
    chama('SalvaJogo', False); confere17('marca da cidade nova', G.load_game_from_slot('Teste', 0).get_editor_property('MapaV'), 20)



# ---------------------------------------------------------------- V21 (juntar a testes/jogar.py): paredes altas, lojas e casas novas. Funcoes: alturas21, lojas21, cofres21
def no21(l, x, y, z):
    lj = l.get('tipo') == 'loja'; e = l.get('f', 1.0) if lj else 1.0; x, y = x * e, ((y + 5.5) * e - 5.5 if lj else y); c, q = math.cos(l['ang']), math.sin(l['ang'])
    return V(l['x'] + x * c - y * q, l['y'] + x * q + y * c, (l['z'] + z) * 100)


def raio21(a, b):
    r = unreal.SystemLibrary.line_trace_single(W, a, b, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, False); h = r.to_tuple() if r else None
    return (h[4], h[9].get_actor_label() if h[9] else '?') if h else (None, None)


def alt21(l, x, y, z0=.12):
    """altura do forro sobre um ponto da planta, contada do piso de la"""
    p, _ = raio21(no21(l, x, y, z0 + 1.5), no21(l, x, y, z0 + 14)); return round((p.z - no21(l, x, y, z0).z) / 100, 2) if p else None


def alturas21():
    """forro alto em toda loja, casa, deposito, hospital, delegacia e cofre; ninguem preso na parede; fotos com a camera la dentro"""
    yield from comeca(False); baixo = []
    for l in L['locais']:
        if l['tipo'] != 'loja': continue
        m = [a for a in (alt21(l, x, y) for x, y in ((0, -1.0), (1.9, 1.0), (-1.6, -3.0))) if a is not None]
        if not m or max(m) < 4.3: baixo.append((l['nome'], l['bairro'], m))
        if l.get('fundos', True):
            m = [a for a in (alt21(l, x, 9.2) for x in (-4.6, 1.0, 5.0)) if a is not None]
            if not m or max(m) < 3.6: baixo.append((l['nome'], l['bairro'], 'deposito', m))
        yield 0
    confere17('forro das lojas', baixo, [])
    b = next(l for l in L['locais'] if l['tema'] == 'banco'); c = alt21(b, -.6, 13.4, 1.22); confere17('cofre do banco alto', c is not None and 3.7 < c < 4.4, True); diz('cofre do banco', c)
    for l in json.load(open(P + 'Ferramentas/roubo/casas.json', encoding='utf-8')):
        m = [a for a in (alt21(l, x, y) for x, y in ((-3, 0), (3, 2), (0, 3.6))) if a is not None]
        if not m or max(m) < 3.4: baixo.append((l['nome'], m))
    confere17('forro das casas', baixo, [])
    for t, k in (('burger', 0), ('joia', 1), ('roupa', 1), ('farmacia', 1), ('lanche', 1), ('bebida', 2), ('ferragem', 1), ('loterica', 0)):
        vai(local(t, 0, -4.0, .15, k)); PC.set_control_rotation(unreal.Rotator(0, -10, math.degrees([q for q in L['locais'] if q['tema'] == t][k]['ang']) + 90)); yield 1.5; yield from foto('a21_%s_%d' % (t, k))
    confere17('jogador dentro da loja', J.get_actor_location().z > 0, True)


def lojas21():
    """12 lojas novas e 16 casas para roubar: porta, cofre ou armario, gente, caixa e valor de cada bairro; memoria e quadros"""
    yield from comeca(False); CO = list(todos(COI)); confere17('locais', len(L['locais']), 54); falta = []
    tipo = lambda a: a.get_editor_property('Tipo'); junto = lambda p, m, ts: [a for a in CO if tipo(a) in ts and (a.get_actor_location() - p).length() < m * 100]
    for l in L['locais'][42:]:
        p = no21(l, 0, 3, 1)
        for nome, ts in (('caixa registradora ou cofre', (1, 3, 16)), ('porta', (2, 14)), ('mercadoria', (0,))):
            if not junto(p, 14, ts): falta.append((l['nome'], l['bairro'], nome))
        if not [q for q in list(g('Pessoas')) if (q.get_actor_location() - p).length() < 1500]: falta.append((l['nome'], l['bairro'], 'gente'))
        yield 0
    casas = [c for c in json.load(open(P + 'Ferramentas/roubo/casas.json', encoding='utf-8')) if c['casa'] < 0 and not c['nome'].startswith('Condominio')]; confere17('casas para roubar', len(casas), 16)
    for c in casas:
        p = no21(c, 0, 0, 1)
        if not junto(p, 10, (2, 14)): falta.append((c['nome'], 'porta'))
        if len(junto(p, 10, (0, 3, 4, 16, 17))) < 3: falta.append((c['nome'], 'coisas para levar', len(junto(p, 10, (0, 3, 4, 16, 17)))))
    confere17('falta nos lugares novos', falta, [])
    diz('atores', len(G.get_all_actors_of_class(W, unreal.Actor)), 'coisas', len(CO), 'pessoas', len(list(g('Pessoas'))))
    for i, c in enumerate(casas[:3] + casas[-3:]):
        vai(no21(c, 0, 0, .2)); PC.set_control_rotation(unreal.Rotator(0, -10, math.degrees(c['ang']) - 90)); yield 1.5; yield from foto('c21_casa_%d' % i)
    for i, l in enumerate(L['locais'][42:]):
        vai(no21(l, 3, -14, .5)); PC.set_control_rotation(unreal.Rotator(0, 0, math.degrees(l['ang']) + 100)); yield 1.5; yield from foto('c21_loja_%02d' % i)


def cofres21():
    """fator do bairro no cofre; 15 por cento com arma sem municao; pegar a arma da a arma de pente vazio, e nao da duas vezes"""
    yield from comeca(False, rico=False); CO = [a for a in todos(COI) if a.get_editor_property('Tipo') == 3 and len(list(a.get_editor_property('CofMalhas'))) <= 2]
    f = sorted({round(a.get_editor_property('Fator'), 2) for a in CO}); diz('fatores', f); confere17('fator muda por bairro', len(f) >= 8 and f[0] < 1 < f[-1] <= 1.81, True)
    a = CO[0]; n = 0
    for i in range(1000):
        chama('Enche', o=a); n += any('sem munição' in str(q) for q in a.get_editor_property('ItNomes'))
        if i % 100 == 0: yield 0
    diz('armas em 1000 cofres', n); confere17('perto de 15 por cento', 110 <= n <= 190, True)
    for nome, k in (('Pistola', 1), ('Escopeta', 2), ('Fuzil', 3)):
        t = list(g('Tem')); t[k] = False; J.set_editor_property('Tem', t); chama('Guarda0', nome + ' sem munição', 0); yield .3
        confere17(nome + ' achada', (list(g('Tem'))[k], list(g('Pente'))[k], k + 4 in list(g('Rd'))), (True, 0, k != 3)); chama('Guarda0', nome + ' sem munição', 0); yield .2; confere17(nome + ' repetida', str(g('Aviso')).startswith('Você já tem'), True)
    yield from foto('k21_arma')



def andar17():
    """pessoas andando: giro por segundo, pulo de posicao, se o corpo aponta para onde vai e se pisa na calcada; fotos de uma esquina"""
    yield from comeca(False); vai(chao(650, 136)); yield 4
    P = sorted([p for p in g('Pessoas') if g('Estado', p) == 0 and not g('Fixo', p)], key=dist)[:16]; ant = {}; giro, pulo, torto, onde, vao = [], [], [], {}, []; t0 = time.time(); k = 0
    while time.time() - t0 < 30:
        yield 0; agora = unreal.SystemLibrary.get_game_time_in_seconds(W); k += 1
        for p in P:
            if g('Estado', p) != 0: ant.pop(p, None); continue
            c, y = p.get_actor_location(), p.get_actor_rotation().yaw
            if p in ant:
                c0, y0, a0 = ant[p]; dt = agora - a0
                if dt < .004: continue
                d = c - c0; v = math.hypot(d.x, d.y); w = abs((y - y0 + 180) % 360 - 180) / dt; giro.append(w)
                if v / dt > 420: pulo.append((round(v), g('Interno', p)))
                if v / dt > 40: torto.append(abs((math.degrees(math.atan2(d.y, d.x)) - y + 180) % 360 - 180))
                if k % 15 == 0: r_ = unreal.SystemLibrary.line_trace_single(W, c + unreal.Vector(0, 0, 60), c - unreal.Vector(0, 0, 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True); h_ = r_.to_tuple() if r_ else None; n = h_[9].get_actor_label().split('_')[0] if h_ and h_[9] else '?'; vao.append(abs(h_[4].z - c.z) if h_ else 999); q = ('dentro' if g('Interno', p) else 'rua', n); onde[q] = onde.get(q, 0) + 1
            ant[p] = (c, y, agora)
    giro.sort(); torto.sort(); q = lambda a, f: round(a[int(len(a) * f)]) if a else None
    diz('pessoas', len(P), 'amostras', len(giro), 'giro graus/s: 95%', q(giro, .95), '99%', q(giro, .99), 'maior', q(giro, .9999)); diz('corpo x caminho graus: 95%', q(torto, .95), 'maior', q(torto, .9999)); vao.sort(); diz('pe a cm do chao: 95%', q(vao, .95), 'maior', q(vao, .9999)); diz('onde pisam', sorted(onde.items(), key=lambda a: -a[1])[:14])
    confere17('giro maximo de gente', q(giro, .99) is not None and q(giro, .99) < 260, True); confere17('pulos de posicao', pulo[:8], [])
    for i, p in enumerate(P[:3]):
        c = p.get_actor_location(); f = p.get_actor_forward_vector(); vai(c - f * 420 + unreal.Vector(0, 0, 60)); PC.set_control_rotation(unreal.Rotator(0, -8, p.get_actor_rotation().yaw)); yield .6; yield from foto('n17_%d_a' % i); yield 1; yield from foto('n17_%d_b' % i)


def calcada17():
    """a frente da loterica da Vila da Colina, da foto do usuario, e as outras em que a terra passava por cima"""
    yield from comeca(False); ruim = {}
    for l in L['locais']:
        if l['tipo'] != 'loja': continue
        for x in [i * .5 - 7 for i in range(29)]:
            for y in [-5.9 - .35 * j for j in range(12)]:
                p = no21(l, x, y, 1.2); n, zz = pisa20b(p.x / 100 + L['tam'][0] / 2, p.y / 100 + L['tam'][1] / 2, p.z + 100)
                if n.startswith('Terreno_') and abs(x) < 6.6: ruim[l['nome'] + ' ' + l['bairro']] = ruim.get(l['nome'] + ' ' + l['bairro'], 0) + 1
        yield 0
    diz('grama na frente das lojas (pontos de 0,2 m2)', ruim)
    for i, (t, b) in enumerate((('LOTÉRICA', 'Vila da Colina'), ('HAMBURGUERIA', 'Vila da Colina'), ('LANCHONETE', 'Bairro do Parque'))):
        l = next(q for q in L['locais'] if q['nome'] == t and q['bairro'] == b); vai(no21(l, -4, -12.5, .6)); PC.set_control_rotation(unreal.Rotator(0, -14, math.degrees(l['ang']) + 62)); yield 1.5; yield from foto('g17_%d' % i)



def lixo17():
    """lixeira: F vasculha (uma vez por dia), E esconde; TAB, aba CRAFT: receitas, cores e botao, clicando com o mouse"""
    yield from comeca(False, None, False); quieto17(); poe_var('Mochila', 45); chama('PoeMoch'); bolso17(); poe_var('SucQt', [0, 0, 0]); clica = lambda x, y: _clica17(x, y)
    lx = [c for c in todos(COI) if g('Tipo', c) == 4]; confere17('lixeiras no mapa', len(lx) > 0, True); diz('quantas', len(lx)); c = min(lx, key=dist)
    perto(c, 1.3); olha(g('Centro', c)); yield .8; diz('dica', g('Dica')); confere17('dica com F', 'Vasculhar o lixo' in g('Dica'), True); yield from foto('x17_dica')
    poe_var('Crime', 0.0); yield from aperta('F'); yield .5; confere17('vasculhando', g('Acao'), 9); confere17('nao conta como crime', g('Crime') < g('Agora'), True); yield 1; yield from foto('x17_vasculha'); yield 4
    a = sum(g('SucQt')); confere17('terminou de vasculhar', (g('Acao'), a > 0 or 'Nada de' in g('Aviso')), (0, True)); diz('sucata', list(g('SucQt')), 'aviso', g('Aviso')); yield from foto('x17_achou')
    yield from aperta('F'); yield .5; confere17('segunda vez no mesmo dia nao da', (g('Acao'), sum(g('SucQt'))), (0, a)); diz('aviso', g('Aviso'), 'dica', g('Dica'))
    yield from aperta('E'); yield .6; confere17('E esconde', g('Escondido'), True); yield from aperta('F'); yield .3; confere17('escondido, F nao vasculha', g('Acao'), 0); yield from aperta('E'); yield .6; confere17('E sai', g('Escondido'), False)
    achados = {}; d0 = g('Dinheiro'); vazias = 0; mudas = 0      # o que sai em 200 lixeiras
    for _ in range(200):
        poe_var('SucQt', [0, 0, 0]); poe_var('AlvoCoisa', c); chama('AchaLixo'); q = tuple(g('SucQt')); vazias += sum(q) == 0; mudas += sum(q) == 0 and 'Nada de' not in g('Aviso'); achados['eletronica'] = achados.get('eletronica', 0) + q[0]; achados['metalica'] = achados.get('metalica', 0) + q[1]; achados['comum'] = achados.get('comum', 0) + q[2]
    confere17('lixeira nunca da dinheiro', g('Dinheiro'), d0); confere17('vazias perto de 80 de 200', 50 <= vazias <= 110, True); confere17('vazia sempre avisa', mudas, 0)
    diz('200 lixeiras', achados, 'vazias', vazias, 'chaves de fenda', g('Qtd')[36]); bolso17(); H = PC.get_hud()
    poe_var('SucQt', [0, 2, 2]); yield from aperta('TAB'); yield .5; yield from foto('x17_mochila'); confere17('abre na mochila', g('AbaI', H), 0); yield from clica(960, 85); yield .3; confere17('clique na aba CRAFT', g('AbaI', H), 1); yield from foto('x17_craft')
    yield from clica(340 + 517, 300 + 109); yield .3; confere17('clique em CRAFTAR faz a gazua', (g('Qtd')[0], list(g('SucQt'))), (1, [0, 1, 1])); yield from foto('x17_feito')
    yield from clica(340 + 517, 300 + 160 + 109); yield .2; confere17('sem material o clique nao faz nada', (g('Qtd')[2], list(g('SucQt'))), (0, [0, 1, 1])); poe_var('SucQt', [20, 20, 20])
    for b, (i, x, y) in enumerate(((0, 0, 0), (36, 632, 0), (2, 0, 160), (1, 632, 160))): n = g('Qtd')[i]; yield from clica(340 + 517 + x, 300 + 109 + y); yield .2; confere17('craft %s' % g('BcNome')[b], g('Qtd')[i], n + 1)
    yield from foto('x17_cheio'); n = list(g('Qtd')); yield from clica(340 + 517, 300 + 320 + 109); yield .2; confere17('sem broca, macarico nem placa na aba CRAFT', list(g('Qtd')), n)
    yield from clica(680, 85); yield .3; confere17('volta para a mochila', g('AbaI', H), 0); yield from aperta('TAB'); yield .4; confere17('fechou', g('Tela'), 1)


def _clica17(x, y):
    chama('FingeMouse', x / 1.5, y / 1.5, o=PC.get_hud()); yield .15; yield from aperta('ESQ', .06)



def tiroteio17():
    """tiro na rua: pedestres correm para longe; carros aceleram, nao param por gente e atropelam; so carro na frente segura; depois tudo volta ao normal"""
    yield from comeca(False, None, False); CAR = '/Game/Cidade/BP_Carro'; a = chao(710, 132); vai(a); yield 3; agora = lambda: unreal.SystemLibrary.get_game_time_in_seconds(W)
    def perto_():
        ps = [p for p in g('Pessoas') if not g('Fixo', p) and not g('Interno', p) and not g('Pm', p) and dist(p) < 55 and g('Estado', p) in (0, 1, 3, 4)]; cs = [c for c in todos(CAR) if g('Modo', c) == 0 and not g('Policia', c) and dist(c) < 75 and not c.get_editor_property('hidden')]; return ps, cs
    ps, cs = perto_(); diz('antes: gente', len(ps), 'correndo', sum(g('Estado', p) == 3 for p in ps), 'carros', len(cs), 'velocidades', sorted(round(g('Vel', c)) for c in cs)); d0 = {p: dist(p) for p in ps}; v0 = max([g('Vel', c) for c in cs] or [0]); confere17('sem tiro ninguem em panico', any(g('Pan', c) for c in cs), False)
    v1 = 0; pan = 0; t0 = time.time()
    while time.time() - t0 < 9:
        poe_var('BalaEm', g('Agora') + 1.0); poe_var('BalaPos', J.get_actor_location()); yield .3
        for c in cs: v1 = max(v1, g('Vel', c)); pan = max(pan, sum(g('Pan', c) for c in cs))
        if 2 < time.time() - t0 < 2.4: yield from foto('t17_panico')
    vivos = [p for p in ps if g('Estado', p) not in (6, 8)]; confere17('gente correndo', sum(g('Estado', p) in (3, 4) for p in vivos) >= .8 * len(vivos), True); diz('depois: estados', sorted(g('Estado', p) for p in ps), 'mais longe que antes', sum(dist(p) > d0[p] for p in vivos), 'de', len(vivos)); diz('carros em panico', pan, 'de', len(cs), 'velocidade maxima', round(v0), '->', round(v1)); yield from foto('t17_correm')
    confere17('carros em panico', pan >= 1, True)
    # uma pessoa parada bem na frente de um carro em panico e atropelada; sem panico o carro para
    for caso in ('panico', 'calmo'):
        ate = time.time() + 30
        while caso == 'calmo' and time.time() < ate and any(g('Pan', c) for c in todos(CAR)): yield .5
        cs = sorted([c for c in todos(CAR) if g('Modo', c) == 0 and not g('Policia', c) and not c.get_editor_property('hidden') and dist(c) < 170 and not g('NoSinal', c)], key=dist); ok = None
        for c in cs[:6]:
            p = [q for q in g('Pessoas') if not g('Fixo', q) and not g('Interno', q) and not g('Pm', q) and g('Estado', q) in (0, 1, 3)][0]; f = c.get_actor_forward_vector(); lado = c.get_actor_location() + c.get_actor_right_vector() * 1500; vai(lado, 95); olha(c.get_actor_location() + f * 800); yield .4
            if caso == 'panico': poe_var('BalaEm', g('Agora') + 1.5); poe_var('BalaPos', c.get_actor_location()); yield 1.2
            chama('Poe', 10, g('AnimPara', p), True, 0.0, o=p); s = g('Spl', c); d = (g('Dist', c) + 1500) % g('Comp', c); onde = s.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD); p.set_actor_location(onde, False, True); t0 = time.time(); r = 'nada'
            while time.time() - t0 < 5:
                if caso == 'panico': poe_var('BalaEm', g('Agora') + 1.0); poe_var('BalaPos', c.get_actor_location())
                if caso == 'panico' and g('Estado', p) in (3, 0): chama('Poe', 10, g('AnimPara', p), True, 0.0, o=p); p.set_actor_location(onde, False, True)
                yield .1
                if g('Estado', p) in (6, 8): r = 'atropelado a %d' % g('Vel', c); yield from foto('t17_' + caso); break
                if caso == 'calmo' and g('Vel', c) < 5: r = 'parou'; yield from foto('t17_' + caso); break
            diz(caso, 'carro', r); chama('Foge', False, o=p) if g('Estado', p) == 10 else None
            if r != 'nada': ok = r; break
        confere17('%s: %s' % (caso, 'atropela' if caso == 'panico' else 'freia'), bool(ok) and ok.startswith('atrop' if caso == 'panico' else 'parou'), True)


def becos17():
    """grama passando pelo piso dos becos e dos fundos"""
    yield from comeca(False); TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ruim, n = {}, 0
    for a in G.get_all_actors_of_class(W, unreal.StaticMeshActor):
        m = a.static_mesh_component.static_mesh
        if not m or not m.get_name().startswith(('beco', 'SM_beco')): continue
        n += 1; t = a.get_actor_transform()
        for i in range(36):
            for j in range(9):
                o = unreal.MathLibrary.transform_location(t, unreal.Vector(-875 + 50 * i, 1165 + 50 * j, 0)); r = unreal.SystemLibrary.line_trace_single(W, o + unreal.Vector(0, 0, 60), o - unreal.Vector(0, 0, 60), TT, True, [J], unreal.DrawDebugTrace.NONE, True); h = r.to_tuple() if r else None
                if h and h[9] and h[9].get_actor_label().startswith('Terreno_'): ruim[a.get_actor_label()] = ruim.get(a.get_actor_label(), 0) + 1
        yield 0
    diz('becos', n, 'com grama no piso', ruim)



def rodas17():
    """todas as rodas retas: transito andando, carros parados do cenario e o carro do jogador; so viram quando ele dobra"""
    yield from comeca(False, None, False); CAR = '/Game/Cidade/BP_Carro'; ML_ = unreal.MathLibrary; vai(chao(710, 132)); yield 2
    def torto(c):      # angulo entre o eixo de cada roda e o lado do carro (0 = reta)
        lado = c.get_actor_right_vector(); r = []
        for q in c.get_components_by_class(unreal.StaticMeshComponent):
            if q.get_name() in ('Roda1', 'Roda2', 'Roda3', 'Roda4'): e = q.get_right_vector(); r.append(math.degrees(math.acos(max(-1, min(1, abs(e.x * lado.x + e.y * lado.y + e.z * lado.z))))))
        return max(r or [0])
    def tomba(c):      # no transito a roda da frente vira de lado nas curvas; o que nao pode e tombar, nem a de tras virar
        cima, lado, r = c.get_actor_up_vector(), c.get_actor_right_vector(), [0]
        for q in c.get_components_by_class(unreal.StaticMeshComponent):
            if q.get_name() in ('Roda1', 'Roda2', 'Roda3', 'Roda4'): e = q.get_right_vector(); r.append(math.degrees(math.asin(min(1, abs(e.dot(cima)))))); r.append(math.degrees(math.acos(min(1, abs(e.dot(lado))))) if q.get_name() in ('Roda1', 'Roda3') else 0)
        return max(r)
    pior = {}; t0 = time.time()
    while time.time() - t0 < 20:
        for c in todos(CAR):
            if g('Modo', c) in (0, 1, 2, 4): k = (str(g('Modelo', c)), g('Modo', c)); pior[k] = max(pior.get(k, 0), tomba(c))
        yield .25
    import json as jr_; med_ = jr_.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/modelos/rodas_unreal.json')); tam = {}
    for c in todos(CAR):
        for q in c.get_components_by_class(unreal.StaticMeshComponent):
            if q.get_name() == 'Roda2' and q.static_mesh and q.static_mesh.get_name().endswith('_roda'): b = q.static_mesh.get_bounding_box(); n = q.static_mesh.get_name()[3:-5]; p = med_[n]['p']; u_ = {v for t_ in med_[n]['t'] for v in t_}; tam[n] = max(abs((b.max.to_tuple()[k] - b.min.to_tuple()[k]) - (max(p[v][k] for v in u_) - min(p[v][k] for v in u_))) for k in range(3))
    diz('graus fora do reto na malha', {k: v['graus'] for k, v in med_.items()}); confere17('malha das rodas reta', max(v['graus'] for v in med_.values()) < .2, True)
    diz('roda no jogo x roda medida (cm)', {k: round(v, 2) for k, v in tam.items()}); confere17('a roda do jogo e a consertada', max(tam.values()) < .3, True)
    diz('modelos medidos', len({k[0] for k in pior}), 'pior por modelo e modo', {k: round(v, 1) for k, v in pior.items() if v > .5}); confere17('nenhuma roda torta no transito', max(pior.values()) < .6, True)
    # carros parados do cenario: instancias de roda contra instancias da lataria
    corpo, roda = {}, {}
    for a in G.get_all_actors_of_class(W, unreal.Actor):
        for q in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = q.static_mesh
            if not m or not m.get_path_name().startswith('/Game/Modelos/'): continue
            n = m.get_name()[3:]; d = roda if n.endswith('_roda') else corpo; n = n[:-5] if n.endswith('_roda') else n
            for i in range(q.get_instance_count()): t = q.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t; d.setdefault(n, []).append((t.translation, ML_.transform_direction(t, unreal.Vector(0, 1, 0)).normal()))
    ruim, n = [], 0
    for c, rs in roda.items():
        for p, e in rs:
            perto_ = min(corpo.get(c) or [(p, e)], key=lambda x: (x[0] - p).length()); n += 1; k = math.degrees(math.acos(max(-1, min(1, abs(e.dot(perto_[1]))))))
            if k > .6: ruim.append((c, round(k, 1)))
    diz('rodas paradas', n, 'de', sorted(roda), 'tortas', len(ruim), ruim[:8]); confere17('nenhuma roda torta parada', len(ruim), 0)
    # o jogador dirige: vira com a tecla e volta reta quando solta; sai virando e ela fica reta
    c = sorted([c for c in todos(CAR) if g('Modo', c) == 0 and not g('Policia', c) and not c.get_editor_property('hidden')], key=dist)[0]; c.set_editor_property('Ligado', True); chama('Estaciona', c.get_actor_transform(), o=c); c.set_editor_property('Ligado', True); yield .3; chama('EntraCarro', c); yield 1.5
    segura = lambda k, v: poe_var(k, v); t0 = time.time(); v = 0
    while time.time() - t0 < 1.2: segura('sDir', True); yield 0; v = max(v, torto(c))
    yield from foto('t17_dobra'); segura('sDir', False); yield 1.2; confere17('vira quando ele dobra', v > 10, True); confere17('volta reta', round(torto(c)), 0); diz('virou ate', round(v))
    t0 = time.time()
    while time.time() - t0 < 1: segura('sEsq', True); yield 0
    chama('SaiCarro'); segura('sEsq', False); yield 1.5; confere17('fica reta quando ele sai', round(torto(c), 1) < .6, True)
    # um retrato de cada modelo do transito
    vistos = set()
    for c in sorted(todos(CAR), key=dist):
        m = str(g('Modelo', c))
        if m in vistos or c.get_editor_property('hidden') or g('Modo', c) not in (0, 4) or len(vistos) >= 12: continue
        vistos.add(m); p = c.get_actor_location() + c.get_actor_forward_vector() * 420 + c.get_actor_right_vector() * 420; vai(p, 95); yield .3; olha(c.get_actor_location(), -8); yield from foto('t17_roda_' + m)


def rodasperto17():
    """retrato de frente, na altura da roda, de cada modelo de carro andando ou parado: os pneus tem de aparecer em pe e paralelos"""
    yield from comeca(False, None, False); CAR = '/Game/Cidade/BP_Carro'; vai(chao(710, 132)); yield 2; vistos = set()
    for c in sorted(todos(CAR), key=dist):
        m = str(g('Modelo', c))
        if m in vistos or c.get_editor_property('hidden'): continue
        vistos.add(m); vai(c.get_actor_location() - c.get_actor_forward_vector() * 900, 100); yield .5
        for k in range(2):
            rd = [q for q in c.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Roda1'][0]; alvo = c.get_actor_location(); alvo.z = rd.get_world_location().z + 15
            p = alvo + c.get_actor_forward_vector() * (620 if k == 0 else 420) + c.get_actor_right_vector() * (0 if k == 0 else 430); v_ = foto_de(p, alvo); yield .1; yield from foto('t17_pneu_%s_%d' % (m, k))
        v_()
    diz('modelos fotografados', len(vistos), sorted(vistos))


def tv17():
    """TV LED: 6 espacos na mochila (3 x 2), nas lojas, nas casas e no receptador, com a tela para o lado livre"""
    yield from comeca(False); COI_ = '/Game/Roubo/BP_Coisa'; poe_var('Mochila', 15); poe_var('ItNome', []); poe_var('ItValor', []); chama('Conta'); a = g('Usado'); ok = chama('Guarda', 'TV', 900); chama('Conta'); confere17('ocupa 6', g('Usado') - a, 6); diz('guardou', ok, 'casas', list(g('GrP')), 'tamanhos', list(g('GrTam')))
    n = 0
    while chama('Guarda', 'TV', 900) and n < 9: n += 1
    diz('na mochila de 15 cabem', 1 + n); poe_var('Mochila', 45); chama('Conta')
    for x, v in (('Micro-ondas', 400), ('Mala', 500), ('Celular', 300), ('Escopeta', 900), ('TV', 1200)): chama('Guarda', x, v)
    chama('Conta'); gr, tm = list(g('GrP')), list(g('GrTam')); usa = [c + d for c, t in zip(gr, tm) if c >= 0 for d in {1: (0,), 2: (0, 1), 3: (0, 1, 2), 4: (0, 1, 5, 6), 6: (0, 1, 2, 5, 6, 7)}[t]]; confere17('nada em cima de nada', len(usa), len(set(usa))); yield from aperta('TAB'); yield .6; yield from foto('t17_tv_mochila'); yield from aperta('TAB'); yield .5
    velhas = [a.get_actor_label() for a in G.get_all_actors_of_class(W, unreal.Actor) for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.static_mesh and q.static_mesh.get_path_name().startswith('/Game/Modelos/tv/')]; confere17('TV de tubo no mapa', len(velhas), 0)
    novas = [(a, q) for a in G.get_all_actors_of_class(W, unreal.Actor) for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.static_mesh and q.static_mesh.get_name() == 'SM_tv_led']; diz('LED no mapa', len(novas)); tr = lambda o, d, a: unreal.SystemLibrary.line_trace_single(W, o, o + d, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [a, J], unreal.DrawDebugTrace.NONE, True); livre = lambda o, d, a: (lambda r: r.to_tuple()[3] if r else 400)(tr(o, d * 400, a)); parede, dentro, feitas = [], [], {}
    for a, q in novas:
        o = q.get_world_location() + unreal.Vector(0, 0, 38); f = q.get_right_vector(); fr, tz = livre(o, f * -1, a), livre(o, f, a); tipo = 'receptador' if a.get_actor_label() == 'Mercadoria do receptador' else 'loja' if a.get_class().get_name().startswith('BP_Coisa') and 'Casa' not in a.get_actor_label() else 'enfeite'
        if fr < tz and fr < 90: parede.append((a.get_actor_label(), round(fr), round(tz)))
        if any(livre(o, q.get_forward_vector() * s, a) < 52 for s in (1, -1)): dentro.append(a.get_actor_label())
    confere17('tela para a parede', len(parede), 0); diz(parede[:6]); confere17('enfiada na parede', len(dentro), 0); diz(dentro[:6])
    for a, q in sorted(novas, key=lambda x: x[0].get_actor_label()):
        k = a.get_actor_label() + str(round(q.get_world_location().z - (chao(0, 0).z if False else 0)) % 7)
        if len(feitas) >= 6 or a.get_actor_label()[:6] in [x[:6] for x in feitas] and len(feitas) > 3: continue
        feitas[k] = 1; p = q.get_world_location() + q.get_right_vector() * -190; vai(p, 40); yield .4; olha(q.get_world_location() + unreal.Vector(0, 0, 40)); yield from foto('t17_tv_%d' % len(feitas))



def desvia17():
    """jogador parado na frente de um carro: buzina, espera, contorna sem encostar nele e sai xingando; colado no para-choque da re antes; se ele sair, o carro segue reto"""
    yield from comeca(False, None, False); CAR = '/Game/Cidade/BP_Carro'; vai(chao(710, 132)); yield 2; usados = set(); agora = lambda: unreal.SystemLibrary.get_game_time_in_seconds(W)
    for caso, longe in (('longe', 1500), ('colado', 420), ('sai da frente', 1500)):
        feito = False
        for c in sorted([c for c in todos(CAR) if g('Modo', c) == 0 and not g('Policia', c) and not c.get_editor_property('hidden') and c not in usados], key=dist)[:7]:
            if g('NoSinal', c) or g('Vel', c) < 200: continue
            usados.add(c); s = g('Spl', c); d = (g('Dist', c) + longe) % g('Comp', c); onde = s.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
            if longe < 600: c.set_editor_property('Vel', 0.0)
            vai(onde, 95); yield 0; olha(c.get_actor_location()); t0 = agora(); buz = []; b0 = g('BuzEm', c); ini = None; xinga = None; menor = 9e9; vmin = 0; dmax = 0; passou = None; fotos_ = 0; lado = None; eu = J.get_actor_location(); foi = 0
            while agora() - t0 < 26:
                yield 0; t = agora() - t0; q = unreal.MathLibrary.inverse_transform_location(c.get_actor_transform(), J.get_actor_location()); e = g('Ext', c)
                if g('BuzEm', c) != b0: b0 = g('BuzEm', c); buz.append(round(t, 1))
                if g('Cont', c) and ini is None: ini = round(t, 1); lado = round(g('ContX', c))
                if g('XingaEm', c) > 0 and xinga is None and ini is not None: xinga = round(t, 1)
                fora = max(abs(q.x) - e.x, abs(q.y) - e.y); menor = min(menor, fora); vmin = min(vmin, g('Vel', c)); dmax = max(dmax, abs(g('Desvio', c)))
                if g('Cont', c) and fotos_ < 4 and t > ini + fotos_ * 1.1: fotos_ += 1; olha(c.get_actor_location()); yield from foto('t17_desvia_%s_%d' % (caso.split()[0], fotos_))
                if caso == 'sai da frente' and buz and t > 1.5 + buz[0] and not foi: foi = 1; vai(J.get_actor_location() + c.get_actor_right_vector() * 700, 0)
                if q.x < -e.x - 100: passou = round(t, 1); break
            diz(caso, 'buzinas', buz, 'comecou a contornar', ini, 'lado cm', lado, 'xinga', xinga, 'passou', passou, 'folga minima cm', round(menor), 're', round(vmin), 'desvio maximo', round(dmax), 'empurrou cm', round((J.get_actor_location() - eu).length()) if not foi else '-')
            if passou is None or not buz: continue
            confere17(caso + ': buzina', len(buz) >= 1, True)
            if caso == 'sai da frente': confere17('sai da frente: segue sem contornar', ini is None, True)
            else:
                confere17(caso + ': contorna, xinga e nao encosta', ini is not None and xinga is not None and menor > 8, True); yield 4; confere17(caso + ': volta para a faixa', abs(g('Desvio', c)) < 30 or g('PertoV', c), True)
                if caso == 'colado': confere17('colado: deu re', vmin < -50, True)
            feito = True; break
        confere17('achou carro para o caso ' + caso, feito, True)



def agacha17():
    """agachado parado: pontas dos dois pes no chao; retrato de lado e de frente"""
    yield from comeca(False, None, False); plano_ = min(((x, y) for x in range(640, 760, 3) for y in range(110, 150, 3)), key=lambda p: (lambda z: max(z) - min(z))([chao(p[0] + i, p[1] + j).z for i in (-1, 0, 1) for j in (-1, 0, 1)])); diz('lugar plano', plano_); vai(chao(*plano_)); yield 1; yield from aperta('C'); yield 1.5; m = J.get_editor_property('mesh') if False else J.mesh; o = J.get_actor_location(); r = unreal.SystemLibrary.line_trace_single(W, o, o - unreal.Vector(0, 0, 300), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [J], unreal.DrawDebugTrace.NONE, True); z = r.to_tuple()[4].z if r else o.z
    alt = {}
    for b in ('Bip01-L-Toe0', 'Bip01-R-Toe0', 'Bip01-L-Foot', 'Bip01-R-Foot', 'Bip01-R-Calf', 'Bip01-Pelvis', 'Bip01-Head'): p = m.get_socket_location(b); q = unreal.SystemLibrary.line_trace_single(W, unreal.Vector(p.x, p.y, p.z + 60), unreal.Vector(p.x, p.y, p.z - 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [J], unreal.DrawDebugTrace.NONE, True); alt[b[6:]] = round(p.z - (q.to_tuple()[4].z if q else z), 1)
    diz('altura do chao', alt); confere17('pontas dos pes no chao', all(-4 < alt[k] < 6 for k in ('L-Toe0', 'R-Toe0')), True)
    for k, gr in enumerate((90, 180, 30)): PC.set_control_rotation(unreal.Rotator(0, -8, J.get_actor_rotation().yaw + gr)); yield .5; yield from foto('t17_agacha_%d' % k)
    yield from aperta('C')


def casas17():
    """casas de roubar: porta nos fundos em todas, passagem livre, janelas de vidro; em uma delas arromba e entra andando"""
    import json as js_; yield from comeca(True); COI_ = '/Game/Roubo/BP_Coisa'; q_ = [c for c in js_.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/roubo/casas.json', encoding='utf-8')) if c['casa'] < 0]; ds = [d for d in todos(COI_) if g('Tipo', d) == 2]
    def lc(c, x, y, z=0.0): a, b = math.cos(c['ang']), math.sin(c['ang']); return V(c['x'] + x * a - y * b, c['y'] + x * b + y * a, (c['z'] + z) * 100)
    PF = {c['nome']: min(ds, key=lambda d: (g('Centro', d) - lc(c, -.85, 4.95, 1.2)).length()) for c in q_}; longe = [n for n, d in PF.items() if (g('Centro', d) - lc(next(c for c in q_ if c['nome'] == n), -.85, 4.95, 1.2)).length() > 30]
    confere17('casas sem porta nos fundos', longe, []); confere17('casas', len(q_), 24); confere17('fundos trancados', all(g('Trancada', d) for d in PF.values()), True)
    ms = [a for a in G.get_all_actors_of_class(W, unreal.StaticMeshActor) if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name().startswith('SM_casa_roubo')]; confere17('casas com vidro', len(ms), 48)
    ruim = []
    for c in q_:
        d = PF[c['nome']]; r = unreal.SystemLibrary.capsule_trace_single(W, lc(c, -.85, 8.0, 1.25), lc(c, -.85, 2.6, 1.25), 34.0, 90.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J, d], unreal.DrawDebugTrace.NONE, True)
        if r: ruim.append((c['nome'], r.to_tuple()[9].get_actor_label() if r.to_tuple()[9] else '?'))
    confere17('passagem tapada', ruim, [])
    for k, nm in enumerate(('Casa em Bairro Europa', 'Casa em Zona Industrial')):
        c = next(x for x in q_ if x['nome'] == nm); d = PF[nm]; vai(lc(c, -.85, 6.6)); yield 2; olha(d, -6); yield .6; diz(nm, 'dica', g('Dica')); yield from foto('t17_casa_%d_fundos' % k); t0 = time.time()
        while time.time() - t0 < 45 and not g('Aberta', d):
            if g('Acao') == 0: olha(d, -6); yield from aperta('E')
            yield .5
        diz('abriu em', round(time.time() - t0, 1), 's'); confere17('porta dos fundos abre', g('Aberta', d), True); yield 1.5; yield from foto('t17_casa_%d_aberta' % k)
        t0 = time.time(); alvo = lc(c, -.85, 2.6)
        while time.time() - t0 < 8:
            q = alvo - J.get_actor_location(); q.z = 0
            if q.length() < 45: break
            olha(alvo, -6); J.add_movement_input(q.normal(), 1.0); yield 0
        confere17('entra andando', q.length() < 60, True); olha(lc(c, -4.5, 5, 1.5), 0); yield .6; yield from foto('t17_casa_%d_dentro' % k)
        vai(lc(c, -.3, -8.2)); yield 1; olha(lc(c, -.2, 0, 1), 2); yield .6; yield from foto('t17_casa_%d_janela' % k); vai(lc(c, -4.4, 8.2)); yield 1; olha(lc(c, -4.4, 0, 1), 2); yield .6; yield from foto('t17_casa_%d_quintal' % k); poe_var('Procurado', 0)


import random


# ------------------------------------------------------------ V33: cidade viva
def _cid():
    c = todos('/Game/Roubo/BP_Cidade'); m = todos('/Game/Roubo/BP_Mundo')[0]; assert c, 'sem BP_Cidade'; return c[0], m


def _espera(seg, f, passo=.25):
    t = time.time()
    while time.time() - t < seg and not f(): yield passo


def rotina33():
    """cliente entra na loja, compra e sai de sacola; gente sai de casa de manha e entra no trabalho; motorista encosta, compra e vai embora"""
    yield from comeca(False, None, False); C, M = _cid(); chama('PoeHora', 12.0, o=M); yield 3; confere17('cidade pronta', (g('Pronta', C), g('CidOk')), (True, True)); poe_var('Dinheiro', 100)
    lj, vi = list(g('LjP', C)), {}; diz('lojas', len(lj) // 3, 'vagas', len(g('VgL', C)), 'portas', len(g('CsP', C)), 'gente', len(g('Rua', C)), 'carros', len(g('Car', C)))
    vai(lj[0] + unreal.Vector(0, 0, 0)); olha(lj[2]); yield 2; rua = [p for p in g('Rua', C) if g('Estado', p) in (0, 12)]
    p = rua[0]; chama('Surge', lj[0] + unreal.Vector(150, 0, 0), o=p); chama('VaiLoja', lj[0], lj[1], lj[2], list(g('LjO', C))[0], o=p); yield 1; confere17('indo', g('Estado', p), 20)
    yield from _espera(20, lambda: g('Estado', p) == 21); confere17('chegou no balcao', g('Estado', p), 21); d = (p.get_actor_location() - lj[2]).length(); confere17('no lugar certo', d < 110, True); u = foto_de(lj[1] + unreal.Vector(0, 0, 190), lj[2] + unreal.Vector(0, 0, 100)); yield .5; yield from foto('r33_balcao')
    yield from _espera(16, lambda: g('Estado', p) == 20); u = foto_de(lj[0] + unreal.Vector(0, 0, 160) + (lj[0] - lj[1]) * .7, lj[1] + unreal.Vector(0, 0, 100)); yield 1.6; yield from foto('r33_saindo'); u(); yield from _espera(25, lambda: g('Estado', p) == 0); confere17('voltou para a calcada', g('Estado', p), 0)
    # casa e trabalho
    cp, cc, ct = list(g('CsP', C)), list(g('CsC', C)), list(g('CsT', C)); k = min((i for i in range(len(ct)) if ct[i] == 0), key=lambda i: (cp[i] - lj[0]).length()); w = min((i for i in range(len(ct)) if ct[i] == 1), key=lambda i: (cp[i] - cp[k]).length())
    fora = cc[k] - cp[k]; fora = fora * (1 / max(1, fora.length())); vai(cc[k] + fora * 900); yield 1.5; p = next(q for q in g('Rua', C) if g('Estado', q) in (0, 1, 12)); chama('SaiDe', cp[k], cc[k], o=p); yield .8; olha(p); yield .4; yield from foto('r33_casa'); yield from _espera(30, lambda: g('Estado', p) != 20); confere17('saiu de casa e foi andar', g('Estado', p), 0)
    fora = cc[w] - cp[w]; fora = fora * (1 / max(1, fora.length())); vai(cc[w] + fora * 700); yield 1.5; p = next(q for q in g('Rua', C) if g('Estado', q) in (0, 1, 12)); chama('Surge', cc[w] + fora * 250, o=p); chama('VaiPorta', cc[w], cp[w], o=p); yield 1.2; olha(p); yield from foto('r33_trabalho'); yield from _espera(25, lambda: g('Estado', p) != 20, .05); d = (p.get_actor_location() - cp[w]).length(); confere17('entrou no trabalho', g('Estado', p) == 12 or d > 3000, True); diz('  estado', g('Estado', p), 'a', round(d / 100), 'm da porta: entrou e reapareceu longe')
    # sozinhos: conta o que a cidade faz em 25 s de manha
    chama('PoeHora', 7.5, o=M); vis = {}; t = time.time()
    while time.time() - t < 25:
        for q in g('Rua', C):
            if g('Estado', q) in (20, 21): vis[q.get_name()] = g('CmF', q)
        yield .5
    diz('em 25 s, de manha: compras', sum(v == 1 for v in vis.values()), 'entrando', sum(v == 2 for v in vis.values()), 'saindo', sum(v == 4 for v in vis.values())); confere17('cidade se mexe', len(vis) >= 3, True)


def vaga33():
    """carro do transito encosta perto da loja, o motorista desce, compra, volta e vai embora; se levarem o carro, o dono reclama"""
    yield from comeca(False, None, False); C, M = _cid(); chama('PoeHora', 10.0, o=M); yield 3; VP, VR, VD = list(g('VgP', C)), list(g('VgR', C)), list(g('VgD', C)); certo = 0
    for v in range(min(3, len(VP))):
        vai(VP[v] + unreal.Vector(0, 0, 30) + VR[v].get_component_by_class(unreal.SplineComponent).get_right_vector_at_distance_along_spline(VD[v], unreal.SplineCoordinateSpace.WORLD) * 620); olha(VP[v]); yield 1.5
        c = next((k for k in g('Car', C) if g('Modo', k) == 0 and g('PaE', k) == 0), None)
        if not c: diz('sem carro livre'); continue
        [chama('VagaLivre', q, o=C) for q in range(len(VP))]; chama('PegaCurva', VR[v], o=c); comp = g('Comp', c); poe17b(c, 'Dist', (VD[v] - 3600) % comp); yield .2; chama('VaiParar', VD[v], o=c); E_, Q_, T_ = list(g('VgE', C)), list(g('VgQ', C)), list(g('VgT', C)); E_[v], Q_[v], T_[v] = 1, c, 9e9; poe17b(C, 'VgE', E_); poe17b(C, 'VgQ', Q_); poe17b(C, 'VgT', T_)
        yield from _espera(25, lambda: g('PaE', c) == 2); d = (c.get_actor_location() - VP[v]).length(); diz('vaga', v, 'parou', g('PaE', c), 'a', round(d), 'cm do ponto (1,9 m e o encostar)'); yield 1.5; m = list(g('VgM', C))[v]; confere17('motorista desceu', g('Estado', m), 20); olha(m); yield 1.5; yield from foto('v33_desce_%d' % v)
        yield from _espera(40, lambda: g('Estado', m) == 21); confere17('entrou e comprou', g('Estado', m), 21); yield from _espera(60, lambda: g('Modo', c) == 0); confere17('voltou e foi embora', (g('Modo', c), g('PaE', c)), (0, 0)); certo += g('Modo', c) == 0
        if v == 0: olha(c); yield 1; yield from foto('v33_vai')
        break
    # leva o carro enquanto o dono compra
    v = 1 if len(VP) > 1 else 0; vai(VP[v] + unreal.Vector(0, 0, 30) + VR[v].get_component_by_class(unreal.SplineComponent).get_right_vector_at_distance_along_spline(VD[v], unreal.SplineCoordinateSpace.WORLD) * 520); olha(VP[v]); yield 1.5
    c = next(k for k in g('Car', C) if g('Modo', k) == 0 and g('PaE', k) == 0); chama('PegaCurva', VR[v], o=c); poe17b(c, 'Dist', (VD[v] - 2600) % g('Comp', c)); yield .2; chama('VaiParar', VD[v], o=c); E_, Q_, T_ = list(g('VgE', C)), list(g('VgQ', C)), list(g('VgT', C)); E_[v], Q_[v], T_[v] = 1, c, 9e9; poe17b(C, 'VgE', E_); poe17b(C, 'VgQ', Q_); poe17b(C, 'VgT', T_)
    yield from _espera(25, lambda: g('PaE', c) == 2); yield 3; m = list(g('VgM', C))[v]; vai(c.get_actor_location() - c.get_actor_right_vector() * 190); olha(c, -15); yield 1; diz('dica', g('Dica')); yield from foto('v33_dica'); yield from aperta('E'); yield 4; confere17('levei o carro', g('Modo', c), 3); yield 1.5; confere17('dono sem carro', g('TemCar', m), False)


def cidade33():
    """loja troca de dono: preco menor, caixa em dobro e seguranca; bairro com policiamento reforcado; movimento por hora; salva e carrega"""
    yield from comeca(False, None, True); C, M = _cid(); chama('PoeHora', 12.0, o=M); yield 3; lj, loc, nm = list(g('LjP', C)), list(g('LjL', C)), list(g('LjN', C)); LO = L['locais']
    k = next(i for i, l in enumerate(loc) if LO[l]['tema'] in ('burger', 'lanche')); l = loc[k]; dn = list(g('Dono', C)); confere17('dono de sempre', dn[l], 0)
    for tipo in (1, 2, 3):
        dn[l] = tipo; poe17b(C, 'Dono', dn); chama('PoeDono', k, o=C); yield .2; reg = [c for c in g('Coisas') if g('Tipo', c) == 19 and g('Local', c) == l]
        if tipo == 2 and reg: confere17('caixa em dobro', g('Dobro', reg[0]), True)
        if tipo == 3: confere17('seguranca particular', chama('Segura', lj[3 * k + 1], o=C), True)
        confere17('dono %d' % tipo, chama('DonoDe', l, o=C), tipo)
    vai(lj[3 * k] + (lj[3 * k] - lj[3 * k + 1]) * 1.2); olha(lj[3 * k + 1], 8); yield 7; yield from foto('c33_faixa')
    # preco 20% menor no balcao
    b = min((c for c in g('Coisas') if g('Tipo', c) == 5 and (g('Centro', c) - lj[3 * k + 2]).length() < 900), key=lambda c: (g('Centro', c) - lj[3 * k + 2]).length(), default=None)
    if b:
        P = {}
        for tipo in (0, 1): dn[l] = tipo; poe17b(C, 'Dono', dn); poe_var('AlvoCoisa', b); poe_var('TemAlvo', 2); poe_var('Net', False); poe_var('DnAte', 0.0); P[tipo] = chama('Preco', 30)
        diz('preco do item 30', P); confere17('20% menor', P[1], P[0] * 8 // 10)
    else: diz('sem balcao com Local', l)
    # reforco
    vai(lj[0]); yield 2.5; b = g('BaiK'); ca = list(g('Calor', C)); diz('bairro', b, S33()['bairros'][b], 'movimento', round(g('Movim'), 2)); confere17('sem reforco', g('Reforco'), False); chama('Crime', lj[1], o=C); chama('Crime', lj[1], o=C); yield 2.5; confere17('reforcado', (g('Reforco'), round(list(g('Calor', C))[b], 1)), (True, 2.0)); yield from foto('c33_reforco')
    v0 = {};
    for h in (7.5, 12.5, 15.0, 22.0): chama('PoeHora', h, o=M); yield 2.6; v0[h] = round(g('Movim'), 2)
    diz('movimento por hora', v0)
    # dia novo troca donos; salva e carrega
    rb = list(g('Rb', C)); rb[l] = 5; poe17b(C, 'Rb', rb); a = list(g('Dono', C))
    for _ in range(8): chama('DiaNovo', o=C)
    b_ = list(g('Dono', C)); diz('trocaram de dono', sum(x != y for x, y in zip(a, b_)), g('Aviso')); confere17('trocou', a != b_, True); chama('SalvaJogo', False); yield .5; poe17b(C, 'Dono', [0] * len(b_)); chama('CarregaJogo'); yield 1.5; confere17('salvo e lido', list(g('Dono', C)), b_)
    yield from aperta('M'); yield 1; yield from foto('c33_mapa'); yield from aperta('M')


def S33(): return json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/roubo/vida33.json', encoding='utf-8'))


def noite33():
    """show na praca, carga no porto com vigias, informante"""
    yield from comeca(False, None, True); C, M = _cid(); confere17('de dia nada de noite', list(g('AtOn', C))[:3], [False] * 3); d = g('DiaS', M); poe17b(M, 'DiaS', d + d % 2); yield 2.5; q = g('ShC', C); vai(q + unreal.Vector(900, 0, 100)); chama('PoeHora', 20.5, o=M); yield 5
    confere17('show ligado', (list(g('AtOn', C))[0], g('ShowOn')), (True, True)); ps = [p for p in g('Rua', C) if g('Estado', p) == 22]; diz('publico', len(ps), 'chuva', round(g('Chuva'), 2)); confere17('publico', len(ps) >= 8, True); pl = list(g('ShP', C))[0]; e = q - pl; e.z = 0; e = e * (1 / e.length()); u = foto_de(pl + e * 1050 + unreal.Vector(0, 0, 230), pl + unreal.Vector(0, 0, 90)); yield 1; yield from foto('n33_show'); u = foto_de(pl + e * 620 + unreal.Vector(250, 250, 170), pl + unreal.Vector(0, 0, 120)); yield .6; yield from foto('n33_palco'); u()
    if ps: confere17('da para furtar', chama('DaParaFurtar', o=ps[0]), True)
    chama('PoeHora', 23.8, o=M); yield 5; confere17('show acabou', list(g('AtOn', C))[0], False); confere17('publico foi embora', sum(g('Estado', p) == 22 for p in g('Rua', C)), 0)
    # carga: noite impar
    poe17b(M, 'DiaS', g('DiaS', M) + 1); a = list(g('AtP', C))[1]; vai(a + unreal.Vector(0, 0, 60)); chama('PoeHora', 21.6, o=M); yield 5; cs, vs = list(g('CgC', C)), list(g('CgG', C)); confere17('carga ligada', (list(g('AtOn', C))[1], [g('Ativo', c) for c in cs]), (True, [True] * 4)); confere17('vigias', [g('Estado', v) in (0, 1, 10, 11) for v in vs], [True] * len(vs)); diz('vigias', [g('Estado', v) for v in vs], 'valores', [g('Valor', c) for c in cs])
    u = foto_de(a + unreal.Vector(900, 700, 700), a); yield .8; yield from foto('n33_carga'); u(); poe_var('Modo', True); c = cs[0]; [v.set_actor_tick_enabled(False) for v in vs]; n0 = len(g('ItNome')); vai(c.get_actor_location() + unreal.Vector(110, 0, 0)); olha(c, -35); yield 1; diz('dica', g('Dica')); yield from foto('n33_caixa'); yield from aperta('E'); yield 2.5; confere17('peguei a carga', (g('Ativo', c), 'Carga importada' in list(g('ItNome'))), (False, True))
    yield from aperta('M'); yield 1; yield from foto('n33_mapa'); yield from aperta('M')
    # informante
    limpa17b(); chama('PoeHora', 12.0, o=M); yield 2.5; poe17b(C, 'InDia', -1); chama('LigaInfo', o=C); ic, ig = list(g('InC', C)), list(g('InG', C)); k = next(i for i, c in enumerate(ic) if g('Ativo', c)); confere17('um informante por dia', sum(g('Ativo', c) for c in ic), 1); p = ic[k].get_actor_location(); vai(p + ic[k].get_actor_forward_vector() * 190); olha(p, -5); yield 3; confere17('ele esta la', [g('Estado', q) for q in ig if (q.get_actor_location() - p).length() < 100 and g('Estado', q) != 12] != [], True); poe_var('Rep', 5000) if False else None
    diz('nivel', g('Nivel'), 'dica', g('Dica')); yield from foto('n33_informante'); poe_var('Nivel', 5); d = g('Dinheiro'); chama('Informa', o=C); yield .5; confere17('paguei e marcou', (d - g('Dinheiro'), g('TemMarca'), g('InDia', C) == g('DiaC', C)), (400, True, True)); diz(g('Aviso')); chama('Informa', o=C); diz(g('Aviso')); yield from foto('n33_dica')


def racha33():
    """abre a noite, larga com dois rivais, conta a volta, da o premio e devolve os carros ao transito"""
    yield from comeca(False, None, True); C, M = _cid(); chama('PoeHora', 20.6, o=M); yield 4; confere17('racha aberto', (list(g('AtOn', C))[2], g('RcE', C)), (True, 1)); a = list(g('AtP', C))[2]; vai(a + unreal.Vector(400, 400, 80)); yield 1.5
    c = next(k for k in g('Car', C) if g('Modo', k) in (0, 7) and g('PaE', k) == 0); s = list(g('RcR', C))[g('RcK', C)].get_component_by_class(unreal.SplineComponent); WS = unreal.SplineCoordinateSpace.WORLD; ini = list(g('RcI', C))[g('RcK', C)]; tr = lambda d: s.get_transform_at_distance_along_spline(d % s.get_spline_length(), WS); chama('Estaciona', tr(ini), o=c); yield .5
    poe_var('AlvoCarro', c); chama('CenaEntrar', c, False); yield 5; diz('dirigindo', g('Dirigindo')); d0 = g('Dinheiro'); yield from _espera(6, lambda: g('RcE', C) > 1); confere17('largou', g('RcE', C) in (2, 3), True); confere17('pagou', d0 - g('Dinheiro') >= 500 or g('Banco') > 0, True); rv = list(g('Rv', C)); confere17('dois rivais', len(rv), 2); yield 1; yield from foto('k33_largada'); yield from _espera(5, lambda: g('RcE', C) == 3); yield 6; pg = [round(v) for v in g('RvPg', C)]; diz('rivais andaram', pg, 'vel', [round(g('Vel', r)) for r in rv]); confere17('rivais correndo', min(pg) > 4000, True); yield from foto('k33_correndo')
    # anda pela rota sem dirigir de verdade: leva o carro de ponto em ponto
    comp = s.get_spline_length(); d = ini; t = time.time()
    while g('RcE', C) == 3 and time.time() - t < 60:
        d += 2500; f = tr(d); c.set_actor_location_and_rotation(f.translation + unreal.Vector(0, 0, 10), f.rotation.rotator(), False, True); yield .3
        if abs(d - ini - comp / 2) < 1300: yield from foto('k33_meio'); diz(g('Tx1', C), '|', g('Tx2', C))
    confere17('terminou', g('RcE', C), 0); diz('final', g('BigT'), g('BigS'), 'dinheiro', d0, '->', g('Dinheiro')); yield from foto('k33_fim'); confere17('rivais de volta', [g('Racer', r) for r in rv], [False, False])


def turista33():
    """turistas so na orla e no centro, com nivel 3 ou mais, e com mais coisa no bolso; dica muda"""
    yield from comeca(False, None, False); C, M = _cid(); chama('PoeHora', 12.0, o=M); yield 3; p = g('Rua', C)[0]; r = {}
    for nv, bt in ((1, 3), (5, 0), (5, 3)):
        poe_var('Nivel', nv); poe_var('BaiT', bt); k = 0
        for _ in range(80):
            chama('Renova', o=p); k += g('Turista', p)
            if g('Turista', p): cam = 'Câmera fotográfica' in list(g('ItNomes', p))
        r[nv, bt] = k
    diz('turistas em 80', r, 'com camera', cam); confere17('so onde deve', (r[1, 3], r[5, 0], r[5, 3] > 4, cam), (0, 0, True, True)); poe17b(p, 'Turista', True); limpa17b(); poe_var('Modo', True); chama('Surge', J.get_actor_location() + J.get_actor_forward_vector() * 160 - unreal.Vector(0, 0, 95), o=p); poe17b(p, 'Turista', True); olha(p); yield .6; diz('dica', g('Dica'))


def porta33():
    """cinco portas de trabalho e de casa: a pessoa chega, some na porta e so depois reaparece longe"""
    yield from comeca(False, None, False); C, M = _cid(); chama('PoeHora', 8.0, o=M); yield 3; cp, cc, ct = list(g('CsP', C)), list(g('CsC', C)), list(g('CsT', C)); ids = [i for i in range(len(ct)) if ct[i] == 1][::12][:3] + [i for i in range(len(ct)) if ct[i] == 0][::250][:2]
    for w in ids:
        fora = cc[w] - cp[w]; fora = fora * (1 / max(1, fora.length())); vai(cc[w] + fora * 700); olha(cp[w]); yield 1.2; p = next(q for q in g('Rua', C) if g('Estado', q) in (0, 1, 12)); chama('Surge', cc[w] + fora * 200, o=p); chama('VaiPorta', cc[w], cp[w], o=p); m = 9e9; t = time.time()
        while g('Estado', p) == 20 and time.time() - t < 15: m = min(m, (p.get_actor_location() - cp[w]).length()); yield .03
        confere17('porta %d (%s)' % (w, 'trabalho' if ct[w] else 'casa'), m < 130 and time.time() - t < 15, True); diz('  chegou a', round(m), 'cm em', round(time.time() - t, 1), 's')


def pesca33():
    """linha na agua, fisgou, puxou; cedo demais; demorou"""
    yield from comeca(False, None, False); C, M = _cid(); chama('PoeHora', 10.0, o=M); ps = [c for c in todos(COI) if g('Tipo', c) == 47]; diz('lugares de pesca', len(ps)); confere17('ha lugares', len(ps) >= 8, True); limpa17b(); c = ps[0]; bom = 0
    for i, k in enumerate(ps):
        vai(k.get_actor_location() - k.get_actor_forward_vector() * 90); olha(g('Centro', k), -20); yield .9; bom += g('TemAlvo') == 2 and g('AlvoCoisa') == k and not g('Nadando')
        if i in (0, 5): yield from foto('p33_pier_%d' % i)
    confere17('todos ao alcance do E', bom, len(ps)); vai(c.get_actor_location() - c.get_actor_forward_vector() * 90); olha(g('Centro', c), -20); yield 1; diz('dica', g('Dica')); yield from aperta('E'); yield .3; confere17('pescando', g('PsE'), 1); yield from foto('p33_linha'); yield from aperta('E'); yield .2; confere17('cedo demais', g('PsE'), 0); diz(g('Aviso'))
    yield 1; yield from aperta('E'); yield .3; yield from _espera(12, lambda: g('PsE') == 2, .03); confere17('fisgou', g('PsE'), 2); n = len(g('ItNome')); m = g('Dinheiro'); yield from foto('p33_fisgou'); yield from aperta('E'); yield .3; diz(g('Aviso'), list(g('ItNome')), list(g('ItValor'))); confere17('pescou', len(g('ItNome')) > n or g('Dinheiro') > m, True); yield 1; yield from aperta('E'); yield .3; yield from _espera(12, lambda: g('PsE') == 0, .1); diz(g('Aviso')); confere17('escapou e soltou', (g('PsE'), PC.is_move_input_ignored()), (0, False))
def limbo17():
    """camada por baixo da cidade: cobre toda a terra, nao cobre agua, segura o jogador e o devolve para o lugar seguro; no mar ele nada normalmente"""
    yield from comeca(False); rnd = random.Random(7); T1 = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    def tr(a, b):
        r = unreal.SystemLibrary.line_trace_single(W, a, b, T1, True, [J], unreal.DrawDebugTrace.NONE, True); return r.to_tuple() if r else None
    tag = lambda h: bool(h and h[9] and h[9].actor_has_tag('Limbo')); terra = agua = 0; furos = []; naagua = []; alta = []
    for _ in range(9000):
        x, y = rnd.uniform(20, L['tam'][0] - 20), rnd.uniform(20, L['tam'][1] - 20); h = tr(V(x, y, 9000), V(x, y, -4000)); b = tr(V(x, y, -2500), V(x, y, 6000))
        if not h: continue
        n = h[9].get_actor_label() if h[9] else ''
        if tag(h): alta.append((round(x), round(y)))
        elif n.startswith('Terreno_') and h[4].z > 100:
            terra += 1
            if not tag(b):      # algo por baixo tapou o raio (agua, laje): procura de novo logo acima dele, ate o chao
                z_ = b[4].z + 5 if b else 9999; n_ = b[9].get_actor_label() if b and b[9] else '?'
                while z_ < h[4].z and not tag(b):
                    b = tr(V(x, y, z_), V(x, y, h[4].z + 50)); z_ = b[4].z + 5 if b else 9999
                if not tag(b): furos.append((round(x), round(y), round(h[4].z), n_))
        elif h[4].z < -60:
            agua += 1
            if tag(b): naagua.append((round(x), round(y), round(h[4].z)))
    diz('terra', terra, 'sem camada', len(furos), furos[:12], 'agua', agua, 'com camada', len(naagua), naagua[:8]); confere17('camada por cima do chao', alta, []); confere17('terra coberta (99%)', len(furos) <= terra * .01, True); confere17('agua livre', naagua, [])
    for nome, x, y, fundo in (('logo embaixo do chao', 594, 335, 120), ('na agua debaixo da cidade', 594, 335, 0), ('na agua debaixo do centro', 880, 440, 0)):
        a = chao(710, 132); vai(a); yield 1.6; p0 = J.get_actor_location(); c = chao(x, y); J.set_actor_location(V(x, y, c.z - fundo if fundo else -10), False, True); yield .1; z1 = J.get_actor_location().z; yield 2.2
        p = J.get_actor_location(); diz(nome, 'estava em z', round(z1), 'voltou para', round((p - p0).length()), 'cm de onde estava, nadando', g('Nadando')); confere17(nome + ': voltou', (p - p0).length() < 400 and not g('Nadando'), True)
    lig = [q for q in G.get_all_actors_with_tag(W, 'Limbo')]; diz('blocos', len(lig), 'escondidos', all(q.get_editor_property('hidden') for q in lig))
    for x, y in ((594, 335), (880, 440), (1536, 540)):      # nadando ha algum tempo na altura da agua, sem o resgate do primeiro instante
        a = chao(710, 132); vai(a); yield 1.6; p0 = J.get_actor_location(); J.set_actor_location(V(x, y, -14), False, True); yield 2.2; h = tr(V(x, y, -14), V(x, y, 3000)); diz('acima da agua', h[9].get_actor_label() if h else None); confere17('nadando em %d,%d: voltou' % (x, y), (J.get_actor_location() - p0).length() < 400, True)
    vai(chao(710, 132)); yield 1; m = next(V(x, y, -10) for x in range(10, 200, 10) for y in (300, 500, 700) if (lambda h: h and h[4].z < -200)(tr(V(x, y, 9000), V(x, y, -4000)))); J.set_actor_location(m, False, True); yield 2.5; confere17('no mar continua nadando', g('Nadando') and (J.get_actor_location() - m).length() < 500, True)


def mochila17():
    """so duas mochilas a venda (media e grande), na loja e na internet; a pequena ele ja tem"""
    yield from comeca(False, None, False); poe_var('Mochila', 15); poe_var('Dinheiro', 9000); poe_var('Loja', 8); chama('MudaTela', 5); yield .5; chama('PoeAba8', 3); yield .6; n = list(g('LjNome')); diz('loja', n, list(g('LjVal'))); yield from foto('t17_mochilas'); confere17('loja vende', n, ['Mochila média (25 espaços)', 'Mochila grande (45 espaços)']); chama('MudaTela', 1); yield .4
    chama('PoeAba', 0); r = []
    for k in range(6): chama('PoeAba', k); r += [i for i in g('ExtraIs') if i in (21, 22)]
    diz('internet', sorted(set(r))); poe_var('Net', False)
    v = [(a.get_actor_label(), a.static_mesh_component.static_mesh.get_name()) for a in G.get_all_actors_of_class(W, unreal.StaticMeshActor) if a.static_mesh_component.static_mesh and 'mochila' in a.static_mesh_component.static_mesh.get_name().lower()]; c = [(str(g('Nome', a)), g('Tipo', a)) for a in todos('/Game/Roubo/BP_Coisa') if 'ochila' in str(g('Nome', a))]; diz('enfeites', len(v), v[:6], 'de roubar', len(c), sorted(set(c)))


# ---------------------------------------------------------------- V22 (juntar a testes/jogar.py depois dos testes da V20a e da V20b; usa confere17, limpa17b, rua17b, poe17b). Funcoes: casas22, moveis22, garagem22, salvo22, negocios22, golpe22
def _pv34(x, y):      # clica num ponto do painel do provador
    H = PC.get_hud(); e = g('E', H); u = e * .93; yield from clique('Tiro', g('X', H) - u * 650 + u * x, g('Y', H) / 2 - u * 420 + u * y); yield .35


def roupa34():
    """provador clicando nos botoes de verdade: camisa, mochila, comprar, escolher, sair"""
    yield from comeca(False, None, False); poe_var('Dinheiro', 5000); poe_var('Mochila', 15); c = [c for c in todos(COI) if g('Tipo', c) == 5 and g('Loja', c) == 30][0]
    def abre(): vai(c.get_actor_location() + c.get_actor_right_vector() * 40, 100); yield 1; yield from aperta('E', .1); yield 1
    yield from abre(); k0 = g('RoupaK') // 24; confere17('abriu', g('Tela'), 5); yield from _pv34(115, 784); confere17('botao Escolher', g('Aba8'), 0); yield from _pv34(300, 184 + 74 * ((k0 + 2) % 6) + 30); confere17('camisa no corpo', g('RoupaP') // 24, (k0 + 2) % 6); yield from foto('v34_camisa')
    yield from _pv34(30 + 109 * 4 + 50, 130); confere17('aba Mochilas', (g('Aba8'), list(g('LjFoto'))), (3, [21, 22])); yield from _pv34(300, 184 + 30); confere17('mochila media na conta', g('MocP'), 21); yield from foto('v34_mochilas'); tot = g('ProvaT'); pr = list(g('PPreco')); confere17('total', tot, pr[21] + pr[56 + (k0 + 2) % 6])
    yield from _pv34(300, 184 + 30); confere17('clicar de novo tira', g('MocP'), 0); yield from _pv34(300, 184 + 30); yield from _pv34(295, 784); yield .6; confere17('botao Comprar', (g('Tela'), g('Dinheiro'), g('Mochila'), g('RoupaK') // 24), (1, 5000 - tot, 25, (k0 + 2) % 6)); yield from foto('v34_comprou')
    yield from abre(); yield from _pv34(480, 784); confere17('botao Sair', g('Tela'), 1); onde = sorted({v // 100 for v in g('LjP') if v % 100 in (21, 22)}); confere17('mochila so na loja de roupas e na internet', onde, [8, 21])


def ferr34():
    """segurar E escolhe a ferramenta; toque usa a da dica"""
    yield from comeca(True); quieto17(); Q = list(g('Qtd')); [Q.__setitem__(i, 0) for i in (24, 1, 2, 36)]; Q[0] = 1; Q[2] = 1; poe_var('Qtd', Q); c = next(c for c in coisas8(2) if g('Trancada', c) and g('Reforco', c) == 0 and g('Casa', c) < 0 and g('SoRoubo', c)); ate(c, 90); yield 1
    diz('dica', g('Dica')); confere17('alvo trancado', (g('TemAlvo'), g('FrOk')), (2, True)); yield from foto('v34_dica'); baixa('E'); yield .6; confere17('lista aberta', (g('FsOn'), g('FsAb'), g('Acao')), (True, True, 0)); yield from foto('v34_lista')
    yield from aperta('Cinco', .1); confere17('linha 5', g('FsSel'), 4); yield from aperta('Um', .1); solta('E'); yield .3; confere17('sem a ferramenta nao comeca', (g('Acao'), g('Aviso')), (0, 'Você não tem essa ferramenta'))
    baixa('E'); yield .5; yield from aperta('Cinco', .1); solta('E'); yield .5; confere17('comecou com o alicate', (g('Acao'), g('Ferr')), (2, 2)); yield from foto('v34_alicate'); yield from aperta('E', .1); yield .6; confere17('parou', g('Acao'), 0); yield .5; diz('dica', g('Dica')); confere17('dica lembra a escolhida', 'Alicate' in g('Dica'), True)
    yield from aperta('E', .1); yield .4; confere17('toque usa a mesma', (g('Acao'), g('Ferr')), (2, 2)); yield from aperta('E', .1); yield .6; baixa('E'); yield .5; yield from aperta('Tres', .1); solta('E'); yield .4; confere17('gazua', (g('Acao'), g('Ferr')), (2, 0))


def oficina34():
    """oficina clandestina: carro no circulo, desce, fala com o mecanico, recebe; dirigindo nao vende"""
    yield from comeca(False, None, False); ds = sorted(G.get_all_actors_with_tag(W, 'Desmanche'), key=dist); ms = coisas8(49); confere17('oficinas e mecanicos', (len(ds), len(ms)), (4, 4))
    for n_, d in enumerate(ds):
        p = d.get_actor_location(); m = min(ms, key=lambda q: (q.get_actor_location() - p).length()); vai(p + unreal.Vector(0, 0, 20), 100); yield 2; ate(m, 110, 60); yield 1; confere17('mecanico', g('Dica'), 'E   Falar com o mecânico'); yield from aperta('E'); yield .3; confere17('sem carro', 'círculo' in g('Aviso'), True)
        cs = [x for x in sorted(todos(CAR), key=dist) if g('Modo', x) == 0 and not g('Policia', x)]; c = cs[0]; chama('EntraCarro', c); yield .4; r = m.get_actor_right_vector(); gy = math.degrees(math.atan2(r.y, r.x)); c.set_actor_location_and_rotation(p - r * 900 + unreal.Vector(0, 0, 20), unreal.Rotator(0, 0, gy), False, True); yield 1; t0 = time.time(); baixa('W')
        while time.time() - t0 < 6 and (c.get_actor_location() - p).dot(r) < -260: yield 0
        solta('W'); baixa('Freio'); yield 1.2; solta('Freio'); ch = (c.get_actor_location() - p); diz('entrou dirigindo, a %.1f m do meio' % (ch.length() / 100), 'hint', g('NoDesmanche')); yield from foto('v34_of%d_carro' % n_)
        if ch.length() > 400: diz('FALHOU chegar dirigindo'); c.set_actor_location(p, False, True); yield .5
        d0 = g('Dinheiro'); yield from aperta('E'); yield 3.5; confere17('E so desce do carro', (g('Dirigindo'), g('Dinheiro')), (False, d0)); ate(m, 110, 60); yield .8; diz(g('Dica')); val = chama('Vale', o=c); yield from foto('v34_of%d_mec' % n_); yield from aperta('E'); yield .5; confere17('pagou', g('Dinheiro') - d0, val); confere17('carro sumiu', g('Modo', c), 6)
        f = m.get_actor_right_vector(); v_ = foto_de(p - f * 1500 + unreal.Vector(0, 0, 420), p + unreal.Vector(0, 0, 200)); yield .5; yield from foto('v34_of%d_fora' % n_); v_()


def agarma34():
    """agachado andando com pistola e com fuzil; grama do condominio em dois instantes"""
    yield from comeca(False, None); quieto17(); poe_var('Folego', 100.0); poe_var('Mochila', 45); chama('PoeMoch'); chama('BotaMascara', True); yield 1.5; vai(chao(650, 136), 90); yield 1
    for a, n in ((1, 'pistola'), (4, 'fuzil')):
        yield from pega_arma(a); yield .6
        if not g('Agachado'): yield from aperta('C')
        yield .8; segue(0); yield 1.1; c = J.get_actor_location(); r = J.get_actor_right_vector(); fr = J.get_actor_forward_vector(); v_ = foto_de(c + r * 270 + fr * 150, c + fr * 60 + V0(0, 0, -20)); yield .25; diz(n, 'vel', round(J.get_velocity().length()), 'anim', g('AnimNado'), 'arma', g('Arma')); yield from foto('v34_ag_' + n); yield .3; yield from foto('v34_ag_%s2' % n); segue(); v_(); yield .6
    p = V(577.2 + 30, 453.6 + 9, 501 + 150); vai(p - V0(0, 0, 40), 90); v_ = foto_de(p + V0(-300, -100, 60), p + V0(100, 250, -120)); yield 1.5; yield from foto('v34_grama1'); yield 1.3; yield from foto('v34_grama2'); v_()

OX35, OY35 = 1008, 567


def condos35():
    import importlib, sys; sys.path.insert(0, 'E:/jogo da Unreal engine de roubar/Ferramentas/roubo'); import condo35 as K; importlib.reload(K); return K, [dict(nome='Vila Serena', x=577.2, y=453.6, ang=0.0)] + K.SITIOS


def chao35(K, c, a, b): x, y = K.xy(c, a, b); return chao(x, y)


def muro35():
    """muro do condominio: agarra, S solta, ESPACO sobe e passa para o outro lado; no meio do nada o pulo continua normal; sai de dentro tambem"""
    yield from comeca(False, None, False); quieto17(); K, cs = condos35()
    for n_, c in enumerate(cs):
        livre = [(l, a) for a in (34, 45, 58, 22) for l in (1, -1) if max(chao35(K, c, a + e, l * b).z for b in (24, 25, 26) for e in (-1, 1)) < chao35(K, c, a, 0).z + 40]; diz(c['nome'], 'lugares livres fora do muro', len(livre))
        for lado, a in (((-1, 34), (1, 34)) if n_ == 0 else livre[:1]):
            poe_var('Folego', 100.0); dentro = chao35(K, c, a, lado * 18); p = chao35(K, c, a, lado * 25.5); vai(p); olha(chao35(K, c, a, lado * 10) + V0(0, 0, 100)); yield .8; segue(0); yield 1.3; segue(); yield .5; diz('encostou a', [round(q, 2) for q in K.local(c, J.get_actor_location().x / 100 + OX35, J.get_actor_location().y / 100 + OY35)]); L_ = lambda: K.local(c, *[(q + d) for q, d in zip((J.get_actor_location().x / 100, J.get_actor_location().y / 100), (OX35, OY35))])
            yield from aperta('Freio'); yield .9; confere17('%s agarrou' % c['nome'], (g('NoMuro'), g('PuloF')), (True, 4)); z1 = J.get_actor_location().z; diz('pendurado a', round(z1 - p.z), 'topo', round(g('MuTopo') - p.z))
            if g('NoMuro') and n_ < 2: q = J.get_actor_location(); r = J.get_actor_right_vector(); v_ = foto_de(q + r * 260 - J.get_actor_forward_vector() * 190 + V0(0, 0, 40), q + V0(0, 0, 20)); yield .3; yield from foto('v35_muro%d%d' % (n_, lado)); v_()
            yield from aperta('Tras'); yield 1.1; confere17('S solta', (g('NoMuro'), abs(L_()[1]) > 23), (False, True))
            yield from aperta('Freio'); yield .9; yield from aperta('Freio')
            if n_ == 0 and lado == 1:
                q = J.get_actor_location(); r = J.get_actor_right_vector(); v_ = foto_de(q + r * 420 + V0(0, 0, 160), q + V0(0, 0, 110)); yield .25; yield from foto('v35_sobe1'); yield .25; yield from foto('v35_sobe2'); v_()
            yield 4.6; confere17('%s passou para dentro' % c['nome'], (g('NoMuro'), abs(L_()[1]) < 22.9, g('PuloF')), (False, True, 0)); z2 = J.get_actor_location().z; confere17('no chao', abs(z2 - chao35(K, c, a, lado * 22).z - 90) < 40, True)
            a0 = J.get_actor_location(); segue(0); yield 1.2; segue(); confere17('anda depois', (J.get_actor_location() - a0).length() > 120, True)
    c = cs[0]; vai(chao35(K, c, 34, 21)); olha(chao35(K, c, 34, 40) + V0(0, 0, 100)); yield .6; segue(0); yield 1; segue(); yield .5; yield from aperta('Freio'); yield .9; yield from aperta('Freio'); yield 4.6; diz('de dentro para fora', J.get_actor_location().y / 100 + OY35 - c['y']); confere17('saiu pulando', J.get_actor_location().y / 100 + OY35 - c['y'] > 23, True)
    vai(chao35(K, c, 34, 0)); olha(chao35(K, c, 60, 0) + V0(0, 0, 100)); yield 1; z0 = J.get_actor_location().z; yield from aperta('Freio'); yield .2; confere17('pulo normal', (g('NoMuro'), J.get_actor_location().z - z0 > 20), (False, True))


def portao35():
    """portao dos 4 condominios: fechado segura o carro e a pessoa; por fora nao abre; carro de morador abre por dentro com E, sai dirigindo e o portao fecha; outro carro nao abre"""
    yield from comeca(False, None, False); quieto17(); K, cs = condos35(); ps = [q for q in coisas8(48) if g('Classe', q) != 9]; confere17('portoes', len(ps), 4); mor = [a for a in G.get_all_actors_with_tag(W, 'Morador')]; H2 = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in mor]; confere17('carros de morador', sum(h.get_instance_count() for _, h in H2), 48)
    for n_, c in enumerate(cs):
        m = V(*K.xy(c, .64, 0), 0); po = min(ps, key=lambda q: V0(q.get_actor_location().x - m.x, q.get_actor_location().y - m.y, 0).length()); f = unreal.Vector(math.cos(c['ang']), math.sin(c['ang']), 0); gy = math.degrees(c['ang']) + 180
        vai(chao35(K, c, -4, 0)); olha(chao35(K, c, 20, 0) + V0(0, 0, 100)); yield 1.2; yield from foto('v35_entra%d' % n_); segue(0); yield 2.5; segue(); fora = K.local(c, J.get_actor_location().x / 100 + OX35, J.get_actor_location().y / 100 + OY35)[0]; confere17('%s fechado segura a pessoa' % c['nome'], fora < .6, True)
        vai(chao35(K, c, 30, 0)); yield 1.5; bt = None
        for a, h in H2:
            for i in range(h.get_instance_count()):
                q = h.get_instance_transform(i, True); q = q[-1] if isinstance(q, tuple) else q; d = (q.translation - J.get_actor_location()).length()
                if bt is None or d < bt[0]: bt = (d, a, i, q.translation)
        v_ = foto_de(bt[3] + f * -700 + V0(0, 0, 260), bt[3]); yield .4; yield from foto('v35_morador%d' % n_); v_(); mt_ = bt[1].get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent); cor0 = [m.get_name() for m in mt_.get_materials()]; ok = chama('TiraParado', bt[1], bt[2]); k = g('Molde'); pn = g('Pintura', k); diz('tinta', pn and pn.get_name(), 'slots', list(g('Slots', k)), cor0, str(g('Modelo', k))); confere17('mesma cor', bool(pn) and pn.get_name() in cor0, True); yield .5; confere17('carro tirado, com controle', (bool(k), g('Morador', k)), (True, True))
        outro = [x for x in sorted(todos(CAR), key=dist) if x != k and g('Modo', x) == 0 and not g('Policia', x) and not g('Morador', x)][0]
        for carro, quer in ((outro, False), (k, True)):
            vai(chao35(K, c, 14, 0)); yield .3; chama('EntraCarro', carro); yield .4; carro.set_editor_property('Ligado', True); carro.set_actor_location_and_rotation(chao35(K, c, 6.5, 0) + V0(0, 0, 25), unreal.Rotator(0, 0, gy), False, True); yield 1.5; confere17('PoK', g('PoK'), 1 if quer else 2)
            if n_ == 0: yield from foto('v35_dica%d' % quer)
            yield from aperta('E'); yield .5; confere17('continua no carro' if quer else 'desceu', g('Dirigindo'), quer); yield 2.3; confere17('abriu', (g('Aberta', po), abs(g('Giro', po)) > 800), (quer, quer))
            if quer: yield from foto('v35_aberto%d' % n_)
            else: chama('SaiCarro') if g('Dirigindo') else 0; yield .5; carro.set_actor_location(chao35(K, c, 55, 0) + V0(0, 0, 25), False, True)
        t0 = time.time(); baixa('W')
        while time.time() - t0 < 7 and K.local(c, k.get_actor_location().x / 100 + OX35, k.get_actor_location().y / 100 + OY35)[0] > -4.5: yield 0
        solta('W'); baixa('Freio'); yield .9; solta('Freio'); fa = K.local(c, k.get_actor_location().x / 100 + OX35, k.get_actor_location().y / 100 + OY35)[0]; confere17('saiu dirigindo', fa < -3, True); vai(chao35(K, c, 22, 0) + V0(0, 0, 50)) if not g('Dirigindo') else k.set_actor_location(chao35(K, c, -4, 0) + f * -1500 + V0(0, 0, 60), False, True); yield 12.5; confere17('fechou', (g('Aberta', po), abs(g('Giro', po)) < 5), (False, True)); chama('SaiCarro') if g('Dirigindo') else 0; yield .5


def cabeca35():
    """carro de morador pego do jeito normal (destrava, E, senta): cabeca dentro do carro"""
    yield from comeca(False, None, False); quieto17(); K, cs = condos35(); c = cs[0]; fe = set(); chama('BotaMascara', True); yield 1; IT = unreal.MathLibrary.inverse_transform_location
    for a in G.get_all_actors_with_tag(W, 'Morador'):
        h = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        if not h.get_instance_count(): continue
        q = h.get_instance_transform(0, True); q = q[-1] if isinstance(q, tuple) else q; vai(q.translation + V0(0, 0, 100)); yield 1; chama('TiraParado', a, 0); k = g('Molde'); m = str(g('Modelo', k))
        if m in fe: continue
        fe.add(m); print_ = [q.set_actor_location(chao35(K, c, -60, 0), False, True) for q in g('Moldes') if q != k and dist(q) < 60]; k.set_editor_property('Ligado', True); p = chao35(K, c, 40, 0); k.set_actor_location_and_rotation(p + V0(0, 0, 10), unreal.Rotator(0, 0, 0), False, True); yield .5; vai(p - k.get_actor_right_vector() * 190); olha(k); J.set_actor_rotation(unreal.Rotator(0, 0, 90), True); yield 1; diz(m, g('Dica')); yield from aperta('E'); yield 5
        M = g('Motorista', k); hd = IT(k.get_actor_transform(), M.get_socket_location('Bip01-Head')); qd = IT(k.get_actor_transform(), M.get_socket_location('Bip01-Pelvis')); diz(m, 'dirigindo', g('Dirigindo'), 'cabeca %.0f quadril %.0f teto %.0f' % (hd.z, qd.z, k.get_actor_bounds(True)[1].z * 2), 'EscJ', g('EscJ', k), 'corpo do jogador a vista', J.mesh.is_visible(), 'rel', [round(v, 2) for v in M.relative_scale3d.to_tuple()])
        o = k.get_actor_location(); v_ = foto_de(o - k.get_actor_right_vector() * 480 + V0(0, 0, 170), o + V0(0, 0, 90)); yield .5; yield from foto('v35_cab_' + m); v_(); yield from aperta('E'); yield 4; diz('desceu', not g('Dirigindo')); k.set_actor_location(chao35(K, c, 66, 0) + V0(0, 0, 400 * len(fe)), False, True)


def policia35():
    """o portao abre para a policia quando o jogador e procurado, e nao abre quando nao e"""
    yield from comeca(False, None, False); quieto17(); K, cs = condos35(); c = cs[1]; m = V(*K.xy(c, .64, 0), 0); po = min(coisas8(48), key=lambda q: V0(q.get_actor_location().x - m.x, q.get_actor_location().y - m.y, 0).length()); vai(chao35(K, c, 30, 0)); yield 1
    [v.set_actor_tick_enabled(True) for v in g('Viaturas')]; chama('ChamaPolicia', J.get_actor_location()); t0 = time.time()
    while time.time() - t0 < 90 and not todos(POL): yield .3; poe_var('Vida', 100.0)
    for z in todos(POL): z.set_actor_tick_enabled(False)
    a = todos(POL)[0]; [z.destroy_actor() for z in todos(POL)[1:]]; [v.set_actor_tick_enabled(False) for v in g('Viaturas')]; poe_var('Procurado', 0); a.set_actor_location(chao35(K, c, -25, 0) + V0(0, 0, 95), False, True); yield 14; a.set_actor_location(chao35(K, c, -3.5, 0) + V0(0, 0, 95), False, True); poe_var('Procurado', 0); yield 1.5; confere17('sem procura nao abre', g('Aberta', po), False); poe_var('Procurado', 1); yield 1.2; confere17('abre para a policia', g('Aberta', po), True); yield 2; poe_var('Procurado', 0); a.destroy_actor(); yield 12; confere17('fecha', g('Aberta', po), False)


def condo35t():
    """os 3 condominios novos: casas, gente, chao, arrombar e levar, fotos"""
    yield from comeca(False, None, False); K, cs = condos35()
    for n_, c in enumerate(cs[1:]):
        al = chao35(K, c, 37, 0) + V0(0, 0, 0); v_ = foto_de(chao35(K, c, -16, -14) + V0(0, 0, 2600), chao35(K, c, 36, 0)); vai(chao35(K, c, 37, 0)); yield 3; yield from foto('v35_alto%d' % n_); v_(); olha(chao35(K, c, 70, 4) + V0(0, 0, 200)); yield .6; yield from foto('v35_rua%d' % n_)
        perto_ = lambda q: K.no(c, q.get_actor_location().x / 100 + OX35, q.get_actor_location().y / 100 + OY35)
        co = [q for q in todos(COI) if perto_(q)]; pe = [q for q in todos(PED) if perto_(q)]; tp = {}; [tp.__setitem__(g('Tipo', q), tp.get(g('Tipo', q), 0) + 1) for q in co]; diz(c['nome'], 'coisas', len(co), sorted(tp.items()), 'pessoas', len(pe)); confere17('tem moradores', len(pe) >= 3, True)
        for k, (x, y, an) in enumerate(K.casas(c)):
            h = chao(x + 2 * math.cos(an), y + 2 * math.sin(an)); ba = [q for q in co if g('Tipo', q) in (1, 2, 3) and (q.get_actor_location() - V(x, y, 0)).length() < 1100]; diz('casa', k + 1, 'coisas', len(ba), 'chao', round(h.z))
        po = [q for q in co if g('Tipo', q) == 2][:1]
        for q in po: ate(q, 110); yield 1; diz('porta:', g('Dica')); yield from foto('v35_porta%d' % n_)
        va = [q for q in co if g('Tipo', q) == 0 and g('Valor', q) > 0][:1]
        for q in va: chama('BotaMascara', True); yield .5; ate(q, 75); yield 1; dc = g('Dica'); n0 = len(g('ItNome')); baixa('E'); yield 3.5; solta('E'); yield .5; diz('item:', dc, 'na mochila', n0, '->', len(g('ItNome'))); yield from foto('v35_dentro%d' % n_); chama('BotaMascara', False)
    chama('MudaTela', 7); yield 1; yield from foto('v35_mapa')


def muro36():
    """maos no canto do muro o tempo todo, subida e aterrissagem do usuario, e volta a andar; duas alturas de muro"""
    yield from comeca(False, None, False); quieto17(); K, cs = condos35(); c = cs[0]; mao = lambda l: J.mesh.get_socket_location('Bip01-%s-Hand' % l); ded = lambda l: J.mesh.get_socket_location('bip01-%s-finger2' % l.lower())
    for lado in (-1, 1):
        poe_var('Folego', 100.0); p = chao35(K, c, 34, lado * 25.5); vai(p); olha(chao35(K, c, 34, lado * 10) + V0(0, 0, 100)); yield .8; segue(0); yield 1.3; segue(); yield .5; yield from aperta('Freio'); yield 1.0; confere17('agarrou', (g('NoMuro'), g('PuloF')), (True, 4)); top, mp, md = g('MuTopo'), g('MuP'), g('MuD')
        face = lambda q: (q.x - mp.x) * md.x + (q.y - mp.y) * md.y - 42      # cm depois da face do muro
        for l in 'LR': diz('pendurado', l, 'pulso: altura %.1f face %.1f' % (mao(l).z - top, face(mao(l))), 'dedo: altura %.1f face %.1f' % (ded(l).z - top, face(ded(l)))); confere17('mao %s no canto' % l, abs(ded(l).z - top) < 4 and abs(face(ded(l))) < 4, True)
        q = J.get_actor_location(); r = J.get_actor_right_vector(); fr = J.get_actor_forward_vector(); v_ = foto_de(q + r * 150 - fr * 60 + V0(0, 0, 130), q + V0(0, 0, 95) + fr * 30); yield .3; yield from foto('v36_mao%d' % lado); v_(); v_ = foto_de(q + r * 430 + fr * 20 + V0(0, 0, 130), q + V0(0, 0, 90) + fr * 20); yield .2
        yield from aperta('Freio'); t0 = time.time(); pior = 0; prox = .25; n = 0; viu = []; sumiu = 0
        while time.time() - t0 < 6.5:
            yield 0; f = g('PuloF'); viu.append(f) if not viu or viu[-1] != f else 0; s = g('PuloT') if f == 5 else 9
            if .25 < s < 1.0: pior = max([pior] + [max(abs(ded(l).z - top), abs(face(ded(l)))) for l in 'LR'])
            if f >= 5 and g('CorpoFora'): sumiu += 1
            if lado == 1:
                if n == 0: v_(); n = 1
                if time.time() - t0 > prox and n < 14 and f: yield from foto('v36_cam%02d' % n); n += 1; prox += .3
            elif f == 7 and n < 90: v_(); q2 = J.get_actor_location(); v_ = foto_de(q2 + r * 330 + fr * 60 + V0(0, 0, 10), q2 - V0(0, 0, 35)); yield 0; yield from foto('v36_p90'); n = 91
            elif f == 7 and n < 95 and g('PuloT') > .27 * (n - 90): yield from foto('v36_p%d' % n); n += 1
            if f == 0 and time.time() - t0 > 1: break
        v_(); diz('durou %.2f s' % (time.time() - t0), 'passos', viu, 'dedo mais longe do canto na subida %.1f cm' % pior); confere17('maos presas subindo', pior < 6, True); confere17('caiu e levantou', viu, [5, 6, 7, 0]); confere17('quadros com o corpo escondido', sumiu, 0); confere17('livre', (g('NoMuro'), g('PuloF')), (False, 0))
        a0 = J.get_actor_location(); confere17('do outro lado, no chao', abs(a0.z - chao35(K, c, 34, lado * 22).z - 90) < 40, True); segue(0); yield 1.2; segue(); confere17('anda depois', (J.get_actor_location() - a0).length() > 120, True)


def garagem36():
    """portas de garagem: a pe nao abrem; carro de morador de dentro abre para cima com E, sai dirigindo e ela fecha. Todas as casas: o carro passa pela porta"""
    yield from comeca(False, None, False); quieto17(); ps = [q for q in coisas8(48) if g('Classe', q) == 9]; confere17('garagens', len(ps), 48); mi = [q for q in coisas8(2) if g('Classe', q) == 9]; confere17('garagens do jogador', len(mi), 4)
    mor = [a for a in G.get_all_actors_with_tag(W, 'Morador')]; H2 = [(a, a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)) for a in mor]; diz('carros de morador', sum(h.get_instance_count() for _, h in H2)); n_ = 0; ruins = []; nomes = []
    for k_, po in enumerate(sorted(ps, key=lambda q: (round(q.get_actor_location().x), round(q.get_actor_location().y)))):
        T = po.get_actor_transform(); at = lambda x, y, z=0: unreal.MathLibrary.transform_location(T, V0((x - 2.9) * 100, (y + 4.95) * 100, z * 100)); bt = None
        for a, h in H2:
            for i in range(h.get_instance_count()):
                q = h.get_instance_transform(i, True); q = q[-1] if isinstance(q, tuple) else q; d = (q.translation - at(4.9, -1.75)).length()
                if d < 150: bt = (a, i, q.translation)
        if not bt: continue
        if k_ % int(os.environ.get('PASSO36', '3')) or (os.environ.get('SO36') and str(k_) not in os.environ['SO36'].split(',')): continue
        n_ += 1; det = n_ <= 2; vai(at(4.7, -7.2, .3)); yield 1.0
        if det: olha(at(4.7, 0, 1)); J.set_actor_rotation(unreal.Rotator(0, 0, T.rotation.rotator().yaw + 90), True); yield 1; diz('a pe, por fora:', repr(g('Dica'))); yield from foto('v36_fechada%d' % n_); yield from aperta('E'); yield 1; confere17('a pe nao abre', g('Aberta', po), False)
        ok = chama('TiraParado', bt[0], bt[1]); yield .3; k = g('Molde')
        if not k or (k.get_actor_location() - bt[2]).length() > 200: diz('NAO TIROU', k_, ok, g('Tirou'), g('TemMolde')); ruins.append(k_); continue
        k.set_editor_property('Ligado', True)
        if det: v_ = foto_de(at(2.9, 2.6, 2.3), at(4.9, -3, .6)); yield .6; yield from foto('v36_dentro%d' % n_); v_()
        chama('EntraCarro', k); yield 1.0
        if det: confere17('dica', (g('PoK'), g('PoGa')), (1, True)); yield from foto('v36_dica%d' % n_)
        yield from aperta('E'); yield .9
        if det: v_ = foto_de(at(8.5, -11.5, 1.6), at(4.7, -5, 1.2)); yield .1; yield from foto('v36_meio%d' % n_); yield 1.3; yield from foto('v36_aberta%d' % n_); v_()
        else: yield 1.1
        if not (g('Aberta', po) and abs(g('Giro', po) - 90) < 1 and g('Dirigindo')): ruins.append(('nao abriu', k_)); diz('NAO ABRIU', k_, g('Aberta', po), g('Giro', po), g('Dirigindo'), g('PoK')); chama('SaiCarro') if g('Dirigindo') else 0; continue
        L_ = lambda: unreal.MathLibrary.inverse_transform_location(T, k.get_actor_location()).y / 100 - 4.95; t0 = time.time(); baixa('W')
        while time.time() - t0 < 6 and L_() > -11: yield 0
        solta('W'); y_ = L_(); diz('casa', k_, 'saiu ate y %.1f em %.1f s' % (y_, time.time() - t0), 'vida do carro', g('Vida', k) if hasattr(k, 'Vida') else ''); ruins.append(('preso', k_, round(y_, 1))) if y_ > -10 else 0; baixa('Freio'); yield .8; solta('Freio')
        if y_ > -10: hz = unreal.SystemLibrary.box_overlap_actors(W, at(4.9, -9.6, .9), V0(130, 130, 70), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, [k, J]) or []; diz('  na frente', [(q.get_class().get_name(), str(q.static_mesh_component.static_mesh.get_name()) if isinstance(q, unreal.StaticMeshActor) else '') for q in hz], 'chao', [round((chao(at(4.9, y).x / 100 + OX35, at(4.9, y).y / 100 + OY35).z - at(0, 0, 0).z) / 100, 2) for y in (-8.3, -9, -9.6, -10.2, -11, -12)]); o = k.get_actor_location(); v_ = foto_de(o + V0(500, 500, 420), o); yield .4; yield from foto('v36_preso%d' % k_); v_()
        chama('SaiCarro'); k.set_actor_location(at(4.7, -40, 300), False, True); vai(at(4.7, -14, .5))
        if det: yield 12; confere17('fechou', (g('Aberta', po), g('Giro', po) < 1), (False, True))
    diz('casas testadas', n_, 'de', sum(1 for _ in ps), 'problemas', ruins); confere17('sem problemas', ruins, [])
    po = [q for q in mi if g('Casa', q) == 0][0]; T = po.get_actor_transform(); at = lambda x, y, z=0: unreal.MathLibrary.transform_location(T, V0((x - 2.9) * 100, (y + 4.95) * 100, z * 100)); poe_var('Casas', [True, False, False, False]); vai(at(4.7, -6.3, .3)); olha(at(4.7, 0, 1.2)); J.set_actor_rotation(unreal.Rotator(0, 0, T.rotation.rotator().yaw + 90), True); yield 1.2; diz('minha casa:', g('Dica')); yield from aperta('E'); yield 2.2; confere17('minha garagem abre a pe, para cima', (g('Aberta', po), abs(g('Giro', po) - 90) < 1), (True, True)); yield from foto('v36_minha')

def pega36():
    """jeito de jogar: a pe dentro da garagem, destrava o carro do morador, entra com E, abre a porta com E e sai"""
    yield from comeca(False, None, False); quieto17(); po = sorted([q for q in coisas8(48) if g('Classe', q) == 9], key=lambda q: (round(q.get_actor_location().x), round(q.get_actor_location().y)))[int(os.environ.get('CASA36', '9'))]; T = po.get_actor_transform(); at = lambda x, y, z=0: unreal.MathLibrary.transform_location(T, V0((x - 2.9) * 100, (y + 4.95) * 100, z * 100))
    chama('BotaMascara', True); vai(at(3.1, -1.2, .05)); olha(at(4.9, -1.75, .9)); J.set_actor_rotation(unreal.Rotator(0, 0, T.rotation.rotator().yaw), True); yield 1.5; d = g('Dica'); diz('ao lado do carro:', d); confere17('da para roubar', 'carro' in d.lower() or 'destrav' in d.lower(), True); yield from foto('v36_ladocarro')
    chama('Muda', 15, 1); yield .3; yield from aperta('E'); yield 1.5; yield from foto('v36_destrava'); yield 4.5; diz('destravado: tela', g('Tela'), g('Dica')); confere17('carro de verdade', g('Molde') is not None or g('AlvoCarro') is not None, True)
    k = g('Molde') or g('AlvoCarro'); k.set_editor_property('Ligado', True); diz('dist', round(dist(k)))
    if g('Tela') != 1: chama('MudaTela', 1); yield .5
    if not g('Dirigindo'): chama('CenaEntrar', k, False); yield 5
    confere17('dentro', (g('Dirigindo'), g('PoK'), g('PoGa')), (True, 1, True)); yield from foto('v36_sentado'); yield from aperta('E'); yield 2.2; confere17('abriu', g('Aberta', po), True); yield from foto('v36_abriu'); baixa('W'); yield 2.2; solta('W'); confere17('saiu', unreal.MathLibrary.inverse_transform_location(T, k.get_actor_location()).y < -400, True); yield from aperta('Freio'); yield 1

def maquina34():
    """maquina de bebidas em cada loja de comida; energetico no balcao; garagem do receptador nao abre; grama e lixeiras"""
    yield from comeca(False, None, False); poe_var('Dinheiro', 1000); ms = [c for c in coisas8(5) if g('Loja', c) == 31]; confere17('maquinas', len(ms), 11)
    for n_, m in enumerate(ms):
        ate(m, 70, 30); yield 1.1; dc = g('Dica'); ok = dc == 'E   Comprar bebidas'; confere17('maquina %d' % n_, dc, 'E   Comprar bebidas')
        if n_ in (0, 3, 7): yield from foto('v34_mq%d' % n_)
        if n_ == 0: yield from aperta('E'); yield .6; confere17('bebidas', list(g('LjFoto')), [13, 30, 31, 14, 32]); yield from foto('v34_mq_tela'); chama('MudaTela', 1); yield .3
    b = [c for c in coisas8(5) if g('Loja', c) == 5][0]; ate(b, 60); yield 1; yield from aperta('E'); yield .6; confere17('energetico no balcao', 14 in list(g('LjFoto')), True); chama('MudaTela', 1)
    gs = [c for c in todos(COI) if c.get_actor_label().startswith('Garagem do receptador')] if hasattr(unreal.Actor, 'get_actor_label') else []; diz('garagens', len(gs))
    for c in gs[:4]: ate(c, 130); yield 1; confere17('garagem sem dica', 'porta' in g('Dica') and g('TemAlvo') == 2 and g('AlvoCoisa') == c, False)
    if gs: yield from foto('v34_garagem')
    lx = sorted([c for c in todos(COI) if g('Tipo', c) == 4], key=dist)[:3]
    for n_, c in enumerate(lx): q = c.get_actor_location() + unreal.Vector(0, 0, 110); f = c.get_actor_forward_vector(); vai(q + f * 300 + c.get_actor_right_vector() * 700 - unreal.Vector(0, 0, 100)); yield 1; v_ = foto_de(q + f * 330 + unreal.Vector(0, 0, 60), q - unreal.Vector(0, 0, 40)); yield .4; yield from foto('v34_lix%d' % n_); v_()

def provador19():
    """provador da loja de roupas: circulo, E, 4 categorias, prova na hora, compra tudo junto, mascara no modo roubo, no carro e no jogo salvo; ninguem reage no provador"""
    yield from comeca(False, None, False); poe_var('Dinheiro', 5000); cs = [c for c in todos(COI) if g('Tipo', c) == 5 and g('Loja', c) == 30]; diz('provadores', len(cs), 'lojas de roupa', len([c for c in todos(COI) if g('Tipo', c) == 5 and g('Loja', c) == 8])); c = cs[0]
    vai(c.get_actor_location() + c.get_actor_right_vector() * 40, 100); yield 1; diz('dica', g('Dica')); yield from aperta('E', .1); yield .9; confere17('abriu', (g('Tela'), g('Prova'), g('Aba8')), (5, True, 4)); confere17('categoria touca', list(g('LjFoto')), list(range(72, 78))); proc0 = g('Procurado'); d0 = g('Dinheiro'); yield 1.2; yield from foto('p19_abre')
    for i, nome in enumerate(('preta', 'vermelha', 'palhaco', 'caveira', 'demonio', 'coelho')): chama('Escolhe5', i); yield .7; confere17('prova ' + nome, (g('MascP'), g('MascK')), (i, 0)); yield from foto('p19_%s' % nome)
    chama('Escolhe5', 2); yield .2; chama('ProvaSegue'); yield .3; confere17('segue para camisa', (g('Aba8'), list(g('LjFoto'))[0]), (0, 56)); k0 = g('RoupaK'); chama('Escolhe5', (k0 // 24 + 2) % 6); yield .6; yield from foto('p19_camisa'); chama('ProvaSegue'); chama('Escolhe5', ((k0 // 4) % 6 + 2) % 6); yield .5; yield from foto('p19_calca'); chama('ProvaSegue'); chama('Escolhe5', (k0 % 4 + 1) % 4); yield .5; yield from foto('p19_sapato')
    pr = list(g('PPreco')); rp = g('RoupaP'); conta = pr[74] + pr[56 + rp // 24] + pr[62 + (rp // 4) % 6] + pr[68 + rp % 4]; confere17('total', g('ProvaT'), conta); confere17('roupa dele igual', g('RoupaK'), k0); confere17('ninguem reagiu', (g('Procurado'), g('Modo')), (proc0, False))
    chama('MudaTela', 1); yield .6; confere17('sair sem comprar', (g('Prova'), g('RoupaK'), g('MascK'), g('Dinheiro')), (False, k0, 0, d0)); yield from foto('p19_saiu')
    yield from aperta('E', .1); yield .8; chama('Escolhe5', 2); chama('PoeAba8', 0); chama('Escolhe5', (k0 // 24 + 2) % 6); yield .3; tot = g('ProvaT'); chama('ProvaCompra'); yield .6; confere17('comprou', (g('Tela'), g('Prova'), g('MascK'), g('RoupaK') // 24, g('Dinheiro')), (1, False, 2, (k0 // 24 + 2) % 6, d0 - tot)); diz('aviso', g('Aviso'))
    vai(chao(710, 132)); yield 1
    for i, nome in enumerate(('preta', 'vermelha', 'palhaco', 'caveira', 'demonio', 'coelho')):
        poe_var('MascK', i); chama('Veste', True); yield .5; p = J.get_actor_location() + unreal.Vector(0, 0, 62); f = J.get_actor_forward_vector(); v_ = foto_de(p + f * 105 + J.get_actor_right_vector() * 45, p); yield .15; yield from foto('p19_rua_%s' % nome); v_()
    poe_var('MascK', 2); chama('Veste', False); yield .3; chama('BotaMascara', True); yield 3; yield from foto('p19_modo'); q = chao(710, 132); w = next(x for x in g('Moldes') if g('Modelo', x) == 'sedan2010'); chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=w); chama('EntraCarro', w); yield 1.5
    p = w.get_actor_location() + unreal.Vector(0, 0, 120); v_ = foto_de(p + w.get_actor_forward_vector() * 330 - w.get_actor_right_vector() * 120, p); yield .2; yield from foto('p19_carro'); v_(); chama('SaiCarro'); yield .6
    for k in (2, 4, 5):
        poe_var('MascK', k); chama('Veste', True); chama('EntraCarro', w); yield 1.2; M_ = [q for q in w.get_components_by_class(unreal.SkeletalMeshComponent) if q.get_name() == 'Motorista'][0]; h = M_.get_socket_transform('Bip01-Head').translation
        for lado, d in (('lado', w.get_actor_right_vector() * -170 + unreal.Vector(0, 0, 25)), ('frente', w.get_actor_forward_vector() * 260 + unreal.Vector(0, 0, 45))): v_ = foto_de(h + d, h); yield .15; yield from foto('p19_carro_%d_%s' % (k, lado)); v_()
        chama('SaiCarro'); yield .6
    poe_var('MascK', 2); chama('SalvaJogo', True); yield .5; poe_var('MascK', 0); chama('CarregaJogo'); yield 1; confere17('salvou a mascara', g('MascK'), 2)

def osso19():
    yield from comeca(False, None, False); vai(chao(710, 132)); yield 1; poe_var('MascK', 2); chama('Veste', True); yield 1; CS_ = unreal.RelativeTransformSpace.RTS_COMPONENT; ml = unreal.MathLibrary
    C = {c.get_name(): c for c in J.get_components_by_class(unreal.SceneComponent)}; M_, T_, K_ = J.mesh, C['Touca'], C['Mascara']
    for nome, c in (('corpo', M_), ('touca', T_)): h = c.get_socket_transform('Bip01-Head', CS_); diz(nome, 'pos', [round(v, 1) for v in h.translation.to_tuple()], 'x', [round(v, 2) for v in ml.transform_direction(h, unreal.Vector(1, 0, 0)).to_tuple()], 'y', [round(v, 2) for v in ml.transform_direction(h, unreal.Vector(0, 1, 0)).to_tuple()])
    r = K_.get_editor_property('relative_rotation'); diz('mascara rel', K_.get_editor_property('relative_location').to_tuple(), (r.roll, r.pitch, r.yaw), 'pai', K_.get_attach_parent().get_name(), str(K_.get_attach_socket_name()), 'escala mundo', K_.get_world_scale().to_tuple()); w = K_.get_world_transform(); h = T_.get_socket_transform('Bip01-Head'); diz('mundo mascara', [round(v, 1) for v in w.translation.to_tuple()], 'osso', [round(v, 1) for v in h.translation.to_tuple()], 'cima da mascara', [round(v, 2) for v in ml.transform_direction(w, unreal.Vector(1, 0, 0)).to_tuple()])

def falas20():
    """cada fala nova toca com o som, o sexo e o idioma certos; homens tem a frase nova de esbarrao"""
    yield from rua17b(); P = rua9(); gente = [next(p for p in P if g('Mulher', p) == m) for m in (False, True)]; nomes = ('flagra', 'grita_liga', 'guarda_reforco', 'guarda_chama', 'guarda_vem', 'barulho', 'achou')
    for lng, past in ((0, '/Sons/voz'), (1, '/Sons/en/'), (2, '/Sons/es/')):
        poe_var('Idioma', lng); erros = []; tocou = 0
        for p in gente:
            voz = [c for c in p.get_components_by_class(unreal.AudioComponent) if c.get_name() == 'Voz'][0]
            for v in (0, 1):
                poe17b(p, 'VozI', v)
                for k, n in enumerate(nomes):
                    chama('DizF', k, o=p); s = voz.get_editor_property('sound'); c = s.get_path_name() if s else ''; q = 'voz_%s_%s%d' % (n, 'f' if g('Mulher', p) else 'm', v + 1); d = s.get_editor_property('duration') if s else 0
                    if q + '.' not in c or past not in c or not .5 < d < 9: erros.append((q, c[-40:], round(d, 1)))
                    yield .05; tocou += voz.is_playing()
        confere17('idioma %d: 28 falas certas' % lng, erros, []); diz('tocando', tocou, 'de 28')
    poe_var('Idioma', 0); h = [p for p in todos(PED) if not g('Mulher', p) and len(g('SonsEsb', p)) == 7]; e = [chama('Vz', g('SonsEsb', p)[6]).get_name() for p in h[:3]]; confere17('esbarrao novo nos homens', len(h) > 100, True); diz(len(h), e)

def verde21():
    """areas verdes preenchidas: anda por todos os caminhos novos, casas no chao, postes acendem; fotos de cima e do chao"""
    yield from rua17b(); D = json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/cidade/verde.json', encoding='utf-8')); X = lambda x, y, z=0: unreal.Vector((x - 1008) * 100, (y - 567) * 100, z * 100); N0 = unreal.DrawDebugTrace.NONE; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    gente = [a for a in todos(PED)] + [J] + [a for a in todos(CAR)]; tot = tap = 0; deg = 0; pega = []
    for c in D['caminhos']:
        z0 = None; ant = None
        for x, y in c['p']:
            h = unreal.SystemLibrary.line_trace_single(W, X(x, y, 7.2), X(x, y, -5), CH, False, gente, N0, True); tot += 1
            if not h: z0 = None; continue
            h = h.to_tuple(); nome = h[9].get_actor_label() if h[9] else '?'; tap += nome.startswith(('Terreno Verde', 'Calcada', 'Terreno Frente')); z = h[4].z
            if not nome.startswith(('Terreno', 'Calcada')): pega.append((round(x), round(y), nome))
            if z0 is not None: deg = max(deg, abs(z - z0) / max(1, math.dist((x, y), ant)))
            if ant and unreal.SystemLibrary.sphere_trace_single(W, X(*ant, z / 100 + 1.1), X(x, y, z / 100 + 1.1), 40, CH, False, gente, N0, True): pega.append((round(x), round(y), 'no caminho'))
            z0, ant = z, (x, y)
        yield .02
    confere17('caminhos inteiros', (tap >= tot * .97, pega), (True, [])); diz('pontos', tot, 'no tapete', tap, 'maior inclinacao cm por metro %.0f' % deg)
    ruins = []
    for p in D['casas']:
        s, c = math.sin(p['ang']), math.cos(p['ang']); d = dict(casa_1=10, casa_2=10, casa_3=12, casa_4=11, mansao=13, sobrado=12)[p['tipo']] / 2 + 2.6; h = unreal.SystemLibrary.line_trace_single(W, X(p['x'] + s * d, p['y'] - c * d, p['z'] + 3), X(p['x'] + s * d, p['y'] - c * d, p['z'] - 6), CH, False, gente, N0, True)
        if not h or abs(h.to_tuple()[4].z / 100 - p['z']) > .6: ruins.append((round(p['x']), round(p['y']), p['tipo']))
    confere17('casas na altura do chao', ruins, []); m = todos('/Game/Roubo/BP_Mundo')[0]
    def olha21(n, de, para): vai(chao(*de[:2])); v_ = foto_de(X(*de), X(*para)); yield 1.2; yield from foto('v21_' + n); v_()
    for n, de, para in (('lago_alto', (1565, 790, 75), (1565, 665, 4)), ('centro_alto', (700, 520, 70), (690, 425, 5)), ('leste_alto', (1850, 780, 80), (1850, 620, 5)), ('costa_alto', (1000, 480, 45), (945, 420, 5)), ('alameda', (1565, 727.5, 6.6), (1520, 714, 5.4)), ('praca', (692, 409, 7), (692, 432, 5.6)), ('casas', (633, 404, 7.5), (655, 402, 6.5))): yield from olha21(n, de, para)
    chama('PoeHora', 22.0, o=m); vai(chao(1565, 724)); yield 2; q = min(D['postes'], key=lambda p: math.dist(p[:2], (1565, 724))); ac = [c for c in m.get_components_by_class(unreal.LightComponent) if c.is_visible() and (c.get_world_location() - X(q[0], q[1], q[2] + 7.8)).length() < 300]; confere17('poste da alameda aceso', len(ac) > 0, True)
    yield from olha21('noite', (1565, 727.5, 6.6), (1520, 714, 5.4))

def fps21():
    """quadros por segundo com e sem as areas verdes novas, nos mesmos lugares e com a mesma camera"""
    SL21 = unreal.SystemLibrary; yield from rua17b(); [SL21.execute_console_command(W, c) for c in ('t.MaxFPS 0', 'r.VSync 0', 't.IdleWhenNotForeground 0')]; X = lambda x, y, z=0: unreal.Vector((x - 1008) * 100, (y - 567) * 100, z * 100); V21 = [a for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor) if 'erde' in a.get_actor_label()]; diz('atores verdes', len(V21))
    for n, de, para in (('praca', (692, 448, 7), (692, 420, 6)), ('lago', (1565, 727, 6.6), (1520, 714, 5.4)), ('costa', (1000, 440, 7), (945, 420, 6)), ('rua antiga', (650, 136, 14), (700, 150, 12))):
        vai(chao(*de[:2])); v_ = foto_de(X(*de), X(*para)); r = {}
        for volta in range(2):
            for ver in (True, False):
                [a.set_actor_hidden_in_game(not ver) for a in V21]; yield 1.5; t0 = time.time(); k = SL21.get_frame_count(); yield 2.5; r.setdefault(ver, []).append(round((SL21.get_frame_count() - k) / (time.time() - t0)))
        v_(); diz(n, 'com', r[True], 'sem', r[False])
    [a.set_actor_hidden_in_game(False) for a in V21]

def custo21():
    """tempo real de cada quadro (placa de video e processador) com e sem as areas verdes: grava CSV do perfilador, que nao depende do limite de quadros"""
    SL21 = unreal.SystemLibrary; yield from rua17b(); X = lambda x, y, z=0: unreal.Vector((x - 1008) * 100, (y - 567) * 100, z * 100); V21 = [a for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor) if 'erde' in a.get_actor_label()]
    for n, de, para in (('praca', (692, 448, 7), (692, 420, 6)), ('lago', (1565, 727, 6.6), (1520, 714, 5.4)), ('rua', (650, 136, 14), (700, 150, 12))):
        vai(chao(*de[:2])); v_ = foto_de(X(*de), X(*para))
        for ver in (True, False):
            [a.set_actor_hidden_in_game(not ver) for a in V21]; yield 2; SL21.execute_console_command(W, 'csvprofile start'); yield 4; SL21.execute_console_command(W, 'csvprofile stop'); diz('trecho', n, 'com' if ver else 'sem'); yield 1.5
        v_()
    [a.set_actor_hidden_in_game(False) for a in V21]


def nav21():
    """registro interno da navegacao durante 1 s: quem entra na fila a cada quadro (ler no log do teste)"""
    SL21 = unreal.SystemLibrary; yield from rua17b(); vai(chao(650, 136)); yield 3; cats = ('LogNavigation', 'LogNavigationDirtyArea', 'LogNavOctree', 'LogNavigationDataBuild', 'LogNavInvokers')
    [SL21.execute_console_command(W, 'log %s VeryVerbose' % c) for c in cats]; k = SL21.get_frame_count(); yield 1.2; diz('quadros', SL21.get_frame_count() - k); [SL21.execute_console_command(W, 'log %s Warning' % c) for c in cats]; yield .5


def cancela21():
    """parar o arrombamento com E e continuar de onde parou: cofre com furadeira, porta e carro parado; andar logo depois de parar"""
    yield from comeca(True, None, False); T = todos(COI); [p.set_actor_tick_enabled(False) for p in list(g('Pessoas'))]
    def parte(n, k, q, id, porta):
        chama('Ganha', id); vai(q, 100 if not porta else 60); olha(g('Centro', k), -8); yield 1.0; estado(n); yield from aperta('E'); yield .3; confere17(n + ': comecou', g('Acao') in (2, 3), True); a = g('Acao'); t0 = time.time()
        lim = .12 if a == 3 else .4; o0 = g('Ouvido')
        while g('Acao') and g('Barra') < lim and time.time() - t0 < 20: yield .02
        diz('ouvido subiu de', round(o0), 'para', round(g('Ouvido')), 'em %.1f s' % (time.time() - t0))
        yield from (foto('c21_' + n + '_barra') if a == 2 else iter(())); c0 = g('Crime') - g('Agora'); yield from aperta('E'); b_ = g('Feito', k); o = g('Ouvido'); tem = chama('Tenho', id); diz('parou em %.2f' % b_, g('Aviso'), 'crime ainda por %.1f s, antes %.1f' % (g('Crime') - g('Agora'), c0))
        confere17(n + ': parou', (g('Acao'), lim - .02 < b_ < lim + .4, tem, g('Crime') - g('Agora') < .5, PC.is_move_input_ignored()), (0, True, 1, True, False)); p0 = J.get_actor_location(); v_ = []; t1 = time.time()
        while time.time() - t1 < 1: J.add_movement_input(J.get_actor_forward_vector() if v_ and max(v_) > 60 else (p0 - g('Centro', k)).normal(), 1.0); v_.append(round(J.get_velocity().length())); yield 0
        v_ = v_[::12]; diz('andou', round((J.get_actor_location() - p0).length()), 'cm vel', v_, 'caido', g('CaidoAte'), 'tela', g('Tela')); confere17(n + ': anda', (J.get_actor_location() - p0).length() > 30, True); o = g('Ouvido'); yield 2.5
        if a == 3: confere17('ouvido baixou', g('Ouvido') < o, True); diz('ouvido', round(o), '->', round(g('Ouvido')))
        vai(q, 100 if not porta else 60); olha(g('Centro', k), -8); yield 1.0; diz('dica', g('Dica'), g('FrTx')); yield from foto('c21_' + n + '_dica'); yield from aperta('E', .05); r = g('AcaoT') / g('AcaoDur'); confere17(n + ': continuou de onde parou', b_ <= r < b_ + .15, True); yield from espera_acao(30)
        confere17(n + ': abriu', (g('Estado', k) == 1 if a == 3 else not g('Trancada', k), g('Feito', k) if a == 2 else 0, chama('Tenho', id)), (True, 0, 0))
        if g('Tela') != 1: yield from aperta('E'); yield .4
    k = next(k for k in T if g('Tipo', k) == 3 and not g('Estado', k)); w = k.get_actor_forward_vector(); yield from parte('cofre', k, k.get_actor_location() + unreal.Vector(w.y, -w.x, 0) * 100, 1, False)
    d = next(k for k in T if g('Tipo', k) == 2 and g('Trancada', k) and g('Reforco', k) == 0 and g('Casa', k) < 0); ce = g('Centro', d); yield from parte('porta', d, unreal.Vector(ce.x, ce.y, d.get_actor_location().z) - d.get_actor_right_vector() * 110, 0, True)
    P = [(a, c) for a in unreal.GameplayStatics.get_all_actors_with_tag(W, 'Parado') for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent) if c.get_instance_count()]; diz('grupos de carros parados', len(P)); chama('Muda', 15, 1); ok = False
    for a, c in P[:6]:
        t = c.get_instance_transform(0, True); t = t[-1] if isinstance(t, tuple) else t; vai(t.transform_location(unreal.Vector(0, -190, 0)), 100); olha(t.translation, -12); yield .9
        if g('TemAlvo') == 4: ok = True; break
    confere17('achou carro parado', ok, True)
    if ok: yield from aperta('E'); yield 1.6; yield from aperta('E'); p = g('PfT'); confere17('carro: parou', (g('Acao'), .3 < p < .7), (0, True)); yield 1; yield from aperta('E', .05); confere17('carro: continuou', p <= g('AcaoT') / 4 < p + .15, True); yield from espera_acao(); diz(g('Aviso'))


def caixa21():
    """registradora roubada pelo lado certo, parar e continuar guardando o dinheiro; comprar cada ferramenta na loja de ferragens"""
    yield from comeca(True, None, False); [p.set_actor_tick_enabled(False) for p in todos(PED)]; R_ = [k for k in todos(COI) if g('Tipo', k) == 19]; ok = None
    for k in R_[:4]:
        w_ = k.get_actor_forward_vector(); s_ = k.get_actor_right_vector(); z = k.get_actor_location()
        for n, v in (('frente', w_), ('tras', w_ * -1), ('direita', s_), ('esquerda', s_ * -1)):
            vai(z + v * 95, 20); olha(k, -10); yield .7
            if g('TemAlvo') == 2 and g('AlvoCoisa') == k: ok = (k, n); break
        if ok: break
    confere17('registradora oferece o roubo', ok is not None, True)
    if ok:
        k = ok[0]; diz('lado', ok[1], g('Dica')); d0 = g('Dinheiro'); yield from aperta('E'); yield 1.5; a = g('Acao'); yield from aperta('E'); b_ = g('Feito', k); confere17('guardando: parou', (a, g('Acao'), .1 < b_ < .9, g('Dinheiro') == d0), (7, 0, True, True)); yield .8; yield from aperta('E', .05); confere17('guardando: continuou', b_ <= g('AcaoT') / g('AcaoDur') < b_ + .2, True); yield from espera_acao(); confere17('dinheiro da registradora', g('Dinheiro') > d0, True); diz('ganhou', g('Dinheiro') - d0)
    yield from comeca(False, None, True); b = local('ferragem', .5, .6); vai(b); olha(local('ferragem', .5, 3)); yield 1; yield from aperta('E'); yield .6; L_ = [str(x) for x in g('Linhas')]; diz('loja', L_); ids = [0, 1, 2, 36, 24, 26]; q0 = [chama('Tenho', i) for i in ids]
    for i in range(len(L_)): chama('Clica', i); yield .25; chama('Clica', 100); yield .15
    diz('antes', q0, 'depois', [chama('Tenho', i) for i in ids], g('Aviso'), 'dinheiro', g('Dinheiro'))

def camera22():
    """de costas para a parede a camera cola no corpo: ele some da tela e volta quando ha espaco"""
    yield from rua17b(); poe_var('CqT', [True] * 12); T = [False] * 34; T[20] = True; poe_var('ImTem', T); vai22(20); yield 1.5; o = g('InP')[3]; V_ = unreal.Vector
    for gi in (0, 90, 180, 270):
        PC.set_control_rotation(unreal.Rotator(0, -8, gi)); f_ = V_(math.cos(math.radians(gi)), math.sin(math.radians(gi)), 0); h = unreal.SystemLibrary.line_trace_single(W, o + V_(0, 0, 100), o + V_(0, 0, 100) - f_ * 1500, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J], unreal.DrawDebugTrace.NONE, True); p = h.to_tuple()[5] if h else o; J.set_actor_location(V_(p.x, p.y, o.z + 98) + f_ * 40, False, True); yield 1.2
        cam = PC.get_editor_property('player_camera_manager').get_camera_location(); d = (cam - J.get_actor_location()).length(); diz('giro', gi, 'camera a cm', round(d), 'sumiu', g('CorpoFora')); yield from foto('c22_parede%d' % gi)
        J.set_actor_location(o + V_(0, 0, 98) + f_ * 250, False, True); yield 1.0; diz('  no meio: camera a cm', round((PC.get_editor_property('player_camera_manager').get_camera_location() - J.get_actor_location()).length()), 'sumiu', g('CorpoFora'))
    chama('SaiDeCasa'); yield 1.5; confere17('na rua o corpo aparece', (g('CorpoFora'), J.get_editor_property('hidden')), (False, False))
    poe_var('Loja', 21); chama('PoeAba', 4); chama('MudaTela', 12); yield .5; yield from foto('c22_golpes'); chama('MudaTela', 1); limpa17b()


def _M31(x, y, z=0.0):      # metros a partir do centro do bairro das mansoes, z acima do gramado
    import sys; d = P + 'Ferramentas/cidade'; d in sys.path or sys.path.insert(0, d); import mansoes as N
    return V(N.C[0] + x, N.C[1] + y, (N.ALTO + z) * 100)


def meus31(): return sorted([c for c in todos(CAR) if g('Origem', c) == 2], key=lambda c: g('Numero', c))


def bairro31():
    """o bairro murado por fora: subir a rampa a pe, chao firme, muro sem brecha, piscina com saida e fotos"""
    yield from rua17b(); UZ = unreal.Vector(0, 0, 1); vai(_M31(0, -52, -1.2)); yield 2.5; J.set_actor_location(chao_em(_M31(0, -51, 0)), False, True); yield .5; t0 = time.time(); zs = []
    while time.time() - t0 < 22 and J.get_actor_location().y < _M31(0, -20).y: J.add_movement_input(unreal.Vector(0, 1, 0), 1.0, True); zs.append(round(J.get_actor_location().z)); yield 0
    p = J.get_actor_location(); confere17('subiu a rampa a pe e entrou pelo portao', p.y >= _M31(0, -20).y and abs(p.z - 98 - _M31(0, 0).z) < 30, True); diz('  parou em', round((p.x - _M31(0, 0).x) / 100, 1), round((p.y - _M31(0, 0).y) / 100, 1), 'segundos', round(time.time() - t0, 1)); diz('  altura no caminho', zs[::max(1, len(zs) // 8)])
    furos = []; CHN = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    for i in range(180):
        a = math.radians(i * 2); x, y = math.cos(a), math.sin(a)
        if y < 0 and abs(64 * x) < 6.5: continue
        if not _reta(_M31(60 * x, 40 * y, 1.0), _M31(67.5 * x, 47.5 * y, 1.0), [J]): furos.append(i * 2)
    confere17('muro fechado em volta', furos, []); buracos = [(x, y) for x in range(-60, 61, 3) for y in range(-40, 41, 3) if (x / 62) ** 2 + (y / 42) ** 2 < 1 and not _reta(_M31(x, y, 12), _M31(x, y, -1.8), [J])]; confere17('chao sem buraco', buracos, [])
    vai(_M31(-22 - 2, 21 + 13.6, -1.3), 100); yield 1.0; J.get_controller().set_control_rotation(unreal.Rotator(0, 0, 180)); t0 = time.time()
    while time.time() - t0 < 6 and J.get_actor_location().x > _M31(-22 - 7, 0).x: J.add_movement_input(unreal.Vector(-1, 0, 0), 1.0, True); yield 0
    confere17('sai da piscina andando pela escada', J.get_actor_location().z - 98 > _M31(0, 0, -.2).z, True)
    for n, de, pa in (('b31_alto', (-75, -75, 48), (0, 0, 0)), ('b31_portao', (9, -66, 3.0), (0, -40, 2)), ('b31_frente', (8, -3, 3.4), (24, 14, 2.5)), ('b31_piscina', (8, 38, 5.0), (24, 30, 0)), ('b31_rua', (-40, 1.5, 2.2), (0, 0, 2.0))): volta = foto_de(_M31(*de), _M31(*pa)); yield 1.2; yield from foto(n)
    chama('PoeHora', 21.0, o=todos('/Game/Roubo/BP_Mundo')[0]); yield 1.5; volta = foto_de(_M31(8, -3, 3.4), _M31(24, 14, 2.5)); yield 1; yield from foto('b31_noite'); volta()


def chao_em(p):
    h = _reta(p + unreal.Vector(0, 0, 300), p - unreal.Vector(0, 0, 600), [J]); return (h[4] if h else p) + unreal.Vector(0, 0, 100)


def mansao31():
    """compra por 5 milhoes, ja vem mobiliada, por dentro, quatro carros na garagem e a personalizacao"""
    yield from rua17b(); cs = ims22(); confere17('precos das mansoes', [g('Preco', c) for c in cs[30:]], [5000000] * 4); poe_var('ImTem', [False] * 34); n0 = len(g('Moveis')); poe_var('Loja', 21); poe_var('Banco', 4900000); poe_var('Dinheiro', 0); chama('PoeAba', 0); chama('MudaTela', 12); chama('PoeCls', 4); poe_var('ImSel', 30); yield .6; yield from foto('m31_site')
    chama('CompraIm'); confere17('com 4,9 milhoes nao compra', g('ImTem')[30], False); poe_var('Banco', 5600000); chama('CompraIm'); confere17('comprou', (g('ImTem')[30], g('Banco')), (True, 600000)); yield .3; mv = [int(q) for q in list(g('MvId'))[n0:]]; confere17('ja vem com 5 armarios e 3 baus', (mv.count(38), mv.count(39)), (5, 3)); confere17('todos desta casa', set(list(g('MvCasa'))[n0:]), {34})
    chama('PoeAba', 2); yield .5; yield from foto('m31_carros'); chama('MudaTela', 1); yield .3
    ms = meus31(); confere17('sete carros a venda', [g('Numero', c) for c in ms], list(range(1, 8))); [poe_var(n, 0) for n in ('CarroMeu', 'Carro2')]; poe_var('CarX', [0, 0]); [chama('NovoCarro', n) for n in (1, 5, 6, 7)]; confere17('quatro carros dele', (g('CarroMeu'), g('Carro2'), list(g('CarX'))), (7, 1, [5, 6]))
    vai(g('Pe', cs[30])); a = g('Vg1', cs[30]); b = g('Vg2', cs[30])
    for k, n in enumerate((7, 5, 6, 1)): q = ms[n - 1]; chama('Estaciona', unreal.Transform(a + (b - a) * k, unreal.Rotator(0, 0, g('VgG', cs[30])), unreal.Vector(1, 1, 1)), o=q)
    yield .6; volta = foto_de(_M31(-22 + 2, 1, 3.2), _M31(-22 + 8, 12, .6)); yield 1; yield from foto('m31_vagas'); volta(); vai22(30); yield 1.5; confere17('quatro carros entram na garagem', len(g('Gar')), 4); o = g('InP')[4]
    for n, x, y, gi in (('sala', -6, -5, 150), ('quarto', 2, 5, 40), ('garagem', 5.2, 3, -45), ('cozinha', -8, 5, 200), ('salao', -2, -7, 60)): J.set_actor_location(o + unreal.Vector(x * 100, y * 100, 98), False, True); PC.set_control_rotation(unreal.Rotator(0, -10, gi)); yield .7; yield from foto('m31_' + n)
    pn = [c for c in coisas8(35) if g('Imovel', c) == 9]; confere17('painel de personalizar', len(pn), 1); p = g('Centro', pn[0]); J.set_actor_location(p + unreal.Vector(130, 0, -20), False, True); olha(p); yield .6; chama('LePerto') if hasattr(J, 'LePerto') else None; diz('  dica', g('Dica') if hasattr(J, 'dica') else '')
    # personalizar: carro 5 (jdm) e o sedan (1), que aceita aerofolio
    poe_var('Net', False); poe_var('Banco', 1000000); poe_var('Loja', 29); chama('AchaOfi'); chama('MudaTela', 5); yield .4; yield from foto('m31_oficina'); vistos = set()
    for _ in range(4):
        n = g('OfN'); vistos.add(n); q = ms[n]; b0 = g('Banco'); r0 = q.get_components_by_class(unreal.StaticMeshComponent); w = [c for c in r0 if c.get_name() == 'Roda1'][0]; m0 = w.static_mesh
        for pag, i in ((1, 5), (2, 3 + n), (3, 2 + n % 6), (4, 4)): chama('Compra', pag); confere17('  abriu pagina %d' % pag, g('OfP'), pag); (n == 0) and (yield from foto('m31_pag%d' % pag)); chama('Compra', i); chama('Compra', 0)
        gasto = 8000 + 12000 + 15000 + (10000 if n < 4 else 0); confere17('carro %d: cobrou' % (n + 1), b0 - g('Banco'), gasto); confere17('  cor, roda, neon, aerofolio', (g('PinC')[n], g('RodC')[n], g('NeoC')[n], g('AeC')[n]), (4, 1 + n, n % 6, 2 if n < 4 else -1)); confere17('  roda trocada', w.static_mesh != m0, True)
        ex = w.get_world_scale().z * 100; ch = (w.get_world_location().z - q.get_actor_location().z) - ex; diz('  pneu encosta no chao (cm)', round(ch, 1), 'ok' if abs(ch) < 2.5 else 'FALHOU'); chama('Compra', 0); yield .2
    confere17('trocou por todos os carros da garagem', vistos, {0, 4, 5, 6}); chama('MudaTela', 1); yield .3
    for k, (x, y, gi) in enumerate(((7.5, 1.5, -60), (13, 1.0, -120))): J.set_actor_location(o + unreal.Vector(x * 100, y * 100, 98), False, True); PC.set_control_rotation(unreal.Rotator(0, -14, gi)); yield .7; yield from foto('m31_prontos%d' % k)
    # sair dirigindo, foto na rua de noite com neon, salvar e carregar
    chama('PoeHora', 21.5, o=todos('/Game/Roubo/BP_Mundo')[0]); chama('CenaEntrar', ms[6], False); yield 1.2; confere17('saiu dirigindo o hiperesportivo', (g('NaCasa'), g('Dirigindo'), g('CarroMeu')), (-1, True, 7)); q = ms[6]; c = q.get_actor_location(); volta = foto_de(c + q.get_actor_forward_vector() * 420 + q.get_actor_right_vector() * 420 + unreal.Vector(0, 0, 150), c + unreal.Vector(0, 0, 40)); yield 1; yield from foto('m31_neon'); volta(); chama('SaiCarro'); yield .5
    chama('SalvaJogo', False); yield .4; esp = (list(g('RodC')), list(g('NeoC')), list(g('AeC')), list(g('CarX')), g('CarroMeu')); [poe_var(n, [-1] * 7) for n in ('RodC', 'NeoC', 'AeC')]; poe_var('CarX', [0, 0]); poe_var('ImTem', [False] * 34); chama('CarregaJogo'); yield 1; confere17('salvou e voltou', (list(g('RodC')), list(g('NeoC')), list(g('AeC')), list(g('CarX')), g('CarroMeu')), esp); confere17('mansao continua dele', g('ImTem')[30], True)
    chama('PerdeCarro', 7); confere17('perdeu um: o da mansao ocupa o lugar', (g('CarroMeu') > 0, 7 in list(g('CarX'))), (True, False))


def luxo31():
    """os tres carros de luxo na rua: fotos de fora, portas, motorista sentado e corrida"""
    yield from rua17b(); ms = meus31(); ro = sorted([c for c in todos(CAR) if g('Modo', c) == 0 and not g('Policia', c) and not g('Origem', c)], key=dist)
    for n in (5, 6, 7):
        q = ms[n - 1]; poe_var('CarroMeu', n); tq = ro[n - 5]; tr = tq.get_actor_transform(); chama('Guarda', o=tq); chama('Estaciona', tr, o=q); confere17('carro %d: carroceria e rodas dele' % n, sorted({str(w.static_mesh.get_name()) for w in q.get_components_by_class(unreal.StaticMeshComponent) if w.get_name() in ('Carroceria', 'Roda1', 'Roda4')}), ['SM_%s' % g('Modelo', q), 'SM_%s_roda' % g('Modelo', q)]); vai(tr.translation + q.get_actor_right_vector() * 450); yield 1.2; c = q.get_actor_location(); F, D = q.get_actor_forward_vector(), q.get_actor_right_vector(); UZ = unreal.Vector(0, 0, 1); ruim = [round(v, 1) for v, _ in _pneus(q) if v is None or abs(v) > 4]; confere17('carro %d: pneus no chao' % n, ruim, [])
        for k, (x, y, z) in (('fr', (480, 330, 130)), ('tr', (-480, -330, 150))): volta = foto_de(c + F * x + D * y + UZ * z, c + UZ * 50); yield .9; yield from foto('l31_%d_%s' % (n, k))
        volta(); vai(c + F * 20 - D * 190); chama('EntraCarro', q); yield 3.2; diz('  dirigindo', g('Dirigindo'), 'ok' if g('Dirigindo') else 'FALHOU')
        for k, (x, y, z) in (('lado', (60, -330, 115)), ('dir', (330, -150, 150))): volta = foto_de(c + F * x + D * y + UZ * z, c + UZ * 75); yield .7; yield from foto('l31_%d_%s' % (n, k))
        volta(); p = q.get_actor_location(); baixa('W'); t0 = time.time(); vm = 0
        while time.time() - t0 < 2.5: vm = max(vm, g('Vel', q)); yield 0
        diz('  velocidade em 2,5 s', round(vm), 'ok' if vm > 300 else 'FALHOU'); solta('W'); chama('SaiCarro'); yield 1; chama('Guarda', o=q)


def vagas31():
    """onde fica cada carro dele ao sair da mansao dirigindo, e a testemunha da obra em lugar limpo"""
    yield from rua17b(); T = [False] * 34; T[30] = True; poe_var('ImTem', T); cs = ims22(); ms = meus31(); [poe_var(n, 0) for n in ('CarroMeu', 'Carro2')]; poe_var('CarX', [0, 0]); [chama('NovoCarro', n) for n in (1, 5, 6, 7)]
    a, b, gi = g('Vg1', cs[30]), g('Vg2', cs[30]), g('VgG', cs[30]); vai(g('Pe', cs[30])); lug = lambda tt: diz('  ' + tt, [(n, g('Modo', ms[n - 1]), round((ms[n - 1].get_actor_location() - a).length() / max(1, (b - a).length()), 2)) for n in (1, 5, 6, 7)])
    lug('depois de comprar'); [chama('Estaciona', unreal.Transform(a + (b - a) * k, unreal.Rotator(0, 0, gi), unreal.Vector(1, 1, 1)), o=ms[n - 1]) for k, n in enumerate((7, 5, 6, 1))]; yield .5; lug('parados na frente'); vai22(30); yield 1; diz('  entraram', [g('Numero', c) for c in g('Gar')])
    chama('CenaEntrar', ms[6], False); yield .1; lug('logo ao sair'); yield 1.2; lug('1 s depois'); P4 = [ms[n - 1].get_actor_location() for n in (1, 5, 6, 7)]; confere17('nenhum carro em cima do outro', min((P4[i] - P4[j]).length() for i in range(4) for j in range(i)) > 250, True); chama('SaiCarro'); yield .5
    # testemunha
    limpa17b(); vai(chao(650, 136)); yield 1; r = []
    for p in [p for p in g('Pessoas') if not g('Pm', p) and not g('Fixo', p) and not g('Interno', p) and g('Estado', p) < 2 and g('Banco', p) == 0][:4]:
        poe_var('Ligando', False); poe_var('Procurado', 0); c = J.get_actor_location(); livre = [an for an in range(0, 360, 30) if not _reta(c + unreal.Vector(0, 0, 60), c + unreal.Vector(math.cos(math.radians(an)) * 600, math.sin(math.radians(an)) * 600, 70), [J])]
        an = livre[0]; p.set_actor_location(c + unreal.Vector(math.cos(math.radians(an)) * 500, math.sin(math.radians(an)) * 500, 0), False, True); p.set_actor_rotation(unreal.Rotator(0, 0, an + 180), True); viu = chama('VeArte', o=p); t0 = time.time(); l = (g('Ligando'), g('Estado', p))
        while time.time() - t0 < 20 and g('Procurado') == 0 and g('Estado', p) == 4: yield .5
        r.append((viu, l, g('Procurado'), round(time.time() - t0, 1), g('Estado', p)))
    diz('testemunhas (viu, ligando/estado, procurado, s)', r, 'ok' if all(q[1][0] and q[2] > 0 for q in r) else 'FALHOU')

def encosta31():
    """dois carros do transito nunca parados um dentro do outro: 50 s olhando todos"""
    yield from comeca(False, None, False); tc = [c for c in todos(CAR) if g('Modo', c) == 0]; vai(tc[0].get_actor_location() + tc[0].get_actor_right_vector() * 900); t0 = time.time(); junto = {}; med = 0; pior = {}
    while time.time() - t0 < 50:
        P = [(c, c.get_actor_location(), c.get_actor_forward_vector(), c.get_actor_right_vector()) for c in tc if g('Modo', c) == 0]; med += 1
        for i, (a, pa, fa, ra) in enumerate(P):
            for b, pb, fb, rb in P[i + 1:]:
                d = pb - pa
                if abs(d.x) + abs(d.y) > 900: continue
                e = max(max(abs(unreal.MathLibrary.dot_vector_vector(d, x)) - 0.5 * (l1 + abs(unreal.MathLibrary.dot_vector_vector(fb, x)) * 430 + abs(unreal.MathLibrary.dot_vector_vector(rb, x)) * 165) for x, l1 in ((fa, 430), (ra, 165))), max(abs(unreal.MathLibrary.dot_vector_vector(d, x)) - 0.5 * (l1 + abs(unreal.MathLibrary.dot_vector_vector(fa, x)) * 430 + abs(unreal.MathLibrary.dot_vector_vector(ra, x)) * 165) for x, l1 in ((fb, 430), (rb, 165))))
                if e < -25: k = (str(a.get_actor_label()), str(b.get_actor_label())); junto[k] = junto.get(k, 0) + 1; pior[k] = min(pior.get(k, 0), round(e))
        yield .5
    diz('voltas', med, 'pares um dentro do outro', len(junto), 'ok' if sum(junto.values()) < med * .04 else 'FALHOU', [(k, v, pior[k]) for k, v in sorted(junto.items(), key=lambda q: -q[1])[:8]]); vs = [g('Vel', c) for c in tc]; diz('andando agora', sum(v > 50 for v in vs), 'de', len(vs), 'ok' if sum(v > 50 for v in vs) > len(vs) * .4 else 'FALHOU')

def ims22(): return sorted(coisas8(28), key=lambda c: g('Imovel', c))


def vai22(i): poe_var('Procurado', 0); chama('EntraCasa', i); return g('NaCasa')


def casas22():
    """as 30 portas, os tres interiores, compra pelo site e volta para a rua"""
    yield from rua17b(); cs = ims22(); confere17('34 casas em ordem', [g('Imovel', c) for c in cs], list(range(34))); confere17('ImC e interiores', (len(g('ImC')), len(g('InP')), len(g('CasaPos')), g('TemCxI')), (34, 5, 4, True))
    confere17('precos dentro do pedido', [min(g('Preco', c) for c in cs[a:a + 10]) > m and max(g('Preco', c) for c in cs[a:a + 10]) <= n for a, m, n in ((0, 200000, 400000), (10, 400000, 800000), (20, 800000, 1600000))], [True] * 3); diz('media da elite', sum(g('Preco', c) for c in cs[20:30]) / 10, 'ESPERADO perto de 1200000')
    poe_var('Loja', 21); chama('PoeAba', 0); chama('MudaTela', 12); yield .5
    for k in range(4): chama('PoeCls', k); yield .4; yield from foto('i22_classe%d' % k)
    poe_var('ImSel', 20); poe_var('Dinheiro', 0); poe_var('Banco', 100); chama('CompraIm'); confere17('sem dinheiro nao compra', g('ImTem')[20], False); poe_var('Banco', 3000000)
    for i in (0, 10, 20): poe_var('ImCls', 1 + i // 10); poe_var('ImSel', i); b = g('Banco'); chama('CompraIm'); confere17('comprou %d' % i, (g('ImTem')[i], b - g('Banco'), g('Estado', cs[i])), (True, g('Preco', cs[i]), 1))
    yield .3; yield from foto('i22_minha'); chama('MudaTela', 7); yield .5; yield from foto('i22_mapa'); chama('MudaTela', 1); yield .3
    for i, n in ((0, 'media'), (10, 'alta'), (20, 'elite')):
        confere17('entrou ' + n, vai22(i), i); yield 1.5; p = J.get_actor_location(); confere17('em pe no chao ' + n, p.z > 59900 and p.z < 60200, True); yield from foto('i22_%s_dentro' % n)
        o = g('InP')[1 + i // 10]
        for dx, dy, gi, q in ((0, 0, 0, 'a'), (0, 0, 120, 'b'), (0, 0, 240, 'c')): J.set_actor_location(o + unreal.Vector(dx, dy, 98), False, True); J.get_controller().set_control_rotation(unreal.Rotator(0, -10, gi)); yield .5; yield from foto('i22_%s_%s' % (n, q))
        chama('SaiDeCasa'); yield 1.0; p = J.get_actor_location(); confere17('saiu na porta ' + n, ((p - g('Pe', cs[i])).length() < 200, g('NaCasa')), (True, -1)); yield from foto('i22_%s_fora' % n)
    poe_var('Procurado', 1); chama('EntraCasa', 0); confere17('procurado nao entra', g('NaCasa'), -1); limpa17b()


def moveis22():
    """lugar certo, limite por casa e holograma antes de pagar. Rode depois de casas22"""
    yield from rua17b(); poe_var('CqT', [True] * 12); n0 = len(g('Moveis')); T = [False] * 34; T[0] = T[20] = True; poe_var('ImTem', T); poe_var('Banco', 500000); vai22(0); yield 1
    for id, quantos in ((38, 2), (39, 2), (16, 1)):
        for k in range(quantos):
            b = g('Banco'); chama('Posic', id, True); yield .4; confere17('holograma de %d, ainda sem pagar' % id, (g('PosId'), g('Banco')), (id, b)); yield from foto('m22_%d_%d' % (id, k)); chama('PoeLugar'); yield .3; confere17('pagou e colocou', (g('Banco') < b, g('PosId'), len(g('Moveis')) > n0), (True, 0, True))
        chama('Posic', id, True); confere17('%d: passou do limite' % id, g('PosId'), 0)
    ms = list(g('Moveis')); confere17('todos nesta casa', list(g('MvCasa'))[n0:], [4] * 5); yield from foto('m22_media_cheia'); chama('SaiDeCasa'); yield .5; vai22(20); yield 1; confere17('os moveis da outra casa nao aparecem', all(m.get_editor_property('hidden') for m in ms[n0:]), True)
    b = g('Banco'); chama('Posic', 39, True); a = g('PosK'); chama('OutroLugar'); confere17('R troca o lugar', a != g('PosK'), True); chama('SoltaFan'); confere17('cancelou sem pagar', (g('Banco'), g('PosId')), (b, 0)); chama('SaiDeCasa'); yield .5
    poe_var('ImTem', [False] * 34); poe_var('Casas', [True, False, False, False]); poe_var('MvCasa', [0, 0]); poe_var('MvId', [38, 39]); confere17('casa antiga cheia: a loja nao vende', chama('SemLugar', 38), True); poe_var('MvId', [16, 16]); confere17('casa antiga vazia: vende', chama('SemLugar', 38), False)
    diz('ATENCAO: as listas de moveis foram trocadas; recomece o jogo antes do proximo teste')


def garagem40():
    """cada carro comprado fica em uma casa so; cada carro com o seu porta-malas; tudo volta do jogo salvo"""
    yield from rua17b(); cs = ims22(); meus = {g('Numero', c): c for c in todos(CAR) if g('Origem', c) == 2}; T = [False] * 34; T[10] = T[3] = True
    for v in ('CarroMeu', 'Carro2'): poe_var(v, 0)
    poe_var('CarX', [0, 0]); poe_var('CarLar', [0] * 8); poe_var('Casas', [True, False, False, False]); poe_var('ImTem', T)
    def onde(c): return min((((c.get_actor_location() - g('Vg1', h)).length()), i) for i, h in enumerate(cs))
    def vivos(): return sorted(n for n, c in meus.items() if g('Modo', c) == 4)
    J.set_actor_location(g('Pe', cs[10]) + unreal.Vector(0, 0, 100), False, True); yield .3
    chama('NovoCarro', 1); yield .3; p0 = meus[1].get_actor_location(); confere17('carro na casa em que comprou', (onde(meus[1])[1], onde(meus[1])[0] < 50, vivos()), (10, True, [1])); yield from foto('g40_casa10')
    for i in (3, 10, 3):
        J.set_actor_location(g('Pe', cs[i]) + unreal.Vector(0, 0, 100), False, True); yield .3; chama('PoeMeuCarro'); yield .2; confere17('perto da casa %d o carro nao muda' % i, (meus[1].get_actor_location() - p0).length() < 30, True)
        vai22(i); yield .8; confere17('garagem por dentro da casa %d' % i, len(g('Gar')), 1 if i == 10 else 0); yield from foto('g40_dentro%d' % i); chama('SaiDeCasa'); yield .5
    T[20] = T[31] = True; poe_var('ImTem', T); J.set_actor_location(g('Pe', cs[20]) + unreal.Vector(0, 0, 100), False, True); chama('PoeMeuCarro'); yield .3; confere17('comprar outra casa nao leva o carro', (meus[1].get_actor_location() - p0).length() < 30, True)
    chama('NovoCarro', 2); chama('NovoCarro', 3); yield .4; L = list(g('CarLar')); confere17('tres carros, uma vaga para cada', (vivos(), len({L[1], L[2], L[3]}), L[1]), ([1, 2, 3], 3, 57)); confere17('os dois novos na casa 20', (onde(meus[2])[1], onde(meus[3])[1]), (20, 20))
    for n in (1, 2):
        c = meus[n]; J.set_actor_location(c.get_actor_location() - c.get_actor_forward_vector() * 330 + unreal.Vector(0, 0, 100), False, True); yield .3; poe_var('AlvoCarro', c); chama('UsaBau'); yield .9; confere17('abriu o porta-malas %d' % n, (g('MalaAb'), g('BauCarro') == c, list(g('BauNome'))), (True, True, [])); poe_var('BauNome', ['Coisa %d' % n]); poe_var('BauValor', [100 * n]); yield from foto('g40_mala%d' % n); chama('MudaTela', 1); chama('FechaMala'); yield .5
    poe_var('AlvoCarro', meus[1]); chama('UsaBau'); yield .5; confere17('cada carro guarda o seu', (list(g('BauNome')), list(g('MalaN', meus[2]))), (['Coisa 1'], ['Coisa 2'])); chama('MudaTela', 1); chama('FechaMala'); yield .4
    chama('Leva', g('Vg1', cs[3]), g('VgG', cs[3]), o=meus[1]); yield .2; chama('SalvaJogo', False); yield .4; confere17('guardou em outra casa: mora la', g('CarLar')[1], 29)
    poe_var('CarLar', [0] * 8); poe_var('BauNome', []); poe_var('BauValor', [])
    for c in meus.values(): chama('LimpaMala', o=c); chama('Guarda', o=c)
    print('MAPA carrega por cima'); chama('CarregaJogo'); yield 1; confere17('voltou do jogo salvo', (vivos(), onde(meus[1])[1], onde(meus[2])[1], onde(meus[3])[1]), ([1, 2, 3], 3, 20, 20))
    b = g('BauCarro'); v = {n: (list(g('BauNome')) if c == b else list(g('MalaN', c))) for n, c in meus.items()}; confere17('porta-malas voltaram', (v[1], v[2], v[3]), (['Coisa 1'], ['Coisa 2'], []))


def garagem22():
    """o carro na frente entra junto; na elite entram dois; dirigir de dentro volta para a rua; segundo carro"""
    yield from rua17b(); T = [False] * 34; T[10] = T[20] = True; poe_var('ImTem', T); cs = ims22(); meus = sorted([c for c in todos(CAR) if g('Origem', c) == 2], key=lambda c: g('Numero', c)); poe_var('CarroMeu', 0); poe_var('Carro2', 0); chama('NovoCarro', 1); chama('NovoCarro', 2); confere17('dois carros com casa de elite', (g('CarroMeu'), g('Carro2')), (2, 1))
    for i, n in ((10, 1), (20, 2)):
        J.set_actor_location(g('Pe', cs[i]) + unreal.Vector(0, 0, 100), False, True)
        for k, q in enumerate(meus[:n]): chama('Leva', g('Vg%d' % (k + 1), cs[i]), g('VgG', cs[i]), o=q); poe17b(q, 'Modo', 4)
        yield .5; yield from foto('g22_frente%d' % i); vai22(i); yield 1; confere17('carros na garagem', len(g('Gar')), n); yield from foto('g22_dentro%d' % i)
        chama('CenaEntrar', meus[0], False); yield 1; confere17('saiu dirigindo', (g('NaCasa'), g('Dirigindo'), (meus[0].get_actor_location() - g('Vg1', cs[i])).length() < 400), (-1, True, True)); yield from foto('g22_saiu%d' % i); chama('SaiCarro'); yield .5
    chama('PerdeCarro', g('CarroMeu')); confere17('perdeu um, fica o outro', (g('CarroMeu') > 0, g('Carro2')), (True, 0))


def salvo22():
    """salva dentro da casa nova e carrega: volta para dentro, com tudo"""
    yield from rua17b(); T = [False] * 34; T[20] = True; poe_var('ImTem', T); poe_var('NgNv', [1, 0, 2, 0]); poe_var('NgCx', [500, 0, 900, 0]); poe_var('PinC', [-1, 3, -1, -1, -1, -1, -1]); poe_var('MotC', [0, 2, 0, 0, 0, 0, 0]); vai22(20); yield .5; chama('SalvaJogo', False); yield .5
    poe_var('ImTem', [False] * 34); poe_var('NgNv', [0] * 4); poe_var('NgCx', [0] * 4); poe_var('PinC', [-1] * 7); poe_var('MotC', [0] * 7); chama('SaiDeCasa'); yield .5
    print('MAPA carrega por cima para conferir as listas; os moveis aparecem repetidos ate recomecar'); chama('CarregaJogo'); yield 1; confere17('voltou', (g('NaCasa'), g('ImTem')[20], list(g('NgNv')), list(g('NgCx')), list(g('PinC')), list(g('MotC'))), (20, True, [1, 0, 2, 0], [500, 0, 900, 0], [-1, 3, -1, -1, -1, -1, -1], [0, 2, 0, 0, 0, 0, 0])); yield from foto('s22_volta'); chama('SaiDeCasa')


def negocios22():
    """compra, rende na virada, melhora, multa, busca do caixa; pintura e motor"""
    yield from rua17b(); poe_var('NgNv', [0] * 4); poe_var('NgCx', [0] * 4); poe_var('NgMu', [0] * 4); poe_var('Dinheiro', 0); poe_var('Banco', 5000000); poe_var('Loja', 21); chama('PoeAba', 3); chama('MudaTela', 12); yield .5; yield from foto('n22_site'); chama('CompraNg', 0); confere17('comprou o lava-jato', (g('NgNv')[0], g('Banco')), (1, 4820000)); chama('MudaTela', 1)
    for _ in range(4): poe_var('NgMu', [0] * 4); chama('ViraNg')
    confere17('caixa guarda ate 3 dias', g('NgCx')[0], 90000)
    for c in coisas8(34): J.set_actor_location(g('Centro', c) + unreal.Vector(150, 0, 0), False, True); yield .5; yield from foto('n22_totem%d' % g('Imovel', c))
    poe_var('NgI', 0); poe_var('NgMu', [45000, 0, 0, 0]); poe_var('Loja', 28); chama('MudaTela', 5); yield .5; yield from foto('n22_menu'); chama('FazNg', 2); confere17('pagou a multa', g('NgMu')[0], 0); chama('FazNg', 0); confere17('pegou o caixa', (g('Dinheiro'), g('NgCx')[0]), (90000, 0)); chama('FazNg', 1); confere17('melhorou', g('NgNv')[0], 2)
    poe_var('NgNv', [3, 0, 0, 0]); b = g('Banco'); chama('ViraNg'); confere17('nivel 3 deposita', g('Banco') - b, 60000); chama('MudaTela', 1); poe_var('NgNv', [0] * 4)
    q = [c for c in todos(CAR) if g('Origem', c) == 2][0]; o = coisas8(35)[0]; J.set_actor_location(g('Centro', o) + unreal.Vector(150, 0, 0), False, True); chama('Leva', J.get_actor_location() + unreal.Vector(400, 300, -90), 0.0, o=q); poe17b(q, 'Modo', 4); poe_var('UltC', q); poe_var('TemUC', True); chama('AchaOfi'); k = g('OfN'); poe_var('Loja', 29); chama('MudaTela', 5); yield .5; yield from foto('n22_oficina'); chama('FazOfi', 8); chama('FazOfi', 10); confere17('pintou e pos motor', (g('PinC')[k], g('MotC')[k], g('MotorN', q)), (8, 1, 1)); chama('MudaTela', 1); yield .5; yield from foto('n22_pintado')


def golpe22():
    """o golpe da joalheria do comeco ao fim, colecao e conquista"""
    yield from rua17b(); poe_var('Rep', 100000); yield 1; poe_var('GoK', -1); poe_var('GoFez', [0] * 3); poe_var('Loja', 21); chama('PoeAba', 4); chama('MudaTela', 12); yield .5; yield from foto('l22_site'); chama('GoComeca', 2); confere17('comecou e marcou', (g('GoK'), g('GoE'), g('TemMarca')), (2, 0, True)); chama('MudaTela', 1); p = g('GoPos')
    J.set_actor_location(p + unreal.Vector(0, 0, 150), False, True); poe_var('GoT', 19.0); poe_var('Qtd', [0] * len(g('Qtd'))); yield 2; confere17('observou', g('GoE'), 1); yield from foto('l22_etapa'); q = list(g('Qtd')); q[24] = 1; poe_var('Qtd', q); yield 1; confere17('ferramenta', g('GoE'), 2)
    c = [c for c in todos(CAR) if g('Origem', c) == 2][0]; chama('Leva', p + unreal.Vector(800, 0, 50), 0.0, o=c); poe17b(c, 'Modo', 4); poe_var('UltC', c); poe_var('TemUC', True); yield 1; confere17('carro de fuga', g('GoE'), 3); poe_var('GoV', 4000); yield 1; confere17('roubou o bastante', g('GoE'), 4); b = g('Banco'); J.set_actor_location(p + unreal.Vector(9000, 0, 300), False, True); poe_var('Modo', False); poe_var('Procurado', 0); yield 1.2; confere17('golpe completo', (g('GoK'), g('GoFez')[2], g('Banco') - b >= 40000), (-1, 1, True)); yield from foto('l22_fim')
    poe_var('ColT', [False] * 12)
    for n in ('Documentos valiosos', 'Moedas', 'Perfume', 'Mala'): chama('ColAcha', n)
    confere17('colecao reliquias', chama('ColFeita', 2), True); yield 7; diz('conquistas', list(g('CqT')), 'ESPERADO Grande golpe e Colecionador ligados')


def mira37():
    """agachado com cada arma: as duas maos na arma, nao levanta ao mirar, anda de frente e de lado; e os bracos quietos sem arma"""
    yield from comeca(False, None, True); quieto17(); vai(chao(650, 136)); yield 1; PC.set_control_rotation(unreal.Rotator(0, -4, 0)); yield from aperta('C'); yield 1; M_ = J.mesh; CS = unreal.RelativeTransformSpace.RTS_COMPONENT; em = lambda b: M_.get_socket_transform(b, CS).translation; alt = lambda: em('Bip01-Head').z
    def junta(t, f=None):
        t0 = time.time(); r = []
        while time.time() - t0 < t: r.append([em('Bip01-L-Hand'), em('Bip01-R-Hand'), alt(), em('Bip01-L-Toe0').z, em('Bip01-R-Toe0').z]); yield 0
        return r
    def lado(nome):
        q = J.get_actor_location(); fr = J.get_actor_forward_vector(); ld = J.get_actor_right_vector(); yield from foto(nome + '_cam')
        for n_, d in (('lado', ld * -190 + fr * 30), ('frente', fr * 200 + ld * 60)): v_ = foto_de(q + d + V0(0, 0, 10), q - V0(0, 0, 25)); yield .15; yield from foto(nome + '_' + n_); v_()
    segue(0); yield .8; r = yield from junta(2.0); a = [[max(p[i].to_tuple()[k] for p in r) - min(p[i].to_tuple()[k] for p in r) for k in range(3)] for i in (0, 1)]; diz('andando sem arma: quanto cada mao mexe (lado, frente, altura)', [[round(v, 1) for v in x] for x in a]); confere17('bracos quietos', max(max(x[:2]) for x in a) < 14, True); yield from lado('v37_semarma'); segue(); yield .5
    chama('BotaMascara', True); yield 3
    if not g('Agachado'): yield from aperta('C'); yield .5
    for n, nm, quer in ((1, 'pistola', 11.3), (2, 'escopeta', 0), (4, 'fuzil', 21.6)):
        vai(chao(650, 136)); PC.set_control_rotation(unreal.Rotator(0, -4, 0)); yield from pega_arma(n); yield 1.2; confere17(nm + ' agachado', (g('Arma'), g('Agachado'), g('AnimNado')), (n, True, 20 + 3 * n)); h0 = alt(); d = (em('Bip01-L-Hand') - em('Bip01-R-Hand')).length(); diz(nm, 'maos a %.1f cm' % d, 'cabeca', round(h0)); confere17('maos juntas na arma', d < 48, True); yield from lado('v37_%s_solta' % nm)
        baixa('DIR'); yield 1.5; h1 = alt(); d = (em('Bip01-L-Hand') - em('Bip01-R-Hand')).length(); diz('mirando: cabeca %.0f' % h1, 'maos %.1f' % d); confere17('nao levanta ao mirar', (g('Mirando'), h1 < 132), (True, True)); yield from lado('v37_%s_mira' % nm)
        for pi in (-35, 30): PC.set_control_rotation(unreal.Rotator(0, pi, 0)); yield .7; yield from foto('v37_%s_%d' % (nm, pi)); confere17('altura da mira', abs(g('AgP') - pi) < 4, True)
        PC.set_control_rotation(unreal.Rotator(0, -4, 0)); yield .4
        for l, no in ((0, 'frente'), (1, 'direita')):
            segue(l); yield .8; r = yield from junta(1.2); confere17('andando ' + no, (g('AgT'), max(p[2] for p in r) < 134), (1 if l == 0 else 2, True)); diz('  altura da ponta dos pes', [round(min(p[i] for p in r), 1) for i in (3, 4)], [round(max(p[i] for p in r), 1) for i in (3, 4)], 'vel', round(J.get_velocity().length())); yield from lado('v37_%s_%s' % (nm, no)); segue(); yield .4
        pe = list(g('Pente')); baixa('Tiro'); yield .25; solta('Tiro'); yield .3; confere17('atira agachado', list(g('Pente'))[n] < pe[n], True); chama('Recarrega'); yield .6; confere17('recarrega agachado', (g('Recarregando'), alt() < 132), (True, True)); t0 = time.time()
        while g('Recarregando') and time.time() - t0 < 12: yield .1
        yield .3; confere17('recarregou', (g('Recarregando'), alt() < 132), (False, True)); solta('DIR'); yield .5
    baixa('DIR'); yield .5; yield from aperta('C'); yield 1; confere17('levantou', (g('Agachado'), alt() > 145), (False, True)); yield from lado('v37_empe'); solta('DIR')


def muro37():
    """pula do lado do muro, com o corpo virado para o lado e a camera para o muro; correndo de lado; e de frente, um pouco longe"""
    yield from comeca(False, None, False); quieto17(); K, cs = condos35(); c = cs[0]; mao = lambda l: J.mesh.get_socket_location('bip01-%s-finger2' % l.lower())
    a_, b_ = chao35(K, c, 34, 26.5), chao35(K, c, 34, 15); d_ = V0(b_.x - a_.x, b_.y - a_.y, 0); d_ = d_ * (1 / d_.length()); r_ = unreal.SystemLibrary.line_trace_single(W, a_ + V0(0, 0, 100), a_ + V0(0, 0, 100) + d_ * 900, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [J], unreal.DrawDebugTrace.NONE, True); face_ = r_.to_tuple()[4] - V0(0, 0, 100); diz('muro a', round((face_ - a_).length()))
    for nome, dist_, giro, anda in (('parado de lado, camera no muro', 62, 90, None), ('parado de lado para o outro lado', 75, -90, None), ('a 45 graus', 65, 45, None), ('correndo para o muro', 330, 0, 0)):
        poe_var('Folego', 100.0); p = face_ - d_ * dist_; vai(p); olha(chao35(K, c, 34, 10) + V0(0, 0, 100)); J.set_actor_rotation(unreal.Rotator(0, 0, PC.get_control_rotation().yaw + giro), True); yield .7
        if anda is not None: segue(anda); baixa('SHIFT'); yield .55
        yield from aperta('Freio'); yield .9; segue(); solta('SHIFT'); confere17(nome, (g('NoMuro'), g('PuloF')), (True, 4))
        if g('NoMuro'):
            top = g('MuTopo'); mp, md = g('MuP'), g('MuD'); r = [(round(mao(l).z - top, 1), round((mao(l).x - mp.x) * md.x + (mao(l).y - mp.y) * md.y - 42, 1)) for l in 'LR']; diz('  dedos (altura, face)', r); confere17('  maos no canto', max(abs(v) for q in r for v in q) < 4, True); q = J.get_actor_location(); v_ = foto_de(q - J.get_actor_forward_vector() * 260 + J.get_actor_right_vector() * 160 + V0(0, 0, 90), q + V0(0, 0, 60)); yield .2; yield from foto('v37_muro_%d' % giro); v_(); yield from aperta('Freio'); yield 4.2; confere17('  passou', g('NoMuro'), False)
    vai(chao(710, 132)); yield 1; yield from aperta('Freio'); yield .3; confere17('no meio do nada pula normal', (g('NoMuro'), g('PuloF')), (False, 2)); yield 1


def bolsa37():
    """bolsas novas nas costas, cor escolhida no provador e na internet, trocar a cor da que ja tem, e jogo salvo"""
    yield from comeca(False, None, False); quieto17(); poe_var('Dinheiro', 20000); poe_var('Mochila', 15); chama('PoeMoch'); c = [c for c in todos(COI) if g('Tipo', c) == 5 and g('Loja', c) == 30][0]; Co = g('Costas'); mat = lambda: (Co.static_mesh.get_name(), Co.get_material(0).get_name())
    def abre(): vai(c.get_actor_location() + c.get_actor_right_vector() * 40, 100); yield 1; yield from aperta('E', .1); yield 1
    def costas(nome):
        vai(chao(650, 136)); yield 1; q = J.get_actor_location(); f, r = J.get_actor_forward_vector(), J.get_actor_right_vector()
        for n_, d in (('tras', f * -190 + r * 50), ('frente', f * 190 + r * 50), ('lado', r * 190)): v_ = foto_de(q + d + V0(0, 0, 45), q + V0(0, 0, 25)); yield .2; yield from foto('v37_%s_%s' % (nome, n_)); v_()
    diz('pequena', mat()); yield from abre(); yield from _pv34(30 + 109 * 4 + 50, 130); yield from _pv34(300, 184 + 30); confere17('media escolhida', (g('MocP'), mat()), (21, ('SM_mochila_m', 'M_bolsa_0'))); yield from foto('v37_prova_media'); tot = g('ProvaT')
    yield from _pv34(42 + 168 + 39 * 3 + 17, 204 + 148 + 20); confere17('cor vermelha', (g('CorP'), mat()), (3, ('SM_mochila_m', 'M_bolsa_3'))); yield from foto('v37_prova_cor'); yield from _pv34(295, 784); yield .6; confere17('comprou a media', (g('Mochila'), g('MochCor'), mat(), g('Dinheiro')), (25, 3, ('SM_mochila_m', 'M_bolsa_3'), 20000 - tot)); yield from costas('media')
    yield from abre(); yield from _pv34(30 + 109 * 4 + 50, 130); yield from _pv34(42 + 168 + 39 * 2 + 17, 204 + 148 + 20); confere17('so trocar a cor', (g('MocP'), g('ProvaT')), (0, 80)); yield from _pv34(295, 784); yield .6; confere17('cor nova', (g('Mochila'), g('MochCor'), mat()), (25, 2, ('SM_mochila_m', 'M_bolsa_2')))
    yield from abre(); yield from _pv34(30 + 109 * 4 + 50, 130); yield from _pv34(300, 184 + 74 + 30); yield from _pv34(42 + 168 + 39 * 1 + 17, 204 + 148 + 20); yield from foto('v37_prova_grande'); yield from _pv34(480, 784); yield .5; confere17('saiu sem comprar', (g('Mochila'), g('MochCor'), mat()), (25, 2, ('SM_mochila_m', 'M_bolsa_2')))
    poe_var('Net', True); poe_var('Banco', 20000); poe_var('Loja', 21); chama('MudaTela', 5); yield .5; i = list(g('LjFoto')).index(22); chama('Escolhe5', i); yield .3; yield from foto('v37_internet'); chama('ProvaCor', 1); yield .2; chama('Clica', i); yield .6; chama('MudaTela', 1); yield .4; confere17('grande azul pela internet', (g('Mochila'), g('MochCor'), mat()), (45, 1, ('SM_mochila_g', 'M_bolsa_1'))); poe_var('Net', False); yield from costas('grande')
    yield from aperta('C'); yield 1; yield from costas('agachado'); yield from aperta('C'); chama('SalvaJogo', True); yield .5; poe_var('MochCor', 5); poe_var('Mochila', 15); chama('PoeMoch'); chama('CarregaJogo'); yield 1.5; confere17('salvou a cor', (g('Mochila'), g('MochCor'), mat()), (45, 1, ('SM_mochila_g', 'M_bolsa_1')))


def porta37():
    """uma porta so por comodo nos fundos das lojas, no banco e no museu; entra andando no estoque"""
    yield from comeca(False, None, False); quieto17(); ps = [d for d in todos(COI) if g('Tipo', d) in (2, 48)]; nome = lambda d: d.get_actor_label() if hasattr(d, 'get_actor_label') else d.get_name(); diz('portas', len(ps), 'copa', [nome(d) for d in ps if 'copa' in nome(d).lower()]); perto_ = []
    for i, a in enumerate(ps):
        for b in ps[i + 1:]:
            p, q = a.get_actor_location(), b.get_actor_location(); d = (p - q).length(); ya, yb = a.get_actor_rotation().yaw, b.get_actor_rotation().yaw
            if 150 < d < 330 and abs(p.z - q.z) < 60: fx = math.degrees(math.atan2(q.y - p.y, q.x - p.x)); perto_.append((nome(a), nome(b), round(d)))
    diz('portas a menos de 3,3 m uma da outra', perto_[:12], len(perto_)); es = [d for d in ps if 'estoque' in nome(d).lower()]; diz('estoques', len(es))
    ab = []; tr_ = lambda p, q, ig: unreal.SystemLibrary.sphere_trace_single(W, p, q, 12.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J] + ig, unreal.DrawDebugTrace.NONE, True)
    for d in es:
        T = d.get_actor_transform(); at = lambda x, y, z: unreal.MathLibrary.transform_location(T, V0(x, y, z)); ab.append((tr_(at(290, 60, 150), at(290, -60, 150), ps) is not None, tr_(at(50, 60, 150), at(50, -60, 150), ps) is None))
    confere17('vao da copa fechado', sum(x[0] for x in ab), 41); confere17('porta do estoque aberta para passar', sum(x[1] for x in ab), 41)
    for n_, d in enumerate(es[:2]):
        T = d.get_actor_transform(); at = lambda x, y, z: unreal.MathLibrary.transform_location(T, V0(x, y, z)); c = g('Centro', d)
        for s_ in (-1, 1): v_ = foto_de(at(160, s_ * 330, 190), at(160, 0, 100)); yield .5; yield from foto('v37_porta%d_%d' % (n_, s_)); v_()


def livre37(c):      # quanto de caminho livre ha na frente e na diagonal direita
    a = c.get_actor_location() + V0(0, 0, 90); f, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); s = 9000
    for d in (f, f * .9 + r * .4, f * .7 + r * .7, f * .3 + r * .95):
        q = unreal.SystemLibrary.line_trace_single(W, a, a + d * 9000, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [c, J], unreal.DrawDebugTrace.NONE, True); s = min(s, (q.to_tuple()[4] - a).length() if q else 9000)
    return s


def braco37():
    """mao esquerda agachado andando: quadro a quadro no jogo"""
    yield from comeca(False, None, False); quieto17(); vai(chao(650, 136)); yield 1; PC.set_control_rotation(unreal.Rotator(0, -4, 0)); CS = unreal.RelativeTransformSpace.RTS_COMPONENT; M_ = J.mesh
    diz('malhas', [(m.get_name(), m.get_skeletal_mesh_asset() and m.get_skeletal_mesh_asset().get_name()) for m in J.get_components_by_class(unreal.SkeletalMeshComponent)])
    yield from aperta('C'); yield 1; segue(0); yield 1
    for k in range(26): diz('t %.2f' % M_.get_position(), {b[6:]: [round(v) for v in M_.get_socket_transform(b, CS).translation.to_tuple()] for b in ('Bip01-L-Clavicle', 'Bip01-L-UpperArm', 'Bip01-L-Forearm', 'Bip01-L-Hand', 'Bip01-R-Hand')}, M_.get_play_rate()); yield .03
    a = unreal.load_asset('/Game/Roubo/Anim/V6/A6_agacha_anda'); q0 = None; ok = []
    for k in range(26): q = unreal.AnimationLibrary.get_bone_pose_for_frame(a, 'Bip01-L-UpperArm', k, False).rotation; ok.append([round(v, 2) for v in (q.x, q.y, q.z, q.w)])
    diz('braco no arquivo', ok[::3]); segue()


def arma39():
    """as maos na arma bem de perto, em pe e agachado, solta e mirando; e onde ficam os dedos em relacao a arma"""
    yield from comeca(False, None, True); quieto17(); vai(chao(650, 136)); yield 1; chama('BotaMascara', True); yield 3; M_ = J.mesh; ML = unreal.MathLibrary
    for n, nm in ((1, 'pistola'), (2, 'escopeta'), (4, 'fuzil')):
        PC.set_control_rotation(unreal.Rotator(0, -4, 0)); yield from pega_arma(n); yield 1.2
        for ag in ((0, 1) if n == 1 else (1,)):
            if bool(g('Agachado')) != bool(ag): yield from aperta('C'); yield 1
            for mi in (0, 1):
                if mi: baixa('DIR'); yield 1.5
                MA = g('MalhaArma'); T = MA.get_world_transform(); na = lambda b: tuple(round(v, 1) for v in ML.inverse_transform_location(T, M_.get_socket_transform(b).translation).to_tuple()); diz(nm, 'ag' if ag else 'pe', 'mira' if mi else 'solta', {b: na('Bip01-' + b) for b in ('R-Hand', 'R-Finger0', 'R-Finger01', 'R-Finger1', 'R-Finger11', 'R-Finger2', 'R-Finger21', 'R-Finger3', 'R-Finger4', 'L-Hand', 'L-Finger0', 'L-Finger1', 'L-Finger11', 'L-Finger2', 'L-Finger4')})
                h = M_.get_socket_transform('Bip01-R-Hand').translation; fr = J.get_actor_forward_vector(); ld = J.get_actor_right_vector(); c = h + fr * 8
                for k, d in (('d', ld * 62 + fr * 22), ('e', ld * -62 + fr * 22)) + ((('c', ld * 12 + V0(0, 0, 62) - fr * 20),) if n == 1 else ()): v_ = foto_de(c + d, c); yield .15; yield from foto('a39_%d%d%d_%s' % (n, ag, mi, k)); v_()
                if mi: solta('DIR'); yield .8


def bancos39():
    """cada carro com as portas da frente abertas: da para ver os bancos? inteiro e batido"""
    yield from comeca(True); quieto17(); vai(chao(650, 136)); yield 1; ms = list(g('Moldes')); base = chao(650, 136); diz('moldes', [g('Modelo', m) for m in ms])
    for m in ms:
        n = g('Modelo', m); tr = m.get_actor_transform(); chama('Estaciona', unreal.Transform(base + V0(600, 0, 60), unreal.Rotator(0, 0, 200), V0(1, 1, 1)), o=m); yield .4; chama('Porta', 0, True, o=m); chama('Porta', 1, True, o=m); yield .8; c = m.get_actor_location(); fr, ld = m.get_actor_forward_vector(), m.get_actor_right_vector()
        v_ = foto_de(c - ld * 330 + fr * 130 + V0(0, 0, 190), c + V0(0, 0, 70)); yield .4; yield from foto('b39_%s' % n); v_(); v_ = foto_de(c + fr * 430 - ld * 60 + V0(0, 0, 210), c + V0(0, 0, 80)); yield .3; yield from foto('b39_%s_f' % n); v_()
        m.set_actor_location(tr.translation + V0(0, 0, -9000), False, True); yield .1

def punho39():
    """experimenta o encaixe da pistola: anda com ela para o lado, para a frente e para cima em relacao a mao"""
    yield from comeca(False, None, True); quieto17(); vai(chao(650, 136)); yield 4; chama('BotaMascara', True); yield 3; PC.set_control_rotation(unreal.Rotator(0, -4, 0)); M_ = J.mesh; ML = unreal.MathLibrary; yield from pega_arma(1); yield 1.2; yield from aperta('C'); yield 1.2
    MA = g('MalhaArma'); r0 = V0(*MA.get_editor_property('relative_location').to_tuple()); q = MA.get_editor_property('relative_rotation'); diz('base', r0, q)
    for n, (x, y, z) in enumerate(((2.2, 0, 0), (3, 0, 0), (3.8, 0, 0), (3, -1.2, 0), (3, 1.2, 0), (3, 0, 1))):
        d = ML.greater_greater_vector_rotator(V0(x, y, z), q); MA.set_relative_location(r0 + d, False, True); diz(n, (x, y, z), 'pos', [round(v, 2) for v in (r0 + d).to_tuple()]); yield .1
        h = M_.get_socket_transform('Bip01-R-Hand').translation; fr = J.get_actor_forward_vector(); ld = J.get_actor_right_vector(); c = h + fr * 8
        for k, d in (('d', ld * 44 + fr * 14), ('e', ld * -44 + fr * 14), ('c', ld * 8 + V0(0, 0, 46) - fr * 14)): v_ = foto_de(c + d, c); yield .15; yield from foto('p39_%d_%s' % (n, k)); v_()


def coisa39():
    """arma repetida, sucata so no lixo, mercadoria sorteada, cardapio e os containers verdes"""
    yield from comeca(True, 1, True); quieto17(); poe_var('Mochila', 45); poe_var('ItNome', []); poe_var('ItValor', []); chama('Conta'); q0 = list(g('SucQt'))
    for nome, item in (('Pistola sem munição', 'Pistola'), ('Escopeta sem munição', 'Escopeta'), ('Fuzil sem munição', 'Fuzil')): chama('Guarda', nome, 0); yield .1; diz(nome, list(g('ItNome')), g('Aviso')); confere17('levou ' + item, item in [str(x) for x in g('ItNome')], True)
    yield from aperta('TAB'); yield 1; yield from foto('c39_mochila'); yield from aperta('TAB'); yield .4; n = len(g('ItNome')); poe_var('Mochila', 15); chama('Conta'); r = chama('Guarda', 'Escopeta sem munição', 0); confere17('sem espaco nao leva', (len(g('ItNome')), 'Não cabe' in str(g('Aviso'))), (n, True)); poe_var('Mochila', 45); chama('Conta')
    al = next(c for c in coisas8(1) if g('Estado', c) == 0); po = next(c for c in coisas8(2) if g('Trancada', c) and g('Reforco', c) == 0); co = next(c for c in coisas8(3) if g('Ativo', c))
    for c, ac, nm in ((al, 1, 'alarme'), (po, 2, 'porta'), (co, 3, 'cofre')): poe_var('AlvoCoisa', c); poe_var('Ferr', 0); poe_var('Acao', ac); chama('Muda', 0, 1); chama('Conclui'); yield .2; poe_var('Acao', 0); confere17('sem sucata: ' + nm, list(g('SucQt')), q0)
    chama('MudaTela', 1); yield .3; lx = coisas8(4); ve = [c for c in lx if 'Dumpster' in malha_de(c)]; diz('lixeiras', len(lx), 'verdes', len(ve)); confere17('tem containers verdes', len(ve) >= 20, True); ach = 0
    for c in lx[:30]: poe_var('AlvoCoisa', c); chama('AchaLixo'); ach += list(g('SucQt')) != q0; q0 = list(g('SucQt'))
    diz('de 30 lixeiras, com sucata', ach, q0); confere17('sucata no lixo', ach > 5, True)
    s = [c for c in coisas8(0) if g('Sorte', c)]; diz('mercadoria sorteada', len(s)); confere17('marcadas', len(s) > 400, True); f = lambda: [(str(g('Nome', c)), g('Ativo', c)) for c in s]; a = f(); mu = g('Mundo'); vz = sum(not x[1] for x in a); diz('vazios', vz, 'de', len(a)); confere17('uns 25 por cento vazios', .15 < vz / len(a) < .36, True); ou = [c for c in coisas8(0) if not g('Sorte', c)]; ou0 = [str(g('Nome', c)) for c in ou]
    mu.set_editor_property('DiaS', g('DiaS', mu) + 1); chama('Confere', o=mu); yield .3; b = f(); m_ = sum(x != y for x, y in zip(a, b)); diz('mudaram de um dia para o outro', m_); confere17('outro dia, outras coisas', m_ > .6 * len(s), True); confere17('o resto nao muda', [str(g('Nome', c)) for c in ou], ou0); vals = [g('Valor', c) for c in s]; diz('valor medio', sum(vals) // len(vals), min(vals), max(vals))
    poe_var('Net', False); poe_var('Loja', 5); chama('MudaTela', 5); yield .8; nm = [str(x) for x in g('LjNome')]; diz(nm); confere17('misto quente', ('Misto quente' in nm, 'Sanduíche' in nm), (True, False)); poe_var('LjSel', nm.index('Pizza')); yield .3; yield from foto('c39_pizza'); poe_var('LjSel', nm.index('Misto quente')); yield .3; yield from foto('c39_misto'); chama('MudaTela', 1); yield .4
    if 1: pass
    for k, c in enumerate(ve[:3]):
        p = c.get_actor_location(); fr = c.get_actor_forward_vector(); ld = c.get_actor_right_vector(); az = sorted((x for x in lx if x not in ve), key=lambda x: dist(x, c))[:2]; m = (p + az[0].get_actor_location() + az[1].get_actor_location()) / 3; vai(p + fr * 230, 110); yield 1.2; v_ = foto_de(m + fr * 330 + ld * 260 + V0(0, 0, 210), m + V0(0, 0, 60)); yield .6; yield from foto('c39_beco%d' % k); v_()
        if k == 0: olha(p, -12); yield .6; estado('verde'); yield from aperta('E'); yield 1; confere17('esconde no verde', g('Escondido'), True); yield from foto('c39_escondido'); yield from aperta('E'); yield 1; confere17('sai', g('Escondido'), False); diz('saiu a', round(dist(c), 2))
    for k, c in enumerate([c for c in s if g('Ativo', c)][:400:130]): p = g('Centro', c); vai(p, 60); yield .8; olha(p, -25); yield .5; yield from foto('c39_sala%d' % k)


def sorteio39():
    """de perto: cada mercadoria sorteada no lugar dela, e as lixeiras de varios becos"""
    yield from comeca(True, 1, True); quieto17(); s = [c for c in coisas8(0) if g('Sorte', c) and g('Ativo', c)]; vi = {}
    for c in s: vi.setdefault((g('Sorte', c), str(g('Nome', c))), c)
    az = [c for c in coisas8(4) if g('LixVira', c)]; diz('azuis', len(az), 'giros', sorted({round(next(q for q in c.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha').get_editor_property('relative_rotation').yaw) for c in az}))
    for k, c in enumerate((az[0], az[30], az[61])): p = c.get_actor_location(); fr = c.get_actor_forward_vector(); ld = c.get_actor_right_vector(); vai(p + fr * 230, 110); yield 1; v_ = foto_de(p + fr * 420 + ld * 260 + V0(0, 0, 200), p + V0(0, 0, 60)); yield .4; yield from foto('s39_lixo%d' % k); v_()
    for k, ((so, n), c) in enumerate(sorted(vi.items(), key=lambda x: x[0])):
        p = g('Centro', c); q = c.get_actor_location() + V0(0, 0, 8); mm = next(x for x in c.get_components_by_class(unreal.StaticMeshComponent) if x.get_name() == 'Malha'); e = unreal.SystemLibrary.get_component_bounds(mm)[1]; vai(q, 190); yield .5; d = c.get_actor_forward_vector(); d.z = 0; d = d.normal(); ds = [x for x in (d, d * -1, c.get_actor_right_vector(), c.get_actor_right_vector() * -1) if not unreal.SystemLibrary.line_trace_single(J, q + V0(0, 0, 14), q + x * 75 + V0(0, 0, 50), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [c, J], unreal.DrawDebugTrace.NONE, True)] or [d]; d = ds[0]; v_ = foto_de(q + d * 70 + V0(0, 0, 46), q); yield .2; yield from foto('s39_%02d' % k); v_(); diz(k, so, n, g('Valor', c), 'ao centro %.0f' % (q - p).length(), 'meio tamanho', [round(v) for v in e.to_tuple()])


def malha39():
    yield from comeca(True, 1, True); mm = lambda c: next(q for q in c.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); s = [c for c in coisas8(0) if g('Sorte', c)][:6]; az = [c for c in coisas8(4) if g('LixVira', c)][:2]; ve = [c for c in coisas8(4) if not g('LixVira', c)][:1]
    for c in s + az + ve: m = mm(c); diz(g('Nome', c), 'sorte', g('Sorte', c), 'k', g('SoK', c), 'malhas', len(g('SoMalha', c)), [x and x.get_name() for x in list(g('SoMalha', c))[:3]], 'malha', m.static_mesh and m.static_mesh.get_name(), 'mob', str(m.get_editor_property('mobility')), 'rel', m.get_editor_property('relative_rotation').to_tuple(), 'raiz', c.root_component.get_name(), 'yaw', round(c.get_actor_rotation().yaw), 'SoYaw', round(g('SoYaw', c)), 'vis', m.is_visible(), 'esc', c.get_actor_scale3d().x); yield 0
    m = mm(az[0]); diz('vira na mao', m.set_relative_rotation(unreal.Rotator(0, 0, 180), False, True), m.get_editor_property('relative_rotation').yaw)


def trava39():
    """repete a largada de curva37 e diz em que o carro encosta"""
    yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'mazda3'); q = max([c_ for c_ in todos(CAR) if g('Modo', c_) == 0 and not g('Policia', c_) and not g('Origem', c_)], key=livre37); tr = q.get_actor_transform(); diz('vaga', tr.translation.to_tuple(), 'de', g('Modelo', q), 'livre', livre37(q)); q.set_actor_location(tr.translation + V0(0, 0, -5000), False, True); chama('Guarda', o=q); quieto17(); T_ = [unreal.ObjectTypeQuery.cast(i) for i in range(6)]
    def quem(r):
        h = unreal.SystemLibrary.box_trace_multi(J, c.get_actor_location() + V0(0, 0, 80), c.get_actor_location() + V0(0, 0, 81), V0(260, 110, 55), c.get_actor_rotation(), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [c], unreal.DrawDebugTrace.NONE, True) or []
        k = unreal.SystemLibrary.box_overlap_actors(J, c.get_actor_location() + V0(0, 0, 80), V0(300, 300, 70), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY3], None, [c]) or []
        diz(r, 'pos', [round(x) for x in c.get_actor_location().to_tuple()], 'yaw', round(c.get_actor_rotation().yaw), 'vel', round(g('Vel', c)), 'bateu', g('Bateu', c), 'modo', g('Modo', c), 'encosta', g('Encosta', c), 'perto', [(a.get_class().get_name(), a.get_name(), [round(x) for x in (a.get_actor_location() - c.get_actor_location()).to_tuple()]) for a in k][:9])
    for n, v in enumerate((417, 833, 1389)):
        chama('Estaciona', tr, o=c); quem('%d posto' % n); chama('EntraCarro', c); yield .6; quem('%d entrou' % n); c.set_editor_property('VidaC', 100.0); baixa('W'); baixa('D'); t0 = time.time()
        while time.time() - t0 < .9: c.set_editor_property('Vel', float(v)); yield 0
        quem('%d virou' % n); n == 1 and (yield from foto('t39_%d' % n)); solta('D'); solta('W'); yield .8; chama('SaiCarro'); yield .3; quem('%d saiu' % n)

def giro39():
    """derrapa? angulo entre a frente do carro e para onde anda, tempo para endireitar, atraso da camera e angulo das rodas"""
    yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'sedan2010'); q = max([c_ for c_ in todos(CAR) if g('Modo', c_) == 0 and not g('Policia', c_) and not g('Origem', c_)], key=livre37); tr = q.get_actor_transform(); q.set_actor_location(tr.translation + V0(0, 0, -5000), False, True); chama('Guarda', o=q); quieto17(); d = lambda a, b: (b - a + 180) % 360 - 180
    for kmh in (30, 50, 80):
        vaga39(c, tr); chama('Estaciona', tr, o=c); chama('EntraCarro', c); yield .6; c.set_editor_property('VidaC', 100.0); v = kmh / .036; baixa('W'); baixa('D'); t0 = time.time(); der, cam, rod = [], [], []; tras = lambda: c.get_actor_location() - c.get_actor_forward_vector() * g('Meio', c); p0 = tras()
        while time.time() - t0 < .9:
            c.set_editor_property('Vel', v); yield 0; p1 = tras(); m = p1 - p0; p0 = p1; y = c.get_actor_rotation().yaw
            if time.time() - t0 > .3 and math.hypot(m.x, m.y) > 3: der.append(abs(d(y, math.degrees(math.atan2(m.y, m.x))))); cam.append(abs(d(PC.get_control_rotation().yaw, y))); rod.append(g('Dobrado', c))
        solta('D'); w = g('GirW', c); t1 = time.time(); tv = 9
        while time.time() - t1 < .7:
            c.set_editor_property('Vel', v); yield 0
            if g('GirW', c) < .08 * w: tv = time.time() - t1; break
        solta('W'); diz(kmh, 'km/h  derrapagem media %.1f maior %.1f' % (sum(der) / max(1, len(der)), max(der or [0])), 'camera atrasa %.1f' % max(cam or [0]), 'rodas %.0f' % max(rod or [0]), 'endireita em %.2f' % tv, 'giro %.0f graus/s' % math.degrees(w), 'bateu', g('Bateu', c)); confere17('nao desliza', (sum(der) / max(1, len(der)) < 4, max(cam or [0]) < 11, tv < .3), (True, True, True)); chama('SaiCarro'); yield .3

def vaga39(c, tr):
    """tira o transito de perto da vaga, para o teste nao por um carro em cima do outro"""
    for x in todos(CAR):
        if x != c and (x.get_actor_location() - tr.translation).length() < 4500: x.set_actor_location(x.get_actor_location() + V0(0, 0, -5000), False, True); x.set_actor_tick_enabled(False)


def giro40():
    """o carro desliza? com 30, 60 e 120 quadros por segundo: quanto a traseira anda de lado, e se o corpo vira tudo o que a curva manda"""
    SL = unreal.SystemLibrary; yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'sedan2010'); q = max([c_ for c_ in todos(CAR) if g('Modo', c_) == 0 and not g('Policia', c_) and not g('Origem', c_)], key=livre37); tr = q.get_actor_transform(); q.set_actor_location(tr.translation + V0(0, 0, -5000), False, True); chama('Guarda', o=q); quieto17(); d = lambda a, b: (b - a + 180) % 360 - 180
    for k in ('r.VSync 0', 't.IdleWhenNotForeground 0', 'r.ScreenPercentage 40'): SL.execute_console_command(W, k)
    for fps in (30, 60, 120):
        SL.execute_console_command(W, 't.MaxFPS %d' % fps)
        for kmh in (35, 60):
            vaga39(c, tr); chama('Estaciona', tr, o=c); chama('EntraCarro', c); yield .6; c.set_editor_property('VidaC', 100.0); v = kmh / .036; baixa('W'); baixa('D'); t0 = time.time(); tras = lambda: c.get_actor_location() - c.get_actor_forward_vector() * g('Meio', c); p0 = tras(); y0 = c.get_actor_rotation().yaw; lado = anda = vira = manda = 0.0; n = 0; cam = []
            while time.time() - t0 < .9:
                c.set_editor_property('Vel', v); yield 0; p1 = tras(); y1 = c.get_actor_rotation().yaw; m = p1 - p0; r = c.get_actor_right_vector()
                if abs(m.x * r.x + m.y * r.y) > 4 and n < 8: diz('   quadro %.2f lado %.1f frente %.1f bateu %s toque ha %.1f s' % (time.time() - t0, m.x * r.x + m.y * r.y, math.hypot(m.x, m.y), g('Bateu', c), SL.get_game_time_in_seconds(W) - g('TocT', c)), 'perto', [x.get_name() for x in (SL.box_overlap_actors(W, c.get_actor_location() + unreal.Vector(0, 0, 100), unreal.Vector(300, 300, 60), [], None, [c, J]) or [])][:5])
                if time.time() - t0 > .25 and SL.get_game_time_in_seconds(W) - g('TocT', c) > .2: lado += m.x * r.x + m.y * r.y; anda += math.hypot(m.x, m.y); vira += d(y0, y1); manda += g('GiroV', c); n += 1; cam.append(d(PC.get_control_rotation().yaw, y1))
                p0, y0 = p1, y1
            solta('D'); solta('W'); a = math.degrees(math.atan2(abs(lado), max(1, anda))); diz('limite', fps, 'quadros', round(n / .65), kmh, 'km/h  traseira de lado %.0f cm em %.0f (%.1f graus)' % (lado, anda, a), 'corpo virou %.0f de %.0f' % (vira, manda), 'camera %.1f a %.1f' % (min(cam or [0]), max(cam or [0])), 'bateu', g('Bateu', c)); confere17('nao escorrega', (a < 1.5, abs(vira - manda) < .06 * abs(manda) + 1), (True, True)); chama('SaiCarro'); yield .3
    SL.execute_console_command(W, 't.MaxFPS 0')


def toca40():
    """na curva devagar, em que o carro encosta: mostra cada quadro em que a traseira anda de lado e o objeto que esta junto"""
    yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'sedan2010'); q = max([c_ for c_ in todos(CAR) if g('Modo', c_) == 0 and not g('Policia', c_) and not g('Origem', c_)], key=livre37); tr = q.get_actor_transform(); q.set_actor_location(tr.translation + V0(0, 0, -5000), False, True); chama('Guarda', o=q); quieto17(); KS = unreal.SystemLibrary
    for te in 'DA':
        for kmh in (20, 35):
            vaga39(c, tr); chama('Estaciona', tr, o=c); chama('EntraCarro', c); yield .6; c.set_editor_property('VidaC', 100.0); v = kmh / .036; baixa('W'); baixa(te); t0 = time.time(); tras = lambda: c.get_actor_location() - c.get_actor_forward_vector() * g('Meio', c); p0 = tras(); tot = 0; n = 0
            while time.time() - t0 < 1.4:
                c.set_editor_property('Vel', v); yield 0; p1 = tras(); m = p1 - p0; p0 = p1; r = c.get_actor_right_vector(); l = m.x * r.x + m.y * r.y; tot += l
                if (abs(l) > 2 or g('Bateu', c)) and n < 6:
                    n += 1; e = g('Ext', c); o = KS.box_overlap_actors(W, c.get_actor_location() + unreal.Vector(0, 0, e.z + 38), unreal.Vector(e.x + 45, e.y + 45, e.z - 12), [], None, [c, J]) or []
                    diz('  quadro %.2f s lado %.1f empurrao %s bateu %s perto:' % (time.time() - t0, l, [round(x) for x in (g('Empu', c).x, g('Empu', c).y)], g('Bateu', c)), [(x.get_actor_label() if hasattr(x, 'get_actor_label') else x.get_name()) for x in o][:6])
            solta(te); solta('W'); diz(te, kmh, 'km/h lado total %.0f cm' % tot); chama('SaiCarro'); yield .3


def longe40():
    """porta-malas de varias distancias: o E abre em todas em que a dica aparece?"""
    yield from comeca(False); quieto17(); q = chao(710, 132); ms = {g('Modelo', c): c for c in todos(CAR) if g('Origem', c)}
    for n in ('jipe_g', 'ranger', 'luxo_laranja'):
        c = ms[n]; chama('Estaciona', unreal.Transform(q + unreal.Vector(0, 0, 5), unreal.Rotator(0, 0, 0)), o=c); c.set_editor_property('Ligado', True); d, r = c.get_actor_forward_vector(), c.get_actor_right_vector(); b = c.get_actor_location(); res = []
        for m in (270, 300, 330, 370, 410):
            for l in (-70, 0, 70):
                vai(b - d * m + r * l, 100); J.set_actor_rotation(unreal.Rotator(0, 0, c.get_actor_rotation().yaw), True); PC.set_control_rotation(unreal.Rotator(0, -12, c.get_actor_rotation().yaw)); yield .35; al = g('TemAlvo')
                if al != 5: res.append((m, l, 'alvo %s' % al)); continue
                baixa('E'); yield .1; solta('E'); yield .9; ok = g('Tela') == 10; res.append((m, l, 'abriu' if ok else 'NAO ABRIU tela %s mala %s ignora %s ocupado %s' % (g('Tela'), g('MalaAb'), PC.is_move_input_ignored(), g('TemAlvo'))))
                if g('MalaAb') or ok: baixa('E'); yield .1; solta('E'); yield .7
        diz(n, res); confere17('%s: E abre sempre que a dica aparece' % n, not [x for x in res if 'NAO' in x[2]] and len([x for x in res if x[2] == 'abriu']) > 2, True); chama('Guarda', o=c); yield .2


def curva37():
    """quanto o carro vira em cada velocidade, quanto demora para virar e voltar, e o freio de mao; e dirige uma volta fotografando"""
    yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'mazda3'); q = max([c_ for c_ in todos(CAR) if g('Modo', c_) == 0 and not g('Policia', c_) and not g('Origem', c_)], key=livre37); diz('livre na frente', round(livre37(q) / 100)); tr = q.get_actor_transform(); q.set_actor_location(tr.translation + V0(0, 0, -5000), False, True); chama('Guarda', o=q); quieto17()
    for kmh, fm in ((15, 0), (30, 0), (50, 0), (70, 0), (95, 0), (50, 1)):
        vaga39(c, tr); chama('Estaciona', tr, o=c); chama('EntraCarro', c); yield .6; c.set_editor_property('VidaC', 100.0); v = kmh / .036; ts = []; t0 = time.time(); baixa('W'); baixa('D')
        if fm: baixa('Freio')
        y0 = c.get_actor_rotation().yaw; cam0 = PC.get_control_rotation().yaw
        while time.time() - t0 < .9: c.set_editor_property('Vel', v); ts.append((time.time() - t0, g('GirW', c), g('Volante', c))); yield 0
        solta('D'); w = max(x[1] for x in ts); t90 = next((x[0] for x in ts if x[1] > .9 * w), 9); y1 = c.get_actor_rotation().yaw; t1 = time.time(); tv = None
        while time.time() - t1 < .8:
            c.set_editor_property('Vel', v)
            if tv is None and g('GirW', c) < .1 * w: tv = time.time() - t1
            yield 0
        solta('W'); solta('Freio'); d = lambda a, b: (b - a + 180) % 360 - 180; diz('%d km/h%s' % (kmh, ' freio de mao' if fm else ''), 'gira %.0f graus/s' % math.degrees(w), 'raio %.1f m' % (v / max(w, .01) / 100), 'chega em %.2f s' % t90, 'endireita em', tv and round(tv, 2), 'virou %.0f' % d(y0, y1), 'camera %.0f' % d(cam0, PC.get_control_rotation().yaw), 'bateu', g('Bateu', c)); confere17('obedece', .3 < w < 2.3 and t90 < .6 and (tv or 9) < .6, True); chama('SaiCarro'); yield .3
    vaga39(c, tr); chama('Estaciona', tr, o=c); chama('EntraCarro', c); yield .6; baixa('W'); yield 1.5; baixa('D'); yield .45; yield from foto('v37_curva'); solta('D'); yield .2; solta('W'); baixa('S'); yield 2.5; baixa('A'); yield .6; diz('de re girando', round(g('GirW', c), 2), 'vel', round(g('Vel', c))); confere17('re com volante para a esquerda', g('GirW', c) > 0, True); solta('A'); solta('S'); chama('SaiCarro')


def bate38():
    """carro contra poste, arvore, placa, lixeira, banco, muro: de frente, de quina e raspando; virando parado encostado; depois a re tem que soltar"""
    import re; yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'mazda3'); quieto17(); alvos = {}
    for k in unreal.ObjectIterator(unreal.StaticMeshComponent):
        try:
            if k.get_world() != W or not k.static_mesh: continue
            nm = k.static_mesh.get_name(); m = re.search('SM_arv|SM_semaforo|casa|sedan|picape|mazda|jipe|SM_banco_praca|SM_poste$|SM_lixeira|muro', nm)
            if not m or nm in alvos and len(alvos[nm]) > 30: continue
            if isinstance(k, unreal.InstancedStaticMeshComponent): ps = [k.get_instance_transform(i, True).translation for i in range(0, k.get_instance_count(), max(1, k.get_instance_count() // 30))]
            else: ps = [k.get_world_location()]
            alvos.setdefault(nm, []).extend(ps)
        except Exception: pass
    alvos['carro_parado'] = [q.get_actor_location() for q in todos(CAR) if g('Modo', q) == 4][:30]
    diz('tipos', {a: len(b) for a, b in alvos.items()}); ruins = []; TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE; so = os.environ.get('SO38', '').split(',') if os.environ.get('SO38') else None; feitos = 0
    def pista(o):       # direcao por onde da para chegar com 9 m livres e chao plano
        for gr in range(0, 360, 30):
            d = V0(math.cos(math.radians(gr)), math.sin(math.radians(gr)), 0); a = o - d * 900; h = unreal.SystemLibrary.line_trace_single(W, a + V0(0, 0, 300), a - V0(0, 0, 300), TT, True, [J, c], ND, True)
            if not h or abs(h.to_tuple()[4].z - o.z) > 40: continue
            z = h.to_tuple()[4].z; q = unreal.SystemLibrary.box_trace_single(W, V0(a.x, a.y, z + 110), V0(o.x, o.y, z + 110) - d * 290, V0(230, 130, 45), unreal.Rotator(0, 0, gr), TT, False, [J, c], ND, True)
            if q: continue
            e_ = unreal.SystemLibrary.box_trace_single(W, V0(a.x, a.y, z + 110), V0(o.x, o.y, z + 110), V0(230, 60, 45), unreal.Rotator(0, 0, gr), TT, False, [J, c], ND, True)
            if e_: return d, gr, z
        return None
    for nm, ps in sorted(alvos.items()):
        if so and not any(x in nm.lower() for x in so): continue
        r = next(((o, x) for o in ps[:30] for x in [pista(o)] if x), None)
        if not r: diz(nm, 'sem pista ou sem colisao'); continue
        o, (d, gr, z) = r; lad = V0(-d.y, d.x, 0); feitos += 1
        for nome, de_, vira in (('frente', 0, None), ('quina', 72, None), ('vira', 40, 'D'), ('vira E', 40, 'A')):
            a = o - d * 800 + lad * de_; chama('Estaciona', unreal.Transform(V0(a.x, a.y, z), unreal.Rotator(0, 0, gr), V0(1, 1, 1)), o=c); c.set_editor_property('VidaC', 100.0); chama('EntraCarro', c); yield .35
            poe_var('Vida', 100.0); baixa('W'); yield 1.0
            if vira: baixa(vira)
            yield 1.7
            if vira: solta(vira)
            solta('W'); p1 = c.get_actor_location(); fr = (p1 - a).dot(d); yield .1; baixa('S'); yield 1.5; p2 = c.get_actor_location(); solta('S'); re_ = (p2 - p1).length(); ok = re_ > 130 or g('Vel', c) < -300
            if nome == 'quina' and re.search('poste|palmeira', nm) and fr < 620: ok = False
            if not ok: ruins.append((nm, nome, round(fr), round(re_)))
            diz(nm, nome, 'andou', round(fr), 're', round(re_), 'z', round(p2.z - z), 'OK' if ok else 'PRESO')
            if not ok:
                E_ = g('Ext', c); fw = c.get_actor_forward_vector(); rt = c.get_actor_right_vector(); m_ = c.get_actor_location() + V0(0, 0, E_.z + 38); diz('   ext', [round(x) for x in E_.to_tuple()], 'vel', round(g('Vel', c)), 'NorB', [round(x, 2) for x in g('NorB', c).to_tuple()], 'LatB %.2f' % g('LatB', c), 'giro', round(c.get_actor_rotation().yaw - gr), 'pitch', round(c.get_actor_rotation().pitch), 'vida', round(g('VidaC', c)), g('Vida'))
                for q_, v_ in (('atras', fw * -60), ('frente', fw * 60)):
                    for h_ in (unreal.SystemLibrary.box_trace_multi(W, m_, m_ + v_, V0(E_.x, E_.y, E_.z - 12), c.get_actor_rotation(), TT, False, [J, c], ND, True) or []):
                        x_ = h_.to_tuple(); rel = x_[5] - c.get_actor_location(); diz('   ', q_, 'dentro', x_[1], x_[10] and x_[10].get_name(), x_[10] and hasattr(x_[10], 'static_mesh') and x_[10].static_mesh.get_name(), 'ponto frente %.0f lado %.0f alt %.0f' % (rel.dot(fw), rel.dot(rt), rel.z), 'normal frente %.2f lado %.2f alt %.2f' % (x_[6].dot(fw), x_[6].dot(rt), x_[6].z))
            if not ok and len(ruins) < 5: yield from foto('v38_%d' % len(ruins))
            chama('SaiCarro'); yield .1
        if feitos >= int(os.environ.get('MAX38', '9')): break
    confere17('preso em alguma coisa', ruins, [])


def encosta38(c):      # em que o carro encosta agora
    E_ = g('Ext', c); fw = c.get_actor_forward_vector(); rt = c.get_actor_right_vector(); m_ = c.get_actor_location() + V0(0, 0, E_.z + 38); R_ = c.get_actor_rotation()
    diz('   yaw %.0f pitch %.0f roll %.0f' % (R_.yaw, R_.pitch, R_.roll), 'vel', round(g('Vel', c)), 'NorB', [round(x, 2) for x in g('NorB', c).to_tuple()], 'Lat %.2f' % g('LatB', c), 'Empu', [round(x, 1) for x in g('Empu', c).to_tuple()], 'bateu', g('Bateu', c), 'modo', g('Modo', c), 'ligado', g('Ligado', c), 'tela', g('Tela'), 'Zf %.0f Zt %.0f' % (g('Zf', c), g('Zt', c)))
    for q_, v_ in (('tras', fw * -25), ('frente', fw * 25), ('dir', rt * 25), ('esq', rt * -25)):
        h_ = unreal.SystemLibrary.box_trace_single(W, m_, m_ + v_, V0(E_.x, E_.y, E_.z - 12), R_, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [J, c], unreal.DrawDebugTrace.NONE, True)
        if h_: x_ = h_.to_tuple(); rel = x_[5] - c.get_actor_location(); diz('   ', q_, 'dentro', x_[1], x_[9] and x_[9].get_name(), x_[10] and x_[10].get_name(), 'ponto frente %.0f lado %.0f alt %.0f' % (rel.dot(fw), rel.dot(rt), rel.z), 'normal frente %.2f lado %.2f alt %.2f' % (x_[6].dot(fw), x_[6].dot(rt), x_[6].z))


def canto38():
    """poe o carro num lugar apertado (PT38=x,y,z;...) virado para todo lado e ve se sai para a frente ou de re"""
    yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'mazda3'); presos = []
    for pt in os.environ.get('PT38', '-43048,-39956,521').split(';'):
        x, y, z = map(float, pt.split(','))
        for gr in range(0, 360, 30):
            chama('Estaciona', unreal.Transform(V0(x, y, z), unreal.Rotator(0, 0, gr), V0(1, 1, 1)), o=c); chama('EntraCarro', c); c.set_editor_property('VidaC', 100.0); poe_var('Vida', 100.0); yield .3; a = c.get_actor_location(); ms = []
            for k_ in 'WSWS':
                b = c.get_actor_location(); baixa(k_); yield 1.1; ms.append(round((c.get_actor_location() - b).length())); solta(k_); yield .05
            diz(gr, 'frente, re, frente, re', ms)
            if max(ms) < 100: presos.append((pt, gr, ms)); baixa('W'); yield .3; encosta38(c); solta('W'); yield from foto('v38_canto%d' % len(presos))
            chama('SaiCarro'); yield .1
    confere17('preso no canto', presos, [])

def solto38():
    """dirige ao acaso pela cidade batendo em tudo; quando para, da re virando; nunca pode ficar preso nem pular de lugar"""
    import random; random.seed(int(os.environ.get('SEM38', '5'))); yield from comeca(True); c = next(c for c in g('Moldes') if g('Modelo', c) == 'mazda3'); presos = []; pulos = []; batidas = 0; andado = 0
    lug = [q.get_actor_transform() for q in todos(CAR) if g('Modo', q) == 0 and not g('Policia', q) and not g('Origem', q)]; random.shuffle(lug)
    for tr in lug[:4]:
        chama('SaiCarro'); yield .2; chama('Estaciona', tr, o=c); chama('EntraCarro', c); yield .4; fim_ = time.time() + 17; baixa('W'); par = 0; ult = c.get_actor_location(); tv = time.time()
        while time.time() < fim_:
            poe_var('Vida', 100.0); c.set_editor_property('VidaC', 100.0); poe_var('Procurado', 0); c.set_editor_property('Vel', min(1350.0, g('Vel', c)))
            if time.time() > tv: solta('A'); solta('D'); k_ = random.choice('AD-'); tv = time.time() + random.uniform(.3, 1.2); k_ != '-' and baixa(k_)
            tq = time.time(); yield .03; tq = time.time() - tq; p = c.get_actor_location(); d_ = (p - ult).length(); andado += d_
            if d_ > 120 + 1500 * tq: pulos.append((round(d_), round(tq, 2), [round(x) for x in p.to_tuple()]))      # quadro lento anda mais: conta o tempo dele
            ult = p; par = par + 1 if d_ < 2 else 0
            if g('Modo', c) != 3: diz('saiu do carro (mar)', [round(x) for x in p.to_tuple()]); break
            if par > 12:
                batidas += 1; solta('W'); solta('A'); solta('D'); baixa('S'); baixa(random.choice('AD')); a = p; yield 1.3; p = c.get_actor_location(); (p - a).length() < 60 and encosta38(c); solta('S'); solta('A'); solta('D'); par = 0; ult = p
                if (p - a).length() < 60: presos.append(([round(x) for x in p.to_tuple()], round((p - a).length()), round(g('Vel', c)))); yield from foto('v38_solto%d' % len(presos))
                baixa('W')
        for k_ in 'WASD': solta(k_)
    diz('andou m', round(andado / 100), 'paradas', batidas); confere17('preso', presos, []); confere17('pulou de lugar', pulos, [])


e = dict(t=0, n=0, r=None)


def tick(dt):
    global J, W, PC
    try:
        n = time.time()
        if n < e['t']: return
        if not e['r']:
            W = next((w for w in unreal.ObjectIterator(unreal.World) if w.get_name() == 'Ilhas' and G.get_player_pawn(w, 0)), None)
            if not W: e['t'] = n + .5; return
            J, PC = G.get_player_pawn(W, 0), G.get_player_controller(W, 0); unreal.log('jogo'); H[0] = janela() if os.environ.get('COM_JANELA') else 0; H[0] and U.SetWindowPos(wintypes.HWND(H[0]), wintypes.HWND(1), 0, 0, 0, 0, 0x13); e['r'] = globals()[os.environ['ROTEIRO']](); e['t'] = n + 9; diz('jogador', J.get_class().get_name()); return
        e['t'] = n + next(e['r'])
    except StopIteration: fim('FIM')
    except Exception:
        import traceback
        fim('ERRO ' + traceback.format_exc())


def fim(x): diz(x); unreal.unregister_slate_post_tick_callback(h); unreal.SystemLibrary.execute_console_command(W, 'quit')


h = unreal.register_slate_post_tick_callback(tick)