# -*- coding: utf-8 -*-
"""PERSONAGENS 21 (Python do ambiente, fora da Unreal): modela e pinta as mascaras da loja de roupas em cima da cabeca do jogador (_cabeca.json, em cm, frente = +y).
Desenho proprio: palhaco, caveira, demonio e coelho. Sai em personagens/mascaras/ (malha .json, textura .png, previa.png). Depois: ue_21_mascaras.py."""
import json, math, os, sys
import numpy as np, trimesh
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
A = os.path.dirname(os.path.abspath(__file__)); S = A + '/mascaras'; os.makedirs(S, exist_ok=True)
c = json.load(open(A + '/_cabeca.json'))['touca']; m = trimesh.Trimesh(np.array(c['v']), np.array(c['t'])); m.merge_vertices()
cab = max(m.split(only_watertight=False, repair=False), key=lambda q: len(q.faces) if q.bounds[0][2] < 156 else 0)      # so a cabeca, sem os oculos
Y0, Z0, Z1, NC, NL = 3.0, 156.6, 177.5, 61, 57; z = np.linspace(Z0, Z1, NL); s = np.linspace(-1, 1, NC); t = np.linspace(0, 1, NL)
MEIO = np.radians(2 + 76 * np.clip(1 - np.abs(2 * t - 1) ** 3.0, 0, 1) ** .55); ang = s[None] * MEIO[:, None]      # contorno oval
d = np.stack([np.sin(ang), np.cos(ang), 0 * ang], -1); o = np.stack([0 * ang, 0 * ang + Y0, np.repeat(z[:, None], NC, 1)], -1)


def raio(o, d):
    """distancia ate o ultimo triangulo da cabeca no caminho (0 = nao achou)"""
    q = cab.vertices[cab.faces]; a, e1, e2 = q[:, 0], q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; r = np.zeros(len(o))
    for i in range(len(o)):
        h = np.cross(d[i], e2); k = (e1 * h).sum(1); k = np.where(np.abs(k) < 1e-9, 1e-9, k); s_ = o[i] - a; u = (s_ * h).sum(1) / k; w = np.cross(s_, e1); v = (w @ d[i]) / k; t_ = (e2 * w).sum(1) / k; p = (u >= 0) & (v >= 0) & (u + v <= 1) & (t_ > 0)
        if p.any(): r[i] = t_[p].max()
    return r


r = raio(o.reshape(-1, 3), d.reshape(-1, 3)).reshape(NL, NC)
for k in range(NL):      # queixo e testa: onde o raio nao acha, repete a linha vizinha
    if (r[k] < 3).any(): r[k] = np.where(r[k] < 3, np.nan, r[k])
b = np.nanmax(np.where(np.isnan(r), -1, r)); ok = ~np.isnan(r); g = lambda a, q: gaussian_filter(np.where(ok, a, 0), q) / np.maximum(gaussian_filter(ok.astype(float), q), 1e-3)
liso = g(np.where(ok, r, 0), 2.2); base = np.maximum(liso, np.where(ok, r, 0)); base = gaussian_filter(base, 1.0); base = np.maximum(base, np.where(ok, r, 0)) + .75
G2 = lambda x, zz, cx, cz, sx, sz, h: h * np.exp(-((x - cx) / sx) ** 2 - ((zz - cz) / sz) ** 2)
PAR = lambda x, zz, cx, cz, sx, sz, h: G2(x, zz, cx, cz, sx, sz, h) + G2(x, zz, -cx, cz, sx, sz, h)
RELEVO = dict(palhaco=lambda x, q: PAR(x, q, 5.0, 164.2, 2.0, 1.8, .9) + G2(x, q, 0, 158.6, 2.6, 1.5, .8) + PAR(x, q, 3.2, 172.6, 2.2, .8, .45),
              caveira=lambda x, q: PAR(x, q, 5.6, 166.2, 1.6, 1.0, .8) + PAR(x, q, 3.2, 172.3, 2.4, .8, .7) - PAR(x, q, 5.2, 161.6, 1.5, 1.8, .5) + G2(x, q, 0, 161.6, 2.8, 1.9, .5) - PAR(x, q, 3.2, 169.0, 1.7, 1.5, .35),
              demonio=lambda x, q: PAR(x, q, 2.6 + (q - 171.6) * 1.2, 171.9, 1.6, .8, 1.15) + PAR(x, q, 5.4, 165.4, 1.6, 1.2, .9) + G2(x, q, 0, 157.9, 1.5, 1.6, 1.5) + G2(x, q, 0, 166.4, 1.0, 1.5, .6),
              coelho=lambda x, q: PAR(x, q, 1.7, 163.3, 1.6, 1.5, 1.2) + G2(x, q, 0, 165.2, 1.3, 1.0, .9) + PAR(x, q, 5.2, 164.6, 2.0, 2.0, .7))
