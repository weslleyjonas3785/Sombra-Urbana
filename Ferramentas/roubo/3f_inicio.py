# -*- coding: utf-8 -*-
"""ROUBO 3f (rodar.ps1 roubo/3f_inicio.py -Editor): onde a partida nova comeca: na sala da casa 0 ('MINHA CASA' do layout.json), de frente para a porta da rua.
DENTRO = metros no eixo da casa (x = largura, y = para o fundo; a porta da frente fica em x -3,5, y -4,9)."""
import json, math, os, unreal
A = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(os.path.dirname(A), 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
DENTRO = (-3.3, -2.2); c = next(l for l in L['locais'] if l['nome'] == 'MINHA CASA'); ca, sa = math.cos(c['ang']), math.sin(c['ang']); x, y = DENTRO
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
[AS.destroy_actor(a) for a in AS.get_all_level_actors() if a.actor_has_tag('Inicio')]
p = unreal.Vector((c['x'] + x * ca - y * sa - OX) * 100, (c['y'] + x * sa + y * ca - OY) * 100, (c['z'] + .16) * 100 + 98)
t = AS.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, math.degrees(c['ang']) - 90)); t.tags = ['Inicio']; t.set_actor_label('Inicio da partida'); t.set_folder_path('Jogo')
log('inicio ok', [round(v) for v in t.get_actor_location().to_tuple()])
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
