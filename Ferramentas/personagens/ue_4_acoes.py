# -*- coding: utf-8 -*-
"""PERSONAGENS 4 (dentro da Unreal, commandlet serve): movimentos com arma do jogador e dos policiais e poses novas.
1. Adapta (retarget) ABP_Unarmed, ABP_TP_Pistol, ABP_TP_Rifle, recarga, tiro e mortes do Manny para o corpo Rocketbox, com a coluna RETA.
   Destino /Game/Roubo/Anim. ENDIREITA = graus que o tronco volta para tras.
2. Cria as poses A_{m,f}_{maos_ao_alto, deitar, ajoelhar, algemado, algemado_anda, dirigindo, passageiro, medo} em /Game/Pessoas/Animacoes (tabela POSES).
Para refazer a parte 1 apague Content/Roubo/Anim com a Unreal fechada."""
import math, os, time, unreal
E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; ML = unreal.MathLibrary
t0 = time.time(); log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
J, DEST, AN = '/Game/Pessoas/Jogador', '/Game/Roubo/Anim', '/Game/Pessoas/Animacoes/A_'
MA = '/Game/Characters/Mannequins/Anims/'
ENDIREITA = 9.0
COL = ['Bip01', 'Bip01-Pelvis', 'Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2', 'Bip01-Neck', 'Bip01-Head']
SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
corpo = {g: E.load_asset('/Game/Pessoas/Modelos/SKM_' + n) for g, n in (('m', 'Male_Adult_18'), ('f', 'Female_Adult_01'))}


def fk(a, f, bones):
    T = unreal.Transform(); r = {}
    for b in bones: T = ML.compose_transforms(AL.get_bone_pose_for_frame(a, b, f, False), T); r[b] = T
    return r


