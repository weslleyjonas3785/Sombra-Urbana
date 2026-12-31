# -*- coding: utf-8 -*-
"""CIDADE 14 (rodar.ps1 cidade/14_assenta_carros.py -Editor; pode repetir; depois de 3_povoar.py, 9_luxo.py ou de mudar rua e calcada):
assenta cada carro estacionado do cenario no chao que se ve embaixo dos quatro pneus (altura e inclinacao), e leva as rodas junto."""
import json, math, os, time, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); MED = json.load(open(os.path.join(os.path.dirname(A), 'modelos', 'pronto', 'medidas.json'), encoding='utf-8')); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
V = unreal.Vector; H = unreal.HierarchicalInstancedStaticMeshComponent; SL = unreal.SystemLibrary; CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; ND = unreal.DrawDebugTrace.NONE; ML = unreal.MathLibrary
rodas = lambda c: [(100 * MED[c]['rodas'][k][0], 100 * MED[c]['rodas'][k][2], 100 * MED[c]['rodas'][k][1], 0 if k[1] == 'D' else 180) for k in ('TD', 'FD', 'TE', 'FE')]


def insts(h):
    r = []
    for i in range(h.get_instance_count()): t = h.get_instance_transform(i, True); r.append(t[-1] if isinstance(t, tuple) else t)
    return r


def faz():
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); al = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a]
    par = [a for a in al if 'Parado' in [str(x) for x in a.tags]]; fora = par + [a for a in al if a.get_class().get_name() in ('BP_Pedestre_C', 'BP_Carro_C', 'BP_Coisa_C')]; mud, torto, corpo = [], 0, {}
    for a in par:
        c = next(str(x) for x in a.tags if str(x) in MED); h = a.get_component_by_class(H); rs = rodas(c); a.modify()
        for i, t in enumerate(insts(h)):
            p = t.translation; yaw = t.rotation.rotator().yaw; ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); z = []
            for x, y, _, _ in rs:
                q = V(p.x + x * ca - y * sa, p.y + x * sa + y * ca, p.z); k = SL.line_trace_single(W, q + V(0, 0, 70), q - V(0, 0, 150), CH, True, fora, ND, True); z.append(k.to_tuple()[4].z if k else None)
            if None in z or max(z) - min(z) > 70: torto += 1; corpo.setdefault(c, []).append(t); continue
            td, fd, te, fe = z; dx, dy = rs[1][0] - rs[0][0], rs[0][1] - rs[2][1]; m = sum(z) / 4; sx, sy = (fd + fe - td - te) / 2 / dx, (td + fd - te - fe) / 2 / dy; xm = (rs[0][0] + rs[1][0]) / 2; ym = (rs[0][1] + rs[2][1]) / 2
            r = ML.make_rot_from_xy(V(ca, sa, sx), V(-sa, ca, sy)); up = r.quaternion() if hasattr(r, 'quaternion') else None
            novo = unreal.Transform(V(p.x, p.y, m - sx * xm - sy * ym + .6), r, V(1, 1, 1)); mud.append(abs(novo.translation.z - p.z)); h.update_instance_transform(i, novo, True, i % 50 == 0, True); corpo.setdefault(c, []).append(novo)
    pior = 0
    for c, ts in corpo.items():
        livres = [unreal.Transform(V(x, y, z), unreal.Rotator(0, 0, g), V(1, 1, 1)).multiply(t) for t in ts for x, y, z, g in rodas(c)]
        for a in al:
            if c + '_rodas' not in [str(x) for x in a.tags]: continue
            a.modify(); h = a.get_component_by_class(H)
            for i, t in enumerate(insts(h)): k = min(range(len(livres)), key=lambda j: (livres[j].translation - t.translation).length()); pior = max(pior, (livres[k].translation - t.translation).length()); h.update_instance_transform(i, livres.pop(k), True, i % 50 == 0, True)
        if livres: log('SOBROU RODA', c, len(livres))
    log('carros assentados', len(mud), 'sem mexer', torto, 'maior acerto %.0f cm' % max(mud), 'maior passo de roda %.0f cm' % pior); unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); t0 = time.time()


def tick(dt):
    if time.time() - t0 < 5: return          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.unregister_slate_post_tick_callback(h_)
    try: faz()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': SL.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)