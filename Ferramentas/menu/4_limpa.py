# -*- coding: utf-8 -*-
"""MENU 4 (Python do ambiente de sons): limpa a imagem da pagina inicial (original/tela28.webp): apaga carros e helicoptero e mede a profundidade. Sai em original/limpa28.png e prof28.npy. Depois: 5_camadas28.py"""
import os, numpy as np, cv2, onnxruntime as ort
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'
I = cv2.cvtColor(np.asarray(Image.open(A + 'original/tela28.webp').convert('RGB')), cv2.COLOR_RGB2BGR); H, W = I.shape[:2]
# (contorno do que sai, onde procurar um pedaco igual: dx de, ate, dy de, ate)
SAI = [([(1192, 146), (1240, 134), (1300, 134), (1302, 162), (1262, 180), (1196, 182)], (-130, 130, -40, 40)), ([(1156, 604), (1190, 598), (1216, 612), (1218, 642), (1196, 648), (1156, 630)], (-60, 90, 40, 130)), ([(1000, 836), (1030, 816), (1088, 822), (1090, 850), (1062, 880), (1056, 922), (1006, 922), (1000, 874)], (50, 150, -140, -45))]
tudo = np.zeros((H, W), np.uint8); [cv2.fillPoly(tudo, [np.array(p)], 255) for p, r in SAI]; tudo = cv2.dilate(tudo, np.ones((9, 9)))
F = I.copy()
for p, r in SAI:      # o pedaco vizinho cuja borda mais combina com a borda do buraco, costurado sem emenda
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(p)], 255); m = cv2.dilate(m, np.ones((7, 7))); an = cv2.dilate(m, np.ones((21, 21))) & ~cv2.dilate(m, np.ones((3, 3))); ys, xs = np.where(an); my, mx = np.where(m); b = cv2.GaussianBlur(I, (0, 0), 1.2).astype(np.float32); best = None
    for dy in range(r[2], r[3], 3):
        for dx in range(r[0], r[1], 3):
            if my.min() + dy < 4 or my.max() + dy > H - 5 or mx.max() + dx > W - 5 or tudo[my[::7] + dy, mx[::7] + dx].any(): continue
            yy, xx = np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, W - 1); e = np.abs(b[ys, xs] - b[yy, xx]).mean() + .012 * np.hypot(dx, dy)
            if best is None or e < best[0]: best = (e, dx, dy)
    e, dx, dy = best; fonte = np.roll(F, (-dy, -dx), (0, 1)); x, y, w, h = cv2.boundingRect(m); F = cv2.seamlessClone(fonte, F, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE); print('apagou em', x, y, 'usando', dx, dy, 'diferenca %.1f' % e)
cv2.imwrite(A + 'original/limpa28.png', F)
s = ort.InferenceSession(A + 'modelo/onnx/model.onnx', providers=['CPUExecutionProvider']); a = cv2.resize(F[:, :, ::-1], (1064, 602), interpolation=cv2.INTER_CUBIC) / 255.; a = ((a - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
z = np.squeeze(s.run(None, {s.get_inputs()[0].name: a})[0]); z = cv2.resize((z - z.min()) / (z.max() - z.min()), (W, H), interpolation=cv2.INTER_CUBIC); np.save(A + 'prof28.npy', z); print('profundidade ok')