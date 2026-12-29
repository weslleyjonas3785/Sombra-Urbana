# -*- coding: utf-8 -*-
"""SONS 2 (python normal, ambiente em sons/ambiente): corta e trata as gravacoes de original/ (BigSoundBank, uso livre)
e gera wav/<nome>.wav mono 44,1 kHz (os 'amb_*' em estereo). Nomes com _loop emendam sem estalo.
Rode: ambiente/Scripts/python.exe 2_efeitos.py   e depois 3_importar.py dentro da Unreal."""
import os, sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
A = os.path.dirname(os.path.abspath(__file__)); SR = 44100; rng = np.random.default_rng(4)
os.makedirs(A + '/wav', exist_ok=True)


def le(n, a=0, b=None, estereo=False):
    x, sr = sf.read('%s/original/%s.ogg' % (A, n), always_2d=True)
    x = x[int(a * sr):None if b is None else int(b * sr)]
    if sr != SR: x = resample_poly(x, 147, 160, axis=0)
    return x if estereo else x.mean(1)


def filtro(x, tipo, f): return sosfilt(butter(4, f, tipo, fs=SR, output='sos'), x, axis=0)
def tom(x, k):       # k>1 mais agudo e curto
    i = np.arange(0, len(x) - 1, k); return np.interp(i, np.arange(len(x)), x)
def bordas(x, a=.004, b=.03):
    x = x.copy(); n, m = int(a * SR), int(b * SR); e = np.ones(len(x)); e[:n] = np.linspace(0, 1, n); e[-m:] *= np.linspace(1, 0, m)
    return x * (e[:, None] if x.ndim == 2 else e)
def laco(x, s=.6):   # emenda o fim no comeco
    n = int(s * SR); w = np.linspace(0, 1, n); w = w[:, None] if x.ndim == 2 else w
    y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); return y
def soma(dur, *partes):
    y = np.zeros(int(dur * SR))
    for t, x, g in partes: i = int(t * SR); m = min(len(x), len(y) - i); y[i:i + m] += x[:m] * g
    return y
def grava(n, x, pico=.89, rms=None):
    if os.environ.get('SO') and n not in os.environ['SO'].split(','): return      # $env:SO='nome' grava so um
    p = np.abs(x).max() + 1e-9; x = x / p * pico
    if rms:
        x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * rms; x = np.tanh(x * 1.1) / 1.1
    sf.write(A + '/wav/' + n + '.wav', x.astype(np.float32), SR, subtype='PCM_16'); print('%-22s %5.1fs' % (n, len(x) / SR))
def norm(x): return x / (np.abs(x).max() + 1e-9)
def ataque(x, a, d, lim=.25):   # recorta a partir do primeiro golpe depois de 'a'
    y = x[int(a * SR):int((a + d + .5) * SR)]; i = np.argmax(np.abs(y) > np.abs(y).max() * lim); return bordas(norm(y[max(0, i - 150):i + int(d * SR)]))


# ---------------------------------------------------------------- armas
def tiro(x, grave, dur):
    x = norm(x); i = np.argmax(np.abs(x) > .3); x = x[max(0, i - 60):i + int(dur * SR)]
    t = np.arange(len(x)) / SR; g = np.sin(2 * np.pi * grave * t * np.exp(-t * 3)) * np.exp(-t * 16)
    return bordas(np.tanh((norm(x) * 1.5 + g * .8) * 1.4), .0005, .25)
grava('tiro_pistola', tiro(le('0437'), 85, 1.4)); grava('tiro_fuzil', tiro(tom(le('0397'), 1.12), 70, 1.2)); grava('tiro_smg', tiro(tom(le('0438'), 1.25), 95, .9)); grava('tiro_escopeta', tiro(tom(le('0397'), .8), 48, 1.9))
fe, tr, mt, ch = le('0191'), le('1540'), le('0773'), le('0378')
clique = [ataque(fe, t, .16) for t in (1.05, 1.35, 2.3, 3.4)] + [ataque(tr, t, .2) for t in (.85, 1.2, 1.55)]
metal = ataque(mt, 3.2, .25)
# recarga: gravacoes reais (OpenGameArt, CC0: SpringySpringo, BMacZero, zer0_sol) postas no tempo em que a mao faz cada gesto na animacao
def leR(n, a, b):
    x, sr = sf.read(A + '/original/recarga/' + n, always_2d=True); x = x.mean(1)[int(a * sr):int(b * sr)]
    return bordas(norm(resample_poly(x, SR, sr) if sr != SR else x), .003, .04)
