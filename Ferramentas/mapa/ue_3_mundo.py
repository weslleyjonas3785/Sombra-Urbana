# -*- coding: utf-8 -*-
"""Passo 4 (dentro da Unreal): terreno, ruas, calcadas, faixas, pontes, pieres, lagos e mar em /Game/Mapa/Mundo."""
import json, math, os, struct, sys, time
from array import array
import unreal
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import malha
PECAS = []; _salvar = malha.salvar
def _anota(M, caminho, *a, **k): PECAS.append(caminho); return _salvar(M, caminho, *a, **k)
malha.salvar = _anota      # ue_4_nivel.py so poe no nivel as pecas desta lista e apaga as da cidade anterior
from malha import Malha
E = unreal.EditorAssetLibrary
D = '/Game/Mapa/Mundo/SM_'
L = json.load(open(os.path.join(AQUI, 'layout.json'), encoding='utf-8'))
MW, MH = L['tam']
OX, OY = MW / 2, MH / 2          # origem da Unreal = centro do mapa
t0 = time.time()
ALT_CALCADA = .05      # a pista fica em .03: sem degrau (o mesmo valor esta em cidade/relevo.py)
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(str(x) for x in a))
MATS = lambda n: E.load_asset('/Game/Mapa/Materiais/' + (n if n.startswith('M_') else 'MI_' + n))

