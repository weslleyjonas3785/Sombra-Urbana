# -*- coding: utf-8 -*-
"""Passo 2 (python com numpy+cv2: Ferramentas/sons/ambiente): desenha mapa_original.png, a imagem da tela M e do minimapa, com a mesma geometria do mundo.
Costa, mar, lagos, pracas e pieres sao da imagem do usuario; quarteiroes, ruas, calcadas, pontes e construcoes saem de layout.json (mesma conta de mapa/ue_3_mundo.py: uniao dos eixos,
esquinas arredondadas com 3,5 m e calcada de 2,5 m). A imagem cobre exatamente os 2016 x 1134 m do mapa: pixel = metros * 3200 / 2016.
Uso: python desenha.py <mapa_novo_2.png>          python desenha.py <mapa_novo_2.png> prova  -> tambem confere pontos de rua e de calcada na imagem pronta"""
import json, math, os, random, sys, numpy as np, cv2
A = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(A, 'layout.json'), encoding='utf-8')); random.seed(5); np.random.seed(5)
VJ = os.path.join(os.path.dirname(A), 'cidade', 'verde.json'); VE = json.load(open(VJ, encoding='utf-8')) if os.path.exists(VJ) else dict(casas=[], arvores=[], caminhos=[])      # cidade/12_verde.py
L['predios'] += VE['casas']; L['arvores'] += VE['arvores']
for p in L['predios'] + L['locais'] + L['desmanches']:      # tamanho de cada um; a loja cresce para o fundo
    if p.get('f', 1.0) != 1.0 and p['tipo'] == 'loja': e = 5.5 * (p['f'] - 1); p['x'] -= e * math.sin(p['ang']); p['y'] += e * math.cos(p['ang'])
def tam(p): w, d = L['tam_predios'][p['tipo']]; return w * p.get('f', 1.0), d * p.get('f', 1.0)
GARAGEM = dict(casa_2=4.7, casa_4=5.7, mansao=7.7); PORTA = dict(casa_1=-2.16, casa_2=-2.52, casa_3=-1.8, casa_4=-2.88, mansao=-3.6)      # meio em x (cidade/10_calcada.py)
LG, AL = 3200, 1800; K = LG / L['tam'][0]; SS = 2; KS = K * SS      # as mascaras sao feitas no dobro do tamanho
PISTA, PASSEIO, MEIO = (76, 77, 82), (164, 162, 156), (196, 194, 188)
orig = cv2.imdecode(np.fromfile(sys.argv[1], np.uint8), 1)[:, :, ::-1]; base = cv2.resize(orig, (LG, AL), interpolation=cv2.INTER_CUBIC).astype(np.float32)
pt = lambda p, k=KS: np.int32(np.round((np.array(p, np.float64) * k - (.5 if k == K else .5)) * 16))


def linha(m, p, larg, k=KS): cv2.polylines(m, [pt(p, k)], False, 255, max(1, round(larg * k)), cv2.LINE_8, 4)
def dist(m): return cv2.distanceTransform(m, cv2.DIST_L2, 5) / KS      # metros ate o zero mais perto


def geometria():
    """(pista, calcada) em mascaras 0/255 no dobro do tamanho"""
    p = np.zeros((AL * SS, LG * SS), np.uint8)
    for r in L['ruas']: linha(p, r['p'], r['larg'])
    aberta = np.uint8(dist(255 - p) >= 3.5) * 255                     # 0 = pista engordada 3,5 m
    p = np.uint8(dist(255 - aberta) > 3.5) * 255                      # e emagrecida de volta
    fora = np.uint8(dist(255 - p) < L['calcada']) * 255; c = cv2.subtract(fora, p)
    for q in L['pontes']:
        (ax, y), (bx, _) = q['a'], q['b']
        for x, s in ((ax, 1), (bx, -1)): x0, x1 = sorted((x + s * 16, x + s * 45)); cv2.rectangle(c, (round(x0 * KS), round((y - 6.9) * KS)), (round(x1 * KS), round((y + 6.9) * KS)), 0, -1)
        x0, x1 = ax + 24, bx - 24; cv2.rectangle(c, (round(x0 * KS), round((y - 9.3) * KS)), (round(x1 * KS) - 1, round((y + 9.3) * KS) - 1), 255, -1); cv2.rectangle(p, (round(x0 * KS), round((y - 7) * KS)), (round(x1 * KS) - 1, round((y + 7) * KS) - 1), 255, -1)
    return p, cv2.subtract(c, p)