SH = 'shotgun/ShotgunSounds/'
grava('recarga_pistola', soma(1.85, (.1, leR('reload.wav', .08, .4), .75), (.96, leR('reload.wav', .57, .9), .9), (1.38, leR('reload.wav', 1.02, 1.4), 1)))
grava('recarga_fuzil', soma(2.2, (.32, leR('assaultriflereload1_0.wav', .25, .7), .8), (.86, leR('assaultriflereload1_0.wav', 1.02, 1.18), 1), (1.28, leR('assaultriflereload1_0.wav', 1.18, 1.5), 1)))
grava('recarga_escopeta', soma(2.3, *[(.1 + i * .38, clique[4 + i % 3], .8) for i in range(4)], (1.75, clique[3], 1), (1.95, clique[5], 1)))
grava('recarga_cartucho', soma(.72, (.22, leR(SH + 'Subsequent Shells.mp3', .64, .82), .25), (.27, leR(SH + 'Subsequent Shells.mp3', .87, 1.2), 1)), .7)      # o cartucho entra em .54 s
grava('recarga_bomba', soma(.75, (.16, leR(SH + 'Rack.mp3', .6, 1.02), 1)), .85)
t = np.arange(int(1.3 * SR)) / SR      # pneu furado: estouro e ar escapando
grava('pneu_fura', bordas(np.tanh(rng.normal(size=len(t)) * np.exp(-t * 60) * 1.6 + np.sin(2 * np.pi * 70 * t * np.exp(-t * 4)) * np.exp(-t * 18) * 1.3) + filtro(rng.normal(size=len(t)), 'bandpass', [2200, 7500]) * .5 * np.exp(-t * 2.6) * np.minimum(1, t / .03), .0005, .3), .85)
grava('sem_bala', clique[2], .5); grava('sacar', soma(.6, (0, clique[0], .5), (.2, clique[5], .8)), .6)
t = np.arange(int(.35 * SR)) / SR
grava('impacto', bordas(np.tanh((rng.normal(size=len(t)) * np.exp(-t * 55) + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 30)) * 1.2)), .7)

# ---------------------------------------------------------------- policia e carros
T = 6.0; t = np.arange(int(T * SR)) / SR             # sirene eletronica: sobe e desce (wail)
f = 620 + 830 * (.5 - .5 * np.cos(2 * np.pi * t / 3)) ** .8; f = np.concatenate([f]); fase = np.cumsum(f) / SR; fase *= np.round(fase[-1]) / fase[-1]; w = 2 * np.pi * fase
s = np.tanh(1.8 * np.sin(w)) + .35 * np.sin(2 * w + .4) + .2 * np.sin(3 * w); eco = np.roll(s, int(.11 * SR)) * .25 + np.roll(s, int(.23 * SR)) * .13
grava('sirene_loop', filtro(np.concatenate([s + eco] * 2), 'bandpass', [450, 5200])[len(s):], .85)
T = 2.8; t = np.arange(int(T * SR)) / SR; f = 700 + 800 * ((t * 5 / 1.4) % 1) ** .8; w = 2 * np.pi * np.cumsum(f) / SR
grava('sirene_curta', bordas(filtro(np.tanh(2 * np.sin(w)), 'bandpass', [450, 5200])[:int(.85 * SR)], .02, .1), .8)
grava('porta_carro', ataque(le('0655'), 3.4, .9, .15)); grava('porta_carro_abre', ataque(le('0655'), 0, .8, .15), .7)
grava('motor_loop', laco(filtro(le('0966', 8, 13.5), 'lowpass', 2600), .8), rms=.16)
grava('freada', bordas(filtro(le('0187', 12, 14.5), 'highpass', 250), .05, .4), .7)
grava('buzina', bordas(np.tanh(sum(np.sin(2 * np.pi * h * np.arange(int(.5 * SR)) / SR) * g for h, g in ((415, 1), (522, 1), (830, .4), (1044, .4), (1245, .25)))), .01, .06), .6)

