# -*- coding: utf-8 -*-
"""MAPA troca48 (python comum; layout.py chama no fim, pode repetir): a LOJA DE ROUPAS da Praia do Sul (locais[48]) ficava a 24 m do receptador. Ela troca de lugar com uma casa do mesmo bairro,
onde o chao ja e plano. So muda layout.json: terreno, ruas, os outros locais, casas e receptadores ficam iguais."""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'cidade')); os.environ.setdefault('MAPA_DADOS', AQUI)
NOVO = (762.26, 751.62, 1.6711973636128477); ARQ = os.path.join(AQUI, 'layout.json'); L = json.load(open(ARQ, encoding='utf-8')); l = L['locais'][48]
assert l['tema'] == 'roupa' and l['bairro'] == 'Praia do Sul'
if math.dist((l['x'], l['y']), NOVO[:2]) > 1:
    import relevo, escala
    p = min((p for p in L['predios'] if p['tipo'] == 'casa_3'), key=lambda p: math.dist((p['x'], p['y']), NOVO[:2])); assert math.dist((p['x'], p['y']), NOVO[:2]) < 25
    velho = l['x'], l['y'], l['ang'], l['z']; k = L['tam_predios'][p['tipo']][1] * p.get('f', 1.0) / 2 - 5.5      # a frente da casa fica onde era a frente da loja
    p.update(x=velho[0] - k * math.sin(velho[2]), y=velho[1] + k * math.cos(velho[2]), ang=velho[2], z=velho[3])
    l.update(x=NOVO[0], y=NOVO[1], ang=NOVO[2], erro=0.0); l['z'] = relevo.altura(l['x'] + 7 * math.sin(l['ang']), l['y'] - 7 * math.cos(l['ang']), relevo.alt)
    json.dump(L, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False); print('loja 48 em', NOVO[:2], 'z', round(l['z'], 2), '; casa', L['predios'].index(p), 'em', round(p['x'], 1), round(p['y'], 1))
else: print('loja 48 ja trocada')
