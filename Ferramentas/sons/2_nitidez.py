# -*- coding: utf-8 -*-
"""SONS 2 (Python do ambiente): acerta o tom (mulher aguda, homem grave) e deixa as falas nitidas.
As gravacoes como sairam do 1_vozes.py ficam em wav_cru/<idioma>; o resultado vai para wav/<idioma>. Fala nova: rode este depois do 1_vozes.py e antes do 3_importar.py."""
import glob, os, re, shutil, sys, numpy as np, librosa, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt
from concurrent.futures import ProcessPoolExecutor
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
ALVO = {'f1': 218.0, 'f2': 198.0, 'm1': 122.0, 'm2': 136.0}


def tom(x, sr):
    y = librosa.resample(x, orig_sr=sr, target_sr=16000); q = librosa.yin(y, fmin=70, fmax=420, sr=16000, frame_length=1024, hop_length=256); e = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]; n = min(len(q), len(e)); q, e = q[:n], e[:n]
    v = q[(e > e.max() * .25) & (q < 410) & (q > 72)]; return float(np.median(v)) if len(v) else 0


def wsola(x, vel, sr):       # muda a duracao sem mudar o tom, emendando pedacos parecidos da onda
    w = int(.032 * sr) // 2 * 2; h = w // 2; busca = int(.011 * sr); j = np.hanning(w + 1)[:w]; n = int(len(x) / vel); y = np.zeros(n + 2 * w); g = np.zeros(n + 2 * w); x = np.concatenate([np.zeros(busca), x, np.zeros(2 * w + 2 * busca)]); p = busca; i = 0
    while i < n:
        y[i:i + w] += x[p:p + w] * j; g[i:i + w] += j; i += h; alvo = x[p + h:p + h + h]; c = int(i * vel) + busca
        if c + busca + h + w > len(x): break
        z = x[c - busca:c + busca + h]; co = np.correlate(z, alvo, 'valid'); en = np.sqrt(np.convolve(z ** 2, np.ones(h), 'valid') + 1e-6); p = c - busca + int(np.argmax(co / en))
    return (y / np.maximum(g, .3))[:n]


def nitida(x, sr):
    x = sosfiltfilt(butter(2, 85, 'high', fs=sr, output='sos'), x)
    x = x - .3 * sosfilt(butter(1, [220, 480], 'band', fs=sr, output='sos'), x)                                 # tira o abafado
    x = x + 1.1 * sosfiltfilt(butter(1, [2200, 5200], 'band', fs=sr, output='sos'), x) + 1.3 * sosfiltfilt(butter(1, 5200, 'high', fs=sr, output='sos'), x)      # consoantes e ar
    e = np.sqrt(np.convolve(x ** 2, np.ones(int(.03 * sr)) / int(.03 * sr), 'same') + 1e-9); r = np.sqrt((x ** 2).mean()); x = x * np.clip((e / (1.2 * r)), 1, None) ** -.45      # segura os picos
    x = x * (.105 / max(1e-6, np.sqrt((x ** 2).mean()))); return np.tanh(x * 1.05) / 1.05 * .93


def faz(f):
    cru = f.replace('/wav/', '/wav_cru/'); k = os.path.basename(f)[4:-4]; os.makedirs(os.path.dirname(cru), exist_ok=True)
    if not os.path.exists(cru): shutil.copy2(f, cru)
    x, sr = sf.read(cru); x = x if x.ndim == 1 else x.mean(1); q = re.search(r'_([mf][12])(_|$)', k); a = b = tom(x, sr)
    if q and a and k != 'atendente':
        s = float(np.clip(12 * np.log2(ALVO[q[1]] / a), -5, 6.5)); s = s if q[1][0] == 'f' else min(s, 0.0)      # homem so desce
        if abs(s) > .4: v = 2 ** (s / 12); x = wsola(librosa.resample(x, orig_sr=sr * v, target_sr=sr, res_type='soxr_hq'), 1 / v, sr); b = tom(x, sr)
    if k != 'atendente': x = nitida(x, sr)
    sf.write(f, x.astype('float32'), sr, subtype='PCM_16'); return k, a, b


if __name__ == '__main__':
    fs = [f.replace('\\', '/') for f in sorted(glob.glob(A + '/wav/??/voz_*.wav')) if len(sys.argv) < 2 or any(p in f for p in sys.argv[1].split(','))]
    with ProcessPoolExecutor(7) as ex: r = list(ex.map(faz, fs))
    for g in 'fm': k = [(x[1], x[2]) for x in r if '_%s1' % g in x[0] or '_%s2' % g in x[0]]; print('mulheres' if g == 'f' else 'homens', len(k), 'tom antes %.0f depois %.0f' % tuple(np.median(k, 0)), 'extremos', int(min(b for a, b in k)), int(max(b for a, b in k)))
    print('falas acertadas', len(r))