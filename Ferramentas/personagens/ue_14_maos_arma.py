# -*- coding: utf-8 -*-
"""PERSONAGENS 14 (rodar.ps1 personagens/ue_14_maos_arma.py -Editor): mao esquerda segurando cada arma de verdade.
Copia a pose de mira (MF_*_Idle_ADS_RB) para A_mira_<arma>, dobra o braco esquerdo ate o guarda-mao e fecha os dedos; cada arma longa ganha o seu ABP.
PEGA: ponto da arma que a palma toca (cm, no corpo olhando para +Y, esquerda = +X, no quadro 0), direcao dos dedos, direcao da palma, dobra dos dedos e do polegar.
O ABP soma outra pose por cima: jogar.ps1 mao grava medida_mao.json (onde a mao ficou de verdade) e rodar de novo com MEDIDA=1 compensa (maos_arma.json).
Rode depois de 1_encaixes.py, ue_9_mocap.py parte 2 e ue_12_mira.py."""
import json, math, os, traceback, unreal
E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
D = '/Game/Roubo/Anim/'
PEGA = {'pistola': ('MF_Pistol_Idle_ADS_RB', 'ABP_TP_Pistol_RB', 'ABP_TP_Pistol_RB', (9.3, 40, 145.5), (-.35, .90, -.25), (-1, -.25, .1), (48, 52, 30), (8, 8, 5)),
        'fuzil': ('MF_Rifle_Idle_ADS_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Rifle_RB', (-7.9, 41, 143.5), (-.72, .62, .12), (-.30, 0, .95), (52, 58, 35), (25, 20, 15)),
        'escopeta': ('MF_Rifle_Idle_ADS_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Escopeta_RB', (-5.8, 40, 141.3), (-.72, .62, .12), (-.30, 0, .95), (52, 58, 35), (25, 20, 15)),
        'submetralhadora': ('MF_Rifle_Idle_ADS_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Smg_RB', (-8.8, 39.5, 146.0), (-.72, .62, .12), (-.30, 0, .95), (52, 58, 35), (25, 20, 15))}
A = os.path.dirname(os.path.abspath(__file__)); JS = A + '/maos_arma.json'; GUARDA = json.load(open(JS)) if os.path.exists(JS) else {}; MED = json.load(open(A + '/../testes/medida_mao.json')) if os.environ.get('MEDIDA') else {}
GROSSO = 2.2; MEIO = 6.8      # da linha dos ossos ate a pele da palma; do pulso ate o meio da palma

mais = lambda a, b, k=1.0: tuple(x + y * k for x, y in zip(a, b))
menos = lambda a, b: tuple(x - y for x, y in zip(a, b))
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cruz = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
tam = lambda a: math.sqrt(dot(a, a))
def un(a): t = tam(a); return tuple(x / t for x in a)
def orto(a, b): return un(mais(a, b, -dot(a, b)))      # a sem a parte ao longo de b (unitario)
def qm(a, b): (x, y, z, w), (X, Y, Z, W) = a, b; return (w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z)
qi = lambda q: (-q[0], -q[1], -q[2], q[3])
def qv(q, v): t = cruz(q[:3], v); t = tuple(2 * x for x in t); c = cruz(q[:3], t); return tuple(v[i] + q[3] * t[i] + c[i] for i in range(3))
def eixo(e, g): k = math.radians(g) / 2; e = un(e); return tuple(x * math.sin(k) for x in e) + (math.cos(k),)
def leva(a, b):      # menor giro de a para b
    a, b = un(a), un(b); c = cruz(a, b); w = 1 + dot(a, b)
    if w < 1e-6: return (0, 0, 1, 0)
    n = math.sqrt(dot(c, c) + w * w); return tuple(x / n for x in c) + (w / n,)
def base(f, n):      # giro que leva X para f e Z para n (n ja perpendicular a f)
    q = leva((1, 0, 0), f); z = qv(q, (0, 0, 1)); g = math.degrees(math.atan2(dot(cruz(z, n), f), dot(z, n))); return qm(eixo(f, g), q)


