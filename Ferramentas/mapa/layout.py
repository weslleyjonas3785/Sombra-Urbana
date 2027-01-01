# -*- coding: utf-8 -*-
"""Passo 1: calcula a cidade inteira a partir da imagem do mapa (Pedidos_imagens/mapa_novo_2.png). Nao precisa da Unreal aberta.
Antes: ajusta.py (grava mapa.rgb, tracado.json e telhados.json). Gera layout.json, terreno.bin, previa.png e, na pasta roubo, casas.json e receptadores.json.
Depois: desenha.py (mapa_original.png). Os dados abaixo estao em pixels da imagem de 1600x900 (1 px = 1,26 m); I() passa para a grade interna de 1344x756 (1 px = 1,5 m)."""
import collections, json, math, os, random, struct, sys, zlib
from array import array

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, S = 1344, 756, 1.5
MW, MH = int(W * S), int(H * S)          # metros
random.seed(7)

# ------------------------------------------------------------------ dados do mapa
K = 1344 / 1600
I = lambda *p: tuple(v * K for v in p)
TR = json.load(open(os.path.join(AQUI, 'tracado.json'), encoding='utf-8'))
TEL = json.load(open(os.path.join(AQUI, 'telhados.json')))
sys.path.insert(0, AQUI)
import tracado as TC, escala
FIX = json.load(open(os.path.join(AQUI, 'locais_fixos.json'), encoding='utf-8'))      # lugares, casas e receptadores que ficam onde estao (o jogo salvo conta com eles)
PONTES = [
    dict(nome='Ponte Norte', a=I(809, 163), b=I(1141, 163), torres=I(897, 1014)),
    dict(nome='Ponte Central', a=I(790, 403), b=I(1054, 403), torres=I(832, 947)),
    dict(nome='Ponte Sul', a=I(733, 661), b=I(1128, 661), torres=I(845, 980)),
]
ROTATORIAS = [dict(nome='Praca do Monumento', c=I(*TC.ROT[:2]), r=I(*TC.ROT[2:]), larg=16), dict(nome='Praca das Casas', c=I(*TC.ANEL[:2]), r=I(*TC.ANEL[2:]), larg=12)]
LAGOS = [dict(c=I(688, 180), r=I(37, 24)), dict(c=I(1242, 531), r=I(38, 27))]
PASSEIO_LAGO = I(65, 47)          # volta do lago leste

