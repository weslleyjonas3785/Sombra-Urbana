# -*- coding: utf-8 -*-
"""CIDADE 13 (passos.ps1 cidade/13_navegacao.py -Editor; por ultimo, sempre que refizer cameras de seguranca, lojas ou o mapa): tira as cameras de seguranca (BP_Coisa Tipo 17) da malha de navegacao.
Elas giram o tempo todo e, dentro da navegacao, a Unreal refazia tudo em cada quadro (80 de 110 ms). Conferir com o roteiro custo21."""
import os, unreal
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); P = 'can_ever_affect_navigation'
try:
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); n = m = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_class().get_name() != 'BP_Coisa_C' or a.get_editor_property('Tipo') != 17: continue
        n += 1
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.get_editor_property(P): c.modify(); c.set_editor_property(P, False); m += 1
    log('cameras', n, 'pecas tiradas da navegacao', m, 'salvo', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
except Exception:
    import traceback; unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()