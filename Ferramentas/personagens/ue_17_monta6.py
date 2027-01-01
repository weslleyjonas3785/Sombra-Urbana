# -*- coding: utf-8 -*-
"""PERSONAGENS 17 (-Editor, depois do ue_16_mov6.py): monta os movimentos da versao 6 em /Game/Roubo/Anim/V6.
Q_anda/Q_corre: passos do Quantum sincronizados. Q_arma_*: andar com a arma na mao (pose do Quantum), sincronizado com os passos de lado. A6_agacha*: agachado em cima do Quantum.
A6_atropelado: cai, rola duas vezes, fica no chao e levanta; A6_atropelado_morre: fica no chao; A6_morre: queda de tiro.
PARTE=a monta; b liga nas tabelas de passos e nos ABP; c (outra execucao) recalcula as tabelas. Para mudar a queda, mexa em QUEDA."""
import os
_a = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); _t = open(_a + '/ue_15_agachado.py', encoding='utf-8').read(); exec(_t[:_t.index('try: [monta')])
_t = open(_a + '/ue_16_mov6.py', encoding='utf-8').read(); exec(_t[_t.index('_a = '):_t.index('V = {}; MANTEM')])
MCP = '/Game/Roubo/Anim/Mocap/'; PARTE = os.environ.get('PARTE', 'a,b').split(','); P6 = _a + '/mov6.json'; VEL = json.load(open(P6))
BO = E.load_asset(D6 + '/A_MM_Walk_Fwd_RB'); CERTO = {x.lower(): x for x in ['Bip01', 'Bip01-Pelvis', 'Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2', 'Bip01-Neck', 'Bip01-Head'] + ['Bip01-%s-%s' % (l, k) for l in 'LR' for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0')]}; certo = lambda x: CERTO.get(str(x).lower(), str(x))      # nomes sem diferenca de maiuscula
OSSOS = [certo(x) for x in AL.get_animation_track_names(BO)]; PAI = {}; log('ossos', len(OSSOS), 'faltam', [x for x in CERTO.values() if x not in OSSOS], OSSOS[:12])
for _b in OSSOS:
    c = [certo(x) for x in AL.find_bone_path_to_root(BO, _b)]
    for f, q in zip(c, c[1:] + [None]): PAI.setdefault(f, q if q in OSSOS else None)
ORD = sorted(OSSOS, key=lambda b: len(list(iter_pais(PAI, b)))); sub = lambda raiz: {b for b in OSSOS if raiz in list(iter_pais(PAI, b))}
lerp = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b)); suav = lambda k: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, k)))
def nl(a, b, k): return un(lerp(a, b if pt(a, b) >= 0 else vez(b, -1), k))
CACHE = {}


class Fonte:
    def __init__(s, nome):
        s.a = E.load_asset(nome if nome.startswith('/') else D6 + '/' + nome); s.n = AL.get_num_frames(s.a); s.seg = s.a.get_play_length(); s.nome = nome; s.q = {}
    def quadro(s, f):
        if f not in s.q: s.q[f] = {b: ((t.translation.x, t.translation.y, t.translation.z), un((t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w))) for b, t in ((b, AL.get_bone_pose_for_frame(s.a, b, f, False)) for b in OSSOS)}
        return s.q[f]
    def pose(s, t, gira=False):
        x = (t % s.seg if gira else max(0, min(s.seg, t))) / s.seg * s.n; f = min(int(x), s.n - 1); return mistura(s.quadro(f), s.quadro(f + 1), x - f)
    def fase(s):
        v = []
        for f in range(s.n): c = corpo_de(s.quadro(f)); v.append(c['Bip01-L-Foot'][0][1] - c['Bip01-R-Foot'][0][1])
        m = sum(v) / len(v); co = {k: sum((x - m) * complex(math.cos(2 * math.pi * k * i / s.n), -math.sin(2 * math.pi * k * i / s.n)) for i, x in enumerate(v)) for k in range(1, 7)}; N = max(co, key=lambda k: abs(co[k])); return N, math.atan2(co[N].imag, co[N].real)


def fonte(n): CACHE.setdefault(n, None); CACHE[n] = CACHE[n] or Fonte(n); return CACHE[n]
def mistura(a, b, k): return a if k <= 0 else {o: (lerp(a[o][0], b[o][0], k), nl(a[o][1], b[o][1], k)) for o in OSSOS}


def corpo_de(p):
    c = {}
    for b in ORD: t, q = p[b]; c[b] = (t, q) if PAI[b] is None else (som(c[PAI[b]][0], gv(c[PAI[b]][1], t)), mul(c[PAI[b]][1], q))
    return c


def grava(nome, quadros, fps=30, molde=None):      # grava por cima: apagar uma animacao que o jogador usa carrega o jogo inteiro e leva minutos
    p = D6 + '/' + nome
    a = E.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(molde or D6 + '/A_MM_Walk_Fwd_RB', p); a.modify(); c = a.get_editor_property('controller'); c.open_bracket('v6', False); c.set_frame_rate(unreal.FrameRate(fps, 1), False); c.set_number_of_frames(unreal.FrameNumber(len(quadros) - 1), False)
    for b in OSSOS:
        qs = [f[b][1] for f in quadros]
        for k in range(1, len(qs)):
            if pt(qs[k], qs[k - 1]) < 0: qs[k] = vez(qs[k], -1)
        c.set_bone_track_keys(b, [unreal.Vector(*f[b][0]) for f in quadros], [unreal.Quat(*q) for q in qs], [unreal.Vector(1, 1, 1)] * len(qs), False)
    c.close_bracket(False); a.set_editor_property('enable_root_motion', False); E.save_loaded_asset(a, False); log(nome, 'quadros', len(quadros), 'seg', round(a.get_play_length(), 2)); return a


