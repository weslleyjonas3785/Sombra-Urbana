# -*- coding: utf-8 -*-
"""Python comum: pinta os 12 quadros do museu (quadros.png, 4 x 4 de 512) e as figuras da mochila (arte.png, 4 x 4 de 256: 0 a 11 quadros com moldura, 12 vaso, 13 taca).
Pinturas originais, feitas por conta. Depois: SO=T_Quadros,T_Arte com 3h_roda.py e 3x_arte.py."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); N = 512; R = np.random.RandomState(7)


def ceu(*cs):
    y = np.linspace(0, len(cs) - 1, N); i = np.minimum(y.astype(int), len(cs) - 2); t = (y - i)[:, None]; c = np.array(cs, float); return Image.fromarray(np.repeat((c[i] * (1 - t) + c[i + 1] * t)[:, None], N, 1).astype('uint8'))


def ruido(n=6, e=1.0):
    r = np.zeros((N, N)); k = 1.0
    for q in range(n): m = 2 ** (q + 1) + 1; r += k * np.asarray(Image.fromarray((R.rand(m, m) * 255).astype('uint8')).resize((N, N), Image.BICUBIC), float) / 255; k *= .55
    return (r - r.min()) / (r.max() - r.min()) * e


def serra(d, base, alt, cor, f=1.0, sem=0):
    r = np.random.RandomState(sem); fs = [(r.uniform(.6, 1.6) * f * k, r.uniform(0, 6.3), 1 / k) for k in (1, 2, 4, 8, 16)]
    d.polygon([(0, N)] + [(x, base - alt * sum(a * math.sin(w * x / 80 + p) for w, p, a in fs) * .5) for x in range(0, N + 4, 4)] + [(N, N)], fill=cor)


def nuvens(im, cor, forca=.6, de=.55):
    n = ruido(6); m = np.clip((n - de) / (1 - de), 0, 1) * forca; m *= np.clip(np.linspace(1.3, 0, N), 0, 1)[:, None]; a = np.asarray(im, float); return Image.fromarray((a * (1 - m[..., None]) + np.array(cor, float) * m[..., None]).astype('uint8'))


def oleo(im, k=7):
    """pinceladas: junta cores vizinhas e poe relevo de tinta e de tela"""
    a = np.asarray(im, float) + R.normal(0, 9, (N, N, 3)); im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).filter(ImageFilter.ModeFilter(k)).filter(ImageFilter.ModeFilter(5)).filter(ImageFilter.SMOOTH)
    g = np.asarray(im.convert('L'), float); rel = (g - np.roll(np.roll(g, 1, 0), 1, 1)) * .55; y, x = np.mgrid[:N, :N]; tela = 3 * np.sin(x * 1.57) * np.sin(y * 1.57); return Image.fromarray(np.clip(np.asarray(im, float) + (rel + tela)[..., None], 0, 255).astype('uint8'))


def mar():
    im = nuvens(ceu((46, 40, 92), (190, 78, 88), (250, 160, 82), (255, 214, 130), (60, 70, 110), (22, 36, 74)), (255, 190, 140)); d = ImageDraw.Draw(im); h = 305
    for r, c in ((78, (255, 196, 112)), (56, (255, 226, 160)), (40, (255, 246, 214))): d.ellipse((256 - r, h - 34 - r, 256 + r, h - 34 + r), fill=c)
    d.rectangle((0, h, N, N), fill=(44, 62, 108))
    for i in range(420): y = h + (N - h) * R.rand() ** .8; w = 8 + 60 * (y - h) / 200 * R.rand(); x = R.normal(256, 34 + (y - h) * .35) if i % 3 else R.rand() * N; d.line((x - w, y, x + w, y), fill=(255, int(170 + 60 * R.rand()), 120) if i % 3 else (28, 44, 86), width=3)
    return im


def azul():
    im = nuvens(ceu((104, 160, 214), (190, 216, 236), (244, 226, 204), (244, 226, 204)), (255, 255, 255)); d = ImageDraw.Draw(im)
    for k, (b, a, c) in enumerate(((250, 60, (150, 178, 212)), (300, 62, (104, 140, 190)), (350, 56, (62, 102, 156)), (405, 48, (36, 72, 112)), (462, 30, (24, 58, 56)))): serra(d, b, a, c, 1 + k * .2, k + 3)
    return im


def trigo():
    im = nuvens(ceu((58, 118, 190), (140, 190, 224), (240, 226, 180), (240, 226, 180)), (255, 255, 250), .85, .5); d = ImageDraw.Draw(im); serra(d, 290, 26, (92, 118, 86), 1, 4); d.rectangle((0, 300, N, N), fill=(214, 164, 50))
    for i in range(2600): y = 300 + 212 * R.rand() ** .7; h = 6 + (y - 300) * .16; x = R.rand() * N; d.line((x, y, x + h * .35, y - h), fill=tuple(int(q) for q in np.array((236, 190, 74)) * (.62 + .45 * R.rand())), width=2 + int((y - 300) / 90))
    d.polygon([(230, N), (300, N), (268, 302), (262, 302)], fill=(150, 104, 52)); d.rectangle((380, 236, 388, 300), fill=(66, 46, 34)); [d.ellipse((384 + x - r, 232 + y - r, 384 + x + r, 232 + y + r), fill=c) for x, y, r, c in ((0, 0, 38, (44, 86, 48)), (-24, 12, 24, (56, 104, 54)), (22, -10, 26, (74, 126, 60)))]
    return im


def cidade():
    im = ceu((8, 12, 40), (22, 30, 84), (70, 62, 128), (30, 34, 80), (10, 14, 40)); d = ImageDraw.Draw(im); [d.ellipse((x, y, x + 3, y + 3), fill=(250, 246, 210)) for x, y in R.randint(0, 250, (70, 2)) * (2, 1)]; d.ellipse((360, 50, 430, 120), fill=(252, 240, 200)); x = 0
    while x < N:
        w = R.randint(34, 70); h = R.randint(90, 240); d.rectangle((x, 360 - h, x + w, 360), fill=(16 + R.randint(16), 18 + R.randint(14), 48 + R.randint(20))); [d.rectangle((a, b, a + 6, b + 9), fill=(255, 206, 96)) for a in range(x + 6, x + w - 8, 13) for b in range(366 - h, 350, 18) if R.rand() < .5]; x += w + 3
    a = np.asarray(im).copy(); a[360:] = (a[360 - N + 360 - 1:0:-1][:N - 360] if False else a[359:359 - (N - 360):-1]) * .62; im = Image.fromarray(a); d = ImageDraw.Draw(im)
    for i in range(160): y = R.randint(362, N); q = R.randint(0, N); d.line((q, y, q + R.randint(10, 60), y), fill=(24, 32, 78), width=2)
    return im


def floresta():
    im = ceu((206, 226, 190), (166, 200, 160), (92, 140, 100), (40, 76, 50)); d = ImageDraw.Draw(im)
    for k in range(4):
        c = np.array(((142, 178, 146), (94, 138, 104), (52, 94, 66), (24, 52, 36))[k])
        for i in range(13 - 2 * k): x = R.randint(-10, N); w = 5 + 7 * k; d.polygon([(x, N), (x + w, N), (x + w * .75, 0), (x + w * .3, 0)], fill=tuple(int(q) for q in c * .8)); [d.ellipse((x + a - r, b - r, x + a + r, b + r), fill=tuple(int(q) for q in c * (.85 + .4 * R.rand()))) for a, b, r in zip(R.normal(0, 40, 9), R.randint(-10, 200 + 20 * k, 9), R.randint(12, 34, 9))]
    d.polygon([(200, N), (330, N), (276, 330), (258, 330)], fill=(206, 180, 120)); [d.ellipse((x, y, x + 9, y + 6), fill=(236, 214, 120)) for x, y in zip(R.randint(120, 400, 40), R.randint(400, N, 40))]
    return im


def barco():
    im = nuvens(ceu((120, 178, 214), (196, 222, 230), (236, 236, 220), (60, 136, 160), (20, 78, 112)), (255, 255, 255), .9, .45); d = ImageDraw.Draw(im); d.rectangle((0, 296, N, N), fill=(38, 112, 146))
    for i in range(500): y = R.randint(298, N); x = R.randint(0, N); w = 5 + (y - 298) * .2; d.arc((x - w, y - 5, x + w, y + 7), 190, 350, fill=(190, 226, 232) if R.rand() < .4 else (20, 82, 118), width=3)
    d.line((262, 90, 262, 352), fill=(74, 48, 34), width=6); d.polygon([(268, 96), (268, 326), (396, 326)], fill=(250, 240, 222)); d.polygon([(254, 122), (254, 326), (162, 326)], fill=(206, 66, 52)); d.polygon([(150, 342), (392, 342), (350, 394), (186, 394)], fill=(104, 62, 38)); d.line((150, 342, 392, 342), fill=(236, 214, 170), width=6)
    return im


def composicao():
    im = Image.new('RGB', (N, N), (240, 236, 224)); d = ImageDraw.Draw(im)
    for b, c in (((0, 0, 170, 210), (196, 42, 36)), ((330, 0, N, 120), (242, 196, 48)), ((330, 350, N, N), (34, 66, 142)), ((0, 420, 170, N), (242, 196, 48)), ((170, 210, 330, 350), (228, 224, 212)), ((430, 120, N, 210), (30, 30, 34))): d.rectangle(b, fill=c)
    for l in ((170, 0, 170, N), (330, 0, 330, N), (0, 210, N, 210), (170, 350, N, 350), (0, 420, 170, 420), (330, 120, N, 120), (430, 120, 430, 210)): d.line(l, fill=(22, 22, 24), width=13)
    return im


def circulos():
    im = Image.new('RGB', (N, N), (232, 220, 196)); d = ImageDraw.Draw(im); P = [(26, 58, 92), (214, 82, 48), (240, 182, 60), (58, 134, 128), (120, 44, 74), (244, 236, 214)]
    for x, y, r in ((170, 190, 150), (380, 130, 100), (360, 370, 125), (130, 420, 80), (262, 300, 60)): [d.ellipse((x - q, y - q, x + q, y + q), fill=P[(k + r) % 6]) for k, q in enumerate(range(r, 6, -max(14, r // 6)))]
    for l in ((0, 480, 500, 20), (40, 0, 300, 511), (0, 260, 511, 330)): d.line(l, fill=(24, 24, 30), width=5)
    return im


def ondas():
    y, x = np.mgrid[:N, :N] / N; q = np.sin(9 * y + 2.6 * np.sin(5 * x + 3 * y) + 1.4 * ruido(4)); q = (q + 1) / 2 * 5; c = np.array([(12, 34, 74), (24, 92, 134), (70, 164, 176), (238, 230, 206), (240, 150, 84), (186, 58, 62)], float); return Image.fromarray(c[np.clip(q.round().astype(int), 0, 5)].astype('uint8'))


def frutas():
    im = ceu((62, 44, 38), (92, 64, 48), (48, 34, 30)); d = ImageDraw.Draw(im); d.rectangle((0, 350, N, N), fill=(142, 96, 58)); d.polygon([(60, 350), (460, 350), (400, 470), (190, 440), (100, 480)], fill=(228, 220, 202)); d.polygon([(330, 366), (352, 366), (356, 200), (346, 120), (330, 120), (320, 200), (308, 220), (308, 366)], fill=(34, 74, 50)); d.line((318, 230, 318, 350), fill=(120, 170, 130), width=6)
    def bola(x, y, r, c): [d.ellipse((x - q - r * .25 * (1 - q / r), y - q - r * .3 * (1 - q / r), x + q - r * .25 * (1 - q / r), y + q - r * .3 * (1 - q / r)), fill=tuple(int(min(255, w * (.5 + .75 * (1 - q / r)))) for w in c)) for q in np.linspace(r, 3, 14)]
    for b in ((150, 350, 46, (214, 52, 40)), (232, 356, 44, (238, 148, 36)), (190, 296, 42, (222, 190, 52)), (404, 366, 40, (110, 164, 52)), (280, 400, 36, (200, 44, 44))): bola(*b)
    [bola(410 + a, 300 + b, 15, (104, 44, 112)) for a, b in ((0, 0), (22, 4), (-20, 6), (10, 22), (-10, 24), (0, -20), (30, 26))]
    return im


def deserto():
    im = ceu((56, 128, 184), (150, 196, 210), (248, 220, 168), (248, 220, 168)); d = ImageDraw.Draw(im); d.ellipse((90, 70, 158, 138), fill=(255, 246, 206))
    for k, (b, a, c) in enumerate(((280, 24, (222, 160, 104)), (330, 34, (206, 128, 74)), (390, 34, (232, 168, 92)), (450, 26, (190, 108, 60)))): serra(d, b, a, c, .5, k + 11)
    for x, y, e in ((392, 356, 1.0), (300, 316, .55)): [d.rounded_rectangle((x + a * e, y + b * e, x + p * e, y + q * e), 9 * e, fill=(44, 98, 62)) for a, b, p, q in ((-11, -120, 11, 40), (-44, -66, -28, -10), (-44, -26, 0, -10), (28, -86, 44, -34), (0, -50, 44, -34))]
    return im


def inverno():
    im = nuvens(ceu((92, 112, 150), (164, 180, 204), (232, 214, 212), (240, 240, 246)), (240, 240, 250)); d = ImageDraw.Draw(im); serra(d, 260, 40, (150, 166, 194), 1, 21); serra(d, 330, 16, (236, 240, 248), .6, 22); d.rectangle((290, 276, 390, 350), fill=(110, 62, 46)); d.polygon([(276, 282), (340, 226), (404, 282)], fill=(248, 250, 255)); d.rectangle((310, 300, 332, 324), fill=(255, 208, 104)); d.rectangle((352, 304, 372, 350), fill=(64, 38, 32)); d.rectangle((362, 224, 376, 256), fill=(92, 60, 52))
    for x, b, h in ((60, 420, 210), (140, 380, 150), (450, 430, 220), (220, 360, 90)):
        for k in range(4): w = h * (.12 + .09 * k); y = b - h + h * .24 * k; d.polygon([(x - w, y + h * .3), (x + w, y + h * .3), (x, y)], fill=(36, 76, 74)); d.polygon([(x - w * .6, y + h * .15), (x + w * .5, y + h * .17), (x, y)], fill=(246, 250, 255))
    [d.ellipse((x, y, x + 5, y + 5), fill=(255, 255, 255)) for x, y in R.randint(0, N, (150, 2))]
    return im


Q = [oleo(q(), 5 if q in (composicao, circulos, cidade) else 7) for q in (mar, azul, trigo, cidade, floresta, barco, composicao, circulos, ondas, frutas, deserto, inverno)]
T = Image.new('RGB', (4 * N, 4 * N), (90, 70, 50)); I = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
for k, q in enumerate(Q):
    T.paste(q, (k % 4 * N, k // 4 * N)); W, H = 480, 370; c = Image.new('RGBA', (512, 512)); d = ImageDraw.Draw(c); x, y = 16, 71
    for i in range(34): t = i / 34; g = .62 + .55 * math.sin(math.pi * t) ** 2 + (.12 if i in (6, 7, 26) else 0); d.rectangle((x + i, y + i, x + W - 1 - i, y + H - 1 - i), outline=tuple(int(min(255, z * g)) for z in (206, 156, 66)) + (255,))
    c.paste(q.resize((W - 68, H - 68), Image.LANCZOS), (x + 34, y + 34)); I.paste(c.resize((256, 256), Image.LANCZOS), (k % 4 * 256, k // 4 * 256))


def torno(perfil, cor, alca=False):
    """peca torneada: raio por altura, com luz de lado"""
    im = np.zeros((512, 512, 4)); h = np.linspace(0, 1, 460); r = np.interp(h, [p[0] for p in perfil], [p[1] for p in perfil]) * 460
    for i in range(460):
        y = 26 + i; x = np.arange(512) - 256; m = np.abs(x) < r[i]; s = np.where(m, x / max(r[i], 1), 0); l = .34 + .62 * np.clip(np.sqrt(1 - s * s) * .75 - s * .5, 0, 1) + .8 * np.exp(-((s + .42) / .10) ** 2) + .16 * np.exp(-((s - .8) / .1) ** 2)
        im[y, m, :3] = np.clip(np.array(cor)[None] * l[m, None], 0, 255); im[y, m, 3] = 255
    c = Image.fromarray(im.astype('uint8')); f = Image.new('RGBA', (512, 512)); d = ImageDraw.Draw(f)
    if alca: [d.arc((256 + q * 100 - 62, 80, 256 + q * 100 + 62, 240), 0, 360, fill=tuple(int(z * .72) for z in cor) + (255,), width=17) for q in (-1, 1)]
    f.alpha_composite(c); return f.resize((256, 256), Image.LANCZOS)


I.paste(torno([(0, .13), (.04, .15), (.08, .10), (.2, .09), (.32, .19), (.5, .27), (.68, .23), (.86, .11), (.92, .11), (.96, .17), (1, .17)], (112, 178, 150)), (0, 768)); I.paste(torno([(0, .25), (.03, .25), (.3, .22), (.45, .13), (.52, .04), (.6, .06), (.66, .035), (.84, .04), (.9, .15), (.95, .18), (1, .18)], (236, 188, 62), True), (256, 768))
T.save(os.path.join(A, 'quadros.png')); I.save(os.path.join(A, 'arte.png')); print('ok')