def inclina(a):
    r = fk(a, AL.get_num_frames(a) // 2, COL); d = r['Bip01-Head'].translation - r['Bip01-Pelvis'].translation
    return 'cabeca %.1f cm a frente do quadril' % d.y


# ------------------------------------------------ 1. retarget
if not E.does_asset_exist(DEST + '/ABP_Unarmed_RB'):
    manny = E.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'); novo = corpo['m']
    rt = E.load_asset(J + '/RTG_MannyParaRocketbox')
    c = unreal.IKRetargeterController.get_controller(rt); D = unreal.RetargetSourceOrTarget.TARGET
    c.set_retarget_op_enabled(c.get_index_of_op_by_name('Run IK Rig'), False)
    for tent in range(2):        # mede e corrige: a pose de referencia do alvo inclina para frente o que o resultado deve voltar para tras
        c.auto_align_all_bones(D)
        q = c.get_rotation_offset_for_retarget_pose_bone('Bip01-Spine', D)
        giro = unreal.Rotator(0, 0, 0)
        k = math.radians(ENDIREITA) / 2 * (1 if tent == 0 else -1)
        c.set_rotation_offset_for_retarget_pose_bone('Bip01-Spine', ML.multiply_quat_quat(q, unreal.Quat(0, 0, math.sin(k), math.cos(k))), D)
        x = unreal.IKRetargetBatchOperation.duplicate_and_retarget([unreal.AssetRegistryHelpers.get_asset_registry().get_asset_by_object_path(MA + 'Unarmed/MM_Idle.MM_Idle')], manny, novo, rt, '', '', '', '_T%d' % tent, DEST + '/teste')
        a = x[0].get_asset(); y = (lambda r: (r['Bip01-Head'].translation - r['Bip01-Pelvis'].translation).y)(fk(a, 5, COL))
        log('tentativa', tent, inclina(a))
        if abs(y) < 7: break
    E.save_loaded_asset(rt, False)
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    L = [MA + 'Unarmed/ABP_Unarmed', '/Game/Variant_Shooter/Anims/ABP_TP_Pistol', '/Game/Variant_Shooter/Anims/ABP_TP_Rifle'] + [MA + p for p in ('Pistol/MM_Pistol_Fire', 'Pistol/MM_Pistol_Reload', 'Pistol/MM_Pistol_Equip', 'Rifle/MM_Rifle_Fire', 'Rifle/MM_Rifle_Reload', 'Rifle/MM_Rifle_Equip',
         'Death/MM_Death_Back_01', 'Death/MM_Death_Front_01', 'Death/MM_Death_Left_01', 'Rifle/HitReact/MM_HitReact_Front_Med_01')]
    L = [reg.get_asset_by_object_path(p + '.' + p.split('/')[-1]) for p in L]
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(L, manny, novo, rt, '', '', '', '_RB', DEST)
    log('retarget', len(res), [str(x.asset_name) for x in res][:60])
    E.save_directory(DEST, True, True)
    for n in ('MM_Idle_RB', 'MF_Unarmed_Jog_Fwd_RB', 'MF_Pistol_Idle_ADS_RB', 'MF_Rifle_Idle_ADS_RB'):
        a = E.load_asset(DEST + '/' + n)
        if a: log(n, inclina(a))

# ------------------------------------------------ 2. poses
V = unreal.Vector
CAD = ['Bip01', 'Bip01-Pelvis', 'Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2', 'Bip01-Neck', 'Bip01-Head'] + ['Bip01-%s-%s' % (l, o) for l in 'LR' for o in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger1', 'Thigh', 'Calf', 'Foot', 'Toe0')]
PAI = {b: str(SM.get_bone_parent(corpo['m'], b)) for b in CAD}
log('pais', {k: PAI[k] for k in ('Bip01-L-Clavicle', 'Bip01-L-Thigh', 'Bip01-L-Hand', 'Bip01-L-Finger1')})


def arco(a, b):
    """menor giro que leva a direcao a para b"""
    a, b = ML.normal(a, 1e-6), ML.normal(b, 1e-6); d = ML.dot_vector_vector(a, b)
    if d > .99999: return unreal.Quat(0, 0, 0, 1)
    x = ML.cross_vector_vector(a, b)
    if d < -.9999: return unreal.Quat(0, 0, 1, 0)
    s = math.sqrt((1 + d) * 2); return unreal.Quat(x.x / s, x.y / s, x.z / s, s / 2)


def giro(eixo, graus): k = math.radians(graus) / 2; s = math.sin(k); return unreal.Quat(eixo[0] * s, eixo[1] * s, eixo[2] * s, math.cos(k))


MQ = ML.multiply_quat_quat
FILHO = {'Clavicle': 'UpperArm', 'UpperArm': 'Forearm', 'Forearm': 'Hand', 'Hand': 'Finger1', 'Thigh': 'Calf', 'Calf': 'Foot', 'Foot': 'Toe0'}


def posar(a, f, metas, raiz=None, tronco=None, z=None, cabeca=None):
    """devolve {osso: transform local}. metas = {'UpperArm': (fora, frente, cima)} vale para os dois lados (fora = para o lado de cada braco)
    ou {'R-UpperArm': ...}. raiz = giro do corpo todo (eixo, graus). tronco = graus para frente. z = altura do quadril (cm)."""
    loc = {b: AL.get_bone_pose_for_frame(a, b, f, False) for b in CAD}
    if raiz or z is not None:
        t = loc['Bip01']; p = t.translation
        r = MQ(giro(*raiz), t.rotation.quaternion() if hasattr(t.rotation, 'quaternion') else t.rotation) if raiz else t.rotation
        loc['Bip01'] = unreal.Transform(p if z is None else V(p.x, p.y, z), ML.quat_rotator(r) if isinstance(r, unreal.Quat) else r, t.scale3d)

    def comp(b):
        T = loc[b]; p = PAI[b]
        while p in loc: T = ML.compose_transforms(T, loc[p]); p = PAI[p]
        return T

    def gira_mundo(b, q):
        T = comp(b); R = MQ(q, T.rotation if isinstance(T.rotation, unreal.Quat) else T.rotation.quaternion())
        pr = comp(PAI[b]).rotation if PAI[b] in loc else unreal.Quat(0, 0, 0, 1)
        pr = pr if isinstance(pr, unreal.Quat) else pr.quaternion()
        inv = unreal.Quat(-pr.x, -pr.y, -pr.z, pr.w); l = MQ(inv, R); o = loc[b]; loc[b] = tq(o.translation, l, o.scale3d)
    if tronco:
        for b in ('Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2'): gira_mundo(b, giro((-1, 0, 0), tronco / 3))
    if cabeca: gira_mundo('Bip01-Neck', giro((-1, 0, 0), cabeca))
    for o in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot'):
        for l in 'LR':
            m = metas.get(l + '-' + o, metas.get(o))
            if not m: continue
            b = 'Bip01-%s-%s' % (l, o); lado = FORA[l]
            d = comp('Bip01-%s-%s' % (l, FILHO[o])).translation - comp(b).translation
            gira_mundo(b, arco(d, V(lado * m[0], m[1], m[2])))
    return loc


def tq(p, q, s):
    t = unreal.Transform(); t.translation = p; t.scale3d = s
    try: t.rotation = q
    except Exception: t.rotation = ML.quat_rotator(q)
    return t


FORA = {}
a = E.load_asset(AN + 'm_idle_neutral_01'); _l = {b: AL.get_bone_pose_for_frame(a, b, 0, False) for b in CAD}


def _c(b):
    T = _l[b]; p = PAI[b]
    while p in _l: T = ML.compose_transforms(T, _l[p]); p = PAI[p]
    return T.translation


for l in 'LR': FORA[l] = 1 if _c('Bip01-%s-UpperArm' % l).x > 0 else -1
log('lados', FORA, 'quadril z %.0f' % _c('Bip01-Pelvis').z, 'raiz', _l['Bip01'].rotation, type(_l['Bip01'].rotation).__name__)
CIMA = {'Clavicle': (1, 0, .5), 'UpperArm': (.8, .15, .75), 'Forearm': (-.12, .1, 1), 'Hand': (-.1, .1, 1)}
CHAO = {'UpperArm': (.75, .6, -.1), 'Forearm': (-.35, .9, -.05), 'Hand': (-.6, .8, 0)}      # deitado: a cabeca aponta para +y
JOELHO = {'Thigh': (.12, .22, -1), 'Calf': (.02, -1, -.12), 'Foot': (0, -.75, -.6)}
TRAS = {'UpperArm': (.28, -.42, -1), 'Forearm': (-.62, -.42, -.72), 'Hand': (-.7, -.2, -.6)}
ORELHA = {'UpperArm': (.75, .5, -.1), 'Forearm': (-.55, .1, .9), 'Hand': (-.7, -.2, .6)}
# nome: lista de (segundos ate chegar, metas, opcoes); a base e o parado natural
POSES = {
    'maos_ao_alto': [(0, {}, {}), (.32, CIMA, {}), (1.6, CIMA, dict(tronco=2)), (3.0, CIMA, {})],
    'ajoelhar': [(0, CIMA, {}), (.75, dict(CIMA, **JOELHO), dict(z=52)), (3.0, dict(CIMA, **JOELHO), dict(z=52))],
    'algemado': [(0, dict(CIMA, **JOELHO), dict(z=52)), (.6, dict(TRAS, **JOELHO), dict(z=52, tronco=8)), (4.0, dict(TRAS, **JOELHO), dict(z=52, tronco=8))],
    'deitar': [(0, {}, {}), (.45, dict(ORELHA, **JOELHO), dict(z=52, tronco=25)), (.95, dict(CHAO), dict(z=17, raiz=((-1, 0, 0), 88))), (4.0, dict(CHAO), dict(z=17, raiz=((-1, 0, 0), 88)))],
    'medo': [(0, {}, {}), (.4, dict(ORELHA, **JOELHO), dict(z=50, tronco=35)), (1.4, dict(ORELHA, **JOELHO), dict(z=50, tronco=40)), (2.4, dict(ORELHA, **JOELHO), dict(z=50, tronco=35))],
}
FPS = 30
CARREGA = {'UpperArm': (.18, .3, -.92), 'Forearm': (-.08, .96, .12), 'Hand': (-.25, .95, .05)}
AGACHA = {'Thigh': (.25, .85, -.4), 'Calf': (.05, -.35, -.93), 'Foot': (.1, .9, -.35)}
BAND = {'L-UpperArm': (.2, .5, -.8), 'L-Forearm': (-.55, .8, .12), 'L-Hand': (-.6, .75, .1), 'R-UpperArm': (.3, .4, -.85)}
RETO = {'Thigh': (.08, -.98, -.08), 'Calf': (.05, -.99, .04), 'Foot': (0, -.9, -.4)}
_r = ((-1, 0, 0), 80)
_nada = lambda b, k: dict(RETO, **{'UpperArm': b[0], 'Forearm': b[1], 'Hand': b[1], 'L-Thigh': (.1, -.95, k), 'R-Thigh': (.1, -.95, -k)})
_boia = lambda a, k: {'UpperArm': (.85, .35, -.35 + a), 'Forearm': (.5, .8, -.1 - a), 'Hand': (.4, .9, 0), 'L-Thigh': (.2, .5 + k, -.8), 'R-Thigh': (.2, .5 - k, -.8), 'Calf': (.05, -.35, -.9), 'Foot': (0, .5, -.8)}
# recolher dinheiro: as duas maos vao a frente, e a direita leva por cima do ombro para a mochila
PEGA = {'UpperArm': (.2, .6, -.75), 'Forearm': (-.15, .95, .1), 'Hand': (-.1, .95, 0)}
MOCH = {'L-UpperArm': (.22, .4, -.88), 'L-Forearm': (-.2, .9, .05), 'L-Hand': (-.2, .9, 0), 'R-UpperArm': (.6, .3, .72), 'R-Forearm': (-.4, -.72, .35), 'R-Hand': (-.2, -.75, -.55)}
NOVAS = {
    'carrega': [(0, CARREGA, {}), (1, CARREGA, dict(tronco=-4)), (2, CARREGA, {})],
    'pegar_caixa': [(0, {}, {}), (.55, dict(AGACHA, UpperArm=(.2, .55, -.8), Forearm=(-.1, .5, -.85), Hand=(-.2, .5, -.8)), dict(z=63, tronco=42)), (.9, dict(AGACHA, UpperArm=(.2, .5, -.8), Forearm=(-.15, .8, -.55), Hand=(-.3, .7, -.5)), dict(z=63, tronco=38)), (1.6, CARREGA, {})],
    'bandagem': [(0, dict(BAND, **{'R-Forearm': (-.8, .55, .1), 'R-Hand': (-.85, .5, 0)}), dict(tronco=6)), (.35, dict(BAND, **{'R-Forearm': (-.7, .6, .45), 'R-Hand': (-.8, .4, .4)}), dict(tronco=6)), (.7, dict(BAND, **{'R-Forearm': (-.65, .85, .05), 'R-Hand': (-.8, .55, -.2)}), dict(tronco=6)), (1.0, dict(BAND, **{'R-Forearm': (-.8, .55, .1), 'R-Hand': (-.85, .5, 0)}), dict(tronco=6))],
    'comer': [(0, {'R-UpperArm': (.25, .4, -.88), 'R-Forearm': (-.25, .9, .3), 'R-Hand': (-.3, .85, .35)}, {}), (.6, {'R-UpperArm': (.35, .55, -.75), 'R-Forearm': (-.5, .05, .87), 'R-Hand': (-.55, -.45, .6)}, {}), (1.1, {'R-UpperArm': (.35, .55, -.75), 'R-Forearm': (-.5, .08, .87), 'R-Hand': (-.55, -.45, .6)}, {}), (1.7, {'R-UpperArm': (.25, .4, -.88), 'R-Forearm': (-.25, .9, .3), 'R-Hand': (-.3, .85, .35)}, {})],
    'nadar': [(t, _nada(b, k), dict(z=95, raiz=_r)) for t, b, k in ((0, ((.22, .97, .02), (.05, .99, 0)), .22), (.35, ((.75, .62, -.15), (.55, .75, -.35)), -.2), (.7, ((.9, .05, -.35), (.1, .75, -.65)), .2), (.95, ((.55, .3, -.7), (-.35, .92, .05)), -.18), (1.3, ((.22, .97, .02), (.05, .99, 0)), .22))],
    'coletar': [(0, PEGA, dict(tronco=12)), (.4, PEGA, dict(tronco=17)), (.85, MOCH, dict(tronco=2)), (1.1, MOCH, dict(tronco=2)), (1.5, PEGA, dict(tronco=12))],
    'boiar': [(t, _boia(a, k), dict(z=88)) for t, a, k in ((0, 0, .35), (.5, .3, -.1), (1.0, 0, -.35), (1.5, .3, .1), (2.0, 0, .35))],
}
if os.environ.get('POSES') == 'novas': POSES = NOVAS


def mistura(A, B, k): return {b: ML.t_lerp(A[b], B[b], k) for b in A}


def grava(nome, base, quadros, g):
    p = AN + '%s_%s' % (g, nome)
    if E.does_asset_exist(p): E.delete_asset(p)
    s = E.duplicate_asset(base.get_path_name().split('.')[0], p); c = s.get_editor_property('controller')
    c.open_bracket(nome, False)
    n = len(quadros); c.set_number_of_frames(unreal.FrameNumber(n - 1), False)
    outros = [b for b in AL.get_animation_track_names(s) if str(b) not in CAD]
    ok = 0
    for b in outros:
        x = AL.get_bone_pose_for_frame(base, b, 0, False); ok += c.set_bone_track_keys(b, [x.translation] * n, [x.rotation if isinstance(x.rotation, unreal.Quat) else x.rotation.quaternion()] * n, [x.scale3d] * n, False)
    for b in CAD:
        ok += c.set_bone_track_keys(b, [q[b].translation for q in quadros], [q[b].rotation if isinstance(q[b].rotation, unreal.Quat) else q[b].rotation.quaternion() for q in quadros], [q[b].scale3d for q in quadros], False)
    c.close_bracket(False); E.save_loaded_asset(s, False)
    r = fk(s, n - 1, COL); log(p.split('/')[-1], 'quadros', n, 'trilhas', ok, '%.2fs' % s.get_play_length(), 'cabeca', [round(v) for v in (r['Bip01-Head'].translation.x, r['Bip01-Head'].translation.y, r['Bip01-Head'].translation.z)])


def agachado(w, f, baixa, abre=0.0, tronco=34, cabeca=-26, passo=.72, bracos=None):
    """abaixa o quadril e dobra os joelhos sem tirar os pes do lugar (as passadas ficam menores)"""
    L = {b: AL.get_bone_pose_for_frame(w, b, f, False) for b in CAD}

    def c(b):
        T = L[b]; p = PAI[b]
        while p in L: T = ML.compose_transforms(T, L[p]); p = PAI[p]
        return T.translation
    ge = L['Bip01'].translation; m = {'UpperArm': (.3, .3, -.9), 'Forearm': (-.2, .9, -.05), 'Hand': (-.25, .9, -.1)}; m = dict(bracos) if bracos else m
    for l in 'LR':
        q, j, p, d = [c('Bip01-%s-%s' % (l, o)) for o in ('Thigh', 'Calf', 'Foot', 'Toe0')]; A, B = ML.vector_distance(q, j), ML.vector_distance(j, p)
        q2 = V(q.x, q.y - 8, q.z - baixa); alvo = V(p.x + FORA[l] * abre, q.y + (p.y - q.y) * passo, p.z); e = alvo - q2; D = min(ML.vector_distance(q2, alvo), A + B - .5); u = ML.normal(e, 1e-6)
        k = (A * A - B * B + D * D) / (2 * D); h = math.sqrt(max(0, A * A - k * k)); fr = V(FORA[l] * .22, 1, 0); fr = ML.normal(fr - u * ML.dot_vector_vector(fr, u), 1e-6); jo = q2 + u * k + fr * h; t = jo - q2; s = q2 + u * D - jo; o = d - p
        for n, x in (('Thigh', t), ('Calf', s), ('Foot', o)): x = ML.normal(x, 1e-6); m['%s-%s' % (l, n)] = (x.x * FORA[l], x.y, x.z)
    return posar(w, f, m, z=ge.z - baixa, tronco=tronco, cabeca=cabeca)


if os.environ.get('POSES') == 'bandido':
    # virar bandido, desvirar e andar furtivo com a mochila na mao esquerda. Os tempos sao usados em jogador.bp (PassoCena)
    w, b = E.load_asset(AN + 'm_walk_neutral'), E.load_asset(AN + 'm_idle_neutral_01'); ALCA = {'L-UpperArm': (.22, -.02, -1), 'L-Forearm': (.1, .16, -1), 'L-Hand': (.02, .08, -1), 'R-UpperArm': (.3, .3, -.9), 'R-Forearm': (-.2, .85, -.2), 'R-Hand': (-.25, .9, -.1)}
    fu = [agachado(b, f, 15, 4, 19, -15, .95, ALCA) for f in range(0, min(121, AL.get_num_frames(b)))]; grava('furtivo', b, fu, 'm')
    n = AL.get_num_frames(w); grava('furtivo_anda', w, [agachado(w, round(k * 1.4) % (n + 1), 15, 0, 21, -17, .95, ALCA) for k in range(int(n / 1.4) + 1)], 'm')
    OMBRO = {'L-UpperArm': (.65, .25, -.45), 'L-Forearm': (-.45, .25, .85), 'L-Hand': (-.6, -.2, .7), 'R-UpperArm': (.3, .3, -.9), 'R-Forearm': (-.35, .85, .1)}
    MEXE = lambda d, u=0.0: dict(AGACHA, **{'L-UpperArm': (.25, .5, -.8), 'L-Forearm': (-.1, .85, -.45), 'L-Hand': (-.2, .8, -.5), 'R-UpperArm': (.25, .55, -.78 + u), 'R-Forearm': (-.2, .75, -.6 + d), 'R-Hand': (-.2, .55, -.8 + d)})
    CABECA = dict(AGACHA, UpperArm=(.62, .55, .5), Forearm=(-.72, -.18, .72), Hand=(-.8, -.3, .3)); QUEIXO = dict(AGACHA, UpperArm=(.5, .75, -.25), Forearm=(-.62, -.3, .72), Hand=(-.75, -.45, .3))
    DOBRA = dict(z=63, tronco=36, cabeca=8); RETO2 = dict(z=63, tronco=14, cabeca=-4)
    F0 = fu[0]; so = {'vira_bandido': [(0, {}, {}), (.5, OMBRO, dict(tronco=4)), (1.2, MEXE(0), DOBRA), (1.8, MEXE(.12), DOBRA), (2.2, MEXE(-.12, .05), DOBRA), (2.6, MEXE(.15), DOBRA), (3.0, MEXE(-.12), DOBRA), (3.45, dict(AGACHA, UpperArm=(.3, .6, -.7), Forearm=(-.45, .85, .3), Hand=(-.5, .8, .3)), RETO2), (4.0, CABECA, RETO2), (4.55, QUEIXO, RETO2), (5.0, MEXE(0), DOBRA), (5.9, None, None), (6.1, None, None)],
                        'desvira': [(0, None, None), (.7, MEXE(0), DOBRA), (1.3, QUEIXO, RETO2), (1.75, CABECA, RETO2), (2.2, dict(AGACHA, UpperArm=(.3, .6, -.7), Forearm=(-.45, .85, .3), Hand=(-.5, .8, .3)), RETO2), (2.6, MEXE(0), DOBRA), (3.2, MEXE(-.1), DOBRA), (4.0, OMBRO, dict(tronco=4)), (4.7, {}, {})]}
    for nome, ks in so.items():
        P = [(int(round(t * FPS)), F0 if m is None else posar(b, 0, m, **o)) for t, m, o in ks]; q = []
        for (f0, A), (f1, B) in zip(P, P[1:]):
            for f in range(f0, f1): k = (f - f0) / (f1 - f0); q.append(mistura(A, B, k * k * (3 - 2 * k)))
        grava(nome, b, q + [P[-1][1]], 'm')
    POSES = {}
if os.environ.get('POSES') == 'guarda':
    # andar e esperar com o guarda-chuva na mao direita; guarda.json = encaixe no osso da mao (lido por roubo/2_blueprints.py)
    import json; GUARDA = {'R-UpperArm': (.12, .4, -.9), 'R-Forearm': (-.3, .5, .8), 'R-Hand': (-.15, .45, .88)}; enc = {}
    def mao(a, f):
        T, b = None, 'Bip01-R-Hand'
        while b and b != 'None': x = AL.get_bone_pose_for_frame(a, b, f, False); T = x if T is None else ML.compose_transforms(T, x); b = str(SM.get_bone_parent(corpo[g], b))
        return T
    for g in 'mf':
        w, b = E.load_asset(AN + g + '_walk_neutral'), E.load_asset(AN + g + '_idle_neutral_01')
        grava('guarda_anda', w, [posar(w, f, GUARDA) for f in range(AL.get_num_frames(w) + 1)], g); grava('guarda_para', b, [posar(b, f, GUARDA) for f in range(0, min(91, AL.get_num_frames(b)))], g)
        h = mao(E.load_asset(AN + g + '_guarda_para'), 0); lx = -1 if h.translation.x < 0 else 1; p = h.translation + unreal.Vector(-lx * 2, 4, 7)
        rel = ML.make_relative_transform(unreal.Transform(p, unreal.Rotator(0, 0, 0) if lx < 0 else unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1)), h); ro = ML.quat_rotator(rel.rotation) if isinstance(rel.rotation, unreal.Quat) else rel.rotation
        enc[g] = dict(pos=[round(v, 2) for v in rel.translation.to_tuple()], giro=[round(ro.roll, 2), round(ro.pitch, 2), round(ro.yaw, 2)]); log('guarda', g, [round(v) for v in h.translation.to_tuple()], enc[g])
    json.dump(enc, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guarda.json'), 'w'), indent=1); POSES = {}
if os.environ.get('POSES') == 'volante':
    # maos no volante girando com a direcao: quadro 0 = tudo para a esquerda, meio = reto, ultimo = tudo para a direita (viatura.bp escolhe o quadro)
    GRAUS, RAIO, ABRE = 80, 17.0, 18
    for g in 'mf':
        s = E.load_asset(AN + g + '_sit_chair_idle_neutral_01'); PERNA = {'Thigh': (.12, 1, .12), 'Calf': (0, .72, -.7), 'Foot': (0, .8, -.3)}; BR = dict(PERNA, UpperArm=(.12, .55, -.8), Forearm=(-.12, .95, .28), Hand=(-.2, .9, .2)); L = posar(s, 0, BR, tronco=-6)

        def c(b):
            T = L[b]; p = PAI[b]
            while p in L: T = ML.compose_transforms(T, L[p]); p = PAI[p]
            return T.translation
        ma, mb = c('Bip01-L-Hand'), c('Bip01-R-Hand'); C = (ma + mb) * .5 + V(0, 0, 1); q = []; cima = ML.normal(V(0, .42, .9), 1e-6)
        for k in range(31):
            x = k / 15 - 1; m = dict(PERNA)
            for l in 'LR':
                an = math.radians(ABRE + (GRAUS * x if FORA[l] == FORA['L'] else -GRAUS * x)); alvo = C + V(FORA[l] * RAIO * math.cos(an), 0, 0) + cima * (RAIO * math.sin(an)); o, e, h = [c('Bip01-%s-%s' % (l, z)) for z in ('UpperArm', 'Forearm', 'Hand')]
                A, B = ML.vector_distance(o, e), ML.vector_distance(e, h); d = alvo - o; D = min(ML.vector_distance(o, alvo), A + B - .5); z = ML.normal(d, 1e-6); j = (A * A - B * B + D * D) / (2 * D); al = math.sqrt(max(0, A * A - j * j)); po = V(FORA[l] * .45, 0, -1); po = ML.normal(po - z * ML.dot_vector_vector(po, z), 1e-6)
                co = o + z * j + po * al; a1 = ML.normal(co - o, 1e-6); a2 = ML.normal(o + z * D - co, 1e-6); m[l + '-UpperArm'] = (a1.x * FORA[l], a1.y, a1.z); m[l + '-Forearm'] = (a2.x * FORA[l], a2.y, a2.z); m[l + '-Hand'] = (-.25 - .5 * math.sin(an), .85, .25 + .1 * math.cos(an))
            q.append(posar(s, 0, m, tronco=-6))
        grava('volante', s, q, g)
    POSES = {}
if os.environ.get('POSES') == 'algema':      # em pe, algemado, respirando (preso parado ao lado da viatura)
    for g in 'mf': b = E.load_asset(AN + g + '_idle_neutral_01'); grava('algemado_para', b, [posar(b, f, TRAS, tronco=10) for f in range(0, min(151, AL.get_num_frames(b)))], g)
    POSES = {}
if os.environ.get('POSES') == 'provador':      # provador da loja de roupas (jogador.bp: AbreProva): em pe, bracos abertos, respirando
    b = E.load_asset(AN + 'm_idle_neutral_01'); grava('provador', b, [posar(b, f, dict(UpperArm=(1, .02, -.1), Forearm=(1, .06, -.04), Hand=(1, .08, -.06))) for f in range(0, min(121, AL.get_num_frames(b)))], 'm'); POSES = {}
if os.environ.get('POSES') == 'preso_carro':      # entrar na viatura com as maos presas atras: U_entrar_carro com os bracos de algemado_para
    BR = ['Bip01-%s-%s' % (l, o) for l in 'LR' for o in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]; b = E.load_asset(DEST + '/V6/U_entrar_carro'); x = E.load_asset(AN + 'm_algemado_para'); q = []
    for f in range(AL.get_num_frames(b)):
        p = {o: AL.get_bone_pose_for_frame(b, o, f, False) for o in CAD}
        for o in BR: p[o] = AL.get_bone_pose_for_frame(x, o, 0, False)
        q.append(p)
    grava('entra_algemado', b, q, 'm'); POSES = {}
if os.environ.get('POSES') == 'agacha':
    for g in 'mf':
        w = E.load_asset(AN + g + '_walk_neutral'); grava('agacha_anda', w, [agachado(w, f, 30) for f in range(AL.get_num_frames(w) + 1)], g)
        b = E.load_asset(AN + g + '_idle_neutral_01'); grava('agacha', b, [agachado(b, f, 36, 6) for f in range(0, min(121, AL.get_num_frames(b)))], g)
    POSES = {}
for g in 'mf':
    if os.environ.get('POSES') in ('agacha', 'algema', 'bandido', 'guarda', 'volante', 'preso_carro', 'provador'): break
    b = E.load_asset(AN + g + '_idle_neutral_01')
    for nome, ks in POSES.items():
        if os.environ.get('SOPOSE') and nome not in os.environ['SOPOSE'].split(','): continue
        P = [(int(t * FPS), posar(b, 0, m, **o)) for t, m, o in ks]; q = []
        for (f0, A), (f1, B) in zip(P, P[1:]):
            for f in range(f0, f1): k = (f - f0) / (f1 - f0); q.append(mistura(A, B, k * k * (3 - 2 * k)))
        grava(nome, b, q + [P[-1][1]], g)
    if os.environ.get('SOPOSE'): continue
    w = E.load_asset(AN + g + '_walk_neutral'); grava('carrega_anda', w, [posar(w, f, CARREGA) for f in range(AL.get_num_frames(w) + 1)], g)
    if os.environ.get('POSES') == 'novas': continue
    grava('algemado_anda', w, [posar(w, f, TRAS, tronco=10) for f in range(AL.get_num_frames(w) + 1)], g)
    s = E.load_asset(AN + g + '_sit_chair_idle_neutral_01')
    if s:
        PERNA = {'Thigh': (.12, 1, .12), 'Calf': (0, .72, -.7), 'Foot': (0, .8, -.3)}
        q = posar(s, 0, dict(PERNA, UpperArm=(.12, .55, -.8), Forearm=(-.12, .95, .28), Hand=(-.2, .9, .2)), tronco=-6); grava('dirigindo', s, [q] * 31, g)
        q = posar(s, 0, dict(PERNA, UpperArm=(.12, .15, -1), Forearm=(-.25, .9, -.25), Hand=(-.2, .9, -.2)), tronco=-8); grava('passageiro', s, [q] * 31, g)
log('acoes ok')
if os.environ.get('MAPA_SAIR') == '1' and not unreal.SystemLibrary.get_command_line().lower().count('run='): unreal.SystemLibrary.quit_editor()