def passo(src, alvo):      # recorta a captura para ter o mesmo numero de passos e comecar no mesmo pe que o alvo (numero, fase)
    F = fonte(src); N, fi = F.fase(); Na, fa = alvo; T_ = F.seg / N * Na; t0 = (fa - fi) / (2 * math.pi * N) * F.seg; n = round(T_ * 30); em = 5; fr = [F.pose(t0 + T_ * i / n, True) for i in range(n + 1)]
    if Na % N:      # emenda a volta
        for i in range(em): fr[n - i] = mistura(fr[n - i], F.pose(t0 - T_ * i / n, True), .5 + .5 * (1 - i / em) if i else 1)
    log(src, 'passos', N, 'fase', round(fi, 2), '->', Na, round(fa, 2)); return fr


def no_chao(nome, fr):      # nada afunda no chao
    falta = []; bip = fr[0]['Bip01']
    for p in fr: c = corpo_de(p); falta.append(max(0, max([3 - c['Bip01-%s-%s' % (l, o)][0][2] for l in 'LR' for o in ('Hand', 'Toe0', 'Foot', 'Calf', 'Forearm')] + [11 - c['Bip01-Pelvis'][0][2], 11 - c['Bip01-Head'][0][2], 11 - c['Bip01-Spine2'][0][2]])))
    larga = [max(falta[max(0, i - 3):i + 4]) for i in range(len(falta))]; liso = [sum(larga[max(0, i - 3):i + 4]) / len(larga[max(0, i - 3):i + 4]) for i in range(len(falta))]; r = []
    for p, s_ in zip(fr, liso): p = dict(p); t, q = p['Bip01-Pelvis']; p['Bip01-Pelvis'] = (som(t, gv(inv(p['Bip01'][1]), (0, 0, s_))), q); r.append(p)
    log(nome, 'subiu ate', round(max(liso), 1)); return r


def feminina(nome):      # mesmas poses no esqueleto das mulheres: giros iguais, ossos do tamanho delas
    global OSSOS
    m = '/Game/Pessoas/Animacoes/A_f_deitar'; W = Fonte(m).quadro(0); M = Fonte(nome); Q0 = M.quadro(0); per = lambda q: sum(tam(q['Bip01-L-' + k][0]) for k in ('Calf', 'Foot')); k = per(W) / per(Q0); fr = []
    for f in range(M.n + 1): q = M.quadro(f); fr.append({b: ((vez(q[b][0], k) if b in ('Bip01', 'Bip01-Pelvis') else W[b][0]), q[b][1]) for b in OSSOS})
    log(nome, 'mulher', round(k, 3)); grava(nome + '_F', no_chao(nome + '_F', fr), molde=m)


# (animacao, do segundo, ate, dura, emenda com a anterior)
QUEDA = [('RM_Roll_front_RB', .08, 1.0, .85, 0), ('RM_Roll_front_RB', .25, .74, .5, .2), ('Levanta_Costas_RB', 1.4, 2.2, .95, .28), ('Levanta_Costas_RB', 2.2, 6.4, 2.35, 0), ('A_MM_Idle_RB', 0, .3, .3, .28)]


def queda(nome, partes, fim=True):
    fr = []; base = corpo_de(fonte('A_MM_Idle_RB').quadro(0)); bip = base['Bip01']; pe0 = base['Bip01-Pelvis'][0]; ant = None
    lev = fonte('Levanta_Costas_RB'); pf = corpo_de(lev.pose(6.4))['Bip01-Pelvis'][0]; deita = corpo_de(lev.pose(1.4))['Bip01-Pelvis'][0]; X0 = (deita[0] - pf[0], deita[1] - pf[1])
    def junta(k, u):      # pose no espaco do corpo, com o quadril no lugar
        n, a, b, d, e = partes[k]; F = fonte(n); p = dict(F.pose(a + (b - a) * u / d)); t, q = corpo_de(p)['Bip01-Pelvis']
        if n == 'U_pula_carro': x = u / d; t = (pe0[0], pe0[1], 82 - 30 * x + 32 * math.sin(math.pi * min(1, x)))      # sai da altura do banco e cai
        elif n.startswith('Levanta'): t = (t[0] - pf[0] + pe0[0], t[1] - pf[1] + pe0[1], t[2])
        else: t = (pe0[0], pe0[1], t[2])
        p['Bip01'] = bip; p['Bip01-Pelvis'] = (gv(inv(bip[1]), men(t, bip[0])), mul(inv(bip[1]), q)); return p
    for k, (n, a, b, d, e) in enumerate(partes):
        m = round(d * 30)
        for i in range(m):
            u = i / 30; p = junta(k, u)
            if e and u < e: p = mistura(junta(k - 1, partes[k - 1][3] + u), p, suav(u / e))
            fr.append(p)
    fr.append(junta(len(partes) - 1, partes[-1][3])); grava(nome, no_chao(nome, fr))


