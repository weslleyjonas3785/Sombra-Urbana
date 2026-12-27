# -*- coding: utf-8 -*-
"""MODELOS 8 (Python comum): acha na lataria de cada carro onde ficam os farois e as lanternas. Grava pronto/farois.json (cm, eixo do carro: x frente, y direita, z cima).
AJ = altura e abertura por modelo (fracao da altura e da meia largura). Ver: 8_farois.py saida.png desenha frente e traseira com as marcas."""
import glob, json, os, sys
import numpy as np, trimesh
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/pronto/'; M = json.load(open(A + 'medidas.json', encoding='utf-8'))
AJ = dict(padrao=(.45, .72, .52, .74))      # altura e abertura do farol; altura e abertura da lanterna
AJ.update(json.load(open(A + 'farois_ajuste.json')) if os.path.exists(A + 'farois_ajuste.json') else {})
R = {}; fig = []
for f in sorted(glob.glob(A + '*_roda.glb')):
    n = os.path.basename(f)[:-9]; m = trimesh.load(A + n + '.glb', force='mesh'); mx = M[n]['max']; zf, yf, zt, yt = AJ.get(n, AJ['padrao']); r = {}
    for k, s, z, y in (('F', 1, zf, yf), ('T', -1, zt, yt)):
        q = []
        for lado in (1, -1):
            o = np.array([[s * (mx[0] + 1), z * mx[1], lado * y * mx[2]]]); T = m.triangles; a, b, c = T[:, 0], T[:, 1], T[:, 2]      # raio ao longo de x contra todos os triangulos
            p = o[0, 1:]; v0, v1, v2 = b[:, 1:] - a[:, 1:], c[:, 1:] - a[:, 1:], p - a[:, 1:]; d = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; d = np.where(abs(d) < 1e-12, np.nan, d)
            u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / d; w = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / d; ok = (u >= 0) & (w >= 0) & (u + w <= 1); x = a[ok, 0] + u[ok] * (b[ok, 0] - a[ok, 0]) + w[ok] * (c[ok, 0] - a[ok, 0]); q.append(float((x * s).max()) if len(x) else 0)
        r[k] = [round(100 * s * min(q), 1), round(100 * y * mx[2], 1), round(100 * z * mx[1], 1)]
    R[n] = r; print(n, r, 'frente em', mx[0]); fig.append((n, m, r))
json.dump(R, open(A + 'farois.json', 'w'), indent=1)
if len(sys.argv) > 1:
    from PIL import Image, ImageDraw
    P = 130; im = Image.new('RGB', (4 * 2 * 310, ((len(fig) + 3) // 4) * 330), (20, 20, 26)); dr = ImageDraw.Draw(im)
    for i, (n, m, r) in enumerate(fig):
        for j, s in enumerate((1, -1)):
            ox, oy = (i % 4) * 620 + j * 310 + 155, (i // 4) * 330 + 310; T = m.triangles; N = m.face_normals; o = np.argsort(T[:, :, 0].mean(1) * s)
            try: cor = m.visual.to_color().face_colors[:, :3]
            except Exception: cor = np.full((len(T), 3), 170)
            for t in o:
                if N[t, 0] * s <= .02: continue
                q = [(ox + s * v[2] * P * 1.0, oy - v[1] * P) for v in T[t]]; l = .35 + .65 * abs(N[t, 0]); dr.polygon(q, fill=tuple(int(c * l) for c in cor[t]))
            x, y, z = r['F' if s > 0 else 'T']
            for w in (y, -y): dr.ellipse((ox + w * P / 100 - 6, oy - z * P / 100 - 6, ox + w * P / 100 + 6, oy - z * P / 100 + 6), outline=(255, 255, 0) if s > 0 else (255, 0, 255), width=2)
        dr.text(((i % 4) * 620 + 8, (i // 4) * 330 + 6), n, fill=(255, 255, 255))
    im.save(sys.argv[1])
