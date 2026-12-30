# -*- coding: utf-8 -*-
"""Leva os eixos de tracado.py para o meio do asfalto da imagem (python com numpy+cv2: Ferramentas/sons/ambiente). Grava tracado.json (em px da imagem) e mapa.rgb (imagem em 1344x756, lida por layout.py).
Uso: python ajusta.py <mapa_novo_2.png>"""
import json, math, os, sys, numpy as np, cv2
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import tracado as T
im = cv2.imdecode(np.fromfile(sys.argv[1], np.uint8), 1)[:, :, ::-1]; assert im.shape[:2] == (900, 1600)
cv2.resize(im, (1344, 756), interpolation=cv2.INTER_AREA).tofile(os.path.join(A, 'mapa.rgb'))
f = cv2.GaussianBlur(im, (3, 3), 0).astype(np.float32); mx, mn = f.max(2), f.min(2)
esc = np.clip(1 - np.abs(mx - 78) / 34, 0, 1) * np.clip(1 - (mx - mn - 10) / 22, 0, 1)      # asfalto: cinza escuro sem cor
cal = np.clip((mn - 105) / 40, 0, 1) * np.clip(1 - (mx - mn - 14) / 24, 0, 1)               # calcada: cinza claro
def amostra(g, x, y): return cv2.remap(g, np.float32(x), np.float32(y), cv2.INTER_LINEAR)
def passo(p, d=5.0):
    out = [p[0]]
    for a, b in zip(p, p[1:]): n = max(1, round(math.dist(a, b) / d)); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return np.array(out, np.float64)
D = np.arange(-7, 7.01, .5); desv = []
def ajusta(p, larg):
    q = passo(p); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); h = {14.0: 6.4, 11.0: 5.0, 8.0: 3.6}[larg]      # meia pista como aparece no desenho
    s = np.arange(-h - 2.5, h + 2.51, .5); peso_a = (np.abs(s) < h - .6); peso_c = (np.abs(s) > h + .3); c = np.zeros((len(q), len(D)))
    for i, d in enumerate(D):
        o = q[:, None, :] + n[:, None, :] * (s + d)[None, :, None]; a, k = amostra(esc, o[..., 0], o[..., 1]), amostra(cal, o[..., 0], o[..., 1]); c[:, i] = a[:, peso_a].mean(1) + .5 * k[:, peso_c].mean(1) - .5 * a[:, peso_c].mean(1)
    c -= .004 * np.abs(D)[None]; ac, vem = c[0].copy(), []
    for i in range(1, len(q)): m = ac[None, :] - .12 * np.abs(D[:, None] - D[None, :]) ** 1.5; vem.append(m.argmax(1)); ac = m.max(1) + c[i]
    k = [int(ac.argmax())]
    for v in vem[::-1]: k.append(int(v[k[-1]]))
    d = D[k[::-1]]; d = np.convolve(np.pad(d, 2, 'edge'), np.ones(5) / 5, 'valid'); desv.extend(np.abs(d)); return (q + n * d[:, None])
def limpa(q, e=.35):      # menos pontos, mesma linha
    return [[round(float(a), 2), round(float(b), 2)] for a, b in cv2.approxPolyDP(np.float32(q)[:, None], e, False)[:, 0]]
def perto(p, l):
    m = (9e9, None)
    for a, b in zip(l, l[1:]): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-9, dx * dx + dy * dy))); f = [a[0] + dx * t, a[1] + dy * t]; m = min(m, (math.dist(p, f), f))
    return m
av = [(p, 14.0, 'avenida', None) for p in T.AV]; li = [(p, 11.0, 'rua', None) for p in T.LIT]; ru = [(p, 8.0, 'rua', b) for b, l in T.RUAS.items() for p in l]
R = [dict(p=limpa(ajusta(p, w)), larg=w, tipo=t, bairro=b, i0=p[0], i1=p[-1]) for p, w, t, b in av + li + ru]
# pontas: as das avenidas e contornos que se encontravam no mesmo ponto voltam a se encontrar (media); as outras encostam no eixo da rua vizinha
PONTE = {(809, 163): None, (790, 403): None, (733, 661): None, (1141, 163): None, (1141, 164): None, (1054, 403): None, (1128, 661): None}
YP = {163: 163, 164: 163, 403: 403, 661: 661}
nos = {}
for i, r in enumerate(R[:len(av) + len(li)]):
    for e, o in ((0, r['i0']), (-1, r['i1'])):
        k = next((k for k in nos if math.dist(k, o) < 3.5), o); nos.setdefault(k, []).append((i, e))
