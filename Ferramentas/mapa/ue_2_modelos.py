# -*- coding: utf-8 -*-
"""Passo 3 (dentro da Unreal): cria os modelos 3D em /Game/Mapa/Modelos. Variavel MAPA_SO=nome1,nome2 refaz so alguns."""
import importlib, os, sys, time, unreal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malha
importlib.reload(malha)
E = unreal.EditorAssetLibrary
cache = {}


def mats(n):
    if n not in cache:
        p = '/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja', 'folha_coqueiro': 'M_FolhaCoqueiro', 'giro_vermelho': 'M_GiroVermelho', 'giro_azul': 'M_GiroAzul'}.get(n, 'MI_' + n)
        cache[n] = E.load_asset(p)
        assert cache[n], p
    return cache[n]


so = [s for s in os.environ.get('MAPA_SO', '').split(',') if s]
t0 = time.time()
for n, f in malha.MODELOS.items():
    if so and n not in so: continue
    M = f()
    sm = malha.salvar(M, '/Game/Mapa/Modelos/SM_' + n, mats, nanite='vidro_loja' not in M.mats)     # vidro transparente nao aceita Nanite

    b = sm.get_bounding_box()
    unreal.log('MAPA modelo %-15s tri %5d  slots %2d  x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (n, sm.get_num_triangles(0), len(sm.static_materials), b.min.x / 100, b.max.x / 100, b.min.y / 100, b.max.y / 100, b.min.z / 100, b.max.z / 100))
unreal.log('MAPA modelos ok %.1fs' % (time.time() - t0))
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