f = open(os.path.join(AQUI, 'terreno.bin'), 'rb')
GW, GH, C, MG = struct.unpack('<IIff', f.read(16))
alt, ter = array('f'), array('f')
alt.frombytes(f.read(4 * GW * GH)); ter.frombytes(f.read(4 * GW * GH))
pesos = bytearray(f.read(4 * GW * GH))
# rios: linhas [x, y, meia largura] do layout (chave 'rios'); a agua e a do mar, no nivel 0
mexidos = set()
for rio in L.get('rios', []):
    for gy in range(max(1, int((min(p[1] for p in rio) - 40 + MG) / C)), min(GH - 1, int((max(p[1] for p in rio) + 40 + MG) / C))):
        for gx in range(max(1, int((min(p[0] for p in rio) - 40 + MG) / C)), min(GW - 1, int((max(p[0] for p in rio) + 40 + MG) / C))):
            x, y = gx * C - MG, gy * C - MG; m = 99
            for a, b in zip(rio, rio[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy))); m = min(m, math.dist((x, y), (a[0] + dx * t, a[1] + dy * t)) - (a[2] + (b[2] - a[2]) * t))
            if m > 9: continue
            i = gy * GW + gx; k = max(0, min(1, m / 9)); fundo = -2.9 * (1 - k) + max(ter[i], 0) * k * k if m > 0 else -2.9
            if fundo < ter[i]: ter[i] = fundo; alt[i] = min(alt[i], fundo); mexidos.add((gx // 96, gy // 96)); pesos[4 * i:4 * i + 4] = bytes((60, 200, 40, 0)) if k < .75 else pesos[4 * i:4 * i + 4]


def altura(x, y, g=alt):
    gx, gy = (x + MG) / C, (y + MG) / C
    ix, iy = max(0, min(GW - 2, int(gx))), max(0, min(GH - 2, int(gy)))
    fx, fy = gx - ix, gy - iy
    i = iy * GW + ix
    return (g[i] * (1 - fx) + g[i + 1] * fx) * (1 - fy) + (g[i + GW] * (1 - fx) + g[i + GW + 1] * fx) * fy


# ------------------------------------------------------------------ terreno em blocos
B = 96
nb = 0
# MAPA_PARTE=ruas pula o terreno (demora ~1 min)
for by in range(0, GH - 1, B) if os.environ.get('MAPA_PARTE') != 'ruas' else ():
    for bx in range(0, GW - 1, B):
        x1, y1 = min(GW - 1, bx + B), min(GH - 1, by + B)
        w, h = x1 - bx + 1, y1 - by + 1
        if w < 2 or h < 2: continue
        if os.environ.get('MAPA_PARTE') == 'rio' and not any(abs(a - bx // B) <= 1 and abs(b - by // B) <= 1 and bx - 2 <= a * 96 + 98 and by - 2 <= b * 96 + 98 for a, b in mexidos): continue
        M = Malha()
        M.mat('M_Terreno')
        for gy in range(by, y1 + 1):
            for gx in range(bx, x1 + 1):
                i = gy * GW + gx
                M.v.append((gx * C - MG - OX, gy * C - MG - OY, ter[i]))
                a, b = ter[i - 1] if gx else ter[i], ter[i + 1] if gx < GW - 1 else ter[i]
                c, d = ter[i - GW] if gy else ter[i], ter[i + GW] if gy < GH - 1 else ter[i]
                M.n.append(malha.norm(((a - b) / (2 * C), (c - d) / (2 * C), 1)))
                M.uv.append((gx * C, gy * C))
                M.cor.append(tuple(v / 255.0 for v in pesos[4 * i:4 * i + 4]))
        for y in range(h - 1):
            for x in range(w - 1):
                i = y * w + x
                # diagonal pelo lado de menor desnivel; sentido horario visto de cima (frente na Unreal)
                p, q, r, s = i, i + 1, i + w, i + w + 1
                if abs(M.v[p][2] - M.v[s][2]) < abs(M.v[q][2] - M.v[r][2]): t = ((p, s, r), (p, q, s))
                else: t = ((p, q, r), (q, s, r))
                for k in t:
                    g = malha.X(malha.V(M.v[k[2]], M.v[k[0]]), malha.V(M.v[k[1]], M.v[k[0]]))
                    M.tri.append(k if g[2] > 0 else (k[0], k[2], k[1])); M.tm.append(0)
        malha.salvar(M, D + 'Terreno_%02d_%02d' % (bx // B, by // B), MATS)
        nb += 1
log('terreno', nb, 'blocos')
if os.environ.get('MAPA_PARTE') == 'rio': raise SystemExit

# ------------------------------------------------------------------ ruas: uniao dos eixos engrossados
PL = unreal.GeometryScript_PolygonList
oo = unreal.GeometryScriptOpenPathOffsetOptions()
oo.join_type = unreal.GeometryScriptPolyOffsetJoinType.ROUND
oo.end_type = unreal.GeometryScriptPathOffsetEndType.ROUND
oo.maximum_steps_per_radian = 5
op = unreal.GeometryScriptPolygonOffsetOptions()
op.join_type = unreal.GeometryScriptPolyOffsetJoinType.ROUND
op.maximum_steps_per_radian = 5


def um(r): return r[0] if isinstance(r, tuple) else r


def engrossar(extra):
    tot = None
    for r in L['ruas']:
        q = um(PL.create_polygons_from_path_offset([unreal.Vector2D(x, y) for x, y in r['p']], oo, r['larg'] + 2 * extra))   # a funcao recebe a largura total
        if tot is None: tot = q
        else: tot = PL.append_polygon_list(tot, q) or tot
    return PL.polygons_union(tot)


pista = engrossar(0)
# arredonda as esquinas (abre e fecha) para o meio-fio fazer curva
pista = um(PL.polygons_offset(um(PL.polygons_offset(pista, op, 3.5)), op, -3.5))
fora = um(PL.polygons_offset(pista, op, L['calcada']))
passeio = PL.polygons_difference(fora, pista)
# abre a calcada na boca das pontes
for p in L['pontes']:
    for (x, y), s in ((p['a'], 1), (p['b'], -1)):
        x0, x1 = sorted((x + s * 16, x + s * 45))
        q = unreal.GeometryScriptSimplePolygon()
        for a, b in ((x0, y - 6.9), (x1, y - 6.9), (x1, y + 6.9), (x0, y + 6.9)): unreal.GeometryScript_SimplePolygon.add_polygon_vertex(q, unreal.Vector2D(a, b))
        passeio = PL.polygons_difference(passeio, PL.create_polygon_list_from_single_polygon(q, []))
log('ruas area %.0f m2, calcadas %.0f m2' % (PL.get_polygon_list_area(pista), PL.get_polygon_list_area(passeio)))

CEL, TIL = 12.0, 252.0
po = unreal.GeometryScriptPrimitiveOptions()
to = unreal.GeometryScriptPolygonsTriangulationOptions()
ME = unreal.GeometryScript_MeshEdits
MQ = unreal.GeometryScript_MeshQueries


def quad(x0, y0, x1, y1):
    q = unreal.GeometryScriptSimplePolygon()
    for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): unreal.GeometryScript_SimplePolygon.add_polygon_vertex(q, unreal.Vector2D(a, b))
    return PL.create_polygon_list_from_single_polygon(q, [])


def aneis(lista):
    for i in range(PL.get_polygon_count(lista)):
        n = um(PL.get_polygon_hole_count(lista, i))
        for h in range(-1, n):
            yield [(v.x, v.y) for v in um(PL.get_polygon_vertices(lista, i, h))]


def recorte(anel, x0, y0, x1, y1):
    """Sutherland-Hodgman para poligono convexo-celula"""
    for eixo, lim, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for i in range(len(anel)):
            a, b = anel[i - 1], anel[i]
            da, db = (a[eixo] - lim) * s, (b[eixo] - lim) * s
            if (da >= 0) != (db >= 0):
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if db >= 0: out.append(b)
        anel = out
        if len(anel) < 3: return []
    return anel


def tapete(lista, dz, mat, nome):
    """triangula a lista de poligonos, picota em celulas e assenta no relevo"""
    dm = unreal.new_object(unreal.DynamicMesh)
    unreal.GeometryScript_Primitives.append_polygon_list_triangulation(dm, po, unreal.Transform(), lista, to)
    vs = MQ.get_all_vertex_positions(dm, False)
    vs = next(k for k in vs if isinstance(k, unreal.GeometryScriptVectorList)) if isinstance(vs, tuple) else vs
    vs = [(v.x, v.y) for v in unreal.GeometryScript_List.convert_vector_list_to_array(vs)]
    ts = MQ.get_all_triangle_indices(dm, False)
    ts = next(k for k in ts if isinstance(k, unreal.GeometryScriptTriangleList)) if isinstance(ts, tuple) else ts
    ts = [(t.x, t.y, t.z) for t in unreal.GeometryScript_List.convert_triangle_list_to_array(ts)]
    log(nome, 'triangulos base', len(ts))
    blocos = {}
    for a, b, c in ts:
        t = [vs[a], vs[b], vs[c]]
        xs, ys = [p[0] for p in t], [p[1] for p in t]
        for iy in range(int(min(ys) // CEL), int(max(ys) // CEL) + 1):
            for ix in range(int(min(xs) // CEL), int(max(xs) // CEL) + 1):
                r = recorte(t, ix * CEL, iy * CEL, (ix + 1) * CEL, (iy + 1) * CEL)
                if len(r) < 3: continue
                ar = sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r)))
                if abs(ar) < 1e-4: continue
                blocos.setdefault((int(ix * CEL // TIL), int(iy * CEL // TIL)), []).append(r)
    ms = {}
    for k, ps in blocos.items():
        M = ms[k] = Malha()
        for r in ps:
            if len(r) == 3: qs = [r]
            else: qs = [[r[0], r[i], r[i + 1]] for i in range(1, len(r) - 1)]
            for q in qs:
                if abs((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1])) < 1e-4: continue
                M.face([(x - OX, y - OY, altura(x, y) + dz) for x, y in q], mat, (0, 0, 1), ns=[(0, 0, 1)] * 3)
    return ms


mr = tapete(pista, .03, 'rua', 'pista')
for k, M in mr.items(): malha.salvar(M, D + 'Rua_%02d_%02d' % k, MATS)
log('pista', len(mr), 'blocos')
mp = tapete(passeio, ALT_CALCADA, 'passeio', 'calcada')
# laterais do meio-fio
for an in aneis(passeio):
    for i in range(len(an)):
        a, b = an[i - 1], an[i]
        d = math.dist(a, b)
        if d < .01: continue
        n = max(1, int(d / 6))
        for j in range(n):
            p = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n)
            q = (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)
            k = (int(p[0] // TIL), int(p[1] // TIL))
            M = mp.setdefault(k, Malha())
            zp, zq = altura(*p) + ALT_CALCADA, altura(*q) + ALT_CALCADA
            # interior do anel fica a esquerda (area > 0) -> fora = direita
            M.face([(p[0] - OX, p[1] - OY, zp), (q[0] - OX, q[1] - OY, zq), (q[0] - OX, q[1] - OY, zq - .8), (p[0] - OX, p[1] - OY, zp - .8)], 'concreto', (q[1] - p[1], p[0] - q[0], 0))
for k, M in mp.items(): malha.salvar(M, D + 'Calcada_%02d_%02d' % k, MATS)
log('calcadas', len(mp), 'blocos')

# ------------------------------------------------------------------ faixas pintadas
grade = {}
for i, r in enumerate(L['ruas']):
    p = r['p']
    for a, b in zip(p, p[1:]):
        for j in range(int(math.dist(a, b) / 4) + 1):
            t = j * 4 / max(.01, math.dist(a, b))
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            grade.setdefault((int(q[0] // 16), int(q[1] // 16)), []).append((q[0], q[1], i, r['larg'] / 2))


def cruza(x, y, i, folga):
    for gx in range(int(x // 16) - 1, int(x // 16) + 2):
        for gy in range(int(y // 16) - 1, int(y // 16) + 2):
            for px, py, k, m in grade.get((gx, gy), ()):
                if k != i and (px - x) ** 2 + (py - y) ** 2 < (m + folga) ** 2: return True
    return False


mf = {}


def tira(x, y, a, desl, comp, larg, mat):
    ca, sa = math.cos(a), math.sin(a)
    q = [(x + ca * u - sa * v, y + sa * u + ca * v) for u, v in ((-comp / 2, desl - larg / 2), (comp / 2, desl - larg / 2), (comp / 2, desl + larg / 2), (-comp / 2, desl + larg / 2))]
    mf.setdefault((int(x // TIL), int(y // TIL)), Malha()).face([(u - OX, v - OY, altura(u, v) + .055) for u, v in q], mat, (0, 0, 1), ns=[(0, 0, 1)] * 4)


nz = 0
for i, r in enumerate(L['ruas']):
    if r['tipo'] == 'acesso': continue
    p, resto, k, antes = r['p'], 0.0, 0, None
    for a, b in zip(p, p[1:]):
        d = math.dist(a, b)
        if d < .01: continue
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        t = resto
        while t < d:
            x, y = a[0] + (b[0] - a[0]) * t / d, a[1] + (b[1] - a[1]) * t / d
            c = cruza(x, y, i, 3.4 if r['tipo'] != 'rotatoria' else 1)
            if not c:
                if r['tipo'] == 'avenida':
                    if k % 3 == 0:
                        for s in (-3.5, 3.5): tira(x, y, ang, s, 2.4, .13, 'faixa_branca')
                elif k % 3 == 0: tira(x, y, ang, 0, 2.2, .13, 'faixa_branca')
            # faixa de pedestres na chegada do cruzamento da avenida
            if antes is not None and antes != c and r['tipo'] in ('avenida', 'rua'):
                s = 1 if c else -1
                nb = int(r['larg'] / 1.0)
                for j in range(nb):
                    v = (j - (nb - 1) / 2) * .98
                    if abs(v) < r['larg'] / 2 - .5: tira(x + math.cos(ang) * s * 1.3, y + math.sin(ang) * s * 1.3, ang, v, 2.4, .5, 'faixa_branca')
                nz += 1
            antes = c
            k += 1
            t += 2.0
        resto = t - d
# linhas continuas da avenida: seguem a curva sem degrau
for i, r in enumerate(L['ruas']):
    if r['tipo'] != 'avenida': continue
    p = [q for j, q in enumerate(r['p']) if j == 0 or math.dist(q, r['p'][j - 1]) > .05]
    dr = [((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)) for a, b in zip(p, p[1:])]
    nv = []
    for j in range(len(p)):
        a, b = dr[max(0, j - 1)], dr[min(len(dr) - 1, j)]
        t = (a[0] + b[0], a[1] + b[1])
        l = math.hypot(*t) or 1
        t = (t[0] / l, t[1] / l)
        e = 1 / max(.5, t[0] * b[0] + t[1] * b[1])
        nv.append((-t[1] * e, t[0] * e))
    for j in range(len(dr)):
        a, b, na, nb2 = p[j], p[j + 1], nv[j], nv[j + 1]
        pt = lambda t, s: (a[0] + na[0] * s + (b[0] + nb2[0] * s - a[0] - na[0] * s) * t, a[1] + na[1] * s + (b[1] + nb2[1] * s - a[1] - na[1] * s) * t)
        n = max(1, int(math.dist(a, b) / 2))
        for u in range(n):
            t0_, t1_ = u / n, (u + 1) / n
            c = pt((t0_ + t1_) / 2, 0)
            if cruza(c[0], c[1], i, 3.4): continue
            for s, m in ((-.17, 'faixa_amarela'), (.17, 'faixa_amarela'), (-6.7, 'faixa_branca'), (6.7, 'faixa_branca')):
                q = [pt(t0_, s - .065), pt(t1_, s - .065), pt(t1_, s + .065), pt(t0_, s + .065)]
                mf.setdefault((int(c[0] // TIL), int(c[1] // TIL)), Malha()).face([(x - OX, y - OY, altura(x, y) + .055) for x, y in q], m, (0, 0, 1), ns=[(0, 0, 1)] * 4)
for k, M in mf.items(): malha.salvar(M, D + 'Faixas_%02d_%02d' % k, MATS, colisao=False)
log('faixas', len(mf), 'blocos', nz, 'faixas de pedestre')

# ------------------------------------------------------------------ pontes
for num, p in enumerate(L['pontes']):
    M = Malha()
    x0, x1, y = p['a'][0] + 24, p['b'][0] - 24, p['a'][1]
    n = int((x1 - x0) / 6)
    p['za'], p['zb'] = altura(x0, y), altura(x1, y)
    z = lambda x: p['za'] + (p['zb'] - p['za']) * (x - x0) / (x1 - x0) + 7.0 * math.sin(math.pi * max(0, min(1, (x - x0) / (x1 - x0)))) ** 1.3 + .035
    P = lambda x, yy, zz: (x - OX, y - OY + yy, zz)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        za, zb = z(a), z(b)
        uv = [(a, -7), (b, -7), (b, 7), (a, 7)]
        M.face([P(a, -7, za), P(b, -7, zb), P(b, 7, zb), P(a, 7, za)], 'rua', (0, 0, 1), uv)
        for s in (-1, 1):
            M.face([P(a, s * 7, za + .18), P(b, s * 7, zb + .18), P(b, s * 9.3, zb + .18), P(a, s * 9.3, za + .18)], 'passeio', (0, 0, 1))
            M.face([P(a, s * 7, za + .18), P(b, s * 7, zb + .18), P(b, s * 7, zb), P(a, s * 7, za)], 'passeio', (0, -s, 0))
            M.face([P(a, s * 9.3, za + 1.15), P(b, s * 9.3, zb + 1.15), P(b, s * 9.3, zb - 1.5), P(a, s * 9.3, za - 1.5)], 'concreto', (0, s, 0))
            M.face([P(a, s * 9.05, za + 1.15), P(b, s * 9.05, zb + 1.15), P(b, s * 9.05, zb), P(a, s * 9.05, za)], 'concreto', (0, -s, 0))
            M.face([P(a, s * 9.05, za + 1.15), P(b, s * 9.05, zb + 1.15), P(b, s * 9.3, zb + 1.15), P(a, s * 9.3, za + 1.15)], 'concreto', (0, 0, 1))
        M.face([P(a, -9.3, za - 1.5), P(b, -9.3, zb - 1.5), P(b, 9.3, zb - 1.5), P(a, 9.3, za - 1.5)], 'concreto', (0, 0, -1))
        for s, m in ((-.17, 'faixa_amarela'), (.17, 'faixa_amarela'), (-6.7, 'faixa_branca'), (6.7, 'faixa_branca')) + (((-3.5, 'faixa_branca'), (3.5, 'faixa_branca')) if i % 2 else ()):
            M.face([P(a, s - .07, za + .025), P(b, s - .07, zb + .025), P(b, s + .07, zb + .025), P(a, s + .07, za + .025)], m, (0, 0, 1))
    for q in range(1, int((x1 - x0) / 34)):          # pilares
        x = x0 + (x1 - x0) * q / int((x1 - x0) / 34)
        if altura(x, y) > 1.5: continue
        for s in (-5.5, 5.5): M.cilindro(x - OX, y - OY + s, -29, 1.3, z(x) + 27.6, 'concreto', 14, tampa=False)
        M.caixa(x - OX, y - OY, z(x) - 3.0, 3.0, 17, 1.6, 'concreto', fundo=True)
    for x in p['torres']:                            # torres laterais, como na imagem
        for s in (-1, 1):
            M.caixa(x - OX, y - OY + s * 13.2, -29, 12, 7.6, z(x) + 30.2, 'concreto', topo='passeio')
            M.caixa(x - OX, y - OY + s * 13.2, z(x) + 1.2, 6.5, 5, 3.4, 'concreto', topo='telhado_metal')
    malha.salvar(M, D + 'Ponte_%d' % num, MATS)
log('pontes')

# ------------------------------------------------------------------ pieres
for num, p in enumerate(L['pieres']):
    (ax, ay), (bx, by), lg = p['a'], p['b'], p['larg']
    M = Malha()
    c, an = math.dist((ax, ay), (bx, by)), math.atan2(by - ay, bx - ax)
    leste = ax > 1000
    zt = 3.9 if leste else 2.4
    cx, cy = (ax + bx) / 2 - OX, (ay + by) / 2 - OY
    mt = 'madeira' if lg < 11 else 'concreto'
    M.caixa(cx, cy, zt - .9, c, lg, .9, 'concreto', an, topo=mt, fundo=True)
    ca, sa = math.cos(an), math.sin(an)
    for i in range(int(c / 12) + 1):
        u = -c / 2 + 1.5 + i * (c - 3) / max(1, int(c / 12))
        for s in (-1, 1):
            v = s * (lg / 2 - .8)
            M.cilindro(cx + u * ca - v * sa, cy + u * sa + v * ca, -29, .5, 28.1 + zt, 'escuro', 8, tampa=False)
            v = s * (lg / 2 - .35)
            if i % 2 == 0: M.cilindro(cx + u * ca - v * sa, cy + u * sa + v * ca, zt, .22, .55, 'escuro', 10)
    malha.salvar(M, D + 'Pier_%02d' % num, MATS)

# ------------------------------------------------------------------ lagos e mar
for num, l in enumerate(L['lagos']):
    M = Malha()
    c, r = l['c'], l['r']
    pt = lambda i: (c[0] - OX + r[0] * 1.12 * math.cos(2 * math.pi * i / 48), c[1] - OY + r[1] * 1.12 * math.sin(2 * math.pi * i / 48), l['z'])
    for i in range(48): M.face([(c[0] - OX, c[1] - OY, l['z']), pt(i), pt(i + 1)], 'M_Mar', (0, 0, 1))
    malha.salvar(M, D + 'Lago_%d' % num, MATS, nanite=False, colisao=False)
M = Malha()
n, T = 24, 500.0
for i in range(-n // 2, n // 2):
    for j in range(-n // 2, n // 2): M.face([(i * T, j * T, 0), ((i + 1) * T, j * T, 0), ((i + 1) * T, (j + 1) * T, 0), (i * T, (j + 1) * T, 0)], 'M_Mar', (0, 0, 1))
# mar aberto ate o horizonte
def anel(M, r0, r1, z, **k):
    for a, b, c, d in ((-r1, -r1, r1, -r0), (-r1, r0, r1, r1), (-r1, -r0, -r0, r0), (r0, -r0, r1, r0)):
        for i in range(8):
            for j in range(8):
                x0, x1, y0, y1 = a + (c - a) * i / 8, a + (c - a) * (i + 1) / 8, b + (d - b) * j / 8, b + (d - b) * (j + 1) / 8
                M.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], k.get('mat', 'M_Mar'), (0, 0, 1), **{q: v for q, v in k.items() if q != 'mat'})
anel(M, 6000, 60000, 0)
malha.salvar(M, D + 'Mar', MATS, nanite=False, colisao=False)
M = Malha()
M.mat('MI_areia')
for i in range(-6, 6):
    for j in range(-6, 6): M.face([(i * 1000, j * 1000, -28.2), ((i + 1) * 1000, j * 1000, -28.2), ((i + 1) * 1000, (j + 1) * 1000, -28.2), (i * 1000, (j + 1) * 1000, -28.2)], 'M_Terreno', (0, 0, 1), cor=(0, 1, 0, 0))
anel(M, 6000, 60000, -28.2, mat='M_Terreno', cor=(0, 1, 0, 0))
M.mats = ['M_Terreno']
M.tm = [0] * len(M.tm)
malha.salvar(M, D + 'FundoDoMar', MATS)
log('mundo ok')
if not os.environ.get('MAPA_PARTE'): json.dump(PECAS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mundo_pecas.json'), 'w'), indent=0); log('pecas', len(PECAS))
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
