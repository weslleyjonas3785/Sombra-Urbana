# -*- coding: utf-8 -*-
"""ROUBO 3h (rodar.ps1 roubo/3h_roda.py -Editor): traz a roda de itens (roda.py), o quadro de icones (icones.py) e o modelo da placa de colete."""
import os, sys, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..', 'mapa')); import malha
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
for arq, n in (('roda', 'T_Roda'), ('icone_itens', 'T_Itens'), ('fotos', 'T_Fotos'), ('icone_receptador', 'T_IconeReceptador'), ('seta', 'T_Seta'), ('carrinho', 'T_Carrinho'), ('hud_icones', 'T_Hud'), ('recept_tela', 'T_Recept'), ('loja_fotos', 'T_LojaFotos'), ('procurado', 'T_Procurado'), ('sucata', 'T_Sucata'), ('casinha', 'T_Casinha'), ('cartao', 'T_Cartao'), ('quadros', 'T_Quadros'), ('arte', 'T_Arte'), ('raros', 'T_Raros')):
    if os.environ.get('SO') and n not in os.environ['SO'].split(','): continue
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = os.path.join(A, arq + '.png'), '/Game/Roubo/Fx', n; t.automated = t.replace_existing = True; t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = E.load_asset('/Game/Roubo/Fx/' + n); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_BC7 if n in ('T_Roda', 'T_Fotos', 'T_Recept', 'T_LojaFotos', 'T_Procurado', 'T_Quadros', 'T_Arte', 'T_Raros') else unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    x.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE if n in ('T_Hud', 'T_Recept', 'T_LojaFotos', 'T_Procurado', 'T_Sucata', 'T_Cartao', 'T_Quadros', 'T_Arte', 'T_Raros') else unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); x.set_editor_property('never_stream', True); E.save_loaded_asset(x, False); unreal.log('MAPA %s %d x %d' % (n, x.blueprint_get_size_x(), x.blueprint_get_size_y()))
M = malha.Malha()                                   # placa de 25 x 30 cm com os cantos de cima cortados, meio na origem
M.caixa(0, 0, -.15, .25, .022, .22, 'escuro', fundo=True); M.caixa(0, 0, .07, .21, .022, .04, 'escuro', fundo=True); M.caixa(0, 0, .11, .16, .022, .04, 'escuro', fundo=True)
M.caixa(0, -.013, -.12, .19, .006, .16, 'chapa', fundo=True); M.caixa(0, -.018, -.02, .12, .006, .03, 'branco', fundo=True)
malha.salvar(M, '/Game/Roubo/Modelos/SM_placa', lambda n: E.load_asset('/Game/Mapa/Materiais/MI_' + n), nanite=False, colisao=False); unreal.log('MAPA placa ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()