# -*- coding: utf-8 -*-
"""ROUBO 3d (rodar.ps1 roubo/3d_banco.py -Editor): prepara cada banco para o assalto (regras em assalto.bp).
Um seguranca na entrada (Banco 3), funcionarios no balcao (2), clientes (1), quatro computadores (Tipo 20, um desliga o alarme), porta do corredor trancada
(Reforco 3 = chave de um dos funcionarios, ou furadeira), corredor ate o cofre e o ator BP_Assalto.
Porta grande de aco na entrada (Tipo 14, AbreH 8): aberta das 8h as 19h. Os clientes chegam aos poucos depois das 8h (ChegaH). Todos levam Recinto = numero do lugar: abordar o seguranca deita todos. Rode depois de cidade/3_povoar.py e roubo/3_becos.py."""
import json, math, os, sys, unreal
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mapa')); import malha
A = os.path.dirname(os.path.abspath(__file__)); E = unreal.EditorAssetLibrary; L = json.load(open(os.path.join(A, '..', 'mapa', 'layout.json'), encoding='utf-8')); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); LE.load_level('/Game/Mapa/Ilhas')
OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; al = AS.get_all_level_actors(); Z = 1.22; CUBO = E.load_asset('/Engine/BasicShapes/Cube'); CO, AT = E.load_blueprint_class('/Game/Roubo/BP_Coisa'), E.load_blueprint_class('/Game/Roubo/BP_Assalto')
AS.destroy_actors([a for a in al if str(a.get_folder_path()).startswith('Assalto')]); al = AS.get_all_level_actors()
PORTA = dict(w=3.0, h=3.6, y=-5.12, abre=8.0)      # vao da entrada em mapa/malha.py: banco()


def porta_grande(w, h):
    M = malha.Malha(); n = round(h / .2)
    for i in range(n): M.caixa(0, 0, i * h / n, w, .09 if i % 2 else .13, h / n - .01, 'aco', fundo=True)
    for q in (-1, 1): M.caixa(q * (w / 2 - .05), 0, 0, .1, .17, h, 'escuro', fundo=True)
    M.caixa(0, 0, 0, w, .18, .16, 'escuro', fundo=True); M.caixa(0, -.09, h * .55, 1.5, .03, .42, 'azul_navio', fundo=True); M.caixa(0, -.11, h * .55 + .17, 1.2, .01, .07, 'branco', fundo=True); M.caixa(0, -.1, .35, .4, .05, .09, 'cobre', fundo=True); return M


def caminho(x, y):
    # por dentro, da porta ate o lugar, sem atravessar as cordas da fila (x -6 a 2, y ,6 a 2,2)
    if y > 3.5: return [(4.2, -2.6), (4.2, 3.2), (x, 3.3)]
    if -7 < x < 3: return [(4.0, -2.0), (3.4, y)]
    return [(x * .5, -3.2)]


