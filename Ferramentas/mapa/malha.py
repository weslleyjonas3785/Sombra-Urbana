# -*- coding: utf-8 -*-
"""Construtor simples de malhas (em metros) e todos os modelos do mapa.
Frente dos predios = lado -Y. Nao importa 'unreal' ate salvar."""
import math
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import escala

V = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
X = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
P = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def norm(a):
    l = math.sqrt(P(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


class Malha:
    def __init__(s):
        s.v, s.n, s.uv, s.cor, s.tri, s.mats, s.tm = [], [], [], [], [], [], []

    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)

    def face(s, pts, m, n=None, uv=None, ns=None, cor=None):
        """poligono convexo; n = direcao para fora"""
        g = X(V(pts[2], pts[0]), V(pts[1], pts[0]))
        if len(pts) == 4 and P(g, g) < 1e-12: g = X(V(pts[3], pts[0]), V(pts[2], pts[0]))
        if n is None: n = norm(g)
        elif P(g, n) < 0:
            pts = pts[::-1]
            uv = uv[::-1] if uv else None
            ns = ns[::-1] if ns else None
        n = norm(n)
        if uv is None:
            if abs(n[2]) > 0.7: uv = [(p[0], p[1]) for p in pts]
            elif abs(n[0]) > abs(n[1]): uv = [(p[1], -p[2]) for p in pts]
            else: uv = [(p[0], -p[2]) for p in pts]
        b = len(s.v)
        s.v += pts
        s.n += ns or [n] * len(pts)
        s.uv += uv
        s.cor += [cor or (1, 1, 1, 1)] * len(pts)
        k = s.mat(m)
        for i in range(1, len(pts) - 1):
            s.tri.append((b, b + i, b + i + 1))
            s.tm.append(k)

    def caixa(s, cx, cy, z, w, d, h, m, yaw=0.0, topo=None, fundo=False, lados='SNWE'):
        c, q = math.cos(yaw), math.sin(yaw)
        R = lambda x, y, zz: (cx + x * c - y * q, cy + x * q + y * c, zz)
        N = lambda x, y: (x * c - y * q, x * q + y * c, 0)
        a, b, t = w / 2, d / 2, z + h
        uw, ud = [(0, -t), (w, -t), (w, -z), (0, -z)], [(0, -t), (d, -t), (d, -z), (0, -z)]
        if 'S' in lados: s.face([R(-a, -b, t), R(a, -b, t), R(a, -b, z), R(-a, -b, z)], m, N(0, -1), uw)
        if 'N' in lados: s.face([R(a, b, t), R(-a, b, t), R(-a, b, z), R(a, b, z)], m, N(0, 1), uw)
        if 'W' in lados: s.face([R(-a, b, t), R(-a, -b, t), R(-a, -b, z), R(-a, b, z)], m, N(-1, 0), ud)
        if 'E' in lados: s.face([R(a, -b, t), R(a, b, t), R(a, b, z), R(a, -b, z)], m, N(1, 0), ud)
        s.face([R(-a, -b, t), R(a, -b, t), R(a, b, t), R(-a, b, t)], topo or m, (0, 0, 1))
        if fundo: s.face([R(-a, -b, z), R(a, -b, z), R(a, b, z), R(-a, b, z)], m, (0, 0, -1))

    def cilindro(s, cx, cy, z, r, h, m, n=16, r2=None, topo=None, tampa=True, fundo=False):
        r2 = r if r2 is None else r2
        inc = (r - r2) / h if h else 0
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
            pts = [(cx + r * ca, cy + r * sa, z), (cx + r * cb, cy + r * sb, z), (cx + r2 * cb, cy + r2 * sb, z + h), (cx + r2 * ca, cy + r2 * sa, z + h)]
            na, nb = norm((ca, sa, inc)), norm((cb, sb, inc))
            uv = [(a * r, 0), (b * r, 0), (b * r, -h), (a * r, -h)]
            if r2 < 0.001: pts, uv, ns = pts[:3], uv[:3], [na, nb, nb]
            else: ns = [na, nb, nb, na]
            s.face(pts, m, ((ca + cb) / 2, (sa + sb) / 2, inc), uv, ns)
        if tampa and r2 > 0.001: s.face([(cx + r2 * math.cos(2 * math.pi * i / n), cy + r2 * math.sin(2 * math.pi * i / n), z + h) for i in range(n)], topo or m, (0, 0, 1))
        if fundo: s.face([(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)], m, (0, 0, -1))

    def viga(s, a, b, e, m):
        """barra quadrada de espessura e entre dois pontos quaisquer"""
        d = norm(V(b, a))
        u = norm(X(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)))
        w = X(d, u)
        e /= 2
        c = [(-e, -e), (e, -e), (e, e), (-e, e)]
        at = lambda p, q: tuple(p[i] + u[i] * q[0] + w[i] * q[1] for i in range(3))
        L = math.dist(a, b)
        for i in range(4):
            q, r = c[i], c[(i + 1) % 4]
            nn = tuple(u[k] * (q[0] + r[0]) + w[k] * (q[1] + r[1]) for k in range(3))
            s.face([at(a, q), at(a, r), at(b, r), at(b, q)], m, nn, [(0, 0), (e * 2, 0), (e * 2, L), (0, L)])
        s.face([at(a, q) for q in c], m, tuple(-k for k in d))
        s.face([at(b, q) for q in c], m, d)

    def telhado4(s, cx, cy, z, w, d, h, m, beiral=0.6):
        """quatro aguas"""
        a, b = w / 2 + beiral, d / 2 + beiral
        if a >= b: r1, r2 = (cx - (a - b) * 0.9, cy, z + h), (cx + (a - b) * 0.9, cy, z + h)
        else: r1, r2 = (cx, cy - (b - a) * 0.9, z + h), (cx, cy + (b - a) * 0.9, z + h)
        p = [(cx - a, cy - b, z), (cx + a, cy - b, z), (cx + a, cy + b, z), (cx - a, cy + b, z)]
        if a >= b: fs = [([p[0], p[1], r2, r1], (0, -1)), ([p[1], p[2], r2], (1, 0)), ([p[2], p[3], r1, r2], (0, 1)), ([p[3], p[0], r1], (-1, 0))]
        else: fs = [([p[0], p[1], r1], (0, -1)), ([p[1], p[2], r2, r1], (1, 0)), ([p[2], p[3], r2], (0, 1)), ([p[3], p[0], r1, r2], (-1, 0))]
        for pts, (nx, ny) in fs:
            run = b if ny else a
            inc = math.hypot(run, h) / h
            s.face(pts, m, (nx * h, ny * h, run), [((q[0] if ny else q[1]), -(q[2] - z) * inc) for q in pts])
        s.face(p, 'branco', (0, 0, -1))
        for (cx2, cy2, w2, d2) in ((cx, cy - b, 2 * a, .12), (cx, cy + b, 2 * a, .12), (cx - a, cy, .12, 2 * b), (cx + a, cy, .12, 2 * b)):
            s.caixa(cx2, cy2, z - .12, w2, d2, .2, 'branco', fundo=True)

    def telhado2(s, cx, cy, z, w, d, h, m, parede, beiral=0.6):
        """duas aguas, cumeeira no eixo X"""
        a, b = w / 2 + beiral, d / 2 + beiral
        inc = math.hypot(b, h) / b
        for q in (-1, 1):
            pts = [(cx - a, cy + q * b, z), (cx + a, cy + q * b, z), (cx + a, cy, z + h), (cx - a, cy, z + h)]
            s.face(pts, m, (0, q * h, b), [(p[0], abs(p[1] - cy) * inc) for p in pts])
            s.face(pts, 'branco', (0, -q * h, -b))
            s.face([(cx + q * w / 2, cy - d / 2, z), (cx + q * w / 2, cy + d / 2, z), (cx + q * w / 2, cy, z + h * d / 2 / b)], parede, (q, 0, 0))
        s.caixa(cx, cy, z - .02, w, d, .04, parede)

    def janela(s, x, y, z, w, h, lado, mold='branco', vidro='vidro'):
        """centro x,y na parede; lado S N W E"""
        nx, ny = dict(S=(0, -1), N=(0, 1), W=(-1, 0), E=(1, 0))[lado]
        ew, ed = (w, .1) if ny else (.1, w)
        s.caixa(x, y, z - .1, ew + (.2 if ny else 0), ed + (0 if ny else .2), h + .2, mold, fundo=True)
        s.caixa(x + nx * .04, y + ny * .04, z, ew, ed, h, vidro)
        s.caixa(x + nx * .08, y + ny * .08, z, *((.06, .1) if ny else (.1, .06)), h, mold)

    def fachada(s, w, d, z, andar, n, jw, jh, passo, lados='SNWE', mold='branco', pula=None, peit=.95):
        for k in range(n):
            zz = z + k * andar + peit
            for L in lados:
                comp = w if L in 'SN' else d
                q = max(1, int((comp - 1.0) / passo))
                for i in range(q):
                    o = (i - (q - 1) / 2) * passo
                    if pula and pula(L, k, o): continue
                    s.janela(*{'S': (o, -d / 2), 'N': (o, d / 2), 'W': (-w / 2, o), 'E': (w / 2, o)}[L], zz, jw, jh, L, mold)


# ================================================================== residencias
def casa(w, d, andares=1, tel=4, varanda=True, chamine=False, garagem=False):
    M = Malha()
    h = 3.0 * andares + .3
    M.caixa(0, 0, -1.6, w + .2, d + .2, 1.95, 'concreto')
    M.caixa(0, 0, .35, w, d, h - .35, 'parede')
    px = -w * .18
    pula = lambda L, k, o: L == 'S' and k == 0 and (abs(o - px) < 1.5 or (garagem and o > w / 2 - 4.6))
    M.fachada(w, d, .35, 3.0, andares, 1.4, 1.35, 2.9, pula=pula)
    M.caixa(px, -d / 2 - .02, .35, 1.3, .16, 2.35, 'branco')
    M.caixa(px, -d / 2 - .06, .35, 1.0, .16, 2.2, 'porta')
    M.caixa(px, -d / 2 - .6, -1.0, 1.8, 1.2, 1.32, 'concreto')
    M.caixa(px, -d / 2 - 1.35, -1.0, 1.8, .4, 1.15, 'concreto')
    if varanda:
        M.telhado2(px, -d / 2 - .55, 2.75, 2.2, 1.6, .5, 'telha', 'branco', .15)
        for q in (-1, 1): M.caixa(px + q * .95, -d / 2 - 1.1, .3, .14, .14, 2.45, 'branco')
    if garagem:
        M.caixa(w / 2 - 2.3, -d / 2 - .02, .0, 3.4, .14, 2.6, 'branco')
        M.caixa(w / 2 - 2.3, -d / 2 - .06, .0, 3.0, .14, 2.4, 'chapa')
    if tel == 4: M.telhado4(0, 0, h, w, d, 2.0 + d * .06, 'telha')
    else: M.telhado2(0, 0, h, w, d, 2.4, 'telha', 'parede')
    if chamine: M.caixa(w * .28, d * .15, h, .8, .8, 3.3, 'tijolo')
    if andares > 1: M.caixa(0, 0, 3.25, w + .14, d + .14, .18, 'branco')
    return M


