# -*- coding: utf-8 -*-
"""ROUBO 3q (rodar.ps1 roubo/3q_cofre_porta.py -Editor, depois de 3m_cofre.py): poe a porta do cofre gigante no vao novo (y 13,4), espelhada, abrindo para a direita, sem refazer os becos.
Aberta (90 graus) ela ocupa y 10,62 a 12,13 ao lado da parede de y 10,5; o vao vai de 12,3 a 14,5."""
import json, math, os, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(A, '..', 'mapa', 'layout.json'), encoding='utf-8')); LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LE.load_level('/Game/Mapa/Ilhas')
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); al = [a for a in AS.get_all_level_actors() if a.get_class().get_name().startswith('BP_Coisa') or 'uporte da camera' in a.get_actor_label()]; OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; Z = 1.22
try:
    for l in [q for q in L['locais'] if q['tema'] == 'banco']:
        ca, sa, g = math.cos(l['ang']), math.sin(l['ang']), math.degrees(l['ang']); w = lambda x, y, z: unreal.Vector((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + z) * 100); n = [0, 0]
        for a in al:
            p = a.get_actor_location(); dx, dy = p.x / 100 + OX - l['x'], p.y / 100 + OY - l['y']; x, y = dx * ca + dy * sa, -dx * sa + dy * ca; z = p.z / 100 - l['z']
            if abs(x) > 16 or not 9 < y < 16: continue
            co = a.get_class().get_name().startswith('BP_Coisa')
            if co and a.get_editor_property('Tipo') == 6:
                a.modify(); a.set_actor_location_and_rotation(w(4.86, 13.4, Z + .01), unreal.Rotator(0, 0, g + 90), False, False); a.set_actor_scale3d(unreal.Vector(-.85, .85, .85)); a.set_editor_property('Centro', w(5.9, 13.4, Z + 1.2)); a.set_editor_property('Abre', 90.0); n[0] += 1
            elif math.hypot(x - 4.4, y - 10.8) < .3 and z > 3:
                a.modify(); a.set_actor_location_and_rotation(w(4.4, 15.15, z), unreal.Rotator(0, 0, g - 40), False, False); n[1] += 1
                if co: a.set_editor_property('Centro', w(4.4, 15.15, z))
        log(l['nome'], l['bairro'], 'portas', n[0], 'camera', n[1])
    log('cofres ok', LE.save_current_level())
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
