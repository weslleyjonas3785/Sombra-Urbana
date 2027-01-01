# -*- coding: utf-8 -*-
"""Muro (V36): agarrado, subindo e caindo do outro lado, com as animacoes que o usuario mandou (Mixamo: Climbing = U_muro_sobe, Hard Landing = U_muro_pousa), tiradas em pose_tirada36.json (ue_17_monta6.py PARTE=tira36).
As maos sao presas no canto de cima do muro; o corpo de colisao sobe R cm e vai F cm para a frente e a animacao desconta isso. R, F e DUR sao as mesmas contas de jogador.bp (Muro, Agarra): mudou aqui, mude la.
Coordenadas: pes do corpo pendurado = 0; frente +Y; alto do muro em ALT; face do muro em FACE. `python pose_muro.py saida.png` desenha de lado, com o muro."""
import json, os
from pose_agachada import *
ALT, FACE, AV = 205.0, 42.0, 120.0
CI, CF, VELO, SALTO = .08, 2.72, 1.5, 64 / 30 - 2.64 / 1.5      # trecho da animacao de subir, velocidade e segundos do salto para o outro lado
T1 = (CF - CI) / VELO; DUR = T1 + SALTO
lim = lambda k: max(0.0, min(1.0, k)); s_ = lambda k: lim(k) ** 2 * (3 - 2 * lim(k))
R = lambda t: ALT * s_((t - .1) / .75)
F = lambda t: AV * s_((t - .5) / .5)
mx = lambda a, b, k: tuple(x + (y - x) * s_(k) for x, y in zip(a, b))
def nl(a, b, k): b = b if pt(a, b) >= 0 else vez(b, -1); return un(tuple(x + (y - x) * k for x, y in zip(a, b)))
def junta(a, b, k): return dict(a) if k <= 0 else {o: (tuple(x + (y - x) * k for x, y in zip(a[o][0], b[o][0])), nl(a[o][1], b[o][1], k)) for o in a}


class Muro:
    def __init__(s, d=None):
        d = d or json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pose_tirada36.json'))); s.q = {n: [{b: (tuple(t), un(q)) for b, (t, q) in f.items()} for f in d[n]] for n in ('U_muro_sobe', 'U_muro_pousa')}; s.pe = {b: (tuple(t), un(q)) for b, (t, q) in d['pe'].items()}
        s.pai = dict(d['pai']); s.ord = [b for b in d['ord'] if 'finger' not in b.lower()]      # na lista original as pontas dos dedos vem sem o pai
        for l in 'lr':
            for k in range(5):
                b = 'bip01-%s-finger%d' % (l, k); s.pai[b] = 'Bip01-%s-Hand' % l.upper(); s.pai[b + '1'], s.pai[b + '2'] = b, b + '1'; s.ord += [b, b + '1', b + '2']

    def clipe(s, n, t): L = s.q[n]; x = lim(t * 30 / (len(L) - 1)) * (len(L) - 1); i = min(int(x), len(L) - 2); return junta(L[i], L[i + 1], x - i)
    def c(s, p): return corpo(p, s.pai, s.ord)
    def quadril(s, p, onde): b = p['Bip01']; p['Bip01-Pelvis'] = (gv(inv(b[1]), men(onde, b[0])), p['Bip01-Pelvis'][1])

    def mao(s, p, l, pulso, dd, dedos, k):
        """k 0 a 1: quanto a mao fica presa. pulso = lugar; dd = para onde a mao aponta; dedos = direcao de cada junta"""
        if k <= 0: return
        n, lado = 'Bip01-%s-' % l, 1 if l == 'L' else -1; c = s.c(p); o, e, h = (c[n + q][0] for q in ('UpperArm', 'Forearm', 'Hand')); alvo = som(vez(h, 1 - k), vez(pulso, k)); ref = perp(men(e, vez(som(o, h), .5)), men(h, o)); ref = ref if pt(ref, ref) > 1 else (lado * .6, -.6, -.5); q0 = c[n + 'Hand'][1]
        alcanca(p, s.pai, s.ord, (n + 'UpperArm', n + 'Forearm', n + 'Hand'), alvo, som(vez(un(ref), 1 - .5 * k), vez((lado * .75, -.5, -.45), .5 * k)), ref)
        c = s.c(p); b = 'bip01-%s-finger' % l.lower(); H = c[n + 'Hand']; at = un(men(c[b + '2'][0], H[0])); ac = un(perp(men(c[b + '1'][0], c[b + '4'][0]), at)); dd = un(dd); ac2 = un(perp((-lado, 0, 0), dd)); r = leva(at, dd); v = un(perp(gv(r, ac), dd)); g = math.degrees(math.atan2(pt(cr(v, ac2), dd), pt(v, ac2))); q = mul(mul(eixo(dd, g), r), H[1])
        poe(p, c, s.pai, n + 'Hand', nl(q0, q, k))
        for d in range(1, 5):
            for j, alvo in enumerate(dedos):
                x = b + str(d) + ('', '1', '2')[j]; y = b + str(d) + ('1', '2', '2')[j]; c = s.c(p); eixo_ = gv(c[x][1], p[y][0]); poe(p, c, s.pai, x, nl(c[x][1], mul(leva(eixo_, alvo), c[x][1]), k))

    def quadro(s, c):
        """se o braco nao chega ate o canto do muro, o corpo inteiro anda o que falta"""
        d = (0, 0, 0)
        for _ in range(4):
            p, falta = s.quadro_(c, d); d = som(d, vez(falta, .9))
            if math.sqrt(pt(falta, falta)) < .3: break
        return p

    def quadro_(s, c, d):
        """pose da subida no instante c da animacao, no lugar do muro (sem descontar R e F)"""
        p = s.clipe('U_muro_sobe', c); q = s.c(p)['Bip01-Pelvis'][0]; dy, dz = 16 + 26 * s_((c - 1.9) / .6), -17 + 14 * s_((c - 1.9) / .6); s.quadril(p, som((q[0] * .8, q[1] + dy, q[2] + dz), d)); k2 = (c - 1.65) / .45; fs = []
        for l, sai in (('L', 2.6), ('R', 2.72)):
            lado = 1 if l == 'L' else -1; pulso = mx((lado * 29, FACE - 5.5, ALT - 6.5), (lado * 27, FACE + 1, ALT + 5), k2); dd = mx((0, .5, .87), (0, 1, -.28), k2); dedos = [mx(a, b, k2) for a, b in (((0, 1, .05), (0, 1, -.12)), ((0, .97, -.2), (0, 1, -.1)), ((0, .9, -.4), (0, 1, -.1)))]
            k = 1 - s_((c - sai) / .3); s.mao(p, l, pulso, dd, dedos, k); fs.append(vez(men(pulso, s.c(p)['Bip01-%s-Hand' % l][0]), 1 if k > .99 else 0))
        m = max(fs, key=lambda v: pt(v, v)); return p, m

    def pendura(s, u): return s.quadro(CI + .05 * math.sin(2 * math.pi * u))      # u 0 a 1: balanco de quem esta pendurado

    def sobe(s, t):
        """t 0 a 1 = DUR segundos"""
        g = t * DUR; c = CI + g * VELO; p = s.quadro(min(c, CF + .25)); w = s.c(p)['Bip01-Pelvis'][0]; k = (g - T1) / SALTO
        if k > 0: b = s.clipe('U_muro_pousa', 0); fim = s.c(b)['Bip01-Pelvis'][0]; alvo = (fim[0], fim[1] + AV, fim[2] + ALT); p = junta(p, b, s_(k * 1.15)); h = mx(w, alvo, k); w = (h[0], h[1], h[2] + 10 * math.sin(math.pi * lim(k)))
        s.quadril(p, (w[0], w[1] - F(t), w[2] - R(t))); return p

    def pousa(s, t, seg):
        """t segundos depois de tocar o chao; no fim vira a pose em pe"""
        ini, ve = .06, 1.35; p = s.clipe('U_muro_pousa', ini + t * ve); p = junta(p, s.pe, s_((t - (seg - .3)) / .3)); c = s.c(p); base = s.c(s.pe); ch = lambda c: min(c['Bip01-%s-Toe0' % l][0][2] for l in 'LR')
        w = c['Bip01-Pelvis'][0]; s.quadril(p, (w[0], w[1], w[2] + ch(base) - ch(c))); return p


