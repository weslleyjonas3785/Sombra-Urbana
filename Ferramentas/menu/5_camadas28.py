# -*- coding: utf-8 -*-
"""MENU 5 (Python do ambiente de sons, depois do 4_limpa.py): pagina inicial da versao 28 em camadas.
Sai em menu/pronto: T_MenuFundo (cidade e painel, sem personagem, titulo e botoes), T_MenuPessoa, T_MenuMapa (R profundidade, G nuvens, B luzes), T_MenuMapa2 (R arvores, G agua, B asfalto molhado),
T_MenuTitulo (predios + SOMBRA URBANA + risco), T_MenuBotao, T_MenuBotaoOn, T_MenuIcones (5 lado a lado: continuar, partida, ajustes, creditos, sair). Medidas = pontos da imagem de 1672 x 941."""
import os, numpy as np, cv2
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'; S = A + 'pronto/'
t = open(A + '1_camadas.py', encoding='utf-8').read(); I = cv2.imread(A + 'original/limpa28.png'); H, W = I.shape[:2]; z = np.load(A + 'prof28.npy').clip(0, 1); Y, X = np.mgrid[:H, :W]
import onnxruntime as ort; exec(t[t.index('def dobra(b):'):t.index('G2 = dobra(I)')])
def so_mudou():      # refaz so onde a limpeza mudou, sem passar tudo na rede de novo (6 min)
    v = cv2.imread(A + 'original/dobro28.png'); d = np.abs(cv2.resize(v, (W, H), interpolation=cv2.INTER_AREA).astype(int) - I).max(2); d = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 3) > 12; d &= tudo_ > 0; d = cv2.dilate(d.astype(np.uint8), np.ones((9, 9))); k = cv2.GaussianBlur(cv2.resize(d * 255, (W * 2, H * 2)).astype(np.float32) / 255, (0, 0), 2)[..., None]; print('pontos refeitos', int(d.sum())); return (v * (1 - k) + cv2.resize(I, (W * 2, H * 2), interpolation=cv2.INTER_LANCZOS4) * k).astype(np.uint8)
