# -*- coding: utf-8 -*-
"""PERSONAGENS 15 (rodar.ps1 personagens/ue_15_agachado.py -Editor): agachado sem arma, feito em cima do andar e do parado normais (MoCap Online).
Os pes ficam exatamente onde a captura pisa; o quadril desce e os joelhos dobram para alcancar os pes; o tronco inclina um pouco e a cabeca olha para a frente.
Cria A_j_agacha (parado) e A_j_agacha_anda em Roubo/Anim/Mocap. Para mudar a pose, mexa em POSES."""
import math, os, traceback, unreal
E = unreal.EditorAssetLibrary; AL = unreal.AnimationLibrary; D = '/Game/Roubo/Anim/Mocap'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
# desce: cm que o quadril baixa; atras: cm que ele recua; tronco e cabeca: graus; passo: cm entre um pe e outro (parado); braco e cotovelo: graus
POSES = {'A_j_agacha': dict(base='MOB1_Stand_Relaxed_Idle_v2_RB', desce=28, atras=5, tronco=22, cabeca=16, passo=14, braco=3, cotovelo=16),
         'A_j_agacha_anda': dict(base='MOB1_Walk_F_RB', desce=22, atras=4, tronco=24, cabeca=18, passo=0, braco=2, cotovelo=16)}
mul = lambda a, b: (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])
inv = lambda q: (-q[0], -q[1], -q[2], q[3]); som = lambda a, b: tuple(x + y for x, y in zip(a, b)); men = lambda a, b: tuple(x - y for x, y in zip(a, b)); vez = lambda a, k: tuple(x * k for x in a); pt = lambda a, b: sum(x * y for x, y in zip(a, b)); tam = lambda a: math.sqrt(pt(a, a)); un = lambda a: vez(a, 1 / max(1e-9, tam(a)))
gv = lambda q, v: mul(mul(q, (v[0], v[1], v[2], 0)), inv(q))[:3]; cruz = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
frente = lambda g: (math.sin(math.radians(-g) / 2), 0, 0, math.cos(math.radians(g) / 2))      # inclina para a frente (o corpo olha para +y)


def entre(a, b): a, b = un(a), un(b); return un(cruz(a, b) + (1 + pt(a, b),))


def monta(nome, base, desce, atras, tronco, cabeca, passo, braco, cotovelo):
    p = D + '/' + nome
    if E.does_asset_exist(p): E.delete_asset(p)
    a = E.duplicate_asset(D + '/' + base, p); n = AL.get_num_frames(a); B = lambda k: 'Bip01-' + k; pais = {}
    for folha in [B(l + k) for l in ('L-', 'R-') for k in ('Foot', 'Hand')] + [B('Head')]:
        c = [str(x) for x in AL.find_bone_path_to_root(a, folha)]
        for f, q in zip(c, c[1:] + [None]): pais[f] = q if q in (None,) or q.startswith('Bip01') else None
    ordem = sorted(pais, key=lambda b: (lambda k: len(k))([x for x in iter_pais(pais, b)])); L = {b: [] for b in ordem}; mudou = {}; ver = []
    for f in range(n + 1):
        loc = {}
        for b in ordem: t = AL.get_bone_pose_for_frame(a, b, f, False); r = t.rotation; loc[b] = ((t.translation.x, t.translation.y, t.translation.z), (r.x, r.y, r.z, r.w))
        def cs(b):
            t, q = loc[b]
            if pais[b] is None: return t, q
            tp, qp = cs(pais[b]); return som(tp, gv(qp, t)), mul(qp, q)
        def poe(b, t=None, q=None):      # novo lugar e giro, dados no espaco do corpo
            tp, qp = cs(pais[b]) if pais[b] else ((0, 0, 0), (0, 0, 0, 1)); loc[b] = (loc[b][0] if t is None else gv(inv(qp), men(t, tp)), loc[b][1] if q is None else mul(inv(qp), q)); mudou.setdefault(b, [])
        pes = {l: cs(B(l + '-Foot')) for l in 'LR'}; bracos = {l: cs(B(l + '-UpperArm'))[1] for l in 'LR'}; quad = cs(B('Pelvis'))
        poe(B('Pelvis'), t=som(quad[0], (0, -atras, -desce)))
        poe(B('Spine1'), q=mul(frente(tronco), cs(B('Spine1'))[1])); poe(B('Neck'), q=mul(frente(-cabeca), cs(B('Neck'))[1]))
        for l, lado in (('L', 1), ('R', -1)):
            cx, ca, pe = B(l + '-Thigh'), B(l + '-Calf'), B(l + '-Foot'); alvo = som(pes[l][0], (0, passo * lado, 0)); h, k, t = cs(cx)[0], cs(ca)[0], cs(pe)[0]; A, C = tam(men(k, h)), tam(men(t, k)); d = min(tam(men(alvo, h)), (A + C) * .995); e = un(men(alvo, h))
            x = (A * A - C * C + d * d) / (2 * d); alt = math.sqrt(max(0, A * A - x * x)); polo = (.12 * (1 if h[0] > 0 else -1), 1, .15); polo = un(men(polo, vez(e, pt(polo, e)))); joelho = som(h, som(vez(e, x), vez(polo, alt)))
            poe(cx, q=mul(entre(men(k, h), men(joelho, h)), cs(cx)[1])); k, t = cs(ca)[0], cs(pe)[0]; poe(ca, q=mul(entre(men(t, k), men(alvo, k)), cs(ca)[1])); poe(pe, q=pes[l][1])
            up, fo, ma = B(l + '-UpperArm'), B(l + '-Forearm'), B(l + '-Hand'); poe(up, q=mul(frente(-braco), bracos[l])); poe(fo, q=mul(frente(-cotovelo), cs(fo)[1]))
        for b in mudou: mudou[b].append(loc[b])
        if f % max(1, n // 4) == 0 and len(ver) < 4: ver.append({k: tuple(round(v) for v in cs(B(k))[0]) for k in ('Pelvis', 'Head', 'L-Hand', 'R-Hand', 'L-Calf', 'R-Calf', 'L-Foot', 'R-Foot')})
    c = a.get_editor_property('controller'); c.open_bracket('agachado', False)
    for b, ks in mudou.items():
        qs = [un(q) for _, q in ks]
        for k in range(1, len(qs)):
            if pt(qs[k], qs[k - 1]) < 0: qs[k] = vez(qs[k], -1)
        c.set_bone_track_keys(b, [unreal.Vector(*t) for t, _ in ks], [unreal.Quat(*q) for q in qs], [unreal.Vector(1, 1, 1)] * len(ks), False)
    c.close_bracket(False); E.save_loaded_asset(a, False); log(nome, 'quadros', n, 'ossos', len(mudou)); [log(v) for v in ver]


def iter_pais(pais, b):
    while b: yield b; b = pais.get(b)


try: [monta(k, **v) for k, v in POSES.items()]; log('agachado ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()