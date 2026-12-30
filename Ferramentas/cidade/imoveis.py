# -*- coding: utf-8 -*-
"""CIDADE imoveis (python comum, sem abrir a Unreal; depois de roubo/3_becos.py, 3i_extras.py e de qualquer mudanca em layout.json): escolhe as 30 casas a venda da imobiliaria, os precos, as vagas, os 4 negocios e as oficinas.
Grava roubo/imoveis.json, lido por roubo/3u_casas.py. O jogo salvo guarda o NUMERO da casa (0-9 media, 10-19 alta, 20-29 elite): apagar o arquivo sorteia outros enderecos, sem tirar a casa de quem comprou."""
import collections, json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import relevo as r
L, RO = r.L, os.path.join(os.path.dirname(r.CASAS)); ARQ = os.path.join(RO, 'imoveis.json')
#        portao da garagem (x, y da parede) e porta da frente (x): mapa/malha.py
CASA = dict(casa_2=((4.7, -4.75), -2.52), casa_4=((5.7, -5.55), -2.88), mansao=((7.7, -6.0), -3.6))
BA = {}
for b in L['bairros']: BA[b['id']] = BA[b['nome']] = b
def _fora():      # casas que ja tem outro uso (as 4 antigas, receptadores, casas de roubar): qualquer lista com x e y em roubo/*.json
    s = []
    for n in sorted(os.listdir(RO)):
        if n.endswith('.json') and n != 'imoveis.json':
            d = json.load(open(os.path.join(RO, n), encoding='utf-8')); d = sum((v for v in d.values() if isinstance(v, list)), []) if isinstance(d, dict) else d
            s += [(q['x'], q['y']) for q in d if isinstance(q, dict) and 'x' in q and 'y' in q]
    return s


FORA = _fora()
LOJAS = [(q['x'], q['y']) for q in L['locais'] if q['tipo'] in ('loja', 'posto')]; LOTE = [(q['x'], q['y']) for q in L['locais'] if q.get('tema') == 'loterica']
perto = lambda p, l: min(math.dist((p['x'], p['y']), q) for q in l)


def cabe(e, dono, x, y, meio=2.45, lado=1.05, ate=.75):
    """carro (nariz para a rua) livre de casas, postes, carros e em chao quase plano; devolve a altura do chao"""
    pt = [e.xy(x + i, y + j) for i in (-lado, 0, lado) for j in (-meio, 0, meio)]
    if any(r.predio_em(*q, .1, dono) for q in pt) or any(r.dist_rua(*q) < .2 for q in pt): return None
    if any(math.dist(e.xy(x, y), c[:2]) < 5.5 for c in L['carros']): return None
    for q in L['postes']:
        a, b = e.local(q[0], q[1])
        if abs(a - x) < lado + .4 and abs(b - y) < meio + .4: return None
    z = [r.superficie(*q) for q in pt]; return max(z) if max(z) - min(z) < ate else None


def ficha(p, dois):
    if p['modelo'] not in CASA or perto(p, FORA) < 3 or 'nome' in p: return None
    e = r.Eixo(p); (gx, gy), px = CASA[p['modelo']]; y = gy - .5 - 2.45; z1 = cabe(e, p, gx, y)
    if z1 is None or r.dist_rua(*e.xy(gx, y - 2.45)) > 16: return None
    v = [[*e.xy(gx, y), z1]]
    if dois:
        z2 = cabe(e, p, gx - 3.1, y)
        if z2 is None: return None
        v.append([*e.xy(gx - 3.1, y), z2])
    q = e.xy(px, gy - 2.3)
    if r.dist_rua(*q) < .3: return None
    return dict(x=p['x'], y=p['y'], ang=p['ang'], z=p['z'], tipo=p['modelo'], bairro=BA[p['bairro']]['nome'], porta=[*e.xy(px, gy - .12), p['z'] + 1.5], pe=[*q, r.superficie(*q)], vagas=v)


def escolhe(cands, n, dist):
    """espalha pelos bairros: um de cada vez, sempre o mais longe dos ja escolhidos"""
    g = collections.defaultdict(list); [g[c['bairro']].append(c) for c in cands]; sai = []
    while len(sai) < n and any(g.values()):
        for b in sorted(g):
            l = [c for c in g[b] if all(math.dist((c['x'], c['y']), (q['x'], q['y'])) > dist for q in sai)]
            if l and len(sai) < n: c = max(l, key=lambda c: (min([math.dist((c['x'], c['y']), (q['x'], q['y'])) for q in sai] or [0]), -c['x'])); sai.append(c); g[b].remove(c)
            elif not l: g[b] = []
    return sai


