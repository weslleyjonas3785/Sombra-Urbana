# -*- coding: utf-8 -*-
"""SONS 5 (Python do ambiente): mede se da para entender cada fala. O Whisper ouve a fala limpa e com barulho de rua por cima; quanto maior a nota, mais nitida.
Uso: 5_clareza.py [pasta: wav ou wav_cru] [idioma] [parte do nome]  -> clareza_<pasta>_<idioma>.json"""
import glob, importlib.util, json, os, sys, numpy as np, librosa
from faster_whisper import WhisperModel
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sp = importlib.util.spec_from_file_location('v', A + '/1_vozes.py'); v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
pasta = sys.argv[1] if len(sys.argv) > 1 else 'wav'; idi = sys.argv[2] if len(sys.argv) > 2 else 'pt'; so = sys.argv[3] if len(sys.argv) > 3 else ''
W = WhisperModel(v.MD + 'whisper-turbo', device='cpu', compute_type='int8', cpu_threads=5); T = {}
for nome, quem, emo, tx in v.F:
    for q in quem: T[nome.replace('{v}', q)] = tx[idi].replace('{o}', 'o' if q[0] == 'm' else 'a')
R = {}; rng = np.random.default_rng(3); b = np.cumsum(rng.normal(size=16000 * 20)); b = b - np.convolve(b, np.ones(400) / 400, 'same'); b = b / np.sqrt((b ** 2).mean())


def ouve(x, txt):
    s, _ = W.transcribe(np.pad(x, 8000).astype(np.float32), beam_size=5, language=idi, condition_on_previous_text=False); s = list(s)
    o = ' '.join(q.text.strip() for q in s); return round(v.difflib.SequenceMatcher(None, v.norm(txt), v.norm(o)).ratio(), 3), round(float(np.mean([q.avg_logprob for q in s])) if s else -9, 2), o


for f in sorted(glob.glob('%s/%s/%s/voz_*.wav' % (A, pasta, idi))):
    k = os.path.basename(f)[:-4]
    if so not in k or k not in T: continue
    x = librosa.load(f, sr=16000)[0]; rms = np.sqrt((x ** 2).mean()); a = ouve(x, T[k]); c = ouve(x + b[:len(x)] * rms * .7, T[k])
    R[k] = dict(limpo=a[0], certeza=a[1], barulho=c[0], ouviu=a[2], texto=T[k], rms=round(float(rms), 3)); print(k, a[0], a[1], c[0], a[2], flush=True)
json.dump(R, open('%s/clareza_%s_%s.json' % (A, pasta, idi), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('FIM', len(R), 'media limpo %.3f' % np.mean([q['limpo'] for q in R.values()]), 'certeza %.2f' % np.mean([q['certeza'] for q in R.values()]), 'barulho %.3f' % np.mean([q['barulho'] for q in R.values()]))