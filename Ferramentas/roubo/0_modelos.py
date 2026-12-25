# -*- coding: utf-8 -*-
"""ROUBO 0 (rodar.ps1 roubo/0_modelos.py -Editor): modelos feitos por codigo (casa que se compra, chuva, quadro de efeito, portas) e o icone do desmanche."""
import os, sys, unreal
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


def camera():                # camera de seguranca; a lente olha para +X
    M = malha.Malha(); M.caixa(0, 0, -.07, .34, .13, .14, 'branco', fundo=True); M.caixa(.04, 0, .075, .42, .17, .02, 'branco', fundo=True); M.caixa(.18, 0, -.05, .03, .1, .1, 'escuro', fundo=True); M.caixa(.2, 0, -.022, .02, .045, .045, 'cobre', fundo=True); M.caixa(.197, .042, .03, .012, .018, .018, 'vermelho', fundo=True); M.caixa(-.1, 0, .09, .05, .05, .22, 'escuro', fundo=True); return M


for n, m, nan in (('armario', armario(), False), ('armario_aberto', armario(True), False), ('camera', camera(), False), ('casa', malha.casa_nossa(), True), ('quadro', malha.quadro(), False), ('chuva', malha.cortina(), False), ('porta_casa', folha(1.0, 2.1, 'madeira'), False), ('porta_garagem', folha(3.6, 2.5, 'chapa'), False), ('porta_enrolar', enrolar(2.7, 3.0), False)):
    malha.salvar(m, '/Game/Roubo/Modelos/SM_' + n, mat, nanite=nan, colisao=n not in ('quadro', 'chuva'))
for arq, n in (('icone_desmanche', 'T_IconeDesmanche'), ('icone_orelha', 'T_Orelha'), ('icone_condominio', 'T_IconeCondominio'), ('icone_itens', 'T_Itens')):
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = os.path.join(A, arq + '.png'), '/Game/Roubo/Fx', n; t.automated = t.replace_existing = True; t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = E.load_asset('/Game/Roubo/Fx/' + n); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON); x.set_editor_property('never_stream', True); E.save_loaded_asset(x, False)
for n in ('T_Smoke_SubUV', 'T_Fire_SubUV', 'T_Explosion_SubUV'): x = E.load_asset('/Game/Roubo/Fx/' + n); unreal.log('MAPA %s %s' % (n, (x.blueprint_get_size_x(), x.blueprint_get_size_y()) if x else None))
unreal.log('MAPA modelos do roubo ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()