# -*- coding: utf-8 -*-
"""ROUBO 3r (rodar.ps1 roubo/3r_eventos.py -Editor; depois de 3p_lojas.py): poe em cada joalheria a caixa da 'entrega de joias' (evento de mundo.bp). Fica escondida ate o evento: BP_Mundo a acha pela marca EntregaJoias.
Apaga e refaz so a pasta 'Eventos'. ENTREGA = tema: (x, y, z, giro, valor) no eixo da loja, em cima do balcao."""
import json, math, os, sys, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A0, '..', 'mapa')); import escala; L = json.load(open(os.path.join(A0, '..', 'mapa', 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; ENTREGA = dict(joia=(-1.1, 2.5, 1.24, 12, 6000)); MODELO = '/Game/Modelos/mala/SM_mala'
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
try:
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == 'Eventos']); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); n = 0
    m = E.load_asset(MODELO); assert m, MODELO
    for i, l in enumerate(L['locais']):
        if l['tema'] not in ENTREGA: continue
        x, y, z, g, v = ENTREGA[l['tema']]; x, y = escala.ida(l, x, y); v = int(v * escala.valor(l.get('bairro'))); ca, sa = math.cos(l['ang']), math.sin(l['ang']); p = lambda h: unreal.Vector((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + h) * 100)
        a = AS.spawn_actor_from_class(CO, p(z), unreal.Rotator(0, 0, math.degrees(l['ang']) + g), False); a.set_actor_label('Entrega de joias ' + l['nome']); a.set_folder_path('Eventos'); a.tags = ['EntregaJoias']; a.set_actor_scale3d(unreal.Vector(.8, .8, .8))
        c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); c.set_static_mesh(m); c.set_collision_profile_name('NoCollision')
        for k, w in dict(Tipo=0, Nome='Joias de família', Centro=p(z + .15), Valor=v, Local=i).items(): a.set_editor_property(k, w)
        n += 1
    log('entregas de joias', n, 'salvo', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()