def casa_4():
    M = casa(16, 7.5, 1, 4, garagem=True)
    N = Malha()
    M.caixa(-4.2, 4.4, -1.6, 7.6, 6.2, 1.95, 'concreto')
    M.caixa(-4.2, 4.4, .35, 7.4, 6, 2.95, 'parede')
    M.telhado4(-4.2, 4.0, 3.3, 7.4, 6.8, 2.2, 'telha')
    M.janela(-4.2, 7.4, 1.3, 1.6, 1.3, 'N')
    return centra(M, 0, -1.75)


def casa_nossa():
    """casa que o jogador compra: sala (frente), quarto (fundo) e garagem (direita, x de 2,4 a 7). Porta em x -4 a -3; garagem em x 2,9 a 6,5"""
    M = Malha(); e, h, z = .22, escala.H_CASA, .15; y0 = -5 + e / 2
    M.caixa(0, 0, -1.6, 14.2, 10.2, 1.75, 'piso_loja')
    P = lambda a, b, y, m='parede', z0=z, zh=h: M.caixa((a + b) / 2, y, z0, b - a, e, zh, m, fundo=True)
    P(-7, 7, 5 - e / 2)
    for x in (-7 + e / 2, 7 - e / 2): M.caixa(x, 0, z, e, 10, h, 'parede', fundo=True)
    for a, b in ((-7, -4), (-3, 2.9), (6.5, 7)): P(a, b, y0)
    P(-4, -3, y0, z0=2.25, zh=h - 2.1); P(2.9, 6.5, y0, z0=2.65, zh=h - 2.5)
    for a, b in ((-5, -2.5), (-1.5, 5)): M.caixa(2.4, (a + b) / 2, z, .15, b - a, h, 'branco', fundo=True)
    M.caixa(2.4, -2.0, 2.25, .15, 1.0, h - 2.1, 'branco', fundo=True)
    for a, b in ((-7, -.6), (.4, 2.4)): M.caixa((a + b) / 2, 1.2, z, b - a, .15, h, 'branco', fundo=True)
    M.caixa(-.1, 1.2, 2.25, 1.0, .15, h - 2.1, 'branco', fundo=True)
    M.caixa(0, 0, z + h, 14, 10, .2, 'branco', fundo=True); M.telhado4(0, 0, z + h + .2, 14, 10, 2.4, 'telha')
    for x, y in ((-2.3, -1.9), (-2.3, 3.1), (4.7, 0)): M.caixa(x, y, z + h - .07, 1.6, .4, .07, 'luz', fundo=True)
    M.janela(-.2, -5, 1.1, 2.2, 1.4, 'S'); M.janela(-5.6, -5, 1.1, 1.4, 1.4, 'S')
    for y in (-2.2, 3.0): M.janela(-7, y, 1.1, 1.6, 1.3, 'W')
    for x in (-4.5, .4): M.janela(x, 5, 1.1, 1.5, 1.3, 'N')
    M.caixa(-3.5, -5.6, -1.4, 1.8, 1.2, 1.45, 'concreto'); M.caixa(-3.5, -6.45, -1.4, 1.8, .5, 1.3, 'concreto')
    M.telhado2(-3.5, -5.72, 2.75, 2.2, 1.2, .5, 'telha', 'branco', .15)      # termina antes da parede (y -5): nao aparece na sala
    for q in (-1, 1): M.caixa(-3.5 + q * .95, -6.2, -.4, .14, .14, 3.15, 'branco')
    M.face([(2.9, -5.1, .15), (6.5, -5.1, .15), (6.5, -8.6, -.75), (2.9, -8.6, -.75)], 'concreto', (0, -.2, 1))
    for x, q in ((2.9, -1), (6.5, 1)): M.face([(x, -5.1, .15), (x, -8.6, -.75), (x, -8.6, -1.5), (x, -5.1, -1.5)], 'concreto', (q, 0, 0))
    return M


def quadro():
    M = Malha(); M.face([(0, -.5, 1), (0, .5, 1), (0, .5, 0), (0, -.5, 0)], 'fx', (1, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]); return M


def beco(rampas=None):
    """piso, muro e bueiro; y de 11,5 a 16,5, rampas nas duas pontas. rampas = {lado: (comprimento, descida)} troca a rampa padrao por uma macica"""
    M = Malha(); M.caixa(0, 14.0, -2.6, 18, 5.0, 2.6, 'concreto')
    for q in (-1, 1):
        if q not in (rampas or {}): M.face([(q * 9, 11.5, 0), (q * 9, 16.5, 0), (q * 15, 16.5, -1.8), (q * 15, 11.5, -1.8)], 'concreto', (q * .3, 0, 1)); continue
        c, h = rampas[q]; x, F = q * (9 + c), -2.7; M.face([(q * 9, 11.5, 0), (q * 9, 16.5, 0), (x, 16.5, -h), (x, 11.5, -h)], 'concreto', (q * h / c, 0, 1))      # macica: sem vao embaixo
        for y, n in ((11.5, -1), (16.5, 1)): M.face([(q * 9, y, 0), (x, y, -h), (x, y, F), (q * 9, y, F)], 'concreto', (0, n, 0))
        M.face([(x, 11.5, -h), (x, 16.5, -h), (x, 16.5, F), (x, 11.5, F)], 'concreto', (q, 0, 0))
    M.caixa(0, 16.4, -2.6, 18, .25, 5.3, 'cont_laranja'); M.caixa(0, 16.4, 2.7, 18.1, .35, .1, 'concreto', fundo=True)
    for x in (-9, -3, 3, 9): M.caixa(x, 16.4, -2.6, .4, .4, 5.45, 'concreto')
    M.caixa(0, 14.0, .0, .7, .7, .015, 'escuro'); M.caixa(-7.6, 15.9, 0, .8, .6, .5, 'cobre'); M.caixa(-6.9, 15.95, 0, .5, .5, .35, 'branco')
    for x, y, r in ((.2, 15.9, .3), (.75, 15.8, .24), (.45, 15.4, .2)): bola(M, (x, y, r * .8), r, 'escuro', int(x * 10))
    return M


PORTA_FUNDOS = (-1.35, 1.0)      # casa_roubo: onde comeca e a largura da porta dos fundos (quarto, entre o armario e a comoda)


def casa_roubo():
    """a casa_nossa das casas que dao para roubar: mesma planta, com porta nos fundos (quarto) e vaos de verdade nas janelas, com vidro transparente. Os degraus dos fundos descem 1,6 m: o que passa do chao fica enterrado"""
    M = Malha(); e, h, z = .22, escala.H_CASA, .15; pf, pl = PORTA_FUNDOS
    M.caixa(0, 0, -1.6, 14.2, 10.2, 1.75, 'piso_loja')

    def parede(lado, a, b, vaos):
        """vaos: (meio, largura, z de baixo, altura, tem vidro)"""
        fx = {'S': -5 + e / 2, 'N': 5 - e / 2, 'W': -7 + e / 2, 'E': 7 - e / 2}[lado]; deit = lado in 'SN'
        def cx(c, w, z0, al, m, esp=e): M.caixa(*((c, fx) if deit else (fx, c)), z0, *((w, esp) if deit else (esp, w)), al, m, fundo=True)
        p = a
        for c, w, z0, al, vid in sorted(vaos):
            cx((p + c - w / 2) / 2, c - w / 2 - p, z, h, 'parede'); p = c + w / 2
            if z0 > z: cx(c, w, z, z0 - z, 'parede')
            cx(c, w, z0 + al, z + h - z0 - al, 'parede')
            if vid:
                for q in (-1, 1): cx(c + q * (w / 2 - .035), .07, z0, al, 'branco', .3)
                for zz in (z0, z0 + al - .07): cx(c, w, zz, .07, 'branco', .3)
                cx(c, .05, z0, al, 'branco', .1); cx(c, w - .14, z0 + .07, al - .14, 'vidro_loja', .02)
        cx((p + b) / 2, b - p, z, h, 'parede')
    parede('S', -7, 7, [(-3.5, 1.0, z, 2.1, 0), (4.7, 3.6, z, 2.5, 0), (-.2, 2.2, 1.1, 1.4, 1), (-5.6, 1.4, 1.1, 1.4, 1)])
    parede('N', -7, 7, [(pf + pl / 2, pl, z, 2.1, 0), (-4.5, 1.5, 1.1, 1.3, 1), (.95, 1.4, 1.1, 1.3, 1)])
    parede('W', -5, 5, [(-2.2, 1.6, 1.1, 1.3, 1), (3.0, 1.6, 1.1, 1.3, 1)]); parede('E', -5, 5, [])
    for a, b in ((-5, -2.5), (-1.5, 5)): M.caixa(2.4, (a + b) / 2, z, .15, b - a, h, 'branco', fundo=True)
    M.caixa(2.4, -2.0, 2.25, .15, 1.0, h - 2.1, 'branco', fundo=True)
    for a, b in ((-7, -.6), (.4, 2.4)): M.caixa((a + b) / 2, 1.2, z, b - a, .15, h, 'branco', fundo=True)
    M.caixa(-.1, 1.2, 2.25, 1.0, .15, h - 2.1, 'branco', fundo=True)
    M.caixa(0, 0, z + h, 14, 10, .2, 'branco', fundo=True); M.telhado4(0, 0, z + h + .2, 14, 10, 2.4, 'telha')
    for x, y in ((-2.3, -1.9), (-2.3, 3.1), (4.7, 0)): M.caixa(x, y, z + h - .07, 1.6, .4, .07, 'luz', fundo=True)
    M.caixa(-3.5, -5.6, -1.4, 1.8, 1.2, 1.45, 'concreto'); M.caixa(-3.5, -6.45, -1.4, 1.8, .5, 1.3, 'concreto')
    M.telhado2(-3.5, -5.72, 2.75, 2.2, 1.2, .5, 'telha', 'branco', .15)
    for q in (-1, 1): M.caixa(-3.5 + q * .95, -6.2, -.4, .14, .14, 3.15, 'branco')
    M.face([(2.9, -5.1, .15), (6.5, -5.1, .15), (6.5, -8.6, -.75), (2.9, -8.6, -.75)], 'concreto', (0, -.2, 1))
    for x, q in ((2.9, -1), (6.5, 1)): M.face([(x, -5.1, .15), (x, -8.6, -.75), (x, -8.6, -1.5), (x, -5.1, -1.5)], 'concreto', (q, 0, 0))
    m = pf + pl / 2; M.caixa(m, 5.6, -1.6, 1.6, 1.0, 1.73, 'concreto'); M.caixa(m, 5.45, 2.4, 1.7, .9, .08, 'telha', fundo=True)      # patamar e cobertura da porta dos fundos
    for k in range(1, 9): M.caixa(m, 6.1 + .3 * k - .15, -1.6, 1.6, .3, 1.73 - .17 * k, 'concreto')
    return M