BAIRROS = {
    'Alto dos Pinheiros': dict(cor='amarelo', tipo='nobre', rot=I(333, 134), pol=[I(*q) for q in [(100, 130), (155, 60), (255, 85), (265, 35), (300, 30), (345, 42), (415, 68), (449, 76), (454, 88), (466, 130), (479, 166), (435, 178), (372, 193), (300, 219), (270, 282), (216, 280), (213, 236), (154, 203), (100, 180)]]),
    'Vila da Colina': dict(cor='vermelho', tipo='casas', rot=I(583, 126), pol=[I(*q) for q in [(449, 76), (500, 62), (610, 42), (675, 28), (700, 60), (770, 85), (812, 163), (771, 144), (752, 138), (690, 137), (665, 141), (609, 172), (540, 166), (479, 166), (466, 130)]]),
    'Bairro Europa': dict(cor='azul', tipo='nobre', rot=I(433, 262), pol=[I(*q) for q in [(300, 219), (372, 193), (479, 166), (609, 172), (620, 262), (561, 287), (447, 335), (372, 320), (270, 282)]]),
    'Bairro do Lago': dict(cor='amarelo', tipo='casas', rot=I(756, 240), pol=[I(*q) for q in [(609, 172), (665, 141), (752, 138), (812, 163), (842, 245), (776, 304), (732, 293), (620, 262)]]),
    'Costa Oeste': dict(cor='vermelho', tipo='casas', rot=I(219, 395), pol=[I(*q) for q in [(216, 280), (270, 282), (326, 312), (447, 335), (447, 404), (326, 414), (168, 473), (75, 430), (70, 345)]]),
    'Centro Historico': dict(cor='azul', tipo='centro', rot=I(626, 340), pol=[I(*q) for q in [(447, 335), (561, 287), (620, 262), (732, 293), (776, 304), (790, 403), (447, 404)]]),
    'Zona Industrial': dict(cor='amarelo', tipo='industria', rot=I(363, 515), pol=[I(*q) for q in [(168, 473), (326, 414), (447, 404), (467, 462), (496, 543), (425, 577), (309, 638), (253, 617), (158, 587), (155, 540)]]),
    'Vila da Sul': dict(cor='vermelho', tipo='casas', rot=I(628, 520), pol=[I(*q) for q in [(447, 404), (790, 403), (795, 490), (767, 525), (703, 589), (624, 570), (496, 543), (467, 462)]]),
    'Praia do Sul': dict(cor='azul', tipo='praia', rot=I(570, 655), pol=[I(*q) for q in [(496, 543), (703, 589), (733, 661), (772, 726), (746, 766), (683, 774), (620, 750), (577, 725), (436, 692), (309, 690), (245, 780), (100, 770), (40, 690), (80, 610), (158, 587), (309, 638)]]),
    'Porto Novo': dict(cor='amarelo', tipo='porto', rot=I(1354, 170), pol=[I(*q) for q in [(1141, 164), (1163, 118), (1290, 108), (1465, 90), (1510, 205), (1344, 230), (1241, 218)]]),
    'Bairro do Parque': dict(cor='vermelho', tipo='casas', rot=I(1231, 300), pol=[I(*q) for q in [(1178, 188), (1241, 218), (1344, 230), (1360, 315), (1298, 363), (1087, 369), (1042, 350), (1064, 280), (1151, 247)]]),
    'Zona do Petroleo': dict(cor='azul', tipo='petroleo', rot=I(1467, 315), pol=[I(*q) for q in [(1344, 230), (1503, 205), (1570, 352), (1507, 405), (1467, 405), (1439, 367), (1360, 315)]]),
    'Jardim Floresta': dict(cor='amarelo', tipo='misto', rot=I(1232, 440), pol=[I(*q) for q in [(1054, 403), (1087, 369), (1298, 363), (1360, 315), (1439, 367), (1467, 405), (1367, 413), (1367, 580), (1205, 606), (1134, 540)]]),
    'Distrito Comercial': dict(cor='vermelho', tipo='centro', rot=I(1456, 490), pol=[I(*q) for q in [(1367, 413), (1507, 405), (1572, 499), (1471, 595), (1367, 580)]]),
    'Baia Azul': dict(cor='azul', tipo='casas', rot=I(1330, 680), pol=[I(*q) for q in [(1205, 606), (1367, 580), (1471, 595), (1478, 770), (1377, 768), (1183, 735), (1122, 661)]]),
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

# (nome na placa, tipo de construcao, tema, posicao na imagem). NAO mude a ordem: o numero de cada lugar e usado no jogo salvo e em casas.json
LOCAIS = [
    ('PIZZARIA', 'loja', 'pizza', I(258, 105)), ('MUSEU', 'banco', 'museu', I(333, 98)), ('MINHA CASA', 'casa_2', 'casa', I(437, 140)),
    ('LANCHONETE', 'loja', 'lanche', I(511, 110)), ('LOJA DE ROUPAS', 'loja', 'roupa', I(583, 86)), ('HAMBURGUERIA', 'loja', 'burger', I(674, 102)),
    ('JOALHERIA', 'loja', 'joia', I(437, 231)), ('LOJA DE FERRAGENS', 'loja', 'ferragem', I(524, 256)), ('MARINA DO LAGO', 'marina', 'barco', I(700, 206)),
    ('CONCESSIONÁRIA', 'concessionaria', 'carro', I(218, 367)), ('HAMBURGUERIA', 'loja', 'burger', I(288, 387)),
    ('BANCO CENTRAL', 'banco', 'banco', I(626, 319)), ('LOJA DE BEBIDAS', 'loja', 'bebida', I(502, 383)), ('RESTAURANTE', 'loja', 'restaurante', I(743, 383)),
    ('FÁBRICA', 'fabrica', 'fabrica', I(370, 486)), ('OFICINA', 'loja', 'oficina', I(219, 560)),
    ('LOJA DE ARMAS', 'loja', 'armas', I(629, 488)), ('HAMBURGUERIA', 'loja', 'burger', I(738, 540)),
    ('PIZZARIA', 'loja', 'pizza', I(567, 624)), ('FARMÁCIA', 'loja', 'farmacia', I(473, 626)), ('FRUTOS DO MAR', 'loja', 'mar', I(708, 750)), ('HOTEL PRAIA DO SUL', 'hotel', 'hotel', I(337, 661)),
    ('FÁBRICA DO PORTO', 'fabrica', 'fabrica', I(1369, 149)), ('RESTAURANTE', 'loja', 'restaurante', I(1449, 212)),
    ('PIZZARIA', 'loja', 'pizza', I(1161, 282)), ('POSTO DE GASOLINA', 'posto', 'posto', I(1385, 300)), ('FARMÁCIA', 'loja', 'farmacia', I(1330, 395)),
    ('HOSPITAL', 'hospital', 'hospital', I(1182, 397)), ('HAMBURGUERIA', 'loja', 'burger', I(1317, 464)),
    ('LOJA DE ARMAS', 'loja', 'armas', I(1462, 457)), ('LOJA DE BEBIDAS', 'loja', 'bebida', I(1420, 565)),
    ('OFICINA', 'loja', 'oficina', I(1342, 643)), ('HAMBURGUERIA', 'loja', 'burger', I(1185, 702)), ('PIZZARIA', 'loja', 'pizza', I(1420, 720)),
]
# lugares que nasceram depois (roubo/3k_lojas.py): nome, tema, pedido em metros (a chave que 3k procura) e posicao na imagem
DEPOIS = [('LOJA DE DEPARTAMENTOS', 'depart', [850, 440], (700, 380)), ('LOJA DE DEPARTAMENTOS', 'depart', [330, 640], (275, 560)), ('LOJA DE DEPARTAMENTOS', 'depart', [1500, 420], (1200, 330)), ('LOJA DE DEPARTAMENTOS', 'depart', [1800, 640], (1435, 510)),
          ('LOTÉRICA', 'loterica', [690, 170], (560, 145)), ('LOTÉRICA', 'loterica', [660, 830], (520, 660)), ('LOTÉRICA', 'loterica', [1620, 620], (1320, 455)), ('IMOBILIÁRIA', 'imob', [600, 360], (510, 295)),
          ('OFICINA CLANDESTINA', 'desmanche', [930, 620], (740, 500)), ('OFICINA CLANDESTINA', 'desmanche', [1740, 300], (1430, 250)), ('OFICINA CLANDESTINA', 'desmanche', [1600, 860], (1250, 690)), ('OFICINA CLANDESTINA', 'desmanche', [290, 720], (215, 575))]
CONDOMINIO = dict(y=360)          # portaria na avenida vertical do centro (altura na imagem), rua para leste
DELEGACIA = dict(x=542)           # frente na avenida central, a oeste da praca do monumento
# casas que se compram: numero, nome, perto de (px); as outras casas de roubo sao sorteadas
CASAS_J = [(1, 'Casa do Lago', (745, 232)), (2, 'Casa do Parque', (1330, 385)), (3, 'Casa da Praia', (185, 750))]
PARQUE = dict(c=I(1380, 367), r=I(34, 20))   # triangulo do parque

PIERES = [(I(*a), I(*b), l * K) for a, b, l in [   # a, b, largura (px)
    ((1300, 42), (1332, 38), 18), ((1318, 50), (1340, 104), 13), ((1435, 15), (1464, 90), 18), ((1532, 70), (1555, 130), 11), ((1505, 172), (1580, 163), 15),
    ((1480, 706), (1580, 712), 22), ((1172, 790), (1167, 858), 12), ((1242, 745), (1227, 870), 18), ((1332, 762), (1330, 835), 12),
    ((1376, 765), (1367, 855), 13), ((1444, 765), (1435, 830), 22), ((22, 285), (77, 272), 9), ((32, 258), (55, 337), 10), ((62, 254), (82, 330), 10)]]
GUINDASTES = [(I(*p), g) for p, g in (((1363, 92), 0), ((1397, 90), 0), ((1487, 95), 0), ((1500, 130), 40), ((1303, 34), 0), ((1328, 34), 0), ((1545, 690), 90), ((1500, 725), 90))]
PORTO = [(1290, 82, 1545, 178), (1183, 742, 1480, 806), (1476, 645, 1582, 752)]      # patios de concreto do cais: x0, y0, x1, y1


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
    if r > 66 or r > b * 0.74:
        terra[i] = 1
    if r > 165 and g > 130 and 70 < b < 175 and r - b > 35:
        areia[i] = 1.0
areia = borrar(areia, W, H, 5)


def apagar(teste, x0, y0, x1, y1):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            if teste(x, y):
                terra[y * W + x] = 0


def ret(x0, y0, x1, y1): return x0 * K, y0 * K, x1 * K, y1 * K


sempre = lambda x, y: True
# pontes e pieres nao sao terra
for q in ((848, 151, 1116, 176), (886, 140, 908, 194), (1003, 140, 1025, 194), (818, 391, 1005, 417), (822, 381, 846, 433), (936, 381, 958, 433), (772, 650, 1086, 675), (834, 638, 858, 692), (967, 638, 991, 692), (0, 240, 90, 329), (1283, 0, 1600, 80), (1502, 0, 1600, 160), (1548, 80, 1600, 185),
          (1190, 806, 1455, 900), (1150, 800, 1192, 900), (1580, 640, 1600, 760)): apagar(sempre, *ret(*q))
for q in ((1300, 86, 1540, 176), (1190, 745, 1478, 804), (1478, 650, 1578, 748)):      # cais em bloco
    x0, y0, x1, y1 = ret(*q)
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)): terra[y * W + x] = 1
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


