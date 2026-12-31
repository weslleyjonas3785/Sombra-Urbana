# -*- coding: utf-8 -*-
"""MODELOS 5 (Python do ambiente de sons, fora da Unreal): recorta as portas dos carros.
Rodar: Ferramentas/sons/ambiente/Scripts/python.exe Ferramentas/modelos/5_portas.py [nome,nome]
Entrada: pronto/<carro>.glb (e original/, para os modelos que ja trazem a porta separada: NOS). Saida: portas/<carro>.json, lido por ue_5_portas.py.
LINHA: contorno de cada porta visto de lado, (x, altura) em metros, frente = +x. F = da frente, T = de tras. OCOS: carros sem nada por dentro ganham forro, piso, painel e bancos."""
import importlib.util, json, math, os, sys
import numpy as np, trimesh
from scipy.spatial import cKDTree
AQUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); S = AQUI + '/portas/'; os.makedirs(S, exist_ok=True)
_e = importlib.util.spec_from_file_location('preparar', AQUI + '/1_preparar.py'); PR = importlib.util.module_from_spec(_e); _e.loader.exec_module(PR)
LINHA = dict(
    sedan2010=dict(F=[(-.20, .29), (-.225, 1.0), (-.25, 1.46), (.1, 1.44), (.35, 1.375), (.7, 1.20), (1.02, 1.02), (1.05, .76), (1.0, .29)],
                   T=[(-.20, .29), (-.8, .31), (-.92, .38), (-1.0, .53), (-1.2, .73), (-1.33, .87), (-1.35, .94), (-1.23, 1.14), (-1.13, 1.35), (-.8, 1.425), (-.25, 1.46), (-.225, 1.0)]),
    mazda3=dict(F=[(-.16, .28), (-.20, .95), (-.27, 1.375), (.0, 1.35), (.25, 1.26), (.55, 1.12), (.84, .955), (.87, .8), (.87, .28)],
                T=[(-.16, .28), (-.86, .28), (-.90, .45), (-.98, .62), (-1.1, .73), (-1.22, .95), (-1.26, 1.09), (-1.2, 1.23), (-1.0, 1.32), (-.7, 1.37), (-.27, 1.375), (-.20, .95)]),
    sedan83=dict(F=[(-.17, .28), (-.19, 1.32), (.25, 1.315), (.36, 1.28), (.72, 1.06), (.94, .90), (.97, .84), (.98, .28)],
                 T=[(-.17, .28), (-.84, .28), (-.87, .42), (-.95, .55), (-1.05, .66), (-1.07, .89), (-.92, 1.32), (-.19, 1.32)]),
    jipe_g=dict(F=[(-.11, .50), (-.11, 1.80), (.50, 1.80), (.58, 1.70), (.79, 1.32), (.86, 1.22), (.88, .50)],
                T=[(-.11, .50), (-.76, .50), (-.98, .83), (-.98, 1.80), (-.11, 1.80)]),
    picape_jp=dict(F=[(.14, .42), (.14, 1.505), (.60, 1.505), (.71, 1.46), (1.06, 1.10), (1.09, 1.0), (1.10, .7), (1.07, .42)],
                   T=[(.14, .42), (-.72, .42), (-.70, 1.08), (-.62, 1.10), (-.51, 1.46), (-.47, 1.505), (.14, 1.505)]),
    ranger=dict(F=[(.08, .52), (.05, 1.80), (.45, 1.79), (.75, 1.70), (1.05, 1.52), (1.22, 1.37), (1.20, .9), (1.12, .52)],
                T=[(.08, .52), (-.80, .52), (-.88, .8), (-.90, 1.36), (-.82, 1.79), (.05, 1.80)]),
    van=dict(F=[(1.06, .30), (1.04, .38), (1.02, .5), (.99, .87), (.965, .92), (.95, 1.5), (.935, 1.845), (1.0, 1.845), (1.3, 1.82), (1.43, 1.79), (1.5, 1.76), (1.6, 1.66), (1.8, 1.46), (1.85, 1.40), (1.875, 1.27), (1.875, .76), (1.83, .73), (1.75, .66), (1.7, .55), (1.65, .45), (1.63, .30)]),
    # viaturas: so as quatro portas, sem porta-malas
    pol_crown=dict(F=[(-.22, .29), (-.24, .97), (-.33, 1.42), (.0, 1.415), (.26, 1.37), (.5, 1.21), (.84, .975), (.87, .9), (.90, .7), (.90, .45), (.88, .29)],
                   T=[(-.22, .29), (-.92, .29), (-.93, .40), (-.98, .53), (-1.08, .65), (-1.2, .77), (-1.25, .90), (-1.25, .99), (-1.17, 1.16), (-1.02, 1.395), (-.9, 1.41), (-.33, 1.42), (-.24, .97)]),
    pol_charger=dict(F=[(-.26, .29), (-.23, .6), (-.23, .8), (-.26, .97), (-.35, 1.38), (.1, 1.38), (.28, 1.35), (.42, 1.28), (.65, 1.1), (.86, .95), (.89, .85), (.91, .6), (.89, .29)],
                     T=[(-.26, .29), (-.97, .30), (-.98, .45), (-1.04, .6), (-1.1, .7), (-1.22, .79), (-1.26, .97), (-1.28, 1.17), (-1.22, 1.25), (-1.1, 1.30), (-.8, 1.36), (-.35, 1.38), (-.26, .97), (-.23, .8), (-.23, .6)]))
