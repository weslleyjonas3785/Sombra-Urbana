# -*- coding: utf-8 -*-
"""Pose de agachado feita a mao (o usuario achou estranhas as que vieram prontas): um pe na frente inteiro no chao, o outro atras na ponta, joelhos dobrados,
tronco inclinado, cabeca olhando para a frente e maos juntas na frente do corpo. So conta, sem Unreal: ue_17_monta6.py usa; `python pose_agachada.py saida.png` desenha.
Pose = {osso: ((x, y, z), (qx, qy, qz, qw))} em relacao ao pai; frente do corpo +Y, alto +Z."""
import math
P = dict(quadril=(0, -12, 52), tronco=41, cabeca=-35,      # quadril: alto do chao; graus de inclinacao
         frente=('L', 13, 24, 0), tras=('R', 12, -27, 42),           # pe: lado, afastado do meio, para a frente, graus do calcanhar levantado
         mao_f=(9, 42, 66), mao_t=(8, 34, 60), abre=.55)            # maos: do meio para o lado, frente, altura; cotovelo mais aberto = numero maior


def un(q): n = math.sqrt(sum(x * x for x in q)); return tuple(x / n for x in q)
def mul(a, b): x, y, z, w = a; X, Y, Z, W = b; return (w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z)
def inv(q): return (-q[0], -q[1], -q[2], q[3])
def gv(q, v): return mul(mul(q, (v[0], v[1], v[2], 0)), inv(q))[:3]
def som(a, b): return tuple(x + y for x, y in zip(a, b))
def men(a, b): return tuple(x - y for x, y in zip(a, b))
def vez(a, k): return tuple(x * k for x in a)
def pt(a, b): return sum(x * y for x, y in zip(a, b))
def cr(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def eixo(e, g): a = math.radians(g) / 2; e = un(e); return (e[0] * math.sin(a), e[1] * math.sin(a), e[2] * math.sin(a), math.cos(a))
def leva(a, b): a, b = un(a), un(b); c = cr(a, b); return un((c[0], c[1], c[2], 1 + pt(a, b)))
def perp(v, d): d = un(d); return men(v, vez(d, pt(v, d)))


def corpo(p, pai, ordem):
    c = {}
    for b in ordem: t, q = p[b]; c[b] = (t, q) if pai[b] is None else (som(c[pai[b]][0], gv(c[pai[b]][1], t)), mul(c[pai[b]][1], q))
    return c


def poe(p, c, pai, b, q): p[b] = (p[b][0], un(mul(inv(c[pai[b]][1]), q)))      # giro do osso no espaco do corpo


def vira(p, pai, ordem, b, q): c = corpo(p, pai, ordem); poe(p, c, pai, b, mul(q, c[b][1]))


def alcanca(p, pai, ordem, ossos, alvo, dobra, frente):
    """dois ossos (coxa e canela, ou braco e antebraco) ate o alvo; dobra = para onde o joelho ou cotovelo aponta; frente = esse mesmo lado na pose de agora"""
    A, B, C = ossos; c = corpo(p, pai, ordem); a, b, f = c[A][0], c[B][0], c[C][0]; l1, l2 = math.dist(a, b), math.dist(b, f); d = men(alvo, a); n = min(math.sqrt(pt(d, d)), (l1 + l2) * .995); d = un(d); alvo = som(a, vez(d, n))
    k = (l1 * l1 + n * n - l2 * l2) / (2 * n); h = math.sqrt(max(0, l1 * l1 - k * k)); joelho = som(som(a, vez(d, k)), vez(un(perp(dobra, d)), h))
    # V37: o giro em volta do osso sai do eixo da dobradica (normal do plano do membro). Pela direcao do joelho, a canela na horizontal dava meia volta por um quadro e a mao ou o pe saltava
    N0, N1 = un(cr(frente, men(f, a))), un(cr(dobra, d))
    for osso, de, ate in ((A, men(b, a), men(joelho, a)), (B, men(f, b), men(alvo, joelho))):
        r = leva(de, ate); v, w = un(perp(gv(r, N0), ate)), un(perp(N1, ate)); e = un(ate); g = math.degrees(math.atan2(pt(cr(v, w), e), pt(v, w))); q = mul(mul(eixo(e, g), r), c[osso][1]); poe(p, corpo(p, pai, ordem), pai, osso, q)


def faz(pe, pai, ordem, P=P, pernas=None):
    """pe = pose em pe. pernas: pose (mesmo quadro) de onde vem quadril e pernas; sem isso, a pose parada"""
    p = dict(pe); c0 = corpo(pe, pai, ordem); lado = {l: 1 if c0['Bip01-%s-Thigh' % l][0][0] > 0 else -1 for l in 'LR'}; Z = (0, 0, 1); X = (1, 0, 0); pel = 'Bip01-Pelvis'; ch = {o: min(c0['Bip01-%s-%s' % (l, o)][0][2] for l in 'LR') for o in ('Foot', 'Toe0')}
    if pernas is None:
        b = p['Bip01']; x, y, z = P['quadril']; q = mul(eixo(X, -P['tronco'] * .25), c0[pel][1]); p[pel] = (gv(inv(b[1]), men((x, y, z), b[0])), un(mul(inv(b[1]), q)))
    else:
        for b in ordem:
            if b in ('Bip01', pel, 'Bip01-Spine') or any(k in b for k in ('Thigh', 'Calf', 'Foot', 'Toe')): p[b] = pernas[b]
    # tronco: inclinacao repartida pela coluna. As pernas deste esqueleto saem de Bip01-Spine: por isso o tronco vem antes delas
    for i, b in enumerate(('Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2')):
        if pernas is not None and i == 0: continue
        c = corpo(p, pai, ordem); g = P['tronco'] * (.45, .75, 1.0)[i]; poe(p, c, pai, b, mul(eixo(X, -g), c0[b][1]))
    for b, g in (('Bip01-Neck', P['tronco'] * .55), ('Bip01-Head', P['tronco'] + P['cabeca'])): c = corpo(p, pai, ordem); poe(p, c, pai, b, mul(eixo(X, -g), c0[b][1]))
    if pernas is None:
        for l, ax, ay, g in (P['frente'], P['tras']):
            n = 'Bip01-%s-' % l; s = lado[l]; pe_, dd = c0[n + 'Foot'], c0[n + 'Toe0']; pf = un((dd[0][0] - pe_[0][0], dd[0][1] - pe_[0][1], 0)); endireita = eixo(Z, math.degrees(math.atan2(pf[0], pf[1])) - s * (8 if g else 5) * 1.0); r = mul(eixo(X, -g), endireita)
            v = gv(r, men(dd[0], pe_[0])); ponta = (s * ax, ay + 12, dd[0][2]); alvo = men(ponta, v)
            alcanca(p, pai, ordem, (n + 'Thigh', n + 'Calf', n + 'Foot'), alvo, (s * .28, 1, .15), un((pf[0], pf[1], 0)))
            c = corpo(p, pai, ordem); poe(p, c, pai, n + 'Foot', mul(r, pe_[1])); c = corpo(p, pai, ordem); poe(p, c, pai, n + 'Toe0', mul(endireita, dd[1]))
    c = corpo(p, pai, ordem); base = c[pel][0][2] - P['quadril'][2]; fy = c[pel][0][1] - P['quadril'][1]
    for l, m in ((P['frente'][0], P['mao_f']), (P['tras'][0], P['mao_t'])):
        n = 'Bip01-%s-' % l; s = lado[l]; o, e, h = (c[n + k][0] for k in ('UpperArm', 'Forearm', 'Hand')); ref = men(e, vez(som(o, h), .5)); ref = perp(ref, men(h, o)); ref = ref if pt(ref, ref) > .01 else (0, -1, 0)
        alcanca(p, pai, ordem, (n + 'UpperArm', n + 'Forearm', n + 'Hand'), (s * m[0], m[1] + fy, m[2] + base), (s * P['abre'], -.35, -1), ref)
    return p


# andando agachado (V34): o pe pisa na frente do quadril, fica parado no chao enquanto o corpo passa e empurra atras na ponta. VEL = cm/s em que o pe nao desliza; T = segundos de dois passos
W_ = dict(VEL=165.0, T=25 / 30, apoio=.56, quadril=(0, 0, 60), tronco=34, cabeca=-29, lado=9, meio=14, sobe=8, calcanhar=38, bate=12, maos=(12, 35, 70), balanca=1.5, abre=.30)      # V37: bracos quietos, juntos na frente (balancando 9 cm parecia que ele jogava o braco)


def anda(pe, pai, ordem, fase, W=W_):
    """um quadro do passo; fase de 0 a 1 = ciclo inteiro"""
    p = dict(pe); c0 = corpo(pe, pai, ordem); Z = (0, 0, 1); X = (1, 0, 0); pel = 'Bip01-Pelvis'; tau = 2 * math.pi; s_ = lambda k: k * k * (3 - 2 * k); mist = lambda a, b, k: a + (b - a) * s_(max(0, min(1, k)))
    lado = {l: 1 if c0['Bip01-%s-Thigh' % l][0][0] > 0 else -1 for l in 'LR'}; S = W['VEL'] * W['T'] * W['apoio']; ap = W['apoio']; anda_ = math.cos(tau * (fase - ap / 2))      # 1 = meio do apoio da esquerda
    b = p['Bip01']; x, y, z = W['quadril']; x += lado['L'] * 1.8 * anda_; z += 1.6 * math.cos(2 * tau * (fase - ap / 2)); torce = 5 * math.cos(tau * fase) * lado['L']      # o quadril acompanha a perna que vai na frente
    q = mul(eixo(Z, -torce), mul(eixo(X, -W['tronco'] * .25), c0[pel][1])); p[pel] = (gv(inv(b[1]), men((x, y, z), b[0])), un(mul(inv(b[1]), q)))
    for i, o in enumerate(('Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2')): c = corpo(p, pai, ordem); poe(p, c, pai, o, mul(eixo(Z, torce * (0, .6, 1.2)[i]), mul(eixo(X, -W['tronco'] * (.45, .75, 1.0)[i]), c0[o][1])))
    for o, g in (('Bip01-Neck', W['tronco'] * .55), ('Bip01-Head', W['tronco'] + W['cabeca'])): c = corpo(p, pai, ordem); poe(p, c, pai, o, mul(eixo(X, -g), c0[o][1]))
    chao = min(c0['Bip01-%s-Toe0' % l][0][2] for l in 'LR') + .6
    for l, dq in (('L', 0), ('R', .5)):
        n = 'Bip01-%s-' % l; s = lado[l]; k = (fase + dq) % 1; pe_, dd = c0[n + 'Foot'], c0[n + 'Toe0']; comp = math.dist(pe_[0], dd[0])
        if k < ap: a = k / ap; yy = S * (.5 - a); g = mist(-W['bate'], 0, a / .16) if a < .5 else mist(0, W['calcanhar'], (a - .58) / .42); alto = 0
        else: a = (k - ap) / (1 - ap); yy = S * (s_(a) - .5); g = mist(W['calcanhar'], -W['bate'], (a - .1) / .8); alto = W['sobe'] * math.sin(math.pi * a) ** 1.0
        if g < 0: alto += comp * math.sin(math.radians(-g)) * .8
        dl = W.get('de_lado', 0)      # 1 = passo de lado (pose_mira.py)
        pf = un((dd[0][0] - pe_[0][0], dd[0][1] - pe_[0][1], 0)); endireita = eixo(Z, math.degrees(math.atan2(pf[0], pf[1])) - s * 6); r = mul(eixo(X, -g), endireita); alvo = men((s * W['lado'] + yy * dl, yy * (1 - dl) + W['meio'] + s * 7 * dl, chao + alto), gv(r, men(dd[0], pe_[0])))
        alcanca(p, pai, ordem, (n + 'Thigh', n + 'Calf', n + 'Foot'), alvo, (s * .2, 1, .15), un((pf[0], pf[1], 0)))
        c = corpo(p, pai, ordem); poe(p, c, pai, n + 'Foot', mul(r, pe_[1])); c = corpo(p, pai, ordem); poe(p, c, pai, n + 'Toe0', mul(mul(eixo(X, -max(0, g) * .15), endireita), dd[1]))
    for l, dq in (('L', .5), ('R', 0)):      # o braco vai na frente junto com a perna do outro lado
        n = 'Bip01-%s-' % l; s = lado[l]; c = corpo(p, pai, ordem); v = math.cos(tau * (fase + dq)); o, e, h = (c[n + q][0] for q in ('UpperArm', 'Forearm', 'Hand')); ref = perp(men(e, vez(som(o, h), .5)), men(h, o)); ref = ref if pt(ref, ref) > .01 else (0, -1, 0); mx, my, mz = W['maos']
        alcanca(p, pai, ordem, (n + 'UpperArm', n + 'Forearm', n + 'Hand'), (s * mx, my + W['balanca'] * v, mz + 2 * v), (s * W['abre'], -.5, -1), ref)
    return p


if __name__ == '__main__' and len(__import__('sys').argv) > 2:      # python pose_agachada.py saida.png anda: o passo inteiro de lado e de frente
    import json, os, sys
    from PIL import Image, ImageDraw
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pose_tirada.json'))); pe = {b: (tuple(t), tuple(q)) for b, (t, q) in d['pe'].items()}; pai, ordem = d['pai'], d['ord']; N = 10; I = Image.new('RGB', (N * 190, 760), 'white'); D = ImageDraw.Draw(I); al = []
    for k in range(N):
        c = corpo(anda(pe, pai, ordem, k / N), pai, ordem)
        for j, ex in enumerate((1, 0)):
            x0, y0, e = 80 + k * 190, 360 + j * 380, 2.5; D.line((x0 - 90, y0, x0 + 100, y0), fill='gray')
            for b in ordem:
                if pai[b] and b.startswith('Bip01-') and 'Finger' not in b: a, z = c[b][0], c[pai[b]][0]; D.line((x0 + a[ex] * e, y0 - a[2] * e, x0 + z[ex] * e, y0 - z[2] * e), fill='red' if '-L-' in b else 'blue' if '-R-' in b else 'black', width=5)
            h = c['Bip01-Head'][0]; D.ellipse((x0 + h[ex] * e - 14, y0 - h[2] * e - 34, x0 + h[ex] * e + 18, y0 - h[2] * e + 4), outline='black', width=3)
        al.append([round(c['Bip01-%s-Toe0' % l][0][q], 1) for l in 'LR' for q in (1, 2)])
    print('ponta do pe (y, z) esquerda e direita', al); I.save(sys.argv[1]); sys.exit()

if __name__ == '__main__':
    import json, os, sys
    from PIL import Image, ImageDraw
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pose_tirada.json'))); L = lambda p: {b: (tuple(t), tuple(q)) for b, (t, q) in p.items()}; pe = L(d['pe']); pai, ordem = d['pai'], d['ord']; I = Image.new('RGB', (1500, 620), 'white'); D = ImageDraw.Draw(I)
    for k, q in enumerate((pe, L(d['pose']), faz(pe, pai, ordem))):
        c = corpo(q, pai, ordem)
        for j, ex in enumerate((1, 0)):
            x0, y0, e = 130 + k * 500 + j * 240, 580, 2.9; D.line((x0 - 110, y0, x0 + 110, y0), fill='gray')
            for b in ordem:
                if pai[b] and b.startswith('Bip01-') and 'Finger' not in b: a, z = c[b][0], c[pai[b]][0]; D.line((x0 + a[ex] * e, y0 - a[2] * e, x0 + z[ex] * e, y0 - z[2] * e), fill='red' if '-L-' in b else 'blue' if '-R-' in b else 'black', width=5)
        print(k, {b[6:]: tuple(round(v) for v in c[b][0]) for b in ordem if b[6:] in ('Pelvis', 'Head', 'L-Thigh', 'L-Calf', 'L-Foot', 'L-Toe0', 'R-Calf', 'R-Foot', 'R-Toe0', 'L-UpperArm', 'L-Forearm', 'L-Hand', 'R-Forearm', 'R-Hand')})
    I.save(sys.argv[1])