def cortina():
    """tres cilindros em volta da camera, com os riscos da chuva"""
    M = Malha()
    for r, n in ((1.6, 1), (3.4, 2), (7.0, 3)):
        for i in range(20):
            a, b = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
            M.face([(r * math.cos(a), r * math.sin(a), 6), (r * math.cos(b), r * math.sin(b), 6), (r * math.cos(b), r * math.sin(b), -5), (r * math.cos(a), r * math.sin(a), -5)], 'chuva', (-math.cos(a), -math.sin(a), 0), [(i / 20 * n, 0), ((i + 1) / 20 * n, 0), ((i + 1) / 20 * n, 1), (i / 20 * n, 1)])
    return M


def centra(M, dx, dy):
    M.v = [(a + dx, b + dy, c) for a, b, c in M.v]
    return M


def mansao():
    M = casa(20, 9.5, 2, 4, garagem=True, chamine=True)
    M.caixa(0, -5.4, 6.0, 7, 1.6, .25, 'branco', fundo=True)
    for x in (-3.2, -1.1, 1.1, 3.2): M.cilindro(x, -5.9, -.5, .2, 6.5, 'branco', 10)
    M.caixa(0, 5.2, -1.0, 9, 2.2, 1.15, 'calcada')
    M.caixa(5, 7.6, -.8, 7.6, 3.6, .95, 'calcada')
    M.caixa(5, 7.6, .0, 6.6, 2.7, .17, 'piscina')
    return centra(M, 0, -1.2)


# ================================================================== predios
def predio(w, d, andares, parede='parede', sacadas=False):
    M = Malha()
    A = 3.2
    M.caixa(0, 0, -1.6, w + .3, d + .3, 1.75, 'concreto')
    M.caixa(0, 0, .15, w - .5, d - .5, 4.0, 'escuro')
    for x in [(-w / 2 + .35) + i * (w - .7) / 4 for i in range(5)]: M.caixa(x, -d / 2 + .3, .15, .55, .6, 4.0, 'concreto')
    for i in range(4):
        x = (i - 1.5) * (w - .7) / 4
        M.caixa(x, -d / 2 + .22, .5, (w - .7) / 4 - .7, .1, 3.2, 'vidro')
    M.caixa(0, -d / 2 - .45, 3.7, w * .94, 1.3, .16, 'toldo', fundo=True)
    M.caixa(0, 0, 4.15, w, d, A * andares, parede, fundo=True)
    M.fachada(w, d, 4.15, A, andares, 1.7, 1.6, 3.0)
    for k in range(andares): M.caixa(0, 0, 4.15 + k * A, w + .16, d + .16, .2, 'branco')
    if sacadas:
        for k in range(andares):
            for x in (-w * .28, w * .28):
                M.caixa(x, -d / 2 - .7, 4.15 + k * A, 4, 1.5, .18, 'concreto', fundo=True)
                M.caixa(x, -d / 2 - 1.4, 4.3 + k * A, 4, .08, .95, 'vidro')
    t = 4.15 + A * andares
    for x, y, ww, dd in ((0, -d / 2, w, .3), (0, d / 2, w, .3), (-w / 2, 0, .3, d), (w / 2, 0, .3, d)): M.caixa(x, y, t, ww + .3, dd, 1.0, parede)
    M.caixa(-w * .2, d * .15, t, 4, 3.6, 2.6, parede)
    M.caixa(w * .22, d * .1, t, 1.8, 1.4, 1.2, 'chapa')
    M.caixa(w * .22, -d * .2, t, 1.8, 1.4, 1.2, 'chapa')
    M.cilindro(w * .02, d * .3, t, 1.0, 2.2, 'chapa', 12)
    return M


def sobrado():
    M = Malha()
    w, d = 16, 12
    M.caixa(0, 0, -1.6, w + .2, d + .2, 1.75, 'concreto')
    M.caixa(0, 0, .15, w, d, 6.9, 'parede')
    for x in (-5.2, 0, 5.2):
        M.caixa(x, -6.02, .15, 4.2, .12, 2.9, 'branco')
        M.caixa(x, -6.07, .3, 3.9, .12, 2.6, 'vidro')
        M.caixa(x, -6.12, .15, .1, .1, 2.8, 'branco')
        q = [(x - 2.3, -6.05, 3.6), (x + 2.3, -6.05, 3.6), (x + 2.3, -7.5, 3.0), (x - 2.3, -7.5, 3.0)]
        M.face(q, 'toldo', (0, -.4, 1))
        M.face(q, 'toldo', (0, .4, -1))
        M.caixa(x, -7.5, 2.75, 4.6, .04, .27, 'toldo')
    M.fachada(w, d, 3.7, 3.2, 1, 1.5, 1.5, 2.9)
    M.fachada(w, d, .35, 3.2, 1, 1.4, 1.3, 3.2, 'NWE')
    M.caixa(0, 0, 3.75, w + .2, d + .2, .2, 'branco')
    M.caixa(0, 0, 7.05, w + .5, d + .5, .3, 'branco', fundo=True)
    M.telhado4(0, 0, 7.35, w - .8, d - .8, 2.2, 'telha')
    return M


# mesas das lojas de comida (x, y no local da loja). As cadeiras ficam a CADEIRA metros para cada lado em x.
# Usado tambem por Ferramentas/cidade/3_povoar.py para sentar os clientes.
MESAS = [(-5.4, -3.6), (-5.4, -1.1), (-5.4, 1.4), (5.4, -3.6), (5.4, -1.1)]
CADEIRA = .74


def mesa(M, x, y, z):
    """mesa quadrada com duas cadeiras, pratos e copos"""
    M.caixa(x, y, z + .72, .84, .84, .04, 'madeira_clara', fundo=True)
    M.cilindro(x, y, z + .03, .05, .69, 'escuro', 10)
    M.cilindro(x, y, z, .28, .03, 'escuro', 16)
    for q in (-1, 1):
        cx = x + q * CADEIRA
        M.caixa(cx, y, z + .41, .42, .42, .045, 'toldo', fundo=True)
        M.caixa(cx + q * .2, y, z + .6, .035, .42, .36, 'toldo', fundo=True)
        for a in (-.18, .18):
            for b in (-.18, .18): M.caixa(cx + a, y + b, z, .035, .035, .41 if a * q < 0 else .8, 'escuro')
        M.cilindro(x + q * .22, y, z + .76, .13, .012, 'branco', 18)
        M.cilindro(x + q * .22, y, z + .772, .1, .022, 'amarelo', 14)
        for i in range(4): M.cilindro(x + q * .22 + .055 * math.cos(i * 1.57), y + .055 * math.sin(i * 1.57), z + .794, .022, .005, 'vermelho', 8)
        M.cilindro(x + q * .2, y + .24, z + .76, .032, .13, 'vermelho', 10, .038)


def telhado(M, w, d, h): M.caixa(-w * .25, 1.5, h + .35, 1.6, 1.3, 1.0, 'chapa'); return M      # ar-condicionado em cima; teto e luzes de dentro: roubo/3p_lojas.py


def loja(comida=False, fundos=False, moveis=False):
    """loja com interior: da para entrar"""
    M = Malha()
    w, d, h = 14.0, 11.0, escala.H_LOJA
    M.caixa(0, 0, -1.6, w + .3, d + .3, 1.72, 'piso_loja')
    e = .3
    if fundos:                               # vao da porta que da no corredor dos fundos (x de -3,5 a -2,5)
        for a, b in ((-w / 2, -3.5), (-2.5, w / 2)): M.caixa((a + b) / 2, d / 2 - e / 2, .12, b - a, e, h, 'parede', fundo=True)
        M.caixa(-3, d / 2 - e / 2, 2.22, 1.0, e, h - 2.1, 'parede', fundo=True)
    else: M.caixa(0, d / 2 - e / 2, .12, w, e, h, 'parede', fundo=True)
    for q in (-1, 1): M.caixa(q * (w / 2 - e / 2), 0, .12, e, d, h, 'parede', fundo=True)
    M.caixa(0, 0, h, w - .2, d - .2, .35, 'concreto', fundo=True)
    for x, y, ww, dd in ((0, -d / 2 + .15, w, .3), (0, d / 2 - .15, w, .3), (-w / 2 + .15, 0, .3, d), (w / 2 - .15, 0, .3, d)): M.caixa(x, y, h + .12, ww, dd, 1.0, 'parede')
    # frente: vitrines e vao da porta (2,6 m)
    M.caixa(0, -d / 2 + e / 2, 3.1, w, e, h - 3.0, 'parede', fundo=True)
    for q in (-1, 1):
        M.caixa(q * (w / 2 - .5), -d / 2 + e / 2, .12, 1.0, e, 3.0, 'parede')
        M.caixa(q * 1.5, -d / 2 + e / 2, .12, .3, e, 3.0, 'branco')
        M.caixa(q * 3.8, -d / 2 + e / 2, .12, 4.5, e, .7, 'parede')
        M.caixa(q * 3.85, -d / 2 + e / 2, .82, 4.4, .06, 2.3, 'vidro_loja')
        M.caixa(q * 3.85, -d / 2 + e / 2, .82, .1, .14, 2.3, 'branco')
    t = [(-w / 2 + .3, -d / 2, 3.55), (w / 2 - .3, -d / 2, 3.55), (w / 2 - .3, -d / 2 - 1.5, 3.05), (-w / 2 + .3, -d / 2 - 1.5, 3.05)]
    M.face(t, 'toldo', (0, -.3, 1))
    M.face(t, 'toldo', (0, .3, -1))
    M.caixa(0, -d / 2 - 1.5, 2.8, w - .6, .05, .26, 'toldo')
    M.caixa(0, -d / 2 - .1, 3.75, w * .86, .25, 1.35, 'placa', fundo=True)
    # interior
    M.caixa(1.5, 2.64, .12, 7.0, .7, .1, 'escuro'); M.caixa(1.5, 2.6, .22, 7.0, .8, .95, 'porta', fundo=True)      # balcao: corpo 'porta' e tampo 'marmore' trocam de material por loja
    for i in range(7): M.caixa(-1.5 + i, 2.185, .32, .9, .03, .76, 'porta', fundo=True)
    M.caixa(1.5, 2.55, 1.17, 7.3, 1.0, .07, 'marmore', fundo=True)
    if not moveis: return telhado(M, w, d, h)
    if comida:
        for x, y in MESAS: mesa(M, x, y, .12)
    else:
        for q in (-1, 1): M.caixa(q * (w / 2 - .75), -.6, .12, .7, 5.0, .12, 'porta')
        for q in (-1, 1):
            for z in (.7, 1.3, 1.9): M.caixa(q * (w / 2 - .7), -.6, z, .7, 5.0, .06, 'porta', fundo=True)
            for y in (-3.05, 1.85): M.caixa(q * (w / 2 - .7), y, .12, .7, .06, 2.2, 'porta')
            for i in range(6):
                for z in (.24, .76, 1.36):
                    if z == 1.36 and i < 3: continue        # espaco livre para a mercadoria roubavel (VENDE em roubo/3_becos.py)
                    M.caixa(q * (w / 2 - .7), -2.6 + i * .8, z, .4, .45, .36, ('toldo', 'branco', 'escuro')[(i + int(z * 3)) % 3])
    M.caixa(1.5, d / 2 - .55, .12, 7, .4, 2.3, 'escuro')
    for i in range(5): M.caixa(-1.3 + i * 1.4, d / 2 - .78, 1.2, 1.0, .06, .7, 'toldo')
    for x in (-3, 3):
        for y in (-2, 2.4): M.caixa(x, y, h - .08, 2.4, .5, .08, 'luz', fundo=True)
    M.caixa(-w * .25, 1.5, h + .35, 1.6, 1.3, 1.0, 'chapa')
    return M