LINHA['pol_ranger'] = LINHA['ranger']
# esportivos (V31): duas portas, sem porta-malas recortado
LINHA.update(luxo_laranja=dict(F=[(-.50, .20), (-.52, .88), (-.45, 1.04), (-.10, 1.075), (.28, 1.02), (.55, .86), (.76, .77), (.77, .5), (.76, .20)]),
             luxo_azul=dict(F=[(-.26, .25), (-.50, .70), (-.55, .86), (-.60, 1.08), (-.30, 1.15), (0, 1.17), (.40, 1.11), (.65, .97), (.80, .86), (.81, .25)]),
             luxo_jdm=dict(F=[(-.42, .32), (-.55, .42), (-.60, .60), (-.61, .92), (-.50, 1.24), (-.20, 1.275), (.10, 1.24), (.35, 1.10), (.63, .90), (.73, .75), (.74, .50), (.68, .32), (.50, .29)]))
PLACA = r'licen[sc]e.*rear|rear.*licen[sc]e|plate.*(rear|back)|(rear|back).*plate'
NOS = ('sedan80s', 'japones86', 'picape78')          # a porta ja vem separada no arquivo original
OCOS = ('mazda3', 'jipe_g', 'ranger', 'pol_ranger', 'luxo_laranja', 'luxo_azul')
# porta-malas. R = contorno visto de tras (z, altura); tipo: cima levanta, baixo e a tampa da cacamba, duas sao as portas da van (R = metade direita)
# xf = ate onde vai a tampa no sentido da frente; casca = so a lataria de fora (sedas); fim = fundo do compartimento; tampa = parede no fundo; forro = precisa de forro por dentro
_sed = lambda b, m, y0, y1, w: [(-b, y0), (b, y0), (m, y1), (w, y1 + .10), (w, 1.4), (-w, 1.4), (-w, y1 + .10), (-m, y1)]
MALA = dict(
    sedan2010=dict(tipo='cima', ang=62, R=_sed(.40, .54, .705, .90, .60), xf=-1.83, casca=1, forro=1),
    mazda3=dict(tipo='cima', ang=62, R=_sed(.43, .54, .685, .86, .60), xf=-1.85, casca=1, forro=1),
    sedan83=dict(tipo='cima', ang=62, R=_sed(.38, .40, .625, .80, .62), xf=-1.79, casca=1, forro=1),
    jipe_g=dict(tipo='cima', ang=82, R=[(-.64, .62), (.64, .62), (.62, 1.3), (.58, 1.86), (-.58, 1.86), (-.62, 1.3)], xf=-1.80, fim=-1.28, forro=1),
    picape_jp=dict(tipo='baixo', ang=88, R=[(-.655, .625), (.655, .625), (.655, 1.2), (-.655, 1.2)], xf=-2.24),
    ranger=dict(tipo='baixo', ang=88, R=[(-.74, .83), (.74, .83), (.72, 1.345), (-.72, 1.345)], xf=-2.50, fim=-1.15, tampa=1, forro=1),
    van=dict(tipo='duas', ang=105, R=[(0, .44), (.64, .44), (.67, .65), (.67, 1.2), (.60, 2.07), (0, 2.07)], xf=-1.90))