# pular do carro andando: animacoes do usuario (Jumping Out Of A Plane = pula; Soccer Tackle = no chao e levanta) com o rolar no meio. 3,2 s: igual a PulaCarro em roubo/jogador.bp
PULA = [('U_pula_carro', .8, 1.42, .5, 0), ('RM_Roll_front_RB', .12, .95, .62, .16), ('RM_Roll_front_RB', .25, .74, .42, .14), ('U_carrinho_levanta', .92, 2.27, 1.4, .24), ('A_MM_Idle_RB', 0, .3, .3, .28)]


def parte_f():
    """pulo do carro e andar ferido (fab_do_usuario/andar_ferido.fbx, menos de 30% de vida): BS_Ferido_RB e ABP_Ferido_RB sao copias das tabelas de andar sem arma"""
    queda('A6_pula_carro', PULA); queda('A6_pula_carro_morre', PULA[:3] + [('Levanta_Costas_RB', 1.4, 2.0, .8, .28)])
    F = fonte('U_andar_ferido'); alt = lambda f: (lambda c: max(c['Bip01-L-Foot'][0][2], c['Bip01-R-Foot'][0][2]))(corpo_de(F.quadro(f))); grava('A6_ferido_anda', [F.quadro(f) for f in range(F.n + 1)]); p = F.quadro(min(range(F.n), key=alt)); fr = []
    for i in range(76): g = math.radians(2.6 * math.sin(2 * math.pi * i / 75)) / 2; q = dict(p); t, r = q['Bip01-Spine2']; q['Bip01-Spine2'] = (t, mul(r, (0, 0, math.sin(g), math.cos(g)))); fr.append(q)
    grava('A6_ferido', fr); R0 = '/Game/Roubo/Anim/'
    for a, b in (('BS_Idle_Walk_Run_RB', 'BS_Ferido_RB'), ('ABP_Unarmed_RB', 'ABP_Ferido_RB')):
        if E.does_asset_exist(R0 + b): E.delete_asset(R0 + b)
        E.duplicate_asset(R0 + a, R0 + b)
    bs = E.load_asset(R0 + 'BS_Ferido_RB'); L = []; v = VEL['U_andar_ferido'][0]
    for x in (-180, 0, 180):
        for y in (0, 135, 600): q = unreal.BlendSample(); q.set_editor_property('animation', E.load_asset(D6 + ('/A6_ferido_anda' if y else '/A6_ferido'))); q.set_editor_property('sample_value', unreal.Vector(x, y, 0)); q.set_editor_property('rate_scale', round(min(y, 200) / v, 3) if y else 1.0); L.append(q)
    bs.set_editor_property('sample_data', L); E.save_loaded_asset(bs, False); bp = E.load_asset(R0 + 'ABP_Ferido_RB'); tr = []
    for cl, k, de in ((unreal.AnimGraphNode_BlendSpacePlayer, 'blend_space', 'BS_Idle_Walk_Run_RB'), (unreal.AnimGraphNode_SequencePlayer, 'sequence', 'A_MM_Idle_RB')):
        for q in unreal.ObjectIterator(cl):
            if not q.get_path_name().startswith(R0 + 'ABP_Ferido_RB.'): continue
            n = q.get_editor_property('node'); a = n.get_editor_property(k)
            if a and a.get_name() == de: n.set_editor_property(k, bs if k == 'blend_space' else E.load_asset(D6 + '/A6_ferido')); q.set_editor_property('node', n); tr.append(de)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp, False); log('ferido troca', tr); recalcula(('BS_Ferido_RB',))


def recalcula(nomes):      # obriga a Unreal a refazer os triangulos da tabela ao abrir; depois rode com PARTE=c
    import struct; marca = struct.pack('<4I', 0x697DD581, 0xE64F41AB, 0xAA4A51EC, 0xBEB7B628); pasta = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
    for n in nomes: p = pasta + 'Roubo/Anim/' + n + '.uasset'; b = bytearray(open(p, 'rb').read()); i = b.find(marca); assert i > 0; b[i + 16:i + 20] = struct.pack('<i', 47); open(p, 'wb').write(b)


def respira(p, seg=3.2, graus=1.3):      # pose parada (um quadro so): o peito sobe e desce, a cabeca compensa; volta certinho ao comeco
    fr = []; n = round(seg * 30)
    for i in range(n + 1):
        g = graus * math.sin(2 * math.pi * i / n); q = dict(p)
        for b, k in (('Bip01-Spine1', -g), ('Bip01-Neck', g * .8)): c = corpo_de(q); q[b] = (q[b][0], un(mul(inv(c[PAI[b]][1]), mul((-math.sin(math.radians(k) / 2), 0, 0, math.cos(math.radians(k) / 2)), c[b][1]))))
        fr.append(q)
    return fr