# ---------------------------------------------------------------- roubo
grava('digitando', bordas(soma(2.3, (0, le('1730', 0, 2.2), 1), *[(.15 + i * .24, bordas((np.sin(2 * np.pi * a * np.arange(int(.09 * SR)) / SR) + np.sin(2 * np.pi * b * np.arange(int(.09 * SR)) / SR)) * .05, .005, .02), 1) for i, (a, b) in enumerate([(697, 1209), (941, 1336), (697, 1209), (770, 1336), (852, 1477), (697, 1336)])])), .7)
grava('gazua_loop', laco(np.concatenate([le('0191', .9, 2.9), le('0378', 3, 5)]), .2), rms=.09)
x = filtro(tom(le('0184', 1.5, 9.5), .62), 'lowpass', 3800); _n = len(x); _t = np.arange(_n) / SR; _r = filtro(rng.standard_normal(_n), 'bandpass', (1700, 5200)) * (.55 + .45 * np.sin(2 * np.pi * 13 * _t) ** 2) * (.7 + .3 * np.sin(2 * np.pi * .7 * _t))      # broca gigante: motor grave e metal raspando
grava('broca_loop', laco(norm(x) + norm(_r) * .33 + .22 * np.sin(2 * np.pi * 55 * _t) * (1 + .3 * np.sin(2 * np.pi * 27 * _t)), .6), rms=.17)
grava('furadeira_loop', laco(le('0184', 1.5, 8), .5), rms=.14); grava('corta', soma(.7, (0, ataque(tr, .85, .3), 1), (.12, metal, .8), (.2, ataque(le('0359'), 1, .4), .7)))
grava('porta_abre', ataque(le('0224'), 0, 1.5, .1), .7); grava('porta_fecha', ataque(le('0224'), 2.2, .9, .3), .8); grava('destrancou', ataque(ch, .9, .8, .2), .8)
grava('cofre_abre', soma(2.4, (0, tom(clique[4], .6), 1), (.4, bordas(norm(le('0616', 3.6, 5.3)), .05, .4), .6)))
grava('alarme_loop', np.concatenate([bordas(np.sign(np.sin(2 * np.pi * h * np.arange(int(.28 * SR)) / SR)) * .5 + np.sin(2 * np.pi * h * np.arange(int(.28 * SR)) / SR) * .5, .003, .006) for h in (2350, 1850)] * 3), .6)
# ligacao para o 190: toque de chamada brasileiro (425 Hz) e o clique de quem atende
_lin = lambda d: np.sin(2 * np.pi * 425 * np.arange(int(d * SR)) / SR) * .5
grava('chamando', soma(2.4, (.05, bordas(_lin(1.0), .01, .02), 1), (1.75, bordas(_lin(.55), .01, .01), 1)), .3)
grava('atende', bordas(filtro(np.random.default_rng(4).normal(0, 1, int(.05 * SR)) * np.exp(-np.arange(int(.05 * SR)) / (.008 * SR)), 'high', 900), .001, .01), .35)
# macarico (chiado com estalos) e notas sendo contadas e guardadas
_g = np.random.default_rng(9); _n = int(2.6 * SR); _x = filtro(_g.normal(0, 1, _n), 'high', 1400) * .5 + filtro(_g.normal(0, 1, _n), 'low', 300) * 1.2
for _i in _g.integers(0, _n - 900, 46): _x[_i:_i + 900] += _g.normal(0, 1, 900) * np.exp(-np.arange(900) / 90.) * _g.uniform(1, 3)
grava('macarico_loop', laco(_x, .5), .6, .11)
_x = np.zeros(int(1.5 * SR))
for _t, _d, _f in [(.06 + .07 * _k, .045, 2200) for _k in range(6)] + [(.78, .2, 900), (1.0, .16, 700)]:
    _m = int(_d * SR); _i = int(_t * SR); _x[_i:_i + _m] += filtro(_g.normal(0, 1, _m), 'high', _f) * np.sin(np.pi * np.arange(_m) / _m) ** 2 * (1 if _d < .1 else .55)
