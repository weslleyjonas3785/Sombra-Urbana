# -*- coding: utf-8 -*-
"""ROUBO 3w (rodar.ps1 roubo/3w_casas.py -Editor; depois de 3_becos.py; pode repetir): casas que dao para roubar (casas.json com casa -1).
Troca a casa pelo modelo de janelas transparentes e porta nos fundos (mapa/malha.py: casa_roubo) e poe a porta dos fundos, trancada como a da frente. SO_MEDE=1 so mede o quintal."""
import json, math, os, sys, time, unreal
if not globals().get('_PRONTO'):          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='casas17'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A0), 'mapa')); import malha
E = unreal.EditorAssetLibrary; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PM = '/Game/Roubo/Modelos/SM_'; CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa')
mat = lambda n: E.load_asset('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja'}.get(n, 'MI_' + n)); SO = os.environ.get('SO_MEDE') == '1'; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NADA = unreal.DrawDebugTrace.NONE
if not SO: malha.salvar(malha.casa_roubo(), PM + 'casa_roubo', mat, nanite=False)
T = {}
for a in AS.get_all_level_actors(): T.setdefault(str(a.get_folder_path()), []).append(a)
pf, pl = malha.PORTA_FUNDOS; meio = pf + pl / 2; feitas = 0
for q in json.load(open(os.path.join(A0, 'casas.json'), encoding='utf-8')):
    if q['casa'] >= 0: continue
    pasta = T.get('Becos/Casa ' + q['nome'], []); h = [a for a in pasta if a.get_actor_label() == 'Casa ' + q['nome']]; fr = [a for a in pasta if a.get_actor_label().startswith('Porta da frente')]
    if not h or not fr: log('FALTA', q['nome'], len(h), len(fr)); continue
    h, fr = h[0], fr[0]; X = h.get_actor_transform(); P = lambda x, y, z: X.transform_location(unreal.Vector(x * 100, y * 100, z * 100)); z0 = h.get_actor_location().z / 100; g = h.get_actor_rotation().yaw
    alt, quem = [], set()
    for y in (5.3, 5.8, 6.3, 6.8, 7.4, 8.0, 8.6):
        for x in (meio - .5, meio + .5):
            r = unreal.SystemLibrary.line_trace_single(W, P(x, y, 2.0), P(x, y, -4), CH, True, [h], NADA, True); alt.append((y, round(r.to_tuple()[4].z / 100 - z0, 2) if r else None)); quem.add(r.to_tuple()[9].get_actor_label() if r and r.to_tuple()[9] else '?')
    r = unreal.SystemLibrary.sphere_trace_single(W, P(meio, 5.6, 1.3), P(meio, 12, 1.3), 35.0, CH, True, [h], NADA, True); log(q['nome'], 'chao', [v for _, v in alt], quem, 'livre ate', (round(5.6 + r.to_tuple()[3] / 100, 1), r.to_tuple()[9].get_actor_label() if r.to_tuple()[9] else '?') if r else 'livre')
    if SO: continue
    AS.destroy_actors([a for a in pasta if a.get_actor_label().startswith('Porta dos fundos')]); c = h.static_mesh_component; c.set_static_mesh(E.load_asset(PM + 'casa_roubo')); c.set_editor_property('override_materials', [])
    a = AS.spawn_actor_from_class(CO, P(pf, 4.9, .16), unreal.Rotator(0, 0, g), False); a.set_actor_label('Porta dos fundos ' + q['nome']); a.set_folder_path('Becos/Casa ' + q['nome'])
    c = next(k for k in a.get_components_by_class(unreal.StaticMeshComponent) if k.get_name() == 'Malha'); c.set_static_mesh(E.load_asset(PM + 'porta_casa'))
    for k in ('Trancada', 'Reforco', 'SoRoubo', 'Casa', 'Alarme', 'Alcance'): a.set_editor_property(k, fr.get_editor_property(k))
    for k, v in dict(Tipo=2, Nome='Porta dos fundos', Centro=P(meio, 4.95, 1.2), Abre=-95.0).items(): a.set_editor_property(k, v)
    feitas += 1
if not SO: log('casas com porta nos fundos', feitas, 'salvo', unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'))