def parede_redonda(M, x0, x1, xb, ya, yb, za, zb, cy, cz, r, rb, m, n=48):
    """parede de x0 a x1 (y de ya a yb, z de za a zb) com um furo redondo (centro cy, cz, raio r) e um aro ate xb, por fora, de raio rb: fecha os cantos em volta de uma porta redonda"""
    A = sorted({2 * math.pi * k / n for k in range(n)} | {math.atan2(z - cz, y - cy) % (2 * math.pi) for y in (ya, yb) for z in (za, zb)}); A.append(A[0] + 2 * math.pi)
    c = lambda x, a, q: (x, cy + q * math.cos(a), cz + q * math.sin(a))
    def b(x, a): u, v = math.cos(a), math.sin(a); k = min(((yb - cy) / u if u > 1e-9 else (ya - cy) / u if u < -1e-9 else 1e9), ((zb - cz) / v if v > 1e-9 else (za - cz) / v if v < -1e-9 else 1e9)); return c(x, a, k)
    for a, d in zip(A, A[1:]):
        if d - a < 1e-6: continue
        g = (a + d) / 2; dentro = (0, -math.cos(g), -math.sin(g))
        M.face([c(x0, a, r), b(x0, a), b(x0, d), c(x0, d, r)], m, (-1, 0, 0)); M.face([c(x1, a, r), b(x1, a), b(x1, d), c(x1, d, r)], m, (1, 0, 0))
        M.face([c(x0, a, r), c(xb, a, r), c(xb, d, r), c(x0, d, r)], m, dentro); M.face([c(xb, a, r), c(xb, a, rb), c(xb, d, rb), c(xb, d, r)], m, (1, 0, 0)); M.face([c(x1, a, rb), c(xb, a, rb), c(xb, d, rb), c(x1, d, rb)], m, (0, math.cos(g), math.sin(g)))


def dentro_banco(M):
    """saguao: guiches, fila, bancos de espera, caixas eletronicos e a porta do cofre ao fundo"""
    z = 1.22
    M.caixa(0, 5.2, z, 16, .8, 1.08, 'porta')
    M.caixa(0, 5.1, z + 1.08, 16.3, 1.1, .07, 'branco', fundo=True)
    for i in range(5):
        x = -8 + i * 4
        M.caixa(x, 5.2, z + 1.15, .12, .9, 1.25, 'branco')
        if i < 4:
            M.caixa(x + 2, 5.35, z + 1.4, 3.8, .04, .95, 'vidro_loja')
            M.caixa(x + 2.7, 5.75, z + 1.0, .5, .08, .4, 'escuro')
    M.caixa(-11.3, 5.2, z, 6.6, .25, 5.3, 'marmore')
    for a, b in ((8.0, 9.0), (10.0, 14.6)): M.caixa((a + b) / 2, 5.2, z, b - a, .25, 5.3, 'marmore')        # porta dos funcionarios em x de 9 a 10
    M.caixa(9.5, 5.2, z + 2.1, 1.0, .25, 3.2, 'marmore', fundo=True)
    for x in (-6, -4, -2, 0, 2):
        for y in (.6, 2.2):
            M.cilindro(x, y, z, .16, .03, 'escuro', 14); M.cilindro(x, y, z, .028, .95, 'cobre', 10)
            if x < 2: M.caixa(x + 1, y, z + .86, 2, .015, .06, 'vermelho', fundo=True)
    for y in (-2.5, .2):
        M.caixa(12.6, y, z + .38, .7, 2.2, .1, 'azul_claro', fundo=True); M.caixa(12.95, y, z + .48, .08, 2.2, .5, 'azul_claro')
        for k in (-.9, .9): M.caixa(12.6, y + k, z, .5, .06, .38, 'escuro')
    for i in range(4):
        y = -3.6 + i * 1.5
        M.caixa(-14.1, y, z, .8, .85, 1.75, 'azul_claro'); M.caixa(-13.68, y, z + 1.05, .05, .5, .4, 'escuro'); M.caixa(-13.6, y, z + .85, .25, .6, .06, 'chapa', fundo=True)
    # sala do cofre, atras do saguao: a porta gigante fica na parede de x=3,9 (y de 12,25 a 14,55), virada para a antessala
    M.caixa(-3.9, 13.0, z - .02, .3, 5.0, 4.2, 'concreto', fundo=True)
    for a, b in ((10.5, 12.25), (14.55, 15.5)): M.caixa(3.9, (a + b) / 2, z - .02, .4, b - a, 4.2, 'aco', fundo=True)
    M.caixa(3.9, 13.4, z + 2.6, .4, 2.3, 1.58, 'aco', fundo=True); parede_redonda(M, 3.7, 4.1, 4.28, 12.25, 14.55, z - .02, z + 2.6, 13.355, z + 1.265, 1.08, 1.2, 'aco')      # a porta redonda (roubo/3_becos.py, cofre_banco) encosta no aro
    M.caixa(0, 15.4, z - .02, 8.1, .3, 4.2, 'concreto', fundo=True); M.caixa(0, 13.0, z + 4.18, 8.1, 5.0, .25, 'concreto', fundo=True); M.caixa(0, 13.0, -1.6, 8.1, 5.0, 2.82, 'concreto')
    for h in (.45, 1.1, 1.75):              # prateleiras nas tres paredes, tampo a z + h + .05
        M.caixa(-3.45, 13.0, z + h, .6, 4.5, .05, 'aco', fundo=True); M.caixa(.0, 14.95, z + h, 6.3, .6, .05, 'aco', fundo=True); M.caixa(.0, 10.8, z + h, 6.3, .6, .05, 'aco', fundo=True)
    for x in (-3.13, -1.05, 1.05, 3.13):
        for y in (14.95, 10.8): M.caixa(x, y, z, .05, .6, 2.2, 'aco')
    for y in (12.2, 13.7): M.caixa(-3.45, y, z, .6, .05, 2.2, 'aco')
    M.caixa(-.6, 12.9, z + .8, 2.6, 1.3, .06, 'aco', fundo=True)                                    # mesa do dinheiro, tampo a z + .86
    for a in (-1.2, 1.2):
        for b in (-.55, .55): M.caixa(-.6 + a, 12.9 + b, z, .08, .08, .8, 'aco')
    M.caixa(-.6, 12.9, z + 4.1, 2.4, .4, .07, 'luz', fundo=True)


def dentro_museu(M):
    """galeria: quadros nas paredes, vitrines e esculturas em pedestais"""
    z = 1.22
    tons = ['azul_claro', 'vermelho', 'amarelo', 'cont_verde', 'cobre', 'cont_laranja']
    for i in range(6):
        x = -11.5 + i * 4.6
        M.caixa(x, 10.03, z + 1.0, 2.3, .1, 1.7, 'porta', fundo=True); M.caixa(x, 9.99, z + 1.12, 2.06, .1, 1.46, tons[i], fundo=True)
        M.caixa(x + .3, 9.95, z + 1.3, .7, .06, .8, tons[(i + 2) % 6], fundo=True); M.caixa(x - .5, 9.95, z + 1.25, .5, .05, .4, 'branco', fundo=True)
    for q in (-1, 1):
        for i in range(3):
            y = -2.5 + i * 4
            M.caixa(q * 14.53, y, z + 1.0, .1, 2.2, 1.6, 'porta', fundo=True); M.caixa(q * 14.49, y, z + 1.12, .1, 1.96, 1.36, tons[(i + 3 + q) % 6], fundo=True)
    for k, x in enumerate((-9, -4.5, 4.5, 9)):
        M.caixa(x, 3, z, 1.1, 1.1, 1.0, 'marmore')
        if k % 2:
            M.cilindro(x, 3, z + 1.0, .3, .12, 'cobre', 18); M.cilindro(x, 3, z + 1.12, .12, .5, 'cobre', 14, .3); M.cilindro(x, 3, z + 1.62, .3, .35, 'cobre', 18, .22)
        else:
            M.cilindro(x, 3, z + 1.0, .2, .1, 'amarelo', 16); M.cilindro(x, 3, z + 1.1, .06, .25, 'amarelo', 12); M.cilindro(x, 3, z + 1.35, .1, .4, 'amarelo', 16, .28)
        for a, b, w, d in ((0, -.53, 1.08, .02), (0, .53, 1.08, .02), (-.53, 0, .02, 1.08), (.53, 0, .02, 1.08)): M.caixa(x + a, 3 + b, z + 1.0, w, d, 1.15, 'vidro_loja')
        for a in (-1.1, 1.1):
            for b in (-1.1, 1.1): M.cilindro(x + a, 3 + b, z, .03, .9, 'cobre', 8)
        for s in (-1.1, 1.1):
            M.caixa(x, 3 + s, z + .82, 2.2, .015, .05, 'vermelho', fundo=True); M.caixa(x + s, 3, z + .82, .015, 2.2, .05, 'vermelho', fundo=True)
    M.cilindro(0, 3.2, z, 1.5, .5, 'marmore', 28); M.cilindro(0, 3.2, z + .5, .5, 2.4, 'branco', 20, .3); M.cilindro(0, 3.2, z + 2.9, .55, .5, 'cobre', 20, .1)
    M.caixa(5.5, -3.0, z, 2.6, .8, 1.05, 'porta'); M.caixa(5.5, -3.0, z + 1.05, 2.8, 1.0, .06, 'branco', fundo=True)

