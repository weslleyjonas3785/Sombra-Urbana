# -*- coding: utf-8 -*-
"""MOCHILA, medida do corpo (fora da Unreal, sons/ambiente/Scripts/python.exe): le os vertices do tronco do personagem do jogador e grava torso.json
(altura do ombro, frente e costas do peito), usado por ue_11_mochilas.py para as alcas encostarem na roupa."""
import json, os, struct, sys, zlib, numpy as np
A = os.path.dirname(os.path.abspath(__file__)); f = sys.argv[1]; b = open(f, 'rb').read(); v64 = struct.unpack('<I', b[23:27])[0] >= 7500; achou = []


def no(p):
    if v64: fim, n, tam, l = struct.unpack('<QQQB', b[p:p + 25]); p += 25
    else: fim, n, tam, l = struct.unpack('<IIIB', b[p:p + 13]); p += 13
    if fim == 0: return 0
    nome = b[p:p + l]; p += l; q = p
    if nome == b'Vertices' and n:
        t = chr(b[q]); c, enc, z = struct.unpack('<III', b[q + 1:q + 13]); d = b[q + 13:q + 13 + z]; d = zlib.decompress(d) if enc else d; achou.append(np.frombuffer(d, '<f8' if t == 'd' else '<f4').reshape(-1, 3))
    p += tam
    while p < fim:
        r = no(p)
        if not r: break
        p = r
    return fim


p = 27
while p < len(b) - 200:
    p = no(p)
    if not p: break
P = np.concatenate(achou); print('malhas', [len(x) for x in achou], 'min', P.min(0).round(1), 'max', P.max(0).round(1))
np.save(os.path.join(A, 'torso.npy'), P.astype('f4'))