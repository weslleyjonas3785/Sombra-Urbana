# -*- coding: utf-8 -*-
"""Passo 1: le a imagem do mapa (mapa.rgb) e calcula o tracado inteiro.
Gera layout.json, terreno.bin e previa.png nesta mesma pasta. Nao precisa da Unreal aberta.
Coordenadas de desenho em pixels da imagem (1344x756); 1 px = 1,5 m no jogo."""
import json, math, os, random, struct, sys, zlib
from array import array

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, S = 1344, 756, 1.5
MW, MH = int(W * S), int(H * S)          # metros
random.seed(7)

# ------------------------------------------------------------------ dados do mapa
AVENIDAS = [
    [(374, 60), (390, 100), (401, 143)],
    [(401, 143), (259, 190), (112, 124)],
    [(112, 124), (116, 155), (165, 172), (192, 200), (247, 215)],
    [(259, 190), (247, 215), (236, 238), (272, 267), (369, 292)],
    [(369, 292), (519, 224)],
    [(401, 143), (487, 148), (516, 144), (519, 224)],
    [(516, 144), (554, 132), (625, 122), (672, 130), (688, 151)],
    [(519, 224), (650, 266), (704, 216), (688, 151)],
    [(369, 292), (372, 343), (395, 360), (492, 350)],
    [(568, 348), (668, 346)],
    [(650, 266), (665, 300), (668, 346)],
    [(372, 343), (333, 345), (136, 406)],
    [(136, 406), (133, 508), (247, 538), (421, 469), (395, 360)],
    [(421, 469), (591, 508), (664, 440), (668, 346)],
    [(591, 508), (597, 556), (640, 557)],
    [(628, 557), (650, 612), (628, 644), (570, 650), (504, 610), (323, 570), (241, 600)],
    [(247, 538), (241, 600), (207, 606), (176, 636), (126, 650)],
    [(236, 238), (212, 233), (72, 297), (77, 366), (136, 406)],
    # ilha leste
    [(947, 151), (984, 169), (1050, 194), (1115, 201), (1272, 182)],
    [(1115, 201), (1133, 272), (1078, 312), (962, 318), (941, 330)],
    [(1133, 272), (1172, 293), (1216, 348)],
    [(1216, 348), (1141, 358), (1078, 312)],
    [(919, 363), (921, 380), (944, 454), (1005, 514)],
    [(1141, 358), (1138, 489), (1005, 514), (969, 529), (937, 557)],
    [(1216, 348), (1258, 346), (1310, 428), (1224, 500), (1195, 497), (1138, 489)],
    [(1195, 497), (1230, 530), (1224, 628), (1196, 648), (996, 618), (937, 557)],
    [(1272, 182), (1300, 310), (1258, 346)],
    [(947, 151), (956, 132), (982, 106), (1064, 106), (1180, 110), (1258, 150), (1272, 182)],
    [(975, 165), (948, 216), (888, 232), (882, 312), (920, 330)],
]
RUAS_EXTRAS = [
    [(133, 508), (160, 535), (243, 565)],
    [(395, 118), (430, 100), (560, 84), (600, 100), (625, 122)],
    [(150, 141), (180, 95), (250, 70), (330, 88), (390, 100)],
    [(949, 350), (1022, 357), (1141, 358)],
]
ROTATORIAS = [  # centro, raio da pista (px)
    dict(nome='Praca do Monumento', c=(530, 346), r=33, larg=16),
    dict(nome='Rotatoria Leste', c=(930, 346), r=16, larg=11),
]
PONTES = [
    dict(nome='Ponte Norte', a=(688, 151), b=(947, 151), torres=[747, 851]),
    dict(nome='Ponte Central', a=(668, 346), b=(913, 346), torres=[693, 805]),
    dict(nome='Ponte Sul', a=(640, 557), b=(937, 557), torres=[699, 825]),
]
LAGOS = [dict(c=(564, 164), r=(31, 19)), dict(c=(1027, 460), r=(28, 17))]
FAROL = (99, 650)