def T(a, o, f): x = AL.get_bone_pose_for_frame(a, o, f, False); r = x.rotation; r = r if isinstance(r, unreal.Quat) else r.quaternion(); return (x.translation.to_tuple(), (r.x, r.y, r.z, r.w), x.scale3d)
SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); corpo = E.load_asset('/Game/Pessoas/Modelos/SKM_Male_Adult_08')
DED = [['Bip01-L-Finger%d%s' % (d, x) for x in ('', '1', '2')] for d in range(5)]; UA, FA, MAO, DIR = 'Bip01-L-UpperArm', 'Bip01-L-Forearm', 'Bip01-L-Hand', 'Bip01-R-Hand'
PAI = {}
def cadeia(o):
    while o and o != 'None' and o not in PAI: PAI[o] = str(SM.get_bone_parent(corpo, o)); o = PAI[o]
for o in [DIR, MAO] + sum(DED, []): cadeia(o)


def quadro(a, f):
    L = {o: T(a, o, f) for o in PAI}; G = {}
    def g(o):
        if o not in G:
            p = PAI[o]; t, q, _ = L[o]
            if p in PAI: pt, pq = g(p); G[o] = (mais(pt, qv(pq, t)), qm(pq, q))
            else: G[o] = (t, q)
        return G[o]
    for o in PAI: g(o)
    return L, G


def compensa(nome, alvo, Fm, Nm, G):
    c = lambda o: G[o][0]; H = c(MAO); f0 = un(menos(c(DED[2][0]), H)); n0 = orto(cruz(menos(c(DED[1][0]), c(DED[4][0])), f0), f0); osso = qm(qi(base(f0, n0)), G[MAO][1])      # da palma para o osso da mao
    q = qm(base(Fm, Nm), osso); g = GUARDA.get(nome); usa = (g['p'], g['q']) if g else (alvo, q)
    if nome in MED:
        pr, qr = MED[nome]; usa = (mais(usa[0], menos(alvo, pr)), qm(qm(q, qi(qr)), usa[1])); log(nome, 'erro no jogo', [round(x, 1) for x in menos(alvo, pr)], 'cm', round(math.degrees(2 * math.acos(min(1, abs(qm(q, qi(qr))[3]))))), 'graus')
    GUARDA[nome] = dict(p=usa[0], q=usa[1]); b = qm(usa[1], qi(osso)); return tuple(usa[0]), qv(b, (1, 0, 0)), qv(b, (0, 0, 1))