def assenta(p):      # a pose do usuario vem do FBX caida para a frente (um pe dentro do chao, o outro no ar): endireita ate as pontas dos dois pes ficarem na mesma altura e poe no chao
    def inclina(g): a = math.radians(g) / 2; q = dict(p); t, r = q['Bip01-Pelvis']; b = q['Bip01'][1]; q['Bip01-Pelvis'] = (t, un(mul(inv(b), mul((math.sin(a), 0, 0, math.cos(a)), mul(b, r))))); return q
    pes = lambda c: [c['Bip01-%s-Toe0' % k][0][2] for k in 'LR']; g = min((k / 2 for k in range(91)), key=lambda k: abs(pes(corpo_de(inclina(k)))[0] - pes(corpo_de(inclina(k)))[1])); q = inclina(g); d = min(pes(corpo_de(q))) - min(pes(corpo_de(fonte('A_MM_Idle_RB').quadro(0))))
    t, r = q['Bip01-Pelvis']; q['Bip01-Pelvis'] = (som(t, gv(inv(q['Bip01'][1]), (0, 0, -d))), r); log('agachado: endireitou', g, 'graus, desceu', round(d, 1), 'pontas dos pes', [round(x, 1) for x in pes(corpo_de(q))]); return q


def pisa(nome, fr):      # agachado: poe os pes na altura de quem esta em pe e, no quadro em que a ponta do pe entraria no chao, dobra o tornozelo so o que falta
    em = corpo_de(fonte('A_MM_Idle_RB').quadro(0)); alt = lambda c, o: min(c['Bip01-%s-%s' % (l, o)][0][2] for l in 'LR'); sobe = alt(em, 'Foot') - min(alt(corpo_de(q), 'Foot') for q in fr); chao = alt(em, 'Toe0'); r, dobra = [], 0
    for p in fr:
        p = dict(p); t, q = p['Bip01-Pelvis']; p['Bip01-Pelvis'] = (som(t, gv(inv(p['Bip01'][1]), (0, 0, sobe))), q); c = corpo_de(p)
        for l in 'LR':
            pe, dd = 'Bip01-%s-Foot' % l, 'Bip01-%s-Toe0' % l; a, b = c[pe][0], c[dd][0]
            if b[2] >= chao: continue
            v = [b[i] - a[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in v)); h = math.hypot(v[0], v[1]); g = math.asin(max(-1, min(1, (chao - a[2]) / n))) - math.asin(max(-1, min(1, v[2] / n))); dobra = max(dobra, math.degrees(g))
            dq = (v[1] / h * math.sin(g / 2), -v[0] / h * math.sin(g / 2), 0, math.cos(g / 2)); p[pe] = (p[pe][0], un(mul(inv(c[PAI[pe]][1]), mul(dq, c[pe][1]))))
        r.append(p)
    d = [alt(corpo_de(q), 'Toe0') for q in r]; log(nome, 'subiu', round(sobe, 1), 'dobrou ate', round(dobra), 'graus; ponta do pe de', round(min(d), 1), 'a', round(max(d), 1)); return r

def muro():      # V36: agarrado no muro, subindo e pousando (pose_muro.py, com as animacoes do usuario tiradas por PARTE=tira36)
    import importlib, sys; sys.path.insert(0, _a); import pose_agachada, pose_muro as M_; importlib.reload(pose_agachada); importlib.reload(M_); m = M_.Muro(); n = round(M_.DUR * 30); k = round(M_.SEG_POUSA * 30)
    grava('A6_pendura', [m.pendura(i / 90) for i in range(91)]); grava('A6_sobe_muro', [m.sobe(i / n) for i in range(n + 1)]); grava('A6_pousa_muro', [m.pousa(i / 30, M_.SEG_POUSA) for i in range(k + 1)])

def mira():      # V37: agachado com arma, as duas maos nela e mirando sem levantar (pose_mira.py)
    import importlib, sys; sys.path.insert(0, _a); import pose_agachada as A_, pose_mira as Q_; importlib.reload(A_); importlib.reload(Q_); em = fonte('A_MM_Idle_RB').quadro(0); N = round(A_.W_['T'] * 30); grava('A6_agacha_anda', [A_.anda(em, PAI, ORD, k / N) for k in range(N + 1)])
    for arma in ('pistola', 'escopeta', 'fuzil'): grava('A6_ag_' + arma, Q_.parado(em, PAI, ORD, arma)); grava('A6_agf_' + arma, Q_.andando(em, PAI, ORD, arma)); grava('A6_agl_' + arma, Q_.andando(em, PAI, ORD, arma, True))


def agachado():      # pose feita a mao em pose_agachada.py (o usuario achou estranhas as prontas); andando: pernas da captura MOB1 e o mesmo tronco, com as maos balancando de leve
    import importlib, sys; sys.path.insert(0, _a); import pose_agachada as A_; importlib.reload(A_); em = fonte('A_MM_Idle_RB').quadro(0); grava('A6_agacha', pisa('A6_agacha', respira(A_.faz(em, PAI, ORD), 3.2, 1.0)))
    # andando: passo feito a mao (pose_agachada.anda); as capturas convertidas deixavam os dois pes atras do quadril, como se ele caisse para a frente. Com arma: os bracos da captura
    N = round(A_.W_['T'] * 30); fr = [A_.anda(em, PAI, ORD, k / N) for k in range(N + 1)]; grava('A6_agacha_anda', fr); bracos = sub('Bip01-L-Clavicle') | sub('Bip01-R-Clavicle')
    for sai, de in (('A6_agacha_anda_p', MCP + 'M_Neutral_Crouch_Loop_F_Pistol_RB'), ('A6_agacha_anda_f', MCP + 'M_Neutral_Crouch_Loop_F_Rifle_RB')): x = fonte(de).quadro(0); grava(sai, [dict(q, **{b: x[b] for b in bracos}) for q in fr])
    for sai in ('A6_agacha_anda', 'A6_agacha_anda_p', 'A6_agacha_anda_f'): X = Fonte(sai); log(sai, 'ponta do pe', [round(min(c['Bip01-%s-Toe0' % l][0][2] for l in 'LR'), 1) for c in (corpo_de(X.quadro(f)) for f in range(0, X.n + 1, 3))])


