# -*- coding: utf-8 -*-
"""PERSONAGENS 11 (rodar.ps1 personagens/ue_11_objetos.py -Editor): mochilas com alcas (SM_mochila_p, _m, _g), colete (SM_colete_corpo) e guarda-chuvas (SM_guarda_0..3).
As alcas e o colete seguem as medidas do corpo do jogador (10_torso.py). Origem das malhas = osso Bip01-Spine2 mais COSTAS (0, -13, 0) cm; frente = +y, metros."""
import json, math, os, sys, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.path.insert(0, os.path.join(os.path.dirname(A), 'mapa')); import malha
E, T, ML = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
# ---- mochila: almofadas de cantos redondos, em metros, centro nas costas; para fora = -y
M = malha.Malha(); s = lambda v, e: math.copysign(abs(v) ** e, v)


def almofada(c, t, m, e=.42, nu=20, nv=12):
    def p(i, j):
        u, v = 2 * math.pi * i / nu, math.pi * (j / nv - .5); return (c[0] + t[0] / 2 * s(math.cos(v), e) * s(math.cos(u), e), c[1] + t[1] / 2 * s(math.cos(v), e) * s(math.sin(u), e), c[2] + t[2] / 2 * s(math.sin(v), e))

    def n(q):
        d = [(q[k] - c[k]) / (t[k] / 2) for k in range(3)]; return malha.norm(tuple(s(d[k], 2 / e - 1) / t[k] + 1e-6 * d[k] for k in range(3)))
    for i in range(nu):
        for j in range(nv):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]
            if j == 0: q = [q[0], q[2], q[3]]
            elif j == nv - 1: q = q[:3]
            f = tuple(sum(z[k] for z in q) / len(q) - c[k] for k in range(3)); M.face(q, m, malha.norm(f), None, [n(z) for z in q])


def liso(n, c, a):
    p = '/Game/Roubo/Modelos/M_' + n
    if E.does_asset_exist(p): return E.load_asset(p)
    x = T.create_asset('M_' + n, '/Game/Roubo/Modelos', unreal.Material, unreal.MaterialFactoryNew()); k = ML.create_material_expression(x, unreal.MaterialExpressionConstant3Vector, -300, 0); k.set_editor_property('constant', unreal.LinearColor(c[0], c[1], c[2], 1)); ML.connect_material_property(k, '', unreal.MaterialProperty.MP_BASE_COLOR)
    k = ML.create_material_expression(x, unreal.MaterialExpressionConstant, -300, 200); k.set_editor_property('r', a); ML.connect_material_property(k, '', unreal.MaterialProperty.MP_ROUGHNESS); ML.recompile_material(x); E.save_loaded_asset(x, False); return x


mt = {'pano': liso('mochila_pano', (.016, .017, .02), .8), 'fita': liso('mochila_fita', (.03, .031, .035), .62), 'ferro': liso('mochila_ferro', (.09, .09, .1), .4), 'verde': liso('mochila_verde', (.035, .045, .025), .82), 'cinza': liso('mochila_cinza', (.05, .055, .065), .8), 'colete': liso('colete_pano', (.022, .025, .03), .85),
      'gc_preto': liso('guarda_preto', (.02, .02, .025), .55), 'gc_vermelho': liso('guarda_vermelho', (.45, .02, .02), .55), 'gc_azul': liso('guarda_azul', (.03, .09, .38), .55), 'gc_amarelo': liso('guarda_amarelo', (.7, .4, .03), .55)}
P0 = lambda x, y, z: (x / 100, (y + 13) / 100, (z - 130) / 100)      # cm no corpo -> metros na malha