TW, TF, TH = 1024, 896, 1024; HEX = lambda h: np.array([int(h[k:k + 2], 16) for k in (0, 2, 4)]) / 255.


class Tinta:
    """pinta em cm: x = lado, z = altura, vistos de frente"""
    def __init__(p, X, Z, cor):
        q = np.mgrid[0:TF, 0:TW]; u = q[1] / (TW - 1) * (NC - 1); v = (1 - q[0] / (TF - 1)) * (NL - 1); p.x = map_coordinates(X, [v, u], order=1); p.z = map_coordinates(Z, [v, u], order=1); p.c = np.ones((TF, TW, 3)) * HEX(cor); p.a = np.ones((TF, TW))
        rg = np.random.default_rng(7); n = sum(gaussian_filter(rg.standard_normal((TF, TW)), e) * e * w for e, w in ((3, .5), (14, 1), (45, 1.2))); p.n = n / n.std()
    def poe(p, dist, cor, forca=1.0, borda=.05): k = np.clip(.5 - dist / (2 * borda), 0, 1)[..., None] * forca; p.c = p.c * (1 - k) + HEX(cor) * k
    def elipse(p, cx, cz, rx, rz, gira=0.0): x, q = p.x - cx, p.z - cz; e, w = math.cos(gira), math.sin(gira); x, q = x * e + q * w, -x * w + q * e; k = np.sqrt((x / rx) ** 2 + (q / rz) ** 2); return (k - 1) * min(rx, rz)
    def linha(p, pts, larg):
        r = np.full(p.x.shape, 99.); n = len(pts)
        for i in range(n - 1):
            (ax, az), (bx, bz) = pts[i], pts[i + 1]; vx, vz = bx - ax, bz - az; k = np.clip(((p.x - ax) * vx + (p.z - az) * vz) / (vx * vx + vz * vz + 1e-9), 0, 1); w = larg if np.isscalar(larg) else larg[i] + (larg[i + 1] - larg[i]) * k; r = np.minimum(r, np.hypot(p.x - ax - k * vx, p.z - az - k * vz) - w)
        return r
    def poligono(p, pts):
        r = np.full(p.x.shape, 99.); dentro = np.zeros(p.x.shape, bool); n = len(pts)
        for i in range(n):
            (ax, az), (bx, bz) = pts[i], pts[(i + 1) % n]; vx, vz = bx - ax, bz - az; k = np.clip(((p.x - ax) * vx + (p.z - az) * vz) / (vx * vx + vz * vz + 1e-9), 0, 1); r = np.minimum(r, np.hypot(p.x - ax - k * vx, p.z - az - k * vz)); dentro ^= ((az > p.z) != (bz > p.z)) & (p.x < (bx - ax) * (p.z - az) / (bz - az + 1e-12) + ax)
        return np.where(dentro, -r, r)
    def gasto(p, f): p.c = np.clip(p.c * (1 - f * .5 * np.clip(p.n, -1.6, 1.6)[..., None] * .35 - f * .12), 0, 1)
    def risco(p, x, z0, passos, cor, seed, larg=.05):
        rg = np.random.default_rng(seed); q = [(x, z0)]; a = rg.uniform(0, 6.28)
        for _ in range(passos): a += rg.uniform(-.8, .8); q.append((q[-1][0] + .55 * math.cos(a), q[-1][1] + .55 * math.sin(a)))
        p.poe(p.linha(q, list(np.linspace(larg, .012, len(q)))), cor, .85, .04)


