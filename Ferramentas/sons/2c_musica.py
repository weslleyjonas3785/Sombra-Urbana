# -*- coding: utf-8 -*-
"""SONS 2c (python do ambiente): musica da tela inicial. "Lights at Night", de Tsorthan Grove (OpenGameArt, CC0). Emenda o fim no comeco e baixa o volume.
Depois: 3_importar.py com SO=musica e 4_volumes.py (la fica o volume dela)."""
import os, numpy as np, soundfile as sf
from scipy.signal import resample_poly
A = os.path.dirname(os.path.abspath(__file__)); SR = 44100
x, sr = sf.read(A + '/original/lights_at_night.flac', always_2d=True); x = resample_poly(x[int(12 * sr):int(236 * sr)], 147, 160, axis=0); n = int(6 * SR); w = np.linspace(0, 1, n)[:, None]
y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); y *= .12 / np.sqrt((y ** 2).mean()); y = np.tanh(y * 1.05) / 1.05
sf.write(A + '/wav/musica_menu_loop.wav', y.astype(np.float32), SR, subtype='PCM_16'); print('musica', round(len(y) / SR, 1), 's  pico', round(float(np.abs(y).max()), 2))
# modo roubo: "Chase" (OpenGameArt, CC0), 152 batidas por minuto; tira o silencio e emenda o fim no comeco (1 s)
import librosa
x, sr = sf.read(A + '/original/chase_looped.mp3', always_2d=True); a, b = librosa.effects.trim(x.mean(1), top_db=45)[1]; x = x[a:b]; n = int(sr * 1.0); w = np.linspace(0, 1, n)[:, None]
y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); y *= .12 / np.sqrt((y ** 2).mean()); y = np.tanh(y * 1.05) / 1.05
sf.write(A + '/wav/musica_adrenalina_loop.wav', y.astype(np.float32), sr, subtype='PCM_16'); print('adrenalina', round(len(y) / sr, 1), 's  pico', round(float(np.abs(y).max()), 2))