def faixa(pts, larg, esp, m):
    """fita grossa que acompanha os pontos; a largura fica deitada no corpo"""
    n = len(pts); d = [malha.norm(malha.V(pts[min(i + 1, n - 1)], pts[max(i - 1, 0)])) for i in range(n)]; C = P0(0, -1, 128); an = []
    for i, p in enumerate(pts):
        f = malha.V(p, (0, C[1], min(p[2], C[2] + .08))); k = malha.P(f, d[i]); f = malha.norm(tuple(f[j] - k * d[i][j] for j in range(3))); l = malha.norm(malha.X(d[i], f)); a, e = larg / 2, esp
        an.append([tuple(p[j] + l[j] * u + f[j] * v for j in range(3)) for u, v in ((-a, 0), (a, 0), (a, e), (-a, e))] + [f, l])
    for q, w in zip(an, an[1:]):
        for i, nn in ((0, tuple(-x for x in q[4])), (1, q[5]), (2, q[4]), (3, tuple(-x for x in q[5]))): M.face([q[i], q[(i + 1) % 4], w[(i + 1) % 4], w[i]], m, nn)
    M.face(an[0][:4], m); M.face(an[-1][:4], m)


ALCA = [(9.5, -14.5, 139), (10, -13.6, 146), (10.6, -9.4, 151.4), (11, -4.5, 153.6), (11.2, 0, 153), (11.3, 5, 150.4), (11.2, 9.4, 146.2), (11, 12.2, 139.5), (11.2, 13, 132), (11.9, 12.7, 125), (13.6, 10.9, 118.5), (16.4, 6.6, 114.5), (17.9, 0, 112.5), (17, -6.4, 111.5), (14, -11, 111.5), (10.5, -15, 112.5)]


def curva(pts, k=4):         # suaviza (Catmull-Rom)
    r = []; q = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for j in range(k): t = j / k; r.append(tuple(.5 * (2 * b[x] + (c[x] - a[x]) * t + (2 * a[x] - 5 * b[x] + 4 * c[x] - d[x]) * t * t + (3 * b[x] - a[x] - 3 * c[x] + d[x]) * t ** 3) for x in range(3)))
    return r + [pts[-1]]


def alcas(peitoral):
    for q in (-1, 1):
        pts = [P0(q * x, y, z) for x, y, z in curva(ALCA)]; k = int(len(pts) * .62); faixa(pts[:k], .056, .014, 'pano'); faixa(pts[k - 1:], .028, .006, 'fita')
        c = pts[k - 1]; M.caixa(c[0], c[1] + .006, c[2] - .02, .04, .02, .04, 'ferro', fundo=True)
    if peitoral: faixa([P0(x, y, 134) for x, y in ((-11, 13.6), (-5, 14), (0, 14.1), (5, 14), (11, 13.6))], .022, .006, 'fita'); c = P0(0, 14.9, 132.4); M.caixa(c[0], c[1], c[2], .034, .014, .03, 'ferro', fundo=True)


def corpo_moch(k, kz, pano, extra):
    B = lambda c, t, m, e=.42: almofada((c[0] * k, c[1] * k + .012, c[2] * kz - .02), (t[0] * k, t[1] * k, t[2] * kz), m, e)
    B((0, -.085, 0), (.31, .17, .47), pano); B((0, -.175, -.075), (.25, .10, .25), pano); B((0, -.165, .125), (.23, .07, .12), pano); B((0, -.09, .225), (.30, .18, .07), 'fita', .55)
    for q in (-1, 1):
        B((q * .085, -.13, .02), (.026, .215, .43), 'fita', .3)
        if extra: B((q * .175, -.09, -.08), (.09, .14, .26), pano)
    B((0, -.09, .27), (.10, .03, .035), 'fita', .5)