OL = [(3.15, 169.0)]; esp = lambda f: [f(1), f(-1)]
arco = lambda x0, z0, x1, cz, n=17: [(x0 + (x1 - x0) * k / (n - 1), z0 + (cz - z0) * 4 * (k / (n - 1)) * (1 - k / (n - 1))) for k in range(n)]


def furos(p, rx, rz, gira=0.0, borda='0a0808'):
    for q in (1, -1): e = p.elipse(q * 3.15, 169.0, rx, rz, q * gira); p.poe(np.abs(e) - .16, borda, 1, .08); p.a = np.minimum(p.a, np.clip(.5 + e / .06, 0, 1))


def dentes(p, x0, x1, zc, h, n, cor, sulco, curva=0.0):
    for k in range(n): x = x0 + (x1 - x0) * (k + .5) / n; w = (x1 - x0) / n; f = 1 - .35 * abs(2 * (k + .5) / n - 1); zq = zc + curva * (x / x1) ** 2; e = np.maximum(np.abs(p.x - x) - w * .42, np.abs(p.z - zq) - h * f) ; p.poe(e, cor, 1, .07); p.poe(np.abs(p.x - x - w / 2) - .05, sulco, .0)


def palhaco(p):
    for q in (1, -1):
        p.poe(p.poligono([(q * 3.15, 174.2), (q * 5.0, 169.0), (q * 3.15, 163.6), (q * 1.45, 169.0)]), '1d5fb8'); p.poe(p.elipse(q * 5.7, 164.4, 1.5, 1.3), 'e8506a', .75, .7); p.poe(p.linha([(q * 1.7, 173.6), (q * 3.2, 175.0), (q * 4.8, 174.0)], [.12, .34, .1]), '141014')
    p.poe(p.poligono(arco(-5.6, 164.0, 5.6, 160.2) + arco(5.6, 164.0, -5.6, 156.4)), 'c21020'); p.poe(p.poligono(arco(-4.7, 163.0, 4.7, 160.3) + arco(4.7, 163.0, -4.7, 157.7)), '190508')
    for z0, h, cu in ((160.35, .62, 1.55), (158.95, .55, 2.35)): dentes(p, -4.0, 4.0, z0, h, 10, 'f0e2b4', '3a2a18', cu)
    p.gasto(.35); p.risco(-2.0, 176.0, 9, '4a4038', 3); p.risco(5.2, 171.0, 8, '4a4038', 5); p.risco(-5.4, 161.8, 7, '4a4038', 9); furos(p, 1.35, .85)


def caveira(p):
    for q in (1, -1): p.poe(p.elipse(q * 3.2, 168.8, 2.35, 2.1, q * -.15), '5a4a38', .7, .6); p.poe(p.elipse(q * 3.2, 168.9, 1.95, 1.7, q * -.15), '0c0a09', 1, .15); p.poe(p.elipse(q * 5.6, 161.4, 1.3, 2.0, q * .3), '3c3226', .75, .8); p.poe(p.poligono([(0, 167.2), (q * .35, 166.6), (q * 1.15, 164.3), (q * .5, 163.9), (0, 164.6)]), '0c0a09', 1, .08)
    p.poe(p.elipse(0, 160.8, 4.3, 1.75), '4a3b2b', .55, .5)
    for z0 in (161.65, 160.0): dentes(p, -3.7, 3.7, z0, .78, 9, 'e9dfc2', '2a2018', .35)
    x = -3.7 + 7.4 * 6.5 / 9; p.poe(np.maximum(np.abs(p.x - x) - .34, np.abs(p.z - 161.75) - .68), 'd8a024', 1, .06); p.poe(np.abs(p.z - 160.83 - .35 * (p.x / 3.7) ** 2) - np.where(np.abs(p.x) < 3.9, .07, -1), '120d0a')
    p.gasto(.9); p.risco(2.2, 176.6, 12, '2a2018', 11, .09); p.risco(-4.6, 173.6, 8, '2a2018', 4, .06); p.risco(3.0, 158.0, 5, '2a2018', 8); furos(p, 1.3, .9)