FUNDO = .13          # ate onde a porta vai para dentro (m)
VIDRO = lambda n: any(k in n for k in ('lass', 'indow', 'itre', 'GLASS'))


def dentro(P, q):
    x, z = q[:, 0], q[:, 1]; r = np.zeros(len(q), bool); n = len(P)
    for i in range(n):
        (a, b), (c, d) = P[i], P[(i + 1) % n]
        if b == d: continue
        r ^= ((b > z) != (d > z)) & (x < (c - a) * (z - b) / (d - b) + a)
    return r


def ilhas_de(v, f): return [t for _, t, _, _ in PR.ilhas([[v, f]])]


def corta(p, P, lado):
    """parte os triangulos do lado pelo contorno P; devolve a parte nova (so o que cruza a linha e refeito)"""
    v, f, uv, n = p[:4]; V, U, N = [v], [uv], [n]; base = len(v); fs = list(map(tuple, f)); feito = {}
    D = {i: None for i in range(0)}
    pts = lambda i: (V[0][i], U[0][i], N[0][i]) if i < base else novos[i - base]
    novos = []
    def meio(i, j, t):
        k = (i, j, round(t, 6))
        if k in feito: return feito[k]
        a, b = pts(i), pts(j); novos.append(tuple(x + (y - x) * t for x, y in zip(a, b))); feito[k] = base + len(novos) - 1; return feito[k]
    for i in range(len(P)):
        a, b = np.array(P[i]), np.array(P[(i + 1) % len(P)]); d = b - a; L = np.hypot(*d); nn = np.array([-d[1], d[0]]) / L; u = d / L; saida = []
        for t in fs:
            q = np.array([pts(k)[0] for k in t]); w = q[:, [0, 1]] - a; s = w @ nn; e = w @ u
            if (s > -1e-5).all() or (s < 1e-5).all() or e.max() < -.004 or e.min() > L + .004 or (q[:, 2] * lado).max() < .3: saida.append(t); continue
            # so corta se a linha passa mesmo dentro deste triangulo, no trecho [0, L]
            c = []
            for x, y in ((0, 1), (1, 2), (2, 0)):
                if (s[x] > 0) != (s[y] > 0): c.append(e[x] + (e[y] - e[x]) * s[x] / (s[x] - s[y]))
            if len(c) < 2 or max(c) < 0 or min(c) > L: saida.append(t); continue
            k = next(j for j in range(3) if (s[j] > 0) != (s[(j + 1) % 3] > 0) and (s[j] > 0) != (s[(j + 2) % 3] > 0)); A, B, C = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; sa, sb, sc = s[k], s[(k + 1) % 3], s[(k + 2) % 3]
            m1, m2 = meio(A, B, sa / (sa - sb)), meio(A, C, sa / (sa - sc)); saida += [(A, m1, m2), (m1, B, C), (m1, C, m2)]
        fs = saida
    if novos: V.append(np.array([x[0] for x in novos])); U.append(np.array([x[1] for x in novos])); N.append(np.array([x[2] for x in novos]))
    return [np.concatenate(V), np.array(fs), np.concatenate(U), np.concatenate(N), p[4]]


def pele(ps, lado, qs):
    """distancia da lataria ao meio do carro em cada ponto (x, altura), olhando de fora"""
    r = np.zeros(len(qs))
    for v, f, _, _, nome in ps:
        q = v[f]; m = (q[:, :, 2] * lado).min(1) > .3
        for t in q[m]:
            a, b, c = t[:, [0, 1]]; D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(D) < 1e-10: continue
            k = np.flatnonzero((qs[:, 0] >= t[:, 0].min() - 1e-6) & (qs[:, 0] <= t[:, 0].max() + 1e-6) & (qs[:, 1] >= t[:, 1].min() - 1e-6) & (qs[:, 1] <= t[:, 1].max() + 1e-6))
            if not len(k): continue
            x, z = qs[k].T; l0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (z - c[1])) / D; l1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (z - c[1])) / D; l2 = 1 - l0 - l1
            ok = (l0 > -1e-4) & (l1 > -1e-4) & (l2 > -1e-4); y = (l0 * t[0, 2] + l1 * t[1, 2] + l2 * t[2, 2]) * lado; r[k[ok]] = np.maximum(r[k[ok]], y[ok])
    return r


