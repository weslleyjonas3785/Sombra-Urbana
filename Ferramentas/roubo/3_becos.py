# -*- coding: utf-8 -*-
"""ROUBO 3 (rodar.ps1 roubo/3_becos.py -Editor -limite 400): poe no nivel tudo que se usa com o E.
Becos atras das lojas (anexo com deposito e escritorio, porta dos fundos, alarme, cofre, lixeiras azuis), caixa das lojas, cofre do banco,
loja de ferragens, loja de armas, receptador, camera da tela inicial, saida do hospital e area de navegacao dos policiais.
Apaga e refaz so a pasta 'Becos' do Outliner. Medidas em metros no eixo da loja: x = largura, y = para o fundo (porta da frente em -y)."""
import json, math, os, random, sys, time
import unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA)
import malha, escala
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='becos'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit

random.seed(5)
E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda yaw: unreal.Rotator(0, 0, yaw)
A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p))
VERM = {q['nome'] for q in L['bairros'] if q['cor'] == 'vermelho'}; DE24H = ('burger', 'pizza', 'bebida'); LOJA = dict(ferragem=1, armas=2, farmacia=4, pizza=5, lanche=5, burger=5, restaurante=5, mar=5, bebida=6, roupa=8, depart=20, loterica=24, imob=12)
mat = lambda n: A('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja', 'folha_coqueiro': 'M_FolhaCoqueiro', 'tela_led': 'M_TelaLed'}.get(n, 'MI_' + n)); PM = '/Game/Roubo/Modelos/SM_'; MO = lambda n: A('/Game/Modelos/%s/SM_%s' % (n, n))
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

# ------------------------------------------------ modelos
def parede_x(M, x, y0, y1, vaos, z, h, m='branco', e=.15):
    """parede ao longo de y, com vaos de porta de 1 m que comecam em cada y da lista"""
    a = y0
    for v in sorted(vaos): M.caixa(x, (a + v) / 2, z, e, v - a, h, m, fundo=True); M.caixa(x, v + .5, z + 2.1, e, 1.0, h - 2.1, m, fundo=True); a = v + 1.0
    M.caixa(x, (a + y1) / 2, z, e, y1 - a, h, m, fundo=True)


def parede_y(M, y, x0, x1, vaos, z, h, m='branco', e=.15):
    a = x0
    for v in sorted(vaos): M.caixa((a + v) / 2, y, z, v - a, e, h, m, fundo=True); M.caixa(v + .5, y, z + 2.1, 1.0, e, h - 2.1, m, fundo=True); a = v + 1.0
    M.caixa((a + x1) / 2, y, z, x1 - a, e, h, m, fundo=True)


def mesa_em(M, x, y, w, d, z=.12):       # tampo a z+.75
    M.caixa(x, y, z + .7, w, d, .05, 'madeira_clara', fundo=True)
    for a in (-1, 1):
        for c in (-1, 1): M.caixa(x + a * (w / 2 - .05), y + c * (d / 2 - .05), z, .05, .05, .7, 'escuro')


def cadeira_em(M, x, y, q, z=.12): M.caixa(x, y, z + .43, .45, .45, .06, 'escuro', fundo=True); M.caixa(x, y + q * .21, z + .5, .45, .05, .5, 'escuro', fundo=True); M.cilindro(x, y, z, .04, .43, 'chapa', 8)


def anexo():
    """fundos da loja, y de 5,5 a 11,5: corredor de 2,4 m (x -4,2 a -1,8) da porta dos fundos ate a porta que sai atras do balcao, na frente da loja;
    a esquerda estoque e copa; a direita o corredor continua com 2,6 m (y 8,7 a 11,3) ate o escritorio do cofre, com o deposito no meio"""
    M = malha.Malha(); e, h, z = .22, escala.H_ANEXO, .12
    M.caixa(0, 8.5, -2.6, 14.0, 6.0, 2.72, 'piso_loja')
    for q in (-1, 1): M.caixa(q * (7 - e / 2), 8.5, z, e, 6.0, h, 'parede', fundo=True)
    for a, b in ((-7, -3.5), (-2.5, 7)): M.caixa((a + b) / 2, 11.5 - e / 2, z, b - a, e, h, 'parede', fundo=True)
    M.caixa(-3, 11.5 - e / 2, 2.22, 1.0, e, h - 2.1, 'parede', fundo=True)
    parede_x(M, -4.2, 5.5, 11.3, (6.4, 9.0), z, h); parede_y(M, 8.4, -6.8, -4.2, (), z, h)                          # estoque | copa
    M.caixa(-1.8, 7.1, z, .15, 3.2, h, 'branco', fundo=True); parede_y(M, 8.7, -1.8, 2.6, (-.3,), z, h); parede_x(M, 2.6, 5.5, 11.3, (9.4,), z, h)      # deposito | escritorio
    # faixa colorida e rodape nos corredores, para nao ficar parede lisa
    def faixa(x0, x1, y0, y1, nx, ny):
        cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), abs(y1 - y0)
        for zz, hh, m, p in ((z, .12, 'escuro', .03), (z + .12, .95, 'cont_azul', .015), (z + 1.07, .06, 'madeira_clara', .03)): M.caixa(cx + nx * p / 2, cy + ny * p / 2, zz, max(w, p), max(d, p), hh, m, fundo=True)
    for y0, y1 in ((5.5, 6.4), (7.4, 9.0), (10.0, 11.28)): faixa(-4.125, -4.125, y0, y1, 1, 0)
    faixa(-1.875, -1.875, 5.5, 8.62, -1, 0)
    for x0, x1 in ((-1.8, -.3), (.7, 2.525)): faixa(x0, x1, 8.775, 8.775, 0, 1)
    for y0, y1 in ((8.78, 9.4), (10.4, 11.28)): faixa(2.525, 2.525, y0, y1, -1, 0)
    faixa(-2.5, 2.525, 11.28, 11.28, 0, -1)
    M.caixa(-3, 8.4, z, 1.5, 5.4, .012, 'escuro', fundo=True)                               # passadeira
    M.caixa(0, 8.5, z + h, 14.2, 6.2, .22, 'concreto', fundo=True); M.caixa(-3, 11.9, 2.55, 1.8, .9, .08, 'chapa', fundo=True)
    for x, y in ((-3, 6.8), (-3, 9.9), (.4, 10.0), (-5.5, 7), (-5.5, 9.9), (.3, 7.1), (4.7, 7.2), (4.7, 9.6)): M.caixa(x, y, z + h - .07, 1.2, .3, .07, 'luz', fundo=True)
    M.caixa(-3, 11.53, 2.4, .5, .06, .12, 'luz', fundo=True)
    # estoque: prateleiras cheias na parede da esquerda e bancada na frente
    for zz in (.55, 1.15, 1.75): M.caixa(-6.5, 7.05, zz, .55, 2.4, .05, 'porta', fundo=True)
    for y in (5.9, 7.05, 8.2): M.caixa(-6.5, y, z, .55, .05, 2.1, 'porta')
    for k, zz in enumerate((.12, .6, 1.2, 1.8)):      # caixas iguais, alinhadas, cinco por prateleira
        for i in range(5):
            if i != 2: M.caixa(-6.5, 6.14 + .455 * i, zz, .42, .38, (.34, .3, .34, .28)[k], ('madeira_clara', 'cont_azul', 'madeira_clara', 'cont_laranja')[(i + k) % 4])
    mesa_em(M, -5.25, 5.95, 1.7, .7)
    # copa
    mesa_em(M, -5.4, 10.7, 1.6, .8); cadeira_em(M, -5.8, 10.0, -1); cadeira_em(M, -5.0, 10.0, -1); M.caixa(-6.5, 11.0, z, .55, .5, 1.6, 'branco')
    # deposito com a bancada de trabalho na parede da direita
    mesa_em(M, -.9, 5.95, 1.7, .7); mesa_em(M, 2.15, 7.5, .7, 1.9)
    for x, y, w, h2 in ((.65, 5.9, .6, .6), (1.3, 5.95, .7, .9)): M.caixa(x, y, z, w, w * .9, h2, 'madeira_clara'); M.caixa(x, y, z + h2 * .45, w + .01, .08, .06, 'cont_laranja')
    M.caixa(2.49, 7.5, 1.3, .05, 1.8, .9, 'porta', fundo=True)
    for k in range(6): M.caixa(2.45, 6.75 + k * .3, 1.45 + .06 * (k % 3), .05, .06, .5, 'chapa' if k % 2 else 'cobre', fundo=True)
    # escritorio
    M.caixa(4.5, 10.6, .82, 1.8, .8, .05, 'porta', fundo=True)
    for q in (-1, 1): M.caixa(4.5 + q * .8, 10.6, .12, .06, .7, .7, 'escuro')
    cadeira_em(M, 4.5, 9.7, -1); M.caixa(6.45, 9.6, .12, .5, 1.0, 1.4, 'chapa'); M.caixa(4.8, 7.6, .12, 2.6, 2.2, .015, 'toldo')
    return M


