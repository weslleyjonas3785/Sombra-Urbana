# -*- coding: utf-8 -*-
"""ROUBO 0 (rodar.ps1 roubo/0_modelos.py -Editor): modelos feitos por codigo (casa que se compra, chuva, quadro de efeito, portas) e o icone do desmanche."""
import math, os, sys, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..', 'mapa')); import malha
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
D = {'fx': '/Game/Roubo/Fx/M_Fumaca', 'chuva': '/Game/Roubo/Fx/M_Chuva', 'vidro_loja': '/Game/Mapa/Materiais/M_VidroLoja'}
mat = lambda n: E.load_asset(D.get(n, '/Game/Mapa/Materiais/MI_' + n))


def folha(w, h, m):          # porta com a dobradica em x=0
    M = malha.Malha(); M.caixa(w / 2, 0, 0, w - .02, .08, h - .02, m, fundo=True)
    for q in (-1, 1): M.caixa(w - .13, q * .08, h * .46, .14, .05, .05, 'cobre', fundo=True)
    return M


def enrolar(w, h):           # porta de aco das lojas fechadas, meio em x=0
    M = malha.Malha()
    for i in range(int(h / .16)): M.caixa(0, 0, i * .16, w, .07 if i % 2 else .1, .15, 'chapa', fundo=True)
    M.caixa(0, -.07, .02, .16, .06, .14, 'cobre', fundo=True); return M


def armario(aberto=False):   # guarda-roupa de 1,0 x 0,55 x 1,95, frente em -Y
    M = malha.Malha(); M.caixa(0, .26, 0, 1.0, .03, 1.95, 'madeira', fundo=True)
    for q in (-1, 1): M.caixa(q * .485, 0, 0, .03, .55, 1.95, 'madeira', fundo=True)
    for h in (.0, .62, 1.24, 1.92): M.caixa(0, 0, h, .96, .52, .03, 'madeira', fundo=True)
    for q in (-1, 1):
        if aberto: M.caixa(q * .5, -.5, .03, .03, .46, 1.88, 'madeira_clara', fundo=True)
        else: M.caixa(q * .245, -.265, .03, .48, .03, 1.88, 'madeira_clara', fundo=True); M.caixa(q * .05, -.3, .95, .025, .04, .16, 'cobre', fundo=True)
    for x, h, w in ((-.25, .65, .3), (.2, .65, .35), (-.2, 1.27, .4), (.25, 1.27, .25)): M.caixa(x, .02, h, w, .3, .2, 'cont_azul' if x < 0 else 'branco')
    return M


