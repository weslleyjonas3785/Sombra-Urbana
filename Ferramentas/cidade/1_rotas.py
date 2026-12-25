# -*- coding: utf-8 -*-
"""CIDADE 1 (Python comum, sem Unreal): calcula as rotas de pedestres (calcadas) e carros (faixas).
Ideia: contorno do campo de distancia das ruas. Cada contorno vira um circuito fechado que nunca cruza outro:
 - calcada: linha a CALC_FORA metros para fora do meio-fio;
 - carro: linha no meio da faixa da direita, com o quarteirao sempre a direita (mao brasileira).
Le mapa/layout.json e grava rotas.json (metros). Confere e desenha rotas.png."""
import json, math, os, array, time, zlib, struct
AQUI = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(os.path.dirname(AQUI), 'mapa', 'layout.json'), encoding='utf-8'))
CALC_FORA = 1.6                      # distancia do pedestre ao meio-fio (calcada tem 2,5 m)
FAIXA = lambda larg: 1.5 if larg < 8.5 else 1.9 if larg < 10 else larg / 4
P = .5                               # malha em metros
W, H = int(L['tam'][0] / P) + 2, int(L['tam'][1] / P) + 2
t0 = time.time()
vias = [(r['p'], r['larg']) for r in L['ruas']]
pontes = [([p['a'], p['b']], 14.0) for p in L['pontes']]


def perto(q, p):
    b = (9e9, None)
    for a, c in zip(p, p[1:]):
        dx, dy = c[0] - a[0], c[1] - a[1]
        t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / max(1e-9, dx * dx + dy * dy)))
        f = (a[0] + dx * t, a[1] + dy * t)
        b = min(b, (math.dist(q, f), f))
    return b


# liga pontas soltas ao eixo da via vizinha
liga, soltas = [], 0
todas = vias + pontes
for i, (p, l) in enumerate(todas):
    for q in (p[0], p[-1]):
        d, f, lv = min((perto(q, r) + (m,) for j, (r, m) in enumerate(todas) if j != i), key=lambda x: x[0])
        if .3 < d < lv / 2 + 9: liga.append(([list(q), list(f)], l))
        elif d >= .3: soltas += 1
print('ligacoes', len(liga), 'pontas sem saida', soltas)