def anexo_banco(banco=False):
    """x de 4,2 a 15, y de 10,5 a 15,5, chao em z=1,22.
    museu: corredor (x 8,7 a 10,3) com quatro salas, porta dos fundos e escada para o beco
    banco: antessala (x 4,2 a 10,6) com a porta do cofre gigante na parede da esquerda, gerencia e arquivo a direita; sem porta dos fundos"""
    M = malha.Malha(); z, h = 1.22, 4.2; M.caixa(9.55, 13.0, -1.6, 10.9, 5.0, 2.82, 'marmore'); M.caixa(9.6, 13.0, z + h, 11.2, 5.2, .25, 'concreto', fundo=True); M.caixa(14.9, 13.0, z, .2, 5.0, h, 'marmore', fundo=True)
    if banco:
        M.caixa(9.6, 15.4, z, 10.8, .2, h, 'marmore', fundo=True); parede_x(M, 10.6, 10.5, 15.3, (11.2, 13.8), z, h); parede_y(M, 13.0, 10.6, 14.8, (), z, h)
        for x, y in ((7.4, 11.8), (7.4, 14.2), (12.7, 11.8), (12.7, 14.2)): M.caixa(x, y, z + h - .06, 1.6, .35, .07, 'luz', fundo=True)
        for y in (11.0, 14.85): mesa_em(M, 12.9, y, 2.0, .75, z)
        cadeira_em(M, 12.9, 11.75, 1, z); cadeira_em(M, 12.9, 14.1, -1, z); return M
    M.caixa(4.3, 13.0, z, .2, 5.0, h, 'marmore', fundo=True)
    for a, b in ((4.2, 9.0), (10.0, 15.0)): M.caixa((a + b) / 2, 15.4, z, b - a, .2, h, 'marmore', fundo=True)
    M.caixa(9.5, 15.4, z + 2.1, 1.0, .2, h - 2.1, 'marmore', fundo=True)
    for x in (8.7, 10.3): parede_x(M, x, 10.5, 15.3, (11.2, 13.8), z, h)
    parede_y(M, 13.0, 4.4, 8.7, (), z, h); parede_y(M, 13.0, 10.3, 14.8, (), z, h)
    for x, y in ((9.5, 12), (9.5, 14.3), (6.5, 11.8), (6.5, 14.2), (12.6, 11.8), (12.6, 14.2)): M.caixa(x, y, z + h - .06, 1.1, .3, .07, 'luz', fundo=True)
    for x, y in ((6.0, 11.0), (6.0, 14.85), (12.9, 11.0), (12.9, 14.85)): mesa_em(M, x, y, 2.0, .75, z)
    for x, y, q in ((6.0, 11.75, 1), (12.9, 11.75, 1), (6.0, 14.1, -1), (12.9, 14.1, -1)): cadeira_em(M, x, y, q, z)
    M.caixa(9.5, 16.1, -1.6, 2.6, 1.2, 2.82, 'concreto')
    for k in range(8): M.caixa(9.5, 16.85 + .3 * k, -1.6, 2.0, .3, 2.82 - .17 * (k + 1), 'concreto')
    for q in (-1, 1): M.caixa(9.5 + q * 1.25, 16.1, z, .05, 1.2, .9, 'escuro')
    M.caixa(9.5, 15.75, z + 2.45, 1.8, .7, .08, 'chapa', fundo=True); return M


def beco():
    """piso, muro e bueiro; y de 11,5 a 16,5, rampas nas duas pontas"""
    M = malha.Malha(); M.caixa(0, 14.0, -2.6, 18, 5.0, 2.6, 'concreto')
    for q in (-1, 1): M.face([(q * 9, 11.5, 0), (q * 9, 16.5, 0), (q * 15, 16.5, -1.8), (q * 15, 11.5, -1.8)], 'concreto', (q * .3, 0, 1))
    M.caixa(0, 16.4, -2.6, 18, .25, 5.3, 'cont_laranja'); M.caixa(0, 16.4, 2.7, 18.1, .35, .1, 'concreto', fundo=True)
    for x in (-9, -3, 3, 9): M.caixa(x, 16.4, -2.6, .4, .4, 5.45, 'concreto')
    M.caixa(0, 14.0, .0, .7, .7, .015, 'escuro'); M.caixa(-7.6, 15.9, 0, .8, .6, .5, 'cobre'); M.caixa(-6.9, 15.95, 0, .5, .5, .35, 'branco')
    for x, y, r in ((.2, 15.9, .3), (.75, 15.8, .24), (.45, 15.4, .2)): malha.bola(M, (x, y, r * .8), r, 'escuro', int(x * 10))
    return M


def porta(w, h, m, reforco=False):
    M = malha.Malha(); M.caixa(w / 2, 0, 0, w - .02, .07, h - .01, m, fundo=True)
    for q in (-1, 1): M.caixa(w - .12, q * .07, h * .47, .14, .05, .04, 'cobre', fundo=True)
    if reforco:
        for q in (-1, 1):
            for z in (.25, h - .35): M.caixa(w / 2, q * .05, z, w - .1, .05, .12, 'escuro', fundo=True)
            for k in range(8): a = math.pi * k / 4; M.viga((w / 2, q * .14, h * .5), (w / 2 + .32 * math.cos(a), q * .14, h * .5 + .32 * math.sin(a)), .05, 'cobre')
    return M


def pano():                                                    # manta com mercadoria do receptador
    M = malha.Malha(); M.caixa(0, 0, 0, 1.6, .7, .8, 'porta'); M.caixa(0, 0, .8, 1.8, .85, .04, 'azul_claro', fundo=True); return M


def microondas():
    M = malha.Malha(); M.caixa(0, 0, 0, .52, .38, .3, 'branco', fundo=True); M.caixa(-.06, -.195, .03, .34, .02, .24, 'escuro', fundo=True); M.caixa(.19, -.195, .03, .1, .02, .24, 'chapa', fundo=True); M.caixa(.12, -.22, .05, .02, .03, .2, 'cobre', fundo=True); return M


def cozinha():                                                 # balcao com pia, armario em cima e geladeira
    M = malha.Malha(); M.caixa(0, 0, 0, 1.6, .6, .86, 'branco'); M.caixa(0, -.01, .86, 1.66, .66, .05, 'concreto', fundo=True); M.caixa(-.45, 0, .915, .5, .4, .01, 'chapa'); M.cilindro(-.45, .22, .91, .02, .25, 'chapa', 8)
    for x in (-.4, .4): M.caixa(x, -.31, .06, .76, .02, .74, 'porta', fundo=True)
    return M


# condominio: x de 0 (portaria) a 74 para dentro, y de -23 a 23, chao em z=0
CW, CD = 74.0, 46.0


def condominio():
    M = malha.Malha(); M.caixa(CW / 2, 0, -1.3, CW, CD, 1.3, 'calcada'); M.caixa(CW / 2 - 2, 0, 0, CW - 4, 8.4, .03, 'asfalto')
    for q in (-1, 1):
        M.caixa(CW / 2, q * 13.9, 0, CW - 1, 17.6, .05, 'folha_clara')
        M.caixa(CW / 2, q * (CD / 2 - .15), 0, CW, .25, 2.7, 'branco'); M.caixa(CW / 2, q * (CD / 2 - .15), 2.7, CW + .1, .4, .1, 'concreto', fundo=True); M.caixa(.15, q * (4.3 + (CD / 2 - 4.3) / 2), 0, .25, CD / 2 - 4.3, 2.7, 'branco'); M.caixa(.15, q * (4.3 + (CD / 2 - 4.3) / 2), 2.7, .4, CD / 2 - 4.3, .1, 'concreto', fundo=True)
        M.caixa(.15, q * 4.3, 0, .7, .7, 3.6, 'concreto'); M.caixa(.15, q * 4.3, 3.6, .4, .4, .35, 'luz')
        for x in (12.0, 24.0, 37.0, 49.5, 62.0): M.cilindro(x + 8.5, q * 4.9, 0, .06, 4.6, 'escuro', 8); M.caixa(x + 8.5, q * 4.5, 4.55, .25, 1.0, .1, 'luz', fundo=True)
    M.caixa(CW - .15, 0, 0, .25, CD, 2.7, 'branco'); M.caixa(CW - .15, 0, 2.7, .4, CD, .1, 'concreto', fundo=True)
    M.caixa(.15, 0, 3.7, .5, 9.4, .5, 'concreto', fundo=True)     # portico
    M.caixa(4.2, 6.6, 0, 3.0, 2.6, 2.6, 'branco'); M.caixa(4.2, 6.6, 2.6, 3.5, 3.1, .18, 'telha', fundo=True); M.caixa(4.2, 5.27, 1.0, 1.9, .06, 1.0, 'escuro'); M.caixa(2.67, 6.6, 1.0, .06, 1.6, 1.0, 'escuro')
    M.caixa(1.6, 4.6, 0, .3, .3, 1.1, 'escuro'); M.viga((1.6, 4.6, 1.0), (1.6, 3.0, 4.4), .1, 'cont_laranja')      # cancela levantada
    return M


# delegacia e servico de reboque: x de -22 a 22, y de -12 (rua) a 12, chao em z=0
def patio():
    M = malha.Malha(); M.caixa(0, 0, -1.3, 44, 24, 1.3, 'calcada'); M.caixa(0, -7.2, 0, 43.4, 9.2, .03, 'asfalto'); M.caixa(2.0, 3.0, 0, 5.4, 11.2, .03, 'asfalto')
    for x in (-19.5, -16.5, -13.5): M.caixa(x, -5.6, .03, .12, 5.0, .01, 'branco')
    for x in (15.6, 18.6, 21.4): M.caixa(x, -5.6, .03, .12, 5.0, .01, 'branco')
    for x in (-21.6, 21.6): M.cilindro(x, -11.4, 0, .07, 5.0, 'escuro', 8); M.caixa(x, -11.0, 4.95, .25, 1.0, .1, 'luz', fundo=True)
    M.caixa(2.0, 9.2, 0, 5.8, .15, 2.4, 'chapa', fundo=True); return M