for a in TR: ruas.append(dict(p=suavizar([m(I(*q)) for q in a['p']]), larg=a['larg'], tipo=a['tipo'], **(dict(bairro=a['bairro']) if a['bairro'] else {})))
for ro in ROTATORIAS:
    c, r = m(ro['c']), m(ro['r'])
    ruas.append(dict(p=[(c[0] + r[0] * math.cos(2 * math.pi * i / 64), c[1] + r[1] * math.sin(2 * math.pi * i / 64)) for i in range(65)], larg=float(ro['larg']), tipo='rotatoria'))
    ruas[-1]['p'][-1] = ruas[-1]['p'][0]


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

print('ruas', len(ruas), 'km %.1f' % (sum(math.dist(a, b) for r in ruas for a, b in zip(r['p'], r['p'][1:])) / 1000))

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
    r = m(ro['r'])
    for yy in range(int(c[1] - r[1]), int(c[1] + r[1])):
        for xx in range(int(c[0] - r[0]), int(c[0] + r[0])):
            if ((xx - c[0]) / r[0]) ** 2 + ((yy - c[1]) / r[1]) ** 2 < 1 and not occ[yy * MW + xx]: occ[yy * MW + xx] = RESERV
c, r = m(PARQUE['c']), PARQUE['r']
for yy in range(int(c[1] - r[1] * S), int(c[1] + r[1] * S)):
    for xx in range(int(c[0] - r[0] * S), int(c[0] + r[0] * S)):
        if ((xx - c[0]) / (r[0] * S)) ** 2 + ((yy - c[1]) / (r[1] * S)) ** 2 < 1 and not occ[yy * MW + xx]:
            occ[yy * MW + xx] = RESERV
for yy in range(int(300 * 1.26), int(420 * 1.26)):      # triangulo do parque: so arvores
    for xx in range(int(1290 * 1.26), int(1475 * 1.26)):
        if not occ[yy * MW + xx] and dentro(xx / 1.26, yy / 1.26, [(1302, 363), (1360, 317), (1380, 322), (1411, 340), (1438, 368), (1466, 405), (1367, 412), (1348, 399), (1317, 381)]): occ[yy * MW + xx] = RESERV
c, r = m(LAGOS[1]['c']), m(PASSEIO_LAGO)
for yy in range(int(c[1] - r[1]), int(c[1] + r[1])):
    for xx in range(int(c[0] - r[0]), int(c[0] + r[0])):
        if ((xx - c[0]) / r[0]) ** 2 + ((yy - c[1]) / r[1]) ** 2 < 1 and not occ[yy * MW + xx]: occ[yy * MW + xx] = RESERV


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