def menor(m): return cv2.resize(m, (LG, AL), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
def poe(im, cor, m): return im * (1 - m) + np.float32(cor) * m


pista, calc = geometria()
# ---- quarteiroes: chao novo onde ha rua ou bairro; fora disso fica o desenho do usuario
u = np.zeros((AL, LG), np.uint8)
for b in L['bairros']: cv2.fillPoly(u, [pt(b['pol'], K)], 255, cv2.LINE_8, 4)
for r in L['ruas']: linha(u, r['p'], r['larg'] + 2 * L['calcada'] + 17, K)
cx = lambda p, w, d: [(p['x'] + a * math.cos(p['ang']) - b * math.sin(p['ang']), p['y'] + a * math.sin(p['ang']) + b * math.cos(p['ang'])) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
for p in L['predios'] + L['locais'] + L['desmanches']: w, d = tam(p); cv2.fillPoly(u, [pt(cx(p, w + 8, d + 8), K)], 255, cv2.LINE_8, 4)
def elipse(m, c, r, v): cv2.ellipse(m, (round(c[0] * K), round(c[1] * K)), (round(r[0] * K), round(r[1] * K)), 0, 0, 360, v, -1)
elipse(u, L['lagos'][0]['c'], [q * 1.16 for q in L['lagos'][0]['r']], 0); elipse(u, L['lagos'][1]['c'], (65 * 1.26, 46 * 1.26), 0)
for r in L['rotatorias']: elipse(u, r['c'], [q - 9.5 for q in r['raios']], 0)
tri = [(1318, 364), (1362, 330), (1379, 334), (1405, 350), (1429, 374), (1446, 398), (1372, 402), (1354, 391), (1330, 375)]; cv2.fillPoly(u, [pt([(x * 1.26, y * 1.26) for x, y in tri], K)], 0, cv2.LINE_8, 4)
o = orig.astype(np.int16); mar = np.uint8((o[..., 0] <= 66) & (o[..., 0] <= o[..., 2] * .74)) * 255; mar = cv2.morphologyEx(mar, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); nc, rot, est, _ = cv2.connectedComponentsWithStats(mar); mar = np.uint8(np.isin(rot, [i for i in range(1, nc) if est[i, 4] > mar.size * .01])) * 255; mar = cv2.resize(mar, (LG, AL), interpolation=cv2.INTER_NEAREST)      # so o mar de verdade: janela escura nao conta
u[(cv2.distanceTransform(255 - mar, cv2.DIST_L2, 5) < 5 * K) & (cv2.resize(cv2.max(pista, calc), (LG, AL)) == 0)] = 0
u = cv2.GaussianBlur(u, (0, 0), 2.5).astype(np.float32)[..., None] / 255
# grama: remendos da grama do proprio desenho
hsv = cv2.cvtColor(orig, cv2.COLOR_RGB2HSV); vd = np.uint8((hsv[..., 0] > 26) & (hsv[..., 0] < 52) & (hsv[..., 1] > 70) & (hsv[..., 2] > 62) & (hsv[..., 2] < 135)) * 255; vd = cv2.boxFilter(vd.astype(np.float32), -1, (11, 11)) > 215; vd[:8] = vd[-8:] = False; vd[:, :8] = vd[:, -8:] = False
ys, xs = np.nonzero(vd); g = np.zeros((AL, LG, 3), np.float32); pe = np.full((AL, LG, 1), 1e-3, np.float32); g += np.float32((88, 98, 52)) * 1e-3
R = 9; jan = np.exp(-((np.mgrid[-R:R + 1, -R:R + 1] ** 2).sum(0)) / 34.0).astype(np.float32)[..., None]
alta = cv2.resize(orig, (LG, AL), interpolation=cv2.INTER_CUBIC).astype(np.float32)
for y in range(R, AL - R, 8):
    for x in range(R, LG - R, 8):
        if u[y, x, 0] < .02 and u[min(AL - 1, y + 8), min(LG - 1, x + 8), 0] < .02: continue
        k = random.randrange(len(ys)); a, b = min(AL - R - 1, max(R, ys[k] * 2)), min(LG - R - 1, max(R, xs[k] * 2))
        for _ in range(30):      # remendo so de grama: nada de agua, telhado ou parede dentro dele
            q_ = alta[a - R:a + R + 1, b - R:b + R + 1]
            if (q_[..., 2] < q_[..., 1] + 4).all(): break
            k = random.randrange(len(ys)); a, b = min(AL - R - 1, max(R, ys[k] * 2)), min(LG - R - 1, max(R, xs[k] * 2))
        g[y - R:y + R + 1, x - R:x + R + 1] += alta[a - R:a + R + 1, b - R:b + R + 1] * jan; pe[y - R:y + R + 1, x - R:x + R + 1] += jan
im = base * (1 - u) + g / pe * u
# ---- lotes, arvores e construcoes
def forma(im, pts, cor, k=K):
    m = np.zeros((AL, LG), np.uint8); x0, y0 = [max(0, int(min(q[i] for q in pts) * K) - 3) for i in (0, 1)]; x1, y1 = int(max(q[0] for q in pts) * K) + 4, int(max(q[1] for q in pts) * K) + 4
    s = np.zeros(((y1 - y0) * 4, (x1 - x0) * 4), np.uint8); cv2.fillPoly(s, [np.int32((np.array(pts) * K - (x0, y0)) * 4)], 255); s = cv2.resize(s, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    v = im[y0:y1, x0:x1]; s = s[:v.shape[0], :v.shape[1]]
    if len(cor) == 4: s = s * cor[3]
    im[y0:y1, x0:x1] = v * (1 - s) + np.float32(cor[:3]) * s
TIPO = {b['id']: b['tipo'] for b in L['bairros']}; CASAS = ('casa_1', 'casa_2', 'casa_3', 'casa_4', 'mansao')
tudo = sorted(L['predios'] + L['locais'] + L['desmanches'], key=lambda p: p['y'])
co, de = L['condominio'], L['delegacia']; casas_c = [dict(tipo='casa_2', x=co['x'] + 12 + 17 * (k % 4), y=co['y'] + (14.5 if k < 4 else -14.5), ang=0 if k < 4 else math.pi) for k in range(8)]
sys.path.insert(0, os.path.join(os.path.dirname(A), 'roubo')); import condo35      # V35: os outros condominios
tudo = [p for p in tudo if not any(condo35.dentro(p['x'] + a * math.cos(p['ang']) - b * math.sin(p['ang']), p['y'] + a * math.sin(p['ang']) + b * math.cos(p['ang']), 1) for a in (-7, 0, 7) for b in (-5, 0, 5))]; casas_c += [dict(tipo='casa_2', x=x, y=y, ang=a) for c in condo35.SITIOS for x, y, a in condo35.casas(c)]
def entrada(q, x, l_, d):      # caminho da porta e entrada da garagem, da casa ate a calcada
    t = 0.0
    while t < 16:
        a, b = q(x, -d / 2 - t); i, j = int(b * KS), int(a * KS)
        if not (0 <= i < AL * SS and 0 <= j < LG * SS): return
        if calc[i, j] or pista[i, j]: forma(im, [q(x - l_, -d / 2 - t - .5), q(x + l_, -d / 2 - t - .5), q(x + l_, -d / 2 + 1), q(x - l_, -d / 2 + 1)], (176, 172, 162, .95)); return
        t += .4
lote = lambda x, y, w, d: [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
for p in tudo:
    w, d = tam(p); c = p['tipo'] in CASAS; forma(im, cx(p, w + (2.5 if c else 5), d + (2.5 if c else 5)), (150, 146, 134, .55 if c else .8))
    if c: q = lambda x, y: (p['x'] + x * math.cos(p['ang']) - y * math.sin(p['ang']), p['y'] + x * math.sin(p['ang']) + y * math.cos(p['ang'])); k_ = p.get('f', 1.0); [entrada(q, x * k_, l_ * k_, d) for x, l_ in ((PORTA[p['tipo']], .9), (GARAGEM.get(p['tipo']), 1.7)) if x is not None]
forma(im, lote(co['x'] + 37, co['y'], 74, 46), (104, 112, 74)); forma(im, lote(co['x'] + 34, co['y'], 79, 8), PISTA); forma(im, lote(de['x'], de['y'] + 1, 44, 26), (112, 112, 114))
for c in condo35.SITIOS: forma(im, condo35.ret(c, 0, 74, -23, 23), (104, 112, 74)); forma(im, condo35.ret(c, -5.5, 73.5, -4, 4), PISTA)
for c in VE['caminhos'][1:]:      # o anel do lago ja esta no desenho do usuario
    q_ = np.zeros((AL * SS, LG * SS), np.uint8); linha(q_, c['p'], c['larg']); im = poe(im, (176, 172, 162), menor(q_))
m = np.zeros((AL, LG), np.uint8)
def arvore(x, y, t, e):
    r = (2.9 if t in (0, 1) else 2.4 if t == 2 else 2.6 if t == 3 else 1.3) * e; i, j = x * K, y * K; q = int(r * K * 1.7) + 3
    x0, y0 = int(i) - q, int(j) - q; v = im[max(0, y0):y0 + 2 * q, max(0, x0):x0 + 2 * q]
    if not v.size or min(x0, y0) < 0: return
    yy, xx = np.mgrid[0:v.shape[0], 0:v.shape[1]].astype(np.float32); an = np.arctan2(yy + y0 - j, xx + x0 - i); fr = random.random() * 6; bo = r * K * (1 + .16 * np.sin(5 * an + fr) + .1 * np.sin(9 * an - fr)); dd = np.hypot(xx + x0 - i, yy + y0 - j)
    so = np.clip(bo * 1.02 - np.hypot(xx + x0 - i - r * K * .45, yy + y0 - j - r * K * .45), 0, 1)[..., None] * .45; v[:] = v * (1 - so) + np.float32((22, 28, 16)) * so
    mm = np.clip(bo - dd, 0, 1)[..., None]; lu = np.clip(.72 - .42 * ((xx + x0 - i) + (yy + y0 - j)) / (r * K * 1.6), .35, 1.25)[..., None] + np.float32(np.random.rand(*dd.shape)[..., None] * .25 - .12); v[:] = v * (1 - mm) + np.float32((66, 92, 34)) * lu * mm
for x, y, z, t, e in L['arvores']:
    if u[min(AL - 1, int(y * K)), min(LG - 1, int(x * K)), 0] > .5: arvore(x, y, t, e)
for x in range(6): arvore(co['x'] + 6 + 12.5 * x, co['y'] - 5.5, 4, 1); arvore(co['x'] + 6 + 12.5 * x, co['y'] + 5.5, 4, 1)
mc, mp = menor(calc), menor(pista); bo = menor(cv2.morphologyEx(cv2.max(pista, calc), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)))
im = poe(im, PASSEIO, np.clip(mc + mp, 0, 1)); im = poe(im, MEIO, menor(cv2.bitwise_and(cv2.dilate(pista, np.ones((3, 3), np.uint8)), calc)) * .8); im = poe(im, PISTA, mp)
# faixas: tracejado no meio das avenidas
fx = np.zeros((AL * SS, LG * SS), np.uint8)
def corre(p, i, larg):
    ac = 0.0
    for a, b in zip(p, p[1:]):
        d = math.dist(a, b); n = max(1, int(d / .5))
        for k in range(n):
            t = k / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            if (ac + d * t) % 9 < 4.5 and not any(j != i and math.dist((x, y), q) < h + 5 for j, h, q in gr.get((int(x // 20), int(y // 20)), ())): cv2.circle(fx, (round(x * KS), round(y * KS)), 1, 255, -1)
        ac += d
gr = {}
for i, r in enumerate(L['ruas']):
    for a, b in zip(r['p'], r['p'][1:]):
        n = max(1, int(math.dist(a, b) / 3))
        for k in range(n):
            q = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1): gr.setdefault((int(q[0] // 20) + dx, int(q[1] // 20) + dy), []).append((i, r['larg'] / 2, q))
for i, r in enumerate(L['ruas']):
    if r['tipo'] in ('avenida', 'rotatoria') or r['larg'] > 10: corre(r['p'], i, r['larg'])
for q in L['pontes']: corre([(q['a'][0] + 34, q['a'][1]), (q['b'][0] - 34, q['b'][1])], -1, 14)
im = poe(im, (196, 194, 188), menor(fx) * .8)
def construcao(p):
    w, d = tam(p); x, y, ca, sa = p['x'], p['y'], math.cos(p['ang']), math.sin(p['ang']); q = lambda a, b: (x + a * ca - b * sa, y + a * sa + b * ca); r = random.Random(int(x * 7 + y)); c = p['tipo'] in CASAS; s = 1.6 if c else 3.2
    b4 = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; forma(im, [(q(*k)[0] + s, q(*k)[1] + s) for k in b4], (20, 22, 18, .5))
    if p['tipo'].startswith('tanque'):
        n = [(x + w / 2 * math.cos(k / 5), y + w / 2 * math.sin(k / 5)) for k in range(32)]; forma(im, n, (206, 208, 212)); forma(im, [((a - x) * .8 + x - .6, (b - y) * .8 + y - .6) for a, b in n], (238, 239, 241)); return
    luz = lambda nx, ny: 1.0 - .2 * ((nx * ca - ny * sa) + (nx * sa + ny * ca)) / 1.41
    if c:
        cor = np.float32(((214, 98, 58), (205, 88, 52), (196, 92, 64), (222, 108, 66))[r.randrange(4)]); h = min(w, d) / 2 * .92; e, f = (w / 2 - h, 0) if w >= d else (0, d / 2 - h); u1, u2 = (-e, -f), (e, f)
        for pts, nn in (([b4[0], b4[1], u2 if w >= d else u1, u1], (0, -1)), ([b4[1], b4[2], u2, u2 if w >= d else u1], (1, 0)), ([b4[2], b4[3], u1 if w >= d else u2, u2], (0, 1)), ([b4[3], b4[0], u1, u1 if w >= d else u2], (-1, 0))): forma(im, [q(*k) for k in pts], tuple(np.clip(cor * luz(*nn), 0, 255)))
        return
    if p['tipo'] == 'conteineres':
        for k in range(4): z = -d / 2 + 1.2 + k * 2.6; forma(im, [q(-w / 2, z), q(w / 2, z), q(w / 2, z + 2.2), q(-w / 2, z + 2.2)], ((196, 74, 56), (70, 110, 150), (190, 128, 60), (120, 124, 128))[(k + r.randrange(4)) % 4])
        return
    forma(im, [q(*k) for k in b4], (186, 190, 198)); forma(im, [q(a * .92, b * .92) for a, b in b4], (226, 229, 234)); a, b = r.choice((-1, 1)) * w * .2, r.choice((-1, 1)) * d * .14
    forma(im, [q(a + i * w * .16 + .8, b + j * d * .2 + .8) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (120, 124, 132, .7)); forma(im, [q(a + i * w * .16, b + j * d * .2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (206, 210, 218))
for p in casas_c + tudo: construcao(p)
for dx, w in ((11.5, 21), (-13.0, 18)): construcao(dict(tipo='sobrado', x=de['x'] + dx, y=de['y'] - 5.4, ang=math.pi))
# ---- bairro murado das mansoes (cidade/mansoes.py): por cima da praca
sys.path.insert(0, os.path.join(os.path.dirname(A), 'cidade')); import mansoes as N
q = lambda x, y: (N.C[0] + x, N.C[1] + y); el = lambda f: [q(f * N.A * math.cos(k * math.pi / 60), f * N.B * math.sin(k * math.pi / 60)) for k in range(120)]
ret = lambda a, b, c, d: [q(a, c), q(b, c), q(b, d), q(a, d)]; forma(im, el(1.02), (236, 232, 224)); forma(im, el(.985), (96, 122, 58)); forma(im, ret(-4, 4, -52, -4), PISTA); forma(im, ret(-45, 45, -4, 4), PISTA); forma(im, [q(10.5 * math.cos(k / 6), 10.5 * math.sin(k / 6)) for k in range(38)], PISTA); forma(im, [q(3.6 * math.cos(k / 6), 3.6 * math.sin(k / 6)) for k in range(38)], (96, 190, 214))
for m_ in N.MAN:
    g_ = lambda a, b, c, d: [q(*N.gira(m_, x, y)) for x, y in ((a, c), (b, c), (b, d), (a, d))]; forma(im, g_(1.4, 15.4, -17, -7), (176, 172, 162)); forma(im, g_(-14, 14, -7, 7), (206, 210, 218)); forma(im, g_(-14, 5, -5, 6.5), (238, 239, 241)); forma(im, g_(-7.3, 7.3, 9.8, 17.4), (190, 164, 128)); forma(im, g_(-6, 6, 11.1, 16.1), (60, 176, 214))
for x, y in N.PALMAS: arvore(*q(x, y), 4, 1.6)
im = np.clip(im, 0, 255).astype(np.uint8); cv2.imencode('.png', im[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 7])[1].tofile(os.path.join(A, 'mapa_original.png')); print('mapa_original.png', im.shape)
if 'prova' in sys.argv:
    # pontos tirados do layout por conta propria (sem as mascaras acima), na mesma conta de hud.bp: u = (x + OX) / LX
    segs = [(a, b, r['larg'] / 2) for r in L['ruas'] for a, b in zip(r['p'], r['p'][1:])]
    def beira(x, y):
        m = 99.0
        for a, b, l in segs:
            if min(a[0], b[0]) - 40 > x or max(a[0], b[0]) + 40 < x or min(a[1], b[1]) - 40 > y or max(a[1], b[1]) + 40 < y: continue
            dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / max(1e-6, dx * dx + dy * dy))); m = min(m, math.hypot(x - a[0] - dx * t, y - a[1] - dy * t) - l)
        return m
    cor = lambda x, y: im[min(AL - 1, int(y / L['tam'][1] * AL)), min(LG - 1, int(x / L['tam'][0] * LG))].astype(int)
    escuro = lambda c: c.max() < 125 and c.max() - c.min() < 30; claro = lambda c: 135 < c.min() and c.max() - c.min() < 40; branco = lambda c: c.min() > 125 and c.max() - c.min() < 30
    n = dict(rua=[0, 0], calcada=[0, 0], fora=[0, 0]); rnd = random.Random(9); viu = esq = erros = 0; guarda = []
    while min(n['rua'][1], n['calcada'][1], n['fora'][1]) < 4000 and viu < 400000:
        viu += 1; a, b, l = rnd.choice(segs); t = rnd.random(); lado = rnd.choice((-1, 1)); h = math.dist(a, b) or 1; o = rnd.uniform(0, l + 7) * lado; x, y = a[0] + (b[0] - a[0]) * t - (b[1] - a[1]) / h * o, a[1] + (b[1] - a[1]) * t + (b[0] - a[0]) / h * o; v = beira(x, y)
        if any(q['a'][0] - 5 < x < q['b'][0] + 5 and abs(y - q['a'][1]) < 14 for q in L['pontes']): continue
        q = 'rua' if v < -.6 else 'calcada' if .7 < v < 1.8 else 'fora' if 3.6 < v < 6.5 else None
        if not q or n[q][1] >= 4000: continue
        c = cor(x, y); n[q][1] += 1; ok = bool(escuro(c) or branco(c)) if q == 'rua' else bool(claro(c)) if q == 'calcada' else abs(c - PISTA).max() >= 4; n[q][0] += ok; guarda.append((q, round(x, 2), round(y, 2), ok))
        if not ok: esq += q == 'calcada' and any(beira(x + 7 * math.cos(k * .785), y + 7 * math.sin(k * .785)) < 0 and beira(x - 7 * math.cos(k * .785 + e), y - 7 * math.sin(k * .785 + e)) < 0 for k in range(8) for e in (-.785, 0, .785, 1.571, -1.571)); erros += 1
    print('pontos fora do esperado', erros, 'dos quais em esquina arredondada (la o mundo tambem e pista)', esq)
    print('PROVA', {k: '%d de %d (%.1f%%)' % (*v, 100 * v[0] / v[1]) for k, v in n.items()})
    json.dump([g[:3] for q in ('rua', 'calcada') for g in [k for k in guarda if k[0] == q and k[3]][:200]], open(os.path.join(A, 'pontos_prova.json'), 'w'))      # testes: mapa20b confere os mesmos pontos no mundo
    u = cv2.resize(orig, (1600, 900)); v = cv2.resize(im, (1600, 900), interpolation=cv2.INTER_AREA); cv2.imencode('.png', np.hstack([u, np.full((900, 12, 3), 255, np.uint8), v])[:, :, ::-1])[1].tofile(os.path.join(os.path.dirname(A), 'compara.png'))
