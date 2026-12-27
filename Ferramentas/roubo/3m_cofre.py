# -*- coding: utf-8 -*-
"""ROUBO 3m (rodar.ps1 roubo/3m_cofre.py -Editor): refaz so os modelos da casa (casa_nossa) e do banco (mapa/malha.py: banco, dentro_banco, parede_redonda), sem mexer no resto do mapa."""
import os, sys, traceback, unreal
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mapa')); import malha
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
mat = lambda n: E.load_asset('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja', 'folha_coqueiro': 'M_FolhaCoqueiro'}.get(n, 'MI_' + n))
try: m = malha.MODELOS['banco'](); malha.salvar(m, '/Game/Mapa/Modelos/SM_banco', mat, nanite='vidro_loja' not in m.mats); unreal.log('MAPA banco ok %d triangulos' % len(m.tri)); malha.salvar(malha.casa_nossa(), '/Game/Roubo/Modelos/SM_casa', mat, nanite=True); unreal.log('MAPA casa ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