def quad(l, a, b, c, d, n, uv=(0, 0)):
    """quadrado (dois triangulos) com a frente para n"""
    q = np.array([a, b, c, d], float); g = np.cross(q[1] - q[0], q[2] - q[0])
    if np.dot(g, n) < 0: q = q[::-1]
    l.append((q, np.array([[0, 1, 2], [0, 2, 3]]), np.tile(np.array(n, float) / np.linalg.norm(n), (4, 1))))


def bloco(l, c, t, inc=0.0):
    """caixa de centro c e tamanho t, inclinada para tras (graus)"""
    a = math.radians(inc); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); c = np.array(c, float); h = np.array(t, float) / 2
    for e in range(3):
        for s in (-1, 1):
            u, w = [k for k in range(3) if k != e]; q = []
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[e] = s * h[e]; p[u] = x * h[u]; p[w] = y * h[w]; q.append(R @ p + c)
            n = np.zeros(3); n[e] = s; quad(l, *q, R @ n)


def volante(l, c, r=.18, e=.014, inc=28):
    a = math.radians(inc); ex = np.array([-math.cos(a), math.sin(a), 0]); u = np.array([math.sin(a), math.cos(a), 0]); w = np.array([0, 0, 1.0]); c = np.array(c, float); N = 20
    for i in range(N):
        for j in range(5):
            q = []
            for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): t, f = 2 * math.pi * x / N, 2 * math.pi * y / 5; d = u * math.cos(t) + w * math.sin(t); q.append(c + d * (r + e * math.cos(f)) + ex * e * math.sin(f))
            t, f = 2 * math.pi * (i + .5) / N, 2 * math.pi * (j + .5) / 5; quad(l, *q, (u * math.cos(t) + w * math.sin(t)) * math.cos(f) + ex * math.sin(f))
    bloco(l, c - ex * .02, (.03, .05, r * 1.9), -inc); bloco(l, c - ex * .16, (.3, .05, .05), -inc)


def junta(l, m):
    o = 0; V, F, N = [], [], []
    for v, f, n in l: V.append(v); F.append(f + o); N.append(n); o += len(v)
    V = np.concatenate(V); return [V, np.concatenate(F), np.zeros((len(V), 2)), np.concatenate(N), m]


