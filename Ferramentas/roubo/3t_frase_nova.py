# -*- coding: utf-8 -*-
"""ROUBO 3t (rodar.ps1 roubo/3t_frase_nova.py -Editor): acrescenta a frase de esbarrao numero 6 aos homens que ja estao no mapa e fixa a voz de cada pessoa (VozI: 0 = m1/f1, 1 = m2/f2), para ela nao trocar de timbre nas falas do furto. Pode rodar de novo; rode depois de 3_povoar.py."""
import os, re, traceback, unreal
try:
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); n = q = 0; E = unreal.EditorAssetLibrary
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_class().get_name() != 'BP_Pedestre_C': continue
        s = [x for x in a.get_editor_property('SonsEsb') if x]; m = re.search(r'_([mf])([12])(_|$)', s[0].get_name()) if s else None
        if not m: continue
        a.modify(); a.set_editor_property('VozI', int(m.group(2)) - 1); q += 1
        if m.group(1) == 'f' or 'voz_esb_' not in s[0].get_name() or any(x.get_name().endswith('_6') for x in s): continue
        w = E.load_asset(s[0].get_path_name().split('.')[0][:-1] + '6'); assert w, 'importe a fala antes'; a.set_editor_property('SonsEsb', s + [w]); n += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); unreal.log('MAPA frase nova em %d homens, voz fixa em %d pessoas' % (n, q))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
