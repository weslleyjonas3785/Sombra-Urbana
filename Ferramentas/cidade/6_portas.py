# -*- coding: utf-8 -*-
"""CIDADE 6 (rodar.ps1 cidade/6_portas.py -Editor): grava em cada BP_Carro do nivel as portas do modelo dele (modelos/ue_5_portas.py). Grava tambem o lugar das rodas e a roda de pneu destruido (modelos/ue_6_aros.py). Rode depois de 3_povoar.py ou 4_rodas.py."""
import json, os, unreal
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = unreal.EditorAssetLibrary; P = '/Game/Modelos/'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); n = {}; J = {}; T = {}
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mapa/Ilhas')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if not a.get_class().get_name().startswith('BP_Carro'): continue
    c = str(a.get_editor_property('Modelo')); rs = {q.get_name(): q for q in a.get_components_by_class(unreal.StaticMeshComponent)}; a.set_editor_property('RodaP', [rs['Roda%d' % i].get_editor_property('relative_location') for i in range(1, 5)]); a.set_editor_property('RodaIn', rs['Roda1'].static_mesh); a.set_editor_property('RodaAro', E.load_asset(rs['Roda1'].static_mesh.get_path_name().split('.')[0][:-5] + '_aro')); assert a.get_editor_property('RodaAro'), c; f = B + '/modelos/portas/%s.json' % c
    if not os.path.exists(f): n[c] = n.get(c, 0); continue
    if c not in J: d = json.load(open(f)); T[c] = d['mala']; d = d['portas']; J[c] = [(k, unreal.Vector(d[k]['eixo'][0] * 100, d[k]['eixo'][2] * 100, d[k]['eixo'][1] * 100)) for k in ('FE', 'FD', 'TE', 'TD', 'M', 'VE', 'VD') if k in d]
    a.modify(); L = [(E.load_asset(P + '%s/SM_%s_porta_%s' % (c, c, k)), v) for k, v in J[c] if len(k) == 2 and k[0] != 'V']; B_ = [(E.load_asset(P + '%s/SM_%s_porta_%s' % (c, c, k)), v) for k, v in J[c] if k in ('M', 'VE', 'VD')]; assert (B_ or c.startswith(('pol_', 'luxo_'))) and all(x for x, _ in L + B_), c
    for k, v in dict(MalhaIn=E.load_asset(P + '%s/SM_%s' % (c, c)), MalhaAb=E.load_asset(P + '%s/SM_%s_aberto' % (c, c)), Folhas=[x for x, _ in L], Dobradica=[v for _, v in L], MalaF=[x for x, _ in B_], MalaD=[v for _, v in B_], MalaTipo=['cima', 'baixo', 'duas'].index(T[c]['tipo']), MalaG=float(T[c]['ang'])).items(): a.set_editor_property(k, v)
    n[c] = n.get(c, 0) + 1; assert len(a.get_editor_property('Folhas')) + len(a.get_editor_property('MalaF')) == len(J[c])
log('carros com portas', n, 'salvo', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()