def banco(museu=False):
    M = Malha()
    w, d = 30, 18
    M.caixa(0, 1.5, -1.6, w + 1, d + 1, 2.8, 'marmore')
    for i in range(6): M.caixa(0, -8.0 - i * .4, -1.6, 17, .8, 2.8 - (i + 1) * .19, 'marmore')
    # casca oca: da para entrar pela porta da frente (vao de 3 m)
    e = .4
    # vao de x 9 a 10: no museu leva aos fundos, no banco leva a antessala do cofre (roubo/3_becos.py)
    M.caixa(-3, 10.5 - e / 2, 1.2, w - 6, e, 9.0, 'marmore'); M.caixa(12.5, 10.5 - e / 2, 1.2, 5, e, 9.0, 'marmore'); M.caixa(9.5, 10.5 - e / 2, 3.32, 1.0, e, 6.88, 'marmore', fundo=True)
    for q in (-1, 1):
        M.caixa(q * (w / 2 - e / 2), 2.5, 1.2, e, d - 2, 9.0, 'marmore')
        M.caixa(q * (w / 4 + .75), -5.5 + e / 2, 1.2, w / 2 - 1.5, e, 9.0, 'marmore')
    M.caixa(0, -5.5 + e / 2, 4.8, 3.0, e, 5.4, 'marmore', fundo=True)
    M.caixa(0, 2.5, 6.6, w - .8, d - 2.8, .3, 'branco', fundo=True)
    M.caixa(0, 2.5, 10.1, w - .1, d - 2.1, .1, 'concreto')
    M.caixa(0, 2.5, 1.2, w - .8, d - 2.8, .02, 'piso_loja')
    for x in (-9, -3, 3, 9):
        for y in (-1.5, 3.5): M.caixa(x, y, 6.53, 3.0, .6, .07, 'luz', fundo=True)
    dentro_museu(M) if museu else dentro_banco(M)
    for q, L in ((-w / 2, 'W'), (w / 2, 'E')):
        for y in (-2.6, 1.0, 4.6, 8.2):
            for z in (2.4, 6.6): M.janela(q, y, z, 1.6, 2.4, L)
    for x in (-12.6, -9.6, 9.6, 12.6):
        for z in (2.4, 6.6): M.janela(x, -5.5, z, 1.6, 2.4, 'S')
    for q in (-1, 1): M.caixa(q * 1.8, -5.55, 1.2, .6, .5, 4.2, 'branco')
    M.caixa(0, -5.55, 4.8, 4.2, .5, .6, 'branco', fundo=True)
    for i in range(6):
        x = -7.5 + i * 3
        M.caixa(x, -7.2, 1.2, 1.4, 1.4, .35, 'branco')
        M.cilindro(x, -7.2, 1.55, .55, 7.6, 'branco', 18, .46)
        M.caixa(x, -7.2, 9.15, 1.4, 1.4, .35, 'branco')
    M.caixa(0, -6.6, 9.5, 17.6, 3.0, 1.0, 'marmore', fundo=True)
    z, y0, y1 = 10.5, -8.2, -5.0
    M.face([(-9, y0, z), (9, y0, z), (0, y0, z + 2.9)], 'marmore', (0, -1, 0))
    M.face([(-9, y1, z), (9, y1, z), (0, y1, z + 2.9)], 'marmore', (0, 1, 0))
    for q in (-1, 1): M.face([(q * 9.4, y0 - .3, z - .13), (q * 9.4, y1, z - .13), (0, y1, z + 3.0), (0, y0 - .3, z + 3.0)], 'cobre', (q * .3, 0, 1))
    M.caixa(0, 2.5, 10.2, w + .8, d - 1.2, .6, 'branco', fundo=True)
    M.caixa(0, 3, 10.8, 14, 9, 1.6, 'marmore')
    M.cilindro(0, 3, 12.4, 4.2, 1.6, 'marmore', 24)
    for i in range(5):
        a, b = math.pi / 2 * i / 5, math.pi / 2 * (i + 1) / 5
        M.cilindro(0, 3, 14 + 4 * math.sin(a), 4.3 * math.cos(a), 4 * (math.sin(b) - math.sin(a)), 'cobre', 24, max(0, 4.3 * math.cos(b)) if i < 4 else 0, tampa=False)
    return M


def dentro_hospital(M):
    """recepcao: porta aberta na frente, bancos dos lados e o balcao com vidro (y -1,2), que fecha a passagem de parede a parede"""
    z = .15; M.caixa(0, -2.6, z, 8.4, 8.2, .015, 'piso_loja')
    for q in (-1, 1):      # vidros da frente, um de cada lado da porta de 2,4 m
        M.caixa(q * 2.55, -6.6, z + .06, 2.7, .05, 2.6, 'vidro_loja', fundo=True); M.caixa(q * 1.2, -6.6, z, .08, .1, 2.7, 'chapa'); M.caixa(q * 2.55, -6.6, z, 2.7, .1, .06, 'chapa')
        for k in range(3):      # cadeiras de espera encostadas na parede
            y = -4.9 + k * .75; M.caixa(q * 3.75, y, z + .42, .5, .62, .06, 'azul_claro', fundo=True); M.caixa(q * 4.02, y, z + .5, .06, .62, .5, 'azul_claro', fundo=True)
        M.caixa(q * 3.75, -4.15, z + .34, .08, 2.1, .08, 'chapa', fundo=True)
        for y in (-5.0, -3.3): M.caixa(q * 3.75, y, z, .3, .06, .36, 'chapa')
        M.cilindro(q * 3.65, -5.8, z, .2, .4, 'branco', 14); M.cilindro(q * 3.65, -5.8, z + .4, .28, .55, 'folha', 9, .08)
    M.caixa(0, -6.6, z + 2.66, 8.0, .12, 1.55, 'azul_claro', fundo=True)
    M.caixa(0, -1.2, z, 8.4, .7, 1.05, 'branco'); M.caixa(0, -1.55, z + .3, 8.4, .02, .16, 'vermelho', fundo=True); M.caixa(0, -1.2, z + 1.05, 8.4, .84, .05, 'madeira_clara', fundo=True)
    for q in (-1, 1): M.caixa(q * 2.475, -1.2, z + 1.1, 3.45, .04, 3.1, 'vidro_loja', fundo=True); M.caixa(q * .75, -1.2, z + 1.1, .05, .07, 3.1, 'chapa')
    M.caixa(0, -1.2, z + 1.72, 1.5, .04, 2.48, 'vidro_loja', fundo=True)
    M.caixa(1.1, -.98, z + 1.1, .5, .05, .36, 'escuro', fundo=True); M.caixa(1.1, -.98, z + 1.1, .12, .16, .03, 'escuro')      # monitor da recepcionista
    for zz in (.5, 1.0, 1.5, 2.0): M.caixa(-2.6, 1.3, z + zz, 2.2, .36, .04, 'madeira_clara', fundo=True)      # remedios
    for x in (-3.7, -1.5): M.caixa(x, 1.3, z, .05, .36, 2.3, 'branco')
    for i, zz in enumerate((.54, 1.04, 1.54)):
        for k in range(7): M.caixa(-3.5 + k * .3, 1.28, z + zz, .22, .2, .22 + .05 * ((k + i) % 3), ('branco', 'azul_claro', 'vermelho')[(k + 2 * i) % 3])
    M.caixa(2.4, 1.46, z, 1.0, .06, 2.1, 'porta', fundo=True); M.caixa(2.05, 1.41, z + 1.0, .1, .06, .04, 'chapa', fundo=True)
    M.caixa(.3, 1.46, z + 1.95, .8, .05, .24, 'vermelho', fundo=True); M.caixa(.3, 1.46, z + 1.67, .24, .055, .8, 'vermelho', fundo=True)
    for x, y in ((-2.2, -4.2), (2.2, -4.2), (0, .3)): M.caixa(x, y, 4.28, 1.6, .5, .07, 'luz', fundo=True)


def delegacia():
    """20 x 12, dois andares, frente em -y. Recepcao aberta no meio do terreo (x -4,2 a 4,2; y -6 a 2,4; z ,1 a 4,4), balcao em y -,6; o resto e fechado"""
    M = Malha()
    for q in (-1, 1): M.caixa(q * 7.1, 0, 0, 5.8, 12, 4.4, 'branco'); M.caixa(q * 7.15, 0, 0, 5.82, 12.12, .7, 'concreto', fundo=True)
    M.caixa(0, 4.2, 0, 8.4, 3.6, 4.4, 'branco'); M.caixa(0, 6.0, 0, 8.6, .12, .7, 'concreto', fundo=True); M.caixa(0, -1.8, 0, 8.4, 8.4, .1, 'concreto'); M.caixa(0, 0, 4.4, 20, 12, 2.6, 'branco', fundo=True)
    
    for q in (-1, 1): M.caixa(0, q * 6.03, 3.47, 20.16, .1, .43, 'azul_claro', fundo=True); M.caixa(q * 10.03, 0, 3.47, .1, 12.16, .43, 'azul_claro', fundo=True)      # faixa so por fora: a recepcao passa dela
    M.caixa(0, 0, 7.0, 20.5, 12.5, .35, 'concreto', fundo=True)
    for z in (1.1, 4.5):
        for x in (-8, -5.4, 5.4, 8): M.caixa(x, -6.03, z, 1.7, .08, 1.5, 'vidro', fundo=True); M.caixa(x, -6.08, z - .1, 1.9, .16, .1, 'concreto', fundo=True)
        for q in (-1, 1):
            for y in (-3.6, 0, 3.6): M.caixa(q * 10.03, y, z, .08, 1.7, 1.5, 'vidro', fundo=True)
    for x in (-1.6, 1.6): M.caixa(x, -6.03, 4.5, 2.2, .08, 1.5, 'vidro', fundo=True)
    for q in (-1, 1): M.caixa(q * 2.7, -8.0, 0, .4, .4, 3.0, 'branco'); M.caixa(q * 2.7, -8.3, 2.55, .3, .2, .3, 'luz', fundo=True)
    M.caixa(0, -7.2, 3.0, 6.4, 2.6, .3, 'azul_claro', fundo=True); M.caixa(0, -7.2, 0, 6.4, 2.6, .1, 'concreto'); M.caixa(0, -6.2, 6.35, 13.0, .3, .97, 'azul_claro', fundo=True)
    M.cilindro(-7.5, 2, 7.3, .06, 5.0, 'chapa', 8); M.cilindro(6.5, 3, 7.3, 1.1, .8, 'chapa', 14)
    # recepcao
    z = .1; M.caixa(0, -1.8, z, 8.4, 8.4, .015, 'piso_loja')
    for q in (-1, 1):
        M.caixa(q * 2.7, -5.9, z + .06, 3.0, .05, 2.6, 'vidro_loja', fundo=True); M.caixa(q * 1.2, -5.9, z, .08, .1, 2.7, 'chapa'); M.caixa(q * 2.7, -5.9, z, 3.0, .1, .06, 'chapa')
        for k in range(3): y = -4.6 + k * .75; M.caixa(q * 3.85, y, z + .42, .5, .62, .06, 'escuro', fundo=True); M.caixa(q * 4.12, y, z + .5, .06, .62, .5, 'escuro', fundo=True)
        M.caixa(q * 3.85, -3.85, z + .34, .08, 2.1, .08, 'chapa', fundo=True)
        for y in (-4.7, -3.0): M.caixa(q * 3.85, y, z, .3, .06, .36, 'chapa')
        M.caixa(q * 4.17, -1.8, z + 1.0, .05, 8.3, .16, 'azul_claro', fundo=True)
    M.caixa(0, -5.9, z + 2.66, 8.4, .12, 1.65, 'azul_claro', fundo=True)
    M.caixa(0, -.6, z, 8.4, .7, 1.05, 'branco'); M.caixa(0, -.96, z + .3, 8.4, .02, .16, 'azul_claro', fundo=True); M.caixa(0, -.6, z + 1.05, 8.4, .84, .05, 'madeira_clara', fundo=True)
    for q in (-1, 1): M.caixa(q * 2.475, -.6, z + 1.1, 3.45, .04, 3.2, 'vidro_loja', fundo=True); M.caixa(q * .75, -.6, z + 1.1, .05, .07, 3.2, 'chapa')
    M.caixa(0, -.6, z + 1.8, 1.5, .04, 2.5, 'vidro_loja', fundo=True)
    M.caixa(1.1, -.38, z + 1.1, .5, .05, .36, 'escuro', fundo=True); M.caixa(1.1, -.38, z + 1.1, .12, .16, .03, 'escuro')
    M.caixa(-4.17, -2.4, z + 1.25, .05, 1.7, 1.2, 'madeira_clara', fundo=True)      # quadro de procurados, com 4 cartazes
    for k in range(4): y = -3.0 + k * .4; M.caixa(-4.13, y, z + 1.45, .03, .3, .42, 'branco', fundo=True); M.caixa(-4.11, y, z + 1.58, .03, .17, .22, 'escuro', fundo=True)
    for x in (-3.0, -2.0): M.caixa(x, 2.1, z, .9, .5, 1.9, 'chapa'); [M.caixa(x, 1.84, z + .25 + .45 * k, .3, .04, .05, 'escuro', fundo=True) for k in range(4)]      # arquivos
    M.caixa(2.4, 2.37, z, 1.0, .06, 2.1, 'porta', fundo=True); return M


