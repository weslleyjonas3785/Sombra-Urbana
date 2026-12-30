# -*- coding: utf-8 -*-
"""ROUBO 3y (depois de 3_becos.py e de ue_mede_rampas.py, que grava rampas.json; pode repetir): becos onde o chao da ponta e bem mais baixo ganham modelo proprio,
com rampa macica que encosta no chao. Os outros continuam no SM_beco."""
import json, math, os, sys, time, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(A0), 'mapa')); import malha
VAO, PASSO, SOBRA = 6.0, .5, 8.0      # cm de vao que ja conta; metros entre medidas; cm que a ponta entra no chao


def vao(r, q):
    C = 6 * r['escala'][0]; return max(-180 * i * PASSO / C - z for li in r['lados'][q]['perfil'] for i, z in enumerate(li) if z is not None and 0 < i * PASSO <= C)


def rampa(r, q):      # de 14,5 a 32 graus, ate 7 m e antes do que houver na frente: a que tem menos grama passando por cima; empate, a mais curta
    P = r['lados'][q]['perfil']; ob = min([v for k, v in r['lados'][q]['cima'].items() if v > 2 and not k.startswith('Arvore')] + [7.6]) - .6; boas = []
    for g in [x / 2 for x in range(29, 65)]:
        k = math.tan(math.radians(g))
        for i in range(2, 25):
            t = i * PASSO
            if t > ob: break
            zs = [li[i] for li in P]
            if None in zs: break
            if all(-100 * k * t < z - SOBRA for z in zs): fura = sum(li[j] > -100 * k * j * PASSO + 1 for li in P for j in range(1, i) if j * PASSO < t - 1); boas.append((fura, t, g)); break
    if not boas: raise Exception('nao achou rampa')
    fura, t, g = min(boas); return g, t, math.tan(math.radians(g)) * t


def faz():
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); R = json.load(open(A0 + '/rampas.json', encoding='utf-8')); T = {a.get_actor_label(): a for a in AS.get_all_level_actors() if a.get_actor_label().startswith('Beco ')}; k = 0
    for n, r in sorted(R.items()):
        if max(vao(r, q) for q in ('-1', '1')) < VAO: continue
        a = T[n]; e = r['escala']; d = {}
        assert abs(a.get_actor_location().x - r['lugar'][0]) < 2, 'meca de novo: ue_mede_rampas.py'
        for q in ('-1', '1'):
            if vao(r, q) < VAO: continue
            g, t, h = rampa(r, q); d[int(q)] = (t / e[0], h / e[2]); unreal.log('MAPA %s lado %s: vao era %.0f cm; rampa de %.1f m descendo %.2f m, %.1f graus' % (n, q, vao(r, q), t, h, g))
        k += 1; c = '/Game/Roubo/Modelos/SM_beco_%02d' % k; malha.salvar(malha.beco(d), c, lambda m: E.load_asset('/Game/Mapa/Materiais/MI_' + m), nanite=False); a.static_mesh_component.set_static_mesh(E.load_asset(c))
    unreal.log('MAPA rampas: becos refeitos %d salvo %s' % (k, unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas')))


if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)
    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='rampas'))
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
else: faz()