BAIRROS = {
    'Alto dos Pinheiros': dict(cor='amarelo', ang=24, passo=(38, 62), tipo='nobre', rot=(280, 113), pol=[(374, 60), (390, 100), (401, 143), (259, 190), (112, 124), (152, 58), (215, 52), (245, 32), (275, 30), (335, 66)]),
    'Vila da Colina': dict(cor='vermelho', ang=-4, passo=(40, 52), tipo='casas', rot=(490, 106), pol=[(376, 62), (520, 52), (565, 40), (586, 50), (672, 126), (625, 122), (554, 132), (516, 144), (487, 148), (401, 143), (390, 100)]),
    'Bairro Europa': dict(cor='azul', ang=-2, passo=(36, 46), tipo='nobre', rot=(364, 225), pol=[(401, 143), (487, 148), (516, 144), (519, 224), (369, 292), (272, 267), (236, 238), (259, 190)]),
    'Bairro do Lago': dict(cor='amarelo', ang=18, passo=(40, 52), tipo='casas', rot=(635, 208), pol=[(516, 144), (554, 132), (625, 122), (672, 130), (688, 151), (704, 216), (650, 266), (519, 224)]),
    'Costa Oeste': dict(cor='vermelho', ang=1, passo=(37, 48), tipo='casas', rot=(184, 340), pol=[(236, 238), (272, 267), (369, 292), (372, 343), (333, 345), (136, 406), (77, 366), (72, 297), (212, 233)]),
    'Centro Historico': dict(cor='azul', ang=0, passo=(46, 56), tipo='centro', rot=(526, 300), pol=[(369, 292), (519, 224), (650, 266), (665, 300), (668, 346), (395, 360), (372, 343)]),
    'Zona Industrial': dict(cor='amarelo', ang=0, passo=(52, 66), tipo='industria', rot=(305, 439), pol=[(372, 343), (395, 360), (421, 469), (247, 538), (133, 508), (136, 406), (333, 345)]),
    'Vila da Sul': dict(cor='vermelho', ang=2, passo=(37, 44), tipo='casas', rot=(528, 445), pol=[(395, 360), (668, 346), (664, 440), (591, 508), (421, 469)]),
    'Praia do Sul': dict(cor='azul', ang=9, passo=(36, 50), tipo='praia', rot=(478, 555), pol=[(421, 469), (591, 508), (597, 556), (628, 557), (650, 612), (628, 644), (570, 650), (504, 610), (323, 570), (241, 600), (247, 538)]),
    'Porto Novo': dict(cor='amarelo', ang=8, passo=(44, 62), tipo='porto', rot=(1137, 154), pol=[(947, 151), (956, 132), (982, 106), (1064, 106), (1180, 110), (1258, 150), (1272, 182), (1115, 201), (1050, 194), (984, 169)]),
    'Bairro do Parque': dict(cor='vermelho', ang=3, passo=(36, 50), tipo='casas', rot=(1034, 255), pol=[(975, 165), (984, 169), (1050, 194), (1115, 201), (1133, 272), (1078, 312), (962, 318), (882, 312), (888, 232), (948, 216)]),
    'Zona do Petroleo': dict(cor='azul', ang=-7, passo=(56, 60), tipo='petroleo', rot=(1232, 270), pol=[(1115, 201), (1272, 182), (1300, 310), (1258, 346), (1216, 348), (1172, 293), (1133, 272)]),
    'Jardim Floresta': dict(cor='amarelo', ang=0, passo=(38, 48), tipo='misto', rot=(1035, 402), pol=[(949, 350), (1022, 357), (1141, 358), (1138, 489), (1005, 514), (944, 454), (921, 380)]),
    'Distrito Comercial': dict(cor='vermelho', ang=0, passo=(46, 56), tipo='centro', rot=(1223, 416), pol=[(1141, 358), (1216, 348), (1258, 346), (1310, 428), (1224, 500), (1195, 497), (1138, 489)]),
    'Baia Azul': dict(cor='azul', ang=3, passo=(37, 48), tipo='casas', rot=(1117, 577), pol=[(1138, 489), (1195, 497), (1230, 530), (1224, 628), (1196, 648), (996, 618), (937, 557), (969, 529), (1005, 514)]),
}
NOMES = {'Centro Historico': 'Centro Histórico', 'Zona do Petroleo': 'Zona do Petróleo', 'Baia Azul': 'Baía Azul'}

# predio: (largura, profundidade) em metros
TAM = dict(casa_1=(12, 10), casa_2=(14, 10), casa_3=(10, 12), casa_4=(16, 11), mansao=(20, 13), predio_1=(18, 15), predio_2=(20, 18), predio_3=(17, 17),
           sobrado=(16, 12), galpao_1=(28, 19), galpao_2=(44, 24), loja=(14, 12), banco=(30, 22), hospital=(36, 20), posto=(24, 18), concessionaria=(28, 18),
           fabrica=(44, 28), hotel=(26, 20), tanque=(22, 22), tanque_p=(13, 13), refinaria=(30, 18), marina=(16, 12), conteineres=(15, 10))
TIPOS = dict(casas=['casa_1', 'casa_2', 'casa_3', 'casa_4', 'casa_1', 'casa_3'], nobre=['mansao', 'casa_4', 'casa_2', 'casa_4', 'mansao'],
             centro=['predio_1', 'predio_2', 'sobrado', 'sobrado', 'predio_3', 'predio_1'], industria=['galpao_1', 'galpao_2', 'galpao_1', 'sobrado', 'conteineres'],
             praia=['casa_1', 'casa_2', 'casa_3', 'casa_4', 'sobrado'], porto=['galpao_1', 'galpao_2', 'conteineres', 'conteineres', 'sobrado'],
             petroleo=['tanque', 'tanque_p', 'refinaria', 'galpao_1', 'tanque'], misto=['casa_1', 'predio_1', 'casa_2', 'sobrado', 'casa_3'])

# (nome na placa, tipo de construcao, tema, posicao na imagem)
LOCAIS = [
    ('PIZZARIA', 'loja', 'pizza', (217, 88)), ('MUSEU', 'banco', 'museu', (280, 82)), ('MINHA CASA', 'casa_2', 'casa', (367, 118)),
    ('LANCHONETE', 'loja', 'lanche', (429, 92)), ('LOJA DE ROUPAS', 'loja', 'roupa', (490, 72)), ('HAMBURGUERIA', 'loja', 'burger', (566, 86)),
    ('JOALHERIA', 'loja', 'joia', (367, 194)), ('LOJA DE FERRAGENS', 'loja', 'ferragem', (440, 215)), ('MARINA DO LAGO', 'marina', 'barco', (612, 176)),
    ('CONCESSIONÁRIA', 'concessionaria', 'carro', (183, 308)), ('HAMBURGUERIA', 'loja', 'burger', (242, 325)),
    ('BANCO CENTRAL', 'banco', 'banco', (526, 268)), ('LOJA DE BEBIDAS', 'loja', 'bebida', (422, 322)), ('RESTAURANTE', 'loja', 'restaurante', (624, 322)),
    ('FÁBRICA', 'fabrica', 'fabrica', (311, 408)), ('OFICINA', 'loja', 'oficina', (184, 470)),
    ('LOJA DE ARMAS', 'loja', 'armas', (528, 410)), ('HAMBURGUERIA', 'loja', 'burger', (620, 454)),
    ('PIZZARIA', 'loja', 'pizza', (476, 524)), ('FARMÁCIA', 'loja', 'farmacia', (397, 526)), ('FRUTOS DO MAR', 'loja', 'mar', (595, 630)), ('HOTEL PRAIA DO SUL', 'hotel', 'hotel', (283, 555)),
    ('FÁBRICA DO PORTO', 'fabrica', 'fabrica', (1150, 125)), ('RESTAURANTE', 'loja', 'restaurante', (1217, 178)),
    ('PIZZARIA', 'loja', 'pizza', (975, 237)), ('POSTO DE GASOLINA', 'posto', 'posto', (1235, 240)), ('FARMÁCIA', 'loja', 'farmacia', (1145, 332)),
    ('HOSPITAL', 'hospital', 'hospital', (1038, 372)), ('HAMBURGUERIA', 'loja', 'burger', (1106, 390)),
    ('LOJA DE ARMAS', 'loja', 'armas', (1228, 384)), ('LOJA DE BEBIDAS', 'loja', 'bebida', (1193, 475)),
    ('OFICINA', 'loja', 'oficina', (1127, 540)), ('HAMBURGUERIA', 'loja', 'burger', (995, 590)), ('PIZZARIA', 'loja', 'pizza', (1193, 605)),
]
PARQUE = dict(c=(1038, 222), r=(26, 15))   # parque do Bairro do Parque