def alarme(aberto=False):    # caixa de alarme de parede, frente em -Y, encostada em y=0; aberto = tampa caida e fios cortados
    M = malha.Malha(); w, h, p = .3, .4, .11; M.caixa(0, -.01, 0, w, .02, h, 'chapa', fundo=True)
    for q in (-1, 1): M.caixa(q * (w / 2 - .008), -p / 2, 0, .016, p, h, 'chapa', fundo=True); M.caixa(0, -p / 2, 0 if q < 0 else h - .016, w, p, .016, 'chapa', fundo=True)
    if aberto:
        M.caixa(0, -.025, .05, .22, .012, .28, 'folha', fundo=True)                    # placa do circuito
        for x, z, a, b, m in ((-.06, .24, .06, .05, 'escuro'), (.05, .25, .05, .07, 'escuro'), (.05, .12, .07, .04, 'cobre'), (-.07, .1, .03, .06, 'azul_claro')): M.caixa(x, -.04, z, a, .025, b, m, fundo=True)
        for k, (x, m) in enumerate(((-.09, 'vermelho'), (-.05, 'amarelo'), (-.01, 'azul_claro'), (.05, 'vermelho'), (.09, 'branco'))):
            M.viga((x, -.04, .3 - .03 * k), (x * 1.2, -.13 - .02 * (k % 2), .17), .009, m); M.viga((x * 1.2, -.13 - .02 * (k % 2), .17), (x * 1.5, -.15, .02 - .04 * (k % 3)), .009, m)
        M.caixa(-.245, -.2, -.015, .02, .3, h, 'branco', yaw=.5, fundo=True)                # tampa pendurada na dobradica
        M.caixa(-.26, -.2, .22, .012, .13, .07, 'escuro', yaw=.5, fundo=True)
    else:
        M.caixa(0, -p - .008, 0, w + .01, .02, h + .01, 'branco', fundo=True); M.caixa(0, -p - .022, .25, .17, .012, .08, 'escuro', fundo=True)      # tampa e visor
        for i in range(12): M.caixa(-.045 + .045 * (i % 3), -p - .022, .07 + .042 * (i // 3), .032, .014, .03, 'chapa', fundo=True)
        M.caixa(.105, -p - .022, .19, .024, .016, .024, 'vermelho', fundo=True); M.caixa(.105, -p - .022, .13, .024, .016, .024, 'luz_farol', fundo=True); M.caixa(-.115, -p - .02, .18, .03, .02, .05, 'cobre', fundo=True)
    return M


def papelao():               # caixa aberta de .6 x .45; a mercadoria fica dentro, com a base em z=.12
    M = malha.Malha(); w, d, h = .62, .46, .3; M.caixa(0, 0, 0, w, d, .12, 'madeira_clara', fundo=True)
    for q in (-1, 1): M.caixa(q * w / 2, 0, 0, .015, d, h, 'madeira_clara', fundo=True); M.caixa(0, q * d / 2, 0, w, .015, h, 'madeira_clara', fundo=True); M.viga((q * w / 2, 0, h), (q * (w / 2 + .13), 0, h - .07), .012, 'madeira_clara')
    for q in (-1, 1): M.caixa(q * (w / 2 + .065), 0, h - .045, .14, d, .012, 'madeira_clara', fundo=True)
    return M


def barras():                # seis barras de ouro empilhadas
    M = malha.Malha()
    for z, xs in ((0, (-.1, 0, .1)), (.045, (-.05, .05)), (.09, (0,))):
        for x in xs: M.caixa(x, 0, z, .085, .22, .022, 'ouro', fundo=True); M.caixa(x, 0, z + .022, .072, .205, .022, 'ouro', fundo=True)
    return M


def tijolo():                # bloco de macos de dinheiro com cinta
    M = malha.Malha()
    for i in range(2):
        for j in range(2):
            for k in range(5): M.caixa(-.085 + .17 * i, -.04 + .08 * j, k * .03, .162, .074, .028, 'folha_clara', fundo=True); M.caixa(-.085 + .17 * i, -.04 + .08 * j, k * .03 - .0005, .035, .0755, .0295, 'branco', fundo=True)
    return M


def fagulha():                # leque de faiscas da furadeira, saindo para -Y
    import random; q = random.Random(5); M = malha.Malha()
    for i in range(46):
        g, h, c = q.uniform(0, 6.28), q.uniform(.15, .95), q.uniform(.18, .75); d = malha.norm((math.cos(g) * h, -1, math.sin(g) * h + .15)); a = q.uniform(.02, .25); w = .004; l = malha.norm(malha.X(d, (0, 0, 1)))
        p = [tuple(d[k] * r + l[k] * s for k in range(3)) for r, s in ((a, -w), (a, w), (a + c * .5, w), (a + c * .5, -w))]; M.face(p, 'luz_farol', (0, 0, 1)); M.face(p, 'luz_farol', (0, 0, -1))
    return M


def expositor():             # apoio do colar: base e encosto
    M = malha.Malha(); M.caixa(0, 0, 0, .2, .1, .012, 'escuro', fundo=True); M.caixa(0, .018, .012, .17, .012, .22, 'escuro', fundo=True); return M


def camera():                # camera de seguranca; a lente olha para +X
    M = malha.Malha(); M.caixa(0, 0, -.07, .34, .13, .14, 'branco', fundo=True); M.caixa(.04, 0, .075, .42, .17, .02, 'branco', fundo=True); M.caixa(.18, 0, -.05, .03, .1, .1, 'escuro', fundo=True); M.caixa(.2, 0, -.022, .02, .045, .045, 'cobre', fundo=True); M.caixa(.197, .042, .03, .012, .018, .018, 'vermelho', fundo=True); M.caixa(-.1, 0, .09, .05, .05, .22, 'escuro', fundo=True); return M


def chave_fenda():           # chave de fenda deitada, ponta em +X, 24 cm
    M = malha.Malha(); M.viga((-.12, 0, .016), (-.02, 0, .016), .028, 'vermelho'); M.viga((-.115, 0, .016), (-.1, 0, .016), .032, 'escuro'); M.viga((-.02, 0, .016), (.11, 0, .016), .008, 'chapa'); M.caixa(.115, 0, .012, .014, .012, .004, 'chapa', fundo=True); return M


def pendrive():              # 6 cm, conector em +X
    M = malha.Malha(); M.caixa(-.01, 0, 0, .04, .02, .009, 'vermelho', fundo=True); M.caixa(-.026, 0, .001, .008, .012, .0095, 'escuro', fundo=True); M.caixa(.019, 0, .0015, .018, .013, .006, 'chapa', fundo=True); return M


def computador():            # monitor, teclado e mouse; tela em -Y
    M = malha.Malha(); M.caixa(0, .1, 0, .26, .18, .015, 'escuro', fundo=True); M.caixa(0, .13, .015, .05, .04, .16, 'escuro', fundo=True); M.caixa(0, .1, .12, .56, .035, .34, 'escuro', fundo=True); M.caixa(0, .081, .14, .52, .006, .3, 'azul_claro', fundo=True)
    M.caixa(-.04, -.12, 0, .4, .13, .02, 'escuro', fundo=True)
    for j in range(3): M.caixa(-.04, -.16 + j * .04, .02, .37, .03, .006, 'chapa', fundo=True)
    M.caixa(.24, -.12, 0, .055, .09, .03, 'escuro', fundo=True); return M


def bau():                   # 1,10 x .62 x .60, frente em -Y
    M = malha.Malha(); M.caixa(0, 0, .03, 1.06, .58, .36, 'madeira', fundo=True); M.caixa(0, 0, .39, 1.1, .62, .05, 'madeira_clara', fundo=True); M.caixa(0, 0, .44, 1.08, .6, .1, 'madeira', fundo=True); M.caixa(0, 0, .54, 1.0, .5, .05, 'madeira', fundo=True)
    for x in (-.42, 0, .42): M.caixa(x, 0, .025, .06, .625, .525, 'chapa', fundo=True)
    M.caixa(0, -.32, .3, .13, .03, .15, 'cobre', fundo=True); M.caixa(0, -.336, .34, .025, .01, .05, 'escuro', fundo=True)
    for q in (-1, 1): M.caixa(q * .545, 0, .24, .03, .18, .04, 'cobre', fundo=True)
    return M


def fantasma(nome, cor):     # materiais de escolher local: azul pode, vermelho nao pode
    if E.does_asset_exist('/Game/Roubo/Modelos/' + nome): return
    ml = unreal.MaterialEditingLibrary; m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nome, '/Game/Roubo/Modelos', unreal.Material, unreal.MaterialFactoryNew()); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    c = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(*cor, 1)); o = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); o.set_editor_property('r', .55)
    ml.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR); ml.connect_material_property(o, '', unreal.MaterialProperty.MP_OPACITY); ml.recompile_material(m); E.save_loaded_asset(m, False)


