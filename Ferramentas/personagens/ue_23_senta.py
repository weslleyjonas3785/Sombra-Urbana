# -*- coding: utf-8 -*-
"""PERSONAGENS 23 (rodar.ps1 personagens/ue_23_senta.py -Editor): pessoa em pe senta no banco de praca. Faz /Game/Roubo/Anim/V6/A6_senta (homem) e A6_senta_F (mulher), 1,2 s; ao contrario, levanta.
O corpo fica no lugar do assento desde o comeco: no primeiro quadro ele esta em pe, D cm a frente (os pes nao saem do lugar). Mostra D e a altura do quadril: D vai em pessoa.bp (QuerSentar) e o quadril em roubo/3w_bancos.py."""
import os
_b = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); _s = open(_b + '/ue_17_monta6.py', encoding='utf-8').read(); exec(_s[:_s.index("\ntry:", _s.index('def mede_nova'))])
AN = '/Game/Pessoas/Animacoes/A_'; DUR = 1.2; meio = lambda c, k: tuple(sum(c['Bip01-%s-%s' % (l, k)][0][i] for l in 'LR') / 2 for i in range(3))
for g, sai in (('m', 'A6_senta'), ('f', 'A6_senta_F')):
    pe, se = Fonte(AN + g + '_idle_neutral_01').quadro(0), Fonte(AN + g + '_sit_chair_idle_relaxed_01').quadro(0); cp, cs = corpo_de(pe), corpo_de(se); a, b = meio(cp, 'Foot'), meio(cs, 'Foot'); d = (b[0] - a[0], b[1] - a[1], 0)
    t, q = pe['Bip01-Pelvis']; pe = dict(pe); pe['Bip01-Pelvis'] = (som(t, gv(inv(pe['Bip01'][1]), d)), q); fr = []; n = round(DUR * 30)
    for i in range(n + 1):
        u = i / n; p = mistura(pe, se, suav(u)) if u < 1 else se; g_ = math.radians(26 * math.sin(math.pi * u) ** 2) / 2
        # o tronco vai para a frente no meio do caminho, em volta do eixo dos ombros
        c = corpo_de(p); o = men(c['Bip01-R-Thigh'][0], c['Bip01-L-Thigh'][0]); o = vez(o, 1 / tam(o)); s_ = 1 if o[1] * d[0] - o[0] * d[1] > 0 else -1; giro = (o[0] * math.sin(g_) * s_, o[1] * math.sin(g_) * s_, o[2] * math.sin(g_) * s_, math.cos(g_))
        p = dict(p); k = 'Bip01-Spine1'; p[k] = (p[k][0], un(mul(inv(c[PAI[k]][1]), mul(giro, c[k][1])))); fr.append(p)
    grava(sai, fr, molde=AN + g + '_sit_chair_idle_relaxed_01'); M = [corpo_de(x) for x in (fr[0], fr[n // 2], fr[-1])]
    log(sai, 'D', round(math.hypot(*d[:2]), 1), 'rumo', [round(x) for x in d], 'quadril', [[round(v) for v in m['Bip01-Pelvis'][0]] for m in M], 'cabeca', [[round(v) for v in m['Bip01-Head'][0]] for m in M], 'pes', [[round(v) for v in meio(m, 'Foot')] for m in M])
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()