def mala(c, ps):
    """recorta o porta-malas; devolve (pecas do corpo, {chave: partes}, dobradicas, extras do corpo)"""
    if c == 'van': ps = [PR.recorta(p, np.flatnonzero(p[0][p[1]][:, :, 0].min(1) > -2.5)) if len(p[1]) else p for p in ps]      # ponta solta no modelo
    h = MALA[c]; T1 = lambda v: np.stack([v[:, 2], v[:, 1], -v[:, 0]], 1); I1 = lambda v: np.stack([-v[:, 2], v[:, 1], v[:, 0]], 1); T2 = lambda v: np.stack([v[:, 0], v[:, 2], v[:, 1]], 1)
    cheio = [p for p in ps if len(p[1])]; A = [[T1(p[0])] + p[1:] for p in cheio]; B = [[T2(p[0])] + p[1:] for p in cheio]
    rabo = lambda q: -pele(A, 1, np.asarray(q, float)); topo = lambda q: pele(B, 1, np.asarray(q, float)); casca = h.get('casca'); xf = h['xf']; R = h['R']
    if h['tipo'] == 'duas': RS = {'VE': [(-a, b) for a, b in R[::-1]], 'VD': R}
    else: RS = {'M': R}
    fora = {k: [] for k in RS}; resto = []
    for p in ps:
        if not len(p[1]): resto.append(p); continue
        perto = p[0][p[1]][:, :, 0].min(1) < xf + .02
        if not perto.any(): resto.append(p); continue
        x = PR.recorta(p, np.flatnonzero(perto)); x = [T1(x[0])] + x[1:]
        for P in RS.values(): x = corta(x, P, 1)
        x = [I1(x[0])] + x[1:]
        if casca: x = [T2(x[0])] + x[1:]; x = corta(x, [(-9, -2), (xf, -2), (xf, 2), (-9, 2)], 1); x = [T2(x[0])] + x[1:]
        m = x[0][x[1]].mean(1); livre = np.ones(len(m), bool)
        for k, P in RS.items():
            g = dentro(P, m[:, [2, 1]]) & (m[:, 0] < xf)
            if casca:
                gap = np.minimum(topo(m[:, [0, 2]]) - m[:, 1], m[:, 0] - rabo(m[:, [2, 1]])); livre &= ~g; g &= gap < .03
            else: livre &= ~g
            if g.any(): fora[k].append(PR.recorta(x, np.flatnonzero(g)))
        l = [q for q in ((PR.recorta(p, np.flatnonzero(~perto)) if (~perto).any() else None), (PR.recorta(x, np.flatnonzero(livre)) if livre.any() else None)) if q is not None]; o = 0; J = [[], [], [], []]
        for q in l: J[0].append(q[0]); J[1].append(q[1] + o); J[2].append(q[2]); J[3].append(q[3]); o += len(q[0])
        resto.append([np.concatenate(a) for a in J] + [p[4]] if l else [np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 2)), np.zeros((0, 3)), p[4]])
    # compartimento: o contorno esticado para dentro
    l = []; R2 = R if h['tipo'] != 'duas' else [(-a, b) for a, b in R[:0:-1] if a > 0] + [q for q in R if q[0] > 0]; R2 = np.array(R2, float); cen = np.array([0, R2[:, 1].min() + .2]); fim = h.get('fim', xf); topY = R2[:, 1].max(); NX = 9
    alto = lambda x, z, y: np.minimum(y, topo(np.stack([x, z], 1)) - .006) if casca else y
    for i in range(len(R2)):
        a, b = R2[i], R2[(i + 1) % len(R2)]
        if c == 'picape_jp' or casca and a[1] == topY and b[1] == topY: continue
        m = max(1, int(np.hypot(*(b - a)) / .12)); q = np.array([a + (b - a) * j / m for j in range(m + 1)]); n = cen - (a + b) / 2; G = []
        for z, y in q:
            x0 = rabo([(z, min(y, topo([(xf - .1, z)])[0] - .05) if casca else y)])[0]
            if h['tipo'] == 'baixo' or c == 'jipe_g': x0 = {'picape_jp': -2.33, 'ranger': -2.64, 'jipe_g': -2.0 + .07 * max(0, y - 1.2) / .6}[c]
            x = np.linspace(x0 + .006, fim, NX); z_ = np.full(NX, z); G.append(np.stack([x, alto(x, z_, np.full(NX, y)), z_], 1))
        for j in range(m):
            for k in range(NX - 1): quad(l, G[j][k], G[j + 1][k], G[j + 1][k + 1], G[j][k + 1], [0, n[1], n[0]])
    if casca or h.get('tampa'):
        zs = np.linspace(R2[:, 0].min(), R2[:, 0].max(), 13); baixo = []
        for z in zs: baixo.append(min(a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(R2, np.roll(R2, -1, 0)) if a[0] != b[0] and min(a[0], b[0]) - 1e-9 <= z <= max(a[0], b[0]) + 1e-9))
        cima = alto(np.full(13, fim), zs, np.full(13, topY))
        for i in range(12): quad(l, [fim, baixo[i], zs[i]], [fim, baixo[i + 1], zs[i + 1]], [fim, cima[i + 1], zs[i + 1]], [fim, cima[i], zs[i]], [-1, 0, 0])
    if h.get('forro'):
        for k, L in fora.items():
            for p in list(L):
                if not VIDRO(p[4]): t = np.flatnonzero((p[0][p[1]][:, :, 0].mean(1) > (-2.09 if c == 'jipe_g' else -9))); L.append(PR.recorta([p[0] - p[3] * .022, p[1][:, ::-1], p[2], -p[3], 'Forro'], t))
    if h['tipo'] == 'duas': eixo = {'VE': (-1.97, 0., -.665), 'VD': (-1.97, 0., .665)}
    elif c == 'jipe_g': eixo = {'M': (-1.92, 1.86, 0.)}
    elif h['tipo'] == 'cima': eixo = {'M': (xf, float(topo([(xf - .01, 0)])[0]) - .012, 0.)}
    else: eixo = {'M': ({'picape_jp': -2.35, 'ranger': -2.655}[c], R[0][1] + .01, 0.)}
    return resto, fora, eixo, [junta(l, 'Forro')] if l else []