grava('notas_loop', _x, .4)
grava('bip', bordas(np.sin(2 * np.pi * 1500 * np.arange(int(.09 * SR)) / SR), .003, .02), .4); grava('bip_erro', bordas(np.sign(np.sin(2 * np.pi * 190 * np.arange(int(.35 * SR)) / SR)), .003, .03), .3)
grava('alarme_desligado', soma(.5, (0, bordas(np.sin(2 * np.pi * 880 * np.arange(int(.12 * SR)) / SR)), 1), (.15, bordas(np.sin(2 * np.pi * 1320 * np.arange(int(.22 * SR)) / SR)), 1)), .4)
n = int(.32 * SR); r = rng.normal(size=n) * np.sin(np.pi * np.arange(n) / n) ** 2; grava('pegar', filtro(r, 'bandpass', [900, 6000]), .35)
grava('mascara', bordas(filtro(np.concatenate([r, r * .8, r * .6]), 'bandpass', [400, 3500])), .4)
grava('dinheiro', soma(.8, *[(.0 + i * .07, bordas(filtro(rng.normal(size=int(.05 * SR)), 'bandpass', [2500, 9000]) * np.exp(-np.arange(int(.05 * SR)) / SR * 60)), .8) for i in range(7)]), .45)
grava('compra', soma(1.3, (0, ataque(le('0579', 3.8, 7), .2, .4), .5), (.25, bordas(np.sin(2 * np.pi * 2093 * np.arange(int(.9 * SR)) / SR) * np.exp(-np.arange(int(.9 * SR)) / SR * 5), .002, .2), .6), (.32, bordas(np.sin(2 * np.pi * 2637 * np.arange(int(.9 * SR)) / SR) * np.exp(-np.arange(int(.9 * SR)) / SR * 5), .002, .2), .5)), .5)
grava('algema', soma(1.0, *[(.05 + i * .045, tom(clique[i % 3], 1.5) * np.exp(-np.arange(len(tom(clique[i % 3], 1.5))) / SR * 40), .7) for i in range(7)], (.45, clique[5], .9), *[(.6 + i * .04, tom(clique[1], 1.6)[:1500], .5) for i in range(5)]))
grava('lixeira', soma(1.2, (0, bordas(norm(le('0053', .2, .9))), .5), (.35, tom(metal, .55), 1), (.4, tom(clique[4], .5), .6)))
grava('clique', bordas(np.sin(2 * np.pi * 900 * np.arange(int(.035 * SR)) / SR), .002, .015), .3)


# ---------------------------------------------------------------- ambientes (estereo)
grava('amb_cidade_loop', laco(le('2722', 20, 65, True), 2), rms=.09); grava('amb_praia_loop', laco(le('1447', 5, 40, True), 2), rms=.09)
grava('amb_restaurante_loop', laco(le('3542', 45, 80), 2), rms=.1); grava('amb_loja_loop', laco(le('0579', 5, 35), 2), rms=.05); grava('amb_menu_loop', laco(le('0680', 2, 34, True), 2), rms=.07)

# ---------------------------------------------------------------- vida na rua: passos, carros, clima, itens
def golpes(x, n, dur, antes=.03, sep=.28):
    """acha n batidas fortes separadas por pelo menos sep segundos"""
    e = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); r = []; e = e.copy()
    while len(r) < n and e.max() > 0:
        i = int(e.argmax()); r.append(i); e[max(0, i - int(sep * SR)):i + int(sep * SR)] = 0
    return [bordas(norm(x[max(0, i - int(antes * SR)):i + int(dur * SR)]), .003, .05) for i in sorted(r)]
