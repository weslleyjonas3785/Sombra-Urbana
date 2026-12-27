# -*- coding: utf-8 -*-
"""PERSONAGENS 19 (rodar.ps1 personagens/ue_19_escopeta.py -Editor): recarga da escopeta, um cartucho de cada vez.
Faz 3 movimentos em cima da mira da escopeta (A_mira_escopeta): U_escopeta_abre (0,3 s, abaixa a arma), U_escopeta_cartucho (0,6 s: a mao esquerda vai ao cinto, pega e empurra o cartucho por baixo)
e U_escopeta_bomba (0,5 s, puxa e empurra a telha). Grava cartucho.json (lugar do cartucho na mao). Cada duracao tem de dar quadros inteiros a 30 por segundo (0,25 s derruba a Unreal). Os tempos daqui sao os de `Cartuchos` em roubo/jogador.bp. Rode depois de ue_14_maos_arma.py."""
import os, traceback, unreal
_a = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); _t = open(_a + '/ue_14_maos_arma.py', encoding='utf-8').read(); exec(_t[_t.index('import json'):_t.index('def faz(')])
FR = {'bip01-spine': 1 / 6, 'bip01-spine1': 2 / 6, 'bip01-spine2': 3 / 6, 'bip01-neck': 1.0, 'bip01-head': 1.15, 'bip01-l-clavicle': 1.0, 'bip01-r-clavicle': 1.0}; BAIXA = -20.0; FPS = 60
src = E.load_asset(D + 'A_mira_escopeta'); OS = [str(t) for t in AL.get_animation_track_names(src)]; BASE = {o.lower(): T(src, o, 0) for o in OS}; NOME = {o.lower(): o for o in OS}; PA = {o: str(SM.get_bone_parent(corpo, NOME[o])).lower() for o in BASE}
ua, fa, ma, di = (x.lower() for x in (UA, FA, MAO, DIR)); quadril = 'bip01-pelvis'; SO = GUARDA['escopeta']['soma']; so = lambda o: tuple(SO.get(o, (0, 0, 0, 1)))      # o que o ABP soma por cima: a conta e feita na pose do jogo


def corpo_em(graus):
    """lugar e giro de cada osso no corpo (como o jogo mostra) com o tronco inclinado"""
    G0, G1 = {}, {}
    def g0(o):
        if o not in BASE: return (0, 0, 0, 1)
        if o not in G0: G0[o] = qm(g0(PA[o]), BASE[o][1])
        return G0[o]
    jogo = lambda o: qm(so(o), g0(o))
    def g1(o):
        if o not in BASE: return (0, 0, 0), (0, 0, 0, 1)
        if o not in G1:
            pt, pq = g1(PA[o]); G1[o] = (mais(pt, qv(pq, BASE[o][0])), qm(eixo((1, 0, 0), graus * FR[o]), jogo(o)) if o in FR else qm(pq, qm(qi(jogo(PA[o])), jogo(o))))
        return G1[o]
    for o in BASE: g1(o)
    return G1


def slerp(a, b, k):
    if dot(a, b) < 0: b = tuple(-x for x in b)
    q = tuple(x + (y - x) * k for x, y in zip(a, b)); return un(q)
suave = lambda k: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, k)))
G = corpo_em(0); m0, mq = G[di]; h0, hq = G[ma]; prende = lambda v: qv(qi(mq), menos(v, m0)); H = h0; d1 = [G[x[0].lower()][0] for x in DED]; f0 = un(menos(d1[2], H)); n0 = orto(cruz(menos(d1[1], d1[4]), f0), f0); osso = qm(qi(base(f0, n0)), hq)
log('mao direita', [round(x, 1) for x in m0], 'esquerda', [round(x, 1) for x in h0], 'dedos', [round(x, 2) for x in f0], 'palma', [round(x, 2) for x in n0])
TELHA = prende(h0); GT = qm(qi(mq), hq); BOCA = prende(mais(mais(m0, menos(h0, m0), .50), (0, 0, 5.0))); CINTO_F, CINTO_N = un((-.15, .55, -.82)), (-.95, -.2, .1); QC = qm(base(CINTO_F, orto(CINTO_N, CINTO_F)), osso)


def mao(g, onde, k=0.0):
    """pulso (lugar, giro): telha (k = quanto puxou, cm), boca (k = quanto falta empurrar, cm) ou cinto"""
    M, Q = g[di]; tras = qv(qm(Q, qi(mq)), (0, -1, 0))
    if onde == 'telha': return mais(mais(M, qv(Q, TELHA)), tras, k), qm(Q, GT)
    if onde == 'boca': return mais(mais(M, qv(Q, BOCA)), qv(qm(Q, qi(mq)), (0, -.5, -.85)), k), qm(Q, GT)
    return mais(g[quadril][0], (21, 15, 9)), QC
