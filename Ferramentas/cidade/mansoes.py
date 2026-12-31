# -*- coding: utf-8 -*-
"""Bairro murado das mansoes (V31): medidas e desenho, sem unreal. Usado por 15_mansoes.py (mundo), mapa/desenha.py (imagem do mapa) e roubo/3u_casas.py (via imoveis.json).
Fica dentro do anel da Praca das Casas; coordenadas (x, y) em metros a partir do centro C, y para o sul. Rode este arquivo sozinho para gravar as 4 mansoes em roubo/imoveis.json."""
import json, math, os, sys
C = (214.2, 856.8); A, B = 64.0, 44.0; ALTO = 10.75; PORTAO = 4.0; RY0, RY1 = -48.0, -34.0      # elipse do muro; altura do chao de dentro; meia largura do portao; rampa
MAN = [(-22, 21, 0.0), (22, 21, 0.0), (-22, -21, math.pi), (22, -21, math.pi)]      # frente (-y local) virada para a rua de dentro
PISC = (0.0, 13.6, 12.0, 5.0); VAGA = [3.4 + 3.3 * k for k in range(4)]; VAGA_Y = -11.6; PX = -4.0
gira = lambda m, x, y: (m[0] + x * math.cos(m[2]) - y * math.sin(m[2]), m[1] + x * math.sin(m[2]) + y * math.cos(m[2]))
borda = lambda x: B * math.sqrt(max(0.0, 1 - (x / A) ** 2))


def piscinas(): return [(p[0] - 6, p[0] + 6, p[1] - 2.5, p[1] + 2.5) for p in (gira(m, PISC[0], PISC[1]) for m in MAN)]


def fichas():
    r = []
    for i, m in enumerate(MAN):
        g = lambda x, y, z: [C[0] + gira(m, x, y)[0], C[1] + gira(m, x, y)[1], z]
        r.append(dict(x=C[0] + m[0], y=C[1] + m[1], ang=m[2], z=ALTO, tipo='mansao_31', bairro='Bairro das Mansões', porta=g(PX, -7.2, ALTO + 1.3), pe=g(PX, -9.0, ALTO), vagas=[g(v, VAGA_Y, ALTO + .03) for v in VAGA[:2]], classe=4, preco=5000000, n=30 + i, rotulo='Mansão %d' % (i + 1)))
    return r


def casa(M):
    """a mansao por fora: dois andares, telhado plano, vidro grande, quatro portoes e varanda para a piscina. z 0 = chao do bairro"""
    X = M.caixa; X(0, 0, -.3, 28.8, 14.8, .42, 'marmore'); X(0, 0, .1, 28, 14, 3.7, 'branco'); X(0, 0, 3.8, 29.4, 15.6, .35, 'concreto', fundo=True)
    X(-4.5, .6, 4.15, 19, 11.6, 3.5, 'branco'); X(-4.5, .3, 7.65, 20.6, 13.4, .32, 'escuro', fundo=True); X(-4.5, .3, 7.97, 20.2, 13.0, .1, 'concreto')
    X(10, 0, 4.15, 8.6, 13.4, .12, 'madeira'); [X(x, y, 4.15, w, d, 1.0, 'vidro') for x, y, w, d in ((10, -7.4, 9, .06), (14.4, 0, .06, 14.8), (10, 7.4, 9, .06))]      # terraco
    [X(8 + 3.4 * k, 3.6, 4.27, 1.0, 2.0, .4, 'azul_navio') for k in (0, 1)]
    X(PX, -7.06, .1, 3.0, .2, 3.4, 'madeira'); X(PX, -7.18, .12, 1.5, .1, 2.5, 'porta'); X(PX + .55, -7.26, 1.2, .08, .08, .5, 'ouro'); X(PX, -8.2, 3.3, 4.6, 2.6, .2, 'concreto', fundo=True); [M.cilindro(PX + 2 * i, -9.2, 0, .16, 3.3, 'branco', 12) for i in (-1, 1)]; X(PX, -8.0, -.2, 4.6, 2.2, .32, 'marmore')
    def vidraca(x, y, z, w, h, lado):      # vidro com caixilho
        X(x, y, z, w, .1, h, 'vidro'); X(x, y + lado * .03, z - .08, w + .16, .12, .08, 'escuro'); X(x, y + lado * .03, z + h, w + .16, .12, .08, 'escuro'); n = max(1, round(w / 1.8)); [X(x - w / 2 + w * i / n, y + lado * .03, z, .08, .12, h, 'escuro') for i in range(n + 1)]
    vidraca(-9.9, -7.04, .5, 7.0, 2.7, -1); [vidraca(x, 7.04, .3, 8.0, 3.0, 1) for x in (-9.0, 0.0, 9.0)]
    [vidraca(x, -5.24, 4.7, 5.0, 2.4, -1) for x in (-10.5, -4.5, 1.5)]; [vidraca(x, 6.44, 4.6, 5.4, 2.6, 1) for x in (-10.5, -4.5, 1.5)]
    X(-14.04, 0, .1, .12, 6, 3.6, 'tijolo'); X(14.04, 0, .1, .12, 13.6, 3.6, 'tijolo')
    for v in VAGA:      # portoes
        for i in range(12): X(v, -7.05, .12 + i * .22, 2.9, .06 if i % 2 else .1, .21, 'chapa')
        X(v, -7.12, 3.0, .8, .1, .16, 'luz')
    X(sum(VAGA) / 4, -7.04, 2.78, 13.4, .16, .14, 'escuro')
    for x in (-13.2, PX - 2.4, PX + 2.4): X(x, -7.1, 2.3, .16, .14, .4, 'luz')
    return M


