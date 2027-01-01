# -*- coding: utf-8 -*-
"""CIDADE 17 (rodar.ps1 cidade/17_tinta_moldes.py -Editor; pode repetir): os moldes (carro que aparece quando se rouba um carro parado) sabem quais pecas levam a tinta, para o carro roubado continuar da mesma cor."""
import os, re, traceback, unreal
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); AQ = os.path.dirname(os.path.abspath(__file__))
try:
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    PINTURA = eval(re.search(r'^PINTURA = (dict\(.*?\))', open(AQ + '/3_povoar.py', encoding='utf-8').read(), re.M).group(1)); n = []
    for a in AS.get_all_level_actors():
        if a.get_class().get_name() != 'BP_Carro_C' or a.get_editor_property('Origem') != 1 or len(a.get_editor_property('Slots')): continue
        m = str(a.get_editor_property('Modelo')); sm = next(c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Carroceria').static_mesh; ns = [re.sub(r'[^A-Za-z0-9\-]', '_', str(q.material_slot_name)) for q in sm.static_materials]; ss = [ns.index(q) for q in PINTURA.get(m, []) if q in ns]
        if not ss: log('sem tinta:', m, ns); continue
        a.set_editor_property('Slots', ss); a.set_editor_property('Pintura', sm.get_material(ss[0])); n.append('%s %s' % (m, ss))
    log('moldes com tinta', n, 'salvo', unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()