def hospital():
    M = Malha()
    M.caixa(0, 2, -1.6, 36.3, 15.3, 1.75, 'concreto')
    # recepcao aberta no meio do terreo (x -4,2 a 4,2; y -6,8 a 1,5; z ,15 a 4,35); o resto do predio e fechado
    for q in (-1, 1): M.caixa(q * 11.1, 2, .15, 13.8, 15, 4.2, 'branco')
    M.caixa(0, 5.5, .15, 8.4, 8, 4.2, 'branco'); M.caixa(0, 2, 4.35, 36, 15, 9.0, 'branco', fundo=True)
    M.v = [(a, b - 2, c) for a, b, c in M.v]
    M.fachada(36, 15, .3, 3.3, 4, 2.2, 1.5, 3.0, mold='chapa', pula=lambda L, k, o: L == 'S' and abs(o) < 4.6)
    M.v = [(a, b + 2, c) for a, b, c in M.v]
    M.caixa(0, -6, 4.37, 8.4, 1.6, 11.38, 'azul_claro', fundo=True); M.caixa(0, -7.0, -1.6, 8.4, 3.2, 1.75, 'concreto')
    for q in (-1, 1): M.caixa(q * 4.05, -6, .15, .3, 1.6, 4.2, 'azul_claro', fundo=True)
    dentro_hospital(M)
    M.caixa(0, -6.86, 10.6, 1.0, .16, 3.6, 'vermelho', fundo=True)
    M.caixa(0, -6.86, 11.9, 3.6, .16, 1.0, 'vermelho', fundo=True)
    M.caixa(0, -8.2, 3.5, 12, 3.4, .35, 'vermelho', fundo=True)
    for q in (-1, 1): M.caixa(q * 5.4, -9.4, -1, .35, .35, 4.5, 'branco')
    M.caixa(0, 2, 13.35, 36.4, 15.4, .5, 'azul_claro')
    M.cilindro(10, 2.5, 13.8, 5, .35, 'asfalto', 28)
    M.caixa(8.8, 2.5, 14.15, .7, 4.2, .03, 'branco'); M.caixa(11.2, 2.5, 14.15, .7, 4.2, .03, 'branco'); M.caixa(10, 2.5, 14.15, 2.4, .7, .03, 'branco')
    M.caixa(-10, 3, 13.8, 5, 4, 2.5, 'chapa')
    return M


def posto():
    M = Malha()
    M.caixa(0, 0, -1.4, 24, 18, 1.45, 'concreto')
    M.caixa(0, 6.2, .05, 13, 5.2, 3.8, 'parede')
    M.caixa(0, 6.2, 3.85, 13.6, 5.8, .5, 'toldo', fundo=True)
    for x in (-4.2, 0, 4.2): M.janela(x, 3.6, .5, 3.2, 2.4, 'S', 'branco')
    M.caixa(0, -3, 5.0, 18, 9, .9, 'branco', fundo=True)
    M.caixa(0, -3, 5.2, 18.1, 9.1, .5, 'toldo')
    for x in (-5.2, 5.2):
        M.caixa(x, -3, .05, 1.6, 6.4, .2, 'calcada')
        for y in (-5.4, -.6): M.caixa(x, y, .2, .4, .4, 4.9, 'branco')
        for y in (-4.1, -1.9):
            M.caixa(x, y, .25, .8, .6, 1.8, 'toldo')
            M.caixa(x, y, 1.25, .84, .45, .5, 'escuro')
            M.caixa(x, y, 2.05, .9, .7, .25, 'branco')
        M.caixa(x, -3, 4.93, 1.2, 5, .06, 'luz', fundo=True)
    M.caixa(10.4, -7.6, .05, .5, .4, 5.4, 'branco')
    M.caixa(10.4, -7.6, 5.4, 2.6, .5, 2.8, 'placa', fundo=True)
    return M


def concessionaria():
    M = Malha()
    M.caixa(0, 0, -1.4, 28, 18, 1.5, 'piso_loja')
    M.caixa(0, 4, .1, 26, 9.4, 5.6, 'parede')
    M.caixa(-2, -1.2, 5.2, 24, 9, .5, 'branco', fundo=True)
    M.caixa(-2, -5.5, 5.7, 24, .4, 1.1, 'placa')
    for i in range(7): M.caixa(-13.6 + i * 3.88, -5.2, .1, .2, .2, 5.1, 'branco')
    for i in range(6): M.caixa(-11.66 + i * 3.88, -.75, .4, 3.4, .1, 4.4, 'vidro')
    M.caixa(-8, -3.6, .1, 5.6, 3, .18, 'calcada'); M.caixa(0, -3.6, .1, 5.6, 3, .18, 'calcada')
    M.fachada(26, 17.4, 1.2, 4, 1, 2, 1.8, 3.6, 'N')
    return M


def hotel():
    M = predio(24, 16, 9, 'parede', True)
    M.caixa(0, -9.4, 3.8, 10, 3, .35, 'toldo', fundo=True)
    for q in (-1, 1): M.cilindro(q * 4.4, -10.3, -1, .22, 4.9, 'branco', 12)
    return M


# ================================================================== industria
def galpao(w, d, h, portas):
    M = Malha()
    M.caixa(0, 0, -1.6, w + .3, d + .3, 1.75, 'concreto')
    M.caixa(0, 0, .15, w, d, 1.0, 'concreto')
    M.caixa(0, 0, 1.15, w - .1, d - .1, h - 1.0, 'chapa')
    M.telhado2(0, 0, h + .15, w, d, d * .13, 'telhado_metal', 'chapa', .4)
    for i in range(portas):
        x = (i - (portas - 1) / 2) * (w / portas)
        M.caixa(x, -d / 2 - .03, .1, 5.0, .16, 4.7, 'amarelo')
        M.caixa(x, -d / 2 - .07, .1, 4.5, .16, 4.4, 'telhado_metal')
    n = int(w / 4)
    for i in range(n):
        for y, L in ((-d / 2, 'S'), (d / 2, 'N')): M.janela((i - (n - 1) / 2) * 4, y, h - 1.4, 2.6, .9, L, 'telhado_metal')
    for i in range(3): M.cilindro((i - 1) * w / 3.4, d * .22, h + d * .05, .5, 1.6 + d * .03, 'chapa', 10)
    return M


def fabrica():
    M = Malha()
    w, d, h = 44, 26, 9
    M.caixa(0, 0, -1.6, w + .3, d + .3, 1.75, 'concreto')
    M.caixa(4, 0, .15, 36, d, h, 'tijolo')
    for i in range(5):
        x0 = -14 + i * 7.2
        a, b, z = x0, x0 + 7.2, h + .15
        M.face([(a, -d / 2, z), (a, d / 2, z), (a, d / 2, z + 3), (a, -d / 2, z + 3)], 'vidro', (-1, 0, 0))
        M.face([(a, -d / 2, z + 3), (a, d / 2, z + 3), (b, d / 2, z), (b, -d / 2, z)], 'telhado_metal', (.4, 0, 1))
        for q in (-1, 1): M.face([(a, q * d / 2, z), (b, q * d / 2, z), (a, q * d / 2, z + 3)], 'tijolo', (0, q, 0))
    for i in range(7):
        for q, L in ((-1, 'S'), (1, 'N')):
            if L == 'S' and i in (2, 5): continue
            M.janela(-11 + i * 5, q * d / 2, 3.2, 3, 3.6, L, 'concreto')
    for i in (2, 5): M.caixa(-11 + i * 5, -d / 2 - .05, .1, 4.4, .2, 4.8, 'telhado_metal')
    M.caixa(-18, 0, .15, 8, 16, 5.5, 'chapa', topo='telhado_metal')
    for y in (-4.5, 4.5):
        M.cilindro(-18, y, 5.6, 1.5, 21, 'tijolo', 18, 1.05)
        for z in (20, 24): M.cilindro(-18, y, z, 1.35 - (z - 20) * .02, .9, 'vermelho', 18)
    M.cilindro(-18, 0, 5.6, 1.6, 4, 'chapa', 16)
    return M


def tanque(r, h):
    M = Malha()
    M.cilindro(0, 0, -1.4, r + .8, 1.6, 'concreto', 32)
    M.cilindro(0, 0, .2, r, h, 'branco', 32, tampa=False)
    for z in (h * .35, h * .7, h): M.cilindro(0, 0, z, r + .08, .22, 'chapa', 32)
    M.cilindro(0, 0, h + .2, r, r * .16, 'branco', 32, .4)
    for i in range(int(r * 6)):
        a, b = 2.0 * i / (r * 6), 2.0 * (i + 1) / (r * 6)
        z = .4 + h * i / (r * 6)
        M.caixa((r + .5) * math.cos(a), (r + .5) * math.sin(a), z, 1.0, .45, .08, 'amarelo', a, fundo=True)
        M.viga(((r + .95) * math.cos(a), (r + .95) * math.sin(a), z + 1), ((r + .95) * math.cos(b), (r + .95) * math.sin(b), z + 1 + h / (r * 6)), .07, 'amarelo')
    M.viga((-r - 3, 0, .9), (-r + .2, 0, .9), .5, 'chapa')
    return M


def refinaria():
    M = Malha()
    M.caixa(0, 0, -1.4, 30, 18, 1.55, 'concreto')
    for x, y, r, h in ((-10, 3, 1.3, 19), (-6, 3, 1.0, 14), (-2.5, 3, 1.5, 22), (3, 4, .9, 12)):
        M.cilindro(x, y, .15, r, h, 'chapa', 16)
        M.cilindro(x, y, h + .15, r, r * .8, 'chapa', 16, .25)
        for z in range(5, h, 5):
            M.cilindro(x, y, z, r + .9, .12, 'amarelo', 16, fundo=True)
            M.cilindro(x, y, z + .95, r + .9, .07, 'amarelo', 16, fundo=True)
    for z in (4.2, 6.2):
        for y in (-3, -2.2, -1.4): M.viga((-13, y, z), (13, y, z), .35, ('chapa', 'vermelho', 'amarelo')[int(-y) % 3])
    for i in range(6):
        for y in (-3.6, -.8): M.caixa(-12.5 + i * 5, y, .15, .3, .3, 6.6, 'telhado_metal')
        M.caixa(-12.5 + i * 5, -2.2, 3.9, .25, 3, .2, 'telhado_metal'); M.caixa(-12.5 + i * 5, -2.2, 5.9, .25, 3, .2, 'telhado_metal')
    M.caixa(9.5, 4, .15, 8, 6.5, 4, 'parede', topo='telhado_metal')
    M.janela(9.5, .75, 1.3, 4, 1.3, 'S')
    for x in (-9, -2, 5): M.cilindro(x, -6.6, .15, 1.6, 3.2, 'branco', 18)
    return M


