"""Gera as texturas do mapa (512x512, repetem sem emenda) em ./texturas. Python puro."""
import math, os, random, struct, zlib
from multiprocessing import Pool
N = 512
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texturas')

def png(nome, px):
    bl = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    raw = b''.join(b'\0' + bytes(px[y * N * 3:(y + 1) * N * 3]) for y in range(N))
    open(os.path.join(D, nome), 'wb').write(b'\x89PNG\r\n\x1a\n' + bl(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 2, 0, 0, 0)) + bl(b'IDAT', zlib.compress(raw, 6)) + bl(b'IEND', b''))

def ruido(cel, rnd, celx=None):
    celx = celx or cel
    g = [[rnd.random() for _ in range(celx)] for _ in range(cel)]
    ex = []
    for x in range(N):
        f = x * celx / N; i = int(f); t = f - i
        ex.append((i, (i + 1) % celx, t * t * (3 - 2 * t)))
    linhas = [[r[a] + (r[b] - r[a]) * t for a, b, t in ex] for r in g]
    out = []
    for y in range(N):
        f = y * cel / N; i = int(f); t = f - i; t = t * t * (3 - 2 * t)
        A, B = linhas[i], linhas[(i + 1) % cel]
        out += [a + (b - a) * t for a, b in zip(A, B)]
    return out

def fbm(rnd, cels, pesos):
    tot = [0.0] * (N * N)
    for c, p in zip(cels, pesos):
        r = ruido(c, rnd); tot = [a + b * p for a, b in zip(tot, r)]
    s = sum(pesos)
    return [a / s for a in tot]

def normal(nome, h, forca):
    px = bytearray(N * N * 3)
    for y in range(N):
        yu, yd = ((y - 1) % N) * N, ((y + 1) % N) * N; o = y * N
        for x in range(N):
            dx = (h[o + (x + 1) % N] - h[o + x - (1 if x else 1 - N)]) * forca
            dy = (h[yd + x] - h[yu + x]) * forca
            l = 1 / math.sqrt(dx * dx + dy * dy + 1)
            i = 3 * (o + x)
            px[i] = int((-dx * l * .5 + .5) * 255); px[i + 1] = int((-dy * l * .5 + .5) * 255); px[i + 2] = int((l * .5 + .5) * 255)
    png(nome, px)

def cor(nome, h, a, b, extra=None):
    px = bytearray(N * N * 3)
    for i, v in enumerate(h):
        v = max(0.0, min(1.0, (v - .5) * 1.9 + .5)); m = extra[i] if extra else 1.0
        for k in range(3): px[3 * i + k] = max(0, min(255, int((a[k] + (b[k] - a[k]) * v) * m)))
    png(nome, px)

def fazer(n):
    r = random.Random(n)
    if n == 'grama':
        h = fbm(r, (8, 32, 128, 256), (1, 1, 1.6, 2)); cor('T_grama_C.png', h, (44, 62, 24), (112, 132, 62)); normal('T_grama_N.png', h, 5)
    elif n == 'areia':
        h = fbm(r, (6, 24, 128, 256), (1, .8, .6, 1.2)); cor('T_areia_C.png', h, (186, 158, 112), (232, 208, 164)); normal('T_areia_N.png', h, 2.5)
    elif n == 'rocha':
        h = fbm(r, (5, 11, 27, 64, 160), (3, 2.4, 1.6, 1, .6)); h = [abs(v - .5) * 1.7 + v * .4 for v in h]
        cor('T_rocha_C.png', h, (72, 64, 56), (166, 152, 132)); normal('T_rocha_N.png', h, 14)
    elif n == 'concreto':
        h = fbm(r, (4, 16, 64, 256), (2, 1, .7, .8)); cor('T_concreto_C.png', h, (128, 126, 122), (176, 174, 168)); normal('T_concreto_N.png', h, 1.5)
    elif n == 'asfalto':
        h = fbm(r, (5, 20, 200, 256), (1.4, .8, 1.4, 1.6)); cor('T_asfalto_C.png', h, (38, 39, 42), (78, 79, 82)); normal('T_asfalto_N.png', h, 4)
    elif n == 'parede':
        h = fbm(r, (4, 20, 90, 256), (1.5, 1, .8, 1)); cor('T_parede_C.png', h, (212, 210, 206), (250, 249, 246)); normal('T_parede_N.png', h, 1.6)
    elif n == 'calcada':
        b = fbm(r, (8, 64, 256), (1, 1, 1)); h = []; e = []
        for y in range(N):
            for x in range(N):
                j = (x % 128 < 4) or (y % 128 < 4); h.append(b[y * N + x] * .25 + (0 if j else .6)); e.append(.62 if j else .92 + .1 * ((x // 128 * 7 + y // 128 * 13) % 5) / 4)
        cor('T_calcada_C.png', b, (140, 137, 130), (184, 181, 173), e); normal('T_calcada_N.png', h, 5)
    elif n == 'telha':
        b = fbm(r, (16, 64, 200), (1, 1, 1)); h = []; e = []; tom = [[r.uniform(.78, 1.08) for _ in range(16)] for _ in range(8)]
        for y in range(N):
            for x in range(N):
                fx = (x % 32) / 32; fy = (y % 64) / 64
                v = abs(math.sin(math.pi * fx)) * .7 + fy * .5; h.append(v + b[y * N + x] * .1); e.append((.5 + .5 * min(1, v)) * tom[y // 64][x // 32] * (.7 if fy < .06 else 1))
        cor('T_telha_C.png', b, (168, 74, 42), (214, 112, 70), e); normal('T_telha_N.png', h, 7)
    elif n == 'madeira':
        b = ruido(8, r, 8); f = ruido(256, r, 6); g = ruido(90, r, 3); h = []; e = []
        for y in range(N):
            for x in range(N):
                j = y % 64 < 3; i = y * N + x; h.append(f[i] * .5 + g[i] * .5 + (0 if j else .5)); e.append(.45 if j else .85 + .06 * ((y // 64 * 5) % 4))
        cor('T_madeira_C.png', [a * .5 + c * .3 + d * .2 for a, c, d in zip(f, g, b)], (104, 78, 52), (170, 136, 98), e); normal('T_madeira_N.png', h, 3)
    elif n == 'chapa':
        b = fbm(r, (4, 32, 256), (1.5, 1, .5)); h = [abs((x % 32) / 16 - 1) + b[y * N + x] * .05 for y in range(N) for x in range(N)]
        cor('T_chapa_C.png', b, (196, 198, 200), (232, 233, 234), [.75 + .25 * min(1, 1.3 * v) for v in h]); normal('T_chapa_N.png', h, 6)
    elif n == 'ondas':
        normal('T_ondas_N.png', fbm(r, (6, 13, 29, 61), (3, 2, 1, .45)), 9)
    return n

if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    with Pool(8) as p: print(p.map(fazer, ['grama', 'areia', 'rocha', 'concreto', 'asfalto', 'parede', 'calcada', 'telha', 'madeira', 'chapa', 'ondas'], 1))