for i, x in enumerate(golpes(filtro(le('0514'), 'highpass', 90), 6, .22)): grava('passo_%d' % (i + 1), x, .75)
grava('carro_passa', bordas(le('2987', 3, 12), .8, 1.2), rms=.17)
grava('carro_liga', bordas(le('0189', 0, 3.2), .02, .4), .85)
grava('explosao', bordas(np.tanh((np.pad(norm(le('1807')), (0, SR * 3))[:SR * 3] + np.pad(norm(tom(le('1808'), .55)), (0, SR * 3))[:SR * 3] + np.sin(2 * np.pi * 42 * np.arange(SR * 3) / SR) * np.exp(-np.arange(SR * 3) / SR * 3) + filtro(rng.normal(size=SR * 3), 'lowpass', 500) * 3 * np.exp(-np.arange(SR * 3) / SR * 2.2)) * 1.3), .001, .5), .95)
grava('fogo_loop', laco(le('0987', 5, 17), 1), rms=.11)
grava('batida', bordas(np.tanh((np.pad(norm(ataque(le('0378'), 3, .8)), (0, SR))[:SR] + np.pad(norm(tom(metal, .4)), (0, SR))[:SR] * 1.2 + filtro(rng.normal(size=SR), 'lowpass', 1400) * np.exp(-np.arange(SR) / SR * 9) * 2.5) * 1.2), .001, .2), .9)
vid = filtro(rng.normal(size=SR), 'highpass', 3500) * np.exp(-np.arange(SR) / SR * 7) * (rng.random(SR) > .6); grava('vidro', bordas(vid, .001, .2), .6)
grava('atropela', bordas(np.tanh((filtro(rng.normal(size=SR // 2), 'lowpass', 260) * np.exp(-np.arange(SR // 2) / SR * 14) * 6 + np.sin(2 * np.pi * 70 * np.arange(SR // 2) / SR) * np.exp(-np.arange(SR // 2) / SR * 18))), .001, .1), .9)
grava('campainha', bordas(le('0160'), .005, .3), .7); grava('mordida', bordas(le('1113', 0, 2.6), .01, .3), .7); grava('gole', bordas(le('3247', 1, 4), .02, .3), .8)
# esparadrapo: tres puxadas do rolo, o rasgo, e de novo (5 s; a bandagem usa 3 s, o kit medico os 5)
def esparadrapo():
    f = le('0298'); f = f / np.abs(f).max(); f = np.tanh(f * 6) / 1.0; f = filtro(f, 'highpass', 350); z = np.zeros(int(5.0 * SR))
    def poe(em, de, dura, k, v): x = bordas(tom(f[int(de * SR):int((de + dura * k) * SR)], k), .015, .05); i = int(em * SR); x = x[:len(z) - i]; z[i:i + len(x)] += x * v
    for em in (.1, 2.75): poe(em, .3, .75, 1.0, .75); poe(em + .95, 1.3, .6, 1.12, .9); poe(em + 1.7, 1.5, .22, 1.9, 1.35)
    return z
grava('bandagem', esparadrapo(), .85);
grava('splash', bordas(le('1519'), .002, .3), .8); grava('bracada', bordas(le('1529'), .002, .3), .6)
grava('trovao_1', bordas(le('3113'), .01, .8), .9); grava('trovao_2', bordas(le('3114'), .01, .8), .9)
grava('amb_chuva_loop', laco(le('1289', 5, 45, True), 2), rms=.12); grava('amb_vento_loop', laco(le('0904', 10, 45, True), 2), rms=.06)
grava('amb_pessoas_loop', laco(le('2969', 10, 60, True), 2), rms=.07); grava('amb_cidade_loop', laco(le('2722', 20, 65, True), 2), rms=.14); grava('amb_menu_loop', laco(le('0680', 2, 34, True), 2), rms=.13)
grava('motor_loop', laco(filtro(le('0966', 8, 13.5), 'lowpass', 3200), .8), rms=.22); grava('sirene_curta', bordas(filtro(np.tanh(2 * np.sin(w)), 'bandpass', [450, 5200])[:int(.85 * SR)], .02, .1), .8)
# folhas da moita: varios roces curtos de ruido agudo
grava('folhas', soma(1.1, *[(float(t), bordas(filtro(rng.normal(size=int(d * SR)), 'bandpass', [f0, f0 * 3.2]) * np.random.default_rng(i).random(int(d * SR) // 90 + 1).repeat(90)[:int(d * SR)] ** 2, d * .3, d * .55), g) for i, (t, d, f0, g) in enumerate(zip(np.linspace(0, .75, 11), rng.uniform(.1, .32, 11), rng.uniform(1500, 3400, 11), rng.uniform(.4, 1, 11)))]), .55)
