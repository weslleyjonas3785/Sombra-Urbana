# -*- coding: utf-8 -*-
"""CIDADE 12 (python comum): planeja o preenchimento das areas verdes vazias (Centro, lago leste e quarteiroes do leste), como na imagem do usuario.
Le cidade/vazio.json (11_vazio.py) e grava cidade/verde.json; depois: ue_12_verde.py -Editor, 7_arvores.py, mapa/desenha.py e ue_5b_mapa.py. Camada separada: nao muda layout.json."""
import json, math, os, random, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import relevo as r
rnd = random.Random(21); D = json.load(open(AQUI + '/vazio.json', encoding='utf-8')); P = D['passo']; N = D['nomes']; TAM = r.L['tam_predios']; LAGO = r.L['lagos'][1]; CX, CY = LAGO['c']
G = {(x, y): N[k] for x, y, k, z in D['pts']}; X0 = sorted({x % P for x, _ in G if x < 1200})[0], sorted({x % P for x, _ in G if x > 1200})[0]; Y0 = sorted({y % P for x, y in G if x < 1200})[0], sorted({y % P for x, y in G if x > 1200})[0]
def chao(x, y):
    """nome do que ha no ponto da grade mais perto"""
    k = x > 1200; return G.get((round((x - X0[k]) / P) * P + X0[k], round((y - Y0[k]) / P) * P + Y0[k]), 'fora')