predios, locais, desmanches = [], [], []
def ocupado_(x, y): ix, iy = int(x), int(y); return not (0 <= ix < MW and 0 <= iy < MH) or occ[iy * MW + ix] in (RUA, CONST, RESERV)
frentes = []     # (x, y, angulo da rua, lado, meia largura com calcada)
for r in ruas:
    if r['tipo'] == 'acesso' or r['p'][0] == r['p'][-1] and r['larg'] == 16: continue
    for x, y, a in ao_longo(r['p'], 3.0):
        for lado in ((-1,) if r['tipo'] == 'rotatoria' else (1, -1)):      # na praca das casas so o lado de fora
            frentes.append((x, y, a, lado, r['larg'] / 2 + CALCADA))
SEGS = [(a, b, r['larg'] / 2) for r in ruas for a, b in zip(r['p'], r['p'][1:])]


def dist_rua(x, y):
    """metros ate a beira da pista (negativo = em cima dela)"""
    k = 99.0
    for a, b, l in SEGS:
        if min(a[0], b[0]) - 60 > x or max(a[0], b[0]) + 60 < x or min(a[1], b[1]) - 60 > y or max(a[1], b[1]) + 60 < y: continue
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / max(1e-6, dx * dx + dy * dy)))
        k = min(k, math.hypot(x - a[0] - dx * t, y - a[1] - dy * t) - l)
    return k


def eixo(p, x, y): c, s = math.cos(p['ang']), math.sin(p['ang']); return p['x'] + x * c - y * s, p['y'] + x * s + y * c


def pos_frente(fr, d, recuo):
    x, y, a, lado, meia = fr
    o = meia + recuo + d / 2
    nx, ny = -math.sin(a) * lado, math.cos(a) * lado
    # frente do predio (eixo -Y local) virada para a rua
    ang = a if lado > 0 else a + math.pi
    return x + nx * o, y + ny * o, ang


# 3a. condominio e delegacia: mesma distancia da pista que os scripts de roubo esperam (4,5 e 4,2 m)
y = CONDOMINIO['y'] * 1.26
x = max(q for q in (k * .1 for k in range(5400, 6200)) if dist_rua(q, y) < 4.5 and q < 620)
CONDO = dict(x=round(x, 2), y=round(y, 2), ang=0.0)
x = DELEGACIA['x'] * 1.26
y = min(q for q in (k * .1 for k in range(4700, 5200)) if dist_rua(x, q) < 4.2) - 12
DELE = dict(x=round(x, 2), y=round(y, 2), ang=math.pi)
for q, c, w, d in ((CONDO, (CONDO['x'] + 37, CONDO['y']), 76, 48), (DELE, (DELE['x'], DELE['y']), 46, 25)):
    ruim = [round(dist_rua(px, py), 1) for px, py in celulas(*c, w - 2, d - 1, 0, 3.0) if dist_rua(px, py) < 2.4]
    print('sitio', q, 'pontos em cima de rua', len(ruim)); assert not ruim
    marcar(*c, w, d, 0)

# 3b. lugares com nome: os de FIX ficam onde estao e crescem ate onde da (f); os de NOVOS procuram a rua mais perto do ponto pedido, ja no tamanho cheio
SEM_FUNDO = ('loterica', 'desmanche')
TAMANHOS = (1.18, 1.15, 1.12, 1.09, 1.06, 1.03, 1.0)
NOVOS = [('JOALHERIA', 'joia', (190, 175)), ('LOJA DE ROUPAS', 'roupa', (350, 285)), ('LOJA DE BEBIDAS', 'bebida', (130, 390)), ('FARMÁCIA', 'farmacia', (690, 285)), ('LOJA DE FERRAGENS', 'ferragem', (300, 520)), ('LOJA DE BEBIDAS', 'bebida', (760, 190)),
         ('LOJA DE ROUPAS', 'roupa', (700, 640)), ('LOJA DE FERRAGENS', 'ferragem', (1420, 185)), ('LANCHONETE', 'lanche', (1250, 260)), ('LOJA DE BEBIDAS', 'bebida', (1490, 350)), ('JOALHERIA', 'joia', (1530, 510)), ('LOJA DE ROUPAS', 'roupa', (1290, 650))]


def planta(q, fundo, folga=.4, passo=2.0):      # pontos do chao da loja (e do beco) no tamanho q['f']
    w, d = TAM[q['tipo']]
    if q['tipo'] != 'loja': return list(celulas(q['x'], q['y'], w + 2 * folga, d + 2 * folga, q['ang'], passo))
    ys = [-5.5 + (6.2 + 5.5) * k / 6 for k in range(7)]; p = [(x, y) for x in [-7.1 + 14.2 * k / 8 for k in range(9)] for y in ys]
    if fundo: p += [(x, y) for x in [-9.4 + 18.8 * k / 10 for k in range(11)] for y in (6.2, 8, 10, 12, 14, 15.5, 16.8)]
    return [eixo(q, *escala.ida(q, a, b)) for a, b in p]


def livre_de(q, fundo, outros):
    """longe da rua e sem pisar em outro lugar"""
    pts = planta(q, fundo); da_rua = [dist_rua(*p) for p in pts]
    if min(da_rua) < 1.0 or any(sd_m(*p) < 8 for p in pts): return False
    for o in outros:
        if math.dist((q['x'], q['y']), (o['x'], o['y'])) > 75: continue
        w, d, tr_ = o.get('area') or (*TAM[o['tipo']], 0)
        for p in pts:
            a, b = no_eixo(o, *p)
            if abs(a) < w / 2 + .8 and -d / 2 - 1 < b < d / 2 + tr_ + .8: return False
    return True