soltas = 0
for k, l in nos.items():
    if len(l) > 1:
        c = [sum(R[i]['p'][e][j] for i, e in l) / len(l) for j in (0, 1)]
        if k in PONTE: c = [float(k[0]), float(YP[k[1]])]
        for i, e in l: R[i]['p'][e] = c
    elif k in PONTE: i, e = l[0]; R[i]['p'][e] = [float(k[0]), float(YP[k[1]])]
anel = [[T.ANEL[0] + T.ANEL[2] * math.cos(a * math.pi / 32), T.ANEL[1] + T.ANEL[3] * math.sin(a * math.pi / 32)] for a in range(65)]; praca = [[T.ROT[0] + T.ROT[2] * math.cos(a * math.pi / 32), T.ROT[1] + T.ROT[3] * math.sin(a * math.pi / 32)] for a in range(65)]
juntos = {x for l in nos.values() if len(l) > 1 for x in l}
for i, r in enumerate(R):
    for e in (0, -1):
        if (i, e) in juntos or (r['i0'] if e == 0 else r['i1']) in PONTE: continue
        viz = [q['p'] for j, q in enumerate(R) if j != i and (q['larg'] > r['larg'] or q['larg'] == r['larg'])] + [anel, praca]; d, f = min(perto(r['p'][e], l) for l in viz)
        if d >= 11: d, f = min(perto(r['p'][e], q['p']) for j, q in enumerate(R) if j != i)
        if d < 11: r['p'][e] = f
        else: soltas += 1; print('ponta solta', r['p'][e], r['bairro'], round(d, 1))
for r in R: del r['i0'], r['i1']
json.dump(R, open(os.path.join(A, 'tracado.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('ruas', len(R), 'desvio medio %.2f px, p95 %.2f' % (np.mean(desv), np.percentile(desv, 95)), 'pontas soltas', soltas)
# telhados do desenho: casas (vermelhos) e predios (brancos), com centro, tamanho (px) e angulo
i16 = im.astype(np.int16); rr, gg, bb = i16[..., 0], i16[..., 1], i16[..., 2]; tel = []
ver = ((rr > 135) & (rr - bb > 55) & (rr - gg > 45)).astype(np.uint8); bra = ((i16.min(2) > 158) & (i16.max(2) - i16.min(2) < 34)).astype(np.uint8)
bra = cv2.morphologyEx(cv2.morphologyEx(bra, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); ver = cv2.morphologyEx(ver, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
for g_, k, a0 in ((ver, 'casa', 55), (bra, 'predio', 90)):
    for c in cv2.findContours(g_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(c) < a0: continue
        (x, y), (w, d), g = cv2.minAreaRect(c)
        if min(w, d) > 6: tel.append(dict(k=k, x=round(x, 1), y=round(y, 1), w=round(w, 1), d=round(d, 1), g=round(g, 1)))
json.dump(tel, open(os.path.join(A, 'telhados.json'), 'w')); print('telhados', sum(t['k'] == 'casa' for t in tel), 'casas', sum(t['k'] != 'casa' for t in tel), 'predios')
if len(sys.argv) > 2:
    b = cv2.resize(im, (3200, 1800), interpolation=cv2.INTER_CUBIC)[:, :, ::-1].copy()
    for r in R: cv2.polylines(b, [np.int32(np.array(r['p']) * 2)], False, (255, 0, 255) if r['tipo'] == 'avenida' else (0, 255, 255) if r['larg'] > 9 else (0, 255, 0), 2, cv2.LINE_AA)
    for l in (anel, praca): cv2.polylines(b, [np.int32(np.array(l) * 2)], False, (0, 128, 255), 2, cv2.LINE_AA)
    cv2.imwrite(sys.argv[2] + '_o.png', b[:, :1720]); cv2.imwrite(sys.argv[2] + '_l.png', b[:, 1960:])