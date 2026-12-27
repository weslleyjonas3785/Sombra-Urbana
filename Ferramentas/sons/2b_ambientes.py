# -*- coding: utf-8 -*-
"""SONS 2b (python do ambiente): som de fundo da rua, das lojas e dos restaurantes, SEM voz nenhuma: conversa gravada no fundo toca ate com o lugar vazio.
Quem fala e so a pessoa que esta ali (pessoa.bp: Papo). Depois rode 3_importar.py com SO=amb_."""
import os, glob, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
A = os.path.dirname(os.path.abspath(__file__)); SR = 44100; rng = np.random.default_rng(8)
f = lambda x, t, q, o=2: sosfilt(butter(o, q, t, fs=SR, output='sos'), x, axis=0)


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
grava('amb_pessoas_loop', n(ruido(44, 40, 700, 1.1), 1) + n(ruido(44, 900, 6000, .8), .3), .03)      # praca: vento nas folhas
t = np.arange(36 * SR) / SR; gel = sum(np.sin(2 * np.pi * h * t) / k for k, h in enumerate((60, 120, 180, 240), 1)) * (1 + .15 * np.sin(2 * np.pi * t / 9)); y = n(ruido(36, 60, 1800, 1.1), 1) + n(np.stack([gel, gel], 1), .35)      # geladeira e exaustor
grava('amb_restaurante_loop', y, .05)
grava('amb_loja_loop', ruido(30, 60, 2500, 1.2), .045)
