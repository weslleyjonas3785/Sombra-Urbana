# -*- coding: utf-8 -*-
"""CIDADE 4 (rodar.ps1 cidade/4_rodas.py -Editor): poe de novo as rodas dos carros do mapa conforme modelos/pronto/medidas.json,
sem refazer as pessoas. RODAS_SO=japones86,van limita a alguns modelos."""
import json, os, unreal
A = os.path.dirname(os.path.abspath(__file__)); MED = json.load(open(os.path.join(os.path.dirname(A), 'modelos', 'pronto', 'medidas.json'), encoding='utf-8'))
so = [x for x in os.environ.get('RODAS_SO', '').split(',') if x] or [k for k in MED if MED[k].get('rodas')]; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mapa/Ilhas'); V = unreal.Vector; H = unreal.HierarchicalInstancedStaticMeshComponent
al = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
rodas = lambda c: [(100 * MED[c]['rodas'][k][0], 100 * MED[c]['rodas'][k][2], 100 * MED[c]['rodas'][k][1], 0 if k[1] == 'D' else 180) for k in ('TD', 'FD', 'TE', 'FE')]


def insts(h):
    r = []
    for i in range(h.get_instance_count()): t = h.get_instance_transform(i, True); r.append(t[-1] if isinstance(t, tuple) else t)
    return r


for c in so:
    rs = rodas(c); n = 0
    for a in al:
        if a.get_class().get_name().startswith('BP_Carro') and str(a.get_editor_property('Modelo')) == c:
            a.modify(); a.set_editor_property('Raio', rs[0][2]); a.set_editor_property('Meio', (rs[1][0] - rs[0][0]) / 2); n += 1
            for q in a.get_components_by_class(unreal.StaticMeshComponent):
                if q.get_name() in ('Roda1', 'Roda2', 'Roda3', 'Roda4'): x, y, z, g = rs[int(q.get_name()[-1]) - 1]; q.set_relative_location_and_rotation(V(x, y, z), unreal.Rotator(0, 0, g), False, False)
    corpo = [t for a in al if {'Parado', c} <= {str(x) for x in a.tags} for t in insts(a.get_component_by_class(H))]
    novo = [unreal.Transform(V(x, y, z), unreal.Rotator(0, 0, g), V(1, 1, 1)).multiply(t) for t in corpo for x, y, z, g in rs]; m = 0; pior = 0
    for a in al:
        if c + '_rodas' in [str(x) for x in a.tags]:
            h = a.get_component_by_class(H); livres = list(novo)
            for i, t in enumerate(insts(h)):
                k = min(range(len(livres)), key=lambda j: (livres[j].translation - t.translation).length()); pior = max(pior, (livres[k].translation - t.translation).length()); h.update_instance_transform(i, livres.pop(k), True, i % 50 == 0, True); m += 1
    log(c, 'andando', n, 'parados', len(corpo), 'rodas parados', m, 'maior mudanca %.1f cm' % pior)
log('salvo', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