for n, m, nan in (('patio_policia', patio(), False), ('delegacia', malha.delegacia(), False), ('microondas', microondas(), False), ('tv_led', malha.tv_led(), False), ('cozinha', cozinha(), False), ('condominio', condominio(), False), ('anexo', anexo(), False), ('anexo_museu', anexo_banco(), False), ('anexo_banco', anexo_banco(True), False), ('beco', beco(), False), ('porta_interna', porta(1.0, 2.1, 'porta'), False), ('porta_cofre', porta(2.4, 2.62, 'chapa', True), False), ('mesa_receptador', pano(), False)):
    malha.salvar(m, PM + n, mat, nanite=nan)
_troca = dict(toldo='cont_laranja', placa='escuro', parede='concreto'); malha.salvar(malha.loja(moveis=True), PM + 'reboque', lambda n: mat(_troca.get(n, n)), nanite=False)
for _n in ('banco', 'museu', 'loja_fundos', 'loja_comida_fundos'): _m = malha.MODELOS[_n](); malha.salvar(_m, '/Game/Mapa/Modelos/SM_' + _n, mat, nanite='vidro_loja' not in _m.mats)
log('modelos ok')

# ------------------------------------------------ limpa e prepara
AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()).startswith('Becos')])
atores = AS.get_all_level_actors(); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1


def raio(x, y, z0, z1, ignora=()):
    h = unreal.SystemLibrary.line_trace_single(mundo, V(x, y, z0), V(x, y, z1), CH, True, list(ignora), unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t = h.to_tuple(); return (t[9].get_actor_label() if t[9] else '?'), t[4].z / 100


class Local:
    def __init__(s, l): s.l = l; s.ca, s.sa = math.cos(l['ang']), math.sin(l['ang']); s.g = math.degrees(l['ang'])
    def xy(s, x, y): x, y = escala.ida(s.l, x, y); return s.l['x'] + x * s.ca - y * s.sa, s.l['y'] + x * s.sa + y * s.ca
    def v(s, x, y, z): return V(*s.xy(x, y), s.l['z'] + z)


def guarda(a, nome, pasta): a.set_actor_label(nome); a.set_folder_path('Becos/' + pasta); return a


CRESCEM = ('SM_anexo', 'SM_beco', 'SM_batente_fundos')      # modelos do tamanho da planta: acompanham o tamanho da loja
def malha_em(o, m, x, y, z, giro, nome, pasta, esc=1.0, colide=True):
    a = guarda(AS.spawn_actor_from_class(unreal.StaticMeshActor, o.v(x, y, z), R(o.g + giro), False), nome, pasta); c = a.static_mesh_component; c.set_static_mesh(m); a.set_actor_scale3d(unreal.Vector(esc, esc, esc))
    if m.get_name() in CRESCEM: escala.cresce(a, o.l)
    if not colide: c.set_collision_profile_name('NoCollision')
    return a


def coisa(o, tipo, nome, m, x, y, z, giro, pasta, esc=1.0, centro=None, colide=False, **k):
    a = guarda(AS.spawn_actor_from_class(CO, o.v(x, y, z), R(o.g + giro), False), '%s %s' % (nome or 'coisa', o.l['nome']), pasta)
    c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha')
    if m: c.set_static_mesh(m)
    a.set_actor_scale3d(unreal.Vector(esc, esc, esc))
    if tipo in (2, 14): escala.cresce(a, o.l)      # portas: o vao cresceu junto
    if not colide: c.set_collision_profile_name('NoCollision')
    for q, w in dict(Tipo=tipo, Nome=nome, Centro=o.v(*(centro or (x, y, z + .15))), **k).items():
        if q == 'Valor': w = int(w * escala.valor(o.l.get('bairro')))            # cada bairro paga diferente (mapa/escala.py)
        a.set_editor_property(q, w)
    if tipo == 3: a.set_editor_property('Fator', escala.valor(o.l.get('bairro')))      # joias, ouro e papeis de dentro do cofre
    if m == CEL: a.set_actor_rotation(unreal.Rotator(90, 0, o.g + giro), False)      # celular deitado
    if m == COLAR: malha_em(o, A(PM + 'expositor'), x, y, z, giro, 'Expositor', pasta, 1.0, False)
    if tipo in (0, 3) and 'Local' not in k: a.set_editor_property('Local', o.l.get('indice', -1))
    return a


def troca_malha(a, nova):      # igual a de cidade/3_povoar.py: mantem as cores de cada loja
    c = a.static_mesh_component; cor = {str(n): c.get_material(c.get_material_index(n)) for n in c.get_material_slot_names() if str(n) in ('parede', 'toldo')}
    c.set_editor_property('override_materials', []); c.set_static_mesh(A(nova))
    for n, m in cor.items():
        i = c.get_material_index(n)
        if i >= 0: c.set_material(i, m)


def alarme(o, x, y, z, giro, pasta, nome='Alarme'): q = 1 if giro else -1; return coisa(o, 1, nome, A(PM + 'alarme_fechado'), x, y, z, giro, pasta, centro=(x, y + q * .2, z + .2), colide=True)
def solta(o, itens, pasta, z0=0.0):      # mercadoria roubavel: (nome, malha, x, y, z, giro, escala, valor)
    for nm, m, x, y, z, g, e, v in itens:
        a = coisa(o, 0, nm, m, x, y, z + z0, g, pasta, e, Valor=v)
        for c in a.get_components_by_class(unreal.StaticMeshComponent): c.set_editor_property('ld_max_draw_distance', 4500.0)
def interna(o, x, y, z, giro, pasta, abre, nome='Porta', **k):      # porta que abre normal, sem ferramenta; dobradica em x,y
    r = math.radians(giro); return coisa(o, 2, nome, A(PM + 'porta_interna'), x, y, z, giro, pasta, centro=(x + .5 * math.cos(r), y + .5 * math.sin(r), z + 1.05), colide=True, SoRoubo=False, Abre=abre, **k)
def caixote(o, x, y, z, giro, pasta): malha_em(o, A(PM + 'papelao'), x, y, z, giro, 'Caixa', pasta)


def saida(o, x, y, z, giro, pasta):
    q0 = guarda(AS.spawn_actor_from_class(unreal.TextRenderActor, o.v(x, y, z), R(o.g + giro), False), 'Placa saida', pasta); c = q0.text_render
    for q, v in dict(text='SAÍDA', world_size=20.0, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=70, g=255, b=120, a=255), ld_max_draw_distance=2500.0).items(): c.set_editor_property(q, v)


def abre_fundos(o, nome, modelo):
    """poe os fundos do banco ou do museu e tira as casas que estiverem no caminho"""
    l = o.l; inv = lambda x, y: ((x - l['x']) * o.ca + (y - l['y']) * o.sa, -(x - l['x']) * o.sa + (y - l['y']) * o.ca); z = 1.22
    casas = [p for p in L['predios'] if abs(p['x'] - l['x']) < 50 and abs(p['y'] - l['y']) < 50 and any(3.5 < a < 15.5 and 10 < b < 20 for a, b in (inv(*c) for c in cantos(p, *L['tam_predios'][p['tipo']])))]
    ig = [por_xy[k] for k in ((round(V(p['x'], p['y'], 0).x), round(V(p['x'], p['y'], 0).y)) for p in casas) if k in por_xy]
    hs = [raio(*o.xy(x, y), l['z'] + 6, l['z'] - 5, ig) for x in (5, 9.5, 14) for y in (12, 15, 17, 19)]; log('fundos', nome, 'chao', [(h[0], round(h[1] - l['z'], 2)) if h else None for h in hs], 'rua a %.1f' % min(dist_rua(o.xy(x, y)) for x in (5, 9.5, 14) for y in (12, 19)), 'casas', len(casas))
    AS.destroy_actors(ig); tirados.extend(p['tipo'] for p in casas); malha_em(o, A(PM + modelo), 0, 0, 0, 0, 'Fundos ' + nome, nome)


