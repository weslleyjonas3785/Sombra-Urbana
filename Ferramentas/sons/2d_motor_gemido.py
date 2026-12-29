"""SONS 2d (python do ambiente): motor do carro que o jogador dirige e gemidos de quem leva tiro.
Motor: "Racing car engine sound loops" e "Car engine start" (OpenGameArt, CC0). Gemidos: "Grunts, male death and pain" (OpenGameArt, CC0). Originais em fontes_v16."""
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
B = os.path.dirname(os.path.abspath(__file__)); F = B + '/fontes_v16/'; SR = 44100; rng = np.random.default_rng(7)
def le(n): x, r = sf.read(F + n); x = x.mean(1) if x.ndim > 1 else x; assert r == SR; return x
def filtro(x, tipo, f): return sosfilt(butter(3, f, tipo, fs=SR, output='sos'), x)
def grava(n, x, rms): x = x * rms / np.sqrt((x ** 2).mean()); x = np.tanh(x * 1.1) / 1.1; sf.write(B + '/wav/' + n + '.wav', x, SR, subtype='PCM_16'); print(n, round(len(x) / SR, 2), 's pico', round(float(np.abs(x).max()), 2), 'emenda', round(float(abs(x[0] - x[-1])), 3))
def motor(n, grave, voltas):      # repete a volta curta, com a rotacao tremendo de leve para nao parecer maquina de costura; o tremor fecha no fim, para emendar
    x = le(n); N = len(x) * voltas; t = np.arange(N) / N; p = np.arange(N) + 260 * np.sin(2 * np.pi * 3 * t) + 120 * np.sin(2 * np.pi * 7 * t); y = np.interp(p % len(x), np.arange(len(x) + 1), np.append(x, x[0]))
    z = filtro(np.concatenate([y, y]), 'lowpass', grave)[N:]; return z * (1 + .06 * np.sin(2 * np.pi * 5 * t))
grava('motor_jog_loop', motor('loop_0.wav', 1500, 5), .2)
grava('partida', le('generic_car_startengine.wav'), .13)
x = le('death_pain_grunts.wav'); q = SR // 50; e = np.array([np.sqrt((b ** 2).mean()) for b in np.array_split(x, len(x) // q)]); on = e > .02; L = []; i = 0
while i < len(on):
    if on[i]:
        k = i
        while k < len(on) and on[k:k + 6].any(): k += 1
        L.append((i, k)); i = k
    i += 1
print([(round(a / 50, 1), round((b - a) / 50, 2), round(float(e[a:b].max()), 2)) for a, b in L]); C = [(a, b) for a, b in L if .25 < (b - a) / 50 < 1.1 and e[a:b].max() > .1][:5]
for n, (a, b) in enumerate(C): y = x[max(0, a - 1) * q:(b + 2) * q].copy(); f = int(.03 * SR); y[-f:] *= np.linspace(1, 0, f); grava('gemido_%d' % n, y, .15)