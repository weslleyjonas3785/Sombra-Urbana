# -*- coding: utf-8 -*-
"""CIDADE 10 (rodar.ps1 cidade/10_calcada.py -Editor; depois de mapa/ue_3_mundo.py com MAPA_PARTE=ruas): calcada sem degrau.
1) toda a frente dos estabelecimentos vira calcada, da parede ate a calcada da rua; 2) cada casa ganha o caminho da porta ate a calcada e, se tem garagem, a entrada do carro;
3) postes e canteiros descem para a altura nova. Modelos: /Game/Mapa/Mundo/SM_Frente_XX_YY, atores na pasta 'Frentes' (apaga e refaz).
Sem a Unreal (python 10_calcada.py) so faz as contas e mostra o resumo."""
import collections, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), 'mapa')]; import relevo as r, malha
TIL, MAX_CASA, MAX_LOJA = 252.0, 14.0, 16.0
# frentes por modelo (mapa/malha.py): meio em x, largura, y onde comeca, altura do piso ali
PORTA = dict(casa_1=[(-2.16, 1.8, -6.25, .1)], casa_2=[(-2.52, 1.8, -6.25, .1), (4.7, 3.4, -4.75, .04)], casa_3=[(-1.8, 1.8, -7.25, .1)], casa_4=[(-2.88, 1.8, -7.05, .1), (5.7, 3.4, -5.55, .04)], mansao=[(-3.6, 1.8, -7.5, .1), (7.7, 3.4, -6.0, .04)],
             casa_nossa=[(-3.5, 1.8, -6.7, .1)], sobrado=[(0, 15.0, -6.05, .13)])
FRENTE = dict(loja=(14.2, -5.62, .1), banco=(17.0, -10.35, .02), hospital=(36.0, -8.6, .13), hotel=(24.0, -8.1, .13), posto=(24.0, -8.95, .03), concessionaria=(28.0, -8.95, .08), marina=(8.0, -5.95, .13))


def faixa(M, e, cx, larg, y0, z0, limite, area, coluna=2.0):
    """tapete do piso do predio ate a calcada; devolve o comprimento, 0 se nao da para ligar"""
    n = max(1, round(larg / coluna)); xs = [cx - larg / 2 + larg * i / n for i in range(n + 1)]; fim = []
    for x in xs:
        t = 0.0
        while t <= limite and r.dist_rua(*e.xy(x, y0 - t)) > r.CALC - .05:
            if r.predio_em(*e.xy(x, y0 - t), 0, e.p): t = 99; break
            t += .1
        fim.append(t if t <= limite else None)
    if larg < 5 and None in fim or all(f is None for f in fim): return 0
    m = max(1, math.ceil(max(f for f in fim if f is not None))); P = []
    for x, f in zip(xs, fim):
        if f is None: P.append(None); continue
        q = e.xy(x, y0 - f); z1 = r.altura(*q, r.alt) + r.ALT_CALCADA - .008; col = []
        for j in range(m + 1): k = j / m; a = e.xy(x, y0 - f * k); col.append((a[0] - r.OX, a[1] - r.OY, max(r.altura(*a) + .04, e.p['z'] + z0 + (z1 - e.p['z'] - z0) * k) if j < m else z1))
        P.append(col)
    # degrau maior que 9 cm por palmo entre um ponto e outro vira rampa: alisa indo e voltando
    for col in P:
        if col:
            for j in range(len(col) - 2, 0, -1): a, b = col[j], col[j + 1]; col[j] = (a[0], a[1], max(a[2], b[2] - .35 * math.dist(a[:2], b[:2])))
    for i in range(n):
        A, B = P[i], P[i + 1]
        if not A or not B: continue
        for j in range(m):
            q = [A[j], B[j], B[j + 1], A[j + 1]]
            if math.dist(q[0][:2], q[3][:2]) + math.dist(q[1][:2], q[2][:2]) < .02: continue
            ar = 0
            for t in ((0, 1, 2), (0, 2, 3)):
                w = [q[k] for k in t]; s = abs((w[1][0] - w[0][0]) * (w[2][1] - w[0][1]) - (w[2][0] - w[0][0]) * (w[1][1] - w[0][1])) / 2
                if s > 1e-4: M.face(w, 'passeio', (0, 0, 1)); ar += s
            area[0] += ar
    ca, sa = e.ca, e.sa      # saias dos lados, para nao ver vazio por baixo quando o terreno desce
    for i in range(n + 1):
        if not P[i] or (0 < i < n and P[i - 1] and P[i + 1]): continue
        q = 1 if i == n or not P[i + 1] else -1
        for a, b in zip(P[i], P[i][1:]):
            if math.dist(a[:2], b[:2]) > .01: M.face([a, b, (b[0], b[1], b[2] - .8), (a[0], a[1], a[2] - .8)], 'concreto', (q * ca, q * sa, 0))
    return max(f for f in fim if f is not None)