def cofre_banco(o, nome):
    """so se entra pela frente: saguao, porta dos funcionarios (x 9), porta do fundo (x 9) e a antessala, com o cofre gigante na parede da esquerda"""
    z = 1.22; rr = random.randint; abre_fundos(o, nome, 'anexo_banco'); al = alarme(o, 7.4, 15.3, z + 1.25, 0, nome, 'Alarme do banco')
    interna(o, 9, 5.2, z + .01, 0, nome, 100.0, 'Porta dos funcionarios'); interna(o, 9, 10.3, z + .01, 0, nome, 100.0, 'Porta da antessala')
    for y in (11.2, 13.8): interna(o, 10.6, y, z + .01, 90, nome, -100.0)
    pc = coisa(o, 6, 'Porta do cofre gigante', MO('cofre_gigante3'), 4.1 + .76, 13.4, z + .01, 90, nome, .85, centro=(5.9, 13.4, z + 1.2), colide=True, Alarme=al, Abre=90.0, Alcance=300.0); pc.set_actor_scale3d(unreal.Vector(-.85, .85, .85))      # espelhada: abre para a direita de quem entra e para a 12 cm da parede
    for c in pc.get_components_by_class(unreal.StaticMeshComponent):
        if c.get_name() == 'Malha': [c.set_material(i, mat('aco')) for i in range(c.get_num_materials())]
        elif c.get_name() == 'Extra': c.set_static_mesh(MO('broca')); c.set_relative_location(unreal.Vector(0, -205, 140), False, False); c.set_relative_scale3d(unreal.Vector(2.2, 2.2, 1.3))
    # mesa no meio coberta de blocos de dinheiro; prateleiras: ouro na parede do fundo, joias e ouro nas laterais
    T, B = A(PM + 'tijolo'), A(PM + 'barras'); it = [('Dinheiro', T, -1.6 + .5 * i, 12.5 + .4 * j, .87, 0, 1.25, rr(70000, 100000)) for i in range(5) for j in range(3)]
    for k, h in enumerate((.51, 1.16, 1.81)):
        it += [('Barra de ouro', B, -3.45, y, h, 90, 1, rr(3000, 5200)) for y in (11.35, 11.95, 12.55, 13.15, 13.75, 14.35)]
        for i, x in enumerate((-2.7, -2.1, -1.5, -.9, -.3, .3, .9, 1.5, 2.1, 2.7)):
            for y, g, q in ((14.95, 0, 0), (10.8, 180, 1)): it.append((('Colar de perolas', COLAR, x, y, h, g, 1.2, 2600), ('Barra de ouro', B, x, y, h, g, 1, rr(3000, 5200)), ('Pulseira de ouro', PULS, x, y, h, g, 1.6, 1700), ('Relógio de luxo', PULS, x, y, h, g, 1.3, 2100))[(i + k + q) % 4])
    solta(o, it, nome, z)
    solta(o, [('Notebook', NOTE, 12.6, 11.0, .76, 0, 1, 1300), ('Pulseira de ouro', PULS, 13.5, 11.05, .76, 0, 1.4, 1500), ('Dinheiro', GRANA, 12.4, 14.85, .76, 5, 1.6, rr(1200, 2600)), ('Celular', CEL, 13.4, 14.8, .76, 70, 1, 700)], nome, z)
    armario(o, 14.5, 12.3, z, -90, nome, True); coisa(o, 3, 'Cofre', COFRE, 14.4, 13.6, z + .01, -90, nome, colide=True, centro=(14.0, 13.6, z + .5), Valor=rr(6000, 11000))
    luz(o, -.6, 12.9, z + 3.5, 32, 900, (230, 240, 255), 'Luz do cofre', nome); luz(o, 7.4, 13, z + 3.5, 26, 850, (255, 240, 215), 'Luz da antessala', nome); luz(o, 12.7, 13, z + 3.5, 18, 600, (255, 240, 215), 'Luz da gerencia', nome)
    camera(o, -9.0, -6.0, z + 2.9, 45, nome); camera(o, 9.0, 6.0, z + 2.9, -135, nome); camera(o, 10.35, 15.05, z + 2.7, -140, nome); camera(o, 4.4, 15.15, z + 2.7, -40, nome)


def fundos_museu(o, nome):
    """corredor e salas atras do museu"""
    z = 1.22; abre_fundos(o, nome, 'anexo_museu')
    al2 = alarme(o, 8.1, 15.5, z + 1.25, 180, nome, 'Alarme dos fundos')
    coisa(o, 2, 'Porta dos fundos', A(PM + 'porta_fundos'), 9, 15.4, z + .01, 0, nome, centro=(9.5, 15.4, z + 1.05), colide=True, Trancada=True, Reforco=1, Alarme=al2, Abre=-100.0)
    malha_em(o, A(PM + 'batente_fundos'), 9.5, 15.4, z + .01, 0, 'Batente dos fundos', nome); interna(o, 9, 10.3, z + .01, 0, nome, 100.0, 'Porta da frente'); saida(o, 9.5, 10.55, z + 2.35, 90, nome)
    for x, q in ((8.7, 1), (10.3, -1)):
        for y in (11.2, 13.8): interna(o, x, y, z + .01, 90, nome, 100.0 * q)
    for x, y, g in ((7.6, 12.6, 0), (11.4, 14.9, 0)): caixote(o, x, y, z, g, nome)
    rr = random.randint
    solta(o, [('Notebook', NOTE, 5.6, 11.0, .76, 0, 1, 1200), ('Dinheiro', GRANA, 6.6, 11.05, .76, 15, 1.5, rr(900, 2200)), ('Celular', CEL, 6.3, 10.85, .76, 40, 1, 700), ('Tablet', NOTE, 5.5, 14.85, .76, 180, .8, 900), ('Dinheiro', GRANA, 6.4, 14.9, .76, 80, 1.5, rr(900, 2200)),
              ('Notebook', NOTE, 12.6, 11.0, .76, 0, 1, 1300), ('Pulseira de ouro', PULS, 13.5, 11.05, .76, 0, 1.4, 1500), ('Dinheiro', GRANA, 12.4, 14.85, .76, 5, 1.6, rr(1200, 2600)), ('Celular', CEL, 13.4, 14.8, .76, 70, 1, 700), ('Mala', MALA, 7.6, 12.6, .13, 0, .6, 900), ('Colar de perolas', COLAR, 11.4, 14.9, .13, 0, 1, 2200)], nome, z)
    armario(o, 14.45, 12.3, z, -90, nome, True); armario(o, 4.75, 12.3, z, 90, nome, False); coisa(o, 3, 'Cofre', COFRE, 14.3, 13.6, z + .01, -90, nome, colide=True, centro=(14.0, 13.6, z + .5), Valor=rr(6000, 11000))
    for x, y in ((9.5, 13), (6.4, 13), (12.6, 13)): luz(o, x, y, z + 3.5, 21, 700, (255, 240, 215), 'Luz dos fundos', nome)
    luz(o, 9.5, 16.4, z + 2.3, 20, 900, (255, 190, 120), 'Luz do beco', nome); camera(o, 10.1, 10.75, z + 2.7, 110, nome)


def camera(o, x, y, z, giro, pasta, forro=None):
    if forro: z = forro - .17
    p = o.v(x, y, z); h = forro is None and unreal.SystemLibrary.line_trace_single(mundo, p, p + unreal.Vector(0, 0, 170), CH, True, [], unreal.DrawDebugTrace.NONE, True)      # presa no teto que estiver logo acima; sem teto, num suporte
    if h: z += (h.to_tuple()[4].z - p.z) / 100 - .17
    elif forro is None: malha_em(o, A(PM + 'suporte_camera'), x, y, z + .17, giro, 'Suporte da camera', pasta, colide=False)
    coisa(o, 17, 'Camera', A(PM + 'camera'), x, y, z, giro, pasta, 1.0, centro=(x, y, z), colide=True, Ativo=False, SoRoubo=False, Alcance=0.0)
def protege(o, pasta, y=11.42, xs=-1.15):
    """porta de aco dos fundos: batente, sirene em cima da caixa de alarme e aviso de alarme"""
    malha_em(o, A(PM + 'batente_fundos'), -3, y, .13, 0, 'Batente dos fundos', pasta); malha_em(o, A(PM + 'sirene'), xs, 11.505, 2.35, 180, 'Sirene', pasta, 1.0, False); malha_em(o, A(PM + 'aviso_alarme'), -4.1, 11.505, 1.45, 180, 'Aviso de alarme', pasta, 1.0, False)
def armario(o, x, y, z, giro, pasta, bom): coisa(o, 16, 'Armario', A(PM + 'armario'), x, y, z, giro, pasta, 1.0, centro=(x, y, z + 1.1), colide=True, Trancada=bom, Valor=100)


def luz(o, x, y, z, forca, raio_, cor, nome, pasta, corte=5000.0):
    q = guarda(AS.spawn_actor_from_class(unreal.PointLight, o.v(x, y, z), R(0), False), nome, pasta); c = q.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=forca, attenuation_radius=raio_, cast_shadows=False, max_draw_distance=corte, max_distance_fade_range=800.0, light_color=unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255)).items(): c.set_editor_property(k, v)


NOTE_ESC = 1.9      # tamanho do notebook da mesa de casa e do receptador
GRANA, CEL, NOTE, MALA, COLAR, PULS, FURA, COFRE = [MO(n) for n in ('grana', 'celular', 'notebook', 'mala', 'colar', 'pulseira', 'furadeira', 'cofre')]; TV = A(PM + 'tv_led')      # tela para -y; material da tela: 3v_tv.py
# mercadoria exposta: (nome, malha, valor, escala)
VENDE = dict(joia=[('Colar de perolas', COLAR, 2200, 1), ('Pulseira de ouro', PULS, 1500, 1.4), ('Colar de brilhantes', COLAR, 3600, 1), ('Pulseira de prata', PULS, 700, 1.4)], armas=[('Pistola da vitrine', A('/Game/Weapons/Pistol/Meshes/SM_Pistol'), 900, 1), ('Escopeta da vitrine', MO('escopeta2'), 1800, 1)],
             roupa=[('Bolsa de grife', MALA, 1300, .8), ('Mala de couro', MALA, 900, 1)], ferragem=[('Furadeira da vitrine', FURA, 500, 1)], oficina=[('Furadeira', FURA, 450, 1), ('Notebook da oficina', NOTE, 1100, 1)], surf=[('Mochila impermeavel', MALA, 400, .8), ('Celular', CEL, 600, 1)], farmacia=[('Tablet da farmacia', NOTE, 800, .8), ('Celular', CEL, 700, 1)])
SEGS = [(a, b, r['larg'] / 2) for r in L['ruas'] for a, b in zip(r['p'], r['p'][1:])]


def dist_rua(p):
    m = 99
    for a, b, l in SEGS:
        dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-6, dx * dx + dy * dy))); m = min(m, math.dist(p, (a[0] + dx * t, a[1] + dy * t)) - l)
    return m