verde = lambda x, y: chao(x, y).startswith('Terreno') and not chao(x, y).startswith('Terreno Frente')
lago = lambda x, y, f=1.0: math.hypot((x - CX) / (LAGO['r'][0] * f), (y - CY) / (LAGO['r'][1] * f))
dentro = lambda x, y, pol: sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(pol, pol[1:] + pol[:1])) % 2 == 1
# ---- quarteiroes a preencher (pontos no meio deles); o resto da cidade nao e tocado
ZONAS = dict(centro=(577, 340, 782, 500), centro_leste=(792, 385, 912, 500), costa_centro=(912, 385, 1000, 500), lago=(1477, 552, 1716, 765), leste_1=(1730, 520, 1782, 742), leste_2=(1786, 520, 1845, 742), leste_3=(1848, 520, 1975, 745))
zona = lambda x, y: next((n for n, (a, b, c, d) in ZONAS.items() if a < x < c and b < y < d), None)
# ---- caminhos: linhas de pontos, largura
def elipse(a, b, n=120): return [(CX + a * math.cos(2 * math.pi * k / n), CY + b * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
AN = (72.0, 55.0); caminhos = [dict(p=elipse(*AN), larg=5.0, fecha=True)]
def liga(x, y, dx, dy, limite=90):
    """reta do anel ate a calcada; None se passa por construcao"""
    p = [(x, y)]; t = 0.0
    while t < limite:
        t += 1; q = (x + dx * t, y + dy * t); p.append(q)
        if r.dist_rua(*q) < r.CALC + .1: return p
        if r.predio_em(*q, 2.4) or any(not chao(q[0] + a, q[1] + b).startswith(('Terreno', 'Calcada')) for a in (-2, 2) for b in (-2, 2)): return None
    return None
raios = []
for k in range(120):
    a = 2 * math.pi * k / 120; x, y = CX + AN[0] * math.cos(a), CY + AN[1] * math.sin(a)
    for dx, dy in ((math.cos(a), math.sin(a)),):
        p = liga(x, y, dx, dy)
        if p: raios.append((len(p), a, p))
usados = []
for alvo in (0, .25, .5, .75):      # uma entrada para cada lado
    c = [q for q in raios if abs((q[1] / (2 * math.pi) - alvo + .5) % 1 - .5) < .11 and all(abs((q[1] - o + math.pi) % (2 * math.pi) - math.pi) > .5 for o in usados)]
    if c: m = min(c); usados.append(m[1]); caminhos.append(dict(p=m[2], larg=3.2))
print('entradas do lago', len(usados), [round(math.degrees(a)) for a in usados])
# praca do Centro: caminho em roda no miolo do quarteirao e duas saidas
PC = (700.0, 440.0)
def meio_livre(cx, cy, R): return all(verde(cx + R * k / 4 * math.cos(a * .5), cy + R * k / 4 * math.sin(a * .5)) and not r.predio_em(cx + R * k / 4 * math.cos(a * .5), cy + R * k / 4 * math.sin(a * .5), 2) for k in range(5) for a in range(13))
ops = [(R, -math.dist((x, y), (690, 425)), x, y) for x in range(640, 760, 4) for y in range(390, 480, 4) for R in (22, 18, 14) if meio_livre(x, y, R)]
if ops:
    R, _, x, y = max(ops); PC = (x, y, R - 4.0); caminhos.append(dict(p=[(x + PC[2] * math.cos(k * math.pi / 30), y + PC[2] * math.sin(k * math.pi / 30)) for k in range(61)], larg=3.2, fecha=True)); s = []
    for k in range(72):
        a = k * math.pi / 36; p = liga(x + PC[2] * math.cos(a), y + PC[2] * math.sin(a), math.cos(a), math.sin(a), 110)
        if p: s.append((len(p), a, p))
    us = []
    for q in sorted(s):
        if all(abs((q[1] - o + math.pi) % (2 * math.pi) - math.pi) > 1.4 for o in us): us.append(q[1]); caminhos.append(dict(p=q[2], larg=3.0))
    print('praca do Centro', PC, 'saidas', [round(math.degrees(a)) for a in us])
CP = [(q, c['larg'] / 2) for c in caminhos for q in c['p']]
perto_cam = lambda x, y: min(math.dist((x, y), q) - l for q, l in CP)
# ---- casas: de frente para a rua, na mesma linha das vizinhas
TIPOS = dict(centro=['sobrado', 'casa_2', 'casa_4', 'casa_1', 'casa_3'], lago=['casa_2', 'casa_4', 'casa_1', 'casa_3', 'mansao']); casas = []; cont = {}
BAI = lambda x, y: next((b['id'] for b in r.L['bairros'] if dentro(x, y, b['pol'])), None)
def cantos(p, fx=0.0, fy=0.0): w, d = TAM[p['tipo']]; e = r.Eixo(p); return [e.xy(a * (w / 2 + fx), b * (d / 2 + fy)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def proibido(p):
    """dentro de rotatoria, ou na beira do mar (agua a menos de 60 m atras da casa)"""
    x, y = p['x'], p['y']; s, c = math.sin(p['ang']), math.cos(p['ang'])
    return any(math.dist((x, y), q['c']) < q['r'] for q in r.L['rotatorias']) or (x > 1200 and x < 1505 and y > 735) or any(chao(x - s * k, y + c * k) in ('-', 'fora') for k in range(6, 61, 3) if zona(x, y) == 'leste_3')
def cabe(p, vao):
    if proibido(p): return False
    w, d = TAM[p['tipo']]; e = r.Eixo(p); i = -w / 2 - 2
    while i <= w / 2 + 2:
        j = -d / 2 - 1.5
        while j <= d / 2 + 3:
            q = e.xy(i, j)
            if not verde(*q) or r.dist_rua(*q) < r.CALC + .6 or perto_cam(*q) < 1.2 or r.predio_em(*q, vao if abs(i) > w / 2 else 1.5): return False
            j += 1.5
        i += 1.5
    for o in casas:
        if math.dist((o['x'], o['y']), (p['x'], p['y'])) < 34 and (any(abs(u) < TAM[o['tipo']][0] / 2 + vao and abs(v) < TAM[o['tipo']][1] / 2 + vao for u, v in (r.Eixo(o).local(*c) for c in cantos(p) + [(p['x'], p['y'])])) or any(abs(u) < w / 2 + vao and abs(v) < d / 2 + vao for u, v in (e.local(*c) for c in cantos(o)))): return False
    zs = [r.altura(*q) for q in cantos(p, .5, 1.5)]; return max(zs) - min(zs) < .7
for ru in r.L['ruas']:
    for a, b in zip(ru['p'], ru['p'][1:]):
        c = math.dist(a, b)
        if c < .5: continue
        for t in range(int(c / 2) + 1):
            for lado in (-1, 1):
                t_ = min(1, t * 2 / c); mx, my = a[0] + (b[0] - a[0]) * t_, a[1] + (b[1] - a[1]) * t_; nx, ny = -(b[1] - a[1]) / c * lado, (b[0] - a[0]) / c * lado; z = zona(mx + nx * 14, my + ny * 14)
                if not z: continue
                ang = math.atan2(-nx, ny)      # o fundo (+y da casa) aponta para longe da rua
                for tp in rnd.sample(TIPOS['centro' if 'centro' in z else 'lago'], 3):
                    w, d = TAM[tp]; rec = ru['larg'] / 2 + r.CALC + 4.0 + d / 2; p = dict(tipo=tp, x=mx + nx * rec, y=my + ny * rec, ang=ang)
                    if cabe(p, 3.5 if 'centro' in z else 5.0): p.update(cor=rnd.randrange(6), bairro=BAI(p['x'], p['y']), z=round(max(r.altura(*q) for q in cantos(p)), 3), zona=z); casas.append(p); cont[z] = cont.get(z, 0) + 1; break
print('casas', len(casas), cont)
# ---- bancos e postes ao longo dos caminhos
bancos, postes = [], []
for c in caminhos:
    ac = 0; q0 = c['p'][0]; n = 0
    for a, b in zip(c['p'], c['p'][1:]):
        ac += math.dist(a, b)
        if ac < 11: continue
        ac = 0; n += 1; an = math.atan2(b[1] - a[1], b[0] - a[0]); l = c['larg'] / 2 + .8
        for lado in ((1, -1) if c['larg'] > 4 else (1,)):
            x, y = b[0] - math.sin(an) * l * lado, b[1] + math.cos(an) * l * lado
            if not verde(x, y) or r.dist_rua(x, y) < r.CALC + 2 or perto_cam(x, y) < .5: continue
            if (n + (lado < 0)) % 2: postes.append((x, y, round(r.altura(x, y), 3), an + (math.pi if lado > 0 else 0) + math.pi))      # a luminaria (-y do modelo) fica sobre o caminho
            else: bancos.append((x, y, round(r.altura(x, y), 3), an + (0 if lado > 0 else math.pi)))      # encosto (+y) para fora
# ---- arvores: tipos da cidade, sem encostar em nada; moita nao, para nao virar esconderijo perto do banco
VELHAS = [(a[1], a[2]) for a in D['arv']]; arv = []; cel = {}
for q in VELHAS: cel.setdefault((int(q[0] // 8), int(q[1] // 8)), []).append(q)
def longe(x, y, m): return all(math.dist((x, y), q) >= m for i in (-1, 0, 1) for j in (-1, 0, 1) for q in cel.get((int(x // 8) + i, int(y // 8) + j), ()))
def longe_casa(x, y, m): return all(max(abs(u) - TAM[o['tipo']][0] / 2, abs(v) - TAM[o['tipo']][1] / 2) > m and not (abs(u) < 9 and -TAM[o['tipo']][1] / 2 - 8 < v < 0) for o in casas if math.dist((o['x'], o['y']), (x, y)) < 30 for u, v in [r.Eixo(o).local(x, y)])
for z, (a, b, c, d) in ZONAS.items():
    for _ in range(int((c - a) * (d - b) * .55)):
        x, y = rnd.uniform(a, c), rnd.uniform(b, d); parque = z == 'lago' and lago(x, y) < 2.6; praca = z == 'centro' and len(PC) > 2 and math.dist((x, y), PC[:2]) < PC[2] + 14; m = 5.2 if parque or praca else 7.0
        if r.dist_rua(x, y) < r.CALC + 2.2 or not verde(x, y) or (z == 'lago' and lago(x, y) < 1.18) or perto_cam(x, y) < 2.4 or not longe(x, y, m) or r.predio_em(x, y, 4.2) or not longe_casa(x, y, 4.2): continue
        if any(not chao(x + i, y + j).startswith(('Terreno', 'Calcada')) for i in (-3, 0, 3) for j in (-3, 0, 3)) or any(math.dist((x, y), q[:2]) < 3 for q in bancos + postes): continue
        arv.append((round(x, 2), round(y, 2), round(r.altura(x, y) - .1, 3), rnd.choice((0, 1)), round(rnd.uniform(.8, 1.2), 2))); cel.setdefault((int(x // 8), int(y // 8)), []).append((x, y))
print('arvores', len(arv), 'bancos', len(bancos), 'postes', len(postes), 'caminhos', [round(sum(math.dist(p, q) for p, q in zip(c['p'], c['p'][1:]))) for c in caminhos])
json.dump(dict(casas=casas, arvores=arv, bancos=bancos, postes=postes, caminhos=caminhos, praca=PC), open(AQUI + '/verde.json', 'w', encoding='utf-8'), ensure_ascii=False)