def conteineres():
    M = Malha()
    cs = ['cont_azul', 'cont_vermelho', 'cont_verde', 'amarelo', 'cont_laranja']
    k = 0
    for y in (-3.4, -.6, 2.2):
        for x in (-3.3, 3.3):
            for z in range((k * 7 + 1) % 3 + 1):
                M.caixa(x, y, .02 + z * 2.62, 6.1, 2.44, 2.6, cs[(k * 3 + z * 2) % 5], fundo=True)
                q = 1 if x > 0 else -1
                for yy in (-.6, .6): M.caixa(x + q * 3.08, y + yy, .2 + z * 2.62, .06, 1.1, 2.3, 'telhado_metal')
            k += 1
    return M


def marina():
    M = Malha()
    M.caixa(0, 0, -1.6, 16, 12, 1.75, 'madeira')
    M.caixa(-2, 1.5, .15, 9, 7, 3.4, 'madeira_clara')
    M.telhado2(-2, 1.5, 3.55, 9, 7, 2.2, 'azul_claro', 'madeira_clara', .6)
    for x in (-4.6, .6): M.janela(x, -2, 1.1, 1.8, 1.3, 'S')
    M.caixa(-2, -2.05, .15, 1.4, .16, 2.4, 'porta')
    M.caixa(-2, -2.15, 2.75, 7.4, .2, .8, 'placa')
    for x in (-7.8, 7.8):
        for y in (-5.8, 0, 5.8): M.cilindro(x, y, -1.6, .18, 2.9, 'madeira', 8)
    return M


# ================================================================== pecas da cidade
def farol():
    M = Malha()
    M.cilindro(0, 0, -2.5, 6.5, 3.2, 'concreto', 28)
    z, h = .7, 4.2
    r = lambda q: 3.6 - q * .078
    for i in range(6): M.cilindro(0, 0, z + i * h, r(i * h), h, 'vermelho' if i % 2 else 'branco', 28, r((i + 1) * h), tampa=False)
    t = z + 6 * h
    M.cilindro(0, 0, t, 2.7, .35, 'escuro', 28, fundo=True)
    for i in range(16):
        a = 2 * math.pi * i / 16
        M.caixa(2.55 * math.cos(a), 2.55 * math.sin(a), t + .35, .07, .07, 1.0, 'escuro')
    M.cilindro(0, 0, t + 1.3, 2.6, .08, 'escuro', 28, fundo=True)
    M.cilindro(0, 0, t + .35, 1.35, 2.6, 'vidro', 14)
    M.cilindro(0, 0, t + .9, .5, 1.5, 'luz_farol', 12)
    M.cilindro(0, 0, t + 2.95, 1.8, 1.7, 'vermelho', 20, .15, fundo=True)
    M.cilindro(0, 0, t + 4.6, .06, 2, 'escuro', 6)
    M.caixa(0, -3.55, .7, 1.4, .5, 2.4, 'porta')
    M.caixa(8.5, 2, -1.5, 6, 5, 4.6, 'branco'); M.telhado4(8.5, 2, 3.1, 6, 5, 1.7, 'telha', .4)
    M.janela(8.5, -.5, 1, 1.4, 1.2, 'S')
    return M


def monumento():
    M = Malha()
    M.cilindro(0, 0, -1, 13, 1.25, 'calcada', 48)
    M.cilindro(0, 0, .25, 9, .5, 'marmore', 40)
    M.cilindro(0, 0, .75, 8.4, .06, 'piscina', 40)
    for i in range(3): M.cilindro(0, 0, .75 + i * .5, 5 - i * .9, .5, 'marmore', 28)
    M.caixa(0, 0, 2.2, 4.2, 4.2, 4.0, 'marmore'); M.caixa(0, 0, 6.2, 4.8, 4.8, .5, 'branco', fundo=True)
    M.cilindro(0, 0, 6.7, 1.25, 13, 'marmore', 22, .95)
    M.caixa(0, 0, 19.7, 3, 3, .6, 'branco', fundo=True)
    M.cilindro(0, 0, 20.3, .8, 2.0, 'cobre', 14, .5); M.cilindro(0, 0, 22.3, .62, 1.3, 'cobre', 14, .38); M.cilindro(0, 0, 23.65, .3, .6, 'cobre', 12, .22)
    M.viga((.4, 0, 23.2), (1.1, 0, 25.3), .22, 'cobre'); M.viga((-.4, 0, 23.2), (-1.0, 0, 22.0), .22, 'cobre')
    M.cilindro(1.12, 0, 25.2, .2, .55, 'luz_farol', 8, .02)
    for i in range(8):
        a = 2 * math.pi * i / 8 + .2
        M.caixa(11.3 * math.cos(a), 11.3 * math.sin(a), .25, 2.2, .6, .45, 'porta', a + math.pi / 2)
    return M


def guindaste():
    M = Malha()
    for x in (-5, 5):
        for y in (-4, 4):
            M.viga((x, y, 0), (x * .8, y * .75, 16), .9, 'cont_vermelho'); M.caixa(x, y, 0, 2.4, 1.2, 1.0, 'escuro')
        M.viga((x, -4, 5), (x * .9, 4, 11), .35, 'cont_vermelho'); M.viga((x * .93, -3.6, 5.5), (x * .93, 3.6, 5.5), .5, 'cont_vermelho')
    for y in (-3.4, 3.4): M.viga((-4.4, y, 11), (4.4, y, 11), .5, 'cont_vermelho')
    M.caixa(0, 0, 16, 9.5, 7.5, .8, 'cont_vermelho', fundo=True)
    M.cilindro(0, 0, 16.8, 2, 1.0, 'escuro', 18)
    M.caixa(0, 2, 17.8, 4.4, 7, 3.4, 'amarelo', fundo=True); M.caixa(1.3, -2.2, 18.3, 1.6, 1.6, 2.2, 'vidro', fundo=True)
    M.caixa(0, 6.4, 17.8, 4, 2.4, 2.6, 'concreto', fundo=True)
    tip = (0, -27, 40)
    for x in (-1.2, 1.2): M.viga((x, -1.4, 19), tip, .4, 'cont_vermelho')
    M.viga((0, 0, 21), tip, .35, 'cont_vermelho')
    for i in range(1, 9):
        t = i / 9
        q = lambda x, y, z: (x * (1 - t), y + (tip[1] - y) * t, z + (tip[2] - z) * t)
        M.viga(q(-1.2, -1.4, 19), q(1.2, -1.4, 19), .16, 'cont_vermelho'); M.viga(q(-1.2, -1.4, 19), q(0, 0, 21), .16, 'cont_vermelho'); M.viga(q(1.2, -1.4, 19), q(0, 0, 21), .16, 'cont_vermelho')
    M.viga((0, 3.5, 21), (0, 1.5, 29), .4, 'cont_vermelho'); M.viga((0, 1.5, 29), tip, .1, 'escuro')
    M.viga(tip, (0, -27, 9), .1, 'escuro'); M.caixa(0, -27, 7.6, .9, .5, 1.5, 'amarelo', fundo=True)
    return M


def poste():
    M = Malha()
    M.cilindro(0, 0, -.6, .2, .95, 'escuro', 10); M.cilindro(0, 0, .3, .09, 7.4, 'escuro', 8, .06)
    M.viga((0, 0, 7.6), (0, -2.2, 7.95), .09, 'escuro'); M.caixa(0, -2.4, 7.85, .32, .8, .14, 'escuro', fundo=True); M.caixa(0, -2.4, 7.82, .24, .6, .04, 'luz', fundo=True)
    return M


def coqueiro():
    M = Malha()
    p = [(0, 0, -.5)]
    for i in range(1, 8): p.append((.022 * i * i, 0, -.5 + i * 1.25))
    for i in range(7):
        a, b, r1, r2 = p[i], p[i + 1], .24 - i * .016, .24 - (i + 1) * .016
        for k in range(8):
            t0, t1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
            f = lambda q, r, t: (q[0] + r * math.cos(t), q[1] + r * math.sin(t), q[2])
            M.face([f(a, r1, t0), f(a, r1, t1), f(b, r2, t1), f(b, r2, t0)], 'tronco', (math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2), 0), [(k / 8, a[2]), ((k + 1) / 8, a[2]), ((k + 1) / 8, b[2]), (k / 8, b[2])], [(math.cos(t), math.sin(t), 0) for t in (t0, t1, t1, t0)])
    tx, ty, tz = p[-1]
    for i in range(13):
        a = 2 * math.pi * i / 13 + (i % 3) * .1
        alto = (.9, .45, .1)[i % 3]
        ca, sa = math.cos(a), math.sin(a)
        ant = None
        L = 3.7
        for j in range(8):
            t = j / 7
            r, z = L * t * (1 - .12 * t), tz + alto * math.sin(t * 2.2) * 1.4 - 2.3 * t * t * (1.3 - alto)
            lg = .62 * math.sin(math.pi * min(1, t * .93 + .07)) ** .6
            c = (tx + ca * r, ty + sa * r, z)
            e, d = (c[0] - sa * lg, c[1] + ca * lg, z - lg * .45), (c[0] + sa * lg, c[1] - ca * lg, z - lg * .45)
            if ant:
                for q in ([ant[0], c, e, ant[1]], [ant[0], c, d, ant[2]]): M.face(q, 'folha_coqueiro', (0, 0, 1), [(t, 0), (t, .1), (t, 1), (t, 1)], [norm((ca * .2, sa * .2, 1))] * 4)
            ant = (c, e, d)
    for i in range(5):
        a = 2 * math.pi * i / 5
        M.cilindro(tx + .26 * math.cos(a), ty + .26 * math.sin(a), tz - .42, .06, .13, 'porta', 8, .15, tampa=False); M.cilindro(tx + .26 * math.cos(a), ty + .26 * math.sin(a), tz - .29, .15, .16, 'porta', 8, .05)
    return M


def bola(M, c, r, m, sem, amassa=.16, achata=.85):
    """copa de folhas: esfera subdividida e amassada"""
    import random
    g = random.Random(sem)
    f = (1 + 5 ** .5) / 2
    vs = [norm(v) for v in ((-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1))]
    fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(2):
        meio, novas = {}, []
        def ac(a, b):
            k = (min(a, b), max(a, b))
            if k not in meio:
                vs.append(norm(tuple(vs[a][i] + vs[b][i] for i in range(3)))); meio[k] = len(vs) - 1
            return meio[k]
        for a, b, d in fs:
            x, y, z = ac(a, b), ac(b, d), ac(d, a)
            novas += [(a, x, z), (b, y, x), (d, z, y), (x, y, z)]
        fs = novas
    am = [1 + g.uniform(-amassa, amassa) for _ in vs]
    pt = [(c[0] + v[0] * r * k, c[1] + v[1] * r * k, c[2] + v[2] * r * k * achata) for v, k in zip(vs, am)]
    for t in fs:
        n = norm(tuple(sum(vs[i][k] for i in t) for k in range(3)))
        fn = norm(X(V(pt[t[2]], pt[t[0]]), V(pt[t[1]], pt[t[0]])))
        if P(fn, n) < 0: fn = tuple(-k for k in fn)
        M.face([pt[i] for i in t], m, n, ns=[norm(tuple(vs[i][k] * .45 + fn[k] * .55 for k in range(3))) for i in t])


