# -*- coding: utf-8 -*-
"""SONS 2b (python do ambiente, depois de 1_vozes.py): som de fundo da rua, das lojas e dos restaurantes feito com as NOSSAS vozes brasileiras.
As gravacoes antigas tinham gente falando outra lingua ao fundo (a da cidade parecia russo). Depois rode 3_importar.py com SO=amb_."""
import os, glob, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
A = os.path.dirname(os.path.abspath(__file__)); SR = 44100; rng = np.random.default_rng(8)
f = lambda x, t, q, o=2: sosfilt(butter(o, q, t, fs=SR, output='sos'), x, axis=0)
VOZ = []
for p in sorted(glob.glob(A + '/wav/pt/voz_papo_*.wav')): x, sr = sf.read(p); x = resample_poly(x, 147, 80); VOZ.append(x / (np.sqrt((x ** 2).mean()) + 1e-9))


def conversa(dur, n, longe, eco=.35):
    """n conversas ao mesmo tempo, espalhadas; longe = corte do agudo em Hz. Emenda sem estalo (o fim cai no comeco)."""
    T = int(dur * SR); y = np.zeros((T, 2))
    for k in range(n):
        pan, g, i = rng.uniform(.15, .85), rng.uniform(.35, 1), rng.integers(T)
        fim = i + T
        while i < fim:
            v = VOZ[rng.integers(len(VOZ))] * g; j = np.arange(i, i + len(v)) % T
            y[j, 0] += v * (1 - pan); y[j, 1] += v * pan; i += len(v) + int(rng.uniform(.3, 2.6) * SR)
    y = f(np.concatenate((y, y)), 'lowpass', longe)
    for a, b in ((.031, .5), (.057, .4), (.093, .3), (.141, .22)): d = int(a * SR); y[d:] += y[:-d][:, ::-1] * b * eco
    return y[T:]


def ruido(dur, a, b, cor=1.0):
    T = int(dur * SR); F = np.fft.rfftfreq(T, 1 / SR); w = 1 / np.maximum(F, 20) ** cor; w[(F < a) | (F > b)] = 0
    return np.stack([np.fft.irfft(w * np.exp(2j * np.pi * rng.random(len(F))), T) for _ in 'lr'], 1)
def soma_em(y, x, i, g, pan=.5): j = np.arange(i, i + len(x)) % len(y); y[j, 0] += x * g * (1 - pan); y[j, 1] += x * g * pan
n = lambda x, r: x / (np.sqrt((x ** 2).mean()) + 1e-9) * r
def grava(nome, x, r): x = np.tanh(n(x, r) * 1.05) / 1.05; sf.write('%s/wav/%s.wav' % (A, nome), x.astype(np.float32), SR, subtype='PCM_16'); print(nome, round(len(x) / SR, 1))


D = 44; y = n(ruido(D, 35, 900, 1.1), .75) + n(ruido(D, 300, 5000, .9), .12)
car = f(sf.read(A + '/wav/carro_passa.wav')[0], 'lowpass', 1500); car /= np.abs(car).max()
for k in range(9): soma_em(y, car[::rng.choice((1, 1))], int((k + rng.random()) * D / 9 * SR), rng.uniform(.6, 2.2), rng.uniform(.1, .9))
buz = f(sf.read(A + '/wav/buzina.wav')[0], 'lowpass', 1100)
for t in (13.0, 31.5): soma_em(y, buz, int(t * SR), .22, rng.uniform(.2, .8))
grava('amb_cidade_loop', y, .14)
grava('amb_pessoas_loop', n(conversa(44, 9, 2600), 1) + n(ruido(44, 40, 700, 1.1), .25), .07)
y = n(conversa(36, 7, 3400, .6), 1) + n(ruido(36, 60, 1500, 1), .18)
for k in range(26):      # talheres e copos
    t = np.arange(int(.16 * SR)) / SR; h = rng.uniform(2300, 5200); soma_em(y, sum(np.sin(2 * np.pi * h * m * t) / m for m in (1, 1.47, 2.09)) * np.exp(-t * rng.uniform(28, 60)), rng.integers(len(y)), rng.uniform(.12, .5), rng.random())
grava('amb_restaurante_loop', y, .1)
grava('amb_loja_loop', n(ruido(30, 60, 2500, 1.2), 1) + n(conversa(30, 1, 1500, .6), .22), .05)
