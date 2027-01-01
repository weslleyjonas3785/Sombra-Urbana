# -*- coding: utf-8 -*-
"""ROUBO 3y_salas (passos.ps1 roubo/3y_salas.py; pode repetir): salas dos fundos maiores, mesa com 1 cadeira, portas que encostam na parede e notebooks grandes, sem refazer os becos.
As medidas dos modelos estao em 3_becos.py (anexo e anexo_banco); aqui so muda de lugar o que ja esta no mapa. Distancias na planta da loja."""
import json, math, os, sys, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA); import importlib, malha, escala; importlib.reload(malha); importlib.reload(escala)
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); E = unreal.EditorAssetLibrary; PM = '/Game/Roubo/Modelos/SM_'
MOVE = [('Porta do estoque', -4.2, 6.4, -3.75, 6.6, 165.0), ('Porta do deposito', -.3, 8.7, -.3, 9.5, -165.0), ('Porta do escritorio', 2.6, 9.4, 2.6, 9.9, -165.0),
        ('Caixa', -4.8, 7.9, -5.85, 7.95, None), ('Caixa de mercadoria', -4.8, 7.9, -5.85, 7.95, None), ('Caixa', 3.4, 11.0, 3.05, 8.1, None), ('Colar', 3.4, 11.0, 3.05, 8.1, None), ('Expositor', 3.4, 11.0, 3.05, 8.1, None),
        ('Notebook', -1.4, 5.95, -1.3, 5.95, None), ('Notebook', 4.6, 10.6, 4.85, 10.6, None), ('Dinheiro', 4.0, 10.5, 4.25, 10.5, None), ('Computador', 5.12, 10.62, 5.52, 10.62, None)]
try:
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); A = E.load_asset
    mat = lambda n: A('/Game/Mapa/Materiais/MI_' + n); src = open(os.path.join(A0, '3_becos.py'), encoding='utf-8').read(); m = dict(malha=malha, escala=escala, math=math); exec(src[src.index('def parede_x('):src.index('beco = malha.beco')], m)
    for n, q in (('anexo', m['anexo']()), ('anexo_museu', m['anexo_banco']()), ('anexo_banco', m['anexo_banco'](True))): malha.salvar(q, PM + n, mat, nanite=False)
    L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; T = {}; feito, falta, lojas, giros = {}, {}, 0, {}
    for a in AS.get_all_level_actors():
        if a: T.setdefault(str(a.get_folder_path()), []).append(a)
    for l in L['locais']:
        nome = 'Becos/%s %s' % (l['nome'], l['bairro'] or 'Orla'); pasta = T.get(nome, [])
        if not any(a.get_actor_label().startswith('Anexo ') for a in pasta): continue
        copa = [a for a in pasta if a.get_actor_label().startswith('Porta da copa')]; AS.destroy_actors(copa); feito['copa tirada'] = feito.get('copa tirada', 0) + len(copa); pasta = [a for a in pasta if a not in copa]; T[nome] = pasta      # V37: era a segunda porta da mesma sala
        lojas += 1; c, s = math.cos(l['ang']), math.sin(l['ang'])
        def w(x, y): x, y = escala.ida(l, x, y); return (l['x'] + x * c - y * s - OX) * 100, (l['y'] + x * s + y * c - OY) * 100
        for r, x0, y0, x1, y1, ab in MOVE:
            p0, p1 = w(x0, y0), w(x1, y1); achou = 0
            for a in pasta:
                n = a.get_actor_label(); p = a.get_actor_location()
                if not (n.startswith(r + ' ') or n == r) or (r == 'Caixa' and n.startswith('Caixa de')): continue
                if ab is not None and math.hypot(p.x - p1[0], p.y - p1[1]) < 3: a.modify(); a.set_editor_property('Abre', ab); achou = 2; break
                if math.hypot(p.x - p1[0], p.y - p1[1]) < 3: achou = 2; break
                if math.hypot(p.x - p0[0], p.y - p0[1]) > 6: continue
                d = unreal.Vector(p1[0] - p0[0], p1[1] - p0[1], 0); a.modify(); a.set_actor_location(p + d, False, True)
                if a.get_class().get_name() == 'BP_Coisa_C': a.set_editor_property('Centro', a.get_editor_property('Centro') + d)
                if ab is not None: a.set_editor_property('Abre', ab)
                achou = 1; break
            if achou and r == 'Computador':      # tela virada para a cadeira
                y0_ = a.get_actor_rotation().yaw; gira = (y0_ - math.degrees(l['ang'])) % 360; giros[round(gira)] = giros.get(round(gira), 0) + 1; a.modify(); a.set_actor_rotation(unreal.Rotator(0, 0, math.degrees(l['ang'])), False)
            if achou: feito[(r, x0)] = feito.get((r, x0), 0) + 1
            else: falta.setdefault(r, []).append(l['nome'])
    note = {}; salas = {'Becos/%s %s' % (l['nome'], l['bairro'] or 'Orla'): l for l in L['locais'] if l['tema'] in ('banco', 'museu')}
    for v in T.values():
        for a in v:
            if a.get_class().get_name() == 'StaticMeshActor' and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == 'SM_notebook': a.modify(); a.set_actor_scale3d(unreal.Vector(1.1, 1.1, 1.1)); note['enfeite'] = note.get('enfeite', 0) + 1
            if a.get_class().get_name() != 'BP_Coisa_C': continue
            if a.get_actor_label().startswith('Porta ') and a.get_editor_property('Tipo') == 2 and abs(a.get_editor_property('Abre')) in (100, 165) and str(a.get_folder_path()) in salas:      # segunda porta das salas do banco e do museu
                l = salas[str(a.get_folder_path())]; p = a.get_actor_location(); y = -(p.x / 100 + OX - l['x']) * math.sin(l['ang']) + (p.y / 100 + OY - l['y']) * math.cos(l['ang'])
                if abs(y - 13.8) < .05: AS.destroy_actor(a); note['porta repetida tirada'] = note.get('porta repetida tirada', 0) + 1; continue      # V37
            k = next((q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'), None); sm = k.static_mesh if k else None
            if not sm or sm.get_name() not in ('SM_notebook', 'SM_tablet'): continue
            n = str(a.get_editor_property('Nome')); e = 1.0 if n.startswith('Tablet') else 1.3; a.modify(); k.modify(); k.set_static_mesh(A('/Game/Modelos/tablet/SM_tablet' if n.startswith('Tablet') else '/Game/Modelos/notebook/SM_notebook')); a.set_actor_scale3d(unreal.Vector(e, e, e)); note[n] = note.get(n, 0) + 1
    log('lojas com fundos', lojas, 'movidos', feito); log('computador estava virado', giros); log('faltou', {k: len(v) for k, v in falta.items()}, falta); log('notebooks', note, 'salvo', unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()