def arvore(sem, h, copa, m1, m2):
    import random
    g = random.Random(sem)
    M = Malha()
    M.cilindro(0, 0, -.6, .3, h + .6, 'tronco', 9, .17)
    n = 6
    for i in range(n):
        a = 2 * math.pi * i / n + g.uniform(-.3, .3)
        q = copa * g.uniform(.42, .62)
        p = (q * math.cos(a), q * math.sin(a), h + g.uniform(-.25, .5))
        M.viga((0, 0, h * .72), (p[0] * .8, p[1] * .8, p[2]), .13, 'tronco')
        bola(M, p, copa * g.uniform(.48, .62), m1 if i % 3 else m2, sem * 10 + i)
    bola(M, (0, 0, h + copa * .6), copa * .72, m1, sem * 10 + 8)
    bola(M, (copa * .25, -copa * .15, h + copa * 1.05), copa * .45, m2, sem * 10 + 9)
    return M


def pinheiro():
    import random
    g = random.Random(4)
    M = Malha()
    M.cilindro(0, 0, -.6, .28, 3.0, 'tronco', 9, .2)
    for k in range(5):
        z, r, h = 1.5 + k * 1.45, 2.3 - k * .42, 2.5 - k * .12
        n = 14
        an = [(r * (1 + (.16 if i % 2 else -.12) + g.uniform(-.05, .05)), 2 * math.pi * i / n + k * .5, z + (-.22 if i % 2 else .12)) for i in range(n)]
        pt = [(q * math.cos(a), q * math.sin(a), zz) for q, a, zz in an]
        for i in range(n):
            a, b = pt[i], pt[(i + 1) % n]
            nm = (a[0] + b[0], a[1] + b[1], r)
            M.face([a, b, (0, 0, z + h)], 'folha_pinho', nm)
            M.face([a, b, (0, 0, z + .35)], 'folha_pinho', (0, 0, -1))
    return M


def arbusto():
    M = Malha()
    for i, (x, y, r) in enumerate(((0, 0, .85), (.75, .2, .6), (-.6, .35, .62), (.1, -.65, .58))): bola(M, (x, y, r * .55), r, 'folha_clara' if i % 2 else 'folha', 70 + i)
    return M


def barco():
    M = Malha()
    sec = [(-3.6, 1.15, .2), (-1, 1.3, .0), (1.5, 1.1, .0), (3.2, .55, .15), (4.3, .03, .5)]
    for (x0, w0, k0), (x1, w1, k1) in zip(sec, sec[1:]):
        for q in (-1, 1):
            M.face([(x0, q * w0, 1.0), (x1, q * w1, 1.0 + (.15 if x1 > 3 else 0)), (x1, q * w1 * .55, k1 - .5), (x0, q * w0 * .55, k0 - .5)], 'branco', (0, q, -.2))
        M.face([(x0, -w0, .82), (x1, -w1, .82), (x1, w1, .82), (x0, w0, .82)], 'madeira_clara', (0, 0, 1))
    M.caixa(-3.6, 0, -.3, .1, 2.2, 1.35, 'branco'); M.caixa(-3.85, 0, -.3, .5, .5, 1.6, 'escuro')
    M.caixa(-.2, 0, .82, 1.9, 1.6, .9, 'branco'); M.caixa(.75, 0, 1.7, .08, 1.5, .55, 'vidro'); M.caixa(-2.3, 0, .82, .6, 1.8, .45, 'azul_claro')
    return M


def navio():
    M = Malha()
    L, B = 62.0, 11.0
    sec = [(-L / 2, .85), (-L / 2 + 6, 1), (L / 2 - 14, 1), (L / 2 - 5, .6), (L / 2, .03)]
    for (x0, w0), (x1, w1) in zip(sec, sec[1:]):
        for q in (-1, 1):
            b = q * B / 2
            M.face([(x0, b * w0, 1), (x1, b * w1, 1), (x1, b * w1 * .85, -4), (x0, b * w0 * .85, -4)], 'cont_vermelho', (0, q, -.1))
            M.face([(x0, b * w0, 6), (x1, b * w1, 6), (x1, b * w1, 1), (x0, b * w0, 1)], 'azul_navio', (0, q, 0))
        M.face([(x0, -B / 2 * w0, 6), (x1, -B / 2 * w1, 6), (x1, B / 2 * w1, 6), (x0, B / 2 * w0, 6)], 'cont_verde', (0, 0, 1))
    M.face([(-L / 2, -B / 2 * .85, 6), (-L / 2, B / 2 * .85, 6), (-L / 2, B / 2 * .72, -4), (-L / 2, -B / 2 * .72, -4)], 'azul_navio', (-1, 0, 0))
    M.caixa(-24, 0, 6, 8, 9.4, 8, 'branco'); M.caixa(-23.4, 0, 14, 6, 10.6, 3, 'branco', fundo=True); M.caixa(-20.35, 0, 14.8, .1, 9.4, 1.3, 'vidro'); M.cilindro(-26, 0, 14, 1.2, 6, 'cont_vermelho', 14)
    cs = ['cont_azul', 'cont_vermelho', 'cont_verde', 'amarelo', 'cont_laranja']
    for i in range(5):
        for j in range(4):
            for k in range(1 + (i * 3 + j * 5) % 3): M.caixa(-15 + i * 6.5, -3.8 + j * 2.53, 6 + k * 2.62, 6.1, 2.44, 2.6, cs[(i + j * 2 + k * 3) % 5])
    return M


def tv_led():      # LED de 50 polegadas: tela de 1,107 x 0,623 m virada para -y
    M = Malha(); M.caixa(0, 0, .06, 1.12, .028, .645, 'escuro', fundo=True); M.caixa(0, -.0145, .079, 1.107, .003, .62, 'tela_led', fundo=True); M.caixa(0, .028, .10, .72, .034, .34, 'escuro', fundo=True); M.caixa(0, -.0165, .063, .06, .004, .008, 'chapa', fundo=True)
    for x in (-.36, .36): M.viga((x, -.11, .008), (x, 0, .068), .016, 'escuro'); M.viga((x, .11, .008), (x, 0, .068), .016, 'escuro')
    return M


def banco_praca():
    M = Malha()
    for x in (-.8, .8): M.caixa(x, 0, -.2, .1, .5, .65, 'escuro')
    for y in (-.18, 0, .18): M.caixa(0, y, .45, 2, .15, .05, 'porta', fundo=True)
    for z in (.65, .85): M.caixa(0, .27, z, 2, .05, .14, 'porta', fundo=True)
    return M


def giroflex():
    """barra de luz do carro de policia"""
    M = Malha()
    M.caixa(0, 0, 0, .24, 1.1, .04, 'escuro', fundo=True)
    for q, m in ((-1, 'giro_vermelho'), (1, 'giro_azul')):
        M.caixa(0, q * .33, .04, .2, .4, .1, m)
    M.caixa(0, 0, .04, .18, .24, .09, 'branco')
    return M


MODELOS = dict(
    giroflex=giroflex,
    casa_1=lambda: casa(12, 9.4), casa_2=lambda: casa(14, 9.4, 2, 4, chamine=True, garagem=True), casa_3=lambda: casa(10, 11.4, 2, 4), casa_4=casa_4, mansao=mansao,
    predio_1=lambda: predio(18, 14, 4), predio_2=lambda: predio(20, 16.5, 6, sacadas=True), predio_3=lambda: predio(17, 16, 9), sobrado=sobrado, loja=loja, loja_comida=lambda: loja(True), loja_fundos=lambda: loja(False, True), loja_comida_fundos=lambda: loja(True, True), banco=banco, museu=lambda: banco(True), hospital=hospital, posto=posto,
    concessionaria=concessionaria, hotel=hotel, galpao_1=lambda: galpao(28, 18.5, 7, 2), galpao_2=lambda: galpao(44, 23.5, 8.5, 3), fabrica=fabrica, tanque=lambda: tanque(9, 11), tanque_p=lambda: tanque(5, 9),
    refinaria=refinaria, conteineres=conteineres, marina=marina, farol=farol, monumento=monumento, guindaste=guindaste, poste=poste, coqueiro=coqueiro, arvore_1=lambda: arvore(1, 3.6, 2.3, 'folha', 'folha_clara'), arvore_2=lambda: arvore(2, 4.6, 2.0, 'folha_clara', 'folha'), pinheiro=pinheiro, arbusto=arbusto, barco=barco, navio=navio, banco_praca=banco_praca)


# ================================================================== saida para a Unreal
def salvar(M, caminho, mats, nanite=True, colisao=True, suave=False):
    """Malha -> StaticMesh em 'caminho'. mats: funcao nome -> material"""
    import unreal
    dm = unreal.new_object(unreal.DynamicMesh)
    b = unreal.GeometryScriptSimpleMeshBuffers()
    b.vertices = [unreal.Vector(x * 100, y * 100, z * 100) for x, y, z in M.v]
    b.normals = [unreal.Vector(*n) for n in M.n]
    b.uv0 = [unreal.Vector2D(u, v) for u, v in M.uv]
    b.vertex_colors = [unreal.LinearColor(*c) for c in M.cor]
    b.triangles = [unreal.IntVector(*t) for t in M.tri]
    b.tri_group_i_ds = [k for k in M.tm]
    unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm, b, 0)
    for k in range(1, len(M.mats)):
        unreal.GeometryScript_Materials.set_polygroup_material_id(dm, unreal.GeometryScriptGroupLayer(), k, k, False)
    return gravar(dm, caminho, [mats(m) for m in M.mats], M.mats, nanite, colisao)


def gravar(dm, caminho, materiais, nomes, nanite=True, colisao=True):
    import unreal
    E = unreal.EditorAssetLibrary
    sm = E.load_asset(caminho) if E.does_asset_exist(caminho) else None
    ns = unreal.MeshNaniteSettings()
    ns.enabled = nanite
    ns.fallback_target = unreal.NaniteFallbackTarget.PERCENT_TRIANGLES
    ns.fallback_percent_triangles = 1.0
    if not sm:
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        o.enable_recompute_tangents = True
        o.enable_collision = colisao
        o.collision_mode = unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        o.nanite_settings = ns
        sm, r = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, caminho, o)
        assert sm, 'falha ao criar ' + caminho
    c = unreal.GeometryScriptCopyMeshToAssetOptions()
    c.enable_recompute_tangents = True
    c.replace_materials = True
    c.new_materials = materiais
    c.new_material_slot_names = nomes
    c.apply_nanite_settings = True
    c.new_nanite_settings = ns
    c.emit_transaction = False
    unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, sm, c, unreal.GeometryScriptMeshWriteLOD())
    E.save_loaded_asset(sm, False)
    return sm
