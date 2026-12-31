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
    for osso, de, ate, ref in ((A, men(b, a), men(joelho, a), frente), (B, men(f, b), men(alvo, joelho), frente)):
        r = leva(de, ate); v, w = un(perp(gv(r, ref), ate)), un(perp(dobra, ate)); e = un(ate); g = math.degrees(math.atan2(pt(cr(v, w), e), pt(v, w))); q = mul(mul(eixo(e, g), r), c[osso][1]); poe(p, corpo(p, pai, ordem), pai, osso, q)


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
        n = 'Bip01-%s-' % l; s = lado[l]; o, e, h = (c[n + k][0] for k in ('UpperArm', 'Forearm', 'Hand')); ref = men(e, vez(som(o, h), .5)); ref = perp(ref, men(h, o)); ref = ref if pt(ref, ref) > 1 else (0, -1, 0)
        alcanca(p, pai, ordem, (n + 'UpperArm', n + 'Forearm', n + 'Hand'), (s * m[0], m[1] + fy, m[2] + base), (s * P['abre'], -.35, -1), ref)
    return p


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