def original(n):
    """pontos (centro do triangulo) das pecas de porta do arquivo original, nas mesmas medidas do pronto: {FE: pontos}"""
    import re
    s = trimesh.load(PR.O + n + '.glb', force='scene'); tudo, port = [], {}
    R = PR.RY({'+x': 0, '-x': 180, '+z': 90, '-z': -90}[PR.CARROS[n][1]])
    for no in s.graph.nodes_geometry:
        T, g = s.graph[no]; m = s.geometry[g]
        if any(f in no.lower() for f in PR.FORA) or not hasattr(m, 'faces') or not len(m.faces): continue
        q = (trimesh.transform_points(m.vertices, T) @ R.T)[m.faces]; tudo.append(q)
        if re.search(r'trunk', no, re.I) and 'bed' not in no.lower() or re.search(PLACA, no, re.I): port.setdefault('MM', []).append(q); continue
        k = re.search(r'(door|glass_door|doorcard|mirror).*?_(FR|FL|RR|RL)(_|$)', no, re.I)
        if k and 'trunk' not in no.lower(): port.setdefault(k.group(2).upper(), []).append(q)
    v = np.concatenate([q.reshape(-1, 3) for q in tudo]); a, b = v.min(0), v.max(0); e = PR.CARROS[n][0] / (b[0] - a[0]); c = (a + b) / 2; r = {}
    for k, q in port.items():
        q = (np.concatenate(q) - [c[0], a[1], c[2]]) * e; m = q.mean((0, 1))
        if k == 'MM': r['M'] = q[q[:, :, 0].mean(1) < -1.0].mean(1); continue
        r[('F' if k[0] == 'F' else 'T') + ('E' if m[2] < 0 else 'D')] = q.mean(1)
    return r


