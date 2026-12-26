# -*- coding: utf-8 -*-
"""SONS 2 (Python do ambiente): so arruma o volume das falas. A atuacao fica como saiu do 1_vozes.py.
NAO mude o tom, a duracao nem comprima a voz aqui: foi isso que deixou as falas roboticas na versao 5. Voz de mulher se acerta na REFERENCIA (TIMBRE, no 1_vozes.py).
As gravacoes originais ficam em wav_cru/<idioma>; o resultado vai para wav/<idioma>. Fala nova: rode este depois do 1_vozes.py e antes do 3_importar.py."""
import glob, os, shutil, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')


def suave(x, sr):
    x = sosfiltfilt(butter(2, 65, 'high', fs=sr, output='sos'), x)                                  # tira so o ronco
    x = x + .22 * sosfiltfilt(butter(1, [2500, 6000], 'band', fs=sr, output='sos'), x)              # um pouco de consoante
    e = np.sqrt(np.convolve(x ** 2, np.ones(int(.05 * sr)) / int(.05 * sr), 'same')); fala = np.sqrt((x[e > e.max() * .15] ** 2).mean())
    return x * min(.13 / fala, .95 / np.abs(x).max())                                               # mesmo volume para todas, sem estourar


if __name__ == '__main__':
    fs = [f.replace('\\', '/') for f in sorted(glob.glob(A + '/wav/??/voz_*.wav')) if len(sys.argv) < 2 or any(p in f for p in sys.argv[1].split(','))]
    for f in fs:
        cru = f.replace('/wav/', '/wav_cru/'); os.makedirs(os.path.dirname(cru), exist_ok=True)
        if not os.path.exists(cru): shutil.copy2(f, cru)
        x, sr = sf.read(cru); x = x if x.ndim == 1 else x.mean(1)
        if 'atendente' not in f: x = suave(x, sr)
        sf.write(f, x.astype('float32'), sr, subtype='PCM_16')
    print('falas prontas', len(fs))
