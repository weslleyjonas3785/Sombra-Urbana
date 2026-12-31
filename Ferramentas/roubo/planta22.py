# -*- coding: utf-8 -*-
"""PLANTA das casas (V22). Quatro interiores prontos, um por classe (1 media, 2 alta, 3 elite, 4 mansao), usados por todas as casas daquela classe: 3u_casas.py monta, v22.py leva os LUGARES para jogador.bp.
Metros, chao em z 0, frente em -Y. Sem a Unreal: python planta22.py confere os lugares."""
import math
PE = 3.5; ALTO = 600.0; VAO = 60.0      # pe direito; altura em que as salas ficam no mapa e distancia entre elas
#      largura, fundo, parede da garagem (x), parede do meio (y), parede cozinha/quarto (x)
P = {1: (16.0, 10.0, 3.0, .5, -2.5), 2: (20.0, 12.0, 5.0, 0.0, -4.0), 3: (26.0, 14.0, 4.0, 0.0, -5.0), 4: (36.0, 18.0, 4.0, 0.0, -9.0)}
PORTA = {c: (-w / 2 + 2.0, -d / 2) for c, (w, d, *_) in P.items()}


def carros(c):      # (x, y): vaga(s) na garagem, frente do carro para o portao
    w, d, gx, _, _ = P[c]; m = (gx + w / 2) / 2; y = -d / 2 + 3.1
    if c == 4: return [(gx + 1.9 + 3.3 * k, y) for k in range(4)]
    return [(m, y)] if c < 3 else [(gx + 2.6, y), (w / 2 - 2.1, y)]


def lugares():
    """[(classe, produto, x, y, giro)]; produto 16 bancada, 38 armario, 39 bau, 0 = armario ou bau. Classe 0 = casas antigas (malha.casa_nossa): tudo na garagem, longe do carro"""
    s = [(0, 16, 3.75, 4.45, -90), (0, 0, 6.5, 3.95, -90), (0, 0, 6.5, 2.6, -90)]
    for c, (w, d, gx, sy, qx) in P.items():
        s += [(c, 38, gx - .85 - 1.3 * k, d / 2 - .5, 0) for k in range({1: 2, 4: 5}.get(c, 3))]
        s += [(c, 39, gx - .85 - 1.3 * k, -d / 2 + .52, 180) for k in range(3 if c >= 3 else 2)]
        if c == 1: s.append((1, 16, (gx + w / 2) / 2, d / 2 - .5, -90))
    return s


def bancada(c): w, d, gx, _, _ = P[c]; return ((gx + w / 2) / 2, d / 2 - .5, -90)


def paredes(c):
    """caixas que barram: (x0, x1, y0, y1)"""
    w, d, gx, sy, qx = P[c]; a, b = w / 2, d / 2; e = .1; p = []
    def px(x, y0, y1, vaos):
        q = y0
        for v, l in vaos: p.append((x - e, x + e, q, v)); q = v + l
        p.append((x - e, x + e, q, y1))
    def py(y, x0, x1, vaos):
        q = x0
        for v, l in vaos: p.append((q, v, y - e, y + e)); q = v + l
        p.append((q, x1, y - e, y + e))
    px(gx, -b, b, [(-1.7, 1.1)]); py(sy, -a, gx, [(-a + 1.2, 2.2), (qx + .5, 1.1)]); px(qx, sy, b, [])
    return p, [(gx, -1.7, 1.1, 'x'), (sy, -a + 1.2, 2.2, 'y'), (sy, qx + .5, 1.1, 'y')]