PIERES = [  # a, b, largura (px)
    ((1093, 45), (1116, 96), 8), ((1075, 50), (1113, 43), 9), ((1171, 25), (1233, 112), 12), ((1267, 81), (1289, 113), 9), ((1262, 160), (1314, 149), 9),
    ((1262, 588), (1318, 590), 12), ((973, 636), (973, 708), 9), ((1030, 628), (1026, 723), 13), ((1098, 636), (1098, 682), 11), ((1135, 640), (1132, 708), 8),
    ((1076, 634), (1076, 692), 5), ((1189, 650), (1186, 686), 11), ((45, 262), (91, 262), 6), ((56, 237), (66, 296), 6), ((78, 239), (90, 288), 6)]
GUINDASTES = [((1085, 88), 0), ((1137, 92), 0), ((1180, 92), 0), ((1226, 100), 40), ((1080, 47), 0), ((1106, 45), 0), ((1285, 555), 90), ((1286, 610), 90)]


# ------------------------------------------------------------------ utilitarios
def m(p):
    return (p[0] * S, p[1] * S)


def dentro(x, y, pol):
    r = False
    j = len(pol) - 1
    for i in range(len(pol)):
        xi, yi = pol[i]
        xj, yj = pol[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            r = not r
        j = i
    return r


def chanfro(fonte, w, h):
    """distancia (em celulas) ate a celula mais proxima com fonte!=0"""
    g = 1e6
    d = array('f', [0.0 if v else g for v in fonte])
    D = 1.4142
    for y in range(h):
        o = y * w
        for x in range(w):
            i = o + x
            v = d[i]
            if v == 0:
                continue
            if x and d[i - 1] + 1 < v: v = d[i - 1] + 1
            if y:
                if d[i - w] + 1 < v: v = d[i - w] + 1
                if x and d[i - w - 1] + D < v: v = d[i - w - 1] + D
                if x < w - 1 and d[i - w + 1] + D < v: v = d[i - w + 1] + D
            d[i] = v
    for y in range(h - 1, -1, -1):
        o = y * w
        for x in range(w - 1, -1, -1):
            i = o + x
            v = d[i]
            if v == 0:
                continue
            if x < w - 1 and d[i + 1] + 1 < v: v = d[i + 1] + 1
            if y < h - 1:
                if d[i + w] + 1 < v: v = d[i + w] + 1
                if x and d[i + w - 1] + D < v: v = d[i + w - 1] + D
                if x < w - 1 and d[i + w + 1] + D < v: v = d[i + w + 1] + D
            d[i] = v
    return d


def borrar(a, w, h, r, vezes=2):
    n = 2 * r + 1
    for _ in range(vezes):
        b = array('f', a)
        for y in range(h):
            o = y * w
            s = a[o] * r + sum(a[o:o + r + 1])
            for x in range(w):
                b[o + x] = s / n
                s += a[o + min(w - 1, x + r + 1)] - a[o + max(0, x - r)]
        a = array('f', b)
        for x in range(w):
            col = b[x::w]
            s = col[0] * r + sum(col[0:r + 1])
            for y in range(h):
                a[y * w + x] = s / n
                s += col[min(h - 1, y + r + 1)] - col[max(0, y - r)]
    return a


def png(nome, w, h, rgb):
    def bl(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    raw = b''.join(b'\0' + bytes(rgb[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    with open(os.path.join(AQUI, nome), 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + bl(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + bl(b'IDAT', zlib.compress(raw, 6)) + bl(b'IEND', b''))


def ruido(x, y, sem=0):
    def g(ix, iy):
        n = (ix * 374761393 + iy * 668265263 + sem * 982451653) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535.0
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g(ix, iy) * (1 - fx) + g(ix + 1, iy) * fx
    b = g(ix, iy + 1) * (1 - fx) + g(ix + 1, iy + 1) * fx
    return a * (1 - fy) + b * fy


# ------------------------------------------------------------------ 1. costa a partir da imagem
img = open(os.path.join(AQUI, 'mapa.rgb'), 'rb').read()
terra = bytearray(W * H)
areia = array('f', bytes(4 * W * H))
for i in range(W * H):
    r, g, b = img[3 * i], img[3 * i + 1], img[3 * i + 2]
    if r > 62 or r > b * 0.72:
        terra[i] = 1
    if r > 165 and g > 130 and 70 < b < 175 and r - b > 35:
        areia[i] = 1.0
areia = borrar(areia, W, H, 5)


def apagar(teste, x0, y0, x1, y1):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            if teste(x, y):
                terra[y * W + x] = 0


sempre = lambda x, y: True
apagar(sempre, 712, 134, 926, 170)
apagar(sempre, 712, 328, 838, 366)
apagar(sempre, 640, 536, 893, 580)
PN = [(1062, 0), (1344, 0), (1344, 164), (1282, 164), (1240, 108), (1200, 94), (1062, 93)]
apagar(lambda x, y: dentro(x, y, PN), 1062, 0, 1344, 165)
apagar(lambda x, y: y > 640 + (x - 996) * 0.13, 1000, 636, 1200, 756)
apagar(sempre, 960, 662, 1000, 756)
apagar(sempre, 0, 225, 97, 276)
apagar(sempre, 0, 225, 66, 292)
# apron leste da Baia: preenche em bloco
for y in range(536, 634):
    for x in range(1222, 1292):
        terra[y * W + x] = 1
apagar(sempre, 1292, 536, 1344, 640)
# buracos internos viram terra (rotulos escuros); so o que liga na borda e mar
mar = bytearray(W * H)
pil = [x for x in range(W)] + [(H - 1) * W + x for x in range(W)] + [y * W for y in range(H)] + [y * W + W - 1 for y in range(H)]
pil = [p for p in pil if not terra[p]]
for p in pil:
    mar[p] = 1
while pil:
    p = pil.pop()
    x = p % W
    for q in ((p - 1) if x else -1, (p + 1) if x < W - 1 else -1, p - W, p + W):
        if 0 <= q < W * H and not mar[q] and not terra[q]:
            mar[q] = 1
            pil.append(q)
suave = borrar(array('f', [0.0 if v else 1.0 for v in mar]), W, H, 1, 2)
terra = bytearray(1 if v > 0.5 else 0 for v in suave)
# remove respingos minusculos
vis = bytearray(W * H)
for i in range(W * H):
    if terra[i] and not vis[i]:
        comp = [i]
        vis[i] = 1
        k = 0
        while k < len(comp):
            p = comp[k]
            k += 1
            for q in (p - 1, p + 1, p - W, p + W):
                if 0 <= q < W * H and terra[q] and not vis[q]:
                    vis[q] = 1
                    comp.append(q)
        if len(comp) < 60:
            for p in comp:
                terra[p] = 0
dt = chanfro([0 if v else 1 for v in terra], W, H)
da = chanfro(terra, W, H)
sd = borrar(array('f', [(a - 0.5 if t else 0.5 - b) for a, b, t in zip(dt, da, terra)]), W, H, 1, 2)
print('costa ok', sum(terra))


def sd_m(xm, ym):
    x, y = int(xm / S), int(ym / S)
    if 0 <= x < W and 0 <= y < H:
        return sd[y * W + x] * S
    return -100.0


# ------------------------------------------------------------------ 2. ruas
ruas = []   # dict(p=[(x,y) m], larg, tipo)


def suavizar(p, passo=6.0):
    """curva Catmull-Rom leve nos cantos, mantendo os pontos originais"""
    out = []
    n = len(p)
    for i in range(n - 1):
        a, b = p[i], p[i + 1]
        L = math.dist(a, b)
        k = max(1, int(L / passo))
        for j in range(k):
            t = j / k
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    out.append(p[-1])
    for _ in range(4):
        out = [out[0]] + [((out[i - 1][0] + 2 * out[i][0] + out[i + 1][0]) / 4, (out[i - 1][1] + 2 * out[i][1] + out[i + 1][1]) / 4) for i in range(1, len(out) - 1)] + [out[-1]]
    return out


for a in AVENIDAS:
    ruas.append(dict(p=suavizar([m(q) for q in a]), larg=14.0, tipo='avenida'))
for a in RUAS_EXTRAS:
    ruas.append(dict(p=suavizar([m(q) for q in a]), larg=9.0, tipo='rua'))
for ro in ROTATORIAS:
    c = m(ro['c'])
    r = ro['r'] * S
    ruas.append(dict(p=[(c[0] + r * math.cos(2 * math.pi * i / 48), c[1] + r * math.sin(2 * math.pi * i / 48)) for i in range(49)], larg=float(ro['larg']), tipo='rotatoria'))


def dist_pol(x, y, p):
    best = 1e9
    for i in range(len(p) - 1):
        ax, ay = p[i]
        bx, by = p[i + 1]
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L))
        d = (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2
        if d < best:
            best = d
    return math.sqrt(best)


# trecho de rua que entra em cada ponte
for p in PONTES:
    for a, sinal in ((p['a'], 1), (p['b'], -1)):
        x, y = m(a)
        ruas.append(dict(p=[(x + sinal * k, y) for k in range(0, 31, 6)], larg=14.0, tipo='acesso'))

fixas = [r['p'][::2] + [r['p'][-1]] for r in ruas]


def dist_fixas(x, y):
    return min(dist_pol(x, y, p) for p in fixas)


def bloqueado(x, y):
    for l in LAGOS:
        c, r = m(l['c']), l['r']
        if ((x - c[0]) / (r[0] * S + 12)) ** 2 + ((y - c[1]) / (r[1] * S + 12)) ** 2 < 1:
            return True
    c = m(ROTATORIAS[0]['c'])
    if math.dist((x, y), c) < ROTATORIAS[0]['r'] * S + 4:
        return True
    c, r = m(PARQUE['c']), PARQUE['r']
    if ((x - c[0]) / (r[0] * S)) ** 2 + ((y - c[1]) / (r[1] * S)) ** 2 < 1:
        return True
    return sd_m(x, y) < 20


for nome, b in BAIRROS.items():
    pol = [m(q) for q in b['pol']]
    cx = sum(q[0] for q in pol) / len(pol)
    cy = sum(q[1] for q in pol) / len(pol)
    for k, passo in ((0, b['passo'][0]), (1, b['passo'][1])):
        ang = math.radians(b['ang'] + 90 * k)
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        passo *= S
        for n in range(-9, 10):
            o = (n + 0.5) * passo
            pts = []
            t = -900.0
            trechos = []
            while t <= 900:
                x, y = cx + vx * o + ux * t, cy + vy * o + uy * t
                if dentro(x, y, pol) and not bloqueado(x, y):
                    pts.append((x, y))
                else:
                    if pts:
                        trechos.append(pts)
                    pts = []
                t += 3.0
            for q in trechos:
                L = math.dist(q[0], q[-1])
                if L < 42:
                    continue
                am = [dist_fixas(*q[int(i * (len(q) - 1) / 10)]) for i in range(11)]
                if sum(1 for d in am if d < 27) > 5:
                    continue
                # estica as pontas ate a avenida mais proxima
                pa, pb = q[0], q[-1]
                for sinal, qual in ((-1, 0), (1, 1)):
                    base = pa if qual == 0 else pb
                    if dist_fixas(*base) < 14:
                        melhor = min((dist_fixas(base[0] + ux * sinal * e, base[1] + uy * sinal * e), e) for e in range(0, 16, 2))
                        base = (base[0] + ux * sinal * melhor[1], base[1] + uy * sinal * melhor[1])
                        if qual == 0: pa = base
                        else: pb = base
                ruas.append(dict(p=suavizar([pa, pb], 8), larg=8.0, tipo='rua', bairro=nome))
print('ruas', len(ruas))

# ------------------------------------------------------------------ 3. ocupacao (grade de 1 m)
LIVRE, RUA, CALC, CONST, RESERV = 0, 1, 2, 3, 4
occ = bytearray(MW * MH)


def disco(x, y, r, v, por_cima=True):
    for yy in range(max(0, int(y - r)), min(MH, int(y + r) + 1)):
        dx2 = r * r - (yy - y) ** 2
        if dx2 <= 0: continue
        dx = math.sqrt(dx2)
        a, b = max(0, int(x - dx)), min(MW, int(x + dx) + 1)
        if b <= a: continue
        o = yy * MW
        if por_cima:
            occ[o + a:o + b] = bytes([v]) * (b - a)
        else:
            for xx in range(a, b):
                if not occ[o + xx]: occ[o + xx] = v


def ao_longo(p, passo):
    """pontos (x, y, angulo) equidistantes"""
    out = []
    resto = 0.0
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        L = math.dist(a, b)
        if L == 0: continue
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        t = resto
        while t < L:
            out.append((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L, ang))
            t += passo
        resto = t - L
    return out


CALCADA = 2.5
for r in ruas:
    for x, y, _ in ao_longo(r['p'], 2.0) + [(r['p'][-1][0], r['p'][-1][1], 0)]:
        disco(x, y, r['larg'] / 2 + CALCADA, CALC, False)
for r in ruas:
    for x, y, _ in ao_longo(r['p'], 2.0) + [(r['p'][-1][0], r['p'][-1][1], 0)]:
        disco(x, y, r['larg'] / 2, RUA)
for l in LAGOS:
    c, r = m(l['c']), l['r']
    for yy in range(int(c[1] - r[1] * S - 8), int(c[1] + r[1] * S + 8)):
        for xx in range(int(c[0] - r[0] * S - 8), int(c[0] + r[0] * S + 8)):
            if ((xx - c[0]) / (r[0] * S + 7)) ** 2 + ((yy - c[1]) / (r[1] * S + 7)) ** 2 < 1 and not occ[yy * MW + xx]:
                occ[yy * MW + xx] = RESERV
for ro in ROTATORIAS:
    c = m(ro['c'])
    disco(c[0], c[1], ro['r'] * S, RESERV, False)
c, r = m(PARQUE['c']), PARQUE['r']
for yy in range(int(c[1] - r[1] * S), int(c[1] + r[1] * S)):
    for xx in range(int(c[0] - r[0] * S), int(c[0] + r[0] * S)):
        if ((xx - c[0]) / (r[0] * S)) ** 2 + ((yy - c[1]) / (r[1] * S)) ** 2 < 1 and not occ[yy * MW + xx]:
            occ[yy * MW + xx] = RESERV
f = m(FAROL)
disco(f[0], f[1], 14, RESERV, False)


def celulas(x, y, w, d, ang, passo=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = max(2, int(w / passo) + 1), max(2, int(d / passo) + 1)
    for i in range(nx):
        a = -w / 2 + w * i / (nx - 1)
        for j in range(ny):
            b = -d / 2 + d * j / (ny - 1)
            yield x + a * ca - b * sa, y + a * sa + b * ca


def cabe(x, y, w, d, ang, costa=14):
    for px, py in celulas(x, y, w, d, ang, 2.0):
        ix, iy = int(px), int(py)
        if not (0 <= ix < MW and 0 <= iy < MH) or occ[iy * MW + ix] or sd_m(px, py) < costa:
            return False
    return True


def marcar(x, y, w, d, ang, v=CONST):
    for px, py in celulas(x, y, w, d, ang, 0.7):
        ix, iy = int(px), int(py)
        if 0 <= ix < MW and 0 <= iy < MH and not occ[iy * MW + ix]:
            occ[iy * MW + ix] = v


def bairro_de(x, y):
    for n, b in BAIRROS.items():
        if dentro(x / S, y / S, b['pol']):
            return n
    return None


predios, locais = [], []
frentes = []     # (x, y, angulo da rua, lado, meia largura com calcada)
for r in ruas:
    if r['tipo'] in ('rotatoria', 'acesso'): continue
    for x, y, a in ao_longo(r['p'], 3.0):
        for lado in (1, -1):
            frentes.append((x, y, a, lado, r['larg'] / 2 + CALCADA))


def pos_frente(fr, d, recuo):
    x, y, a, lado, meia = fr
    o = meia + recuo + d / 2
    nx, ny = -math.sin(a) * lado, math.cos(a) * lado
    # frente do predio (eixo -Y local) virada para a rua
    ang = a if lado > 0 else a + math.pi
    return x + nx * o, y + ny * o, ang


# 3a. locais dos icones primeiro, no ponto de rua mais perto do pino
for nome, tipo, tema, p in LOCAIS:
    w, d = TAM[tipo]
    alvo = m(p)
    achou = None
    for fr in sorted(frentes, key=lambda f: (f[0] - alvo[0]) ** 2 + (f[1] - alvo[1]) ** 2)[:600]:
        x, y, ang = pos_frente(fr, d, 2.0)
        if cabe(x, y, w + 1, d + 1, ang):
            dd = math.dist((x, y), alvo)
            if achou is None or dd < achou[0]:
                achou = (dd, x, y, ang)
    if not achou:
        print('SEM LUGAR', nome, p)
        continue
    dd, x, y, ang = achou
    marcar(x, y, w + 5, d + 3, ang)
    locais.append(dict(nome=nome, tipo=tipo, tema=tema, x=x, y=y, ang=ang, bairro=bairro_de(x, y), erro=round(dd, 1)))

# 3b. preenche o resto das ruas
ordem = [r for r in ruas if r['tipo'] not in ('rotatoria', 'acesso')]
for r in ordem:
    for lado in (1, -1):
        prox = 0.0
        s = 0.0
        for x, y, a in ao_longo(r['p'], 2.0):
            s += 2.0
            if s < prox: continue
            fr = (x, y, a, lado, r['larg'] / 2 + CALCADA)
            nx, ny = -math.sin(a) * lado, math.cos(a) * lado
            b = bairro_de(x + nx * 16, y + ny * 16)
            tipos = TIPOS[BAIRROS[b]['tipo']] if b else TIPOS['casas']
            if not b and x > 1590 and (y < 300 or y > 780) and x > 1800:
                tipos = TIPOS['porto']
            if not b and random.random() < 0.35:
                continue
            for tent in random.sample(tipos, min(3, len(tipos))):
                w, d = TAM[tent]
                recuo = {'casas': 4.0, 'nobre': 6.0, 'centro': 1.0}.get(BAIRROS[b]['tipo'] if b else 'casas', 3.0)
                px, py, ang = pos_frente(fr, d, recuo)
                if cabe(px, py, w + 1.5, d + 1.5, ang, 12):
                    marcar(px, py, w + 3.5, d + 3, ang)
                    predios.append(dict(tipo=tent, x=px, y=py, ang=ang, cor=random.randrange(6), bairro=b))
                    prox = s + w / 2 + 3
                    break
print('predios', len(predios), 'locais', len(locais), 'maior desvio', max((l['erro'], l['nome']) for l in locais))

# ------------------------------------------------------------------ 4. postes, carros, arvores
postes, carros, arvores, pedras = [], [], [], []


def ocupado(x, y):
    ix, iy = int(x), int(y)
    return occ[iy * MW + ix] if 0 <= ix < MW and 0 <= iy < MH else 9


for r in ruas:
    passo = 32.0 if r['tipo'] == 'avenida' else 38.0
    k = 0
    for x, y, a in ao_longo(r['p'], passo)[1:]:
        k += 1
        lado = 1 if k % 2 else -1
        o = r['larg'] / 2 + 0.8
        px, py = x - math.sin(a) * lado * o, y + math.cos(a) * lado * o
        if ocupado(px, py) == CALC:
            postes.append((px, py, a if lado > 0 else a + math.pi))
    if r['tipo'] == 'rua' and r['larg'] < 9:
        for x, y, a in ao_longo(r['p'], 21.0)[1:-1]:
            if random.random() < 0.33:
                lado = random.choice((1, -1))
                o = r['larg'] / 2 - 1.15
                px, py = x - math.sin(a) * lado * o, y + math.cos(a) * lado * o
                fo = r['larg'] / 2 + 1.2
                if all(ocupado(x + math.cos(a) * e - math.sin(a) * lado * fo, y + math.sin(a) * e + math.cos(a) * lado * fo) == CALC for e in (-7, 0, 7)):
                    carros.append((px, py, a if lado > 0 else a + math.pi, random.randrange(2), random.randrange(6)))
    if r['tipo'] == 'avenida':
        for x, y, a in ao_longo(r['p'], 16.0):
            for lado in (1, -1):
                o = r['larg'] / 2 + CALCADA + 1.6
                px, py = x - math.sin(a) * lado * o, y + math.cos(a) * lado * o
                if ocupado(px, py) == LIVRE and sd_m(px, py) > 10 and random.random() < 0.8:
                    arvores.append((px, py, random.choice((0, 1)), random.uniform(0.8, 1.15)))
                    disco(px, py, 1.5, CONST, False)

dens_b = {'industria': 0.12, 'porto': 0.06, 'petroleo': 0.08, 'centro': 0.3}
for iy in range(6, MH - 6, 9):
    for ix in range(6, MW - 6, 9):
        x, y = ix + random.uniform(-4, 4), iy + random.uniform(-4, 4)
        s = sd_m(x, y)
        ar = areia[min(H - 1, int(y / S)) * W + min(W - 1, int(x / S))]
        o = ocupado(x, y)
        if -3 < s < 9 and ar < 0.12:
            if random.random() < 0.55:
                pedras.append((x, y, random.uniform(0.7, 2.6), random.uniform(0, 360)))
            continue
        if s < 9 or o in (RUA, CALC, CONST, 9): continue
        b = bairro_de(x, y)
        no_parque = o == RESERV
        t = BAIRROS[b]['tipo'] if b else 'costa'
        p = 0.5 if no_parque else dens_b.get(t, 0.62 if b else 0.55)
        if ar > 0.12:
            if random.random() < 0.16: arvores.append((x, y, 3, random.uniform(0.85, 1.2)))
            continue
        if any(((x - m(l['c'])[0]) / (l['r'][0] * S + 4)) ** 2 + ((y - m(l['c'])[1]) / (l['r'][1] * S + 4)) ** 2 < 1 for l in LAGOS): continue
        if math.dist((x, y), m(ROTATORIAS[0]['c'])) < 24 or math.dist((x, y), m(FAROL)) < 13: continue
        if random.random() < p and all(ocupado(x + a, y + c) not in (RUA, CALC, CONST) for a, c in ((2.2, 0), (-2.2, 0), (0, 2.2), (0, -2.2))):
            tp = random.choice((0, 1, 1, 0, 4, 4)) if b != 'Alto dos Pinheiros' else random.choice((2, 2, 2, 0, 4))
            if b == 'Praia do Sul' and random.random() < 0.5: tp = 3
            arvores.append((x, y, tp, random.uniform(0.75, 1.2)))
print('postes', len(postes), 'carros', len(carros), 'arvores', len(arvores), 'pedras', len(pedras))

# ------------------------------------------------------------------ 5. terreno (grade de 3 m, com margem)
C, MG = 3.0, 60
GW, GH = int(MW / C) + 1 + 2 * MG, int(MH / C) + 1 + 2 * MG
urb = bytearray(GW * GH)
for gy in range(GH):
    for gx in range(GW):
        x, y = int((gx - MG) * C), int((gy - MG) * C)
        if 0 <= x < MW and 0 <= y < MH and occ[y * MW + x] in (RUA, CALC, CONST):
            urb[gy * GW + gx] = 1
du = chanfro(urb, GW, GH)
MORROS = [((255, 95), 110, 10.0), ((520, 85), 95, 6.5), ((95, 650), 45, 6.0), ((1005, 235), 80, 4.0), ((640, 200), 70, 3.0)]


def base(x, y):
    h = 5.0 + 1.6 * (ruido(x / 260, y / 260, 3) - 0.5)
    for c, r, a in MORROS:
        d = math.dist((x / S, y / S), c) / r
        if d < 1:
            h += a * (0.5 + 0.5 * math.cos(math.pi * d))
    return h


def pas(a, b, v):
    t = max(0.0, min(1.0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


alt = array('f', bytes(4 * GW * GH))     # superficie de referencia (ruas)
pesos = bytearray(4 * GW * GH)           # grama, areia, rocha, concreto
for gy in range(GH):
    for gx in range(GW):
        i = gy * GW + gx
        x, y = (gx - MG) * C, (gy - MG) * C
        s = sd_m(x, y)
        fora = max(0 - x, x - MW, 0 - y, y - MH, 0)
        ar = areia[int(y / S) * W + int(x / S)] if 0 <= x < MW and 0 <= y < MH else 0.0
        kar = pas(0.05, 0.2, ar)
        porto = 1.0 if (x > 1592 and 128 < y < 300 and x > 1640) or (x > 1836 and 800 < y < 956) or (1500 < x < 1836 and y > 930) else 0.0
        hb = base(x, y)
        rug = ruido(x / 14, y / 14, 5) * 0.65 + ruido(x / 5.5, y / 5.5, 6) * 0.35
        if s <= 0:
            praia = s * 0.10
            rocha = s * 0.55
            h = max(-26.0, (praia * kar + rocha * (1 - kar)) if not porto else s * 3.0 - 0.5) - pas(20, 60, -s) * 12
            h = max(h, -28.0)
        else:
            ph = 0.2 + s * 0.085
            rh = 0.6 + min(1.0, s / 12) * (2.0 + 3.6 * rug) if s < 40 else 9
            h = ph * kar + rh * (1 - kar)
            if porto: h = 4.2
            interior = pas(14, 34, s)
            h = h * (1 - interior) + hb * interior if not porto else hb * interior + 4.2 * (1 - interior)
        w = 1 - pas(9, 26, du[i] * C)
        h = h * (1 - w) + hb * w
        for l in LAGOS:
            c, r = m(l['c']), l['r']
            e = math.sqrt(((x - c[0]) / (r[0] * S)) ** 2 + ((y - c[1]) / (r[1] * S)) ** 2)
            if e < 1.35: h -= 4.5 * (1 - pas(0.55, 1.12, e))
        alt[i] = h
        roc = (1 - kar) * (1 - pas(9, 20, s)) * (1 - w * 0.8)
        are = kar * (1 - pas(16, 30, s)) * (1 - w * 0.9) if s > -40 else 1.0
        if s < -6: roc, are = roc * 0.5, max(are, 0.5)
        t = None
        if 0 <= x < MW and 0 <= y < MH: t = bairro_de(x, y)
        con = 0.0
        if t and w > 0.6: con = {'centro': 0.85, 'industria': 0.8, 'porto': 0.95, 'petroleo': 0.85, 'misto': 0.25}.get(BAIRROS[t]['tipo'], 0.0)
        if porto and s > 0: con, roc, are = 1.0, 0.0, 0.0
        if porto and s <= 0: con, roc = 1.0, 0.0
        for k, v in enumerate((max(0.0, 1 - roc - are - con), are, roc, con)):
            pesos[4 * i + k] = int(255 * max(0.0, min(1.0, v)))


def altura(x, y):
    gx, gy = x / C + MG, y / C + MG
    ix, iy = max(0, min(GW - 2, int(gx))), max(0, min(GH - 2, int(gy)))
    fx, fy = gx - ix, gy - iy
    i = iy * GW + ix
    return (alt[i] * (1 - fx) + alt[i + 1] * fx) * (1 - fy) + (alt[i + GW] * (1 - fx) + alt[i + GW + 1] * fx) * fy


# terreno final: rebaixado sob as ruas, nivelado sob cada construcao
ter = array('f', alt)
via = bytearray(GW * GH)
for gy in range(GH):
    for gx in range(GW):
        x, y = int((gx - MG) * C), int((gy - MG) * C)
        if 0 <= x < MW and 0 <= y < MH and occ[y * MW + x] in (RUA, CALC):
            via[gy * GW + gx] = 1
            ter[gy * GW + gx] -= 0.3
maxdif = 0
for t in predios + locais:
    w, d = TAM[t['tipo']]
    ca, sa = math.cos(t['ang']), math.sin(t['ang'])
    fx, fy = t['x'] + (d / 2 + 1) * sa, t['y'] - (d / 2 + 1) * ca     # frente = -Y local
    z = altura(fx, fy)
    t['z'] = z
    R = (w + d) / 2 + 4
    for gy in range(int((t['y'] - R) / C) + MG, int((t['y'] + R) / C) + MG + 2):
        for gx in range(int((t['x'] - R) / C) + MG, int((t['x'] + R) / C) + MG + 2):
            i = gy * GW + gx
            dx, dy = (gx - MG) * C - t['x'], (gy - MG) * C - t['y']
            lx, ly = dx * ca + dy * sa, -dx * sa + dy * ca
            if abs(lx) < w / 2 + 2.6 and abs(ly) < d / 2 + 2.6 and not via[i]:
                maxdif = max(maxdif, abs(ter[i] - z))
                ter[i] = z - 0.06
print('maior ajuste de lote %.2f m; lote mais baixo %.2f m' % (maxdif, min(t['z'] for t in predios + locais)))
with open(os.path.join(AQUI, 'terreno.bin'), 'wb') as f:
    f.write(struct.pack('<IIff', GW, GH, C, MG * C))
    f.write(alt.tobytes())
    f.write(ter.tobytes())
    f.write(bytes(pesos))


def altura_ter(x, y):
    gx, gy = x / C + MG, y / C + MG
    ix, iy = max(0, min(GW - 2, int(gx))), max(0, min(GH - 2, int(gy)))
    fx, fy = gx - ix, gy - iy
    i = iy * GW + ix
    return (ter[i] * (1 - fx) + ter[i + 1] * fx) * (1 - fy) + (ter[i + GW] * (1 - fx) + ter[i + GW + 1] * fx) * fy


secas = [r for r in ruas if min(altura(*q) for q in r['p']) < 2.5]
print('ruas perto demais da agua:', len(secas), [tuple(int(v / S) for v in r['p'][0]) for r in secas])

saida = dict(escala=S, tam=[MW, MH], ruas=ruas, calcada=CALCADA, predios=predios, locais=locais,
             postes=[(x, y, altura(x, y), a) for x, y, a in postes], carros=[(x, y, altura(x, y), a, k, c) for x, y, a, k, c in carros],
             arvores=[(x, y, altura_ter(x, y), k, e) for x, y, k, e in arvores], pedras=[(x, y, altura_ter(x, y), e, g) for x, y, e, g in pedras],
             pontes=[dict(nome=p['nome'], a=m(p['a']), b=m(p['b']), torres=[t * S for t in p['torres']], za=altura(*m(p['a'])), zb=altura(*m(p['b']))) for p in PONTES],
             rotatorias=[dict(nome=r['nome'], c=m(r['c']), r=r['r'] * S, z=altura(*m(r['c']))) for r in ROTATORIAS],
             lagos=[dict(c=m(l['c']), r=[v * S for v in l['r']], z=base(*m(l['c'])) - 1.2) for l in LAGOS],
             farol=[*m(FAROL), altura(*m(FAROL))], parque=dict(c=m(PARQUE['c']), r=[v * S for v in PARQUE['r']]),
             pieres=[dict(a=m(a), b=m(b), larg=l * S) for a, b, l in PIERES], guindastes=[(*m(p), max(4.2, altura(*m(p))), a) for p, a in GUINDASTES],
             bairros=[dict(id=n, nome=NOMES.get(n, n), cor=b['cor'], tipo=b['tipo'], pol=[m(q) for q in b['pol']], rot=m(b['rot'])) for n, b in BAIRROS.items()], tam_predios=TAM)
json.dump(saida, open(os.path.join(AQUI, 'layout.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# ------------------------------------------------------------------ 6. previa
rgb = bytearray(MW * MH * 3)
CORES = {RUA: (60, 60, 64), CALC: (150, 150, 150), RESERV: (70, 120, 60)}
for y in range(MH):
    for x in range(MW):
        o = occ[y * MW + x]
        s = sd_m(x, y)
        if s <= 0: c = (12, 50, 92)
        elif o in CORES: c = CORES[o]
        else: c = (214, 190, 140) if areia[int(y / S) * W + int(x / S)] > 0.12 and s < 30 else ((128, 116, 98) if s < 10 else (96, 128, 78))
        rgb[3 * (y * MW + x):3 * (y * MW + x) + 3] = bytes(c)


def pinta(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < MW and 0 <= y < MH: rgb[3 * (y * MW + x):3 * (y * MW + x) + 3] = bytes(c)


for l in LAGOS:
    c, r = m(l['c']), l['r']
    for yy in range(-40, 40):
        for xx in range(-60, 60):
            if (xx / (r[0] * S)) ** 2 + (yy / (r[1] * S)) ** 2 < 1: pinta(c[0] + xx, c[1] + yy, (12, 60, 100))
for x, y, k, e in arvores:
    for a in range(-2, 3):
        for b in range(-2, 3): pinta(x + a, y + b, (30, 80, 40))
for t in predios:
    c = (190, 90, 60) if t['tipo'].startswith(('casa', 'mansao')) else (205, 205, 210)
    for q in celulas(t['x'], t['y'], *TAM[t['tipo']], t['ang'], 0.7): pinta(*q, c)
for t in locais:
    for q in celulas(t['x'], t['y'], *TAM[t['tipo']], t['ang'], 0.7): pinta(*q, (255, 0, 255))
for p in PONTES:
    for x in range(int(p['a'][0] * S), int(p['b'][0] * S)):
        for y in range(-8, 9): pinta(x, p['a'][1] * S + y, (120, 120, 120))
for a, b, l in PIERES:
    for x, y, g in ao_longo([m(a), m(b)], 1.0):
        for k in range(int(-l * S / 2), int(l * S / 2)): pinta(x - math.sin(g) * k, y + math.cos(g) * k, (170, 160, 150))
png('previa.png', MW, MH, rgb)
print('fim')
