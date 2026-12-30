# -*- coding: utf-8 -*-
"""CIDADE 8a (Python comum: sons/ambiente/Scripts/python.exe cidade/8_semaforos_plano.py): escolhe os cruzamentos com semaforo e, para cada rota de carro, onde ela para.
Le mapa/layout.json e cidade/rotas.json; grava cidade/semaforos.json e semaforos.png (para conferir)."""
import collections, json, math, os
from PIL import Image, ImageDraw
A = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(A + '/../mapa/layout.json', encoding='utf-8')); RT = json.load(open(A + '/rotas.json'))['carros']
SEP = 45.0                       # distancia minima entre dois cruzamentos com semaforo (m)
ruas = [r for r in L['ruas'] if r['tipo'] in ('avenida', 'rua')]
S = [(a, b, i) for i, r in enumerate(ruas) for a, b in zip(r['p'], r['p'][1:])]


def perto_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-9, dx * dx + dy * dy))); return math.dist(p, (a[0] + dx * t, a[1] + dy * t))


def cruza(a, b, c, d):
    r = (b[0] - a[0], b[1] - a[1]); s = (d[0] - c[0], d[1] - c[1]); k = r[0] * s[1] - r[1] * s[0]
    if abs(k) < 1e-9: return None
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / k; u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / k
    return (a[0] + r[0] * t, a[1] + r[1] * t) if -.02 <= t <= 1.02 and -.02 <= u <= 1.02 else None


cand = []
for i, (a, b, ra) in enumerate(S):
    for c, d, rb in S[i + 1:]:
        if rb == ra or max(a[0], b[0]) < min(c[0], d[0]) - 1 or max(c[0], d[0]) < min(a[0], b[0]) - 1: continue
        p = cruza(a, b, c, d)
        if p: cand.append((p, ra, rb))
    for rb, r in enumerate(ruas):          # ponta de uma rua que encosta no meio de outra
        if rb == ra: continue
        for e in (r['p'][0], r['p'][-1]):
            if perto_seg(e, a, b) < ruas[ra]['larg'] / 2 + 1.5: cand.append((tuple(e), ra, rb))


def bracos(p, R):
    """direcoes (graus) das ruas que saem do cruzamento, medidas a 16 m do centro, e a largura de cada uma"""
    out = []
    for r in ruas:
        for a, b in zip(r['p'], r['p'][1:]):
            da, db = math.dist(a, p), math.dist(b, p)
            if (da - R) * (db - R) < 0:
                t = (R - da) / (db - da); q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); g = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
                if all(abs((g - h + 180) % 360 - 180) > 28 for h, _ in out): out.append((g, r['larg']))
    return out


C = []
for p, ra, rb in sorted(cand, key=lambda q: -(ruas[q[1]]['larg'] + ruas[q[2]]['larg'])):
    if ruas[ra]['larg'] + ruas[rb]['larg'] < 21.5: continue          # pelo menos uma avenida
    if any(math.dist(p, o['c']) < r_['r'] + 26 for o in () for r_ in ()): continue
    if any(math.dist(p, q['c']) < q['r'] + 24 for q in L['rotatorias']): continue
    if any(math.dist(p, c['p']) < SEP for c in C): continue
    b = bracos(p, 18.0)
    if len(b) < 3: continue
    # dois grupos: o eixo da rua mais larga e o resto
    e = max(b, key=lambda x: x[1])[0]; g = [0 if min(abs((x - e + 180) % 360 - 180), abs((x - e) % 360 - 180)) < 40 else 1 for x, _ in b]
    if len(set(g)) < 2: continue
    C.append(dict(p=p, bracos=[dict(g=x, larg=w, grupo=k) for (x, w), k in zip(b, g)]))
# onde cada rota entra em cada cruzamento: ultimo ponto antes da faixa
n = collections.Counter()
for i, c in enumerate(C): c['paradas'] = []
for j, r in enumerate(RT):
    for i, c in enumerate(C):
        p = c['p']; dentro = [math.dist(q, p) < 13.5 for q in r]
        for k in range(len(r)):
            if dentro[k] and not dentro[k - 1]:
                q = r[k - 1]; g = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); b = min(c['bracos'], key=lambda b: abs((b['g'] - g + 180) % 360 - 180)); d = abs((b['g'] - g + 180) % 360 - 180)
                if d > 45: n['longe do braco'] += 1; continue
                n['ok'] += 1; c['paradas'].append(dict(rota=j, x=q[0], y=q[1], grupo=b['grupo'], braco=c['bracos'].index(b)))
C = [c for c in C if c['paradas']]
json.dump(C, open(A + '/semaforos.json', 'w')); print('cruzamentos', len(cand), 'com semaforo', len(C), 'bracos', collections.Counter(len(c['bracos']) for c in C), 'paradas', sum(len(c['paradas']) for c in C), dict(n), 'rotas com semaforo', len({q['rota'] for c in C for q in c['paradas']}), 'de', len(RT))
ini = (710, 132); print('ate 170 m do inicio', sum(math.dist(c['p'], ini) < 170 for c in C))
im = Image.new('RGB', (2016, 1100), (25, 30, 35)); dr = ImageDraw.Draw(im)
for r in ruas: dr.line([tuple(q) for q in r['p']], fill=(120, 120, 120), width=int(r['larg'] / 2))
for c in C:
    x, y = c['p']; dr.ellipse((x - 7, y - 7, x + 7, y + 7), outline=(255, 220, 0), width=2)
    for b in c['bracos']: dr.line((x, y, x + 16 * math.cos(math.radians(b['g'])), y + 16 * math.sin(math.radians(b['g']))), fill=((255, 60, 60), (60, 255, 90))[b['grupo']], width=3)
    for q in c['paradas']: dr.ellipse((q['x'] - 1.5, q['y'] - 1.5, q['x'] + 1.5, q['y'] + 1.5), fill=(90, 180, 255))
im.save(A + '/semaforos.png')
