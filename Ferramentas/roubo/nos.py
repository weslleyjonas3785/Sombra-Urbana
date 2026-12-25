# -*- coding: utf-8 -*-
"""AJUDA: lista os nos de Blueprint cujo nome contem cada palavra (rodar.ps1 roubo/nos.py -Editor, com $env:NOS='SetIntensity,PlaySound')."""
import os, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
b = unreal.load_asset('/Game/Roubo/BP_Ladrao'); g = B.get_graph(b, 'EventGraph')
for p in os.environ['NOS'].split(','):
    l = [x for x in B.find_node_types(g, p) if p.replace(' ', '').lower() in x.split('|')[-1].replace(' ', '').lower()]
    unreal.log('MAPA %s: %s' % (p, ' ; '.join(sorted(l, key=len)[:7])))
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()