tudo_ = np.zeros((H, W), np.uint8); tudo_[570:940, 980:1240] = 1
if not os.path.exists(A + 'original/dobro28.png') or os.path.getmtime(A + 'original/dobro28.png') < os.path.getmtime(A + 'original/limpa28.png'): cv2.imwrite(A + 'original/dobro28.png', dobra(I) if os.environ.get('TUDO') or not os.path.exists(A + 'original/dobro28.png') else so_mudou())
G2 = cv2.imread(A + 'original/dobro28.png')
# ---------------- personagem
lim = np.full((H, W), .60, np.float32); lim[(Y > 862) | ((Y > 700) & (X > 1480))] = .84      # la embaixo o murinho tambem esta perto
perto = ((z > lim) & (X > 1215) & (X < 1565) & (Y > 380)).astype(np.uint8); perto = cv2.morphologyEx(perto, cv2.MORPH_OPEN, np.ones((3, 3)))
n, lab, st, _ = cv2.connectedComponentsWithStats(perto); g = (lab == lab[600, 1400]).astype(np.uint8); g = (cv2.GaussianBlur(g.astype(np.float32), (0, 0), 2.2) > .5).astype(np.uint8)      # contorno liso
al = cv2.GaussianBlur(cv2.resize(g * 255, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), (0, 0), 1.8); al = np.clip((al.astype(float) - 100) * 2, 0, 255).astype(np.uint8)
den = cv2.erode(g, np.ones((5, 5))); so = cv2.GaussianBlur(I.astype(np.float32) * den[..., None], (0, 0), 4) / (cv2.GaussianBlur(den.astype(np.float32), (0, 0), 4)[..., None] + 1e-3); fora = cv2.resize(1 - den, (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)
cv2.imwrite(S + 'T_MenuPessoa.png', np.dstack([np.where(fora[..., None] > 0, cv2.resize(so, (W * 2, H * 2)).clip(0, 255), G2).astype(np.uint8), al]))
# ---------------- fundo sem o personagem e sem titulo, botoes e frase
buraco = cv2.dilate(g, np.ones((13, 13))); 
def espelha(b, m):      # atras do personagem: espelha a cidade em volta do contorno (so aparece uma beirada quando ele balanca)
    d, lab = cv2.distanceTransformWithLabels(m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(m == 0); ny, nx = np.zeros(lab.max() + 1, int), np.zeros(lab.max() + 1, int); ny[lab[ys, xs]] = ys; nx[lab[ys, xs]] = xs; yy, xx = np.where((m > 0) & (d < 46)); l = lab[yy, xx]; sy, sx = np.clip(2 * ny[l] - yy, 0, m.shape[0] - 1), np.clip(2 * nx[l] - xx, 0, m.shape[1] - 1); ok = m[sy, sx] == 0; r = b.copy(); r[yy[ok], xx[ok]] = b[sy[ok], sx[ok]]; resto = m.copy(); resto[yy[ok], xx[ok]] = 0; return r, resto
f = cv2.inpaint(cv2.resize(I, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(buraco, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST), 7, cv2.INPAINT_TELEA)
E2, resto = espelha(G2, cv2.resize(buraco, (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)); rs = cv2.GaussianBlur(resto.astype(np.float32), (0, 0), 3)[..., None]; F = (E2 * (1 - rs) + cv2.resize(f, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC) * rs).astype(np.float32) if 1 else np.where(cv2.resize(buraco, (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)[..., None] > 0, cv2.resize(f, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), G2).astype(np.float32)
tira = np.zeros((H, W), np.uint8); 
for x0, y0, x1, y1 in ((56, 66, 520, 222), (520, 202, 602, 222), (56, 222, 602, 312), (56, 312, 500, 338), (54, 378, 556, 456), (50, 452, 608, 546), (58, 544, 556, 620), (58, 624, 548, 700), (58, 704, 534, 780), (58, 804, 552, 862)): tira[y0:y1, x0:x1] = 255
q = cv2.resize(I, (W // 4, H // 4), interpolation=cv2.INTER_AREA); q = cv2.inpaint(q, cv2.resize(tira, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA); q = cv2.GaussianBlur(q, (0, 0), 5); q = cv2.resize(q, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC).astype(np.float32)
gr = np.random.default_rng(3).normal(0, 2.2, (H, W)).astype(np.float32); gr = cv2.resize(cv2.GaussianBlur(gr, (0, 0), .7), (W * 2, H * 2)); q = q + gr[..., None]; mt = cv2.GaussianBlur(cv2.resize(tira, (W * 2, H * 2)).astype(np.float32) / 255, (0, 0), 7)[..., None]; F = F * (1 - mt) + q * mt
cv2.imwrite(S + 'T_MenuFundo.png', F.clip(0, 255).astype(np.uint8))
# ---------------- mapas
mac = lambda m, q=3: cv2.GaussianBlur((m.astype(np.float32) * 255), (0, 0), q); hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); h, s_, v = [hsv[..., k].astype(int) for k in range(3)]; cena = np.clip((X - 600) / 120., 0, 1)      # o painel fica parado
zf = cv2.inpaint((np.clip(z / .8, 0, 1) * 255).astype(np.uint8), cv2.dilate(g, np.ones((13, 13))), 7, cv2.INPAINT_TELEA) * cena
mc = np.full((H // 2, W // 2), cv2.GC_PR_BGD, np.uint8); mc[:150 // 2] = cv2.GC_FGD; mc[150 // 2:300 // 2] = cv2.GC_PR_FGD; mc[330 // 2:] = cv2.GC_BGD; cv2.grabCut(cv2.resize(I, (W // 2, H // 2), interpolation=cv2.INTER_AREA), mc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)      # ceu recortado em volta dos predios
sc = ((mc == 1) | (mc == 3)).astype(np.uint8); sc = cv2.morphologyEx(sc, cv2.MORPH_CLOSE, np.ones((3, 3))); n, lab, st, _ = cv2.connectedComponentsWithStats(sc); sc = (lab == lab[10, 500]).astype(np.float32); ceu = cv2.GaussianBlur(cv2.resize(sc, (W, H)), (0, 0), 1.4) * 255 * cena
luz = mac((v > 140) & (h < 30) & (s_ > 80) & (Y > 285) & (g == 0), 2.4) * 1.5 * cena
arv = mac((h > 25) & (h < 75) & (s_ > 45) & (v < 95) & (Y > 330) & (g == 0) & ~((X > 600) & (X < 1130) & (Y > 560) & (Y < 860)), 2) * cena
agua = np.maximum(mac((Y > 322) & (Y < 372) & (h > 95) & (h < 125) & (v > 45), 3), mac(((X - 752) / 92.) ** 2 + ((Y - 634) / 32.) ** 2 < 1, 3)) * cena; agua[(X > 725) & (X < 775) & (Y < 640)] = 0
rua = mac((v < 130) & (z > .12) & (z < .55) & (s_ < 130) & (Y > 440) & (g == 0) & ~((X > 560) & (X < 1130) & (Y > 560) & (Y < 800) & (h > 20) & (h < 70) & (s_ > 60)), 4) * cena
col_ = (X > 705) & (X < 790) & (Y > 290) & (Y < 645); arv[col_] = agua[col_] = 0; arv[(X > 560) & (X < 625) & (Y > 600)] = 0      # a coluna da estatua e o poste nao balancam
w8 = lambda *c: np.dstack([np.clip(k, 0, 255).astype(np.uint8) for k in c][::-1]); cv2.imwrite(S + 'T_MenuMapa.png', w8(cv2.GaussianBlur(zf.astype(np.float32), (0, 0), 2), ceu, luz)); cv2.imwrite(S + 'T_MenuMapa2.png', w8(arv, agua, rua))
# ---------------- titulo: recorte com transparencia pela claridade (o painel atras e quase preto)
def recorta(x0, y0, x1, y1, piso, chapa=None):
    c = G2[y0 * 2:y1 * 2, x0 * 2:x1 * 2].astype(np.float32); a = np.clip((c.max(2) - piso) / (255 - piso) * 1.6, 0, 1); a = a if chapa is None else np.maximum(a, chapa); return c, a
c, a = recorta(48, 66, 604, 336, 44); hh, ww = a.shape; yy, xx = np.mgrid[:hh, :ww] / 2.; letra = (yy > 160) & (yy < 244); a[letra] = np.clip((c.max(2)[letra] - 66) / 50, 0, 1); a[~letra] *= np.clip((c.max(2)[~letra] - 44 - 40 * np.clip((xx[~letra] - 440) / 60, 0, 1)) / 30, 0, 1); a *= np.clip(np.minimum(xx, ww / 2 - 1 - xx) / 16, 0, 1) * np.clip(yy / 14, 0, 1) * np.clip((hh / 2 - 1 - yy) / 6, 0, 1)
a *= np.clip((xx + yy - 84) / 14, 0, 1)      # o risco laranja do canto fica no fundo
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
dq = ic[:, :128].copy(); dq[..., 3] = 0; k = np.zeros((128, 128), np.uint8); cv2.fillPoly(k, [np.array([(28, 24), (90, 24), (104, 38), (104, 104), (28, 104)])], 255); k[24:52, 44:86] = 0; k[30:46, 70:80] = 255; k[66:104, 42:90] = 0; k[74:80, 48:84] = 255; k[86:92, 48:84] = 255; dq[..., 3] = cv2.GaussianBlur(k, (0, 0), 1); cv2.imwrite(S + 'T_MenuIcones.png', np.hstack([ic, dq]))      # 6o: disquete (salvar)
# ---------------- letras dos botoes e rodape em portugues, ingles e espanhol (Roboto condensada da Unreal, licenca livre). A ordem das linhas e a de MeNome em hud.bp
from PIL import Image, ImageDraw, ImageFont
FT = 'D:/unreal/UE_5.8/Engine/Content/Slate/Fonts/Roboto-BoldCondensed.ttf'; fo = ImageFont.truetype(FT, 60); LE = [('Continuar', 'Continue', 'Continuar'), ('Criar partida (apaga o jogo salvo)', 'New game (erases the saved game)', 'Crear partida (borra la partida guardada)'), ('Criar partida', 'New game', 'Crear partida'), ('Configurações', 'Settings', 'Configuración'), ('Créditos', 'Credits', 'Créditos'), ('Sair', 'Quit', 'Salir'), ('Voltar', 'Back', 'Volver'), ('Salvar jogo', 'Save game', 'Guardar partida'), ('Salvar e ir para a tela inicial', 'Save and go to the title screen', 'Guardar e ir a la pantalla inicial')]
at = Image.new('L', (2400, 88 * len(LE)), 0)
for l, tres in enumerate(LE):
    for c, tx in enumerate(tres):
        q = Image.new('L', (1400, 88), 0); d = ImageDraw.Draw(q); d.text((4, 64), tx, font=fo, fill=255, anchor='ls'); lw = int(d.textlength(tx, font=fo)) + 8; q = q.crop((0, 0, lw, 88)); q = q.resize((740, 88), Image.LANCZOS) if lw > 740 else q; at.paste(q, (c * 800, l * 88)); print(tx, lw)
at = np.asarray(at); cv2.imwrite(S + 'T_MenuLetras.png', np.dstack([np.full_like(at, 255)] * 3 + [at]))
fr = ImageFont.truetype(FT.replace('BoldCondensed', 'Medium'), 34); rd = Image.new('RGBA', (1112, 360), (220, 220, 220, 0))
for l, tx in enumerate(('SOBREVIVA · EXPLORE · EVOLUA', 'SURVIVE · EXPLORE · EVOLVE', 'SOBREVIVE · EXPLORA · EVOLUCIONA')):
    q = Image.new('RGBA', (1112, 120), (220, 220, 220, 0)); d = ImageDraw.Draw(q); d.rectangle((28, 14, 430, 17), fill=(214, 170, 110, 255)); d.rectangle((600, 14, 990, 17), fill=(200, 185, 160, 200)); d.polygon([(440, 11), (588, 11), (574, 23), (454, 23)], fill=(255, 160, 20, 255))
    m1 = Image.new('L', (1112, 120), 0); e = ImageDraw.Draw(m1); esp = 9; lw = sum(e.textlength(k, font=fr) + esp for k in tx); x = 512 - lw / 2
    for k in tx: e.text((x, 84), k, font=fr, fill=255, anchor='ls'); x += e.textlength(k, font=fr) + esp
    q.paste((205, 205, 205, 255), (0, 0), m1); rd.paste(q, (0, l * 120))
rd = np.asarray(rd); cv2.imwrite(S + 'T_MenuRodape.png', np.dstack([rd[..., 2], rd[..., 1], rd[..., 0], rd[..., 3]]))
# a compressao da Unreal pede tamanho multiplo de 4
for n in ('T_MenuFundo', 'T_MenuPessoa', 'T_MenuMapa', 'T_MenuMapa2'): o = cv2.imread(S + n + '.png', -1); cv2.imwrite(S + n + '.png', cv2.resize(o, (o.shape[1] // 4 * 4, o.shape[0] // 4 * 4), interpolation=cv2.INTER_AREA))
# ---------------- conferencia: tudo montado como na tela
def cola(b, n, x, y, w, h, cor=(1, 1, 1), rec=None):
    o = cv2.imread(S + n + '.png', -1).astype(np.float32); o = o if rec is None else o[:, rec[0]:rec[1]]; o = cv2.resize(o, (int(w * 2), int(h * 2)), interpolation=cv2.INTER_AREA); x, y = int(x * 2), int(y * 2); r = b[y:y + o.shape[0], x:x + o.shape[1]]; o = o[:r.shape[0], :r.shape[1]]; k = o[..., 3:] / 255; r[:] = r * (1 - k) + o[..., :3] * np.array(cor) * k
v = cv2.imread(S + 'T_MenuFundo.png').astype(np.float32); v = cv2.resize(v, (W * 2, H * 2)); cola(v, 'T_MenuPessoa', 0, 0, W, H); cola(v, 'T_MenuRodape', 48, 804, 556, 180); cola(v, 'T_MenuTitulo', 48, 66, 556, 270)
for i in range(5): cola(v, 'T_MenuBotaoOn' if i == 2 else 'T_MenuBotao', 50 if i == 2 else 56, 376 + 81.3 * i + (0 if i == 2 else 2), 556, 82); cola(v, 'T_MenuIcones', 79, 386 + 81.3 * i, 64, 64, rec=(i * 128, i * 128 + 128))
cola(v, 'T_MenuLetras', 168, 386, 1200, 396)
a1 = cv2.resize(v, (W, H), interpolation=cv2.INTER_AREA); a2 = np.hstack([cv2.resize(cv2.imread(S + k + '.png'), (W // 3, H // 3), interpolation=cv2.INTER_AREA) for k in ('T_MenuFundo', 'T_MenuMapa', 'T_MenuMapa2')]); cv2.imwrite(A + 'previa.png', np.vstack([a1[:, :a2.shape[1]], a2])); print('camadas ok')