def faz(nome):
    orig, abp0, abp1, ponto, F, N, dobra, poleg = PEGA[nome]; a = E.load_asset(D + orig); p = D + 'A_mira_' + nome; F = un(F); N = orto(N, F)
    if E.does_asset_exist(p): s = E.load_asset(p)
    else: s = E.duplicate_asset(D + orig, p)
    n = AL.get_num_frames(a) + 1; trilhas = {str(t) for t in AL.get_animation_track_names(a)}; ossos = [UA, FA, MAO] + sum(DED, []); K = {o: [] for o in ossos}; LT = {}
    for f in range(n):
        L, G = quadro(a, f); m0, mq = G[DIR]
        if f == 0:      # tudo relativo a mao direita, que segura a arma
            prende = lambda v: qv(qi(mq), v); alvo = prende(menos(mais(mais(ponto, N, -GROSSO), F, -MEIO), m0)); Fm, Nm = prende(F), prende(N); alvo, Fm, Nm = compensa(nome, alvo, Fm, Nm, G)
        W = mais(m0, qv(mq, alvo)); Fg, Ng = qv(mq, Fm), qv(mq, Nm); S, H = G[UA][0], G[MAO][0]; el = G[FA][0]; la, lb = tam(menos(el, S)), tam(menos(H, el))
        v = menos(W, S); d = min(tam(v), (la + lb) * .995); u = un(v); W = mais(S, u, d)
        if f == 0: GUARDA[nome]['p'] = prende(menos(W, m0))      # guarda so ate onde o braco alcanca
        polo = orto((.55, -.1, -1), u); ca = (la * la + d * d - lb * lb) / (2 * la * d); e2 = mais(mais(S, u, la * ca), polo, la * math.sqrt(max(0, 1 - ca * ca)))
        N1 = {}; N1[UA] = qm(leva(menos(el, S), menos(e2, S)), G[UA][1]); r1 = qm(qm(N1[UA], qi(G[UA][1])), G[FA][1])      # antebraco leva o giro do braco
        N1[FA] = qm(leva(qv(qm(r1, qi(G[FA][1])), menos(H, el)), menos(W, e2)), r1)
        c = lambda o: G[o][0]; f0 = un(menos(c(DED[2][0]), H)); n0 = orto(cruz(menos(c(DED[1][0]), c(DED[4][0])), f0), f0); N1[MAO] = qm(qm(base(Fg, Ng), qi(base(f0, n0))), G[MAO][1])
        tw = qm(N1[MAO], qi(qm(qm(N1[FA], qi(G[FA][1])), G[MAO][1]))); ax = un(menos(W, e2)); giro = 2 * math.degrees(math.atan2(dot(tw[:3], ax), tw[3])); giro = (giro + 180) % 360 - 180
        N1[FA] = qm(eixo(ax, giro * .5), N1[FA])      # metade da torcao do pulso vai para o antebraco
        dm = qm(N1[MAO], qi(G[MAO][1])); lat = cruz(Fg, Ng)
        for k, fila in enumerate(DED):
            soma = 0
            for j, (o, g) in enumerate(zip(fila, poleg if k == 0 else dobra)):
                x = qv(G[o][1], (1, 0, 0)); x = qv(dm, x); soma += g
                if k == 0: N1[o] = qm(eixo(lat, soma * .6), qm(dm, G[o][1])); continue
                ab = (2.5 - k) * 2.5; fr = un(mais(Fg, lat, -math.tan(math.radians(ab)))); alvo_x = mais(tuple(math.cos(math.radians(soma)) * q for q in fr), Ng, math.sin(math.radians(soma)))
                N1[o] = qm(leva(x, alvo_x), qm(dm, G[o][1]))
        for o in ossos:
            pai = PAI[o]; pq = N1.get(pai) or G[pai][1]; q = qm(qi(pq), N1[o]); K[o].append(q); LT[o] = L[o]
        if f == 0:
            x1 = qv(G[DED[1][0]][1], (1, 0, 0)); log(nome, 'pulso', [round(v, 1) for v in W], 'braco usa %.0f%%' % (100 * d / (la + lb)), 'torcao', round(giro), 'cotovelo', [round(v) for v in e2], 'osso do dedo no eixo X', round(dot(x1, un(menos(c(DED[1][1]), c(DED[1][0])))), 2), 'escala', [round(v, 2) for v in L[MAO][2].to_tuple()])
    c = s.get_editor_property('controller'); c.open_bracket(nome, False); ok = 0
    for o in ossos:
        if o not in trilhas: c.add_bone_curve(o, False)
        t, _, e = LT[o]; ok += c.set_bone_track_keys(o, [unreal.Vector(*t)] * n, [unreal.Quat(*q) for q in K[o]], [e] * n, False)
    c.close_bracket(False); E.save_loaded_asset(s, False); log(nome, 'trilhas', ok, 'de', len(ossos), 'quadros', n)
    if abp1 != abp0:
        if E.does_asset_exist(D + abp1): E.delete_asset(D + abp1)
        E.duplicate_asset(D + abp0, D + abp1)
    bp = E.load_asset(D + abp1)
    for q in unreal.ObjectIterator(unreal.AnimGraphNode_SequencePlayer):
        if not q.get_path_name().startswith(D + abp1 + '.'): continue
        k = q.get_editor_property('node'); v = k.get_editor_property('sequence')
        if v and (v.get_name() == orig or v.get_name().startswith('A_mira_')): k.set_editor_property('sequence', s); q.set_editor_property('node', k); log(abp1, 'mira com', q.get_editor_property('node').get_editor_property('sequence').get_name())
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp, False)


try:
    for nome in ('pistola', 'escopeta', 'submetralhadora', 'fuzil'): faz(nome)      # o fuzil por ultimo: as copias saem do ABP dele
    json.dump(GUARDA, open(JS, 'w'), indent=1); log('maos na arma ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()