malha.salvar(porta_grande(PORTA['w'], PORTA['h']), '/Game/Roubo/Modelos/SM_porta_banco', lambda n: E.load_asset('/Game/Mapa/Materiais/MI_' + n), nanite=False)
for ind, l in [(i, q) for i, q in enumerate(L['locais']) if q['tema'] == 'banco']:
    ca, sa, g = math.cos(l['ang']), math.sin(l['ang']), math.degrees(l['ang'])
    mundo = lambda x, y, z: unreal.Vector((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + z) * 100)

    def local(a): p = a.get_actor_location(); dx, dy = p.x / 100 + OX - l['x'], p.y / 100 + OY - l['y']; return dx * ca + dy * sa, -dx * sa + dy * ca, p.z / 100 - l['z']
    def poe(a, n): a.set_actor_label(n); a.set_folder_path('Assalto/' + l['nome']); return a
    conta = {1: 0, 2: 0, 3: 0}; some = []; portas = []; guarda = None
    for a in al:
        k = a.get_class().get_name(); x, y, z = local(a)
        if abs(x) > 16 or not -11 < y < 17: continue
        if k.startswith('BP_Pedestre') and a.get_editor_property('Fixo'):
            m = next(c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Corpo').get_skeletal_mesh_asset().get_name()
            if 'Police' in m or ('Security' in m and y > 0): some.append(a); continue
            if y < -5.6: continue
            q = 3 if 'Security' in m else 2 if y > 5.3 else 1; a.modify(); a.set_editor_property('Banco', q); a.set_editor_property('Recinto', ind); conta[q] += 1
            if q == 1: a.set_editor_property('ChegaH', 8.04 + .06 * conta[1]); a.set_editor_property('Caminho', [mundo(u, v, Z) for u, v in caminho(x, y)])
            if q == 3: guarda = a; a.set_actor_location_and_rotation(mundo(2.5, -3.9, Z), unreal.Rotator(0, 0, g - 110), False, False)      # do lado da porta, olhando quem entra
        elif k.startswith('BP_Coisa'):
            n = str(a.get_editor_property('Nome'))
            if n.startswith('Alarme do banco'): some.append(a)
            elif n in ('Porta da antessala', 'Porta do corredor'): a.modify(); [a.set_editor_property(p, v) for p, v in dict(Nome='Porta do corredor', Trancada=True, Reforco=3, SoRoubo=False).items()]; portas.append(a); log('porta do corredor em', round(x, 1), round(y, 1))
            elif n == 'Porta dos funcionarios': a.modify(); portas.append(a); log('porta dos funcionarios em', round(x, 1), round(y, 1))
            elif a.get_editor_property('Tipo') == 6: a.modify(); a.set_editor_property('Alarme', None); [c.set_editor_property('visible', c.get_name() not in ('Fagulha', 'FagLuz')) for c in ()]
    AS.destroy_actors(some); [p.set_editor_property('Balc', guarda) for p in portas]      # quem insiste na porta do corredor fica na mira do seguranca
    for i, x in enumerate((-5.3, -1.3, 2.7, 6.7)):
        c = poe(AS.spawn_actor_from_class(CO, mundo(x, 5.75, Z + 1.0), unreal.Rotator(0, 0, g), False), 'Computador %d' % (i + 1))
        for p, v in dict(Tipo=20, Nome='Computador do banco', Centro=mundo(x, 5.95, Z + 1.25), Alcance=190.0, SoRoubo=True).items(): c.set_editor_property(p, v)
    c = poe(AS.spawn_actor_from_class(CO, mundo(0, PORTA['y'], Z), unreal.Rotator(0, 0, g), False), 'Porta grande'); k = next(q for q in c.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); k.set_static_mesh(E.load_asset('/Game/Roubo/Modelos/SM_porta_banco'))
    for p, v in dict(Tipo=14, Nome='Porta de aco', Centro=mundo(0, PORTA['y'] + .9, Z + 1.2), Alcance=170.0, SoRoubo=False, Loja=1, AbreH=PORTA['abre'], AltP=PORTA['h'] * 100).items(): c.set_editor_property(p, v)
    w = poe(AS.spawn_actor_from_class(unreal.StaticMeshActor, mundo(8.1, 12.15, Z + 2.05), unreal.Rotator(0, 0, g), False), 'Parede do corredor'); w.static_mesh_component.set_static_mesh(CUBO); w.set_actor_scale3d(unreal.Vector(.14, 3.3, 4.1)); w.static_mesh_component.set_material(0, E.load_asset('/Game/Mapa/Materiais/MI_branco'))
    poe(AS.spawn_actor_from_class(AT, mundo(0, 2, Z + 1), unreal.Rotator(0, 0, g), False), 'Assalto ' + l['nome'])
    log(l['nome'], l['bairro'], 'clientes, funcionarios, seguranca', conta, 'tirados', len(some))
log('banco ok', LE.save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()