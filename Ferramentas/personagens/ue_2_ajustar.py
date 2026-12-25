# -*- coding: utf-8 -*-
"""PERSONAGENS 2 (dentro da Unreal, commandlet serve): caminhadas no lugar, LODs e movimentos do jogador
adaptados (retarget) do Manny para o esqueleto Rocketbox. Destino: /Game/Pessoas/Jogador."""
import time, traceback, unreal
E = unreal.EditorAssetLibrary
T = unreal.AssetToolsHelpers.get_asset_tools()
PG = '/Game/Pessoas'
t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(str(x) for x in a))
AL = unreal.AnimationLibrary
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)

# 1. tira o avanco das caminhadas (quem move o corpo e o jogo). Guarda a velocidade natural de cada uma.
for g in 'mf':
    for n in ('walk_neutral', 'walk_fast_01', 'walk_stroll_01', 'run_neutral', 'run_fast_01'):
        a = E.load_asset('%s/Animacoes/A_%s_%s' % (PG, g, n))
        q = AL.get_num_frames(a)
        ps = [AL.get_bone_pose_for_frame(a, 'Bip01', k, False) for k in range(q + 1)]
        dy = ps[-1].translation.y - ps[0].translation.y
        log(a.get_name(), 'velocidade natural %.0f cm/s' % (dy / a.get_play_length()))
        if abs(dy) < 20: continue
        c = a.get_editor_property('controller') if hasattr(a, 'controller') else unreal.AnimationDataController
        c.open_bracket('no lugar', False)
        ok = c.set_bone_track_keys('Bip01', [unreal.Vector(p.translation.x, p.translation.y - dy * k / q, p.translation.z) for k, p in enumerate(ps)], [p.rotation for p in ps], [p.scale3d for p in ps], False)
        c.close_bracket(False)
        z = AL.get_bone_pose_for_frame(a, 'Bip01', q, False).translation
        log('  ok', ok, 'fim agora y=%.1f' % z.y)
        E.save_loaded_asset(a, False)

# 1b. comer sentado: tronco, cabeca e bracos de 'beber em pe' sobre a base de 'sentado a mesa'
for g in 'mf':
    p = '%s/Animacoes/A_%s_sit_comendo' % (PG, g)
    if E.does_asset_exist(p): continue
    a = E.duplicate_asset('%s/Animacoes/A_%s_drink_drinking' % (PG, g), p)
    b = E.load_asset('%s/Animacoes/A_%s_sit_table_idle_neutral_01' % (PG, g))
    q, qb = AL.get_num_frames(a), AL.get_num_frames(b)
    c = a.get_editor_property('controller')
    c.open_bracket('comer', False)
    baixo = ['Bip01', 'Bip01-Pelvis', 'Bip01-Spine'] + ['Bip01-%s-%s' % (l, o) for l in 'LR' for o in ('Thigh', 'Calf', 'Foot', 'Toe0')]
    baixo += ['Bip01-L-' + o for o in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]
    oks = []
    for o in baixo:
        ps = [AL.get_bone_pose_for_frame(b, o, min(k, qb), False) for k in range(q + 1)]
        oks.append(c.set_bone_track_keys(o, [x.translation for x in ps], [x.rotation for x in ps], [x.scale3d for x in ps], False))
    c.close_bracket(False)
    E.save_loaded_asset(a, False)
    log(a.get_name(), 'trilhas', sum(oks), 'de', len(oks))

# 2. LODs
SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
for p in E.list_assets(PG + '/Modelos', False):
    m = E.load_asset(p)
    if isinstance(m, unreal.SkeletalMesh) and SM.get_lod_count(m) < 3:
        ok = SM.regenerate_lod(m, 4, True, False)
        E.save_loaded_asset(m, False)
        log(m.get_name(), 'LODs', SM.get_lod_count(m), [SM.get_num_verts(m, i) for i in range(SM.get_lod_count(m))])

