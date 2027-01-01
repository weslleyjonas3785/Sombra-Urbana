# -*- coding: utf-8 -*-
"""ROUBO vida33 (Python comum): calcula onde a vida da cidade acontece e grava vida33.json. Quem poe no mapa e 3v_vida.py; quem comanda no jogo e vida.bp.
lojas   = frente, porta e balcao de cada loja (cliente entra, compra e sai)      vagas = onde um carro do transito encosta perto de uma loja
portas  = casa (t 0) ou trabalho (t 1): de onde se sai de manha e para onde se volta a tarde
racha   = rotas fechadas boas para corrida"""
import json, math, os, sys
A = os.path.dirname(os.path.abspath(__file__)); F = os.path.dirname(A); sys.path.insert(0, os.path.join(F, 'mapa')); import escala
L = json.load(open(F + '/mapa/layout.json', encoding='utf-8')); R = json.load(open(F + '/cidade/rotas.json', encoding='utf-8')); T = L['tam_predios']
PORTA = dict(casa_1=(-2.16, -6.25), casa_2=(-2.52, -6.25), casa_3=(-1.8, -7.25), casa_4=(-2.88, -7.05), mansao=(-3.6, -7.5))
TRAB = ('predio_1', 'predio_2', 'predio_3', 'galpao_1', 'galpao_2', 'sobrado', 'fabrica', 'hotel', 'hospital', 'concessionaria')
MOVE = {'casas': 0, 'nobre': 0, 'centro': 1, 'misto': 1, 'industria': 2, 'porto': 2, 'petroleo': 2, 'praia': 3}      # 0 casas  1 comercio  2 trabalho  3 orla


def mundo(o, x, y): c, s = math.cos(o['ang']), math.sin(o['ang']); return o['x'] + x * c - y * s, o['y'] + x * s + y * c


def perto(rotas, p, teto=1e9):
    """(distancia, rota, quanto da rota ja passou, ponto, direcao)"""
    b = None
    for i, q in enumerate(rotas):
        ac = 0.0
        for u, v in zip(q, q[1:]):
            d = math.dist(u[:2], v[:2]); lim = b[0] if b else teto
            if d > 1e-3 and math.dist(u[:2], p) < lim + d:
                t = max(0, min(1, ((p[0] - u[0]) * (v[0] - u[0]) + (p[1] - u[1]) * (v[1] - u[1])) / d / d)); w = (u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1])); e = math.dist(w, p)
                if e < lim: b = (e, i, ac + t * d, w, ((v[0] - u[0]) / d, (v[1] - u[1]) / d))
            ac += d
    return b


def beira(p):       # quanto o ponto esta para dentro da pista (m)
    m = -1e9
    for r in L['ruas']:
        for u, v in zip(r['p'], r['p'][1:]):
            d = math.dist(u[:2], v[:2])
            if d < 1e-3: continue
            t = max(0, min(1, ((p[0] - u[0]) * (v[0] - u[0]) + (p[1] - u[1]) * (v[1] - u[1])) / d / d)); m = max(m, r['larg'] / 2 - math.dist((u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1])), p))
    return m


def main():
    S = dict(bairros=[(b['nome'], MOVE.get(b['tipo'], 0)) for b in L['bairros']], lojas=[], vagas=[], portas=[], racha=[]); nao = {}
    for i, l in enumerate(L['locais']):
        if l['tipo'] != 'loja' or l['tema'] == 'loterica': continue
        P = lambda x, y: mundo(l, *escala.ida(l, x, y)); fr = P(0, -7.6); r = perto(R['pedestres'], fr, 12)
        if not r: print('sem calcada', l['nome'], l['bairro']); continue
        k = len(S['lojas']); S['lojas'].append(dict(local=i, nome=l['nome'], tema=l['tema'], bairro=l['bairro'], pts=[(*fr, l['z'] + .1), (*P(0, -4.3), l['z'] + .12), (*P(.55, .75), l['z'] + .12)], olha=(*P(.55, 3.7), l['z'] + .12)))
        c = perto(R['carros'], fr, 24)
        if not c: nao['longe'] = nao.get('longe', 0) + 1; continue
        e, ir, d, w, u = c; dr = (-u[1], u[0]); lado = (fr[0] - w[0]) * dr[0] + (fr[1] - w[1]) * dr[1]; folga = beira((w[0] + dr[0] * 1.9, w[1] + dr[1] * 1.9)); livre = all(math.dist(w, (q[0], q[1])) > 8 for q in L['carros'])
        m = 'lado' if lado < 0 else 'estreita' if folga < .9 else 'ocupada' if not livre else ''
        if m: nao[m] = nao.get(m, 0) + 1; continue
        S['vagas'].append(dict(loja=k, rota=ir, d=d, p=(*w, l['z'])))
    for p in [*L['predios'], *(q for q in L['locais'] if q['tipo'] in TRAB)]:
        tp = p['tipo']
        if tp in PORTA: (x, y), t = PORTA[tp], 0
        elif tp in TRAB: x, y, t = 0, -T[tp][1] / 2, int(tp != 'sobrado')
        else: continue
        x, y = escala.ida(p, x, y); a, b = mundo(p, x, y - .45), mundo(p, x, y - 2.2); r = perto(R['pedestres'], b, 16)
        if r: S['portas'].append(dict(p=(*a, p['z'] + .1), c=(*b, p['z'] + .1), t=t))
    for i, q in enumerate(R['carros']):
        c = sum(math.dist(a[:2], b[:2]) for a, b in zip(q, q[1:])); fecha = math.dist(q[0][:2], q[-1][:2])
        if not (700 < c < 2600 and fecha < 15): continue
        pts, ac, k = [], 0, 0
        for a, b in zip(q, q[1:]):
            d = math.dist(a[:2], b[:2])
            while d > 0 and k * 6 <= ac + d: t = (k * 6 - ac) / d; pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))); k += 1
            ac += d
        g = [abs((math.atan2(z[1] - y[1], z[0] - y[0]) - math.atan2(y[1] - x[1], y[0] - x[0]) + math.pi) % (2 * math.pi) - math.pi) for x, y, z in zip(pts, pts[1:], pts[2:])]
        S['racha'].append(dict(rota=i, comp=round(c), pior=round(max(g), 2), fechadas=sum(v > .9 for v in g), meio=[round(sum(v) / len(pts)) for v in zip(*pts)], ini=[round(v) for v in pts[0]]))
    S['racha'].sort(key=lambda r: (r['fechadas'], r['pior'])); print('sem vaga', nao); return S


if __name__ == '__main__':
    S = main(); json.dump(S, open(A + '/vida33.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print({k: len(v) for k, v in S.items()}); print('casas', sum(p['t'] == 0 for p in S['portas']), 'trabalho', sum(p['t'] for p in S['portas']))
    for r in S['racha'][:16]: print(r)
    print(sorted(S['lojas'][v['loja']]['nome'] for v in S['vagas']))
