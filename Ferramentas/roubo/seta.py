# -*- coding: utf-8 -*-
"""desenha seta.png (fora da Unreal, sons/ambiente/Scripts/python.exe): a seta de GPS do jogador no mapa, apontando para a direita (norte do jogo = direcao X)."""
import os
from PIL import Image, ImageDraw, ImageFilter
S = 1024; P = [(.90, .5), (.17, .83), (.33, .5), (.17, .17)]; pts = [(x * S, y * S) for x, y in P]
def forma(gordo):
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m); d.polygon(pts, fill=255)
    if gordo: d.line(pts + pts[:2], fill=255, width=gordo, joint='curve'); [d.ellipse((x - gordo / 2, y - gordo / 2, x + gordo / 2, y + gordo / 2), fill=255) for x, y in pts]
    return m
im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); s = forma(120).filter(ImageFilter.GaussianBlur(22)); im.paste((0, 0, 0, 190), (0, 0), s.point(lambda v: v * 3 // 4))
for g, c in ((92, (255, 255, 255, 255)), (22, (20, 120, 255, 255))): im.paste(c, (0, 0), forma(g))
claro = Image.new('L', (S, S), 0); ImageDraw.Draw(claro).polygon([pts[0], pts[3], pts[2]], fill=255); im.paste((90, 175, 255, 255), (0, 0), claro)
im.resize((128, 128), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seta.png'))