por_xy = {(round(a.get_actor_location().x), round(a.get_actor_location().y)): a for a in atores if isinstance(a, unreal.StaticMeshActor)}
PREDIO = {(round(a.get_actor_location().x), round(a.get_actor_location().y)): a for a in atores if isinstance(a, unreal.StaticMeshActor) and a.actor_has_tag('Local')}      # so o predio: a casca de 3p_lojas.py fica no mesmo ponto


def cantos(p, w, d): w, d = w * p.get('f', 1.0), d * p.get('f', 1.0); c, s = math.cos(p['ang']), math.sin(p['ang']); return [(p['x'] + a * c - b * s, p['y'] + a * s + b * c) for a in (-w / 2, 0, w / 2) for b in (-d / 2, 0, d / 2)]


feitos, semlugar, tirados = [], [], []
for i, l in enumerate(L['locais']):
    l['indice'] = i; o = Local(l); nome = '%s %s' % (l['nome'], l['bairro'] or 'Orla')
    if l['tipo'] == 'loja':                                    # dentro da loja: dinheiro do caixa e mercadoria
        coisa(o, 0, 'Dinheiro', GRANA, 3.5, 2.55, 1.25, 20, nome, 1.6, Valor=random.randint(180, 650))
        for k, (n, m, v, e) in enumerate(VENDE.get(l['tema'], [])):
                q = -1 if k % 2 else 1; coisa(o, 0, n, m, q * 6.32, -2.5 + 1.1 * (k // 2), 1.075, 90 * q, nome, e, Valor=v)
        if l['tema'] not in DE24H: coisa(o, 14, 'Porta de aco', A(PM + 'porta_enrolar'), 0, -5.62, .12, 0, nome, colide=True, SoRoubo=False, Loja=1, centro=(0, -4.7, 1.2), Alcance=150.0, AbreH=8.1 if l['tema'] == 'loterica' else 6.0)      # fecha a noite; por dentro da para levantar
        q = 1 if l['tema'] == 'loterica' else -1; camera(o, q * 6.4, 4.85, 2.75, -90 - 45 * q, nome, escala.TETO)      # loterica: na esquerda fica a sala do cofre
        if l['tema'] in LOJA: coisa(o, 5, l['nome'], None, .5, 2.0, 1.2, 0, nome, centro=(.5, 2.2, 1.3), SoRoubo=False, Loja=LOJA[l['tema']], Alcance=260.0, SoPaz=l['tema'] == 'loterica')
        if l['tema'] == 'depart':          # mostruario no balcao
            for m, x, g in ((MO('alicate'), -1.5, 90), (A(PM + 'chave_fenda'), -1.0, 20), (A(PM + 'chave_fenda'), -.8, 35), (A(PM + 'pendrive'), -.3, 15), (A(PM + 'pendrive'), -.15, 60)): malha_em(o, m, x, 2.5, 1.25, g, 'Mostruario', nome, colide=False)
        if l['tema'] == 'loterica': semlugar.append((nome, 'loterica nao tem porta dos fundos')); continue
        if not l.get('fundos', True): semlugar.append((nome, 'sem espaco no layout')); continue
        # cabe um beco atras? longe da rua e com no maximo 2 casas no caminho
        pts = [o.xy(x, y) for x in (-8, -4, 0, 4, 8) for y in (6, 9, 12, 14.5, 16.5)]
        if min(map(dist_rua, pts)) < .8: semlugar.append((nome, 'rua')); continue
        inv = lambda x, y: ((x - l['x']) * o.ca + (y - l['y']) * o.sa, -(x - l['x']) * o.sa + (y - l['y']) * o.ca)
        casas = []
        for p in L['predios'] + [q for q in L['locais'] if q is not l]:
            if abs(p['x'] - l['x']) > 45 or abs(p['y'] - l['y']) > 45: continue
            w, d = L['tam_predios'][p['tipo']]; dentro = any(-9 < a < 9 and 5.6 < b < 16.6 for a, b in (escala.vinda(l, *inv(*c)) for c in cantos(p, w, d))); w, d = w * p.get('f', 1.0), d * p.get('f', 1.0)
            c, s = math.cos(p['ang']), math.sin(p['ang'])
            if dentro or any(abs((x - p['x']) * c + (y - p['y']) * s) < w / 2 and abs(-(x - p['x']) * s + (y - p['y']) * c) < d / 2 for x, y in pts): casas.append(p)
        if len(casas) > 4 or any('nome' in p for p in casas): semlugar.append((nome, 'casas %d' % len(casas))); continue
        ig = [por_xy[k] for k in ((round(V(p['x'], p['y'], 0).x), round(V(p['x'], p['y'], 0).y)) for p in casas) if k in por_xy]
        zs = [h[1] - l['z'] for x in (-8, -4, 0, 4, 8) for y in (12, 14.5, 16.3) for h in [raio(*o.xy(x, y), l['z'] + 3, l['z'] - 5, ig)] if h]
        zi = [h[1] - l['z'] for x in (-6, 0, 6) for y in (6.5, 8.5, 11) for h in [raio(*o.xy(x, y), l['z'] + 3, l['z'] - 5, ig)] if h]
        if not zs or max(zs) > .35 or max(zi or [0]) > .3 or min(zs) < -2.1: semlugar.append((nome, 'chao %.1f a %.1f' % (min(zs or [9]), max(zs or [9])))); continue
        tirados += [p['tipo'] for p in casas]; AS.destroy_actors(ig); zb = max(-.32, min(.1, max(zs) + .04))
        malha_em(o, A(PM + 'anexo'), 0, 0, 0, 0, 'Anexo ' + nome, nome); malha_em(o, A(PM + 'beco'), 0, 0, zb, 0, 'Beco ' + nome, nome)
        cx, cy = escala.centro(l); fr = PREDIO[(round(V(cx, cy, 0).x), round(V(cx, cy, 0).y))]; fr.tags = list(set([str(q) for q in fr.tags] + ['Fundos'])); troca_malha(fr, '/Game/Mapa/Modelos/SM_loja_comida_fundos' if 'comida' in fr.static_mesh_component.static_mesh.get_name() else '/Game/Mapa/Modelos/SM_loja_fundos')
        al = alarme(o, -1.9, 11.5, 1.4, 180, nome)
        ref = {'armas': 1, 'joia': 1, 'farmacia': 2, 'oficina': 2, 'roupa': 2}.get(l['tema'], 0)
        if ref == 0 and l['bairro'] in VERM: ref = 1            # area vermelha: porta reforcada
        coisa(o, 2, 'Porta dos fundos', A(PM + 'porta_fundos'), -3.5, 11.42, .13, 0, nome, centro=(-3, 11.42, 1.2), colide=True, Trancada=True, Reforco=ref, Alarme=al, Abre=-100.0)
        interna(o, -3.5, 5.35, .13, 0, nome, 100.0, 'Porta da frente'); saida(o, -3, 5.53, 2.42, 90, nome)
        interna(o, -4.2, 6.4, .13, 90, nome, 100.0, 'Porta do estoque'); interna(o, -4.2, 9.0, .13, 90, nome, 100.0, 'Porta da copa'); interna(o, -.3, 8.7, .13, 0, nome, -100.0, 'Porta do deposito'); interna(o, 2.6, 9.4, .13, 90, nome, -100.0, 'Porta do escritorio')
        for x, y, g in ((-4.8, 7.9, 90), (-1.3, 8.1, 0), (-1.3, 7.3, 90), (3.4, 11.0, 0)): caixote(o, x, y, .12, g, nome)
        rr = random.randint; luxo = l['tema'] in ('joia', 'armas')
        solta(o, [('TV', TV, -5.5, 5.95, .88, 180, 1, 900), ('Caixa de mercadoria', MALA, -4.65, 5.95, .88, 0, .6, rr(200, 500)), ('Caixa de mercadoria', MALA, -4.8, 7.9, .25, 90, .6, rr(300, 700)),
                  ('Micro-ondas', A(PM + 'microondas'), -5.9, 10.75, .88, 0, 1, 450), ('Celular', CEL, -5.2, 10.6, .88, 20, 1, 550), ('Dinheiro', GRANA, -4.85, 10.7, .88, 60, 1.3, rr(80, 300)),
                  ('Notebook', NOTE, -1.4, 5.95, .88, 0, 1, 1000), ('Mala', MALA, -.6, 5.95, .88, 0, .7, 600), ('Caixa de mercadoria', MALA, -1.3, 8.1, .25, 0, .6, rr(300, 700)),
                  ('Tablet', NOTE, 2.15, 6.85, .88, -90, .8, 700), ('Relógio de luxo', PULS, 2.15, 7.45, .88, 0, 1.3, 1300 if luxo else 700), ('Fone de ouvido', CEL, 2.15, 8.1, .88, 10, 1, 250), ('Celular', CEL, -1.3, 7.3, .25, 0, 1, 500),
                  ('Notebook', NOTE, 4.6, 10.6, .88, 180, 1, 1200), ('Dinheiro', GRANA, 4.0, 10.5, .88, 10, 1.5, rr(200, 500)), ('Colar de brilhantes' if luxo else 'Colar de perolas', COLAR, 3.4, 11.0, .25, 0, 1, 3200 if luxo else 1400)], nome)
        coisa(o, 22, 'Computador', A(PM + 'computador'), 5.12, 10.62, .87, 180, nome, centro=(5.0, 10.2, 1.1), Valor=rr(2000, 7000) * (2 if luxo else 1), Alcance=230.0)
        coisa(o, 3, 'Cofre', COFRE, 6.38, 6.2, .13, -90, nome, colide=True, centro=(6.0, 6.3, .6), Valor=random.randint(2500, 6000) * (2 if luxo else 1))
        camera(o, -2.05, 11.0, escala.H_ANEXO - .25, -125, nome); protege(o, nome); armario(o, 3.4, 5.95, .13, 180, nome, True); armario(o, -6.45, 9.2, .13, 90, nome, False)
        for x in (3.2, 6.0): coisa(o, 4, 'Lixeira', MO('lixeira'), x, 15.6, zb, -90, nome, colide=True, Alcance=260.0, SoRoubo=False)
        [luz(o, x, 8.5, escala.H_ANEXO - .45, 20, 780, (255, 240, 215), 'Luz ' + n_, nome) for x, n_ in ((-5.0, 'estoque'), (-.6, 'deposito'), (4.7, 'escritorio'))]; luz(o, -3, 12.3, 2.4, 20, 900, (255, 190, 120), 'Luz do beco', nome)
        feitos.append((i, nome, zb))
    if l['tema'] == 'banco':
        z = 1.22; cofre_banco(o, nome)
        for x in (-6, -2, 2, 6): coisa(o, 5, 'BANCO', None, x, 4.7, z, 0, nome, centro=(x, 4.9, z + 1.1), SoRoubo=False, SoPaz=True, Loja=23, Alcance=230.0)
        coisa(o, 22, 'Computador do banco', A(PM + 'computador'), 12.95, 14.85, .76, 0, nome, centro=(12.9, 14.6, 1.0), Valor=random.randint(20000, 40000), Alcance=230.0)
        for x in (-6, -2, 2, 6): coisa(o, 0, 'Dinheiro', GRANA, x - .8, 5.15, z + 1.16, 0, nome, 2.0, Valor=random.randint(700, 1500), Alcance=260.0)
    if l['tema'] == 'museu':
        fundos_museu(o, nome); camera(o, 7.5, 5.0, 4.0, -135, nome); camera(o, -7.5, -5.0, 4.0, 45, nome)
        coisa(o, 0, 'Colar historico', COLAR, 5.0, -3.0, 2.34, 0, nome, 1.2, Valor=6000); coisa(o, 0, 'Pulseira antiga', PULS, 6.0, -3.0, 2.34, 0, nome, 1.6, Valor=3500)
    if l['tema'] == 'carro': coisa(o, 5, l['nome'], None, 0, -8.6, 1.2, 0, nome, centro=(0, -9.0, 1.3), SoRoubo=False, Loja=7, Alcance=420.0)
    if l['tema'] in ('ferragem', 'armas'):
        for k, m in enumerate([FURA, MO('alicate'), MO('lockpick')] if l['tema'] == 'ferragem' else [A('/Game/Weapons/Pistol/Meshes/SM_Pistol'), MO('mp5'), MO('ak47')]): malha_em(o, m, -1.4 + k * .9, 2.55, 1.25 if l['tema'] == 'ferragem' else 1.27, 90 * (k != 1), 'Mostruario', nome, colide=False)
    if l['tema'] == 'farmacia':
        for k in range(5): malha_em(o, MO('bandagem'), -1.75 + k * .3, 2.5, 1.25, 0, 'Mostruario', nome, colide=False)
    if l['tema'] == 'bebida':
        for k in range(9): malha_em(o, MO('agua'), -1.85 + k * .26, 2.5, 1.25, 0, 'Mostruario', nome, colide=False)
    if l['tema'] in ('ferragem', 'bebida', 'farmacia'):
        for a in atores:
            if isinstance(a, unreal.TextRenderActor) and a.get_actor_label().startswith('Placa ') and (a.get_actor_location() - V(l['x'], l['y'], l['z'])).length() < 900: a.text_render.set_text(l['nome']); a.text_render.set_world_size(82); a.set_actor_label('Placa ' + l['nome'])
    if l['tema'] == 'hospital':
        x, y = o.xy(0, -14); h = raio(x, y, l['z'] + 2.5, l['z'] - 4); p = guarda(AS.spawn_actor_from_class(unreal.TargetPoint, V(x, y, (h[1] if h else l['z']) + 1.1), R(o.g - 90), False), 'Saida do hospital', 'Jogo'); p.tags = ['SaidaHospital']
# as cameras de cada lugar apagam junto com a caixa de alarme dele (funcao CalaSe em coisa.bp)
_c = [a for a in AS.get_all_level_actors() if a.get_class().get_name() == 'BP_Coisa_C' and str(a.get_folder_path()).startswith('Becos')]; _al = {}
for a in _c:
    if a.get_editor_property('Tipo') == 1: _al.setdefault(str(a.get_folder_path()), a)
_n = [a for a in _c if a.get_editor_property('Tipo') == 17 and str(a.get_folder_path()) in _al]
for a in _n: a.set_editor_property('Alarme', _al[str(a.get_folder_path())])
log('cameras ligadas a caixa de alarme', len(_n)); log('becos', len(feitos), [n for _, n, _ in feitos]); log('casas retiradas', tirados); log('so pela frente', semlugar)

# ------------------------------------------------ casas: 4 do jogador (0 = a do comeco) e as que da para roubar com morador dentro
def tira_casa(p):
    k = (round(V(p['x'], p['y'], 0).x), round(V(p['x'], p['y'], 0).y))
    if k in por_xy: AS.destroy_actors([por_xy.pop(k)]); return True
    return False


por_xy = {(round(a.get_actor_location().x), round(a.get_actor_location().y)): a for a in AS.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and not str(a.get_folder_path()).startswith('Becos')}
velhas = []
_g = os.path.join(A0, 'casas.json')
if os.path.exists(_g): velhas = json.load(open(_g, encoding='utf-8'))      # ja foram trocadas numa rodada anterior
MOVEIS = dict(sofa=MO('sofa'), mesa=MO('mesa'), cama=MO('cama'), bancada=MO('bancada'), caixa=MO('caixa'))


def casa(p, n, nome):
    """n >= 0: casa que se compra (numero em CasaNome); -1: casa com morador"""
    l = dict(nome=nome, bairro=p.get('bairro'), x=p['x'], y=p['y'], ang=p['ang'], z=p['z'], casa=n, indice=p.get('indice', -1)); o = Local(l); pa = 'Casa ' + nome; tira_casa(p)
    malha_em(o, A(PM + 'casa'), 0, 0, 0, 0, 'Casa ' + nome, pa); k = dict(Casa=n, SoRoubo=False) if n >= 0 else dict(Trancada=True, Reforco=1 if l['bairro'] in VERM else 0)
    coisa(o, 2, 'Porta da frente', A(PM + 'porta_casa'), -4, -4.9, .16, 0, pa, centro=(-3.5, -5.0, 1.2), colide=True, Abre=100.0, **k)
    coisa(o, 2, 'Porta da garagem', A(PM + 'porta_garagem'), 2.9, -4.95, .16, 0, pa, centro=(4.7, -5.0, 1.2), colide=True, Abre=-100.0, Alcance=300.0, **k)
    malha_em(o, MOVEIS['sofa'], -5.2, -1.9, .16, -90, 'Sofa', pa); malha_em(o, MOVEIS['mesa'], -.5, -.9, .16, 0, 'Mesa', pa); malha_em(o, MOVEIS['mesa'], -5.2, .75, .16, 0, 'Mesa da TV', pa); malha_em(o, MOVEIS['cama'], -5.7, 3.2, .16, 0, 'Cama', pa)
    for x, y in ((-2.3, -1.9), (-2.3, 3.1), (4.7, 0)): luz(o, x, y, escala.H_CASA - .4, 20, 950, (255, 232, 200), 'Luz ' + nome, pa, 4000.0)
    if n >= 0:
        coisa(o, 7, 'Notebook', NOTE, -.5, -.9, .86, 180, pa, NOTE_ESC, centro=(0, 0, 1.0), Casa=n, SoRoubo=False, Alcance=260.0); malha_em(o, TV, -5.2, .75, .85, 0, 'TV', pa, colide=False)
        coisa(o, 12, 'Cama', None, -5.7, 3.2, .7, 0, pa, centro=(-4.7, 3.2, .9), Casa=n, SoRoubo=False)
        x, y = o.xy(-1.2, -8.2); h = raio(x, y, p['z'] + 2, p['z'] - 4); coisa(o, 8, 'Encomenda', MOVEIS['caixa'], -1.2, -8.2, (h[1] if h else p['z']) - p['z'], 15, pa, Casa=n, SoRoubo=False, Alcance=260.0)
        t = guarda(AS.spawn_actor_from_class(unreal.TargetPoint, o.v(4.7, -.9, .16), R(o.g - 90), False), 'Vaga %d' % n, pa); t.tags = ['Vaga%d' % n]
    else:
        for tp, nm, m, x, y, z, g, e, v in ((0, 'TV', TV, -5.2, .75, .85, 0, 1, 900), (0, 'Notebook', NOTE, -.5, -.9, .86, 160, 1.5, 1200), (0, 'Celular', CEL, -.95, -.7, .87, 30, 1, 600), (0, 'Dinheiro', GRANA, 0, -.65, .86, 0, 1.5, random.randint(200, 900)), (0, 'Colar de perolas', COLAR, .9, 4.4, .95, 0, 1, 2100), (0, 'Pulseira de ouro', PULS, 1.3, 4.4, .95, 0, 1.4, 1400), (0, 'Mala', MALA, 6.3, 3.6, .16, 0, 1, 700), (0, 'Micro-ondas', A(PM + 'microondas'), 1.45, -4.45, 1.08, 180, 1, 450)): coisa(o, tp, nm, m, x, y, z, g, pa, e, Valor=v)
        malha_em(o, A(PM + 'cozinha'), 1.25, -4.45, .16, 180, 'Cozinha', pa); malha_em(o, A(PM + 'mesa_receptador'), 1.1, 4.4, .13, 0, 'Comoda', pa); armario(o, -2.2, 4.55, .16, 0, pa, True); armario(o, 2.0, -3.25, .16, -90, pa, False); coisa(o, 3, 'Cofre', COFRE, 2.0, 2.0, .16, -90, pa, centro=(1.7, 2.0, .6), colide=True, Valor=random.randint(1800, 4200))
    return l


velhas = [q for q in velhas if not q.get('condo')]
if velhas: CASAS = [casa(dict(q, indice=len(L['locais']) + i - 1 if i else q['indice']), q['casa'], q['nome']) for i, q in enumerate(velhas)]
else:
    c2 = [p for p in L['predios'] if p['tipo'] == 'casa_2' and 0 < dist_rua(Local(p).xy(4.7, -8.6)) < 6 and (round(V(p['x'], p['y'], 0).x), round(V(p['x'], p['y'], 0).y)) in por_xy]
    livre = lambda p: not any(q is not p and math.dist((p['x'], p['y']), (q['x'], q['y'])) < 26 and any(-7.6 < (x - p['x']) * math.cos(p['ang']) + (y - p['y']) * math.sin(p['ang']) < 7.6 and -10 < -(x - p['x']) * math.sin(p['ang']) + (y - p['y']) * math.cos(p['ang']) < 5.4 for x, y in cantos(q, *L['tam_predios'][q['tipo']])) for q in L['predios'] + L['locais'])
    c2 = [p for p in c2 if livre(p)]; log('casas candidatas', len(c2)); perto = lambda x, y: min(c2, key=lambda p: math.dist((p['x'], p['y']), (x, y)))
    esc = [dict(L['locais'][2])]; CASAS = [casa(dict(L['locais'][2], indice=2), 0, 'Minha Casa')]; k = len(L['locais'])
    for n, nm, x, y in ((1, 'Casa do Lago', 846, 246), (2, 'Casa do Parque', 1557, 333), (3, 'Casa da Praia', 596, 797)): p = perto(x, y); c2.remove(p); esc.append(p); CASAS.append(casa(dict(p, indice=k), n, nm)); k += 1
    random.shuffle(c2); c2.sort(key=lambda p: p['bairro'] not in VERM); n = 0
    for p in c2:
        if n == 7: break
        if all(math.dist((p['x'], p['y']), (q['x'], q['y'])) > 140 for q in esc): esc.append(p); CASAS.append(casa(dict(p, indice=k), -1, 'Casa em ' + p['bairro'])); k += 1; n += 1
# ---- condominio Vila Serena (Centro Historico): 8 casas em volta de uma rua fechada; para mudar de lugar, troque 'condominio' em mapa/layout.py (ponto da portaria e direcao para dentro)
SITIO = dict(L['condominio']); co = Local(dict(SITIO, z=0, nome='Condominio Vila Serena', bairro='Centro Historico'))
def no_condo(x, y, f=0.0): dx, dy = x - SITIO['x'], y - SITIO['y']; a, c = dx * co.ca + dy * co.sa, -dx * co.sa + dy * co.ca; return -f < a < CW + f and abs(c) < CD / 2 + f
saem = [p for p in L['predios'] if any(no_condo(*q, 1.0) for q in cantos(p, *L['tam_predios'][p['tipo']]))]; log('condominio: construcoes retiradas', sum(tira_casa(p) for p in saem), 'de', len(saem))
def tira_plantas(dentro):
    n = 0
    for a in AS.get_all_level_actors():
        if str(a.get_folder_path()).startswith(('Becos', 'Cidade')): continue
        for h in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            ids = []
            for i in range(h.get_instance_count()):
                t = h.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t
                if dentro(t.translation.x / 100 + OX, t.translation.y / 100 + OY): ids.append(i)
            if ids: h.remove_instances(ids); n += len(ids); log('  tirei', len(ids), a.get_actor_label())
    return n


def no_beco(x, y):      # arvore dentro do anexo ou do beco atras da loja
    for f in feitos:
        l = L['locais'][f[0]]; dx, dy = x - l['x'], y - l['y']; a, b = dx * math.cos(l['ang']) + dy * math.sin(l['ang']), -dx * math.sin(l['ang']) + dy * math.cos(l['ang'])
        a, b = escala.vinda(l, a, b)
        if -12.5 < a < 12.5 and 5 < b < 18.5: return True
    for l in L['locais']:
        if l['tema'] in ('banco', 'museu'):
            dx, dy = x - l['x'], y - l['y']; a, b = dx * math.cos(l['ang']) + dy * math.sin(l['ang']), -dx * math.sin(l['ang']) + dy * math.cos(l['ang'])
            if 3 < a < 16 and 9 < b < 20.5: return True
    return False


tira_plantas(lambda x, y: no_condo(x, y, 1.5) or no_beco(x, y))
zs = [h for x in range(0, 75, 6) for y in range(-22, 23, 6) for h in [raio(*co.xy(x, y), 60, -5)] if h]; log('chao do condominio', min(q[1] for q in zs), max(q[1] for q in zs), sorted({q[0] for q in zs})); co.l['z'] = max(q[1] for q in zs) + .05; zc = co.l['z']
malha_em(co, A(PM + 'condominio'), 0, 0, 0, 0, 'Condominio Vila Serena', 'Condominio')
rz = [raio(*co.xy(x, 0), 60, -5)[1] - zc for x in (-1.2, -2.6, -3.6, -4.6, -5.4)]; log('entrada, altura da rua', [round(v, 2) for v in rz]); RA = malha.Malha(); ps = [(0.0, .0)] + [(x, v + .04) for x, v in zip((-1.2, -2.6, -3.6, -4.6), rz)] + [(-5.4, rz[4] - .02)]
for (x1, z1), (x2, z2) in zip(ps, ps[1:]): RA.face([(x1, -4.0, z1), (x1, 4.0, z1), (x2, 4.0, z2), (x2, -4.0, z2)], 'asfalto', (0, 0, 1))
malha.salvar(RA, PM + 'condominio_rampa', mat, nanite=False); malha_em(co, A(PM + 'condominio_rampa'), 0, 0, 0, 0, 'Rampa do condominio', 'Condominio')
tx = guarda(AS.spawn_actor_from_class(unreal.TextRenderActor, co.v(-.14, 0, 3.95), R(co.g + 180), False), 'Placa condominio', 'Condominio'); c = tx.text_render
for q, w in dict(text='CONDOMÍNIO VILA SERENA', world_size=46.0, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=255, g=225, b=160, a=255)).items(): c.set_editor_property(q, w)
for x in (20.5, 45.5, 70.5): luz(co, x, 0, 4.6, 45, 1700, (255, 205, 150), 'Luz do condominio', 'Condominio', 9000.0)
camera(co, .6, -4.0, 3.45, 0, 'Condominio'); camera(co, 37.2, 5.1, 4.3, -90, 'Condominio')
# ---- delegacia (saida da prisao) e servico de reboque (carro apreendido), lado a lado no Centro; para mudar de lugar, troque 'delegacia' em mapa/layout.py (centro do patio, frente em -y)
DELEGACIA = dict(L['delegacia']); de = Local(dict(DELEGACIA, z=0, nome='Delegacia', bairro='Centro Historico'))
def na_dele(x, y, f=0.0): dx, dy = x - DELEGACIA['x'], y - DELEGACIA['y']; return abs(dx * de.ca + dy * de.sa) < 22 + f and abs(-dx * de.sa + dy * de.ca) < 12 + f
saem = [p for p in L['predios'] if any(na_dele(*q, .5) for q in cantos(p, *L['tam_predios'][p['tipo']]))]; log('delegacia: construcoes retiradas', sum(tira_casa(p) for p in saem), 'de', len(saem)); tira_plantas(lambda x, y: na_dele(x, y, 1.8))
zs = [h for x in range(-22, 23, 4) for y in range(-12, 13, 4) for h in [raio(*de.xy(x, y), 60, -5)] if h]; log('chao da delegacia', min(q[1] for q in zs), max(q[1] for q in zs), sorted({q[0] for q in zs})); de.l['z'] = max(q[1] for q in zs) + .05; zd = de.l['z']
rz = [raio(*de.xy(0, y), 60, -5)[1] - zd for y in (-12.8, -13.6, -14.2)]; log('frente da delegacia, altura', [round(v, 2) for v in rz]); RA = malha.Malha(); ps = [(-12.0, 0.0), (-12.8, rz[0] + .04), (-13.6, rz[1] + .03), (-14.2, rz[2] - .03)]
for (y1, z1), (y2, z2) in zip(ps, ps[1:]): RA.face([(-22, y2, z2), (22, y2, z2), (22, y1, z1), (-22, y1, z1)], 'asfalto', (0, 0, 1))
malha.salvar(RA, PM + 'delegacia_rampa', mat, nanite=False)
for m, x, y, n in (('patio_policia', 0, 0, 'Patio'), ('delegacia_rampa', 0, 0, 'Rampa da delegacia'), ('delegacia', -11.5, 5.4, 'Delegacia'), ('reboque', 13.0, 5.6, 'Servico de reboque')): malha_em(de, A(PM + m), x, y, 0, 0, n, 'Delegacia')
for t, x, y, z, w, cor in (('DELEGACIA DE POLÍCIA', -11.5, -1.0, 6.85, 95.0, (255, 255, 255)), ('SERVIÇO DE REBOQUE', 13.0, -.19, 4.42, 82.0, (255, 225, 160))):
    q0 = guarda(AS.spawn_actor_from_class(unreal.TextRenderActor, de.v(x, y, z), R(de.g - 90), False), 'Placa ' + t, 'Delegacia'); c = q0.text_render
    for q, v in dict(text=t, world_size=w, horizontal_alignment=unreal.HorizTextAligment.EHTA_CENTER, vertical_alignment=unreal.VerticalTextAligment.EVRTA_TEXT_CENTER, text_render_color=unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255)).items(): c.set_editor_property(q, v)
