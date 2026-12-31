# -*- coding: utf-8 -*-
"""ROUBO 3x (rodar.ps1 roubo/3x_arte.py -Editor; pode repetir; depois de 3_becos.py): obras de arte do museu que o jogador leva.
Refaz o SM_museu sem as obras coladas, cria SM_quadro_0 a 11, SM_vaso_museu e SM_taca_museu e poe cada uma no lugar (pasta 'Arte' do Outliner, BP_Coisa Tipo 0).
Nomes iguais aos de ArNome em jogador.bp e hud.bp. Texturas: arte.py e 3h_roda.py (T_Quadros)."""
import json, math, os, sys, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA); import malha, escala
E, ML = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PM = '/Game/Roubo/Modelos/SM_'; PT = '/Game/Mapa/Materiais/M_Quadro'
NOMES = ['Quadro: Pôr do sol no mar', 'Quadro: Serra azul', 'Quadro: Campo de trigo', 'Quadro: Noite na cidade', 'Quadro: Floresta', 'Quadro: Barco à vela', 'Quadro: Composição', 'Quadro: Círculos', 'Quadro: Ondas', 'Quadro: Frutas na mesa', 'Quadro: Deserto', 'Quadro: Inverno', 'Vaso antigo', 'Taça de ouro']
VALE = [7000, 5000, 5500, 8000, 4500, 6000, 9000, 8500, 7500, 5000, 4500, 6500, 5000, 6500]
mat = lambda n: E.load_asset({'quadro': PT, 'vidro_loja': '/Game/Mapa/Materiais/M_VidroLoja'}.get(n, '/Game/Mapa/Materiais/MI_' + n))


def quadro(k, w=1.5, h=1.16, b=.1):
    M = malha.Malha(); M.caixa(0, 0, 0, w, .04, h, 'porta', fundo=True)
    for x, z, a, c in ((0, 0, w, b), (0, h - b, w, b), (-(w - b) / 2, b, b, h - 2 * b), ((w - b) / 2, b, b, h - 2 * b)): M.caixa(x, -.03, z, a, .05, c, 'amarelo', fundo=True)
    for x, z, a, c in ((0, b, w - 2 * b, .02), (0, h - b - .02, w - 2 * b, .02), (-(w / 2 - b - .01), b, .02, h - 2 * b), (w / 2 - b - .01, b, .02, h - 2 * b)): M.caixa(x, -.026, z, a, .03, c, 'cobre', fundo=True)
    p, q = w / 2 - b, (k % 4, k // 4); uv = lambda s, t: ((q[0] + .01 + .98 * s) / 4, (q[1] + .01 + .98 * t) / 4)
    M.face([(p, -.024, b), (-p, -.024, b), (-p, -.024, h - b), (p, -.024, h - b)], 'quadro', (0, -1, 0), [uv(0, 1), uv(1, 1), uv(1, 0), uv(0, 0)]); return M


def torno(perfil, m):
    M = malha.Malha()
    for (z0, r0), (z1, r1) in zip(perfil, perfil[1:]): M.cilindro(0, 0, z0, r0, z1 - z0, m, 24, r1, tampa=(z1 == perfil[-1][0]), fundo=(z0 == perfil[0][0]))
    return M


def faz():
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa')
    if not E.does_asset_exist(PT):
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Quadro', '/Game/Mapa/Materiais', unreal.Material, unreal.MaterialFactoryNew()); t = ML.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, 0); t.set_editor_property('texture', E.load_asset('/Game/Roubo/Fx/T_Quadros')); ML.connect_material_property(t, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
        r = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 300); r.set_editor_property('r', .62); ML.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS); ML.recompile_material(m); E.save_loaded_asset(m, False)
    P = [malha.salvar(quadro(k), PM + 'quadro_%d' % k, mat, nanite=False) for k in range(12)]
    P.append(malha.salvar(torno([(0, .11), (.05, .12), (.09, .08), (.17, .09), (.27, .16), (.36, .2), (.44, .21), (.54, .18), (.64, .11), (.70, .085), (.76, .09), (.80, .13)], 'cobre'), PM + 'vaso_museu', mat, nanite=False))
    P.append(malha.salvar(torno([(0, .15), (.03, .15), (.07, .06), (.12, .028), (.22, .028), (.25, .05), (.28, .035), (.33, .1), (.42, .16), (.55, .185), (.66, .19)], 'amarelo'), PM + 'taca_museu', mat, nanite=False))
    M = malha.MODELOS['museu'](); malha.salvar(M, '/Game/Mapa/Modelos/SM_museu', mat, nanite='vidro_loja' not in M.mats)
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == 'Arte'])
    L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; z = 1.22; n = 0
    lug = [(-11.5 + 4.6 * i, 10.07, z + 1.1, 0, 0, -.35) for i in range(6)] + [(q * 14.57, -2.5 + 4 * i, z + 1.1, -90 * q, -.35 * q, 0) for q in (-1, 1) for i in range(3)] + [(x, 3, z + 1.0, 0, 0, 0) for x in (-9, -4.5, 4.5, 9)]
    for i, l in enumerate(L['locais']):
        if l['tema'] != 'museu': continue
        ca, sa = math.cos(l['ang']), math.sin(l['ang'])
        def v(x, y, h): x, y = escala.ida(l, x, y); return unreal.Vector((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + h) * 100)
        for k, (x, y, h, g, dx, dy) in enumerate(lug):
            o = k if k < 12 else 12 + (k % 2); a = AS.spawn_actor_from_class(CO, v(x, y, h), unreal.Rotator(0, 0, math.degrees(l['ang']) + g), False); a.set_actor_label('%s %s' % (NOMES[o], l['nome'])); a.set_folder_path('Arte')
            c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); c.set_static_mesh(P[o]); c.set_collision_profile_name('NoCollision')
            for q, w in dict(Tipo=0, Nome=NOMES[o], Centro=v(x + dx, y + dy, h + (.45 if k < 12 else .3)), Valor=int(VALE[o] * escala.valor(l.get('bairro'))), Alcance=270.0, Local=i).items(): a.set_editor_property(q, w)
            n += 1
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True); log('obras no museu', n)


try: faz()
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()