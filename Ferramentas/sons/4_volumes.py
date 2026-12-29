# -*- coding: utf-8 -*-
"""SONS 4 (rodar.ps1 sons/4_volumes.py -Editor): volume de cada som (1 = como foi gravado). Rode depois de 3_importar.py.
O volume geral fica em jogador.bp, SomGeral. A primeira regra que casar com o comeco do nome vale."""
import os, unreal
P = '/Game/Roubo/Sons'; E = unreal.EditorAssetLibrary
VOL = [('musica_adrenalina', .3), ('musica', .4), ('amb_menu', .45), ('amb_cidade', .3), ('amb_', .4), ('alarme_loop', .35), ('alarme_desligado', .5), ('sirene', .45), ('buzina', .4), ('bip', .3), ('clique', .35), ('motor_loop', .36), ('motor_jog_loop', .5), ('partida', .55), ('gemido', .9), ('carro_passa', .34), ('campainha', .5),
       ('tiro_', .6), ('explosao', .75), ('batida', .5), ('atropela', .6), ('freada', .5), ('furadeira', .55), ('broca', .8), ('trovao', .6), ('impacto', .6), ('voz_', 1.7)]
n = 0
for p in E.list_assets(P, True):
    k = p.split('.')[-1]; v = next((v for c, v in VOL if k.startswith(c)), 1.0); w = E.load_asset(p)
    if isinstance(w, unreal.SoundWave) and abs(w.get_editor_property('volume') - v) > .001: w.set_editor_property('volume', v); E.save_loaded_asset(w, False); n += 1
unreal.log('MAPA volumes mudados: %d' % n)
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
