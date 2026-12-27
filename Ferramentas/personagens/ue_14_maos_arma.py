# -*- coding: utf-8 -*-
"""PERSONAGENS 14 (rodar.ps1 personagens/ue_14_maos_arma.py -Editor): mao esquerda segurando cada arma de verdade.
Copia a pose de mira (MF_*_Idle_ADS_RB) para A_mira_<arma>, dobra o braco esquerdo ate o guarda-mao e fecha os dedos; cada arma longa ganha o seu ABP.
PEGA: ponto da arma que a palma toca (cm, no corpo olhando para +Y, esquerda = +X, no quadro 0), direcao dos dedos e da palma NO JOGO, dobra dos dedos e do polegar, para onde aponta o cotovelo.
O ABP soma outra pose por cima. Por isso a conta e feita na pose do jogo: `soma` (maos_arma.json) guarda, por osso, o giro que o jogo acrescenta.
Mudou a pega: rode; depois jogar.ps1 braco_mede e rode de novo com MEDIDA=1 (mede a soma de novo), ate `sobra` ficar perto de 0.
Braco: o eixo Z do braco e do antebraco e a dobradica do cotovelo; tem de ser perpendicular aos dois, senao o cotovelo dobra ao contrario.
Rode depois de 1_encaixes.py, ue_9_mocap.py parte 2 e ue_12_mira.py; depois rode ue_19_escopeta.py."""
import json, math, os, traceback, unreal
E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
D = '/Game/Roubo/Anim/'
PEGA = {'pistola': ('MF_Pistol_Idle_ADS_RB', 'ABP_TP_Pistol_RB', 'ABP_TP_Pistol_RB', (9.3, 40, 145.5), (-.45, .80, .32), (-1, -.40, -.1), (48, 52, 30), (8, 8, 5), (.45, -.15, -1)),
        'fuzil': ('MF_Rifle_Idle_ADS_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Rifle_RB', (-7.9, 34, 143.5), (-.40, .90, .12), (-.25, 0, .95), (52, 58, 35), (25, 20, 15), (.25, -.1, -1)),
        'escopeta': ('MF_Rifle_Idle_ADS_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Escopeta_RB', (-5.8, 35, 141.3), (-.40, .90, .12), (-.25, 0, .95), (52, 58, 35), (25, 20, 15), (.25, -.1, -1))}
A = os.path.dirname(os.path.abspath(__file__)); JS = A + '/maos_arma.json'; GUARDA = json.load(open(JS)) if os.path.exists(JS) else {}; MED = json.load(open(A + '/../testes/braco_jogo.json')) if os.environ.get('MEDIDA') else {}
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


NEUTRO = -150.0      # angulo da dobradica do cotovelo ate a palma, em volta do antebraco, com o braco solto
def fk(L, giro):
    """lugares a partir dos giros no corpo"""
    P = {}
    def g(o):
        if o not in P: p = PAI[o]; P[o] = mais(g(p), qv(giro[p], L[o][0])) if p in PAI else L[o][0]
        return P[o]
    for o in PAI: g(o)
    return P


def braco_certo(S, W, la, lb, F, N, polo):
    """cotovelo e giros do braco e do antebraco (X = osso, Z = dobradica). Devolve tambem dobra do pulso e torcao, em graus"""
    v = menos(W, S); d = max(abs(la - lb) + 1, min(tam(v), (la + lb) * .995)); u = un(v); W = mais(S, u, d); q = orto(polo, u); ca = (la * la + d * d - lb * lb) / (2 * la * d); E2 = mais(mais(S, u, la * ca), q, la * math.sqrt(max(0, 1 - ca * ca)))
    a, b = un(menos(E2, S)), un(menos(W, E2)); h = un(cruz(a, b)); n = orto(N, b); s = math.degrees(math.atan2(dot(cruz(h, n), b), dot(h, n))); tw = (s - NEUTRO + 180) % 360 - 180
    return W, E2, base(a, h), qm(eixo(b, tw * .55), base(b, h)), math.degrees(math.acos(max(-1, min(1, dot(b, F))))), tw


