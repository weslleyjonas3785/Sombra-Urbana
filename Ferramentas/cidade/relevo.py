# -*- coding: utf-8 -*-
"""CIDADE relevo: contas do mapa sem abrir a Unreal (python comum serve). Usado por 9_luxo.py e 10_calcada.py.
Tudo sai de layout.json + terreno.bin; quando o mapa for refeito basta trocar esses dois arquivos (MAPA_DADOS = pasta deles)."""
import collections, json, math, os, struct, sys
from array import array
AQUI = os.path.dirname(os.path.abspath(__file__)); DADOS = os.environ.get('MAPA_DADOS') or os.path.join(os.path.dirname(AQUI), 'mapa'); CASAS = os.environ.get('MAPA_CASAS') or os.path.join(os.path.dirname(AQUI), 'roubo', 'casas.json')
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'mapa')); import escala
ALT_RUA, ALT_CALCADA = .03, .05      # iguais aos de mapa/ue_3_mundo.py
L = json.load(open(os.path.join(DADOS, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; CALC = L['calcada']
with open(os.path.join(DADOS, 'terreno.bin'), 'rb') as f:
    GW, GH, C, MG = struct.unpack('<IIff', f.read(16)); alt, ter = array('f'), array('f'); alt.frombytes(f.read(4 * GW * GH)); ter.frombytes(f.read(4 * GW * GH))
for rio in L.get('rios', []):      # o mesmo leito que ue_3_mundo.py cava
    for gy in range(max(1, int((min(p[1] for p in rio) - 40 + MG) / C)), min(GH - 1, int((max(p[1] for p in rio) + 40 + MG) / C))):
        for gx in range(max(1, int((min(p[0] for p in rio) - 40 + MG) / C)), min(GW - 1, int((max(p[0] for p in rio) + 40 + MG) / C))):
            x, y = gx * C - MG, gy * C - MG; m = 99
            for a, b in zip(rio, rio[1:]): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy))); m = min(m, math.dist((x, y), (a[0] + dx * t, a[1] + dy * t)) - (a[2] + (b[2] - a[2]) * t))
            if m > 9: continue
            i = gy * GW + gx; k = max(0, min(1, m / 9)); fundo = -2.9 * (1 - k) + max(ter[i], 0) * k * k if m > 0 else -2.9
            if fundo < ter[i]: ter[i] = fundo; alt[i] = min(alt[i], fundo)


def altura(x, y, g=ter):
    gx, gy = (x + MG) / C, (y + MG) / C; ix, iy = max(0, min(GW - 2, int(gx))), max(0, min(GH - 2, int(gy))); fx, fy = gx - ix, gy - iy; i = iy * GW + ix
    return (g[i] * (1 - fx) + g[i + 1] * fx) * (1 - fy) + (g[i + GW] * (1 - fx) + g[i + GW + 1] * fx) * fy


_ruas = collections.defaultdict(list); CEL = 24.0
for r in L['ruas']:
    for a, b in zip(r['p'], r['p'][1:]):
        f = r['larg'] / 2 + 30
        for i in range(int((min(a[0], b[0]) - f) // CEL), int((max(a[0], b[0]) + f) // CEL) + 1):
            for j in range(int((min(a[1], b[1]) - f) // CEL), int((max(a[1], b[1]) + f) // CEL) + 1): _ruas[i, j].append((a, b, r['larg'] / 2))


def dist_rua(x, y):
    """metros ate a beira da pista mais perto (negativo = em cima dela); 30 = longe"""
    m = 30.0
    for a, b, l in _ruas.get((int(x // CEL), int(y // CEL)), ()):
        dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / max(1e-6, dx * dx + dy * dy))); m = min(m, math.hypot(x - a[0] - dx * t, y - a[1] - dy * t) - l)
    return m


def superficie(x, y):
    """altura do que se pisa: pista, calcada ou terreno"""
    d = dist_rua(x, y); return altura(x, y, alt) + ALT_RUA if d < 0 else altura(x, y, alt) + ALT_CALCADA if d < CALC else altura(x, y)


class Eixo:
    """eixo de um predio: x = largura, y = para o fundo (frente em -y), nas medidas da planta: xy() e local() contam o tamanho de cada um (escala.py)"""
    def __init__(s, p): s.p = p; s.ca, s.sa = math.cos(p['ang']), math.sin(p['ang'])
    def xy(s, x, y): x, y = escala.ida(s.p, x, y); return s.p['x'] + x * s.ca - y * s.sa, s.p['y'] + x * s.sa + y * s.ca
    def local(s, x, y): dx, dy = x - s.p['x'], y - s.p['y']; return escala.vinda(s.p, dx * s.ca + dy * s.sa, -dx * s.sa + dy * s.ca)


CASA_ROUBO = json.load(open(CASAS, encoding='utf-8')) if os.path.exists(CASAS) else []; _cr = {(round(c['x']), round(c['y'])) for c in CASA_ROUBO}
TODOS = L['predios'] + L['locais'] + [c for c in CASA_ROUBO if c.get('condo')]
for p in TODOS: p['modelo'] = 'casa_nossa' if (round(p['x']), round(p['y'])) in _cr or p.get('tema') == 'casa' else p.get('tipo', 'casa_2')
_pr = collections.defaultdict(list)
for p in TODOS: _pr[int(p['x'] // 40), int(p['y'] // 40)].append(p)


def predio_em(x, y, folga=0.0, menos=None):
    """predio cuja planta (tam_predios) contem o ponto, com folga em volta"""
    for i in range(int(x // 40) - 1, int(x // 40) + 2):
        for j in range(int(y // 40) - 1, int(y // 40) + 2):
            for p in _pr.get((i, j), ()):
                if p is menos: continue
                w, d = L['tam_predios'].get(p.get('tipo'), (14, 10)); u, v = Eixo(p).local(x, y)
                if abs(u) < w / 2 + folga and abs(v) < d / 2 + folga: return p
    return None