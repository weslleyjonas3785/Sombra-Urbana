# -*- coding: utf-8 -*-
"""ESTUDIO (estudio.ps1 grupo1,grupo2): fotografa pessoas, poses, armas e carros num cenario vazio, sem mexer no nivel do jogo. Fotos em testes/fotos/estudio_*.png"""
import json, math, os, time, unreal
P = 'E:/jogo da Unreal engine de roubar/Ferramentas/'; OUT = P + 'testes/fotos/'
E = unreal.EditorAssetLibrary; V, R = unreal.Vector, unreal.Rotator
unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def cria(c, p, r=R(0, 0, 0)): return AS.spawn_actor_from_class(c, p, r, True)
s = cria(unreal.DirectionalLight, V(0, 0, 900), R(0, -42, 130)); s.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); s.light_component.set_editor_property('intensity', 6.0)
cria(unreal.SkyAtmosphere, V(0, 0, 0)); k = cria(unreal.SkyLight, V(0, 0, 900)); k.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); k.light_component.set_editor_property('real_time_capture', True); k.light_component.set_editor_property('intensity', 2.0)
ch = cria(unreal.StaticMeshActor, V(0, 0, -5)); ch.static_mesh_component.set_static_mesh(E.load_asset('/Engine/BasicShapes/Cube')); ch.set_actor_scale3d(V(200, 200, .1))
EN = json.load(open(P + 'roubo/encaixes.json'))
def gente(quem, x, y, anim=None, yaw=0, t=0.0):
    a = cria(unreal.SkeletalMeshActor, V(x, y, 0), R(0, 0, yaw)); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(E.load_asset('/Game/Pessoas/Modelos/SKM_' + quem))
    an = E.load_asset(anim); assert an, anim
    c.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE); c.set_editor_property('animation_data', unreal.SingleAnimationPlayData(an, False, False, t, 0.0)); c.set_update_animation_in_editor(True); return a
def prende(a, m, osso, e):
    b = cria(unreal.StaticMeshActor, V(0, 0, 0)); b.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); b.static_mesh_component.set_static_mesh(E.load_asset(m)); b.attach_to_component(a.skeletal_mesh_component, osso, unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE, False)
    b.set_actor_relative_location(V(*e['pos']), False, False); b.set_actor_relative_rotation(R(*e['giro']), False, False); b.set_actor_relative_scale3d(V(e['esc'], e['esc'], e['esc'])); return b
def coisa(m, x, y, z=0, yaw=0):
    b = cria(unreal.StaticMeshActor, V(x, y, z), R(0, 0, yaw)); b.static_mesh_component.set_static_mesh(E.load_asset(m)); return b
D, AN = '/Game/Roubo/Anim/', '/Game/Pessoas/Animacoes/A_'
F = []                      # nome, de, para
def g_elenco(x0):
    for i, n in enumerate(('Male_Adult_01', 'Male_Adult_02', 'Male_Adult_04', 'Male_Adult_08', 'Male_Adult_10', 'Male_Adult_12', 'Male_Adult_14', 'Male_Adult_18')): gente(n, x0 + i * 80, 0, D + 'MM_Idle_RB')
    F.append(('elenco', (x0 + 280, 620, 130), (x0 + 280, 0, 95)))
    for i, n in enumerate(('Police_Male_01', 'Police_Male_02', 'Police_Male_03', 'Police_Male_04', 'Police_Male_05', 'Police_Male_06', 'Police_Female_01')): gente(n, x0 + i * 80, -900, D + 'MM_Idle_RB')
    F.append(('policiais', (x0 + 240, -340, 130), (x0 + 240, -900, 95)))
def g_armas(x0):
    q = os.environ.get('QUEM', 'Male_Adult_18')
    for i, n in enumerate(('pistola', 'escopeta', 'submetralhadora', 'fuzil')):
        a = gente(q, x0 + i * 170, 0, D + ('MF_Pistol_Idle_ADS_RB' if i == 0 else 'MF_Rifle_Idle_ADS_RB')); prende(a, EN[n]['malha'], 'Bip01-R-Hand', EN[n])
    F.append(('armas', (x0 + 60, 380, 150), (x0 + 250, 0, 120))); F.append(('armas_lado', (x0 - 300, 60, 140), (x0, 25, 130))); F.append(('armas_lado2', (x0 + 330 + 200, 170, 150), (x0 + 510, 25, 130)))
