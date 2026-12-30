# -*- coding: utf-8 -*-
"""ROUBO 3x (rodar.ps1 roubo/3x_limbo.py -Editor; depois de mapa/ue_3_mundo.py e ue_4_nivel.py; pode repetir): camada de colisao invisivel por baixo da cidade inteira, menos rio, lago e mar.
Segue o relevo (terreno.bin) meio metro abaixo do ponto mais baixo em volta. Atores com a etiqueta Limbo: jogador.bp (fn Limbo) devolve para o ultimo lugar seguro quem encostar nela ou estiver embaixo."""
import math, os, struct, sys, traceback, unreal
from array import array
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA); import json, malha
P, FUNDO, GROSSO, B = 2, .5, .3, 48      # celula de 2 pontos (6 m); blocos de 48 celulas
LAGOS = ((-16200, -32100, 4700, 2900, 3.62), (53250, 12300, 4250, 2600, 3.67))      # os mesmos de jogador.bp (AguaEm)


def faz():
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2
    t = open(os.path.join(MAPA, 'ue_3_mundo.py'), encoding='utf-8').read().replace('\r\n', '\n'); a, b = t.index("f = open(os.path.join(AQUI, 'terreno.bin')"), t.index('\ndef altura('); q = dict(open=open, os=os, struct=struct, array=array, math=math, L=L, AQUI=MAPA); exec(t[a:b], q)      # terreno com os rios ja cavados
    ter, GW, GH, C, MG = (q[k] for k in ('ter', 'GW', 'GH', 'C', 'MG'))
    NX, NY = (GW - 1) // P, (GH - 1) // P; px = lambda i: i * P * C - MG - OX; py = lambda j: j * P * C - MG - OY
    alt = [[min(ter[y * GW + x] for y in range(max(0, j * P - P), min(GH, j * P + P + 1)) for x in range(max(0, i * P - P), min(GW, i * P + P + 1))) for i in range(NX + 1)] for j in range(NY + 1)]

    def seca(i, j):
        if min(ter[(j * P + b) * GW + i * P + a] for a in range(P + 1) for b in range(P + 1)) < .3: return False
        x, y = (px(i) + P * C / 2) * 100, (py(j) + P * C / 2) * 100
        return not any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1.12 and ter[(j * P + 1) * GW + i * P + 1] < n for cx, cy, rx, ry, n in LAGOS)
    fino = lambda x, y: min(ter[b * GW + a] for b in range(max(0, y - 1), min(GH, y + 2)) for a in range(max(0, x - 1), min(GW, x + 2))) - FUNDO

    def beira(M, i, j):      # perto da agua: pedacos de 3 m, so os que estao inteiros em terra
        for y in range(j * P, j * P + P):
            for x in range(i * P, i * P + P):
                X, Y, z = (x + .5) * C - MG - OX, (y + .5) * C - MG - OY, [ter[(y + b) * GW + x + a] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                if min(z) < .1 or any(((X * 100 - cx) / rx) ** 2 + ((Y * 100 - cy) / ry) ** 2 < 1.12 and min(z) < n for cx, cy, rx, ry, n in LAGOS): continue
                c = [((x + a) * C - MG - OX, (y + b) * C - MG - OY, fino(x + a, y + b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                M.face(c, 'concreto', (0, 0, 1)); M.face([(p, q, r - GROSSO) for p, q, r in c], 'concreto', (0, 0, -1))
    AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()) == 'Seguranca']); nb = nc = 0
    for bj in range(0, NY, B):
        for bi in range(0, NX, B):
            M = malha.Malha(); M.mat('concreto')
            for j in range(bj, min(NY, bj + B)):
                for i in range(bi, min(NX, bi + B)):
                    if not seca(i, j): beira(M, i, j); continue
                    c = [(px(i + a), py(j + b), alt[j + b][i + a] - FUNDO) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; nc += 1
                    M.face(c, 'concreto', (0, 0, 1)); M.face([(x, y, z - GROSSO) for x, y, z in c], 'concreto', (0, 0, -1))
            if not M.tri: continue
            n = '/Game/Mapa/Mundo/SM_Limbo_%02d_%02d' % (bi // B, bj // B); malha.salvar(M, n, lambda m: E.load_asset('/Game/Mapa/Materiais/MI_' + m), nanite=False)
            a = AS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0), False); k = a.static_mesh_component; k.set_static_mesh(E.load_asset(n)); k.set_collision_profile_name('BlockAll'); k.set_editor_property('cast_shadow', False); k.set_visibility(False); k.set_hidden_in_game(True); a.set_actor_hidden_in_game(True)
            a.tags = ['Limbo']; a.set_actor_label('Camada %02d %02d' % (bi // B, bj // B)); a.set_folder_path('Seguranca'); nb += 1
    unreal.log('MAPA camada de seguranca: blocos %d celulas %d (%.2f km2) salvo %s' % (nb, nc, nc * (P * C) ** 2 / 1e6, unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas')))


try: faz()
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()