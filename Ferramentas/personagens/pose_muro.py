# -*- coding: utf-8 -*-
"""Agarrado no muro e subindo (V35), feito a mao com as contas de pose_agachada.py. O corpo de colisao sobe R cm e vai F cm para a frente; as maos ficam paradas no alto do muro.
R(t) e F(t) sao as mesmas contas de jogador.bp (Muro): mudou aqui, mude la. `python pose_muro.py saida.png` desenha de lado, com o muro."""
import math
from pose_agachada import *
ALT, FACE, AV, TS = 205.0, 42.0, 120.0, 1.0      # alto do muro acima dos pes quando pendurado; face do muro a frente do corpo; quanto anda para a frente; segundos da subida
s_ = lambda k: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, k)))
R = lambda t: ALT * s_(t / .8)
F = lambda t: AV * s_((t - .45) / .55)
mx = lambda a, b, k: tuple(x + (y - x) * s_(k) for x, y in zip(a, b))


def livre(pe, pai, ordem, quadril, tronco, cabeca, pes, maos, abre=.6):
    """quadril (x, y, z); pes e maos: {lado: (x, y, z, graus)} do tornozelo e do pulso"""
    p = dict(pe); c0 = corpo(pe, pai, ordem); X, Z = (1, 0, 0), (0, 0, 1); pel = 'Bip01-Pelvis'; lado = {l: 1 if c0['Bip01-%s-Thigh' % l][0][0] > 0 else -1 for l in 'LR'}
    b = p['Bip01']; q = mul(eixo(X, -tronco * .25), c0[pel][1]); p[pel] = (gv(inv(b[1]), men(quadril, b[0])), un(mul(inv(b[1]), q)))
    for i, o in enumerate(('Bip01-Spine', 'Bip01-Spine1', 'Bip01-Spine2')): c = corpo(p, pai, ordem); poe(p, c, pai, o, mul(eixo(X, -tronco * (.45, .75, 1.0)[i]), c0[o][1]))
    for o, g in (('Bip01-Neck', tronco * .55 + cabeca * .5), ('Bip01-Head', cabeca)): c = corpo(p, pai, ordem); poe(p, c, pai, o, mul(eixo(X, -g), c0[o][1]))
    for l in 'LR':
        n = 'Bip01-%s-' % l; s = lado[l]; x, y, z, g = pes[l]; pe_, dd = c0[n + 'Foot'], c0[n + 'Toe0']; pf = un((dd[0][0] - pe_[0][0], dd[0][1] - pe_[0][1], 0)); r = mul(eixo(X, -g), eixo(Z, math.degrees(math.atan2(pf[0], pf[1])) - s * 6))
        alcanca(p, pai, ordem, (n + 'Thigh', n + 'Calf', n + 'Foot'), (s * x, y, z), (s * .35, 1, .1), un((pf[0], pf[1], 0))); c = corpo(p, pai, ordem); poe(p, c, pai, n + 'Foot', mul(r, pe_[1]))
        o, e, h = (corpo(p, pai, ordem)[n + k][0] for k in ('UpperArm', 'Forearm', 'Hand')); ref = perp(men(e, vez(som(o, h), .5)), men(h, o)); ref = ref if pt(ref, ref) > 1 else (0, -1, 0); x, y, z, g = maos[l]
        alcanca(p, pai, ordem, (n + 'UpperArm', n + 'Forearm', n + 'Hand'), (s * x, y, z), (s * abre, -.5, -1 if z > 110 else -.2), ref)
        if g is not None:      # palma apoiada: dedos para a frente e para baixo, por cima do muro
            c = corpo(p, pai, ordem); d = men(c[n + 'Finger2'][0], c[n + 'Hand'][0]) if n + 'Finger2' in c else men(c[n + 'Hand'][0], c[n + 'Forearm'][0]); a = math.radians(g); poe(p, c, pai, n + 'Hand', mul(leva(d, (0, math.cos(a), math.sin(a))), c[n + 'Hand'][1]))
    return p


