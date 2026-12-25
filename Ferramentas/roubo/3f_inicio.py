# -*- coding: utf-8 -*-
"""ROUBO 3f (rodar.ps1 roubo/3f_inicio.py -Editor): onde a partida nova comeca. PERTO = ponto no mapa (metros do layout.json); vai para a calcada mais proxima.
Bairro Europa (area azul): joalheria, loja de ferragens e uma casa para roubar por perto. OLHA = para onde o jogador olha."""
import json, math, os, unreal
A = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(os.path.dirname(A), 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
PERTO, OLHA = (531, 306), (553, 298); V = lambda x, y, z=0: unreal.Vector((x - OX) * 100, (y - OY) * 100, z)
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); T = AS.get_all_level_actors(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
[AS.destroy_actor(a) for a in T if a.actor_has_tag('Inicio')]; p = V(*PERTO, 600); m = None
for a in T:
    if a and a.actor_has_tag('RotaPedestre'):
        s = a.get_component_by_class(unreal.SplineComponent); q = s.find_location_closest_to_world_location(p, unreal.SplineCoordinateSpace.WORLD); d = math.hypot(q.x - p.x, q.y - p.y)
        if m is None or d < m[0]: m = (d, q)
o = V(*OLHA); g = math.degrees(math.atan2(o.y - m[1].y, o.x - m[1].x)); t = AS.spawn_actor_from_class(unreal.TargetPoint, m[1] + unreal.Vector(0, 0, 100), unreal.Rotator(0, 0, g)); t.tags = ['Inicio']; t.set_actor_label('Inicio da partida'); t.set_folder_path('Jogo')
log('inicio', [round(x) for x in t.get_actor_location().to_tuple()], 'a %.1f m do ponto pedido' % (m[0] / 100), 'no mapa', round(m[1].x / 100 + OX), round(m[1].y / 100 + OY), 'giro', round(g))
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()