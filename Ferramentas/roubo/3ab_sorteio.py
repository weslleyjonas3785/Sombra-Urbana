# -*- coding: utf-8 -*-
"""ROUBO 3ab (rodar.ps1 roubo/3ab_sorteio.py -Editor -Video): V39. 1) marca a mercadoria das lojinhas que e sorteada a cada dia (Sorte, Fator; quem sorteia e Sorteia em coisa.bp);
2) lixeiras azuis com o lado do desenho para a parede; 3) um container verde em cada beco (Supermarket, Fab), que tambem serve para vasculhar e se esconder. Pode rodar de novo."""
import json, math, os, sys, time, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..', 'mapa')); import escala
E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = json.load(open(os.path.join(A, '..', 'mapa', 'layout.json'), encoding='utf-8')); R = lambda y: unreal.Rotator(0, 0, y); V = unreal.Vector
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); SMC = unreal.StaticMeshComponent
GRANDE = ('TV', 'Micro-ondas'); PEQ = ('Dinheiro', 'Celular', 'Notebook', 'Tablet', 'Relógio de luxo', 'Mala', 'Caixa de mercadoria', 'Fone de ouvido', 'Pulseira de prata', 'Pulseira de ouro', 'Furadeira')


def faz():
    W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); al = AS.get_all_level_actors(); co = [a for a in al if a.get_class().get_name() == 'BP_Coisa_C']; malha = lambda a: next(q for q in a.get_components_by_class(SMC) if q.get_name() == 'Malha'); conta = {}
    for a in co:
        i = a.get_editor_property('Local'); n = str(a.get_editor_property('Nome')); s = 0
        if a.get_editor_property('Tipo') == 0 and 0 <= i < len(L['locais']) and L['locais'][i]['tipo'] == 'loja':
            l = L['locais'][i]
            if n.startswith('Colar'): s = 2
            elif l['tema'] == 'joia' and n.startswith('Pulseira'): s = 4
            elif n in GRANDE: s = 3
            elif n in PEQ and not (n == 'Dinheiro' and abs(a.get_actor_scale3d().x - 1.6) < .01): s = 1      # o dinheiro do caixa fica
            if s: a.set_editor_property('Fator', escala.valor(l.get('bairro')))
        if a.get_editor_property('Sorte') != s: a.set_editor_property('Sorte', s)
        conta[s] = conta.get(s, 0) + 1
    log('sorteio', conta)
    vd = [a for a in co if str(a.get_actor_label()).startswith('Container verde')]; co = [a for a in co if a not in vd]; [AS.destroy_actor(a) for a in vd]
    li = [a for a in co if a and a.get_editor_property('Tipo') == 4 and 'lixeira' in malha(a).static_mesh.get_name().lower()]
    yw = lambda: sorted({round(malha(a).get_editor_property('relative_rotation').yaw) for a in li}); log('giro das lixeiras antes', yw(), 'caixa', li[0].get_actor_rotation().yaw)
    for a in li: a.set_editor_property('LixVira', True)      # quem vira e BeginPlay de coisa.bp
    # um verde por beco: 7,8 m ao lado da azul de fora, no mesmo alinhamento; anda ate achar lugar livre
    par = {}
    for a in li: par.setdefault(str(a.get_folder_path()), []).append(a)
    G = E.load_asset('/Game/Lojas/mercado/Supermarket_All/StaticMeshes/SM_Supermarket_Dumpster_A'); T_ = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]; CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); ok = 0; sem = []
    for pa, ls in par.items():
        if len(ls) != 2: sem.append((pa, 'lixeiras %d' % len(ls))); continue
        p, q = [x.get_actor_location() for x in ls]; fr = ls[0].get_actor_forward_vector(); ld = ls[0].get_actor_right_vector()
        if (q - p).dot(ld) < 0: p, q = q, p      # q fica mais para +ld
        d = (q - p).normal(); base, sentido = (p, d * -1) if unreal.SystemLibrary.line_trace_single(W, p + V(0, 0, 100), p + V(0, 0, 100) - d * 600, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ls, unreal.DrawDebugTrace.NONE, True) is None else (q, d); achou = None
        for base, sentido in ((base, sentido), ((q, d) if base == p else (p, d * -1))):
            for k in (780, 740, 820, 700, 860, 660, 620, 580, 540, 500, 460, 420, 380, 340, 300, 260, 230):
                c = base + sentido * k; h = unreal.SystemLibrary.line_trace_single(W, c + V(0, 0, 150), c - V(0, 0, 60), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ls, unreal.DrawDebugTrace.NONE, True)
                if not h: continue
                z = h.to_tuple()[4].z
                if abs(z - base.z) > 12: continue
                yaw = ls[0].get_actor_rotation().yaw; cheio = unreal.SystemLibrary.box_overlap_components(W, V(c.x, c.y, z + 76), V(66, 110, 60), T_, None, ls) if abs(math.cos(math.radians(yaw))) > .999 else None
                # caixa girada: varre com box_trace no lugar
                t = unreal.SystemLibrary.box_trace_multi(W, V(c.x, c.y, z + 76), V(c.x, c.y, z + 77), V(62, 106, 58), R(yaw), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ls, unreal.DrawDebugTrace.NONE, True)
                if t: continue
                achou = V(c.x, c.y, z); break
            if achou: break
        if not achou: sem.append((pa, 'sem lugar')); continue
        a = AS.spawn_actor_from_class(CO, achou, R(ls[0].get_actor_rotation().yaw)); a.set_actor_label('Container verde ' + pa.split('/')[-1]); a.set_folder_path(pa); m = malha(a); m.set_static_mesh(G); m.set_relative_rotation(R(90), False, True)
        for k, v in dict(Tipo=4, Nome='Lixeira', Centro=achou + V(0, 0, 90), Alcance=260.0, SoRoubo=False).items(): a.set_editor_property(k, v)
        ok += 1
    log('lixeiras', len(li), 'becos', len(par), 'containers verdes', ok, 'sem', sem)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); log('sorteio ok')


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); t0 = time.time()


def tick(dt):
    if time.time() - t0 < 5: return          # as colisoes so respondem depois de alguns segundos
    unreal.unregister_slate_post_tick_callback(h_)
    try: faz()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(tick)