def g_mascara(x0):
    q = os.environ.get('QUEM', 'Male_Adult_18')
    for i, (m, c) in enumerate(((0, 0), (1, 0), (1, 1))):
        a = gente(q, x0 + i * 90, 0, D + 'MM_Idle_RB')
        if m: a.skeletal_mesh_component.set_material(2, E.load_asset('/Game/Roubo/Modelos/M_invisivel'))
        if m: prende(a, '/Game/Modelos/mascara/SM_mascara', 'Bip01-Head', EN['mascara'])
        if c: prende(a, '/Game/Roubo/Modelos/SM_capuz', 'Bip01-Head', EN['capuz'])
    F.append(('mascara', (x0 + 60, 210, 165), (x0 + 90, 0, 155))); F.append(('mascara_lado', (x0 + 330, 90, 170), (x0 + 130, 0, 155)))
def g_poses(x0):
    for i, (n, t) in enumerate((('maos_ao_alto', 2), ('medo', 2), ('ajoelhar', 2.5), ('algemado', 3.5), ('algemado_anda', .3), ('deitar', 3.5), ('dirigindo', .5), ('passageiro', .5))):
        gente('Male_Adult_08' if i % 2 else 'Female_Adult_03', x0 + i * 130, 0, AN + ('m_' if i % 2 else 'f_') + n, 0, t)
    F.append(('poses', (x0 + 330, 760, 260), (x0 + 450, 0, 60))); F.append(('poses_lado', (x0 - 260, 260, 200), (x0 + 350, 0, 60)))
def g_carros(x0):
    med = json.load(open(P + 'modelos/pronto/medidas.json')); cs = [n for n in med if med[n].get('rodas')]
    for i, n in enumerate(cs):
        cx, cy = x0 + (i % 6) * 290, -(i // 6) * 640; coisa('/Game/Modelos/%s/SM_%s' % (n, n), cx, cy, 0, 90)
        for k, (x, y, z, r) in med[n]['rodas'].items():
            w = coisa('/Game/Modelos/%s_roda/SM_%s_roda' % (n, n), cx - z * 100, cy + x * 100, y * 100, 90 if k[1] == 'D' else -90)
    F.append(('carros_policia', (x0 + 250, 780, 330), (x0 + 700, 0, 50))); F.append(('carros_civis', (x0 + 200, 200, 620), (x0 + 720, -900, 0)))
_x = 0
for g in [q for q in os.environ.get('GRUPOS', '').split(',') if q] or [k[2:] for k in list(globals()) if k.startswith('g_')]: globals()['g_' + g](_x); _x += 4000
cam = cria(unreal.CameraActor, V(0, 0, 0)); cam.camera_component.set_editor_property('constrain_aspect_ratio', False); cam.camera_component.set_field_of_view(55)
st = dict(i=0, t=time.time(), k=None)
def mira(i):
    a, b = V(*F[i][1]), V(*F[i][2]); r = unreal.MathLibrary.find_look_at_rotation(a, b); cam.set_actor_location_and_rotation(a, r, False, False); unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(a, r)
mira(0)
def tick(dt):
    try:
        n = time.time(); esp = float(os.environ.get('ESPERA', 9)) if st['i'] == 0 else 2.5
        if st['k'] is None:
            if n - st['t'] > esp: st['k'] = unreal.AutomationLibrary.take_high_res_screenshot(1500, 844, OUT + 'estudio_' + F[st['i']][0] + '.png', cam)
        elif st['k'].is_task_done() or n - st['t'] > esp + 40:
            unreal.log('MAPA foto ' + F[st['i']][0]); st['i'] += 1; st['k'] = None; st['t'] = n
            if st['i'] >= len(F): unreal.unregister_slate_post_tick_callback(h); unreal.SystemLibrary.quit_editor(); return
            mira(st['i'])
    except Exception as x: unreal.log_error('MAPA ' + repr(x)); unreal.unregister_slate_post_tick_callback(h); unreal.SystemLibrary.quit_editor()
h = unreal.register_slate_post_tick_callback(tick)