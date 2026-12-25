# -*- coding: utf-8 -*-
"""Le pega.json (como cada item fica na mao) e reescreve a funcao NaPalma do jogador.bp. Depois rode 2_blueprints.py."""
import io, json, math, os
A = os.path.dirname(os.path.abspath(__file__)); f = A + '/jogador.bp'
t = io.open(f, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
I, F = ';; <pega> gerado por pega.py a partir de pega.json: nao edite aqui\n', ';; </pega>\n'
cruz = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
dot = lambda a, b: sum(p * q for p, q in zip(a, b))
def un(a): m = math.sqrt(dot(a, a)); return [p / m for p in a]


L = ['(fn NaPalma (nome)']
for n, q in json.load(io.open(A + '/pega.json', encoding='utf-8')).items():
    if n == '_': continue
    X = un(q['x']); Y = un(cruz(q['z'], X)); Z = cruz(X, Y); g = [v * q['s'] for v in q['g']]
    p = [c - (g[0] * X[i] + g[1] * Y[i] + g[2] * Z[i]) for i, c in enumerate((8.5, .5, 1.5 + q['r']))]
    yaw = math.atan2(X[1], X[0]); SY = [-math.sin(yaw), math.cos(yaw), 0]; r = [math.atan2(dot(Z, SY), dot(Y, SY)), math.atan2(X[2], math.hypot(X[0], X[1])), yaw]
    L += ['  (if ($eq nome "%s")' % n, '    (Components|StaticMesh|SetStaticMesh G.NaMao {obj:%s})' % q['m'],
          '    (Transformation|SetRelativeLocationAndRotation G.NaMao ($vec %s) ($rot %s))' % (' '.join('%.2f' % v for v in p), ' '.join('%.1f' % math.degrees(v) for v in r)),
          '    (Transformation|SetRelativeScale3D G.NaMao ($vec %s))' % ' '.join(['%.2f' % q['s']] * 3),
          '    ($play G.Mesh {obj:/Game/Pessoas/Animacoes/A_m_%s} true))' % q['a']]
bloco = I + '\n'.join(L) + '\n  ($vis G.NaMao true))\n' + F


def troca(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)


if I in t: i = t.index(I); t = t[:i] + bloco + t[t.index(F) + len(F):]
else:
    i = t.index(';; ferramenta na mao direita: 0 gazua'); j = t.index(';; aberto: recolhe as notas')
    t = t[:i] + bloco + '\n;; ferramenta na mao direita: 0 gazua  1 furadeira  2 alicate  24 macarico\n(fn MostraFerr (id)\n  (if (== id 0) (!NaPalma "gazua"))\n  (if (== id 1) (!NaPalma "furadeira"))\n  (if (== id 2) (!NaPalma "alicate"))\n  (if (== id 24) (!NaPalma "macarico")))\n\n' + t[j:]
    troca('fn MostraFerr (id:int)\n', 'fn MostraFerr (id:int)\nfn NaPalma (nome:string)\n')
    P = '(Transformation|SetRelativeLocationAndRotation G.NaMao ($vec 9.0 3.0 0.0) ($rot 0.0 0.0 90.0))\n'
    troca('($play G.Mesh {obj:/Game/Pessoas/Animacoes/A_m_coletar} true)\n      (Components|StaticMesh|SetStaticMesh G.NaMao {obj:/Game/Modelos/grana/SM_grana})\n      ' + P + '      ($vis G.NaMao true))))', '(!NaPalma "grana"))))')
    troca('  (Components|StaticMesh|SetStaticMesh G.NaMao m)\n  ' + P + '  ($vis G.NaMao true)\n  ($play G.Mesh an true)\n', '  (if (== n 11) (!NaPalma "sanduiche"))\n  (if (== n 12) (!NaPalma "agua"))\n  (if (or (== n 10) (== n 14)) (!NaPalma "bandagem"))\n')
    for m in ('/Game/Roubo/Modelos/SM_touca', '/Game/Modelos/caixa/SM_caixa'):
        x = '(Components|StaticMesh|SetStaticMesh G.NaMao {obj:%s})' % m; troca(x, x + ' (Transformation|SetRelativeScale3D G.NaMao ($vec 1.0 1.0 1.0))')
io.open(f, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl)); print('NaPalma ok')