def quintal(M):
    """entrada, vagas e area da piscina, no mesmo ponto zero da mansao"""
    X = M.caixa; X(8.4, -12.1, -.3, 14.0, 9.8, .33, 'passeio'); X(PX, -13.0, -.3, 2.4, 8.0, .34, 'marmore')
    [X(3.4 - 1.65 + 3.3 * k, VAGA_Y, .0, .1, 4.8, .045, 'faixa_branca') for k in range(5)]
    x, y, w, d = PISC; e = 1.3
    for a, b, c, f in ((x, y - d / 2 - e / 2, w + 2 * e, e), (x, y + d / 2 + e / 2, w + 2 * e, e), (x - w / 2 - e / 2, y, e, d), (x + w / 2 + e / 2, y, e, d)): X(a, b, -.4, c, f, .44, 'madeira_clara')
    X(x, y, -1.45, w, d, .1, 'azul_claro')
    for a, b, c, f in ((x, y - d / 2 + .05, w, .1), (x, y + d / 2 - .05, w, .1), (x - w / 2 + .05, y, .1, d), (x + w / 2 - .05, y, .1, d)): X(a, b, -1.4, c, f, 1.38, 'azul_claro', topo='branco')
    for k in range(4): X(x - w / 2 + .3 + .45 * k, y, -1.4, .5, d - .2, 1.1 - .3 * k, 'branco')      # escada de saida
    for k in (-1, 1):
        for j in (0, 1.6): X(k * 9.0 + j * k, y - 1, .25, .75, 1.9, .12, 'branco'); X(k * 9.0 + j * k, y + .1, .35, .75, .12, .55, 'branco'); [X(k * 9.0 + j * k + q * .3, y - 1 + t * .8, .0, .06, .06, .26, 'chapa') for q in (-1, 1) for t in (-1, 1)]
        M.cilindro(k * 9.8, y - .2, 0, .05, 2.5, 'madeira', 8); M.cilindro(k * 9.8, y - .2, 2.3, 1.7, .5, 'toldo_mar', 14, r2=.05)
    return M


def agua(M): x, y, w, d = PISC; M.caixa(x, y, -.32, w - .1, d - .1, .04, 'agua'); return M


def rampa_z(y, z0): return ALTO if y >= RY1 else z0 + (ALTO - z0) * (y - RY0) / (RY1 - RY0)