def no_eixo(p, x, y): c, s = math.cos(p['ang']), math.sin(p['ang']); return (x - p['x']) * c + (y - p['y']) * s, -(x - p['x']) * s + (y - p['y']) * c


SITIO_C = dict(x=CONDO['x'] + 37, y=CONDO['y'], ang=0.0, area=(76, 48, 0)); SITIO_D = dict(DELE, area=(46, 25, 0))
FIXAS = [dict(q, tipo='casa_2', area=(16.5, 17, 0)) for q in FIX['casas'] if q['casa'] != 0] + [dict(q, tipo='casa_2', area=(16.5, 17, 0)) for q in FIX['receptadores']]
todos_fix = [dict(q) for q in FIX['locais'] + FIX['desmanches']]
for q in todos_fix:
    q['f'] = 1.0; q['com'] = q['tipo'] == 'loja' and q['tema'] not in SEM_FUNDO
    if q['com'] and not livre_de(q, True, [SITIO_C, SITIO_D]): q['com'] = False; print('sem beco:', q['nome'], round(q['x']), round(q['y']))
    q['area'] = (19, 12, 11) if q['com'] else (30, 22, 9) if q['tipo'] == 'banco' else (16.5, 17, 0) if q['tema'] == 'casa' else (*TAM[q['tipo']], 0)
for q in todos_fix:
    if q['tipo'] != 'loja' or q['tema'] == 'desmanche': continue
    outros = [o for o in todos_fix if o is not q] + FIXAS + [SITIO_C, SITIO_D]
    for f in TAMANHOS:
        q['f'] = f
        if f == 1.0 or livre_de(q, q['com'], outros): break
    e = 5.5 * (q['f'] - 1); q['area'] = (19 * q['f'], 12 * q['f'], 11 * q['f'] + 2 * e) if q['com'] else (14 * q['f'], 12 * q['f'], 2 * e)
for nome, tema, p in NOVOS:
    alvo = m(I(*p)); achou = None
    for fr in sorted(frentes, key=lambda f: (f[0] - alvo[0]) ** 2 + (f[1] - alvo[1]) ** 2)[:1500]:
        x, y, ang = pos_frente(fr, 12, 2.0); dd = math.dist((x, y), alvo)
        if achou and dd >= achou[0]: continue
        q = dict(nome=nome, tipo='loja', tema=tema, x=x, y=y, ang=ang, f=1.18, com=True, area=(22.5, 14.2, 15), bairro=bairro_de(x, y), erro=round(dd, 1))
        if q['bairro'] != bairro_de(*alvo) or not all(4.3 < dist_rua(*eixo(q, k, -5.5)) < 5.7 for k in (-8, 0, 8)): continue
        if any(math.dist((x, y), (o['x'], o['y'])) < 40 for o in todos_fix) or not livre_de(q, True, todos_fix + FIXAS + [SITIO_C, SITIO_D]): continue
        if any(ocupado_(px, py) for px, py in planta(q, True)): continue
        achou = (dd, q)
    if not achou: print('SEM LUGAR', nome, p); raise SystemExit(1)
    todos_fix.append(achou[1])
for q in todos_fix:
    w, d, tr_ = q.pop('area'); marcar(*eixo(q, 0, tr_ / 2), w + (3 if q['tipo'] == 'loja' else 5), d + tr_ + 3, q['ang']); com = q.pop('com')
    if q['tipo'] == 'loja' and q['tema'] != 'desmanche': q['fundos'] = com
    else: q.pop('f')
    (desmanches if q['tema'] == 'desmanche' else locais).append(q)
assert [(l['nome'], round(l['x'], 3)) for l in locais[:len(FIX['locais'])]] == [(l['nome'], round(l['x'], 3)) for l in FIX['locais']]
for q in FIXAS:
    marcar(*eixo(q, 0, -1.5), 17.5, 16.5, q['ang']); predios.append(dict(tipo='casa_2', x=q['x'], y=q['y'], ang=q['ang'], cor=q.get('cor', len(predios) % 6), bairro=bairro_de(q['x'], q['y']), fixa=1))
print('tamanho das lojas', sorted(collections.Counter(l['f'] for l in locais if 'f' in l).items()), 'com fundos', sum(l.get('fundos', False) for l in locais), 'novas', [(l['nome'], l['bairro'], round(l['x']), round(l['y'])) for l in locais[len(FIX['locais']):]])

