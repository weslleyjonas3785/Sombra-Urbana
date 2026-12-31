# -*- coding: utf-8 -*-
"""Mede os moveis usados em casas32.py (passos.ps1 roubo/ue_mede32.py): so le, grava roubo/medidas32.json"""
import json, os, unreal
E = unreal.EditorAssetLibrary; A = os.path.dirname(os.path.abspath(__file__)); D = {}
AR = unreal.AssetRegistryHelpers.get_asset_registry(); AR.scan_paths_synchronous(['/Game'], True)
QUER = 'Bench_Booth Back_Bar Jukebox Payphone Poster Clock Refrigerator Stool Table_Booth Milkshake Gumball Coat_Rail Radio Chair Table_Cafe Plant Vase Print_Framed Cake Jar_ Basket Bowl Shelf Bread Sack Oven Scale CardboardBoxes CrateStack PalletStack StorageRack Fridge_A NoticeBoard WineBottle ConvexMirror StepLadder RollCage Planter'.split()
for pa in ('/Game/Lojas', '/Game/Modelos', '/Game/Roubo/Modelos'):
    for q in E.list_assets(pa, True, False):
        n = q.split('.')[-1]
        if not n.startswith('SM_') or (pa == '/Game/Lojas' and not any(k in n for k in QUER)) or any(k in n for k in ('casca', 'roda', 'pol_', 'beco', 'aro_', 'aero_', 'anexo')): continue
        m = E.load_asset(q)
        if isinstance(m, unreal.StaticMesh): b = m.get_bounding_box(); D[q.split('.')[0]] = [round(v) for v in (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)]
json.dump(D, open(os.path.join(A, 'medidas32.json'), 'w'), indent=0); unreal.log('MAPA medidas %d' % len(D))
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()