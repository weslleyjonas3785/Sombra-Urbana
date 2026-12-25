# -*- coding: utf-8 -*-
"""Onde o celular fica na mao direita de quem liga para a policia -> fone.json. Rode com python comum e depois 2_blueprints.py (SO=pessoa).
Mao (Bip01-R-Hand): X = dedos, -Y = palma, Z = polegar. Celular: 15 cm em Z, tela para -Y. Ordem: homem digita, homem fala, mulher digita, mulher fala.
c = centro do aparelho na mao (cm); alto = para onde aponta o topo do aparelho."""
import json, math, os
P = [dict(c=(8.5, -4.0, 2.0), alto=(.25, 0, 1)), dict(c=(9.0, -4.0, 1.0), alto=(1, 0, .55)), dict(c=(9.5, -3.6, 1.5), alto=(.25, 0, 1)), dict(c=(10.0, -3.6, .8), alto=(1, 0, .55))]
cruz = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; dot = lambda a, b: sum(p * q for p, q in zip(a, b)); S = []
for q in P:
    m = math.sqrt(dot(q['alto'], q['alto'])); Z = [v / m for v in q['alto']]; Y = [0, 1, 0]; X = cruz(Y, Z); p = [c - 7.5 * z for c, z in zip(q['c'], Z)]
    yaw = math.atan2(X[1], X[0]); SY = [-math.sin(yaw), math.cos(yaw), 0]; r = [math.atan2(dot(Z, SY), dot(Y, SY)), math.atan2(X[2], math.hypot(X[0], X[1])), yaw]
    S.append(dict(pos=[round(v, 2) for v in p], giro=[round(math.degrees(v), 2) for v in r]))
json.dump(S, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fone.json'), 'w'), indent=1); print(S)