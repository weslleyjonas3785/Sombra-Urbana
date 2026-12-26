# -*- coding: utf-8 -*-
"""PERSONAGENS 6b (rodar.ps1 personagens/ue_6b_touca.py -Editor): traz so a textura da touca (depois de 6_ladrao_texturas.py)."""
import os, traceback, unreal
_a = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); _t = open(_a + '/ue_6_ladrao.py', encoding='utf-8').read()
try: __file__ = _a + '/ue_6_ladrao.py'; exec(_t[_t.index('import json'):_t.index('def inst(')]); textura('lad_head_color.tga', 'T_ladrao_head'); log('touca ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