def monta():
    Ms = collections.defaultdict(malha.Malha); area = [0.0]; tem, nao = collections.Counter(), collections.Counter()
    for p in r.TODOS:
        e = r.Eixo(p); M = Ms[int(p['x'] // TIL), int(p['y'] // TIL)]; local = 'nome' in p and p.get('tipo') in FRENTE
        lista = [(0, *FRENTE[p['tipo']])] if local else PORTA.get(p['modelo'], [])
        if p.get('condo'): lista = []      # o condominio tem rua propria
        for f in lista: (tem if faixa(M, e, *f, MAX_LOJA if local else MAX_CASA, area) else nao).update([p['modelo']])
    return {k: M for k, M in Ms.items() if M.v}, area[0], tem, nao


def unreal_faz():
    import unreal
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); mat = lambda n: E.load_asset('/Game/Mapa/Materiais/MI_' + n); Ms, area, tem, nao = monta(); log('frentes', len(Ms), 'area', round(area), dict(tem), 'sem ligar', dict(nao))
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == 'Frentes']); nova = set()
    for k, M in Ms.items():
        n = 'Frente_%02d_%02d' % k; malha.salvar(M, '/Game/Mapa/Mundo/SM_' + n, mat); nova.add('SM_' + n)
        a = AS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), False); a.static_mesh_component.set_static_mesh(E.load_asset('/Game/Mapa/Mundo/SM_' + n)); a.static_mesh_component.set_collision_profile_name('BlockAll'); a.set_actor_label('Terreno ' + n); a.set_folder_path('Frentes')
    # postes: a base acompanha a calcada nova. Cada um vai para a altura do layout + ALT_CALCADA, entao rodar duas vezes nao desce duas vezes
    P = collections.defaultdict(list); mexi = 0
    for x, y, z, _ in r.L['postes']: P[round(x), round(y)].append((x, y, z))
    for a in AS.get_all_level_actors():
        if a.get_actor_label() != 'Postes': continue
        for h in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(h.get_instance_count()):
                t = h.get_instance_transform(i, True); t = t[-1] if isinstance(t, tuple) else t; q = t.translation; x, y = q.x / 100 + r.OX, q.y / 100 + r.OY
                c = [p for dx in (-1, 0, 1) for dy in (-1, 0, 1) for p in P.get((round(x) + dx, round(y) + dy), ()) if math.dist(p[:2], (x, y)) < .6]
                if not c: continue
                z = (min(c, key=lambda p: math.dist(p[:2], (x, y)))[2] + r.ALT_CALCADA) * 100
                if abs(z - q.z) > .5: h.update_instance_transform(i, unreal.Transform(unreal.Vector(q.x, q.y, z), t.rotation.rotator(), t.scale3d), True, False, True); mexi += 1
            h.modify()
    log('postes acertados', mexi); log('calcada ok', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))


if __name__ == '__main__' or 'unreal' in sys.modules:
    try: import unreal; tem_ue = True
    except ImportError: tem_ue = False
    if tem_ue:
        import traceback
        try: unreal_faz()
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    else:
        Ms, area, tem, nao = monta(); print('blocos', len(Ms), 'triangulos', sum(len(M.tri) for M in Ms.values()), 'area %.0f m2' % area); print('ligadas', dict(tem)); print('sem ligar', dict(nao))
        for k in ('jipe', ): pass