SEG_POUSA = 1.5
if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    M = Muro(); N = 20; ps = [('agarrado', M.pendura(0), 0, 0)] + [('%.2f s' % (k / N * DUR), M.sobe(k / N), R(k / N), F(k / N)) for k in range(N + 1)] + [('pouso %.2f' % (k * .15), M.pousa(k * .15, SEG_POUSA), 0, 0) for k in range(11)]; col = 11; e = 1.35; lin = (len(ps) + col - 1) // col; I = Image.new('RGB', (col * 175, lin * 470), 'white'); D = ImageDraw.Draw(I)
    for i, (n, p, r, f) in enumerate(ps):
        c = M.c(p); x0, y0 = 30 + (i % col) * 175, 455 + (i // col) * 470; D.text((x0 - 20, y0 - 445), n, fill='black')
        if 'pouso' in n: D.line((x0 - 20, y0, x0 + 140, y0), fill='gray')
        else: D.rectangle((x0 + FACE * e, y0 - ALT * e, x0 + (FACE + 24) * e, y0), fill='#d8c8a8')
        for b in M.ord:
            if M.pai[b] and b.lower().startswith('bip01-'): a, z = c[b][0], c[M.pai[b]][0]; co = 'red' if '-l-' in b.lower() else 'blue' if '-r-' in b.lower() else 'black'; D.line((x0 + (a[1] + f) * e, y0 - (a[2] + r) * e, x0 + (z[1] + f) * e, y0 - (z[2] + r) * e), fill=co, width=1 if 'finger' in b else 3)
        h = c['Bip01-Head'][0]; D.ellipse((x0 + (h[1] + f) * e - 8, y0 - (h[2] + r) * e - 18, x0 + (h[1] + f) * e + 12, y0 - (h[2] + r) * e + 3), outline='black', width=2)
        print(n, {q: tuple(round(v + w, 1) for v, w in zip(c['Bip01-' + q][0], (0, f, r))) for q in ('Pelvis', 'L-Hand', 'R-Hand', 'L-Toe0', 'R-Toe0', 'L-Calf', 'R-Calf')}, 'dedo', tuple(round(v + w, 1) for v, w in zip(c['bip01-l-finger22'][0], (0, f, r))))
    print('DUR', round(DUR, 3)); I.save(sys.argv[1])