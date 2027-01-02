# -*- coding: utf-8 -*-
"""V37: agachado com arma. O corpo de cima e o da mira em pe do jogo (testes/braco_jogo.json: as duas maos na arma), em cima das pernas de pose_agachada.py. Sem Unreal; ue_17_monta6.py (PARTE=mira) grava.
A6_ag_<arma>: parado, um quadro a cada 3 graus de -60 (baixo) a 60. A6_agf_/A6_agl_<arma>: andando para a frente / de lado, uma altura a cada 2 graus (ALT) com um passo inteiro cada (PASSO quadros).
jogador.bp (MiraAg) escolhe o quadro pela altura da camera e pelo passo. `python pose_mira.py saida.png` desenha."""
import json, math, os
import pose_agachada as A
_a = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(os.path.dirname(_a), 'testes', 'braco_jogo.json'))); D = {a: {b.lower(): v for b, v in d.items()} for a, d in D.items()}      # dedos vem com outra caixa
PARADO = list(range(-60, 61, 3)); ALT = list(range(-40, 41, 2)); PASSO = 26
W_F = dict(A.W_, tronco=24, quadril=(0, 0, 58)); W_L = dict(A.W_, tronco=22, quadril=(0, 0, 58), VEL=95.0, lado=24, meio=6, sobe=7, calcanhar=14, bate=4, de_lado=1.0)
FR = {'Bip01-Spine1': (.33, 1), 'Bip01-Spine2': (.5, .8), 'Bip01-Neck': (.75, .4), 'Bip01-Head': (.9, 0), 'Bip01-L-Clavicle': (1, 0), 'Bip01-R-Clavicle': (1, 0)}      # parte do giro da mira e da inclinacao do tronco


def cima(p, pai, ordem, arma, graus, inclina=14):
    """troca tronco, cabeca, bracos e dedos pelos da mira em pe, girando para a altura da mira"""
    R = D[arma]; p = dict(p)
    for b in ordem:
        if b in FR: k, i = FR[b]; A.poe(p, A.corpo(p, pai, ordem), pai, b, A.mul(A.eixo((1, 0, 0), graus * k - inclina * i), tuple(R[b.lower()][1]))); continue
        if 'finger' in b and b[-2:].isdigit(): p[b] = (p[b][0], A.un(A.mul(A.inv(tuple(R[b[:-1] if b[-1] == '1' else b[:-1] + '1'][1])), tuple(R[b][1])))); continue      # V39: segundo e terceiro no dos dedos (nome em minuscula, sem pai na lista): sem isto a mao ficava aberta
        q = pai[b]
        while q is not None and not q.endswith('Clavicle'): q = pai[q]
        if q: p[b] = (p[b][0], A.un(A.mul(A.inv(tuple(R[pai[b].lower()][1])), tuple(R[b.lower()][1]))))      # braco, mao e dedos: mesmo giro em relacao ao pai que na mira em pe
    return p


def parado(pe, pai, ordem, arma): b = A.faz(pe, pai, ordem, dict(A.P, tronco=26, cabeca=-20)); return [cima(b, pai, ordem, arma, g) for g in PARADO]
def andando(pe, pai, ordem, arma, lado=False):
    W = W_L if lado else W_F; passo = [A.anda(pe, pai, ordem, k / (PASSO - 1), W) for k in range(PASSO)]; return [cima(q, pai, ordem, arma, g) for g in ALT for q in passo]


if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    d = json.load(open(_a + '/pose_tirada.json')); pe = {b: (tuple(t), tuple(q)) for b, (t, q) in d['pe'].items()}; pai, ordem = d['pai'], d['ord']; F = []
    for arma in ('pistola', 'fuzil'):
        x = parado(pe, pai, ordem, arma); y = andando(pe, pai, ordem, arma); z = andando(pe, pai, ordem, arma, True); m = 20 * PASSO; F += [x[10], x[20], x[30], y[m], y[m + 7], z[m], z[m + 7], z[m + 14]]
    I = Image.new('RGB', (8 * 230, 1500), 'white'); G = ImageDraw.Draw(I)
    for n, q in enumerate(F):
        c = A.corpo(q, pai, ordem); col, lin = n % 8, n // 8; h = [c['Bip01-%s-Hand' % l][0] for l in 'LR']; r = [D[('pistola', 'fuzil')[lin]][('Bip01-%s-Hand' % l).lower()][0] for l in 'LR']; print(n, 'maos', round(math.dist(*h), 1), 'em pe', round(math.dist(*r), 1), 'mao D', [round(v) for v in h[1]], 'pes', [[round(v) for v in c['Bip01-%s-Toe0' % l][0]] for l in 'LR'])
        for j, ex in enumerate((1, 0)):
            x0, y0, e = 90 + col * 230, 350 + j * 370 + lin * 740, 2.4; G.line((x0 - 90, y0, x0 + 130, y0), fill='gray')
            for b in ordem:
                if pai[b] and b.startswith('Bip01-') and 'Finger' not in b: a, w = c[b][0], c[pai[b]][0]; G.line((x0 + a[ex] * e, y0 - a[2] * e, x0 + w[ex] * e, y0 - w[2] * e), fill='red' if '-L-' in b else 'blue' if '-R-' in b else 'black', width=5)
    I.save(sys.argv[1])