def pendura(pe, pai, ordem, u=0.0):
    """u 0 a 1: balanco leve de quem esta pendurado"""
    b = math.sin(2 * math.pi * u); return livre(pe, pai, ordem, (0, 4 + 1.5 * b, 90 + b), 4, -18, dict(L=(12, 24, 22, 38), R=(14, 27, 34, 30)), dict(L=(21, FACE - 2, ALT - 3, -8), R=(21, FACE - 2, ALT - 3, -8)), .5)


def sobe(pe, pai, ordem, t):
    """t 0 a 1. Ate .5 puxa o corpo para cima; de .5 a .8 joga o joelho direito em cima do muro; no fim os dois pes passam e ele sai agachado do outro lado"""
    r, f = R(t), F(t); alto = ALT - r; k1, k2 = t / .5, (t - .45) / .3; k3 = (t - .72) / .28
    q = mx(mx((0, 4, 90), (0, 0, 92), k1), (0, -4, 74), k2 if k3 < 0 else 1); tr = mx(mx((4,), (34,), k1), (38,), k2)[0]; tr = mx((tr,), (22,), k3)[0]
    m = (21, FACE - 2 - f, alto - 3); solto = (20, 30, 92); mao = mx(m, solto, k3)
    pr = mx(mx((14, 27, 34), (14, 26, 52), k1), (13, FACE + 6 - f, alto + 9), k2); pr = mx(pr, (13, 16, 12), k3); pl = mx(mx((12, 24, 22), (12, 14, 20), k1), (12, -16, 34), k2); pl = mx(pl, (12, -14, 20), k3)
    return livre(pe, pai, ordem, q, tr, -18 * (1 - s_(t)), dict(L=(*pl, mx((38,), (30,), t)[0]), R=(*pr, mx((30,), (0,), k2)[0])), dict(L=(*mao, -8 if k3 < .3 else None), R=(*mao, -8 if k3 < .3 else None)), .6)


if __name__ == '__main__':
    import json, os, sys
    from PIL import Image, ImageDraw
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pose_tirada.json'))); pe = {b: (tuple(t), tuple(q)) for b, (t, q) in d['pe'].items()}; pai, ordem = d['pai'], d['ord']
    ps = [('pendurado', pendura(pe, pai, ordem), 0, 0)] + [('%.1f' % (k / 8), sobe(pe, pai, ordem, k / 8), R(k / 8), F(k / 8)) for k in range(9)]; I = Image.new('RGB', (len(ps) * 200, 950), 'white'); D = ImageDraw.Draw(I); e = 1.5
    for i, (n, p, r, f) in enumerate(ps):
        c = corpo(p, pai, ordem); x0, y0 = 60 + i * 200, 620; D.rectangle((x0 + FACE * e, y0 - ALT * e, x0 + (FACE + 25) * e, y0), fill='#d8c8a8'); D.text((x0 - 40, 10), n, fill='black')
        for b in ordem:
            if pai[b] and b.startswith('Bip01-'):
                a, z = c[b][0], c[pai[b]][0]; co = 'red' if '-L-' in b else 'blue' if '-R-' in b else 'black'; w = 1 if 'Finger' in b else 4; D.line((x0 + (a[1] + f) * e, y0 - (a[2] + r) * e, x0 + (z[1] + f) * e, y0 - (z[2] + r) * e), fill=co, width=w); D.line((x0 + a[0] * e, 930 - a[2] * e, x0 + z[0] * e, 930 - z[2] * e), fill=co, width=w)
        h = c['Bip01-Head'][0]; D.ellipse((x0 + (h[1] + f) * e - 8, y0 - (h[2] + r) * e - 20, x0 + (h[1] + f) * e + 12, y0 - (h[2] + r) * e + 3), outline='black', width=2)
        print(n, {q: tuple(round(v) for v in c['Bip01-' + q][0]) for q in ('L-Hand', 'R-Hand', 'R-Foot', 'L-Foot', 'Pelvis', 'Head')})
    I.save(sys.argv[1])