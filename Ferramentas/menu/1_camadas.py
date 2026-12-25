# -*- coding: utf-8 -*-
"""MENU 1 (Python do ambiente de sons): separa a imagem da tela inicial (original/tela.webp, enviada pelo dono do jogo) em camadas para ela se mexer.
Sai em menu/pronto: T_MenuFundo (cidade sem o personagem), T_MenuPessoa (personagem recortado), T_MenuMapa (R profundidade, G nuvens, B luzes),
T_MenuMapa2 (R arvores, G agua, B asfalto molhado), T_MenuTitulo. Depois: rodar.ps1 menu/ue_2_menu.py -Editor"""
import os, urllib.request, numpy as np, cv2, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from huggingface_hub import hf_hub_download as baixa
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'; S = A + 'pronto/'; os.makedirs(S, exist_ok=True)
I = cv2.cvtColor(np.asarray(Image.open(A + 'original/tela.webp').convert('RGB')), cv2.COLOR_RGB2BGR); H, W = I.shape[:2]; PX = 411      # PX = onde acaba o painel
if not os.path.exists(A + 'prof.npy'):
    s = ort.InferenceSession(baixa('onnx-community/depth-anything-v2-small', 'onnx/model.onnx', local_dir=A + 'modelo'), providers=['CPUExecutionProvider'])
    a = cv2.resize(I[:, :, ::-1], (1064, 602), interpolation=cv2.INTER_CUBIC) / 255.; a = ((a - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    z = np.squeeze(s.run(None, {s.get_inputs()[0].name: a})[0]); np.save(A + 'prof.npy', cv2.resize((z - z.min()) / (z.max() - z.min()), (W, H), interpolation=cv2.INTER_CUBIC))
z = np.load(A + 'prof.npy'); z = np.clip(z / .62, 0, 1)      # 1 = personagem
# ---------------- personagem: profundidade diz onde esta, GrabCut acerta a borda
Y, X = np.mgrid[:H, :W]; pz = np.load(A + 'prof.npy'); perto = ((pz > .36) & (X > 985) & (X < 1264) & (Y > 310)).astype(np.uint8)
perto[(Y > 640) & (X < 1035)] = 0; perto[(Y > 575) & (X > 1215)] = 0      # murinho do telhado
n, lab, st, _ = cv2.connectedComponentsWithStats(perto); corpo = (lab == lab[480, 1140]).astype(np.uint8)
m = np.where(cv2.dilate(corpo, np.ones((13, 13))) > 0, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8); m[(cv2.dilate(corpo, np.ones((13, 13))) > 0) & (corpo == 0)] = cv2.GC_PR_BGD
m[cv2.erode(corpo, np.ones((15, 15))) > 0] = cv2.GC_FGD
cv2.grabCut(I, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK); g = ((m == 1) | (m == 3)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(g); g = (lab == lab[480, 1140]).astype(np.uint8)
g = cv2.morphologyEx(cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((3, 3))), cv2.MORPH_CLOSE, np.ones((5, 5)))
# ---------------- aumenta 2x com rede neural (Real-ESRGAN); se nao der, Lanczos
def dobra(b):
    try:
        q = A + 'modelo/real_x4.onnx'
        if not os.path.exists(q): import shutil; shutil.copy(baixa('Xenova/realesr-general-x4v3' if 0 else 'AXERA-TECH/Real-ESRGAN', 'onnx/realesrgan-x4.onnx', local_dir=A + 'modelo'), q)
        s = ort.InferenceSession(q, providers=['CPUExecutionProvider']); i = s.get_inputs()[0]; hh, ww = [d if isinstance(d, int) else 64 for d in i.shape[2:]]; o = np.zeros((H * 4, W * 4, 3), np.float32); w = np.zeros((H * 4, W * 4, 1), np.float32); pas = (hh - 12, ww - 12)
        jan = np.minimum.outer(np.minimum(np.arange(hh * 4) + 1, np.arange(hh * 4)[::-1] + 1), np.minimum(np.arange(ww * 4) + 1, np.arange(ww * 4)[::-1] + 1) if hh == ww else np.arange(ww * 4) + 1).astype(np.float32)[..., None]
        for y in sorted({min(v, H - hh) for v in range(0, H, pas[0])}):
            for x in sorted({min(v, W - ww) for v in range(0, W, pas[1])}): r = s.run(None, {i.name: (b[y:y + hh, x:x + ww, ::-1] / 255.).transpose(2, 0, 1)[None].astype(np.float32)})[0][0].transpose(1, 2, 0); o[y * 4:(y + hh) * 4, x * 4:(x + ww) * 4] += r * jan; w[y * 4:(y + hh) * 4, x * 4:(x + ww) * 4] += jan
        return cv2.resize((o / w).clip(0, 1)[..., ::-1] * 255, (W * 2, H * 2), interpolation=cv2.INTER_AREA).astype(np.uint8)
    except Exception as e: print('sem rede neural:', repr(e)[:160]); return cv2.resize(b, (W * 2, H * 2), interpolation=cv2.INTER_LANCZOS4)
G2 = dobra(I)
# ---------------- fundo: apaga o personagem e o texto do painel
gg = cv2.resize(cv2.dilate(g, np.ones((15, 15))), (W * 2, H * 2), interpolation=cv2.INTER_NEAREST); f = cv2.inpaint(cv2.resize(I, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.dilate(g, np.ones((15, 15)))[::2, ::2], 9, cv2.INPAINT_TELEA)
f = np.where(gg[..., None] > 0, cv2.resize(f, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), G2)
p = I[:, :PX].copy(); t = np.zeros(p.shape[:2], np.uint8); t[236:306, 58:384] = 1; t[326:528, 58:368] = 1; p = cv2.inpaint(p, t, 7, cv2.INPAINT_TELEA); p = cv2.GaussianBlur(p, (0, 0), 7); p = cv2.resize(p, (PX * 2, H * 2)); f[:, :PX * 2] = p; f[:, PX * 2 - 4:PX * 2 + 4] = (f[:, PX * 2 - 4:PX * 2 + 4] * .5).astype(np.uint8)
cv2.imwrite(S + 'T_MenuFundo.png', f)
al = cv2.GaussianBlur(cv2.resize(g * 255, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6); al = np.clip((al.astype(float) - 110) * 2.2, 0, 255).astype(np.uint8)
cor = cv2.inpaint(cv2.resize(G2, (W, H), interpolation=cv2.INTER_AREA), 1 - cv2.erode(g, np.ones((3, 3))), 3, cv2.INPAINT_TELEA) if 0 else G2.copy()
den = cv2.erode(g, np.ones((5, 5))); b0 = cv2.resize(I, (W, H)).astype(np.float32); so = cv2.GaussianBlur(b0 * den[..., None], (0, 0), 4) / (cv2.GaussianBlur(den.astype(np.float32), (0, 0), 4)[..., None] + 1e-3); fora = cv2.resize(1 - den, (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)
cor = np.where(fora[..., None] > 0, cv2.resize(so, (W * 2, H * 2)).clip(0, 255), cor).astype(np.uint8); cv2.imwrite(S + 'T_MenuPessoa.png', np.dstack([cor, al]))
# ---------------- mapas
zf = cv2.inpaint((np.clip(z, 0, 1) * 255).astype(np.uint8), cv2.dilate(g, np.ones((11, 11))), 9, cv2.INPAINT_TELEA); zf[:, :PX + 4] = 0; hsv = cv2.cvtColor(I, cv2.COLOR_BGR2HSV); h, s_, v = [hsv[..., k].astype(int) for k in range(3)]; mac = lambda m, q=3: cv2.GaussianBlur((m.astype(np.float32) * 255), (0, 0), q)
ceu = mac((Y < 208) & (X > PX), 9) * np.clip((214 - Y) / 60, 0, 1)
luz = mac((v > 150) & (h < 28) & (s_ > 70) & (X > PX) & (Y > 215) & (g == 0), 2.2) * 1.5
arv = mac((h > 32) & (h < 62) & (s_ > 60) & (v < 120) & (zf > 6) & (Y > 260) & (X > PX) & (g == 0) & ~((X > 412) & (X < 845) & (Y > 400) & (Y < 650) & (zf < 60) & (v > 62)), 2)
agua = mac((Y > 206) & (Y < 300) & (X > PX) & (h > 95) & (h < 118) & (s_ > 50) & (v > 60), 3); agua = np.maximum(agua, mac(((X - 516) / 74.) ** 2 + ((Y - 463) / 25.) ** 2 < 1, 2))
rua = mac(((h < 28) | (h > 75)) & (s_ < 95) & (v < 95) & (Y > 330) & (X > PX) & (g == 0) & (zf < 130), 4)
w8 = lambda *c: np.dstack([np.clip(q, 0, 255).astype(np.uint8) for q in c][::-1])
cv2.imwrite(S + 'T_MenuMapa.png', w8(cv2.GaussianBlur(zf, (0, 0), 2), ceu, luz)); cv2.imwrite(S + 'T_MenuMapa2.png', w8(arv, agua, rua))
# ---------------- titulo com brilho (fonte Chakra Petch, licenca OFL)
q = A + 'original/ChakraPetch-Bold.ttf'
if not os.path.exists(q): open(q, 'wb').write(urllib.request.urlopen('https://github.com/google/fonts/raw/main/ofl/chakrapetch/ChakraPetch-Bold.ttf', timeout=60).read())
T = Image.new('RGBA', (1024, 192), (0, 0, 0, 0)); fo = ImageFont.truetype(q, 116); k = Image.new('L', T.size, 0); d = ImageDraw.Draw(k); lw = d.textlength('SOMBRA URBANA', font=fo); d.text(((1024 - lw) / 2, 18), 'SOMBRA URBANA', font=fo, fill=255); print('largura do titulo', lw)
b = np.asarray(k).astype(float); gl = np.asarray(k.filter(ImageFilter.GaussianBlur(14))).astype(float) * 1.15 + np.asarray(k.filter(ImageFilter.GaussianBlur(5))).astype(float) * .6; ga = np.clip(gl, 0, 210); a = np.maximum(b, ga); q2 = (b / 255)[..., None]
Image.fromarray(np.dstack([q2 * [255, 226, 170] + (1 - q2) * [255, 128, 20], a]).astype(np.uint8), 'RGBA').save(S + 'T_MenuTitulo.png')
# ---------------- botoes de canto redondo: normal e escolhido (borda dourada com brilho)
for nome, on in (('T_MenuBotao', 0), ('T_MenuBotaoOn', 1)):
    B = Image.new('RGBA', (1000, 148), (0, 0, 0, 0)); d = ImageDraw.Draw(B); cx = (18, 18, 981, 129)
    if on: d.rounded_rectangle(cx, 18, outline=(255, 150, 30, 255), width=9); B = B.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(B); d.rounded_rectangle(cx, 18, fill=(70, 38, 8, 215), outline=(255, 188, 84, 255), width=4)
    else: d.rounded_rectangle(cx, 18, fill=(12, 17, 25, 190), outline=(120, 132, 148, 190), width=3)
    B.save(S + nome + '.png')
fv = cv2.resize(f, (W // 2, H // 2)); pv = cv2.imread(S + 'T_MenuPessoa.png', -1); pv = cv2.resize(pv, (W // 2, H // 2)).astype(float); pv = pv[..., :3] * pv[..., 3:] / 255 + (255, 0, 255) * (1 - pv[..., 3:] / 255); v = np.vstack([np.hstack([fv, pv.astype(np.uint8)]), np.hstack([cv2.resize(cv2.imread(S + 'T_MenuMapa.png'), (W // 2, H // 2)), cv2.resize(cv2.imread(S + 'T_MenuMapa2.png'), (W // 2, H // 2))])]); cv2.imwrite(A + 'previa.png', v); print('camadas ok')