def demonio(p):
    for q in (1, -1):
        p.poe(p.linha([(q * .7, 170.6), (q * 2.6, 172.2), (q * 5.0, 174.4), (q * 6.0, 176.4)], [.5, .55, .3, .05]), '120a0c'); p.poe(p.linha([(q * 6.6, 168.6), (q * 5.4, 166.0), (q * 4.4, 162.6), (q * 4.8, 159.6)], [.05, .28, .22, .03]), '1a0a0c'); p.poe(p.linha([(q * 1.3, 167.3), (q * 2.6, 165.6), (q * 3.6, 163.2)], [.04, .16, .03]), '4a0408'); p.poe(p.linha([(q * .5, 177.2), (q * .9, 174.6), (q * .3, 172.8)], [.2, .14, .03]), 'd4a02c'); p.poe(p.elipse(q * .62, 164.5, .36, .26), '1a0405', 1, .1)
    p.poe(p.elipse(0, 169.0, 6.0, 1.5), '4a0208', .45, 1.0); p.poe(p.poligono([(-4.4, 162.4), (0, 162.0), (4.4, 162.4), (3.4, 160.2), (0, 159.6), (-3.4, 160.2)]), '0c0405'); p.poe(np.abs(p.poligono([(-4.4, 162.4), (0, 162.0), (4.4, 162.4), (3.4, 160.2), (0, 159.6), (-3.4, 160.2)])) - .1, 'd4a02c'); dentes(p, -3.0, 3.0, 161.75, .3, 8, 'efe0b8', '000000'); dentes(p, -2.7, 2.7, 160.3, .28, 7, 'efe0b8', '000000')
    for q in (1, -1): p.poe(p.poligono([(q * 2.5, 160.0), (q * 3.3, 160.2), (q * 3.15, 163.6)]), 'f4e8c4'); p.poe(p.poligono([(q * 1.5, 162.2), (q * 2.2, 162.25), (q * 1.85, 159.9)]), 'f4e8c4')
    p.gasto(.55); furos(p, 1.35, .72, -.3)


def coelho(p):
    p.poe(p.elipse(0, 163.6, 3.9, 3.1), 'f7f3ee', .9, .7)
    for q in (1, -1):
        p.poe(p.elipse(q * 3.15, 169.0, 2.0, 1.75), '6a4a5a', .5, .5); p.poe(p.elipse(q * 5.8, 165.0, 1.4, 1.2), 'e890a4', .6, .7); p.poe(p.linha([(0, 163.9), (q * .9, 162.9), (q * 2.3, 162.9), (q * 3.3, 163.9)], [.09, .11, .1, .03]), '3a2228')
        for k in (-1, 0, 1): p.poe(p.linha([(q * 2.4, 164.0 + k * .35), (q * 6.2, 164.2 + k * 1.15)], [.055, .015]), '3a2228', .9, .04)
        for k in range(3): p.poe(p.elipse(q * (1.3 + .55 * k), 163.7 + .35 * (k % 2), .09, .09), '3a2228')
        p.poe(np.maximum(np.abs(p.x - q * .56) - .5, np.abs(p.z - 161.6) - .95), '3a2228'); p.poe(np.maximum(np.abs(p.x - q * .56) - .43, np.abs(p.z - 161.66) - .9), 'fdf6e0')
    p.poe(p.poligono([(-1.0, 165.9), (1.0, 165.9), (0, 164.1)]) - .25, 'e0667e'); p.poe(p.linha([(0, 164.0), (0, 162.7)], .08), '3a2228'); q = [(-5.9, 173.8), (-4.6, 172.6), (-3.6, 171.9)]
    p.poe(p.linha([(3.0, 175.6), (4.4, 174.6), (5.6, 172.8)], .08), '2c1a20')
    for k in range(5): x, zz = 3.0 + .62 * k, 175.5 - .12 * k * k - .15 * k; p.poe(p.linha([(x - .28, zz - .5), (x + .28, zz + .5)], .06), '2c1a20')
    p.gasto(.4); furos(p, 1.4, 1.0)


PINTA = dict(palhaco=(palhaco, 'f1ece2', 'd81324 e8631a 1d5fb8 f1ece2'), caveira=(caveira, 'd9cdb0', 'd9cdb0 2a2018 0c0a09 d8a024'), demonio=(demonio, 'a80f16', '1c1213 d4a02c a80f16 efe0b8'), coelho=(coelho, 'd9d0cc', 'd9d0cc e890a4 3a2228 f7f3ee'))


