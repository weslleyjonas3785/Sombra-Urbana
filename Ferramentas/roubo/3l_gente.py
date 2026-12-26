# -*- coding: utf-8 -*-
"""ROUBO 3l (rodar.ps1 roubo/3l_gente.py -Editor, pode repetir): importa o desenho do olho (T_Olho) e diminui as pessoas do mapa pronto sem refazer a cidade.
Ficam RUA pedestres na calcada, metade dos clientes das lojas (o banco nao muda) e, de noite, so os policiais a pe. Os mesmos numeros valem em cidade/3_povoar.py."""
import os, re, collections, unreal
RUA = 45; A = os.path.dirname(os.path.abspath(__file__)); E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = os.path.join(A, 'icone_olho.png'), '/Game/Roubo/Fx', 'T_Olho'; t.automated = t.replace_existing = True; t.save = False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = E.load_asset('/Game/Roubo/Fx/T_Olho'); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON); x.set_editor_property('never_stream', True); E.save_loaded_asset(x, False)
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); CL = E.load_blueprint_class('/Game/Cidade/BP_Pedestre')
P = [a for a in AS.get_all_level_actors() if a and a.get_class() == CL]; g = lambda a, n: a.get_editor_property(n); conta = lambda: dict(collections.Counter(re.sub(r'[ _].*', '', a.get_actor_label()) for a in P)); log('antes', len(P), conta())
rua = sorted((a for a in P if re.match(r'Pedestre_\d+$', a.get_actor_label())), key=lambda a: a.get_actor_label()); fora = rua[RUA:]
cl = collections.defaultdict(list)
for a in P:
    m = re.match(r'(Cliente .*) (\d+)$', a.get_actor_label())
    if m and g(a, 'Banco') == 0 and 'BANCO' not in m[1].upper() and int(m[2]) > 1: cl[(m[1], round(a.get_actor_location().x / 6000), round(a.get_actor_location().y / 6000))].append(a)
if not E.get_metadata_tag(x, 'clientes'):      # so uma vez
    for v in cl.values(): v.sort(key=lambda a: a.get_actor_label()); fora += v[(len(v) + 1) // 2:] if len(v) > 1 else v
    E.set_metadata_tag(x, 'clientes', '1'); E.save_loaded_asset(x, False)
for a in fora: AS.destroy_actor(a)
P = [a for a in P if a not in fora]
sem = 0
for a in P:
    a.set_editor_property('Coruja', bool(g(a, 'Pm'))); s = g(a, 'SomLiga'); m = re.match(r'voz_ligar_(\w\d)_', s.get_name()) if s else None      # a mesma voz da pessoa
    if m: a.set_editor_property('SonsLiga', [E.load_asset('/Game/Roubo/Sons/voz_liga_%s_%d' % (m[1], i)) for i in range(4)])
    else: sem += 1
log('sem voz para o 190', sem)
log('depois', len(P), conta(), 'de noite na rua', sum(g(a, 'Coruja') and not g(a, 'Fixo') for a in P)); unreal.EditorLoadingAndSavingUtils.save_map(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), '/Game/Mapa/Ilhas')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()