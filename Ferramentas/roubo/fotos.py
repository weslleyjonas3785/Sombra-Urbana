# -*- coding: utf-8 -*-
"""Junta as fotos de 3j_fotos.py em roubo/fotos.png (8 x 8 quadros de 256, na ordem de FoNome em hud.bp). Uso: python fotos.py <pasta Saved/fotos_itens>
Cada item ocupa a forma dele: 2x2 e 1x1 usam o quadro todo; 2x1, a metade de cima; 3x1, o terco de cima. Sem modelo: desenho (DES) ou o icone antigo."""
import os, re, sys
import numpy as np, OpenEXR
from PIL import Image, ImageDraw
from scipy.ndimage import label
A = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1]; C = 256; le = lambda f: open(os.path.join(A, f), encoding='utf-8').read()
NOMES = re.search(r'^var FoNome string\[\] = (.+)$', le('hud.bp'), re.M)[1].split('|'); J = le('jogador.bp')
TAM = dict(zip(re.search(r'^var EspNome string\[\] = (.+)$', J, re.M)[1].split('|'), map(int, re.search(r'^var EspTam int\[\] = (.+)$', J, re.M)[1].split('|')))); TAM.update({'Pistola': 2, 'Pistola da vitrine': 2, 'Escopeta': 3, 'Fuzil de assalto': 3})
# mesmo modelo com outra cor: nome -> (foto, cor que multiplica)
OUTRO = {'Notebook da oficina': ('Notebook', (.75, .8, 1)), 'Furadeira da vitrine': ('Furadeira', (1, 1, 1)), 'Pistola da vitrine': ('Pistola', (1, 1, 1)), 'Escopeta da vitrine': ('Escopeta', (1, 1, 1)), 'Colar de brilhantes': ('Colar de perolas', (.75, .95, 1.25)), 'Colar historico': ('Colar de perolas', (1.1, .8, .45)),
         'Colar de ouro': ('Colar de perolas', (1.3, 1, .35)), 'Joias de família': ('Colar de perolas', (1.25, .5, .6)), 'Pulseira de prata': ('Pulseira de ouro', None), 'Pulseira antiga': ('Pulseira de ouro', (.8, .7, .6))}
ICONE = {'Peças de metal': 4, 'Energético': 14, 'Kit médico': 16, 'Chave de cofre': 20, 'Suco': 26, 'Café': 27, 'Algemas': 21, 'Batata frita': 24, 'Gazua': 0}      # numero em icone_itens.png


def normais(arq): c = OpenEXR.File(arq).channels(); k = next(iter(c.values())).pixels; return (k[..., :3] if k.ndim == 3 else np.dstack([c[q].pixels for q in 'RGB'])).astype(float)


def foto(n):
    b = np.array(Image.open('%s/b_%s.png' % (F, n)).convert('RGB')).astype(float) / 255; v = normais('%s/n_%s.exr' % (F, n)); m = np.linalg.norm(v, axis=2)
    q, _ = label((np.abs(v - v[0, 0]).max(2) < .004) & (b.max(2) < .004)); a = (q != q[0, 0]).astype(float); v = v / np.maximum(m, 1e-3)[..., None]
    luz = .55 + .35 * np.abs(v[..., 2]) + .55 * np.clip(v @ np.array([-.55, -.45, .70]), 0, 1); cor = np.clip(b * luz[..., None] * 1.25 + .03, 0, 1) ** (1 / 2.2)
    im = Image.fromarray((np.dstack([cor, a]) * 255).round().astype('uint8'), 'RGBA'); c = im.getchannel('A').getbbox(); assert c, n; return im.crop(c)