def campo(vs, meia, alcance):
    c = array.array('f', [99.0]) * (W * H)
    for p, l in vs:
        m, al = meia(l), alcance(l)
        for a, b in zip(p, p[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            dd = max(1e-9, dx * dx + dy * dy)
            x0, x1 = max(0, int((min(a[0], b[0]) - al) / P)), min(W - 1, int((max(a[0], b[0]) + al) / P) + 1)
            y0, y1 = max(0, int((min(a[1], b[1]) - al) / P)), min(H - 1, int((max(a[1], b[1]) + al) / P) + 1)
            for iy in range(y0, y1 + 1):
                y = iy * P - a[1]
                k = iy * W
                for ix in range(x0, x1 + 1):
                    x = ix * P - a[0]
                    t = (x * dx + y * dy) / dd
                    t = 0 if t < 0 else 1 if t > 1 else t
                    v = math.hypot(x - dx * t, y - dy * t) - m
                    if v < c[k + ix]: c[k + ix] = v
    return c


CASOS = {1: 'TQ', 2: 'RT', 3: 'RQ', 4: 'BR', 5: 'TRBQ', 6: 'BT', 7: 'BQ', 8: 'QB', 9: 'TB', 10: 'RBQT', 11: 'RB', 12: 'QR', 13: 'TR', 14: 'QT'}


def contornos(c, n):
    """marching squares; devolve lacos fechados"""
    viz = {}

    def corta(i, j):
        t = min(.999, max(.001, (n - c[i]) / (c[j] - c[i])))
        return ((i % W + (j % W - i % W) * t) * P, (i // W + (j // W - i // W) * t) * P)
    for iy in range(H - 1):
        base = iy * W
        for ix in range(W - 1):
            i = base + ix
            k = (c[i] < n) + 2 * (c[i + 1] < n) + 4 * (c[i + W + 1] < n) + 8 * (c[i + W] < n)
            if k == 0 or k == 15: continue
            e = dict(T=(i, i + 1), R=(i + 1, i + W + 1), B=(i + W, i + W + 1), Q=(i, i + W))
            s = CASOS[k]
            for z in range(0, len(s), 2):
                a, b = e[s[z]], e[s[z + 1]]
                viz.setdefault(a, []).append(b); viz.setdefault(b, []).append(a)
    r, visto = [], set()
    for s in viz:
        if s in visto: continue
        u, ant, q = [s], None, s
        visto.add(s)
        while True:
            pr = [v for v in viz[q] if v not in visto]
            if not pr: break
            q = pr[0]; visto.add(q); u.append(q)
        if len(u) > 20 and s in viz[q]: r.append([corta(*x) for x in u])
    return r


def comp(p): return sum(math.dist(p[i - 1], p[i]) for i in range(len(p)))


def refaz(p, passo, voltas):
    """suaviza e redistribui pontos em passos iguais"""
    tot = comp(p); n = max(8, int(tot / passo)); q = []; ac = 0
    for i in range(len(p)):
        a, b = p[i - 1], p[i]; d = math.dist(a, b)
        while len(q) < n and len(q) * tot / n <= ac + d:
            t = (len(q) * tot / n - ac) / d if d else 0
            q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        ac += d
    for _ in range(voltas): q = [((q[i - 1][0] + 2 * q[i][0] + q[(i + 1) % len(q)][0]) / 4, (q[i - 1][1] + 2 * q[i][1] + q[(i + 1) % len(q)][1]) / 4) for i in range(len(q))]
    return q


pe = [refaz(p, 2.5, 1) for p in contornos(campo(vias + liga, lambda l: l / 2, lambda l: l / 2 + 4), CALC_FORA) if comp(p) > 60]
print('calcadas', len(pe), 'km %.1f' % (sum(map(comp, pe)) / 1000), '%.0fs' % (time.time() - t0))
gr = {}
for p, l in todas + liga:
    for a, b in zip(p, p[1:]):
        for ix in range(int(min(a[0], b[0]) - 12) // 24, int(max(a[0], b[0]) + 12) // 24 + 1):
            for iy in range(int(min(a[1], b[1]) - 12) // 24, int(max(a[1], b[1]) + 12) // 24 + 1): gr.setdefault((ix, iy), []).append((a, b))
eixo = lambda q: min((perto(q, s)[0] for s in gr.get((int(q[0]) // 24, int(q[1]) // 24), ())), default=99)
ca, tot, virados = [], 0, 0
for p in contornos(campo(todas + liga, FAIXA, lambda l: FAIXA(l) + 3), 0.0):
    if comp(p) < 120: continue
    cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    if any(math.dist((cx, cy), r['c']) < 8 and comp(p) < 2 * math.pi * (r['r'] + 2) for r in L['rotatorias']): print('ilha da rotatoria fora'); continue
    p = refaz(p, 2.0, 3)
    # sentido: o meio-fio tem de ficar a direita. y cresce para baixo, entao a direita de (dx,dy) e (-dy,dx)
    v = 0; n = 0
    for i in range(0, len(p), 5):
        a, b = p[i - 1], p[i]; d = math.dist(a, b) or 1
        v += eixo((b[0] - (b[1] - a[1]) / d, b[1] + (b[0] - a[0]) / d)) > eixo(b); n += 1
    if v < n / 2: p = p[::-1]; v = n - v; virados += 1
    tot += 1
    if v / n < .9: print('atencao: circuito com so %.0f%% do meio-fio a direita' % (100 * v / n), [round(k) for k in p[0]], round(comp(p)))
    ca.append(p)
print('faixas', len(ca), 'invertidas', virados, 'km %.1f' % (sum(map(comp, ca)) / 1000), '%.0fs' % (time.time() - t0))
json.dump(dict(pedestres=[[(round(x, 2), round(y, 2)) for x, y in p] for p in pe], carros=[[(round(x, 2), round(y, 2)) for x, y in p] for p in ca]), open(os.path.join(AQUI, 'rotas.json'), 'w'))
# desenho de conferencia
im = bytearray(b'\xf4' * (3 * 2016 * 1134))


def pt(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < 2016 and 0 <= y < 1134: im[3 * (y * 2016 + x):3 * (y * 2016 + x) + 3] = bytes(c)


for rs, c in ((pe, (30, 140, 60)), (ca, (210, 40, 40))):
    for p in rs:
        for i in range(len(p)):
            for k in range(4): pt(p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k / 4, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k / 4, c)
ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
open(os.path.join(AQUI, 'rotas.png'), 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', 2016, 1134, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(im[y * 6048:(y + 1) * 6048]) for y in range(1134)))) + ch(b'IEND', b''))
print('fim %.0fs' % (time.time() - t0))
