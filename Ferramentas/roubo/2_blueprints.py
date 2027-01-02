# -*- coding: utf-8 -*-
"""ROUBO 2 (rodar.ps1 roubo/2_blueprints.py -Editor): monta os Blueprints a partir dos textos .bp desta pasta.
Um so: $env:SO='hud' (nomes separados por virgula). O texto .bp e a fonte: mudou nele, rode isto."""
import json, os, sys, time, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import kit
E = unreal.EditorAssetLibrary; V, R = unreal.Vector, unreal.Rotator; log = kit.log
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
MW, MH = json.load(open(os.path.join(A, '..', 'mapa', 'layout.json'), encoding='utf-8'))['tam']
TR = dict(OX='%.1f' % (MW * 50), OY='%.1f' % (MH * 50), LX='%.1f' % (MW * 100), LY='%.1f' % (MH * 100), NX=str(MW // 12), NY=str(MH // 12 + 1))
_L = json.load(open(os.path.join(A, '..', 'mapa', 'layout.json'), encoding='utf-8'))['bairros']; _h = unreal.get_default_object(E.load_blueprint_class('/Game/Mapa/Jogo/BP_MapaHUD'))
VERM = {b['nome'].upper() for b in _L if b['cor'] == 'vermelho'}; TR['VERM'] = '|'.join('true' if str(n).upper() in VERM else 'false' for n in _h.get_editor_property('Nomes')); log('areas vermelhas', TR['VERM'].count('true'), 'de', len(VERM))
ORDEM = ['ajustes', 'progresso', 'impacto', 'sangue', 'bala', 'fogo', 'coisa', 'mundo', 'jogador', 'policial', 'pessoa', 'viatura', 'cidade', 'assalto', 'hud']
SO = [x for x in os.environ.get('SO', '').split(',') if x] or ORDEM
bps = {n: kit.BP(os.path.join(A, n + '.bp'), TR) for n in ORDEM}
for b in bps.values(): b.cria()
for b in bps.values(): b.declara()
enc = json.load(open(os.path.join(A, 'encaixes.json')))
poe = lambda o, **k: [o.set_editor_property(a, b) for a, b in k.items()]
giro = lambda e: R(*e['giro'])

NUV = 300.0          # tamanho da cupula de nuvens


def luz(o, cor, forca, raio, vis=False): poe(o, intensity_units=unreal.LightUnits.CANDELAS, intensity=forca, attenuation_radius=raio, light_color=unreal.Color(r=cor[0], g=cor[1], b=cor[2], a=255), cast_shadows=False, visible=vis)


def malha(o, m, e=None, vis=True):
    if m: o.set_static_mesh(E.load_asset(m))
    o.set_collision_profile_name('NoCollision'); o.set_editor_property('visible', vis)
    if e: poe(o, relative_location=V(*e['pos']), relative_rotation=giro(e), relative_scale3d=V(e['esc'], e['esc'], e['esc']))


def touca(o):
    # cabeca de balaclava: o corpo do SKM_Ladrao com tudo invisivel menos a cabeca
    sm = E.load_asset('/Game/Pessoas/Modelos/SKM_Touca') or E.load_asset('/Game/Pessoas/Modelos/SKM_Ladrao'); su = E.load_asset('/Game/Roubo/Modelos/M_invisivel'); o.set_skeletal_mesh_asset(sm)
    poe(o, override_materials=[x.material_interface if 'head' in str(x.material_slot_name).lower() else su for x in sm.materials], visible=False, bounds_scale=3.0); o.set_collision_profile_name('NoCollision')


def modelos():
    m = bps['jogador'].modelo; malha(m['Mascara'], None); touca(m['Touca']); poe(m['Touca'], visible=True, relative_scale3d=V(.005, .005, .005))
    lad = json.load(open(os.path.join(os.path.dirname(A), 'personagens', 'ladrao.json'))); malha(m['Costas'], '/Game/Roubo/Modelos/SM_mochila_p', lad['costas']); malha(m['ColeteM'], '/Game/Roubo/Modelos/SM_colete_corpo', lad['costas'], False); malha(m['Alicate'], lad['alicate']['malha'], lad['alicate'], False); malha(m['MalhaArma'], enc['pistola']['malha'], enc['pistola'], False)
    luz(m['Clarao'], (255, 190, 90), 40.0, 900.0); poe(m['Clarao'], relative_location=V(30, 0, 8)); poe(m['SomAcao'], auto_activate=False); poe(m['SomCidade'], auto_activate=False, volume_multiplier=1.0); poe(m['SomAdr'], auto_activate=False); malha(m['NaMao'], '/Game/Modelos/caixa/SM_caixa', None, False)
    malha(m['Algemas'], '/Game/Roubo/Modelos/SM_algemas_m', None, False)
    ct = json.load(open(os.path.join(os.path.dirname(A), 'personagens', 'cartucho.json'))); malha(m['Cartucho'], '/Engine/BasicShapes/Cylinder', None, False); poe(m['Cartucho'], relative_location=V(*ct['pos']), relative_rotation=giro(ct), relative_scale3d=V(.021, .021, .066)); m['Cartucho'].set_material(0, E.load_asset('/Game/Modelos/Base/MI_Cartucho'))
    m = bps['policial'].modelo
    malha(m['Pistola'], enc['pistola_pol']['malha'], enc['pistola_pol']); luz(m['Clarao'], (255, 190, 90), 40.0, 900.0); poe(m['Voz'], auto_activate=False)
    m = bps['pessoa'].modelo; poe(m['Voz'], auto_activate=False, relative_location=V(0, 0, 160)); malha(m['Guarda'], None, None, False); malha(m['Algemas'], None, None, False); malha(m['Fone'], '/Game/Modelos/celular/SM_celular', None, False); malha(m['Sacola'], '/Engine/BasicShapes/Cube', None, False); m['Sacola'].set_material(0, E.load_asset('/Game/Roubo/Modelos/SM_papelao').get_material(0)); poe(m['Sacola'], relative_scale3d=V(.3, .13, .24), relative_location=V(20, 0, 0), ld_max_draw_distance=5000.0); poe(m['Guarda'], ld_max_draw_distance=9000.0)
    poe(bps['assalto'].modelo['Som'], auto_activate=False)
    m = bps['cidade'].modelo; poe(m['SomShow'], auto_activate=False)
    for n, c in (('Lu1', (255, 60, 160)), ('Lu2', (60, 140, 255)), ('Lu3', (255, 190, 60))): luz(m[n], c, 40.0, 1500.0)
    malha(m['Anel'], '/Engine/BasicShapes/Cylinder', None, False); poe(m['Anel'], relative_scale3d=V(9, 9, 1.1), cast_shadow=False); a = E.load_asset('/Game/Roubo/Modelos/M_anel33'); a and m['Anel'].set_material(0, a)
    m = bps['viatura'].modelo; touca(m['Touca']); malha(m['Mascara'], None); poe(m['Mascara'], cast_shadow=False, ld_max_draw_distance=4500.0)
    for i in range(4): malha(m['Porta%d' % (i + 1)], None, None, False)
    for n in ('Mala1', 'Mala2'): malha(m[n], None, None, False)
    malha(m['Faisca'], '/Game/Roubo/Modelos/SM_fagulha', None, False); poe(m['Faisca'], cast_shadow=False, ld_max_draw_distance=9000.0); luz(m['FaLuz'], (255, 170, 70), 25.0, 450.0)
    for n in ('Motorista', 'Carona'):
        poe(m[n], relative_rotation=R(0, 0, -90), animation_mode=unreal.AnimationMode.ANIMATION_SINGLE_NODE, ld_max_draw_distance=4500.0, visibility_based_anim_tick_option=unreal.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED, enable_update_rate_optimizations=True, cast_shadow=False); m[n].set_collision_profile_name('NoCollision')
    poe(m['Motor'], auto_activate=False, volume_multiplier=1.0); m['Motor'].set_sound(E.load_asset('/Game/Roubo/Sons/motor_loop')); poe(m['Sirene'], auto_activate=False); m['Sirene'].set_sound(E.load_asset('/Game/Roubo/Sons/sirene_loop'))
    luz(m['LuzA'], (255, 20, 20), 120.0, 1400.0); luz(m['LuzB'], (20, 60, 255), 120.0, 1400.0); poe(m['LuzA'], relative_location=V(-20, -40, 175)); poe(m['LuzB'], relative_location=V(-20, 40, 175)); luz(m['LuzC'], (255, 236, 205), 3.0, 120.0); poe(m['LuzC'], relative_location=V(5, 0, 92), max_draw_distance=3500.0)
    # farois e lanternas: o lugar de cada um vem de cidade/8_semaforos.py
    malha(m['Aero'], None, None, False); malha(m['NeoT'], '/Game/Roubo/Modelos/SM_neon', None, False); poe(m['NeoT'], cast_shadow=False, ld_max_draw_distance=9000.0); luz(m['Neo1'], (255, 0, 255), 30.0, 260.0); luz(m['Neo2'], (255, 0, 255), 30.0, 260.0)      # carro personalizado (V31)
    for n, x in (('Fa1', 'B'), ('Fa2', 'B'), ('La1', 'V'), ('La2', 'V')): malha(m[n], '/Engine/BasicShapes/Sphere', None, False); m[n].set_material(0, E.load_asset('/Game/Mapa/Sinais/M_Farol' + x)); poe(m[n], relative_scale3d=V(.05, .15, .09), cast_shadow=False, ld_max_draw_distance=12000.0)
    luz(m['Farol'], (255, 238, 210), 900.0, 2800.0); poe(m['Farol'], inner_cone_angle=12.0, outer_cone_angle=36.0, relative_rotation=R(0, -6, 0), max_draw_distance=8000.0, max_distance_fade_range=1500.0)
    m = bps['coisa'].modelo; m['Malha'].set_collision_profile_name('BlockAll'); poe(m['Malha'], mobility=unreal.ComponentMobility.MOVABLE); poe(m['Som'], auto_activate=False); malha(m['Extra'], None, None, False); malha(m['Fagulha'], '/Game/Roubo/Modelos/SM_faisca_broca', None, False); malha(m['Ponta'], '/Game/Roubo/Modelos/SM_broca_ponta', None, False); poe(m['Fagulha'], relative_location=V(0, -150, 140), cast_shadow=False); luz(m['FagLuz'], (255, 180, 80), 4.0, 420.0); poe(m['FagLuz'], relative_location=V(0, -170, 140))
    m = bps['mundo'].modelo; F = '/Game/Roubo/Fx/M_'; SM = '/Game/Roubo/Modelos/SM_'
    for n, x in (('Riscos', 'Gota'), ('Respingo', 'Respingo')):      # chuva: mapa/ue_7_chuva.py
        malha(m[n], '/Game/Roubo/Fx/SM_LR_RainField', None, False); m[n].set_material(0, E.load_asset('/Game/Roubo/Fx/M_Chuva' + x)); poe(m[n], cast_shadow=False, bounds_scale=60.0, translucency_sort_priority=5)
    poe(m['Teto'], projection_type=unreal.CameraProjectionMode.ORTHOGRAPHIC, ortho_width=6000.0, capture_source=unreal.SceneCaptureSource.SCS_SCENE_DEPTH, capture_every_frame=False, capture_on_movement=False, texture_target=E.load_asset('/Game/Roubo/Fx/RT_Teto'))
    malha(m['Nuvens'], '/Engine/EngineSky/SM_SkySphere'); m['Nuvens'].set_material(0, E.load_asset('/Game/Roubo/Fx/M_Nuvens')); poe(m['Nuvens'], relative_scale3d=V(NUV, NUV, NUV), cast_shadow=False, bounds_scale=4.0, translucency_sort_priority=-10, affect_distance_field_lighting=False)
    for n, x in (('SomChuva', 'amb_chuva_loop'), ('SomVento', 'amb_vento_loop')): poe(m[n], auto_activate=False); m[n].set_sound(E.load_asset('/Game/Roubo/Sons/' + x))
    for i in range(14): luz(m['L%d' % i], (255, 196, 120), 700.0, 2200.0)
    m = bps['fogo'].modelo
    for n, x, e, y, z in (('Expl', 'Explosao', 11, 0, -60), ('Fogo', 'Fogo', 2.6, 0, 10), ('Fogo2', 'Fogo', 1.9, 90, 0), ('F0', 'Fumaca', 1, 0, 60), ('F1', 'Fumaca', 1, 0, 60), ('F2', 'Fumaca', 1, 0, 60), ('F3', 'Fumaca', 1, 0, 60)):
        malha(m[n], SM + 'quadro'); m[n].set_material(0, E.load_asset(F + x)); poe(m[n], relative_scale3d=V(e, e, e), relative_location=V(-y, y * .4, z), cast_shadow=False)
    luz(m['Luz'], (255, 150, 60), 60.0, 1800.0); poe(m['Luz'], relative_location=V(0, 0, 150)); poe(m['Som'], auto_activate=False); m['Som'].set_sound(E.load_asset('/Game/Roubo/Sons/fogo_loop'))
    m = bps['sangue'].modelo; malha(m['Jato'], '/Game/Roubo/Modelos/SM_sangue'); malha(m['Poca'], '/Game/Roubo/Modelos/SM_poca', None, False); poe(m['Jato'], cast_shadow=False); poe(m['Poca'], cast_shadow=False)
    m = bps['bala'].modelo; malha(m['Risco'], '/Game/Roubo/Modelos/SM_bala'); poe(m['Risco'], cast_shadow=False)
    m = bps['impacto'].modelo; malha(m['Furo'], '/Engine/BasicShapes/Sphere'); poe(m['Furo'], relative_scale3d=V(.045, .045, .045)); m['Furo'].set_material(0, E.load_asset('/Game/Roubo/Modelos/M_capuz')); luz(m['Faisca'], (255, 200, 120), 6.0, 200.0, True)
    for b in ('mundo', 'fogo', 'pessoa', 'viatura'):            # as balas e a mira enxergam gente e carro; eles nao mexem na navegacao
        for h in kit.SO.k2_gather_subobject_data_for_blueprint(bps[b].b):
            o = kit.FL.get_object(kit.SO.k2_find_subobject_data_from_handle(h))
            if isinstance(o, (unreal.CapsuleComponent, unreal.BoxComponent)): o.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK); o.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE)
            if isinstance(o, unreal.PrimitiveComponent): o.set_editor_property('can_ever_affect_navigation', False)