# faz uma coisa com os bracos e anda com as pernas: (sai, de onde vem o tronco, passos inteiros ou meio, onde comeca o passo)
ANDANDO = [('M_come', '/Game/Pessoas/Animacoes/A_m_comer_mao', None, 0), ('M_bandagem', '/Game/Pessoas/Animacoes/A_m_bandagem_mao', None, 0), ('M_pistola', '/Game/Roubo/Anim/MM_Pistol_Reload_RB', 0, 0), ('M_fuzil', 'U_recarrega', 0, 0), ('M_abre', 'U_escopeta_abre', 0, 0), ('M_cartucho', 'U_escopeta_cartucho', .5, 0), ('M_bomba', 'U_escopeta_bomba', 0, 0), ('M_cartucho2', 'U_escopeta_cartucho', .5, .5), ('M_bolso', '/Game/Pessoas/Animacoes/A_m_coletar_mao', None, 0)]


def andando(vel=130.0):
    W = fonte('U_andar'); N, _ = W.fase(); ciclo = W.seg / N; k = vel / VEL['U_andar'][0]; cima = sub('Bip01-Spine1'); s1 = 'Bip01-Spine1'; R = {}
    for sai, de, voltas, ini in ANDANDO:
        S = fonte(de); v = S.seg * k / ciclo; v = max(1, round(v)) if voltas is None else voltas or v; fr = []
        for f in range(S.n + 1):
            w = W.pose((ini + v * f / S.n) * ciclo, True); x = S.quadro(f); cw, cx = corpo_de(w), corpo_de(x); y = {b: (x[b] if b in cima else w[b]) for b in OSSOS}; y[s1] = (w[s1][0], mul(inv(cw[PAI[s1]][1]), cx[s1][1])); fr.append(y)
        grava(sai, fr, fps=round(S.n / S.seg)); R[sai] = round(S.seg, 3); log(sai, 'dura', R[sai], 'passos', round(v, 2), 'cm/s', round(v * ciclo / S.seg * VEL['U_andar'][0]))
    json.dump(R, open(_a + '/andando.json', 'w'), indent=1)


def pega_chao():      # do usuario: Picking Up Object. Fica so a parte util, de 0.25 s ate se levantar
    F = fonte('U_pegar_objeto'); mao = lambda q: min(corpo_de(F.pose(q))['Bip01-%s-Hand' % l][0][2] for l in 'LR'); t0 = min((k / 30 for k in range(int(F.seg * 30))), key=mao); log('pegar do chao', round(F.seg, 2), 'mao mais baixa em', round(t0, 2), 'altura', round(mao(t0)))
    a, b = max(0, t0 - .95), min(F.seg, t0 + .85); D = 1.35; n = round(D * 30); fr = [F.pose(a + (b - a) * i / n) for i in range(n + 1)]; idle = fonte('A_MM_Idle_RB').quadro(0)
    for i in range(5): fr[i] = mistura(idle, fr[i], suav(i / 5)); fr[n - i] = mistura(idle, fr[n - i], suav(i / 5))
    grava('A6_pega', no_chao('A6_pega', fr)); log('pega em', round((t0 - a) / (b - a) * D, 2))
    F = fonte('U_caido'); fr = [F.quadro(f) for f in range(F.n + 1)]; grava('A6_caido', no_chao('A6_caido', fr), fps=round(F.n / F.seg)); feminina('A6_caido')


def parte_15():
    mede15(); an = fonte('U_andar').fase(); grava('Q_anda', passo('U_andar', an)); grava('Q_corre', passo('U_correr', an)); agachado(); pega_chao(); andando()