def casa(c):
    import malha
    w, d, gx, sy, qx = P[c]; a, b = w / 2, d / 2; M = malha.Malha(); piso = {1: 'madeira_clara', 2: 'madeira', 3: 'marmore', 4: 'marmore'}[c]; cor = {1: 'parede_1'}.get(c, 'branco'); X = lambda *k: M.caixa(*k, fundo=True)
    X((gx - a) / 2, 0, -.3, gx + a, d, .3, piso); X((gx + a) / 2, 0, -.3, a - gx, d, .3, 'concreto'); X(0, 0, PE, w + .6, d + .6, .3, 'branco')
    for q in (-1, 1): X(q * (a + .15), 0, -.3, .3, d + .6, PE + .3, cor); X(0, q * (b + .15), -.3, w + .6, .3, PE + .3, cor)
    ps, vaos = paredes(c)
    for x0, x1, y0, y1 in ps: X((x0 + x1) / 2, (y0 + y1) / 2, 0, x1 - x0, y1 - y0, PE, cor)
    for k, v, l, e in vaos: (X(k, v + l / 2, 2.3, .2, l, PE - 2.3, cor) if e == 'x' else X(v + l / 2, k, 2.3, l, .2, PE - 2.3, cor))
    for x0, x1, y0, y1 in ps:      # rodape
        if x1 - x0 > .3: X((x0 + x1) / 2, (y0 + y1) / 2, 0, x1 - x0, .24, .1, 'escuro')
        else: X((x0 + x1) / 2, (y0 + y1) / 2, 0, .24, y1 - y0, .1, 'escuro')
    px, py = PORTA[c]; X(px, py + .03, 0, 1.3, .08, 2.4, 'branco'); X(px, py + .07, 0, 1.05, .08, 2.25, 'porta'); X(px + .4, py + .13, 1.05, .14, .06, .05, 'cobre')
    n = {3: 2, 4: 4}.get(c, 1); lg = (a - gx - .6) / n      # portoes
    for k in range(n):
        for i in range(14): X(gx + .3 + lg * (k + .5), -b + .05, i * .18, lg - .25, .06 if i % 2 else .1, .17, 'chapa')
    for x, y in luzes(c): X(x, y, PE - .07, 1.5, .4, .07, 'luz')
    X(-a + 4.6, -b + .04, 1.0, 1.9, .06, 1.5, 'branco'); X(-a + 4.6, -b + .08, 1.08, 1.74, .04, 1.34, 'azul_claro')      # janela fechada (a sala nao fica na rua)
    # sala: tapete, rack da TV, mesa de centro, estante
    sx = (-a + gx) / 2 - .5; my = (-b + sy) / 2; X(sx, my + .3, 0, 3.4, 2.4, .02, 'toldo_casa' if c == 1 else 'azul_navio'); X(sx, my + .3, .3, 1.1, .6, .05, 'madeira'); [X(sx + i * .48, my + .3 + j * .24, .02, .06, .06, .28, 'escuro') for i in (-1, 1) for j in (-1, 1)]
    X(sx, sy - .4, 0, 1.9, .42, .5, 'madeira')
    if c > 1:
        X(gx - .35, -b + 3.3, 0, .4, 1.2, 2.1, 'madeira'); [X(gx - .5, -b + 3.3 + .3 * i, .45 + .5 * j, .2, .16, .3, m) for j in range(3) for i, m in ((-1, 'vermelho'), (0, 'azul_navio'), (1, 'amarelo'))]
        X(sx, -b + .05, 1.3, 1.6, .06, 1.0, 'ouro'); X(sx, -b + .09, 1.36, 1.48, .04, .88, 'folha_pinho')
    # cozinha: mesa com cadeiras; o balcao e o SM_cozinha
    kx, ky = (-a + qx) / 2, (sy + b) / 2 - .4; malha.mesa(M, kx, ky, 0)
    if c >= 3:
        X(kx, sy + 1.0, 0, 2.4, .7, .95, 'madeira'); X(kx, sy + 1.0, .95, 2.6, .85, .05, 'marmore')
        q = (qx + 1.6, b - 1.45); X(*q, 0, 2.5, 2.3, .32, 'madeira'); X(*q, .32, 2.4, 2.2, .26, 'branco'); X(q[0], q[1] - .35, .58, 2.42, 1.5, .06, 'azul_navio'); X(q[0], b - .2, 0, 2.7, .16, 1.35, 'madeira'); [X(q[0] + i * .6, b - .6, .58, .9, .45, .14, 'branco') for i in (-1, 1)]; [X(q[0] + i * 1.55, b - .35, 0, .5, .45, .5, 'madeira') for i in (-1, 1)]
    if c == 4:      # mansao: sinuca, bar, quadros; oficina da garagem com armario de ferramentas e pilhas de pneus
        X(.6, -4.6, .72, 1.5, 2.7, .14, 'madeira'); X(.6, -4.6, .86, 1.3, 2.5, .02, 'cont_verde'); [X(.6 + i * .62, -4.6 + j * 1.2, 0, .14, .14, .72, 'madeira') for i in (-1, 1) for j in (-1, 1)]
        X(-a + 3.6, sy - .55, 0, .1, .1, .1, 'escuro'); X(-a + 5.2, -b + .05, 1.3, 1.8, .06, 1.1, 'ouro'); X(-a + 5.2, -b + .09, 1.37, 1.66, .04, .96, 'azul_navio')
        X(a - .4, b - 2.6, 0, .7, 2.2, 1.9, 'vermelho'); [X(a - .76, b - 2.6, .3 + .38 * k, .03, 2.0, .05, 'chapa') for k in range(4)]
        for x, y in ((gx + 1.0, b - .7), (gx + 1.0, b - 1.6)): [M.cilindro(x, y, .26 * k, .36, .24, 'escuro', 18) for k in range(4)]
        for k in (-1, 1): X((gx + a) / 2, 1.2 + k * .06, PE - .1, a - gx - 1.0, .05, .1, 'luz')
    for x, y in carros(c):      # faixas da vaga
        for i in (-1, 1): X(x + i * 1.35, y, 0, .08, 4.9, .008, 'faixa_amarela')
    return M