for nome, k, kz, pano, extra in (('p', .8, .74, 'cinza', False), ('m', 1.0, 1.0, 'pano', True), ('g', 1.06, 1.16, 'verde', True)):
    M = malha.Malha(); corpo_moch(k, kz, pano, extra); alcas(nome != 'p')
    if nome == 'g':          # saco de dormir em cima
        for i in range(7): almofada((-.18 + i * .06, -.09, .335), (.075, .15, .15), 'cinza', .8)
        for q in (-.1, .1): almofada((q, -.09, .335), (.022, .16, .16), 'fita', .8)
    malha.salvar(M, '/Game/Roubo/Modelos/SM_mochila_' + nome, lambda n: mt[n], nanite=False, colisao=False); log('mochila', nome, len(M.tri))

# colete por cima da jaqueta
M = malha.Malha(); al = lambda c, t, m='colete', e=.35: almofada(P0(*c), tuple(v / 100 for v in t), m, e)
al((0, 14, 127), (31, 7, 40), e=.25); al((0, -12.6, 128), (33, 5, 42)); al((0, 15.6, 137), (22, 2.4, 9), 'fita')
for x in (-9.5, 0, 9.5): al((x, 16.6, 117), (8, 4.5, 13), 'fita'); al((x, 18.4, 121), (8.4, 1.6, 6), 'colete')
for q in (-1, 1):
    al((q * 16.8, 0, 116), (4, 26, 17), 'colete')
    faixa([P0(q * x, y, z) for x, y, z in curva([(11, 13.5, 143), (11.4, 9.6, 147.2), (11.6, 5, 151.2), (11.6, 0, 153.8), (11.4, -4.5, 154.2), (10.8, -9.4, 152), (10.4, -13.4, 146)])], .07, .02, 'colete')
malha.salvar(M, '/Game/Roubo/Modelos/SM_colete_corpo', lambda n: mt[n], nanite=False, colisao=False)

# guarda-chuva: origem na mao, haste para cima (+z)
AN = [(0, .90), (.17, .875), (.33, .81), (.46, .71), (.55, .59)]; G = 8
for k, cor in enumerate(('gc_preto', 'gc_vermelho', 'gc_azul', 'gc_amarelo')):
    M = malha.Malha()
    for lado, dz in ((1, 0), (-1, -.004)):
        for i in range(G):
            a, b = 2 * math.pi * i / G, 2 * math.pi * (i + 1) / G; me = (a + b) / 2
            for (r0, z0), (r1, z1) in zip(AN, AN[1:]):
                p = lambda r, z, g: (r * math.cos(g), r * math.sin(g), z + dz); z1m = z1 + (.035 if r1 > .5 else .0); r1m = r1 * .93
                for g0, g1, ra, rb, za, zb in ((a, me, r1, r1m, z1, z1m), (me, b, r1m, r1, z1m, z1)):
                    f0 = 1 if g0 == a else .93; f1 = .93 if g0 == a else 1
                    q = [p(r0 * f0, z0, g0), p(r0 * f1, z0, g1), p(rb, zb, g1), p(ra, za, g0)]
                    if r0 == 0: q = [q[0], q[2], q[3]]
                    n = (lado * math.cos((g0 + g1) / 2) * .5, lado * math.sin((g0 + g1) / 2) * .5, lado); M.face(q, cor, n)
    M.cilindro(0, 0, -.02, .007, .96, 'ferro', 8); M.cilindro(0, 0, -.09, .016, .16, 'gc_preto', 10, fundo=True)
    for i in range(G):
        g = 2 * math.pi * i / G; q = [(r * math.cos(g), r * math.sin(g), z - .012) for r, z in AN[1:]]
        for c, d in zip(q, q[1:]): o = (-math.sin(g) * .003, math.cos(g) * .003); M.face([(c[0] - o[0], c[1] - o[1], c[2]), (c[0] + o[0], c[1] + o[1], c[2]), (d[0] + o[0], d[1] + o[1], d[2]), (d[0] - o[0], d[1] - o[1], d[2])], 'ferro', (0, 0, -1))
    malha.salvar(M, '/Game/Roubo/Modelos/SM_guarda_%d' % k, lambda n: mt[n], nanite=False, colisao=False)
log('objetos ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()