def parte_a():
    an = fonte('U_andar').fase(); grava('Q_anda', passo('U_andar', an)); grava('Q_corre', passo('U_correr', an))
    # com arma: braco direito da pose do Quantum
    seg = fonte('A_Preset_Pose_0_RB').quadro(0); bd = sub('Bip01-R-Clavicle'); fz = fonte('U_fuzil_parado'); cima = sub('Bip01-Spine1')
    for k in ('Pistol', 'Rifle'):
        for d in ('F', 'B', 'LL', 'RR', 'FL', 'FR', 'BL', 'BR'):
            g = MCP + 'M_Neutral_Walk_Loop_%s_%s_RB' % (d, k); G = fonte(g); al = G.fase(); q = passo('A_MM_Walk_Fwd_RB', al); fr = []
            for i, w in enumerate(q):
                w = dict(w)
                for b in bd: w[b] = seg[b]
                if d != 'F':
                    x = G.pose(G.seg * i / (len(q) - 1)); cw, cx = corpo_de(w), corpo_de(x); y = {b: (w[b] if b in cima else x[b]) for b in OSSOS}; s1 = 'Bip01-Spine1'; y[s1] = (x[s1][0], mul(inv(cx[PAI[s1]][1]), cw[s1][1])); w = y
                fr.append(w)
            if k == 'Rifle':      # arma longa: tronco e bracos do Rifle Idle, pernas andando
                for i, w in enumerate(fr):
                    x = fz.pose(fz.seg * i / (len(fr) - 1)); cw, cx = corpo_de(w), corpo_de(x); y = {b: (x[b] if b in cima else w[b]) for b in OSSOS}; s1 = 'Bip01-Spine1'; y[s1] = (w[s1][0], mul(inv(cw[PAI[s1]][1]), cx[s1][1])); fr[i] = y
            grava('Q_arma_%s_%s' % (d, k), fr); VEL['Q_arma_%s_%s' % (d, k)] = [round((224.0 if d == 'F' else json.load(open(_a + '/mocap.json'))['M_Neutral_Walk_Loop_%s_%s_RB' % (d, k)][0] * G.seg / ((len(q) - 1) / 30)), 1)]
    for k, n in (('Pistol', 'U_pistola_corre'), ('Rifle', 'U_fuzil_corre')): grava('U_corre_' + k, passo(n, fonte(MCP + 'M_Neutral_Run_Loop_F_%s_RB' % k).fase()))
    json.dump(VEL, open(P6, 'w'), indent=1)
    agachado()
    queda('A6_atropelado', QUEDA); queda('A6_atropelado_morre', QUEDA[:3])
    sk = E.load_asset(MC + '/Character/Mesh/SK_Mannequin'); rt = E.load_asset(J + '/RTG_MCO'); x = adapta(rt, sk, [MC + '/Animation/Mobility_Pro/In_Place/MOB1_Stand_Relaxed_Death_B_IPC'], D6)[0]; E.save_loaded_asset(x, False); parte_m()
    for m in ('SKM_Female_Adult_01', 'SKM_Male_Adult_08', 'SKM_Police_Male_01', 'SKM_Police_Female_01'):
        q = E.load_asset('/Game/Pessoas/Modelos/' + m); log(m, q.skeleton.get_path_name() if q else None)
    log('corpo', corpo.skeleton.get_path_name())


TAB = ('BS_Idle_Walk_Run_RB', 'BS_Pistola_RB', 'BS_Fuzil_RB', 'BS_Ferido_RB')


def parte_m():
    parte_d()
    for n in ('A6_atropelado', 'A6_atropelado_morre'): feminina(n)


def parte_d():      # morte: a animacao que o usuario mandou (fab_do_usuario/morre_costas.fbx)
    F = fonte('U_morre_costas'); log('morte', F.seg, 'quadril', [tuple(round(v) for v in corpo_de(F.pose(F.seg * i / 10))['Bip01-Pelvis'][0]) for i in range(11)])
    grava('A6_morre', no_chao('A6_morre', [F.pose(min(F.seg, i / 30)) for i in range(int(F.seg * 30) + 1)])); feminina('A6_morre')


def parte_b():
    R0 = '/Game/Roubo/Anim/'; M9 = json.load(open(_a + '/mocap.json')); tres = (-180, 0, 180); oito = ((-180, 'B'), (-135, 'BL'), (-90, 'LL'), (-45, 'FL'), (0, 'F'), (45, 'FR'), (90, 'RR'), (135, 'BR'), (180, 'B'))
    def tabela(n, linhas):
        bs = E.load_asset(R0 + n); L = []
        for x, y, an, rate in linhas:
            q = unreal.BlendSample(); a = E.load_asset(an); assert a, an; q.set_editor_property('animation', a); q.set_editor_property('sample_value', unreal.Vector(x, y, 0)); q.set_editor_property('rate_scale', round(rate, 3)); L.append(q)
        bs.set_editor_property('sample_data', L); E.save_loaded_asset(bs, False); log(n, len(L), 'ritmo', sorted({round(l[3], 2) for l in linhas}))
    tabela('BS_Idle_Walk_Run_RB', [(x, 0, D6 + '/A_MM_Idle_RB', 1) for x in tres] + [(x, 200, D6 + '/Q_anda', 200 / VEL['U_andar'][0]) for x in tres] + [(x, 520, D6 + '/Q_corre', 520 / VEL['U_correr'][0]) for x in tres] + [(x, 600, D6 + '/Q_corre', 600 / VEL['U_correr'][0]) for x in tres])
    for n, k in (('BS_Pistola_RB', 'Pistol'), ('BS_Fuzil_RB', 'Rifle')):
        ve = lambda m: M9[m + '_RB'][0]; vu = lambda k: VEL['U_pistola_corre' if k == 'Pistol' else 'U_fuzil_corre'][0]
        tabela(n, [(x, 0, D6 + ('/U_fuzil_parado' if k == 'Rifle' else '/A_Preset_Pose_0_RB'), 1) for x in tres] + [(x, 210, D6 + '/Q_arma_%s_%s' % (d, k), 210 / VEL['Q_arma_%s_%s' % (d, k)][0]) for x, d in oito] + [(x, 440, D6 + '/U_corre_' + k, 440 / vu(k)) if d == 'F' else (x, 440, MCP + 'M_Neutral_Run_Loop_%s_%s_RB' % (d, k), 440 / ve('M_Neutral_Run_Loop_%s_%s' % (d, k))) for x, d in oito] + [(x, 600, D6 + '/U_corre_' + k, 600 / vu(k)) for x in tres])
    TROCA = {'MOB1_Stand_Relaxed_Idle_v2_RB': 'A_MM_Idle_RB', 'MM_Jump_RB': 'A_MM_Jump_RB', 'MM_Fall_Loop_RB': 'A_MM_Fall_Loop_RB', 'MM_Land_RB': 'A_MM_Land_RB'}
    for abp in ('ABP_Unarmed_RB', 'ABP_TP_Pistol_RB', 'ABP_TP_Rifle_RB', 'ABP_TP_Escopeta_RB', 'ABP_TP_Smg_RB'):
        bp = E.load_asset(R0 + abp); tr = []
        for q in unreal.ObjectIterator(unreal.AnimGraphNode_SequencePlayer):
            if not q.get_path_name().startswith(R0 + abp + '.'): continue
            k = q.get_editor_property('node'); v = k.get_editor_property('sequence'); nome = v.get_name() if v else ''; novo = TROCA.get(nome) or (('A_Preset_Pose_0_RB' if 'Pistol' in abp else 'U_fuzil_parado') if nome.startswith(('M_Neutral_Stand_Idle', 'A_Preset_Pose')) else None)
            tr.append(nome + ('->' + novo if novo else ''))
            if novo: k.set_editor_property('sequence', E.load_asset(D6 + '/' + novo)); q.set_editor_property('node', k)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp, False); log(abp, tr)
    recalcula(TAB[:3])


