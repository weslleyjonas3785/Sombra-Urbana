# -*- coding: utf-8 -*-
"""PERSONAGENS 16 (-Editor): movimentos da versao 6. Traz para o corpo do jogador (Rocketbox):
- Quantum Modular Character Free Sample (Fab): parado, andar, correr, pular, cair, pousar e a pose de segurar a arma. Antes: copie fab_quantum/ue/Content/QuantumCharacter para Content.
- fab_do_usuario/andar_agachado.fbx (Crouched Walking, do usuario): andar agachado. - Dynamic Falling & Rolling (Fab): rolar. - Getting Up 01/02 (Klian, Fab, CC-BY): levantar do chao.
Resultado em /Game/Roubo/Anim/V6; os ossos vao para poses6.json (para desenhar com ver_poses.py). Depois: ue_17_monta6.py."""
import os
_a = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); _t = open(_a + '/ue_9_mocap.py', encoding='utf-8').read(); exec(_t[:_t.index('def parte1():')])
D6 = '/Game/Roubo/Anim/V6'; D = D6; F6 = '/Game/Roubo/Anim/Fontes6'


def importa(arq, pasta, nome, esqueleto=None):
    o = unreal.FbxImportUI(); m = esqueleto is None
    for k, v in dict(automated_import_should_detect_type=False, import_mesh=m, import_as_skeletal=True, import_animations=True, import_materials=False, import_textures=False, create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH if m else unreal.FBXImportType.FBXIT_ANIMATION).items(): o.set_editor_property(k, v)
    if not m: o.set_editor_property('skeleton', esqueleto)
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = arq, pasta, nome; t.automated, t.replace_existing, t.save, t.options = True, True, False, o; T.import_asset_tasks([t])
    return [str(p).split('.')[0] for p in t.imported_object_paths]


def carrega(ps, cl): return [x for x in (E.load_asset(p) for p in ps) if isinstance(x, cl)]


def pasta_toda(p): return [str(x).split('.')[0] for x in E.list_assets(p, True, False)]


def leva(rt, sk, L, prova=None):
    if prova: reto(rt, sk, prova)
    for a in adapta(rt, sk, L, D6): V[a.get_name()] = no_lugar(a) + (round(frente(a), 1),) if a.get_name()[:8] in MANTEM else (0, round(a.get_play_length(), 2), round(frente(a), 1)); log(a.get_name(), V[a.get_name()])


V = {}; MANTEM = ('A_MM_Run', 'A_MM_Wal', 'A_MF_Run', 'A_MF_Wal', 'crouch_w', 'tiptoe_w', 'run_jog_', 'run_spri', 'andar_ag')
try:
    P = os.environ.get('PARTE16', 'q,r,l,u').split(',')
    if 'q' in P:
        QA = '/Game/QuantumCharacter/'; sk = E.load_asset(QA + 'Mesh/SKM_QuantumCharacter_NoHead'); L = [QA + 'Demo/Animations/' + n for n in ('A_MM_Idle', 'A_MM_Walk_Fwd', 'A_MM_Run_Fwd', 'A_MF_Walk_Fwd', 'A_MF_Run_Fwd', 'A_MM_Jump', 'A_MM_Fall_Loop', 'A_MM_Land', 'A_Preset_Pose_0')]
        leva(retargeter('RTG_QUANTUM', sk), sk, L, L[0])
    if 'r' in P:
        importa(_a + '/fab_rolar/RM_Roll_left.fbx', F6 + '/Rolar', 'RM_Roll_left'); sk = carrega(pasta_toda(F6 + '/Rolar'), unreal.SkeletalMesh)[0]; ps = [x.get_path_name().split('.')[0] for x in carrega(pasta_toda(F6 + '/Rolar'), unreal.AnimSequence)]
        for n in ('RM_Roll_right', 'RM_Roll_front', 'RM_Roll_back'): ps += importa(_a + '/fab_rolar/%s.fbx' % n, F6 + '/Rolar', n, sk.skeleton)
        leva(retargeter('RTG_ROLAR', sk), sk, sorted(set(ps)))
    if 'l' in P:
        sk = E.load_asset(MC + '/Character/Mesh/SK_Mannequin'); ps = importa(_a + '/fab_levanta_costas/AnimUE4_GettingUp_UP.FBX', F6 + '/Levanta', 'Levanta_Costas', sk.skeleton) + importa(_a + '/fab_levanta_frente/AnimUE4_GettingUp_DOWN.FBX', F6 + '/Levanta', 'Levanta_Frente', sk.skeleton)
        leva(E.load_asset(J + '/RTG_MCO'), sk, ps)
    if 'u' in P:      # animacoes que o usuario mandou (Mixamo): fab_do_usuario/<nome>.fbx vira U_<nome>
        import glob
        SOU = [x for x in os.environ.get('SOU', '').split(',') if x]      # SOU=nome,nome: so essas
        if not SOU: importa(_a + '/fab_do_usuario/andar_agachado.fbx', F6 + '/Usuario', 'andar_agachado')
        sk = carrega(pasta_toda(F6 + '/Usuario'), unreal.SkeletalMesh)[0]
        for f in sorted(glob.glob(_a + '/fab_do_usuario/*.fbx')):
            n = os.path.basename(f)[:-4]
            if n != 'andar_agachado' and (not SOU or n in SOU): importa(f, F6 + '/Usuario', n, sk.skeleton)
        fs = {}
        for x in carrega(pasta_toda(F6 + '/Usuario'), unreal.AnimSequence):
            if (x.get_play_length() > .1 or 'pose' in x.get_name()) and 'Take_001' not in x.get_name(): fs[x.get_name()] = x.get_path_name().split('.')[0]
        log('usuario', list(fs)); rt = retargeter('RTG_USUARIO', sk)
        for k, p in fs.items():
            if SOU and not any(k.startswith(x) for x in SOU): continue
            n = 'U_' + max((os.path.basename(f)[:-4] for f in glob.glob(_a + '/fab_do_usuario/*.fbx') if k.startswith(os.path.basename(f)[:-4])), key=len)
            if E.does_asset_exist(D6 + '/' + n): E.delete_asset(D6 + '/' + n)
            a = adapta(rt, sk, [p], D6)[0]; V[n] = (no_lugar(a) if any(w in n for w in ('andar', 'corre')) else (0, round(a.get_play_length(), 2))) + (round(frente(a), 1),); E.save_loaded_asset(a, False); E.rename_asset(a.get_path_name().split('.')[0], D6 + '/' + n); log(n, V[n])
    E.save_directory(F6, True, True); E.save_directory(D6, False, True); V0 = json.load(open(_a + '/mov6.json')) if os.path.exists(_a + '/mov6.json') else {}; V0.update(V); json.dump(V0, open(_a + '/mov6.json', 'w'), indent=1)
    log('mov6 ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()