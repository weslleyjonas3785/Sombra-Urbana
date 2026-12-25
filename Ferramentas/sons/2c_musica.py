# -*- coding: utf-8 -*-
"""SONS 2c (python do ambiente): musica da tela inicial. "Lights at Night", de Tsorthan Grove (OpenGameArt, CC0). Emenda o fim no comeco e baixa o volume.
Depois: 3_importar.py com SO=musica e 4_volumes.py (la fica o volume dela)."""
import os, numpy as np, soundfile as sf
from scipy.signal import resample_poly
A = os.path.dirname(os.path.abspath(__file__)); SR = 44100
x, sr = sf.read(A + '/original/lights_at_night.flac', always_2d=True); x = resample_poly(x[int(12 * sr):int(236 * sr)], 147, 160, axis=0); n = int(6 * SR); w = np.linspace(0, 1, n)[:, None]
y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); y *= .12 / np.sqrt((y ** 2).mean()); y = np.tanh(y * 1.05) / 1.05
sf.write(A + '/wav/musica_menu_loop.wav', y.astype(np.float32), SR, subtype='PCM_16'); print('musica', round(len(y) / SR, 1), 's  pico', round(float(np.abs(y).max()), 2))