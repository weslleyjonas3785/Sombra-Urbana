# -*- coding: utf-8 -*-
"""PERSONAGENS 9 (rodar.ps1 personagens/ue_9_mocap.py -Editor): movimentos captados de gente de verdade para o jogador.
- MoCap Online Free Animation Pack (Fab): parado, andar, trotar, correr e agachar sem arma. Antes: copie fab_mocap_online/Content/MCO_Mocap_Basics para Content.
- Pistol and Rifle Locomotion (Kingboars, Fab): andar, correr e agachar com arma. Antes: extraia os .fbx para fab_movimentos/usar.
Adapta (retarget) tudo para o corpo Rocketbox em /Game/Roubo/Anim/Mocap, mede a velocidade natural (mocap.json) e deixa sem avanco.
PARTE=1 adapta; 2 liga no BS_Idle_Walk_Run_RB e nas animacoes com arma; 3 (em outra execucao) recalcula a tabela dos passos. Apague Content/Roubo/Anim/Mocap para refazer."""
import glob, json, math, os, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; ML = unreal.MathLibrary; T = unreal.AssetToolsHelpers.get_asset_tools()
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); reg = unreal.AssetRegistryHelpers.get_asset_registry(); reg.scan_paths_synchronous(['/Game'], True); PARTE = os.environ.get('PARTE', '1,2').split(',')
D, J, U, MC = '/Game/Roubo/Anim/Mocap', '/Game/Pessoas/Jogador', '/Game/Roubo/Anim/UEFN', '/Game/MCO_Mocap_Basics'; JS = A + '/mocap.json'; S_, T_ = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0'); corpo = E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_18')
COL = ['Bip01', 'Bip01-Pelvis', 'Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2', 'Bip01-Neck', 'Bip01-Head']; ENDIREITA = 9.0


def fk(a, f, bones):
    x = unreal.Transform(); r = {}
    for b in bones: x = ML.compose_transforms(AL.get_bone_pose_for_frame(a, b, f, False), x); r[b] = x
    return r