def luzes(c):
    w, d, gx, sy, qx = P[c]; a, b = w / 2, d / 2; r = [((-a + gx) / 2, (-b + sy) / 2), ((-a + qx) / 2, (sy + b) / 2), ((qx + gx) / 2, (sy + b) / 2), ((gx + a) / 2, -1.0)]
    return r + ([(-a + 2.5, (-b + sy) / 2), ((gx + a) / 2, b - 2.5)] if c > 1 else []) + ([(a - 2.5, b - 4.0), (-2.0, (-b + sy) / 2), (a - 3.0, -b + 3.0)] if c == 4 else [])


def cama(c): w, d, gx, sy, qx = P[c]; return (qx + 1.3, d / 2 - 1.3) if c < 3 else (qx + 1.6, d / 2 - 1.45)


def totem():
    import malha
    M = malha.Malha(); M.caixa(0, 0, 0, .9, .4, .12, 'concreto', fundo=True); M.caixa(0, 0, .12, .7, .16, 1.75, 'escuro', fundo=True); M.caixa(0, -.09, .85, .6, .02, .85, 'azul_claro', fundo=True); M.caixa(0, -.105, 1.3, .44, .02, .26, 'branco', fundo=True); M.caixa(0, 0, 1.87, .78, .22, .1, 'amarelo', fundo=True); return M


def lavajato():
    """9 x 7 m, entrada em -Y: dois vaos com arco, escovas e cobertura"""
    import malha
    M = malha.Malha(); X = lambda *k: M.caixa(*k, fundo=True); X(0, 0, -1.6, 9.2, 7.2, 1.68, 'concreto')
    for x in (-4.4, 0, 4.4):
        for y in (-3.3, 3.3): X(x, y, .08, .28, .28, 3.1, 'chapa')
    X(0, 0, 3.18, 9.4, 7.4, .3, 'azul_navio'); X(0, -3.72, 3.05, 9.4, .08, .6, 'azul_claro'); X(0, 3.35, .08, 9.0, .15, 1.2, 'parede_0')
    for q in (-2.2, 2.2):
        for s in (-1, 1): M.cilindro(q + s * 1.65, .4, .08, .3, 2.3, 'cont_azul' if s < 0 else 'vermelho', 14); X(q + s * 1.95, .4, .08, .14, .3, 2.7, 'chapa')
        X(q, .4, 2.7, 4.0, .3, .16, 'chapa'); X(q, 0, .085, .5, 5.6, .012, 'escuro')
    return M


if __name__ == '__main__':
    # nenhum movel dentro de parede, de outro movel, de carro ou na frente de porta
    MEIA = {16: (.27, .92), 38: (.60, .30), 39: (.55, .32), 0: (.60, .32)}
    def ret(p, x, y, g): i, j = MEIA[p]; i, j = (i, j) if g % 180 == 0 else (j, i); return (x - i, x + i, y - j, y + j)
    bate = lambda r, q: r[0] < q[1] and q[0] < r[1] and r[2] < q[3] and q[2] < r[3]
    for c, (w, d, *_) in P.items():
        l = [ret(p, x, y, g) for k, p, x, y, g in lugares() if k == c] + ([ret(16, *bancada(c))] if c > 1 else []); ps, vaos = paredes(c); f = [(v - .1, v + n + .1, k - .9, k + .9) if e == 'y' else (k - .9, k + .9, v - .1, v + n + .1) for k, v, n, e in vaos]; px, py = PORTA[c]; f.append((px - .6, px + .6, py, py + 1.0))
        cx, cy = cama(c); m = 1.2 if c == 3 else 1.05; f += [(x - 1.05, x + 1.05, y - 2.45, y + 2.45) for x, y in carros(c)] + [(cx - m, cx + m, cy - 1.15, cy + 1.15)]
        for i, r in enumerate(l):
            assert -w / 2 <= r[0] and r[1] <= w / 2 and -d / 2 <= r[2] and r[3] <= d / 2, (c, i, r)
            for q in ps + f + l[:i]: assert not bate(r, q), (c, i, r, q)
    l = [ret(p, x, y, g) for k, p, x, y, g in lugares() if k == 0]
    for i, r in enumerate(l):
        assert 2.48 < r[0] and r[1] < 6.88 and r[3] < 4.88, r
        for q in l[:i] + [(3.7, 5.7, -3.4, 1.6)]: assert not bate(r, q), (r, q)
    print('planta ok', len(lugares()), 'lugares')