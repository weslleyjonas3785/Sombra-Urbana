# -*- coding: utf-8 -*-
"""MAPA 4b (rodar.ps1 mapa/ue_4b_centro.py -Editor; pode repetir): conserta o nivel pronto sem refazer ue_4_nivel.py.
1) cada loja que cresceu vai para o centro certo (escala.centro): a frente volta para a calcada e o balcao fica debaixo das coisas; 2) a loja 48 e a casa trocam de lugar (troca48.py).
Depois refaca 3_povoar.py, 3_becos.py e os que vem depois deles. Quando ue_4_nivel.py rodar de novo este aqui nao faz falta."""
import json, math, os, sys, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A0); import escala
VELHA48 = (867.5051995507409, 801.6452573704987); CASA, VELHA_CASA = 190, (753.4009407262681, 749.224787176231)      # onde a loja 48 e a casa estavam no nivel
L = json.load(open(os.path.join(A0, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100); R = lambda ang: unreal.Rotator(0, 0, math.degrees(ang))
try:
    LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LE.load_level('/Game/Mapa/Ilhas'); al = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    pred = [a for a in al if isinstance(a, unreal.StaticMeshActor) and a.actor_has_tag('Local')]; luz = [a for a in al if isinstance(a, unreal.PointLight) and a.get_actor_label().startswith('Luz ') and str(a.get_folder_path()).endswith('/Locais')]
    placa = [a for a in al if isinstance(a, unreal.TextRenderActor) and a.get_actor_label().startswith('Placa ')]; casas = [a for a in al if isinstance(a, unreal.StaticMeshActor) and str(a.get_folder_path()).endswith('/Construcoes')]
    def perto(l_, pts, m):
        """o ator da lista mais perto (na planta) de um dos pontos, ate m metros"""
        d = [(min(math.hypot(a.get_actor_location().x / 100 + OX - x, a.get_actor_location().y / 100 + OY - y) for x, y in pts), i) for i, a in enumerate(l_)]; q = min(d) if d else (99, 0); return l_[q[1]] if q[0] < m else None
    n = 0; falta = []
    for i, l in enumerate(L['locais']):
        if l['tipo'] != 'loja' or l.get('f', 1.0) == 1.0: continue
        c = escala.centro(l); pts = [(l['x'], l['y']), c] + ([VELHA48] if i == 48 else []); a = perto(pred, pts, .3); z = perto(luz, pts, .3)
        if a is None: falta.append(l['nome'] + ' ' + str(l['bairro'])); continue
        a.modify(); a.set_actor_location_and_rotation(V(*c, l['z']), R(l['ang']), False, True); n += 1
        if z: z.modify(); z.set_actor_location(V(*c, l['z'] + 3.5 + escala.SOBE), False, True)
        if i == 48:
            t = perto(placa, [VELHA48, (l['x'], l['y'])], 9); assert t, 'placa da loja 48'; ca, sa = math.cos(l['ang']), math.sin(l['ang']); fy = escala.ida(l, 0, -5.85)[1]
            t.modify(); t.set_actor_location_and_rotation(V(l['x'] - fy * sa, l['y'] + fy * ca, l['z'] + 4.42), unreal.Rotator(0, 0, math.degrees(l['ang']) - 90), False, True)
            p = L['predios'][CASA]; k = perto(casas, [VELHA_CASA, (p['x'], p['y'])], .3); assert k, 'casa da troca'; k.modify(); k.set_actor_location_and_rotation(V(p['x'], p['y'], p['z']), R(p['ang']), False, True); log('casa', k.get_actor_label(), 'em', round(p['x']), round(p['y']))
    log('lojas no centro', n, 'faltou', falta)
    assert not falta, 'loja sem predio'
    log('salvo', LE.save_current_level())
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