def frente(a): n = AL.get_num_frames(a); v = [(lambda r: (r['Bip01-Head'].translation - r['Bip01-Pelvis'].translation).y)(fk(a, f, COL)) for f in range(0, n, max(1, n // 6))]; return sum(v) / len(v)


def rig(nome, sk):
    p = J + '/' + nome
    if E.does_asset_exist(p): return E.load_asset(p)
    q = T.create_asset(nome, J, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory()); c = unreal.IKRigController.get_controller(q); c.set_skeletal_mesh(sk); ok = c.apply_auto_generated_retarget_definition(); c.apply_auto_fbik()
    log(nome, 'auto', ok, 'raiz', c.get_retarget_root(), 'cadeias', [str(x.chain_name) for x in c.get_retarget_chains()][:30]); E.save_loaded_asset(q, False); return q


def retargeter(nome, sk):
    p = J + '/' + nome
    if E.does_asset_exist(p): return E.load_asset(p)
    a, b = rig(nome.replace('RTG', 'IK'), sk), E.load_asset(J + '/IK_Rocketbox'); rt = T.create_asset(nome, J, unreal.IKRetargeter, unreal.IKRetargetFactory()); c = unreal.IKRetargeterController.get_controller(rt)
    c.set_ik_rig(S_, a); c.set_ik_rig(T_, b); c.set_preview_mesh(S_, sk); c.set_preview_mesh(T_, corpo)
    if c.get_num_retarget_ops() == 0: c.add_default_ops()
    c.assign_ik_rig_to_all_ops(S_, a); c.assign_ik_rig_to_all_ops(T_, b); c.auto_map_chains(unreal.AutoMapChainType.EXACT, True); c.auto_align_all_bones(T_)
    i = c.get_index_of_op_by_name('Run IK Rig')
    if i >= 0: c.set_retarget_op_enabled(i, False)
    log(nome, 'ops', [str(c.get_op_name(k)) for k in range(c.get_num_retarget_ops())]); E.save_loaded_asset(rt, False); return rt


def adapta(rt, sk, lista, pasta):
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([reg.get_asset_by_object_path(p + '.' + p.split('/')[-1]) for p in lista], sk, corpo, rt, '', '', '', '_RB', pasta); return [x.get_asset() for x in res if 'AnimSequence' in str(x.asset_class_path.asset_name)]


def reto(rt, sk, prova):      # tronco reto: gira a coluna da pose de referencia ate a cabeca ficar em cima do quadril na animacao parada
    c = unreal.IKRetargeterController.get_controller(rt); base = c.get_rotation_offset_for_retarget_pose_bone('Bip01-Spine', T_); g = 0.0; hist = []
    for i in range(5):
        k = math.radians(g) / 2; c.set_rotation_offset_for_retarget_pose_bone('Bip01-Spine', ML.multiply_quat_quat(base, unreal.Quat(0, 0, math.sin(k), math.cos(k))), T_)
        y = frente(adapta(rt, sk, [prova], D + '/prova%d' % i)[0]); hist.append((round(g, 1), round(y, 1)))
        if abs(y - 2.5) < 1.5: break
        if len(hist) == 1: g = ENDIREITA
        else: (g0, y0), (g1, y1) = hist[-2:]; g = max(-30, min(30, g1 - (y1 - 2.5) * (g1 - g0) / (y1 - y0 if abs(y1 - y0) > .1 else 1)))
    log(rt.get_name(), 'giro e frente da cabeca (cm)', hist); E.save_loaded_asset(rt, False)
    E.delete_directory(D + '/prova0'); [E.delete_directory(D + '/prova%d' % i) for i in range(1, 5) if E.does_directory_exist(D + '/prova%d' % i)]


def no_lugar(a):      # tira o avanco; devolve a velocidade natural
    q = AL.get_num_frames(a); ps = [AL.get_bone_pose_for_frame(a, 'Bip01', f, False) for f in range(q + 1)]; pv = [ML.compose_transforms(AL.get_bone_pose_for_frame(a, 'Bip01-Pelvis', f, False), ps[f]).translation for f in range(q + 1)]
    dx, dy = pv[-1].x - pv[0].x, pv[-1].y - pv[0].y; d = math.hypot(dx, dy)
    if d > 20:
        c = a.get_editor_property('controller'); c.open_bracket('no lugar', False)
        c.set_bone_track_keys('Bip01', [unreal.Vector(p.translation.x - dx * f / q, p.translation.y - dy * f / q, p.translation.z) for f, p in enumerate(ps)], [p.rotation for p in ps], [p.scale3d for p in ps], False); c.close_bracket(False)
    E.save_loaded_asset(a, False); return round(d / a.get_play_length(), 1), round(a.get_play_length(), 2)


def parte1():
    V = {}
    M = {'MOB1_Stand_Relaxed_Idle_v2': 'Mobility_Pro', 'MOB1_Stand_Relaxed_Fgt_v1': 'Mobility_Pro', 'MOB1_Stand_Relaxed_Fgt_v4': 'Mobility_Pro', 'MOB1_Walk_F': 'Mobility_Pro', 'MOB1_Jog_F': 'Mobility_Pro', 'MOB1_Run_F': 'Mobility_Pro', 'MOB1_Crouch_Idle_V2': 'Mobility_Pro', 'MOB1_CrouchWalk_F': 'Mobility_Pro',
         'Walk_02_Cheerful_Loop': 'Walks', 'Walk_04_Texting_Loop': 'Walks', 'Walk_06_Look_Around_Loop': 'Walks', 'Walk_08_Listen_Music_Loop': 'Walks', 'Walk_13_Power_Walk_Loop': 'Walks'}
    sk = E.load_asset(MC + '/Character/Mesh/SK_Mannequin'); L = [MC + '/Animation/%s/Root_Motion/%s' % (d, n) for n, d in M.items()]; log('mco', sk.get_name(), [p for p in L if not E.does_asset_exist(p)])
    rt = retargeter('RTG_MCO', sk); reto(rt, sk, L[0])
    for a in adapta(rt, sk, L, D): V[a.get_name()] = no_lugar(a) + (round(frente(a), 1),)
    # com arma
    if not E.does_asset_exist(U + '/SKM_UEFN'):
        o = unreal.FbxImportUI()
        for k, v in dict(automated_import_should_detect_type=False, import_mesh=True, import_as_skeletal=True, import_animations=False, import_materials=False, import_textures=False, create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH).items(): o.set_editor_property(k, v)
        t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = A + '/fab_movimentos/usar/SKM_UEFN_Mannequin.FBX', U, 'SKM_UEFN'; t.automated, t.replace_existing, t.save, t.options = True, True, False, o; T.import_asset_tasks([t]); log('uefn', list(t.imported_object_paths))
    sk = E.load_asset(U + '/SKM_UEFN'); ts = []
    for f in sorted(glob.glob(A + '/fab_movimentos/usar/M_*.FBX')):
        o = unreal.FbxImportUI()
        for k, v in dict(automated_import_should_detect_type=False, import_mesh=False, import_as_skeletal=True, import_animations=True, import_materials=False, import_textures=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION, skeleton=sk.skeleton).items(): o.set_editor_property(k, v)
        t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = f, U, os.path.basename(f)[:-4]; t.automated, t.replace_existing, t.save, t.options = True, True, False, o; ts.append(t)
    T.import_asset_tasks(ts); L = sorted({str(p).split('.')[0] for t in ts for p in t.imported_object_paths}); log('com arma', len(L)); E.save_directory(U, True, True)
    rt = retargeter('RTG_UEFN', sk); reto(rt, sk, U + '/M_Neutral_Stand_Idle_Loop_Pistol')
    for a in adapta(rt, sk, L, D): V[a.get_name()] = no_lugar(a) + (round(frente(a), 1),)
    json.dump(V, open(JS, 'w'), indent=1); [log(k, v) for k, v in V.items()]


TAB = ('BS_Idle_Walk_Run_RB', 'BS_Pistola_RB', 'BS_Fuzil_RB'); ANTIGA = 47      # a primeira versao que ja recalcula e a 48


def envelhece():      # mudar sample_data pelo Python nao recalcula os triangulos (so o editor visual faz); a versao antiga no arquivo obriga a recalcular ao abrir
    import struct; marca = struct.pack('<4I', 0x697DD581, 0xE64F41AB, 0xAA4A51EC, 0xBEB7B628); pasta = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
    for n in TAB:
        p = pasta + 'Roubo/Anim/' + n + '.uasset'; b = bytearray(open(p, 'rb').read()); i = b.find(marca); assert i > 0; b[i + 16:i + 20] = struct.pack('<i', ANTIGA); open(p, 'wb').write(b); log('marcado', n)


def parte2():
    """liga: BS_Idle_Walk_Run_RB (sem arma), BS_Pistola_RB e BS_Fuzil_RB (com passos de lado e de costas). Cada passo toca na velocidade natural dele."""
    V = json.load(open(JS)); an = lambda n: E.load_asset(D + '/' + n + '_RB'); vel = lambda n: V[n + '_RB'][0]; R0 = '/Game/Roubo/Anim/'
    for n in V:
        x = E.load_asset(D + '/' + n)
        if x.get_editor_property('enable_root_motion'): x.set_editor_property('enable_root_motion', False); E.save_loaded_asset(x, False)

    def monta(bs, linhas):
        ps = list(bs.get_editor_property('blend_parameters'))
        for q in ps[:2]: q.set_editor_property('snap_to_grid', False)
        bs.set_editor_property('blend_parameters', ps); L = []
        for y, dirs in linhas:
            for x, n in dirs: q = unreal.BlendSample(); q.set_editor_property('animation', an(n)); q.set_editor_property('sample_value', unreal.Vector(x, y, 0)); q.set_editor_property('rate_scale', round(y / vel(n), 3) if vel(n) > 5 else 1.0); L.append(q)
        bs.set_editor_property('sample_data', L); bs.set_editor_property('target_weight_interpolation_speed_per_sec', 6.0); E.save_loaded_asset(bs, False); s = bs.get_editor_property('sample_data')
        log(bs.get_name(), 'eixos', [(str(q.get_editor_property('display_name')), q.get_editor_property('min'), q.get_editor_property('max')) for q in ps[:2]], 'passos', len(L), '->', len(s), [(x.get_editor_property('animation').get_name()[:22], x.get_editor_property('sample_value').to_tuple()[:2], round(x.get_editor_property('rate_scale'), 2)) for x in s][:12])
    tres = (-180, 0, 180); b0 = E.load_asset(R0 + 'BS_Idle_Walk_Run_RB'); oito = ((-180, 'B'), (-135, 'BL'), (-90, 'LL'), (-45, 'FL'), (0, 'F'), (45, 'FR'), (90, 'RR'), (135, 'BR'), (180, 'B'))
    for n in ('BS_Pistola_RB', 'BS_Fuzil_RB'):
        if not E.does_asset_exist(R0 + n): E.duplicate_asset(R0 + 'BS_Idle_Walk_Run_RB', R0 + n)
    monta(b0, [(0, [(x, 'MOB1_Stand_Relaxed_Idle_v2') for x in tres]), (120, [(x, 'MOB1_Walk_F') for x in tres]), (330, [(x, 'MOB1_Jog_F') for x in tres]), (600, [(x, 'MOB1_Run_F') for x in tres])])
    for n, k in (('BS_Pistola_RB', 'Pistol'), ('BS_Fuzil_RB', 'Rifle')):
        monta(E.load_asset(R0 + n), [(0, [(x, 'M_Neutral_Stand_Idle_Loop_' + k) for x in tres])] + [(y, [(x, 'M_Neutral_%s_Loop_%s_%s' % (g, d, k)) for x, d in oito]) for y, g in ((190, 'Walk'), (440, 'Run'))] + [(600, [(x, 'M_Neutral_Sprint_Loop_F_' + k) for x in tres])])
    for abp, bs, idle in (('ABP_Unarmed_RB', 'BS_Idle_Walk_Run_RB', 'MOB1_Stand_Relaxed_Idle_v2'), ('ABP_TP_Pistol_RB', 'BS_Pistola_RB', 'M_Neutral_Stand_Idle_Loop_Pistol'), ('ABP_TP_Rifle_RB', 'BS_Fuzil_RB', 'M_Neutral_Stand_Idle_Loop_Rifle')):
        bp = E.load_asset(R0 + abp); tr = []
        for cl, campo, novo in ((unreal.AnimGraphNode_BlendSpacePlayer, 'blend_space', E.load_asset(R0 + bs)), (unreal.AnimGraphNode_SequencePlayer, 'sequence', an(idle))):
            for q in unreal.ObjectIterator(cl):
                if not q.get_path_name().startswith(R0 + abp + '.'): continue
                k = q.get_editor_property('node'); v = k.get_editor_property(campo); nome = v.get_name() if v else ''
                if (campo == 'blend_space' and nome.startswith('BS_')) or nome == 'MM_Idle_RB' or nome.startswith(('MOB1_Stand', 'M_Neutral_Stand')): k.set_editor_property(campo, novo); q.set_editor_property('node', k); tr.append((nome, q.get_editor_property('node').get_editor_property(campo).get_name()))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp, False); log(abp, 'trocas', tr)


try:
    if '1' in PARTE: parte1()
    if '2' in PARTE: parte2(); envelhece()
    if '3' in PARTE:      # a parte 2 marcou os tres arquivos como antigos: ao abrir, a Unreal recalcula os triangulos entre os passos; aqui so grava de novo
        for n in TAB: b = E.load_asset('/Game/Roubo/Anim/' + n); b.modify(); E.save_loaded_asset(b, False); log('tabela', n, len(b.get_editor_property('sample_data')))
    log('mocap ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