# 3c. cada telhado do desenho vira uma construcao no mesmo lugar, de frente para a rua mais perto
OUTROS = dict(industria=['galpao_1', 'galpao_2', 'sobrado'], porto=['galpao_1', 'galpao_2', 'sobrado'], petroleo=['refinaria', 'galpao_1', 'galpao_2'])
fgr = {}
for f in frentes: fgr.setdefault((int(f[0] // 30), int(f[1] // 30)), []).append(f)
usou, perdidos = 0, []
TEL.append(dict(k='tanque', x=1497, y=361, w=30, d=30, g=0))
for t in sorted(TEL, key=lambda t: -t['w'] * t['d']):
    x0, y0 = t['x'] * 1.26, t['y'] * 1.26
    if sd_m(x0, y0) < 8: continue
    b = bairro_de(x0, y0)
    bt = BAIRROS[b]['tipo'] if b else 'casas'
    ar = t['w'] * t['d'] * 1.26 ** 2
    if t['k'] == 'casa': op = random.sample(['casa_1', 'casa_2', 'casa_3', 'casa_4', 'casa_2'], 5) if bt != 'nobre' else random.sample(['casa_2', 'casa_4', 'mansao', 'casa_2'], 4)
    elif t['k'] == 'tanque': op = ['tanque', 'tanque_p']
    else: op = sorted(OUTROS.get(bt, ['predio_1', 'predio_2', 'predio_3', 'sobrado']), key=lambda k: abs(TAM[k][0] * TAM[k][1] - ar * .8))
    fs = [f for i in range(int(x0 // 30) - 1, int(x0 // 30) + 2) for j in range(int(y0 // 30) - 1, int(y0 // 30) + 2) for f in fgr.get((i, j), ())]
    fs = [f for f in fs if (-(x0 - f[0]) * math.sin(f[2]) + (y0 - f[1]) * math.cos(f[2])) * f[3] > 0]
    fs = sorted(fs, key=lambda f: math.dist(f[:2], (x0, y0)))[:14]
    feito = False
    if t['k'] == 'tanque':
        f = fs[0] if fs else frentes[0]
        feito = cabe(x0, y0, 23, 23, 0)
        if feito: marcar(x0, y0, 25, 25, 0); predios.append(dict(tipo='tanque', x=x0, y=y0, ang=0.0, cor=0, bairro=b)); usou += 1
        else: perdidos.append('tanque')
        continue
    for tp in op:
        ideal = max(1.0, min(1.5 if t['k'] == 'casa' else 1.6, math.sqrt(ar * (1.0 if t['k'] == 'casa' else 1.08) / (TAM[tp][0] * TAM[tp][1]))))
        for esc, f in [(e, f) for e in sorted({round(ideal, 2), round(1 + (ideal - 1) * .66, 2), round(1 + (ideal - 1) * .33, 2), 1.0}, reverse=True) for f in fs]:
            w, d = TAM[tp][0] * esc, TAM[tp][1] * esc
            fundo = (-(x0 - f[0]) * math.sin(f[2]) + (y0 - f[1]) * math.cos(f[2])) * f[3]
            anel = b == 'Praia do Sul' and math.dist((x0, y0), m(ROTATORIAS[1]['c'])) < 150
            px, py, ang = pos_frente(f, d, max(3.0 if t['k'] == 'casa' else 1.5, min(13.0, fundo - f[4] - d / 2)))
            if math.dist((px, py), (x0, y0)) > (30 if anel else 15) or not cabe(px, py, w + 1.5, d + 1.5, ang, 12): continue
            marcar(px, py, w + 3.5, d + 3, ang)
            predios.append(dict(tipo=tp, x=px, y=py, ang=ang, cor=random.randrange(6), bairro=b, **(dict(f=esc) if esc > 1 else {})))
            feito = True
            break
        if feito: break
    if feito: usou += 1
    else: perdidos.append((t['x'], t['y'], t['k']))
print('telhados do desenho', len(TEL), 'viraram construcao', usou, 'sem lugar', len(perdidos))

def firme(x, y, w, d, ang):      # nada de casa na areia: os quatro cantos no mato, longe da agua
    o = dict(x=x, y=y, ang=ang)
    for a, b_ in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (0, 0)):
        u, v = eixo(o, a, b_); s_ = sd_m(u, v)
        if s_ < 12 or (s_ < 45 and areia[min(H - 1, int(v / S)) * W + min(W - 1, int(u / S))] > .04): return False
    return True


# 3d. completa os vazios das ruas, mais espacado que os do desenho
for r in ruas:
    if r['tipo'] in ('rotatoria', 'acesso'): continue
    for lado in (1, -1):
        prox = 0.0
        s = 0.0
        for x, y, a in ao_longo(r['p'], 2.0):
            s += 2.0
            if s < prox: continue
            fr = (x, y, a, lado, r['larg'] / 2 + CALCADA)
            nx, ny = -math.sin(a) * lado, math.cos(a) * lado
            b = bairro_de(x + nx * 16, y + ny * 16)
            if not b or areia[min(H - 1, int((y + ny * 16) / S)) * W + min(W - 1, int((x + nx * 16) / S))] > .1: continue                     # fora dos quarteiroes o desenho e mato e praia
            if random.random() < 0.30:
                prox = s + 7
                continue
            tipos = TIPOS[BAIRROS[b]['tipo']]
            for tent, esc in [(q, e) for e in (random.uniform(1.18, 1.4), 1.12, 1.0) for q in random.sample(tipos, min(3, len(tipos)))]:
                esc = 1.0 if tent.startswith(('tanque', 'contein', 'refin')) else round(esc, 2); w, d = TAM[tent][0] * esc, TAM[tent][1] * esc
                recuo = {'casas': 4.0, 'nobre': 6.0, 'centro': 1.0}.get(BAIRROS[b]['tipo'], 3.0)
                px, py, ang = pos_frente(fr, d, recuo)
                if cabe(px, py, w + 3, d + 2, ang, 12) and firme(px, py, w, d, ang):
                    marcar(px, py, w + 3.5, d + 3, ang)
                    predios.append(dict(tipo=tent, x=px, y=py, ang=ang, cor=random.randrange(6), bairro=b, **(dict(f=esc) if esc > 1 else {})))
                    prox = s + w / 2 + 3
                    break
print('predios', len(predios), 'locais', len(locais), 'desmanches', len(desmanches), 'maiores desvios', sorted(((l['erro'], l['nome']) for l in locais + desmanches), reverse=True)[:6])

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
        if s < 9 or o in (RUA, CALC, CONST, 9) or any(x0 * 1.26 < x < x1 * 1.26 and y0 * 1.26 < y < y1 * 1.26 for x0, y0, x1, y1 in PORTO): continue
        b = bairro_de(x, y)
        no_parque = o == RESERV
        t = BAIRROS[b]['tipo'] if b else 'costa'
        p = 0.4 if no_parque else dens_b.get(t, 0.42 if b else 0.3)
        if ar > 0.12:
            if random.random() < 0.16: arvores.append((x, y, 3, random.uniform(0.85, 1.2)))
            continue
        if any(((x - m(l['c'])[0]) / (l['r'][0] * S + 4)) ** 2 + ((y - m(l['c'])[1]) / (l['r'][1] * S + 4)) ** 2 < 1 for l in LAGOS): continue
        if math.dist((x, y), m(ROTATORIAS[0]['c'])) < 24: continue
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
MORROS = [((255, 95), 110, 10.0), ((520, 85), 95, 6.5), ((143, 571), 95, 5.0), ((1005, 235), 80, 4.0), ((640, 200), 70, 3.0)]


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
        porto = 1.0 if any(x0 * 1.26 < x < x1 * 1.26 and y0 * 1.26 < y < y1 * 1.26 for x0, y0, x1, y1 in PORTO) else 0.0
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
        if t and w > 0.6: con = {'centro': 0.12, 'industria': 0.3, 'porto': 0.95, 'petroleo': 0.35, 'misto': 0.05}.get(BAIRROS[t]['tipo'], 0.0)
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
# o condominio e a delegacia ganham chao plano, na altura da portaria e da frente
SITIOS = [dict(CONDO, w=74.0, d=46.0, x=CONDO['x'] + 37, fr=(CONDO['x'] - 3, CONDO['y'])), dict(DELE, w=44.0, d=24.0)]
for t in predios + locais + desmanches + SITIOS:
    w, d = (t['w'], t['d']) if 'w' in t else [v * t.get('f', 1.0) for v in TAM[t['tipo']]]; atras = 14.5 * t.get('f', 1.0) if t.get('fundos') else 0
    if t.get('tipo') == 'loja': d = 12.0; atras += 11 * (t.get('f', 1.0) - 1)
    ca, sa = math.cos(t['ang']), math.sin(t['ang'])
    fx, fy = t['x'] + (d / 2 + 1) * sa, t['y'] - (d / 2 + 1) * ca     # frente = -Y local
    z = altura(*t.get('fr', (fx, fy)))
    t['z'] = z
    R = (w + d) / 2 + 4 + atras * 1.3
    for gy in range(int((t['y'] - R) / C) + MG, int((t['y'] + R) / C) + MG + 2):
        for gx in range(int((t['x'] - R) / C) + MG, int((t['x'] + R) / C) + MG + 2):
            i = gy * GW + gx
            dx, dy = (gx - MG) * C - t['x'], (gy - MG) * C - t['y']
            lx, ly = dx * ca + dy * sa, -dx * sa + dy * ca
            if (abs(lx) < w / 2 + 2.6 or (atras and ly > 5 and abs(lx) < 9 * t.get('f', 1.0) + 2.6)) and -d / 2 - 2.6 < ly < d / 2 + 2.6 + atras and not via[i]:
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

for q in (CONDO, DELE): q['z'] = altura(q['x'], q['y'])
saida = dict(escala=S, tam=[MW, MH], ruas=ruas, calcada=CALCADA, predios=predios, locais=locais,
             postes=[(x, y, altura(x, y), a) for x, y, a in postes], carros=[(x, y, altura(x, y), a, k, c) for x, y, a, k, c in carros],
             arvores=[(x, y, altura_ter(x, y), k, e) for x, y, k, e in arvores], pedras=[(x, y, altura_ter(x, y), e, g) for x, y, e, g in pedras],
             pontes=[dict(nome=p['nome'], a=m(p['a']), b=m(p['b']), torres=[t * S for t in p['torres']], za=altura(*m(p['a'])), zb=altura(*m(p['b']))) for p in PONTES],
             rotatorias=[dict(nome=r['nome'], c=m(r['c']), r=sum(m(r['r'])) / 2, raios=m(r['r']), z=altura(*m(r['c']))) for r in ROTATORIAS],
             lagos=[dict(c=m(l['c']), r=[v * S for v in l['r']], z=base(*m(l['c'])) - 1.2) for l in LAGOS],
             desmanches=desmanches, condominio=CONDO, delegacia=DELE, parque=dict(c=m(PARQUE['c']), r=[v * S for v in PARQUE['r']]),
             pieres=[dict(a=m(a), b=m(b), larg=l * S) for a, b, l in PIERES], guindastes=[(*m(p), max(4.2, altura(*m(p))), a) for p, a in GUINDASTES],
             bairros=[dict(id=n, nome=NOMES.get(n, n), cor=b['cor'], tipo=b['tipo'], pol=[m(q) for q in b['pol']], rot=m(b['rot'])) for n, b in BAIRROS.items()], tam_predios=TAM)
json.dump(saida, open(os.path.join(AQUI, 'layout.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# ------------------------------------------------------------------ 5b. casas do jogador, casas de roubo e receptadores (as mesmas regras de 3_becos.py e 3i_extras.py)
def cantos(p):
    w, d = [v * p.get('f', 1.0) for v in TAM[p['tipo']]]
    return [eixo(p, a, b) for a in (-w / 2, 0, w / 2) for b in (-d / 2, 0, d / 2)]


def no_eixo(p, x, y): c, s = math.cos(p['ang']), math.sin(p['ang']); return (x - p['x']) * c + (y - p['y']) * s, -(x - p['x']) * s + (y - p['y']) * c


def serve(p):
    """cabe a casa em que se entra (15 x 15 m com a garagem livre) e a garagem da para a rua"""
    if not 0 < dist_rua(*eixo(p, 4.7, -8.6)) < 6: return False
    return not any(q is not p and math.dist((p['x'], p['y']), (q['x'], q['y'])) < 30 and any(-7.6 < a < 7.6 and -10 < b < 5.4 for a, b in (no_eixo(p, *c) for c in cantos(q))) for q in predios + locais + desmanches)


VERM = [n for n, b in BAIRROS.items() if b['cor'] == 'vermelho']
c2 = [p for p in predios if p['tipo'] in ('casa_1', 'casa_2', 'casa_3', 'casa_4')]
for p in c2: p['_s'] = serve(p)
c2 = [p for p in c2 if p.pop('_s')]
print('casas em que cabe a planta de dentro', len(c2))
minha = next(l for l in locais if l['tema'] == 'casa')
assert locais.index(minha) == 2, 'minha casa'
casas = [dict(minha, nome='Minha Casa', casa=0, indice=2)]
ROUBAVEIS = 16      # casas com morador, alem do condominio


def pega(p, n, nome):      # passa a ser casa_2: a planta da casa em que se entra
    p['tipo'] = 'casa_2'; p.pop('f', None)
    if p in c2: c2.remove(p)
    casas.append(dict(nome=nome, bairro=NOMES.get(p['bairro'], p['bairro']), x=p['x'], y=p['y'], ang=p['ang'], z=p['z'], casa=n, indice=len(locais) + len(casas) - 1))


def longe(p, d): return all(math.dist((p['x'], p['y']), (q['x'], q['y'])) > d for q in casas)


no = lambda q: next(p for p in predios if p.get('fixa') and math.dist((p['x'], p['y']), (q['x'], q['y'])) < .5)
for q in FIX['casas']:
    if q['casa'] != 0: assert serve(no(q)), q; pega(no(q), q['casa'], q['nome'])
rec_f = [no(q) for q in FIX['receptadores']]; c2 = [p for p in c2 if not p.get('fixa')]; sep = [math.dist((p['x'], p['y']), (q['x'], q['y'])) for p in rec_f for q in rec_f if p is not q]
rnd = random.Random(21); rnd.shuffle(c2); por_b = collections.Counter(FIX['casas'][k]['bairro'] for k in range(1, len(FIX['casas'])) if FIX['casas'][k]['casa'] < 0)
for passo_ in (1, 2):
    for p in list(c2):
        n = NOMES.get(p['bairro'], p['bairro'])
        if sum(c['casa'] < 0 for c in casas) == ROUBAVEIS: break
        if not p['bairro'] or por_b[n] >= passo_ or not longe(p, 90) or any(math.dist((p['x'], p['y']), (q['x'], q['y'])) < 45 for q in rec_f): continue
        por_b[n] += 1; pega(p, -1, 'Casa em ' + n + (' 2' if por_b[n] == 2 else ''))
assert sum(c['casa'] < 0 for c in casas) == ROUBAVEIS, len(casas)
COM = [(q['x'], q['y']) for q in locais if q['tema'] != 'casa'] + [(q['x'], q['y']) for q in desmanches]
loja = lambda p: min(math.dist((p['x'], p['y']), q) for q in COM)
rec = [{q: p[q] for q in ('tipo', 'x', 'y', 'ang', 'cor', 'bairro', 'z')} for p in rec_f]; print('receptadores: loja mais perto', round(min(loja(p) for p in rec_f)), 'm')
ROUBO = os.path.join(os.path.dirname(AQUI), 'roubo')
json.dump([{k: v for k, v in c.items() if k in ('nome', 'bairro', 'x', 'y', 'ang', 'z', 'casa', 'indice')} for c in casas], open(os.path.join(ROUBO, 'casas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(rec, open(os.path.join(ROUBO, 'receptadores.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(saida, open(os.path.join(AQUI, 'layout.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('casas', [(c['nome'], round(c['x']), round(c['y'])) for c in casas])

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
    for q in celulas(t['x'], t['y'], *[v * t.get('f', 1.0) for v in TAM[t['tipo']]], t['ang'], 0.7): pinta(*q, c)
for t in locais + desmanches:
    for q in celulas(t['x'], t['y'], *TAM[t['tipo']], t['ang'], 0.7): pinta(*q, (255, 0, 255))
for p in PONTES:
    for x in range(int(p['a'][0] * S), int(p['b'][0] * S)):
        for y in range(-8, 9): pinta(x, p['a'][1] * S + y, (120, 120, 120))
for a, b, l in PIERES:
    for x, y, g in ao_longo([m(a), m(b)], 1.0):
        for k in range(int(-l * S / 2), int(l * S / 2)): pinta(x - math.sin(g) * k, y + math.cos(g) * k, (170, 160, 150))
png('previa.png', MW, MH, rgb)
print('fim')
import subprocess; subprocess.run([sys.executable, '-X', 'utf8', os.path.join(AQUI, 'troca48.py')], check=True)      # loja 48 longe do receptador
