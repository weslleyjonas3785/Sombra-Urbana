# -*- coding: utf-8 -*-
"""MENU 5 (Python do ambiente de sons, depois do 4_limpa.py): pagina inicial da versao 28 em camadas.
Sai em menu/pronto: T_MenuFundo (cidade e painel, sem personagem, titulo e botoes), T_MenuPessoa, T_MenuMapa (R profundidade, G nuvens, B luzes), T_MenuMapa2 (R arvores, G agua, B asfalto molhado),
T_MenuTitulo (predios + SOMBRA URBANA + risco), T_MenuBotao, T_MenuBotaoOn, T_MenuIcones (5 lado a lado: continuar, partida, ajustes, creditos, sair). Medidas = pontos da imagem de 1672 x 941."""
import os, numpy as np, cv2
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'; S = A + 'pronto/'
t = open(A + '1_camadas.py', encoding='utf-8').read(); I = cv2.imread(A + 'original/limpa28.png'); H, W = I.shape[:2]; z = np.load(A + 'prof28.npy').clip(0, 1); Y, X = np.mgrid[:H, :W]
import onnxruntime as ort; exec(t[t.index('def dobra(b):'):t.index('G2 = dobra(I)')])
if not os.path.exists(A + 'original/dobro28.png') or os.path.getmtime(A + 'original/dobro28.png') < os.path.getmtime(A + 'original/limpa28.png'): cv2.imwrite(A + 'original/dobro28.png', dobra(I))
G2 = cv2.imread(A + 'original/dobro28.png')
# ---------------- personagem
perto = ((z > .80) & (X > 1215) & (X < 1565) & (Y > 385)).astype(np.uint8); perto[(Y > 765) & (X < 1250)] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats(perto); corpo = (lab == lab[600, 1400]).astype(np.uint8); gordo = cv2.dilate(corpo, np.ones((7, 7)))
m = np.where(gordo > 0, cv2.GC_PR_BGD, cv2.GC_BGD).astype(np.uint8); m[corpo > 0] = cv2.GC_PR_FGD; m[cv2.erode(corpo, np.ones((9, 9))) > 0] = cv2.GC_FGD
cv2.grabCut(I, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 2, cv2.GC_INIT_WITH_MASK); g = ((m == 1) | (m == 3)).astype(np.uint8); g = cv2.morphologyEx(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((7, 7))), cv2.MORPH_OPEN, np.ones((3, 3)))
n, lab, st, _ = cv2.connectedComponentsWithStats(g); g = (lab == lab[600, 1400]).astype(np.uint8)
al = cv2.GaussianBlur(cv2.resize(g * 255, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), (0, 0), 1.8); al = np.clip((al.astype(float) - 100) * 2, 0, 255).astype(np.uint8)
den = cv2.erode(g, np.ones((5, 5))); so = cv2.GaussianBlur(I.astype(np.float32) * den[..., None], (0, 0), 4) / (cv2.GaussianBlur(den.astype(np.float32), (0, 0), 4)[..., None] + 1e-3); fora = cv2.resize(1 - den, (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)
cv2.imwrite(S + 'T_MenuPessoa.png', np.dstack([np.where(fora[..., None] > 0, cv2.resize(so, (W * 2, H * 2)).clip(0, 255), G2).astype(np.uint8), al]))
# ---------------- fundo sem o personagem e sem titulo, botoes e frase
buraco = cv2.dilate(g, np.ones((13, 13))); f = cv2.inpaint(cv2.resize(I, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(buraco, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST), 7, cv2.INPAINT_TELEA)
F = np.where(cv2.resize(buraco, (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)[..., None] > 0, cv2.resize(f, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), G2).astype(np.float32)
tira = np.zeros((H, W), np.uint8); 
for x0, y0, x1, y1 in ((56, 66, 602, 338), (54, 378, 556, 456), (50, 452, 608, 546), (58, 544, 556, 620), (58, 624, 548, 700), (58, 704, 534, 780), (58, 804, 552, 862)): tira[y0:y1, x0:x1] = 255
q = cv2.resize(I, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.inpaint(q, cv2.resize(tira, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA); q = cv2.GaussianBlur(q, (0, 0), 5); q = cv2.resize(q, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC).astype(np.float32)
gr = np.random.default_rng(3).normal(0, 2.2, (H, W)).astype(np.float32); gr = cv2.resize(cv2.GaussianBlur(gr, (0, 0), .7), (W * 2, H * 2)); q = q + gr[..., None]; mt = cv2.GaussianBlur(cv2.resize(tira, (W * 2, H * 2)).astype(np.float32) / 255, (0, 0), 7)[..., None]; F = F * (1 - mt) + q * mt
cv2.imwrite(S + 'T_MenuFundo.png', F.clip(0, 255).astype(np.uint8))
# ---------------- mapas
mac = lambda m, q=3: cv2.GaussianBlur((m.astype(np.float32) * 255), (0, 0), q); hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); h, s_, v = [hsv[..., k].astype(int) for k in range(3)]; cena = np.clip((X - 600) / 120., 0, 1)      # o painel fica parado
zf = cv2.inpaint((np.clip(z / .8, 0, 1) * 255).astype(np.uint8), cv2.dilate(g, np.ones((13, 13))), 7, cv2.INPAINT_TELEA) * cena
ceu = mac(Y < 262, 10) * np.clip((290 - Y) / 70, 0, 1) * cena; ceu[(X > 1190)] *= np.clip((238 - Y[X > 1190]) / 45, 0, 1); 
luz = mac((v > 140) & (h < 30) & (s_ > 80) & (Y > 285) & (g == 0), 2.4) * 1.5 * cena
arv = mac((h > 25) & (h < 75) & (s_ > 45) & (v < 95) & (Y > 330) & (g == 0) & ~((X > 600) & (X < 1130) & (Y > 560) & (Y < 860)), 2) * cena
agua = np.maximum(mac((Y > 322) & (Y < 372) & (h > 95) & (h < 125) & (v > 45), 3), mac(((X - 752) / 92.) ** 2 + ((Y - 634) / 32.) ** 2 < 1, 3)) * cena; agua[(X > 725) & (X < 775) & (Y < 640)] = 0
rua = mac((v < 130) & (z > .12) & (z < .55) & (s_ < 130) & (Y > 440) & (g == 0) & ~((X > 560) & (X < 1130) & (Y > 560) & (Y < 800) & (h > 20) & (h < 70) & (s_ > 60)), 4) * cena
w8 = lambda *c: np.dstack([np.clip(k, 0, 255).astype(np.uint8) for k in c][::-1]); cv2.imwrite(S + 'T_MenuMapa.png', w8(cv2.GaussianBlur(zf.astype(np.float32), (0, 0), 2), ceu, luz)); cv2.imwrite(S + 'T_MenuMapa2.png', w8(arv, agua, rua))
# ---------------- titulo: recorte com transparencia pela claridade (o painel atras e quase preto)
def recorta(x0, y0, x1, y1, piso, chapa=None):
    c = G2[y0 * 2:y1 * 2, x0 * 2:x1 * 2].astype(np.float32); a = np.clip((c.max(2) - piso) / (255 - piso) * 1.6, 0, 1); a = a if chapa is None else np.maximum(a, chapa); return c, a
c, a = recorta(48, 66, 604, 336, 44); hh, ww = a.shape; yy, xx = np.mgrid[:hh, :ww] / 2.; letra = (yy > 160) & (yy < 244); a[letra] = np.clip((c.max(2)[letra] - 34) / 60, 0, 1); a *= np.clip(np.minimum(xx, ww / 2 - 1 - xx) / 16, 0, 1) * np.clip(yy / 14, 0, 1) * np.clip((hh / 2 - 1 - yy) / 6, 0, 1)
fu = 20 * (1 - a[..., None]); cor = np.clip((c - fu) / np.maximum(a[..., None], .06), 0, 255); cv2.imwrite(S + 'T_MenuTitulo.png', np.dstack([cor, a * 255]).astype(np.uint8))
# ---------------- botoes sem letra nem icone. Cada um sai do quadro (x-8, y-10) ate (x+w, y+h)
def botao(nome, x0, y0, x1, y1, pol, apaga, on):
    c = G2[y0 * 2:y1 * 2, x0 * 2:x1 * 2].astype(np.float32).copy(); ax0, ay0, ax1, ay1 = [(k - o) * 2 for k, o in zip(apaga, (x0, y0, x0, y0))]; e, d = c[ay0:ay1, ax0 - 10:ax0 - 2].mean(1), c[ay0:ay1, ax1 + 2:ax1 + 10].mean(1); k = np.linspace(0, 1, ax1 - ax0)[None, :, None]; e, d = [cv2.GaussianBlur(o[:, None], (0, 0), 6) for o in (e, d)]
    c[ay0:ay1, ax0:ax1] = e * (1 - k) + d * k; ch = np.zeros(c.shape[:2], np.uint8); cv2.fillPoly(ch, [np.array([((x - x0) * 2, (y - y0) * 2) for x, y in pol])], 255); ch = cv2.GaussianBlur(ch, (0, 0), 1).astype(np.float32) / 255
    a = np.maximum(ch * .93, np.clip((c.max(2) - 40) / 120, 0, 1) if on else 0); bd = np.clip(np.minimum.reduce([np.mgrid[:a.shape[0], :a.shape[1]][1], np.mgrid[:a.shape[0], :a.shape[1]][1][:, ::-1], np.mgrid[:a.shape[0], :a.shape[1]][0], np.mgrid[:a.shape[0], :a.shape[1]][0][::-1]]) / 10., 0, 1); cv2.imwrite(S + nome + '.png', np.dstack([c, a * bd * 255]).clip(0, 255).astype(np.uint8))
botao('T_MenuBotao', 56, 541, 612, 623, [(73, 551), (548, 551), (526, 613), (68, 613), (68, 557)], (84, 556, 480, 608), False)
botao('T_MenuBotaoOn', 50, 458, 606, 540, [(62, 468), (560, 468), (587, 500), (560, 532), (62, 532)], (80, 474, 538, 526), True)
# ---------------- icones brancos
ic = np.zeros((128, 640, 4), np.uint8); ic[..., :3] = 255
for k, (x, y, b) in enumerate(((112, 418, 26), (111, 501, 26), (111, 582, 26), (111, 663, 26), (112, 742, 26))):
    c = G2[(y - b) * 2:(y + b) * 2, (x - b) * 2:(x + b) * 2].astype(np.float32); c = c.min(2); a = np.clip((c - 60) / (np.percentile(c, 97) - 75), 0, 1); ic[12:116, k * 128 + 12:k * 128 + 116, 3] = a * 255
cv2.imwrite(S + 'T_MenuIcones.png', ic)
# ---------------- conferencia: tudo montado como na tela
def cola(b, n, x, y, w, h, cor=(1, 1, 1), rec=None):
    o = cv2.imread(S + n + '.png', -1).astype(np.float32); o = o if rec is None else o[:, rec[0]:rec[1]]; o = cv2.resize(o, (int(w * 2), int(h * 2)), interpolation=cv2.INTER_AREA); x, y = int(x * 2), int(y * 2); r = b[y:y + o.shape[0], x:x + o.shape[1]]; k = o[..., 3:] / 255; r[:] = r * (1 - k) + o[..., :3] * np.array(cor) * k
v = cv2.imread(S + 'T_MenuFundo.png').astype(np.float32); cola(v, 'T_MenuPessoa', 0, 0, W, H); cola(v, 'T_MenuTitulo', 48, 66, 556, 270)
for i in range(5): cola(v, 'T_MenuBotaoOn' if i == 2 else 'T_MenuBotao', 50 if i == 2 else 56, 376 + 81.3 * i + (0 if i == 2 else 2), 556, 82); cola(v, 'T_MenuIcones', 79, 386 + 81.3 * i, 64, 64, rec=(i * 128, i * 128 + 128))
a1 = cv2.resize(v, (W, H), interpolation=cv2.INTER_AREA); a2 = np.hstack([cv2.resize(cv2.imread(S + k + '.png'), (W // 3, H // 3), interpolation=cv2.INTER_AREA) for k in ('T_MenuFundo', 'T_MenuMapa', 'T_MenuMapa2')]); cv2.imwrite(A + 'previa.png', np.vstack([a1[:, :a2.shape[1]], a2])); print('camadas ok')