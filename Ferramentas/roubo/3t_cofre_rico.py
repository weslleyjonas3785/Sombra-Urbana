# -*- coding: utf-8 -*-
"""ROUBO 3t (rodar.ps1 roubo/3t_cofre_rico.py -Editor): enche o cofre gigante dos bancos (ate 1,5 milhao em dinheiro, ouro e joias em todas as prateleiras) e aumenta os notebooks da mesa de casa e do receptador, sem refazer os becos.
As mesmas medidas estao em 3_becos.py (fundos do banco) para quando tudo for refeito. Pode rodar de novo: troca so o que esta dentro do cofre."""
import json, math, os, random, traceback, unreal
A_ = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(A_, '..', 'mapa', 'layout.json'), encoding='utf-8')); LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); E = unreal.EditorAssetLibrary
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); LE.load_level('/Game/Mapa/Ilhas'); AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; Z = 1.22; rr = random.randint; NOTE_ESC = 1.9; NOMES = ('Dinheiro', 'Barra de ouro', 'Colar de perolas', 'Pulseira de ouro', 'Relógio de luxo')
try:
    al = AS.get_all_level_actors(); CO = [a for a in al if a.get_class().get_name().startswith('BP_Coisa')]; EX = [a for a in al if a.get_actor_label().startswith('Expositor')]; classe = CO[0].get_class()
    malha = lambda a: next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha')
    for l in [q for q in L['locais'] if q['tema'] == 'banco']:
        ca, sa, g = math.cos(l['ang']), math.sin(l['ang']), math.degrees(l['ang']); w = lambda x, y, z: unreal.Vector((l['x'] + x * ca - y * sa - OX) * 100, (l['y'] + x * sa + y * ca - OY) * 100, (l['z'] + z) * 100)

        def dentro(a):
            p = a.get_actor_location(); dx, dy = p.x / 100 + OX - l['x'], p.y / 100 + OY - l['y']; x, y, z = dx * ca + dy * sa, -dx * sa + dy * ca, p.z / 100 - l['z']; return -4 < x < 3.4 and 10.5 < y < 15.3 and Z < z < Z + 2.6
        velhos = [a for a in CO if a.get_editor_property('Tipo') == 0 and str(a.get_editor_property('Nome')) in NOMES and dentro(a)]
        if not velhos: log('SEM ITENS NO COFRE', l['nome'], l['bairro']); continue
        M, pasta, local = {}, velhos[0].get_folder_path(), velhos[0].get_editor_property('Local')
        for a in velhos: M.setdefault(str(a.get_editor_property('Nome')), malha(a).static_mesh)
        ex = [a for a in EX if dentro(a)]; mex = ex[0].static_mesh_component.static_mesh if ex else None; T, B, C, P = (M.get(n) for n in NOMES[:4])
        if not (T and B and C and P): log('FALTA MALHA', l['nome'], sorted(M)); continue
        it = [('Dinheiro', T, -1.6 + .5 * i, 12.5 + .4 * j, .87, 0, 1.25, rr(70000, 100000)) for i in range(5) for j in range(3)]
        for k, h in enumerate((.51, 1.16, 1.81)):
            it += [('Barra de ouro', B, -3.45, y, h, 90, 1, rr(3000, 5200)) for y in (11.35, 11.95, 12.55, 13.15, 13.75, 14.35)]
            for i, x in enumerate((-2.7, -2.1, -1.5, -.9, -.3, .3, .9, 1.5, 2.1, 2.7)):
                for y, gg, q in ((14.95, 0, 0), (10.8, 180, 1)): it.append((('Colar de perolas', C, x, y, h, gg, 1.2, 2600), ('Barra de ouro', B, x, y, h, gg, 1, rr(3000, 5200)), ('Pulseira de ouro', P, x, y, h, gg, 1.6, 1700), ('Relógio de luxo', P, x, y, h, gg, 1.3, 2100))[(i + k + q) % 4])
        AS.destroy_actors(velhos + ex); CO = [a for a in CO if a not in velhos]; EX = [a for a in EX if a not in ex]
        for n, m, x, y, z, gi, e, v in it:
            a = AS.spawn_actor_from_class(classe, w(x, y, z + Z), unreal.Rotator(0, 0, g + gi), False); a.set_actor_label('%s %s' % (n, l['nome'])); a.set_folder_path(pasta); c = malha(a); c.set_static_mesh(m); c.set_collision_profile_name('NoCollision'); a.set_actor_scale3d(unreal.Vector(e, e, e))
            for q, s in dict(Tipo=0, Nome=n, Centro=w(x, y, z + Z + .15), Valor=v, Local=local).items(): a.set_editor_property(q, s)
            for c in a.get_components_by_class(unreal.StaticMeshComponent): c.set_editor_property('ld_max_draw_distance', 4500.0)
            if m == C and mex:
                b = AS.spawn_actor_from_class(unreal.StaticMeshActor, w(x, y, z + Z), unreal.Rotator(0, 0, g + gi), False); b.set_actor_label('Expositor'); b.set_folder_path(pasta); b.static_mesh_component.set_static_mesh(mex); b.static_mesh_component.set_collision_profile_name('NoCollision')
        log(l['nome'], l['bairro'], 'tirou', len(velhos), 'pos', len(it), 'dinheiro', sum(i[7] for i in it if i[0] == 'Dinheiro'), 'barras', sum(i[0] == 'Barra de ouro' for i in it))
    n = 0
    for a in CO:
        if a.get_editor_property('Tipo') in (7, 23) and 'otebook' in str(a.get_editor_property('Nome')): a.modify(); a.set_actor_scale3d(unreal.Vector(NOTE_ESC, NOTE_ESC, NOTE_ESC)); n += 1
    log('notebooks', n, 'salvo', LE.save_current_level())
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