def desenha():
    B = ['Bip01-Pelvis', 'Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2', 'Bip01-Neck', 'Bip01-Head'] + ['Bip01-%s-%s' % (l, k) for l in 'LR' for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0')]; R = {}
    for n in os.environ['VER'].split(',') if os.environ.get('VER') else ('Q_anda', 'Q_corre', 'U_fuzil_parado', 'U_corre_Rifle', 'U_corre_Pistol', 'U_pistola_agachado', 'U_recarrega', 'Q_arma_F_Rifle', 'Q_arma_LL_Rifle', 'Q_arma_B_Pistol', 'A6_agacha', 'A6_agacha_anda', 'A6_atropelado', 'A6_atropelado_morre', 'MOB1_Stand_Relaxed_Death_B_IPC_RB'):
        F = Fonte(n); R[n] = {'seg': round(F.seg, 2), 'q': [{b: [round(v, 1) for v in c[b][0]] for b in B} for c in (corpo_de(F.quadro(round(F.n * k / 15))) for k in range(16))]}
    json.dump(R, open(_a + '/poses6.json', 'w'))


def pulo():
    """Jumping Up so tem a subida: a descida e o pouso sao ela de tras para a frente. No ar o corpo desce no modelo o que a capsula sobe (400 cm/s, 980 de gravidade)"""
    F = fonte('U_pular'); ag = fonte('A6_agacha').quadro(0); SAI, FIM, V0, G0 = .53, .82, 400.0, 980.0; T = V0 / G0; pe = lambda p: (lambda c: min(c['Bip01-%s-Toe0' % l][0][2] for l in 'LR'))(corpo_de(p)); base = pe(F.pose(.3))
    def desce(p, h): p = dict(p); t, q = p['Bip01-Pelvis']; p['Bip01-Pelvis'] = (som(t, gv(inv(p['Bip01'][1]), (0, 0, -h))), q); return p
    def ar(k): p = F.pose(SAI + (FIM - SAI) * k); return desce(p, (pe(p) - base) * (1 - .3 * k))      # k 0 saindo do chao, 1 no alto; pernas encolhidas ficam 30% encolhidas
    n1 = 9; fr = [mistura(ag, F.pose(.25 + (SAI - .25) * i / n1), suav((i + 1) / 4)) for i in range(n1)]
    n2 = round(2 * T * 30); fr += [ar(math.sin(math.pi * i / n2)) for i in range(n2 + 1)]; grava('A6_pula', no_chao('A6_pula', fr))
    n3 = 11; fr = [F.pose(SAI - (SAI - .3) * suav(i / 6)) if i <= 6 else mistura(F.pose(.3), ag, suav((i - 6) / (n3 - 6))) for i in range(n3 + 1)]; grava('A6_pousa', no_chao('A6_pousa', fr))
    for n in ('A6_pula', 'A6_pousa'): X = Fonte(n); log(n, round(X.seg, 2), [(round(c['Bip01-Pelvis'][0][2]), round(min(c['Bip01-%s-Toe0' % l][0][2] for l in 'LR')), round(c['Bip01-Head'][0][2])) for c in (corpo_de(X.quadro(f)) for f in range(0, X.n + 1, 2))])


def mede_carro():      # entrar e sair do carro (fab_do_usuario/entrar_carro.fbx e sair_carro.fbx): onde estao quadril, cabeca, pes e maos; pose para ver_poses.py
    B = ['Bip01-Pelvis', 'Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2', 'Bip01-Neck', 'Bip01-Head'] + ['Bip01-%s-%s' % (l, k) for l in 'LR' for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0')]; R = {}
    for n in ('U_entrar_carro', 'U_sair_carro'):
        F = fonte(n); log(n, round(F.seg, 2), F.n); R[n] = {'seg': round(F.seg, 2), 'q': [{b: [round(v, 1) for v in c[b][0]] for b in B} for c in (corpo_de(F.quadro(round(F.n * k / 15))) for k in range(16))]}
        for k in range(0, int(F.seg * 4) + 1): c = corpo_de(F.pose(k / 4)); log('  %.2f' % (k / 4), 'quadril', [round(v) for v in c['Bip01-Pelvis'][0]], 'cabeca', [round(v) for v in c['Bip01-Head'][0]], 'pes', [[round(v) for v in c['Bip01-%s-Foot' % l][0]] for l in 'LR'], 'maos', [[round(v) for v in c['Bip01-%s-Hand' % l][0]] for l in 'LR'])
    json.dump(R, open(_a + '/poses6.json', 'w'))

def mede_pulo():      # pulo que o usuario mandou (fab_do_usuario/pular.fbx): altura do quadril, do pe mais baixo e da cabeca
    F = fonte('U_pular'); log('pulo', round(F.seg, 2), F.n)
    for f in range(0, F.n + 1, 2): c = corpo_de(F.quadro(f)); log('  %.2f' % (f * F.seg / F.n), 'quadril', [round(v) for v in c['Bip01-Pelvis'][0]], 'pes', [round(c['Bip01-%s-%s' % (l, o)][0][2]) for l in 'LR' for o in ('Foot', 'Toe0')], 'cabeca', round(c['Bip01-Head'][0][2]))


def mede15():      # animacoes de 29/12: andar, correr, agachado parado e andando, pegar do chao, caido
    for n in ('U_andar', 'U_correr', 'U_andar_baixo', 'U_parado_baixo', 'U_pegar_objeto', 'U_caido'):
        F = fonte(n); log(n, round(F.seg, 2), F.n, VEL.get(n)); passo_ = max(.1, F.seg / 14)
        for k in range(15): c = corpo_de(F.pose(k * passo_)); log('  %.2f' % (k * passo_), 'quadril', [round(v) for v in c['Bip01-Pelvis'][0]], 'cabeca', [round(v) for v in c['Bip01-Head'][0]], 'pes', [[round(v) for v in c['Bip01-%s-Foot' % l][0]] for l in 'LR'], 'maos', [[round(v) for v in c['Bip01-%s-Hand' % l][0]] for l in 'LR'])


def mede_nova():      # animacoes novas do usuario: lugar do quadril, da cabeca, das maos e dos pes a cada 0,1 s
    for n in os.environ['MEDE'].split(',') if os.environ.get('MEDE') else ('U_pula_carro', 'U_carrinho_levanta', 'U_andar_ferido'):
        F = fonte(n); log(n, round(F.seg, 2), F.n, VEL.get(n))
        for k in range(0, int(F.seg * 10) + 1, 1 if F.seg < 3 else 2): c = corpo_de(F.pose(k / 10)); log('  %.1f' % (k / 10), 'quadril', [round(v) for v in c['Bip01-Pelvis'][0]], 'cabeca', [round(v) for v in c['Bip01-Head'][0]], 'pes', [[round(v) for v in c['Bip01-%s-Foot' % l][0]] for l in 'LR'], 'maos', [round(c['Bip01-%s-Hand' % l][0][2]) for l in 'LR'])


try:
    if '15' in PARTE: parte_15()
    if 'anda' in PARTE: andando()
    if '15p' in PARTE: pulo()
    if 'tira' in PARTE: json.dump(dict(pose=fonte('U_agachado_pose_fem').quadro(0), pe=fonte('A_MM_Idle_RB').quadro(0), pai=PAI, ord=ORD), open(_a + '/pose_tirada.json', 'w'))      # para acertar a pose fora da Unreal
    if 'tira36' in PARTE: json.dump(dict(pe=fonte('A_MM_Idle_RB').quadro(0), pai=PAI, ord=ORD, seg={n: fonte(n).seg for n in ('U_muro_sobe', 'U_muro_pousa', 'A_MM_Fall_Loop_RB')}, **{n: [fonte(n).pose(k / 30) for k in range(int(fonte(n).seg * 30) + 1)] for n in ('U_muro_sobe', 'U_muro_pousa', 'A_MM_Fall_Loop_RB')}), open(_a + '/pose_tirada36.json', 'w'))
    if 'ag' in PARTE: agachado()
    if 'mira' in PARTE: mira()
    if 'muro' in PARTE: muro()
    if 'ver' in PARTE: desenha()      # VER=nomes: esqueletos em poses6.json para ver_poses.py
    if 'corre' in PARTE: grava('Q_corre', passo('U_correr', fonte('U_andar').fase())); log('correr', VEL.get('U_correr'))      # depois PARTE=b e, noutra rodada, PARTE=c
    if 'n' in PARTE: mede_nova()
    if 'f' in PARTE: parte_f()
    if 'j' in PARTE: mede_pulo()
    if 'p' in PARTE: pulo()
    if 'k' in PARTE: mede_carro()
    if 'a' in PARTE: parte_a(); desenha()
    if 'm' in PARTE: queda('A6_atropelado', QUEDA); queda('A6_atropelado_morre', QUEDA[:3]); parte_m()
    if 'd' in PARTE: parte_d()
    if 'b' in PARTE: parte_b()
    if 'c' in PARTE:
        for n in TAB: b = E.load_asset('/Game/Roubo/Anim/' + n); b.modify(); E.save_loaded_asset(b, False); log('tabela', n, len(b.get_editor_property('sample_data')))
    log('monta6 ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()