# 3. retarget
J = PG + '/Jogador'
if E.does_asset_exist(J + '/IK_Manny'): log('retarget ja feito; ver ue_4_acoes.py'); raise SystemExit
#'Para refazer o retarget, apague antes os arquivos de Content/Pessoas/Jogador com a Unreal fechada'
manny = E.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
novo = E.load_asset(PG + '/Modelos/SKM_Male_Adult_18')


def rig_rocketbox(nome, sk):
    # esqueleto Biped do 3ds Max: a Unreal nao reconhece sozinha, entao as cadeias vao a mao (mesmos nomes das do Manny)
    r = T.create_asset(nome, J, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(r)
    c.set_skeletal_mesh(sk)
    c.set_retarget_root('Bip01-Pelvis')
    cad = [('Spine', 'Spine', 'Spine2'), ('Neck', 'Neck', 'Neck'), ('Head', 'Head', 'Head')]
    for l, q in (('Left', 'L-'), ('Right', 'R-')):
        cad += [(l + 'Leg', q + 'Thigh', q + 'Foot'), (l + 'Foot', q + 'Toe0', q + 'Toe0'), (l + 'Clavicle', q + 'Clavicle', q + 'Clavicle'), (l + 'Arm', q + 'UpperArm', q + 'Hand')]
        for i, n in enumerate(('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')): cad.append((l + n, q + 'Finger%d' % i, q + 'Finger%d2' % i))
    for n, i, f in cad: c.add_retarget_chain(n, 'Bip01-' + i, 'Bip01-' + f, '')
    log(nome, 'cadeias', [(str(x.chain_name), str(c.get_retarget_chain_start_bone(x.chain_name)), str(c.get_retarget_chain_end_bone(x.chain_name))) for x in c.get_retarget_chains()][:9])
    return r


def rig(nome, sk):
    r = T.create_asset(nome, J, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    c = unreal.IKRigController.get_controller(r)
    c.set_skeletal_mesh(sk)
    ok = c.apply_auto_generated_retarget_definition()
    c.apply_auto_fbik()
    log(nome, 'auto', ok, 'raiz', c.get_retarget_root(), len(c.get_retarget_chains()), [str(x.chain_name) for x in c.get_retarget_chains()][:40])
    return r


a, b = rig('IK_Manny', manny), rig_rocketbox('IK_Rocketbox', novo)
rt = T.create_asset('RTG_MannyParaRocketbox', J, unreal.IKRetargeter, unreal.IKRetargetFactory())
c = unreal.IKRetargeterController.get_controller(rt)
S, D = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
c.set_ik_rig(S, a); c.set_ik_rig(D, b)
c.set_preview_mesh(S, manny); c.set_preview_mesh(D, novo)
if c.get_num_retarget_ops() == 0: c.add_default_ops()
c.assign_ik_rig_to_all_ops(S, a); c.assign_ik_rig_to_all_ops(D, b)
c.auto_map_chains(unreal.AutoMapChainType.EXACT, True)
c.auto_align_all_bones(D)
log('ops', [str(c.get_op_name(i)) for i in range(c.get_num_retarget_ops())])
for p in (a, b, rt): E.save_loaded_asset(p, False)
SK = novo.skeleton
pai = lambda b: str(SM.get_bone_parent(novo, b))
log('pais', [(b, pai(b)) for b in ('Bip01-Pelvis', 'Bip01-Spine', 'Bip01-L-Thigh', 'Bip01-L-Clavicle', 'Bip01-L-Finger02', 'Bip01-L-Toe0')])
abp = unreal.AssetRegistryHelpers.get_asset_registry().get_asset_by_object_path('/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed')
c.set_retarget_op_enabled(c.get_index_of_op_by_name('Run IK Rig'), False)
res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([abp], manny, novo, rt, '', '', '', '_RB', J)
for x in res: log('novo', x.package_name, x.asset_class_path.asset_name)
E.save_directory(PG, True, True)
E.save_directory('/Game/Characters', True, True)
log('retarget ok', len(res))