def malha(nome):
    X = np.sin(ang) * base; r2 = base + RELEVO[nome](X, z[:, None]); out = o + d * r2[..., None]; den = o + d * (r2 - .28)[..., None]; X = out[..., 0]
    fn = lambda P: (lambda n: n / np.linalg.norm(n, axis=-1, keepdims=True))(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    N = fn(out); N *= np.sign((N * d).sum(-1).mean()); uv = np.stack(np.broadcast_arrays(np.linspace(0, 1, NC)[None], (1 - np.linspace(0, 1, NL))[:, None] * TF / TH), -1).astype(float)
    V, NN, UV, T = [], [], [], []
    def junta(v, n, w, f): k = sum(map(len, V)); V.append(v); NN.append(n); UV.append(w); T.append(np.array(f) + k)
    ix = np.arange(NL * NC).reshape(NL, NC); q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    junta(out.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), f); junta(den.reshape(-1, 3), -N.reshape(-1, 3), uv.reshape(-1, 2), f[:, ::-1])
    bo = np.concatenate([ix[0, :], ix[1:, -1], ix[-1, -2::-1], ix[-2:0:-1, 0]]); n = len(bo); a, b2 = out.reshape(-1, 3)[bo], den.reshape(-1, 3)[bo]; w = uv.reshape(-1, 2)[bo]; ce = out.reshape(-1, 3).mean(0); nb = a - ce; nb /= np.linalg.norm(nb, axis=1)[:, None]; k = np.arange(n); k2 = (k + 1) % n
    junta(np.concatenate([a, b2]), np.concatenate([nb, nb]), np.concatenate([w, w]), np.concatenate([np.stack([k, k2, k2 + n], 1), np.stack([k, k2 + n, k + n], 1)]))
    def ponto(x, zz): i = np.argmin((X - x) ** 2 + (o[..., 2] - zz) ** 2); return out.reshape(-1, 3)[i], N.reshape(-1, 3)[i]
    sw = lambda k: ((k + .5) / 4, (TF + 64) / TH)
    def tubo(cam, raios, cor, achata=1.0, eixo=None, cor2=None, nv=14):
        cam = np.array(cam, float); tg = np.gradient(cam, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; e1 = np.array(eixo if eixo is not None else (0, 1, 0), float); vs, ns, us, fs = [], [], [], []
        for p, g_, rr in zip(cam, tg, raios):
            x1 = e1 - g_ * (e1 @ g_); x1 /= np.linalg.norm(x1); x2 = np.cross(g_, x1)
            for j in range(nv): h = 2 * math.pi * j / nv; dd = x1 * math.cos(h) * achata + x2 * math.sin(h); vs.append(p + dd * rr); nn = x1 * math.cos(h) / achata + x2 * math.sin(h); ns.append(nn / np.linalg.norm(nn)); us.append(sw(cor2 if cor2 is not None and math.cos(h) > .55 else cor))
        for i in range(len(cam) - 1):
            for j in range(nv): a_, b_, c_, d_ = i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j; fs += [(a_, b_, c_), (a_, c_, d_)]
        junta(np.array(vs), np.array(ns), np.array(us), fs)
    def bola(ce_, rr, cor, amassa=(1, 1, 1)): e = trimesh.creation.icosphere(2, 1.0); junta(e.vertices * rr * np.array(amassa) + ce_, e.vertices / np.array(amassa) / np.linalg.norm(e.vertices / np.array(amassa), axis=1)[:, None], np.repeat([sw(cor)], len(e.vertices), 0), e.faces)
    if nome == 'palhaco':
        p0, n0 = ponto(0, 165.4); bola(p0 + n0 * .75, 1.5, 0); rg = np.random.default_rng(2)
        for q in (1, -1):
            for k in range(11): bola(np.array([q * (9.6 + rg.uniform(-.5, 1.3)), 2.0 + rg.uniform(-2.2, 2.2), 171.2 + rg.uniform(-2.6, 4.2)]), rg.uniform(1.7, 2.4), 1)
    if nome == 'demonio':
        for q in (1, -1): p0, _ = ponto(q * 4.3, 175.6); k = np.linspace(0, 1, 14); tubo(np.stack([p0[0] + q * (2.9 * np.sin(k * 1.9)), p0[1] - .8 + 1.6 * k, p0[2] - .8 + 8.2 * k ** 1.15], 1), 1.25 * (1 - k) ** .75 + .04, 0); [tubo(np.stack([p0[0] + q * (2.9 * np.sin(k * 1.9)), p0[1] - .8 + 1.6 * k, p0[2] - .8 + 8.2 * k ** 1.15], 1)[i:i + 2], [1.25 * (1 - k[i]) ** .75 + .12] * 2, 1) for i in (2, 4)]
    if nome == 'coelho':
        for q in (1, -1): p0, _ = ponto(q * 2.9, 176.8); k = np.linspace(0, 1, 18); tubo(np.stack([p0[0] + q * (.3 + 2.2 * k + (3.4 * np.clip(k - .62, 0, 1) if q > 0 else 0)), p0[1] - 1.4 - 1.0 * k - (0 if q < 0 else 0), p0[2] - 1.4 + 15 * (k if q < 0 else k - 1.15 * np.clip(k - .62, 0, 1))], 1), 1.75 * np.sqrt(np.clip(np.sin(np.pi * (.12 + .88 * k)), 0.0005, 1)), 0, .32, (0, 1, 0), 1)
    v, nn, w, tt = np.concatenate(V), np.concatenate(NN), np.concatenate(UV), np.concatenate(T); ln = np.cross(v[tt[:, 1]] - v[tt[:, 0]], v[tt[:, 2]] - v[tt[:, 0]]); vira = (ln * nn[tt].sum(1)).sum(1) < 0; tt[vira] = tt[vira][:, ::-1]
    f, cor, sws = PINTA[nome]; p = Tinta(X, np.repeat(z[:, None], NC, 1), cor); f(p); im = np.zeros((TH, TW, 4)); im[:TF, :, :3] = p.c; im[:TF, :, 3] = p.a; im[TF:, :, 3] = 1
    for k, h in enumerate(sws.split()): im[TF + 6:, k * 256:(k + 1) * 256, :3] = HEX(h)
    im[TF:TF + 6, :, :3] = im[TF - 1, :, :3]; Image.fromarray((np.clip(im, 0, 1) * 255).round().astype('uint8'), 'RGBA').save(S + '/T_mascara_%s.png' % nome); json.dump(dict(v=v.round(4).tolist(), n=nn.round(4).tolist(), uv=w.round(5).tolist(), t=tt.tolist()), open(S + '/%s.json' % nome, 'w')); print(nome, len(v), len(tt), 'folga ate o rosto min %.2f cm' % np.nanmin(np.where(ok, r2 - .28 - np.where(ok, r, 0), np.nan))); return v, nn, w, tt, im


def pinta_vista(L, giro, W=420, H=560, esc=15.0, cor=None):
    im = np.ones((H, W, 3)) * .16; zb = np.full((H, W), -1e9); cg, sg = math.cos(giro), math.sin(giro); luz = np.array([.35, .75, .55]); luz /= np.linalg.norm(luz)
    for v, n, w, t_, tex in L:
        P = np.stack([v[:, 0] * cg + (v[:, 1] - 3) * sg, -v[:, 0] * sg + (v[:, 1] - 3) * cg, v[:, 2]], 1); M_ = np.stack([n[:, 0] * cg + n[:, 1] * sg, -n[:, 0] * sg + n[:, 1] * cg, n[:, 2]], 1); sx = W / 2 - P[:, 0] * esc; sy = H * .62 - (P[:, 2] - 167) * esc
        for a in t_:
            x, y = sx[a], sy[a]; x0, x1, y0, y1 = max(0, int(x.min())), min(W - 1, int(x.max()) + 1), max(0, int(y.min())), min(H - 1, int(y.max()) + 1); dt = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(dt) < 1e-9 or x1 < x0 or y1 < y0: continue
            gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; a0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / dt; a1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / dt; a2 = 1 - a0 - a1; de = a0 * P[a[0], 1] + a1 * P[a[1], 1] + a2 * P[a[2], 1]; k = (a0 >= 0) & (a1 >= 0) & (a2 >= 0) & (de > zb[y0:y1 + 1, x0:x1 + 1])
            if not k.any(): continue
            nn = a0[k, None] * M_[a[0]] + a1[k, None] * M_[a[1]] + a2[k, None] * M_[a[2]]; l = .38 + .72 * np.clip(nn @ luz / np.linalg.norm(nn, axis=1), 0, 1)
            if tex is None: pl = (a0[k] * cor[1][a[0]] + a1[k] * cor[1][a[1]] + a2[k] * cor[1][a[2]])[:, None] if cor else 0; c_ = cor[0] * (1 - pl) + np.array([.95, .7, .56]) * pl if cor else np.array([.05, .05, .055])[None]; vis = np.ones(k.sum(), bool)
            else: q = a0[k, None] * w[a[0]] + a1[k, None] * w[a[1]] + a2[k, None] * w[a[2]]; px = tex[np.clip((q[:, 1] * (TH - 1)).round().astype(int), 0, TH - 1), np.clip((q[:, 0] * (TW - 1)).round().astype(int), 0, TW - 1)]; c_ = px[:, :3]; vis = px[:, 3] > .5
            yy, xx = gy[k][vis], gx[k][vis]; im[yy, xx] = (np.broadcast_to(c_, (len(l), 3)) * l[:, None])[vis]; zb[yy, xx] = de[k][vis]
    return np.dstack([np.clip(im, 0, 1), zb > -1e8]) if cor else np.clip(im, 0, 1)


if __name__ == '__main__':
    cv = np.array(cab.vertices); cn = np.array(cab.vertex_normals); folha = []; MA = []
    for nome in PINTA: q = malha(nome); MA.append(q); L = [(cv, cn, None, np.array(cab.faces), None), q]; folha.append(np.concatenate([pinta_vista(L, 0), pinta_vista(L, .75)], 0))
    Image.fromarray((np.concatenate(folha, 1) * 255).astype('uint8')).save(S + '/previa.png')
    # touca vermelha: so o tecido muda de cor, o rosto e os olhos ficam
    im = np.array(Image.open(A + '/original/Military_Male_01/lad_head_color.tga').convert('RGBA')).astype(float) / 255; rgb = im[..., :3]; yy = np.arange(len(im))[:, None] / len(im); pano = np.clip((.16 - rgb.max(2)) / .06, 0, 1) * np.clip((.05 - (rgb.max(2) - rgb.min(2))) / .02, 0, 1) * (yy < .66); lum = rgb.mean(2) / .09
    im[..., :3] = rgb * (1 - pano[..., None]) + np.clip(np.array([.46, .035, .045]) * lum[..., None], 0, 1) * pano[..., None]; Image.fromarray((im * 255).round().astype('uint8'), 'RGBA').save(S + '/T_touca_vermelha.png')
    # fotos da loja: casas 72 a 77 de roubo/loja_fotos.png (rode de novo depois de loja_tela.py)
    F = os.path.join(os.path.dirname(A), 'roubo', 'loja_fotos.png'); at = Image.open(F).convert('RGBA'); pele = np.exp(-(cv[:, 0] / 4.6) ** 4 - ((cv[:, 2] - 169.6) / 1.35) ** 4) * (cv[:, 1] > 5)
    def foto(L, cor):
        im = pinta_vista(L, .45, 900, 1000, 21.0, cor); im = Image.fromarray((im * 255).astype('uint8'), 'RGBA'); im = im.crop(im.getchannel('A').getbbox()); k = min(480 / im.width, 272 / im.height); return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    cabeca = (cv, cn, None, np.array(cab.faces), None); fs = [foto([cabeca], (np.array([.24, .24, .27]), pele)), foto([cabeca], (np.array([.85, .13, .13]), pele))] + [foto([cabeca, q], (np.array([.24, .24, .27]), pele)) for q in MA]
    for k, i in enumerate(fs): x, y = (72 + k) % 8 * 512, (72 + k) // 8 * 288; at.paste((0, 0, 0, 0), (x, y, x + 512, y + 288)); at.paste(i, (x + (512 - i.width) // 2, y + (288 - i.height) // 2))
    at.save(F); at.crop((0, 9 * 288, 6 * 512, 10 * 288)).resize((1536, 144)).save(S + '/fotos.png')