def faz(nome):
    orig, abp0, abp1, ponto, F, N, dobra, poleg, polo = PEGA[nome]; a = E.load_asset(D + orig); p = D + 'A_mira_' + nome; F = un(F); N = orto(N, F)
    if E.does_asset_exist(p): s = E.load_asset(p)
    else: s = E.duplicate_asset(D + orig, p)
    n = AL.get_num_frames(a) + 1; trilhas = {str(t) for t in AL.get_animation_track_names(a)}; ossos = [UA, FA, MAO] + sum(DED, []); K = {o: [] for o in ossos}; LT = {}; med = MED.get(nome)
    if med:
        med = {k.lower(): v for k, v in med.items()}; L, G = quadro(s, 0); nova = {o.lower(): qm(tuple(med[o.lower()][1]), qi(G[o][1])) for o in PAI if o.lower() in med}; vel = GUARDA.get(nome, {}).get('soma')
        if vel: log(nome, 'sobra (graus)', {o[-10:]: round(2 * math.degrees(math.acos(min(1, abs(qm(nova[o], qi(tuple(vel[o])))[3]))))) for o in (UA.lower(), FA.lower(), MAO.lower(), DIR.lower(), DED[2][0].lower())})
        GUARDA[nome] = dict(soma=nova)
    SO = (GUARDA.get(nome) or GUARDA['fuzil'])['soma']; so = lambda o: tuple(SO.get(o.lower(), (0, 0, 0, 1)))
    for f in range(n):
        L, G = quadro(a, f); giro = {o: qm(so(o), G[o][1]) for o in PAI}; P = fk(L, giro); m0, mq = P[DIR], giro[DIR]      # a pose como o jogo mostra
        if f == 0: toque = qv(qi(G[DIR][1]), menos(ponto, G[DIR][0])); Fm, Nm = qv(qi(mq), F), qv(qi(mq), N)      # tudo relativo a mao direita, que segura a arma
        Fg, Ng = qv(mq, Fm), qv(mq, Nm); W = mais(mais(mais(m0, qv(mq, toque)), Ng, -GROSSO), Fg, -MEIO); S = P[UA]; la, lb = tam(L[FA][0]), tam(L[MAO][0]); W, e2, qa, qb, pulso, tw = braco_certo(S, W, la, lb, Fg, Ng, polo); N1 = {UA: qa, FA: qb}; d = tam(menos(W, S))
        c = lambda o: G[o][0]; f0 = un(menos(c(DED[2][0]), c(MAO))); n0 = orto(cruz(menos(c(DED[1][0]), c(DED[4][0])), f0), f0); N1[MAO] = qm(qm(base(Fg, Ng), qi(base(f0, n0))), G[MAO][1])
        dm = qm(N1[MAO], qi(G[MAO][1])); lat = cruz(Fg, Ng)
        for k, fila in enumerate(DED):
            soma = 0
            for j, (o, g) in enumerate(zip(fila, poleg if k == 0 else dobra)):
                x = qv(G[o][1], (1, 0, 0)); x = qv(dm, x); soma += g
                if k == 0: N1[o] = qm(eixo(lat, soma * .6), qm(dm, G[o][1])); continue
                ab = (2.5 - k) * 2.5; fr = un(mais(Fg, lat, -math.tan(math.radians(ab)))); alvo_x = mais(tuple(math.cos(math.radians(soma)) * q for q in fr), Ng, math.sin(math.radians(soma)))
                N1[o] = qm(leva(x, alvo_x), qm(dm, G[o][1]))
        for o in ossos:
            an = lambda x: qm(qi(so(x)), N1[x]) if x in N1 else G[x][1]; q = un(qm(qi(an(PAI[o])), an(o)))      # tira o que o jogo soma
            if K[o] and dot(K[o][-1], q) < 0: q = tuple(-x for x in q)
            K[o].append(q); LT[o] = L[o]
        if f == 0:
            log(nome, 'ombro', [round(v) for v in S], 'cotovelo', [round(v) for v in e2], 'pulso', [round(v, 1) for v in W], 'mao direita', [round(v) for v in m0], 'braco usa %.0f%%' % (100 * d / (la + lb)), 'pulso dobra', round(pulso), 'torce', round(tw))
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
    for nome in ('pistola', 'escopeta', 'fuzil'): faz(nome)      # o fuzil por ultimo: as copias saem do ABP dele
    json.dump(GUARDA, open(JS, 'w'), indent=1); log('maos na arma ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()