def chao(M, z0=9.36):
    """gramado com os buracos das piscinas, muro, portao com guarita, rua de dentro e chafariz. z = altura do mapa; z0 = altura da calcada na boca da rampa"""
    X = M.caixa; T = ALTO; ps = piscinas(); xs = {-A + 2 * i for i in range(int(A) + 1)} | {A, -PORTAO, PORTAO} | {q for p in ps for q in p[:2]}; xs = sorted(xs)
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2; dentro = abs(m) < PORTAO; vaos = sorted((p[2], p[3]) for p in ps if p[0] <= m <= p[1]); ini = (RY1, RY1) if dentro else (-borda(a), -borda(b))
        for v0, v1 in vaos + [(None, None)]:
            fim = (v0, v0) if v0 is not None else (borda(a), borda(b)); M.face([(a, ini[0], T), (b, ini[1], T), (b, fim[1], T), (a, fim[0], T)], 'grama', (0, 0, 1)); ini = (v1, v1)
    # rampa e muretas
    M.face([(-PORTAO, RY0, z0), (PORTAO, RY0, z0), (PORTAO, RY1, T), (-PORTAO, RY1, T)], 'rua', (0, -.09, 1)); [X(k * (PORTAO + .15), (RY0 + 4 + RY1) / 2, T - 2.6, .3, RY1 - RY0 - 4, 3.0, 'concreto') for k in (-1, 1)]
    M.face([(-PORTAO, RY0, z0 - 1.5), (PORTAO, RY0, z0 - 1.5), (PORTAO, RY0, z0), (-PORTAO, RY0, z0)], 'concreto', (0, -1, 0)); [M.face([(k * PORTAO, RY0, z0 - 1.5), (k * PORTAO, RY0 + 4.2, z0 - 1.5), (k * PORTAO, RY0 + 4.2, rampa_z(RY0 + 4.2, z0)), (k * PORTAO, RY0, z0)], 'concreto', (k, 0, 0)) for k in (-1, 1)]
    # muro: painel claro, faixa e pilares
    n = 96; an = [2 * math.pi * i / n for i in range(n + 1)]; p = [(A * math.cos(a), B * math.sin(a)) for a in an]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if cy < 0 and abs(cx) < PORTAO + 1.6: continue
        g = math.atan2(b[1] - a[1], b[0] - a[0]); l = math.dist(a, b) + .12; X(cx, cy, T - 3.8, l, .3, 6.6, 'branco', yaw=g); X(cx, cy, T + 2.8, l + .06, .46, .16, 'escuro', yaw=g); X(cx, cy, T - 3.8, l, .4, 4.3, 'tijolo', yaw=g)
        if i % 4 == 0: X(a[0], a[1], T - 3.8, .6, .6, 7.2, 'tijolo', yaw=g, topo='concreto'); (i % 8 == 0) and X(a[0], a[1], T + 3.4, .34, .34, .34, 'luz', yaw=g)
    zg = rampa_z(-B, z0)      # portao: folhas abertas para dentro, encostadas nas muretas
    for k in (-1, 1):
        X(k * (PORTAO + .75), -B, T - 3.8, 1.2, 1.2, 8.4, 'tijolo', topo='concreto'); X(k * (PORTAO + .75), -B, T + 4.6, .5, .5, .5, 'luz'); X(k * (PORTAO + 1.6 + .6), -B + .1, T - 3.8, 1.9, .3, 6.6, 'branco')
        for j in range(14): X(k * (PORTAO - .1), -B + 1.0 + .26 * j, zg + .35, .06, .06, 3.0, 'escuro')
        [X(k * (PORTAO - .1), -B + 2.7, zg + q, .08, 3.6, .1, 'ouro' if q > 3 else 'escuro') for q in (.4, 1.8, 3.3)]
    X(0, -B, T + 3.5, 2 * PORTAO + 1.6, .5, 1.0, 'branco', fundo=True); X(0, -B, T + 4.5, 2 * PORTAO + 2.0, .8, .14, 'escuro', fundo=True)
    gx, gy = 7.0, -39.0; X(gx, gy, T - .2, 3.0, 3.0, 3.0, 'branco'); X(gx, gy, T + 2.8, 3.8, 3.8, .2, 'escuro', fundo=True); X(gx - 1.52, gy, T + 1.0, .1, 2.2, 1.2, 'vidro'); X(gx, gy + 1.52, T, 1.0, .08, 2.2, 'porta')
    # rua de dentro, cruzamento redondo e chafariz
    X(0, -20, T - .3, 8, 28, .33, 'rua'); X(0, 0, T - .3, 90, 8, .335, 'rua'); M.cilindro(0, 0, T - .3, 10.5, .345, 'rua', 40)
    [X(x + 1.5, 0, T, 2.2, .14, .04, 'faixa_amarela') for x in range(-44, 42, 5) if abs(x + 1.5) > 11]
    M.cilindro(0, 0, T - .2, 3.6, .75, 'marmore', 28); M.cilindro(0, 0, T + .5, 3.2, .08, 'piscina', 28); M.cilindro(0, 0, T + .5, .5, 1.5, 'marmore', 14); M.cilindro(0, 0, T + 1.7, .5, .35, 'marmore', 20, r2=1.6, topo='piscina'); M.cilindro(0, 0, T + 2.0, .16, 1.2, 'marmore', 10)
    for x, y in POSTES: M.cilindro(x, y, T - .2, .07, 4.4, 'escuro', 8); M.cilindro(x, y, T + 4.2, .24, .4, 'luz', 10)
    return M


POSTES = [(sx * x, sy * 5.0) for x in (13.5, 29.0, 43.0) for sx in (-1, 1) for sy in (-1, 1)] + [(-5.2, -24), (5.2, -24), (-5.2, -33), (5.2, -33)]
PALMAS = [(sx * x, sy * y) for x, y in ((50, 6), (50, 18), (40.5, 22), (40.5, 30), (6, 31), (6, 38), (14, 39.5), (33, 34.5), (56, 2)) for sx in (-1, 1) for sy in (-1, 1) if not (sy < 0 and x == 6)]
if __name__ == '__main__':
    F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'roubo', 'imoveis.json'); d = json.load(open(F, encoding='utf-8')); d['casas'] = [c for c in d['casas'] if c['n'] < 30] + fichas(); json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False); print('casas', len(d['casas']))
    assert all((abs(x) + 1.5 < A) and abs(y) + 1.0 < borda(abs(x)) for p in piscinas() for x in p[:2] for y in p[2:]), 'piscina fora do muro'
    assert all(abs(y) + .8 < borda(x) for x, y in PALMAS), [q for q in PALMAS if abs(q[1]) + .8 >= borda(q[0])]