coisa(de, 5, 'Falar com o atendente', None, 14.5, 7.6, 1.2, 0, 'Delegacia', centro=(14.5, 7.8, 1.3), SoRoubo=False, Loja=19, Alcance=260.0)
a = guarda(AS.spawn_actor_from_class(unreal.SkeletalMeshActor, de.v(14.5, 9.3, .13), R(de.g + 180), False), 'Atendente do reboque', 'Delegacia'); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(A('/Game/Pessoas/Modelos/SKM_Male_Adult_18')); c.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE)
c.set_editor_property('animation_data', unreal.SingleAnimationPlayData(A('/Game/Pessoas/Animacoes/A_m_idle_waiting_01'), True, True, 0, 1)); c.set_editor_property('ld_max_draw_distance', 6000.0)
t = guarda(AS.spawn_actor_from_class(unreal.TargetPoint, de.v(-11.5, -4.2, 1.1), R(de.g - 90), False), 'Saida da delegacia', 'Delegacia'); t.tags = ['SaidaDelegacia']
for k, (x, y) in enumerate(((2.0, 2.0), (17.1, -5.6), (20.0, -5.6))): t = guarda(AS.spawn_actor_from_class(unreal.TargetPoint, de.v(x, y, .05), R(de.g - 90), False), 'Vaga do reboque %d' % k, 'Delegacia'); t.tags = ['VagaReboque%d' % k]
for x, y, z in ((-21.6, -10.6, 4.7), (21.6, -10.6, 4.7), (-11.5, -4.0, 2.9), (13.0, 5.6, 4.0), (2.0, 4.0, 4.2)): luz(de, x, y, z, 30, 1400, (255, 225, 190), 'Luz da delegacia', 'Delegacia', 8000.0)
ic = len(L['locais']) + len(CASAS) - 1; CONDO = []
for k in range(8):
    x, y = co.xy(12.0 + 17.0 * (k % 4), 14.5 if k < 4 else -14.5); CONDO.append(casa(dict(tipo='casa_2', x=x, y=y, z=zc + .02, ang=co.l['ang'] + (0 if k < 4 else math.pi), bairro='Centro Histórico', indice=ic), -1, 'Condominio casa %d' % (k + 1))); CONDO[-1].update(condo=True, vazia=k in (1, 4, 6))