def des(n):
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); O, P_, W, K = (240, 200, 70, 255), (150, 215, 255, 255), (236, 238, 242, 255), (34, 36, 42, 255)
    if n == 'Anel': d.ellipse((120, 200, 392, 472), outline=O, width=44); d.polygon([(186, 110), (326, 110), (376, 164), (256, 262), (136, 164)], fill=P_); d.polygon([(186, 110), (326, 110), (300, 164), (212, 164)], fill=W)
    elif n.startswith('Relógio'): f = K if n == 'Relógio' else O; d.rounded_rectangle((196, 20, 316, 492), 26, fill=(92, 58, 34, 255) if n == 'Relógio' else (214, 172, 50, 255)); d.ellipse((116, 116, 396, 396), fill=f); d.ellipse((144, 144, 368, 368), fill=W if n == 'Relógio' else (20, 40, 80, 255)); q = K if n == 'Relógio' else W; d.line([(256, 256), (256, 178)], fill=q, width=14); d.line([(256, 256), (312, 286)], fill=q, width=14)
    elif n == 'Fone de ouvido': d.arc((90, 70, 422, 402), 180, 360, fill=K, width=40); d.rounded_rectangle((66, 230, 152, 400), 34, fill=K); d.rounded_rectangle((360, 230, 446, 400), 34, fill=K); d.rounded_rectangle((132, 246, 164, 384), 14, fill=(210, 50, 45, 255)); d.rounded_rectangle((348, 246, 380, 384), 14, fill=(210, 50, 45, 255))
    elif n == 'Documentos valiosos': d.rounded_rectangle((70, 90, 442, 450), 20, fill=(196, 150, 80, 255)); d.polygon([(120, 50), (392, 50), (392, 400), (120, 400)], fill=W); [d.rectangle((156, 96 + k * 44, 356 - (k % 3) * 40, 110 + k * 44), fill=(130, 136, 146, 255)) for k in range(6)]; d.ellipse((286, 306, 372, 392), fill=(200, 40, 40, 255))
    elif n == 'Câmera fotográfica': d.rounded_rectangle((40, 140, 472, 420), 34, fill=K); d.rounded_rectangle((180, 90, 332, 170), 18, fill=K); d.rectangle((40, 196, 472, 226), fill=(150, 154, 162, 255)); d.ellipse((156, 176, 356, 376), fill=(80, 84, 94, 255)); d.ellipse((186, 206, 326, 346), fill=(20, 40, 70, 255)); d.ellipse((212, 226, 262, 276), fill=(170, 210, 250, 255)); d.rounded_rectangle((380, 150, 440, 186), 8, fill=W)
    elif n == 'Roupas': [d.rounded_rectangle((60 + k * 8, 330 - k * 92, 452 - k * 8, 430 - k * 92), 34, fill=c) for k, c in enumerate(((44, 70, 120, 255), (190, 60, 56, 255), (232, 226, 210, 255)))]
    elif n == 'Perfume': d.rounded_rectangle((130, 190, 382, 470), 40, fill=(236, 170, 200, 255)); d.rounded_rectangle((160, 280, 352, 440), 20, fill=(250, 214, 230, 255)); d.rectangle((216, 130, 296, 192), fill=O); d.rounded_rectangle((196, 50, 316, 136), 16, fill=K)
    elif n == 'Moedas': [(d.ellipse((x - 92, y - 40, x + 92, y + 52), fill=(180, 138, 40, 255)), d.ellipse((x - 92, y - 54, x + 92, y + 38), fill=O), d.ellipse((x - 60, y - 36, x + 60, y + 20), outline=(200, 156, 50, 255), width=9)) for x, y in ((170, 400), (340, 410), (250, 330), (180, 330 - 60), (330, 300), (260, 200))]
    elif n.startswith('Tablet'): d.rounded_rectangle((90, 30, 422, 482), 34, fill=K); d.rounded_rectangle((116, 66, 396, 446), 12, fill=(40, 96, 190, 255) if n == 'Tablet' else (30, 150, 130, 255)); [d.rounded_rectangle((140 + a * 82, 96 + b * 86, 200 + a * 82, 156 + b * 86), 14, fill=W if (a + b) % 2 else O) for a in range(3) for b in range(4)]
    elif n == 'Celular': d.rounded_rectangle((136, 20, 376, 492), 38, fill=K); d.rounded_rectangle((152, 38, 360, 474), 26, fill=(58, 92, 210, 255)); d.rounded_rectangle((216, 50, 296, 66), 8, fill=K); [d.rounded_rectangle((172 + a * 60, 250 + b * 70, 220 + a * 60, 298 + b * 70), 12, fill=[(70, 200, 110, 255), W, O, (230, 90, 80, 255)][(a + b) % 4]) for a in range(3) for b in range(3)]; d.rectangle((182, 120, 330, 142), fill=W); d.rectangle((212, 160, 300, 172), fill=P_)
    elif n == 'Caixa de som': d.rounded_rectangle((130, 30, 382, 482), 26, fill=K); d.ellipse((190, 66, 322, 198), fill=(96, 100, 110, 255)); d.ellipse((160, 230, 352, 422), fill=(96, 100, 110, 255)); d.ellipse((216, 286, 296, 366), fill=K)
    elif n == 'TV':
        d.rounded_rectangle((8, 100, 504, 382), 8, fill=(22, 23, 27, 255)); [d.line([(16, y), (496, y)], fill=(24 + (y - 108) // 5, 74 + (y - 108) // 4, 150 + (y - 108) // 4, 255)) for y in range(108, 370)]; d.polygon([(16, 108), (200, 108), (90, 370), (16, 370)], fill=(96, 156, 226, 255)); d.rectangle((236, 373, 276, 377), fill=(210, 60, 50, 255))
        for x in (110, 402): d.polygon([(x - 7, 382), (x + 7, 382), (x + 34, 412), (x - 34, 412)], fill=(60, 62, 70, 255))
    elif n == 'Livro': d.polygon([(110, 90), (150, 50), (420, 50), (420, 420), (380, 460), (110, 460)], fill=W); d.rounded_rectangle((96, 84, 372, 464), 16, fill=(36, 84, 160, 255)); d.rectangle((96, 84, 134, 464), fill=(24, 56, 112, 255)); d.rounded_rectangle((166, 136, 340, 226), 10, fill=O); [d.line([(384 + k * 11, 80 - k * 9 + 8), (384 + k * 11, 446 - k * 9)], fill=(170, 174, 182, 255), width=4) for k in range(3)]
    elif n == 'Munição': [(d.pieslice((x, 60, x + 84, 260), 180, 360, fill=(196, 110, 60, 255)), d.rectangle((x, 160, x + 84, 400), fill=O), d.rectangle((x + 12, 160, x + 26, 400), fill=(250, 226, 140, 255)), d.rounded_rectangle((x - 6, 410, x + 90, 446), 8, fill=(200, 156, 50, 255))) for x in (90, 214, 338)]
    else: return None
    return im.crop(im.getchannel('A').getbbox())


T = Image.new('RGBA', (8 * C, 8 * C), (0, 0, 0, 0)); ic = Image.open(os.path.join(A, 'icone_itens.png')).convert('RGBA'); falta = []
for k, n in enumerate(NOMES):
    t = TAM.get(n, 1); w, h = C, {3: C // 3, 2: C // 2, 6: C * 2 // 3}.get(t, C); im = des(n)
    if im is None and n in ICONE: q = ICONE[n]; e = ic.width // 6; im = ic.crop((q % 6 * e, q // 6 * e, q % 6 * e + e, q // 6 * e + e)); im = im.crop(im.getchannel('A').getbbox())
    if im is None:
        de, cor = OUTRO.get(n, (n, (1, 1, 1)))
        if not os.path.exists('%s/b_%s.png' % (F, de)): falta.append(n); q = 9; e = ic.width // 6; im = ic.crop((q % 6 * e, q // 6 * e, q % 6 * e + e, q // 6 * e + e))
        else:
            im = foto(de)
            if cor != (1, 1, 1): x = np.array(im).astype(float); x[..., :3] = x[..., :3].mean(2, keepdims=True) * 1.25 if cor is None else x[..., :3] * np.array(cor); im = Image.fromarray(np.clip(x, 0, 255).astype('uint8'), 'RGBA')
    f = .9 * min(w / im.width, h / im.height); im = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS); T.alpha_composite(im, (k % 8 * C + (w - im.width) // 2, k // 8 * C + (h - im.height) // 2))
T.save(os.path.join(A, 'fotos.png')); f = Image.new('RGBA', T.size, (44, 40, 34, 255)); f.alpha_composite(T); f.convert('RGB').resize((1280, 1280)).save(F + '/previa.png'); print(len(NOMES), 'itens; sem foto:', falta)