def faz():
    cor = lambda p: BA.get(p.get('bairro'), {}).get('cor'); todos = [p for p in L['predios']]; usadas = set(); saida = []
    for cl, tipos, cores, base, faixa in ((3, ('mansao', 'casa_4'), ('azul', 'amarelo'), 1200000, .25), (1, ('casa_2', 'casa_4'), ('amarelo',), 320000, .22), (2, ('casa_4', 'casa_2'), ('azul',), 650000, .2)):
        c = [(f, t) for t in tipos for p in todos if p['modelo'] == t and cor(p) in cores and (p['x'], p['y']) not in usadas for f in [ficha(p, cl == 3)] if f]; s = []
        for t in tipos:
            for d in (60, 35, 18):
                if len(s) < 10: s += escolhe([f for f, k in c if k == t and all(math.dist((f['x'], f['y']), (q['x'], q['y'])) > d for q in s)], 10 - len(s), d)
        assert len(s) == 10, (cl, len(s), collections.Counter(k for _, k in c))
        n = [1 / (1 + perto(f, LOJAS) / 120) + 1 / (1 + perto(f, LOTE) / 200) for f in s]; m, amp = sum(n) / 10, max(abs(q - sum(n) / 10) for q in n) or 1
        for f, q in zip(s, n): f['classe'] = cl; f['preco'] = int(round(base * (1 + faixa * (q - m) / amp) / 5000) * 5000); usadas.add((f['x'], f['y']))
        saida += s
    saida.sort(key=lambda f: f['classe']); vistos = set()
    for i, f in enumerate(saida): f['n'] = i; f['rotulo'] = '' if (f['classe'], f['bairro']) in vistos else f['bairro']; vistos.add((f['classe'], f['bairro']))
    # negocios: totem na frente do lugar; lava-jato: lote vazio de frente para a rua
    def frente(q, lados):
        e = r.Eixo(q); w, d = L['tam_predios'][q['tipo']]
        for f in (1.3, 1.8, 2.4, .9, 3.0):
            for x in lados:
                y = -d / 2 - f; k = e.xy(x, y)
                if r.dist_rua(*k) > .35 and not r.predio_em(*k, .3, q) and all(math.dist(k, c[:2]) > 1.4 for c in L['postes']) and all(math.dist(k, c[:2]) > 3 for c in L['carros']): return dict(x=k[0], y=k[1], z=r.superficie(*k), ang=q['ang'])
        raise AssertionError('sem lugar para o totem: ' + q['nome'])
    ac = lambda n: [q for q in L['locais'] if q['nome'] == n]; of = ac('OFICINA')
    ng = [None, frente(ac('LANCHONETE')[0], (5.4, -5.4, 4.4, -4.4)), frente(ac('POSTO DE GASOLINA')[0], (9, -9, 7, -7, 11, -11)), frente(of[0], (5.4, 4.4, 6.2))]; ofs = [frente(q, (-5.4, -4.4, -6.2)) for q in of]
    melhor = None; ocupa = [f['vagas'][0] for f in saida]
    for rua in L['ruas']:
        for a, b in zip(rua['p'], rua['p'][1:]):
            t = math.dist(a, b)
            if t < 3: continue
            ux, uy = (b[0] - a[0]) / t, (b[1] - a[1]) / t; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            for s in (-1, 1):
                nx, ny = -uy * s, ux * s; f = rua['larg'] / 2 + L['calcada'] + 4.2; x, y = mx + nx * f, my + ny * f; ang = math.atan2(ny, nx) - math.pi / 2; e = r.Eixo(dict(x=x, y=y, ang=ang))
                pt = [e.xy(i, j) for i in (-5, -2.5, 0, 2.5, 5) for j in (-3.9, 0, 4)]
                if any(r.predio_em(*q, 1.5) for q in pt) or any(r.dist_rua(*q) < L['calcada'] - .3 for q in pt) or any(math.dist((x, y), q[:2]) < 9 for q in L['carros'] + ocupa): continue
                z = [r.superficie(*q) for q in pt]
                if max(z) - min(z) > .5 or min(z) < 1.5: continue
                nota = min(math.dist((x, y), q) for q in LOJAS) + 14 * sum(math.dist((x, y), q[:2]) < 6.5 for q in L['arvores'] + L['pedras'])
                if nota < 30: nota += 30      # nao cola na porta de uma loja
                if melhor is None or nota < melhor[0]: melhor = (nota, x, y, max(z), ang)
    assert melhor, 'sem lote para o lava-jato'; _, x, y, z, ang = melhor; e = r.Eixo(dict(x=x, y=y, ang=ang)); k = e.xy(5.6, -3.4); lava = dict(x=x, y=y, z=z, ang=ang); ng[0] = dict(x=k[0], y=k[1], z=r.superficie(*k), ang=ang)
    return dict(casas=saida, negocios=ng, oficinas=ofs, lavajato=lava)


if __name__ == '__main__':
    if os.path.exists(ARQ) and '-novo' not in sys.argv: print('imoveis.json ja existe (use -novo para sortear outros enderecos)'); D = json.load(open(ARQ, encoding='utf-8'))
    else: D = faz(); json.dump(D, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for c in (1, 2, 3): l = [f for f in D['casas'] if f['classe'] == c]; print('classe', c, len(l), dict(collections.Counter(f['bairro'] + ' ' + f['tipo'] for f in l)), 'precos', min(f['preco'] for f in l), max(f['preco'] for f in l), 'media', sum(f['preco'] for f in l) // len(l))
    print('lava-jato', [round(D['lavajato'][k], 1) for k in 'xyz'], 'loja mais perto', round(min(math.dist((D['lavajato']['x'], D['lavajato']['y']), q) for q in LOJAS))); print('negocios', [(round(q['x']), round(q['y'])) for q in D['negocios']], 'oficinas', [(round(q['x']), round(q['y'])) for q in D['oficinas']])