json.dump(CASAS + CONDO, open(_g, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); log('casas', [(c['nome'], round(c['x']), round(c['y'])) for c in CASAS])

# moitas para se esconder: 3q_moitas.py (rodar depois deste)

# ------------------------------------------------ desmanche, mundo (hora, chuva, postes, mapa), sons do lugar e chao de seguranca
g = min((p for p in L['predios'] if p['tipo'].startswith('galpao')), key=lambda p: math.dist((p['x'], p['y']), (269, 731))); o = Local(dict(g, nome='DESMANCHE VEICULAR')); w, d = L['tam_predios'][g['tipo']]
cand = [o.xy(x, y) for x, y in ((0, -d / 2 - 6), (0, d / 2 + 6), (w / 2 + 6, 0), (-w / 2 - 6, 0))]; dx, dy = min(cand, key=lambda p: abs(dist_rua(p) - 1.0)); h = raio(dx, dy, g['z'] + 4, g['z'] - 5)
t = guarda(AS.spawn_actor_from_class(unreal.TargetPoint, V(dx, dy, (h[1] if h else g['z']) + .5), R(0), False), 'Desmanche', 'Jogo'); t.tags = ['Desmanche']; DESM = [(dx, dy)]
if L.get('desmanches'):          # patios de 3k_lojas.py; o ponto fica no portao
    AS.destroy_actor(t); DESM = []
    for q in L['desmanches']: o = Local(q); t = guarda(AS.spawn_actor_from_class(unreal.TargetPoint, o.v(0, -3.0, .6), R(0), False), 'Desmanche', 'Jogo'); t.tags = ['Desmanche']; DESM.append(o.xy(0, -3.0)); luz(o, 0, 2.6, 3.4, 40, 1300, (255, 225, 170), 'Luz do desmanche', 'Jogo', 8000.0)
for a in atores:
    if a.get_actor_label() == 'Sol': a.tags = ['Sol']; a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    if a.get_actor_label() == 'Neblina': a.tags = ['Neblina']
    if 'ResgateDoMar' in a.get_class().get_name(): AS.destroy_actor(a)
m = guarda(AS.spawn_actor_from_class(E.load_blueprint_class('/Game/Roubo/BP_Mundo'), unreal.Vector(0, 0, 0), R(0), False), 'Mundo', 'Jogo')
Ls = [(('%s - %s' % (l['nome'], l['bairro'])) if l['bairro'] else l['nome'], V(l['x'], l['y'], l['z']), 2 if l['tema'] == 'casa' else 0 if l['tipo'] in ('loja', 'banco') else 1) for l in L['locais']] + [(c['nome'], V(c['x'], c['y'], c['z']), 2 if c['casa'] >= 0 else 0) for c in CASAS[1:]] + [('Condomínio Vila Serena', co.v(CW / 2, 0, 0), 4)] + [('Desmanche veicular', V(x, y, 0), 3) for x, y in DESM] + [('Delegacia de polícia', de.v(-11.5, 5.4, 0), 6), ('Serviço de reboque', de.v(13.0, 5.6, 0), 5)]
assert all(c['indice'] == len(L['locais']) + i for i, c in enumerate(CASAS[1:]))
for q, v in dict(Lugar=[x[0] for x in Ls], LugarPos=[x[1] for x in Ls], LugarTipo=[x[2] for x in Ls], LugarVal=[0] * len(Ls), LugarVolta=[0.0] * len(Ls), Postes=[V(x + 2.4 * math.sin(a), y - 2.4 * math.cos(a), z + 7.8) for x, y, z, a in L['postes']], Portas=[Local(l).v(0, -5.0, .15) for l in L['locais'] if l['tipo'] in ('loja', 'banco')]).items(): m.set_editor_property(q, v)


def som(p, n, raio_, vol):
    a = guarda(AS.spawn_actor_from_class(unreal.AmbientSound, p, R(0), False), 'Som ' + n, 'Sons'); c = a.audio_component; c.set_sound(A('/Game/Roubo/Sons/' + n)); c.set_editor_property('volume_multiplier', vol); c.set_editor_property('override_attenuation', True)
    s = c.get_editor_property('attenuation_overrides'); s.set_editor_property('falloff_distance', raio_ * 100.0); s.set_editor_property('attenuation_shape_extents', unreal.Vector(raio_ * 25.0, 0, 0)); c.set_editor_property('attenuation_overrides', s)


for l in L['locais']:
    if l['tipo'] in ('loja', 'banco'): som(Local(l).v(0, 0, 2), 'amb_restaurante_loop' if l['tema'] in ('pizza', 'lanche', 'burger', 'restaurante', 'mar') else 'amb_loja_loop', 11, .55)
for r in L['rotatorias']: som(V(*r['c'], r['z'] + 3), 'amb_pessoas_loop', 60, .5)
for x, y in ((180, 1020), (400, 950), (700, 960), (1100, 1020), (960, 720), (1250, 380), (1260, 640), (1430, 980), (1970, 700), (1970, 330), (400, 30), (100, 170), (60, 530), (1030, 90)): som(V(x, y, 2), 'amb_praia_loop', 110, .7)
c = guarda(AS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -1600), R(0), False), 'ChaoDeSeguranca', 'Jogo'); c.static_mesh_component.set_static_mesh(A('/Engine/BasicShapes/Cube')); c.set_actor_scale3d(unreal.Vector(L['tam'][0] * 1.6, L['tam'][1] * 2.2, 2)); c.set_actor_hidden_in_game(True); c.static_mesh_component.set_editor_property('can_ever_affect_navigation', False)

# receptadores, balconistas que barram a porta e a vaga da concessionaria: 3i_extras.py (rodar depois deste e de cidade/3_povoar.py)

# ------------------------------------------------ camera da tela inicial e navegacao
r = L['rotatorias'][0]; x, y = r['c'][0] - 62, r['c'][1] + 58
c = guarda(AS.spawn_actor_from_class(unreal.CameraActor, V(x, y, r['z'] + 27), unreal.Rotator(0, -13, -43), False), 'Camera da tela inicial', 'Jogo'); c.tags = ['CameraMenu']; c.camera_component.set_editor_property('constrain_aspect_ratio', False); c.camera_component.set_field_of_view(80)
n = guarda(AS.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 1500), R(0), False), 'AreaDosPoliciais', 'Jogo'); n.set_actor_scale3d(unreal.Vector(L['tam'][0] / 2, L['tam'][1] / 2, 30)); log('navegacao', [round(v) for v in n.get_actor_bounds(False)[1].to_tuple()])
unreal.EditorLoadingAndSavingUtils.save_map(mundo, '/Game/Mapa/Ilhas'); log('becos prontos, atores', len(AS.get_all_level_actors()))