fantasma('M_pode', (.03, .25, 1.6)); fantasma('M_nao_pode', (1.6, .03, .02))
for n, m, nan in (('chave_fenda', chave_fenda(), False), ('pendrive', pendrive(), False), ('computador', computador(), False), ('bau', bau(), False), ('armario_casa', armario(), False), ('barras', barras(), False), ('tijolo', tijolo(), False), ('expositor', expositor(), False), ('fagulha', fagulha(), False), ('alarme_fechado', alarme(), False), ('alarme_aberto', alarme(True), False), ('papelao', papelao(), False), ('armario', armario(), False), ('armario_aberto', armario(True), False), ('camera', camera(), False), ('casa', malha.casa_nossa(), True), ('quadro', malha.quadro(), False), ('chuva', malha.cortina(), False), ('porta_casa', folha(1.0, 2.1, 'madeira'), False), ('porta_garagem', folha(3.6, 2.5, 'chapa'), False), ('porta_enrolar', enrolar(2.7, 3.0), False)):
    malha.salvar(m, '/Game/Roubo/Modelos/SM_' + n, mat, nanite=nan, colisao=n not in ('quadro', 'chuva'))
for arq, n in (('icone_desmanche', 'T_IconeDesmanche'), ('icone_orelha', 'T_Orelha'), ('icone_condominio', 'T_IconeCondominio'), ('icone_itens', 'T_Itens')):
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = os.path.join(A, arq + '.png'), '/Game/Roubo/Fx', n; t.automated = t.replace_existing = True; t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = E.load_asset('/Game/Roubo/Fx/' + n); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON); x.set_editor_property('never_stream', True); E.save_loaded_asset(x, False)
for n in ('T_Smoke_SubUV', 'T_Fire_SubUV', 'T_Explosion_SubUV'): x = E.load_asset('/Game/Roubo/Fx/' + n); unreal.log('MAPA %s %s' % (n, (x.blueprint_get_size_x(), x.blueprint_get_size_y()) if x else None))
unreal.log('MAPA modelos do roubo ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()