def corpo(b, quem, anim):
    c = unreal.get_default_object(b.generated_class()); m = c.mesh
    m.set_skeletal_mesh_asset(E.load_asset('/Game/Pessoas/Modelos/SKM_' + quem))
    poe(m, override_materials=[], animation_mode=unreal.AnimationMode.ANIMATION_BLUEPRINT, anim_class=E.load_blueprint_class('/Game/Roubo/Anim/' + anim), relative_location=V(0, 0, -95), relative_rotation=R(0, 0, -90),
        bounds_scale=3.0, visibility_based_anim_tick_option=unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES); return c      # sem isto o corpo some e as pernas param quando a camera chega perto (mira)


def fase2():
    modelos()
    o = unreal.get_default_object(bps['jogador'].b.generated_class())
    for n in SO: bps[n].escreve()
    kit.B.compile_blueprint(bps['jogador'].b); o = corpo(bps['jogador'].b, 'Male_Adult_08', 'ABP_Unarmed_RB')      # corpo do jogador (viatura.bp, Jogad, usa o mesmo)
    ca = [(i, x) for i, x in enumerate(o.mesh.get_skeletal_mesh_asset().materials) if 'body' not in str(x.material_slot_name).lower()]; poe(o, Cab=[i for i, _ in ca], CabMat=[x.material_interface for _, x in ca], CorpoI=next(i for i in range(len(o.mesh.get_skeletal_mesh_asset().materials)) if i not in [q for q, _ in ca]), MatTouca=[E.load_asset('/Game/Pessoas/' + q) for q in ('Materiais/MI_ladrao_touca', 'Mascaras/MI_touca_vermelha') + ('Materiais/MI_ladrao_touca',) * 4], MalhaMasc=[E.load_asset('/Game/Pessoas/Mascaras/SM_mascara_' + q) for q in ('palhaco', 'palhaco', 'palhaco', 'caveira', 'demonio', 'coelho')], Roupas=[E.load_asset('/Game/Pessoas/Materiais/MI_' + q) for q in ['roupa_%d%d%d' % (a_, b_, c_) for a_ in range(6) for b_ in range(6) for c_ in range(4)]]); log('cabeca', [(i, str(x.material_slot_name)) for i, x in ca])
    poe(o.character_movement, braking_deceleration_flying=500.0, max_fly_speed=210.0, max_acceleration=950.0, jump_z_velocity=400.0, air_control=.25, braking_deceleration_walking=4200.0, ground_friction=8.0, rotation_rate=R(0, 0, 400))      # arranca, freia e vira sem tranco
    ARS = ('pistola', 'pistola', 'escopeta', 'fuzil', 'fuzil'); YAW = dict(pistola=(-90.0, (0, 0, 0)), escopeta=(0.0, (-17, 0, 15)), submetralhadora=(180.0, (4, 0, 9)), fuzil=(0.0, (-13, 0, 8)))      # igual a ARMAS de 1_encaixes.py
    ar = [enc[k] for k in ARS]; so = lambda *n: [E.load_asset('/Game/Roubo/Sons/' + x) for x in n]
    lad = json.load(open(os.path.join(os.path.dirname(A), 'personagens', 'ladrao.json'))); poe(o, PosMoc=[V(*lad[k]['pos']) for k in ('costas', 'mao')], GiroMoc=[giro(lad[k]) for k in ('costas', 'mao')])
    poe(o, MalhasArma=[E.load_asset(a['malha']) for a in ar], PosArma=[V(*a['pos']) for a in ar], GiroArma=[giro(a) for a in ar], EscArma=[a['esc'] for a in ar], YawCano=[YAW[k][0] for k in ARS], Punho=[V(*YAW[k][1]) for k in ARS], SonsTiro=so('tiro_pistola', 'tiro_pistola', 'tiro_escopeta', 'tiro_fuzil', 'tiro_fuzil'), SonsRecarga=so('recarga_pistola', 'recarga_pistola', 'recarga_escopeta', 'recarga_fuzil', 'recarga_fuzil'))
    reg = lambda i: {os.path.basename(x).split('.')[0]: x for x in E.list_assets('/Game/Roubo/Sons' + i, False) if '/voz_' in x}
    pt, en, es = reg(''), reg('/en'), reg('/es'); ks = [k for k in sorted(pt) if k in en and k in es]; ps = lambda d: [E.load_asset(d[k]) for k in ks]
    poe(o, VozPt=ps(pt), VozEn=ps(en), VozEs=ps(es)); log('vozes com 3 idiomas', len(ks), 'de', len(pt))
    import idiomas, importlib; a, b, c = importlib.reload(idiomas).listas(); kit.B.compile_blueprint(bps['hud'].b); poe(unreal.get_default_object(bps['hud'].b.generated_class()), FrPt=a, FrEn=b, FrEs=c); log('frases', len(a))
    fo = json.load(open(os.path.join(A, 'fone.json'))); gd = json.load(open(os.path.join(os.path.dirname(A), 'personagens', 'guarda.json'))); kit.B.compile_blueprint(bps['pessoa'].b); poe(unreal.get_default_object(bps['pessoa'].b.generated_class()), PosGC=[V(*gd[k]['pos']) for k in 'mf'], GiroGC=[giro(gd[k]) for k in 'mf'], PosFone=[V(*q['pos']) for q in fo], GiroFone=[unreal.Rotator(*q['giro']) for q in fo])
    o = corpo(bps['policial'].b, 'Police_Male_06', 'ABP_TP_Pistol_RB'); poe(o, GiroP=giro(enc['pistola_pol']))
    poe(o, auto_possess_ai=unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED, use_controller_rotation_yaw=False); o.capsule_component.set_capsule_size(34, 96); o.capsule_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionResponseType.ECR_BLOCK); o.capsule_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE); o.mesh.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionResponseType.ECR_IGNORE)
    poe(o.character_movement, orient_rotation_to_movement=True, rotation_rate=R(0, 0, 420), max_walk_speed=400.0)
    for n in ('jogador', 'policial', 'coisa', 'mundo', 'fogo', 'viatura', 'pessoa', 'impacto', 'sangue', 'bala', 'assalto', 'cidade', 'hud'): kit.B.compile_blueprint(bps[n].b); E.save_loaded_asset(bps[n].b, False)
    gm = E.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'); poe(unreal.get_default_object(gm.generated_class()), default_pawn_class=bps['jogador'].b.generated_class(), hud_class=bps['hud'].b.generated_class())
    kit.B.compile_blueprint(gm); E.save_loaded_asset(gm, False)
    o = unreal.get_default_object(bps['jogador'].b.generated_class()); log('conferindo jogador', len(o.get_editor_property('MalhasArma')), o.mesh.get_skeletal_mesh_asset().get_name(), [str(x) for x in o.get_editor_property('NomeArma')])
    log('roubo ok')


_t = time.time()


def _espera(dt):
    if time.time() - _t < 4: return
    unreal.unregister_slate_post_tick_callback(_h)
    try: fase2()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


_h = unreal.register_slate_post_tick_callback(_espera)
