# -*- coding: utf-8 -*-
"""ROUBO 3z (passos.ps1 roubo/3z_garagens.py; pode repetir; sempre depois de 3_becos.py, 3w*.py e 3x_condominios.py): garagem das casas de roubar.
A porta vira BP_Coisa 48 com Classe 9: sobe, e so abre por dentro, com o controle do carro de um morador. Cada garagem ganha um carro de morador (pasta 'Garagens'), menos nas casas que ja tem um parado na frente."""
import json, math, os, re, time, traceback, unreal
A0 = os.path.dirname(os.path.abspath(__file__)); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); PASTA = 'Garagens'
CARROS = [('jipe_g', 'preto'), ('mazda3', 'grafite'), ('sedan2010', 'preto'), ('jipe_g', 'grafite')]; LX, LY = 4.9, -1.75      # lugar do carro na casa (metros), de frente para a porta


def faz():
    E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); ML = unreal.MathLibrary; R = lambda g: unreal.Rotator(0, 0, g); MO = '/Game/Modelos/'
    A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()).startswith(PASTA)]); al = AS.get_all_level_actors()
    ps = [a for a in al if a.get_class().get_name() == 'BP_Coisa_C' and a.get_actor_label().startswith('Porta da garagem')]; fora = []
    for a in al:
        if 'Morador' in [str(t) for t in a.tags]:
            h = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
            for i in range(h.get_instance_count()): q = h.get_instance_transform(i, True); fora.append((q[-1] if isinstance(q, tuple) else q).translation)
    # o poste do condominio que ficava bem na frente de uma garagem saiu dali (3_becos.py: condominio)
    import sys; sys.path[:0] = [os.path.join(os.path.dirname(A0), 'mapa')]; import malha; mat = lambda n: A('/Game/Mapa/Materiais/' + {'gramado': 'M_Gramado'}.get(n, 'MI_' + n)); fonte = open(A0 + '/3_becos.py', encoding='utf-8').read(); d = dict(malha=malha); exec(fonte[fonte.index('CW, CD = 74.0'):fonte.index('# delegacia e servico de reboque: x de')].split('def patio')[0], d); malha.salvar(d['condominio'](), '/Game/Roubo/Modelos/SM_condominio', mat, nanite=False)
    frota = {}; n = 0; vazias = []
    for a in sorted(ps, key=lambda a: str(a.get_folder_path())):
        minha = a.get_editor_property('Casa') >= 0      # as 4 casas que o jogador compra: abre com E, a pe, tambem para cima
        for k, v in (dict(Tipo=2, Classe=9, Ativo=True, Alcance=300.0, Abre=90.0) if minha else dict(Tipo=48, Classe=9, Nome='Porta da garagem', Ativo=False, Alcance=0.0, Trancada=False, SoRoubo=False)).items(): a.set_editor_property(k, v)
        if minha: continue
        X = a.get_actor_transform(); X = unreal.Transform(X.translation, X.rotation.rotator(), unreal.Vector(1, 1, 1)); at = lambda x, y, z: ML.transform_location(X, unreal.Vector(x * 100, y * 100, z * 100))      # origem da porta: (2.9, -4.95, .16) na casa
        g = X.rotation.rotator().yaw; casa = str(a.get_folder_path()).split('/')[-1]
        if any((q - at(1.9, -2.9, 0)).length() < 420 for q in fora): vazias.append(casa); continue
        meio = at(LX - 2.9, LY + 4.95, 0); bate = [q.get_actor_label() for q in unreal.SystemLibrary.box_overlap_actors(W, meio + unreal.Vector(0, 0, 90), unreal.Vector(95, 235, 70) if round(g / 90) % 2 == 0 else unreal.Vector(235, 95, 70), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, ps) or [] if not q.get_actor_label().startswith('Casa')]
        if bate and abs((g / 90) - round(g / 90)) < .02: log('NO CAMINHO', casa, bate[:5])
        frota.setdefault(CARROS[n % 4], []).append(unreal.Transform(meio, R(g - 90), unreal.Vector(1, 1, 1))); n += 1
    MED = json.load(open(os.path.join(os.path.dirname(A0), 'modelos', 'pronto', 'medidas.json'), encoding='utf-8')); PINTURA = eval(re.search(r'^PINTURA = (dict\(.*?\))', open(os.path.join(os.path.dirname(A0), 'cidade', '3_povoar.py'), encoding='utf-8').read(), re.M).group(1))
    rodas = lambda c: [unreal.Transform(unreal.Vector(100 * q[0], 100 * q[2], 100 * q[1]), R(0 if k[1] == 'D' else 180), unreal.Vector(1, 1, 1)) for k in ('TD', 'FD', 'TE', 'FE') for q in [MED[c]['rodas'][k]]]
    def parados(nome, m, rels, base, colide, mats, tags):      # igual a 3x_condominios.py
        a = AS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), R(0), False); a.set_actor_label('Garagem_' + nome); a.set_folder_path(PASTA); a.tags = list(tags)
        p = unreal.AddNewSubobjectParams(); p.set_editor_property('parent_handle', SO.k2_gather_subobject_data_for_instance(a)[0]); p.set_editor_property('new_class', unreal.HierarchicalInstancedStaticMeshComponent); SO.add_new_subobject(p); h = a.get_component_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        h.set_static_mesh(A(m)); h.set_cull_distances(6000, 8000); [h.set_material(i, q) for i, q in mats]; h.set_collision_profile_name('BlockAll' if colide else 'NoCollision'); h.set_editor_property('can_ever_affect_navigation', False); h.add_instances([q.multiply(t) for t in base for q in rels], False, True)
    for (c, k), base in frota.items():
        sm = A(MO + '%s/SM_%s' % (c, c)); ns = [re.sub(r'[^A-Za-z0-9\-]', '_', str(q.material_slot_name)) for q in sm.static_materials]; mt = A(MO + 'Base/Tintas/MI_%s_%s_%s' % (c, PINTURA[c][0], k)); parados('%s_%s' % (c, k), MO + '%s/SM_%s' % (c, c), [unreal.Transform()], base, True, [(ns.index(q), mt) for q in PINTURA[c]], ('Parado', c, 'Morador'))
    for c in {c for c, _ in frota}: parados(c + '_rodas', MO + '%s_roda/SM_%s_roda' % (c, c), rodas(c), [t for (q, _), b in frota.items() if q == c for t in b], False, [], (c + '_rodas',))
    log('garagens ok: portas', len(ps), 'carros', n, 'carro ja na frente', vazias, 'salvo', unreal.EditorLoadingAndSavingUtils.save_map(W, '/Game/Mapa/Ilhas'))


unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); t0 = time.time()
def depois(dt):
    if time.time() - t0 < 8: return          # as colisoes do mapa so respondem alguns segundos depois de abrir
    unreal.unregister_slate_post_tick_callback(h_)
    try: faz()
    except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
    if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()


h_ = unreal.register_slate_post_tick_callback(depois)