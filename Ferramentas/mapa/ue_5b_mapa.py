# -*- coding: utf-8 -*-
"""MAPA 5b (rodar.ps1 mapa/ue_5b_mapa.py -Editor; depois de desenha.py): troca a imagem da tela M e do minimapa (T_MapaDaCidade) e a tabela de bairros do HUD, sem refazer o HUD.
A imagem cobre exatamente o retangulo do layout; hud.bp transforma posicao em imagem com OX, OY, LX e LY, entao a seta cai no lugar exato."""
import json, os, traceback, unreal
AQUI = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(AQUI, 'layout.json'), encoding='utf-8')); E = unreal.EditorAssetLibrary; PJ = '/Game/Mapa/Jogo'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))


def dentro(x, y, pol):
    d = False
    for (x1, y1), (x2, y2) in zip(pol, pol[1:] + pol[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: d = not d
    return d


try:
    t = unreal.AssetImportTask()
    for k, v in dict(filename=os.path.join(AQUI, 'mapa_original.png'), destination_path=PJ, destination_name='T_MapaDaCidade', automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); tx = E.load_asset(PJ + '/T_MapaDaCidade')
    for k, v in dict(compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, never_stream=True).items(): tx.set_editor_property(k, v)
    E.save_loaded_asset(tx, False); log('imagem', tx.blueprint_get_size_x(), tx.blueprint_get_size_y())
    CEL, MW, MH = 12, int(L['tam'][0]), int(L['tam'][1]); NX, NY = MW // CEL, MH // CEL + 1; grade = []      # os mesmos numeros de ue_5_jogo.py
    for iy in range(NY):
        for ix in range(NX):
            x, y = (ix + .5) * CEL, (iy + .5) * CEL; k = next((i + 1 for i, b in enumerate(L['bairros']) if dentro(x, y, b['pol'])), 0)
            if not k: k = next((len(L['bairros']) + 1 + i for i, p in enumerate(L['pontes']) if p['a'][0] < x < p['b'][0] and abs(y - p['a'][1]) < 16), 0)
            grade.append(k)
    h = E.load_asset(PJ + '/BP_MapaHUD'); cdo = unreal.get_default_object(h.generated_class()); assert len(cdo.get_editor_property('Grade')) == len(grade), 'tamanho da grade mudou'
    cdo.set_editor_property('Grade', grade); cdo.set_editor_property('Nomes', ['Orla'] + [b['nome'] for b in L['bairros']] + [p['nome'] for p in L['pontes']]); E.save_loaded_asset(h, False); log('bairros no HUD', len(set(grade)), 'celulas', len(grade))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()