def um(c):
    s = trimesh.load(PR.S + c + '.glb'); ps = []; ordem = []
    for g in s.geometry.values(): ordem.append(g.visual.material.name); uv = getattr(g.visual, 'uv', None); ps.append([np.array(g.vertices), np.array(g.faces), np.array(uv) if uv is not None else np.zeros((len(g.vertices), 2)), np.array(g.vertex_normals), g.visual.material.name])
    portas = {}; info = {}; extra = {'corpo': []}
    if c in NOS:
        por = original(c); usado = [np.full(len(p[1]), '', 'U2') for p in ps]
        for k, q in por.items():
            T = cKDTree(q)
            for i, p in enumerate(ps): d, _ = T.query(p[0][p[1]].mean(1)); usado[i][d < .0006] = k
        for k in por: portas[k] = [PR.recorta(p, np.flatnonzero(usado[i] == k)) for i, p in enumerate(ps) if (usado[i] == k).any()]
        corpo = [PR.recorta(p, np.flatnonzero(usado[i] == '')) if (usado[i] == '').any() else None for i, p in enumerate(ps)]
    else:
        marca = None
        for lado, L in ((-1, 'E'), (1, 'D')):
            for w, P in LINHA[c].items():
                k = w + L; P = [tuple(map(float, x)) for x in P]; pc = np.array(P); x0, z0 = pc.min(0); x1, z1 = pc.max(0)
                zs = np.linspace(z0, z1, 24); xs = np.linspace(x0 + .06, x1 - .06, 9); Q = np.array([(x, z) for z in zs for x in xs]); d = dentro(P, Q); y = pele([p for p in ps if p[4] != 'Side_Mirrors'], lado, Q); y[~d] = 0; perfil = np.array([np.median(l[l > .3]) if (l > .3).any() else 0 for l in y.reshape(24, 9)]); ok = perfil > 0; perfil = np.interp(zs, zs[ok], perfil[ok])
                parte = []; resto = []
                for p in ps:
                    if not len(p[1]): resto.append(p); continue
                    inteiras = np.zeros(len(p[1]), bool); vai = np.zeros(len(p[1]), bool)
                    for t in ilhas_de(p[0], p[1]):          # peca pequena (macaneta, espelho): vai inteira
                        q = p[0][p[1][t].ravel()]; e = np.ptp(q, axis=0)
                        if e.max() < .36:
                            inteiras[t] = True; m = (q.min(0) + q.max(0)) / 2
                            if m[2] * lado > np.interp(m[1], zs, perfil) - .09 and dentro(P, np.array([[m[0] - (.04 if w == 'F' and m[0] > x1 - .1 else 0), m[1]]]))[0]: vai[t] = True
                    if vai.any(): parte.append(PR.recorta(p, np.flatnonzero(vai)))
                    fixo = PR.recorta(p, np.flatnonzero(inteiras & ~vai)) if (inteiras & ~vai).any() else None
                    if (~inteiras).any():
                        x = corta(PR.recorta(p, np.flatnonzero(~inteiras)), P, lado); m = x[0][x[1]].mean(1); g = dentro(P, m[:, [0, 1]]) & (m[:, 2] * lado > np.interp(m[:, 1], zs, perfil) - (.09 if c == 'van' else FUNDO))
                        if g.any(): parte.append(PR.recorta(x, np.flatnonzero(g)))
                        livre = PR.recorta(x, np.flatnonzero(~g)) if (~g).any() else None
                    else: livre = None
                    l = [q for q in (fixo, livre) if q is not None]; o = 0; J = [[], [], [], []]
                    for q in l: J[0].append(q[0]); J[1].append(q[1] + o); J[2].append(q[2]); J[3].append(q[3]); o += len(q[0])
                    resto.append([np.concatenate(a) for a in J] + [p[4]] if l else [np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 2)), np.zeros((0, 3)), p[4]])
                ps = resto; portas[k] = parte
                # batente: faixa preta em volta do vao, na porta e no corpo
                pts = []
                for i in range(len(P)):
                    a, b = np.array(P[i]), np.array(P[(i + 1) % len(P)]); m = max(1, int(np.hypot(*(b - a)) / .06)); pts += [a + (b - a) * j / m for j in range(m)]
                pts = np.array(pts); cen = pts.mean(0); de = pts + (cen - pts) / np.linalg.norm(cen - pts, axis=1, keepdims=True) * .012; y = pele(parte, lado, de); ok = np.flatnonzero(y > .3); y = np.interp(np.arange(len(y)), ok, y[ok], period=len(y))
                bp, bc = [], []
                for i in range(len(pts)):
                    j = (i + 1) % len(pts); n3 = lambda s_: [*(s_ * ((cen - (pts[i] + pts[j]) / 2))), 0]
                    for l, s_, f in ((bp, -1, .10), (bc, 1, .12)): quad(l, [*pts[i], lado * (y[i] - .004)], [*pts[j], lado * (y[j] - .004)], [*pts[j], lado * (y[j] - f)], [*pts[i], lado * (y[i] - f)], n3(s_))
                parte.append(junta(bp, 'Forro')); extra['corpo'].append(junta(bc, 'Forro'))
                if c in OCOS:          # forro da porta: copia da lataria 6 cm para dentro, virada para o banco
                    for p in list(parte):
                        if p[4] == 'Forro' or VIDRO(p[4]) : continue
                        q = p[0].copy(); q[:, 2] -= lado * .06; m = q[p[1]].mean(1); t = np.flatnonzero((m[:, 1] < {'mazda3': 1.0, 'jipe_g': 1.22, 'ranger': 1.36, 'pol_ranger': 1.36, 'luxo_laranja': .77, 'luxo_azul': .84}[c]) & (np.abs(p[3][p[1][:, 0]][:, 2]) > .35))
                        if len(t): x = PR.recorta([q, p[1][:, ::-1], p[2], -p[3], 'Forro'], t); parte.append(x)
        ps, bau, eixoM, ex = mala(c, ps) if c in MALA else (ps, {}, {}, []); portas.update(bau); extra['corpo'] += ex
        corpo = [p if len(p[1]) else None for p in ps]
        if c in OCOS:
            h = dict(mazda3=dict(p=.27, a=.30, f=.72, x=(.08, -.80), e=.62, t=.98), jipe_g=dict(p=.52, a=.36, f=.78, x=(.10, -.78), e=.68, t=1.18), ranger=dict(p=.54, a=.36, f=.76, x=(.32, -.52), e=.70, t=1.32), luxo_laranja=dict(p=.16, a=.17, f=.58, x=(-.08,), e=.62, t=.86), luxo_azul=dict(p=.19, a=.20, f=.60, x=(-.02,), e=.66, t=.94))[c.replace('pol_', '')]; l = []
            for i, x in enumerate(h['x']):
                for y in (-.37, .37): bloco(l, (x, h['p'] + h['a'] * .55, y), (.52, .16, .50)); b = .74 if c.startswith('luxo_') else 1.0; bloco(l, (x - .30, h['p'] + h['a'] + .30 * b, y), (.13, .62 * b, .48), 14); b == 1 and bloco(l, (x - .40, h['p'] + h['a'] + .68, y), (.09, .16, .24), 10)
            bloco(l, ((h['x'][0] + h['x'][-1]) / 2 + .37, h['p'], 0), (1.72, .03, h['f'] * 2)); volante(l, (h['x'][0] + .62, h['t'] - .10, -.37)); bloco(l, (h['x'][0] + .88, h['t'] - .16, 0), (.30, .26, h['f'] * 1.8)); extra['corpo'].append(junta(l, 'Banco'))
    corpo = [p for p in corpo if p is not None] + extra['corpo']
    if c in NOS:
        v = np.concatenate([p[0][p[1].ravel()] for p in portas['M']]); baixo = c == 'picape78'
        if baixo: eixoM = {'M': (float(v[:, 0].min()) + .05, float(v[:, 1].min()) + .01, 0.)}
        else: f = v[:, 0].max(); eixoM = {'M': (float(f), float(v[v[:, 0] > f - .04][:, 1].max()) - .01, 0.)}
        h = dict(tipo='baixo' if baixo else 'cima', ang=88 if baixo else 62)
    else: h = MALA.get(c, dict(tipo='cima', ang=0))
    out = {'slots': ordem + ['Forro', 'Banco'], 'portas': {}, 'mala': dict(tipo=h['tipo'], ang=h['ang'])}
    def grava(ls, o=(0, 0, 0)):
        r = []
        for p in ls:
            if len(p[1]): r.append(dict(m=p[4], v=np.round(p[0] - o, 4).tolist(), f=p[1].tolist(), uv=np.round(p[2], 5).tolist(), n=np.round(np.nan_to_num(p[3]), 4).tolist()))
        return r
    out['corpo'] = grava(corpo)
    for k, l in portas.items():
        if k in eixoM: v = np.concatenate([p[0][p[1].ravel()] for p in l]); out['portas'][k] = dict(eixo=eixoM[k], partes=grava(l, eixoM[k])); info[k] = (sum(len(p[1]) for p in l), [round(x, 2) for x in eixoM[k]], np.round(np.ptp(v, axis=0), 2).tolist()); continue
        v = np.concatenate([p[0][p[1].ravel()] for p in l if p[4] != 'Forro']); lado = -1 if k[1] == 'E' else 1; w = v[np.abs(v[:, 1] - .7) < .25]; fr = np.percentile(w[:, 0], 99); y = np.percentile(np.abs(w[w[:, 0] > fr - .25][:, 2]), 90); eixo = (float(fr), 0.0, float(lado * (y - .03))); out['portas'][k] = dict(eixo=eixo, partes=grava(l, eixo)); info[k] = (sum(len(p[1]) for p in l), [round(x, 2) for x in eixo], np.round(np.ptp(v, axis=0), 2).tolist())
    json.dump(out, open(S + c + '.json', 'w')); return info, corpo, portas


if __name__ == '__main__':
    import concurrent.futures as cf
    so = sys.argv[1].split(',') if len(sys.argv) > 1 else list(LINHA) + list(NOS)
    with cf.ProcessPoolExecutor(5) as ex:
        for c, r in zip(so, ex.map(um, so)): print(c, r[0])