mist = lambda a, b, k, arco=(0, 0, 0): (tuple(x + (y - x) * k + z * 4 * k * (1 - k) for x, y, z in zip(a[0], b[0], arco)), slerp(a[1], b[1], k))


def abre(t):
    k = suave(t / .3); g = corpo_em(BAIXA * k); return g, mist(mao(g, 'telha'), mao(g, 'boca', 4), k)
def cartucho(t):
    g = corpo_em(BAIXA); b, c = mao(g, 'boca', 4), mao(g, 'cinto')
    if t < .25: return g, mist(b, c, suave(t / .25), (5, 0, 0))
    if t < .31: return g, c
    if t < .50: return g, mist(c, b, suave((t - .31) / .19), (5, 3, 0))
    return g, mao(g, 'boca', 4 * (1 - suave((t - .50) / .06)) if t < .56 else 4 * suave((t - .56) / .04))
def bomba(t):
    g = corpo_em(BAIXA * (1 - suave((t - .3) / .2)))
    ab = 1 - suave((t - .3) / .2); alto = lambda m: (mais(m[0], (0, 5 * ab, 4.5 + 8 * ab)), m[1])      # a palma encosta na telha, mesmo com a arma abaixada
    if t < .17: return g, mist(mao(g, 'boca', 4), alto(mao(g, 'telha')), suave(t / .17))
    return g, alto(mao(g, 'telha', 8.5 * (suave((t - .17) / .11) if t < .28 else 1 - suave((t - .30) / .12))))


def braco(g, W, Q):
    """dobra o braco esquerdo ate o pulso W com a mao em Q; devolve os giros novos no corpo"""
    S, la, lb = g[ua][0], tam(BASE[fa][0]), tam(BASE[ma][0]); b = qm(Q, qi(osso)); W2, _, qa, qb, pu, tw = braco_certo(S, W, la, lb, qv(b, (1, 0, 0)), qv(b, (0, 0, 1)), (.45, -.6, -.9)); return {ua: qa, fa: qb, ma: Q}, tam(menos(W, S)) / (la + lb), pu, tw


def clipe(nome, seg, f):
    p = D + 'V6/' + nome
    if E.does_asset_exist(p): E.delete_asset(p)
    a = E.duplicate_asset(D + 'A_mira_escopeta', p); n = round(seg * FPS); K = {o: [] for o in BASE}; alc = pul = 0; tor = []
    for i in range(n + 1):
        g, (W, Q) = f(i / FPS); N, x, pu, tw = braco(g, W, Q); alc = max(alc, x); pul = max(pul, pu); tor.append(tw); an = lambda o: qm(qi(so(o)), N.get(o) or g[o][1]) if o in g else (0, 0, 0, 1)
        for o in BASE:
            q = un(BASE[o][1] if o in DDS else qm(qi(an(PA[o])), an(o)))
            if K[o] and dot(K[o][-1], q) < 0: q = tuple(-y for y in q)
            K[o].append(q)
    c = a.get_editor_property('controller'); c.open_bracket('escopeta', False); c.set_frame_rate(unreal.FrameRate(FPS, 1), False); c.set_number_of_frames(unreal.FrameNumber(n), False); ok = 0
    for o in BASE: t, _, e = BASE[o]; ok += bool(c.set_bone_track_keys(NOME[o], [unreal.Vector(*t)] * (n + 1), [unreal.Quat(*q) for q in K[o]], [e] * (n + 1), False))
    c.close_bracket(False); E.save_loaded_asset(a, False); log(nome, 'segundos', round(a.get_play_length(), 2), 'trilhas', ok, 'de', len(BASE), 'braco usa ate %.0f%%' % (alc * 100), 'pulso dobra ate', round(pul), 'torce de', round(min(tor)), 'a', round(max(tor)))


DDS = {o.lower() for o in sum(DED, [])}
try:
    clipe('U_escopeta_abre', .3, abre); clipe('U_escopeta_cartucho', .6, cartucho); clipe('U_escopeta_bomba', .5, bomba)
    f, nn = qv(qi(hq), f0), qv(qi(hq), n0); pos = mais(mais((0, 0, 0), f, 9.5), nn, 3.4); cano = qv(qi(hq), (0, 1, 0)); r = unreal.Quat(*leva((0, 0, 1), cano)).rotator(); json.dump(dict(pos=pos, giro=[r.roll, r.pitch, r.yaw]), open(_a + '/cartucho.json', 'w'))
    P = '/Game/Modelos/Base/'; ML = unreal.MaterialEditingLibrary; q = P + 'MI_Cartucho'; mi = E.load_asset(q) if E.does_asset_exist(q) else unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_Cartucho', P[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, E.load_asset(P + 'M_Modelo')); ML.set_material_instance_vector_parameter_value(mi, 'Tinta', unreal.LinearColor(.55, .02, .015, 1)); ML.set_material_instance_scalar_parameter_value(mi, 'Aspereza', .45); ML.update_material_instance(mi); E.save_loaded_asset(mi, False); log('escopeta ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()