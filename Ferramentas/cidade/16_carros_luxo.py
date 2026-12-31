# -*- coding: utf-8 -*-
"""CIDADE 16 (passos.ps1 cidade/16_carros_luxo.py; depois de 3_povoar.py; pode repetir): moldes dos tres carros de luxo (roubado = Molde_, comprado = Comprado_ com Numero 5 a 7), copiados do molde do mazda3,
e o que a garagem da mansao precisa em todo carro comprado: lugar do aerofolio e cores do neon. Cria a malha e os materiais do neon. Depois rode 5_bancos.py, 6_portas.py e 8_semaforos.py."""
import json, os, unreal
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); V = unreal.Vector
SO_NEON = os.environ.get('SO_NEON') == '1'; NEON = [(.02, .25, 1), (.45, .03, 1), (1, .05, .45), (.03, 1, .15), (1, .02, .02), (.9, .95, 1)]; PM = '/Game/Roubo/Modelos/'
for i, c in enumerate(NEON):
    n = 'MI_neon_%d' % i; m = E.load_asset(PM + n) if E.does_asset_exist(PM + n) else AT.create_asset(n, PM[:-1], unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    e = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); e.set_editor_property('constant', unreal.LinearColor(*[q * 14 for q in c], 1)); ML.connect_material_property(e, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR); ML.recompile_material(m); E.save_loaded_asset(m, False)
import sys; sys.path.insert(0, os.path.join(B, 'mapa')); import malha
M = malha.Malha(); [M.caixa(0, s * .72, -.02, 2.1, .05, .04, 'n', fundo=True) for s in (-1, 1)]; [M.caixa(s * 1.05, 0, -.02, .05, 1.4, .04, 'n', fundo=True) for s in (-1, 1)]      # quatro tubos; meio entre eixos = 1,35 m na escala 1
malha.salvar(M, PM + 'SM_neon', lambda n: E.load_asset(PM + 'MI_neon_0'), nanite=False, colisao=False); log('neon pronto')
if not SO_NEON:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Mapa/Ilhas'); A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); MED = json.load(open(B + '/modelos/pronto/medidas.json', encoding='utf-8')); al = {a.get_actor_label(): a for a in AS.get_all_level_actors()}
    povoar = open(B + '/cidade/3_povoar.py', encoding='utf-8').read(); ns = dict(json=json, unreal=unreal, MED=MED, MO='/Game/Modelos/', A=A, os=os); i = povoar.index('def rodas('); exec(povoar[i:povoar.index('\n\n', i)], ns); rodas = ns['rodas']
    CAR = [('luxo_jdm', 'azul', 5, 180000, 26000, 'Gallo99_Bodymat'), ('luxo_azul', 'branco', 6, 320000, 48000, 'COLORR8'), ('luxo_laranja', 'laranja', 7, 450000, 60000, 'Material_217')]; feitos = []
    for k, (c, cor, num, pc, pr, slot) in enumerate(CAR):
        for j, (base, nome, o) in enumerate((('Molde_mazda3', 'Molde_' + c, 1), ('Comprado_mazda3', 'Comprado_' + c, 2))):
            if nome in al: AS.destroy_actor(al[nome])
            a = AS.duplicate_actor(al[base], None, V(-2400 - 800 * k, 700 * j, 0)); a.set_actor_label(nome); a.set_folder_path(al[base].get_folder_path()); rs = rodas(c); m = MED[c]; bm = A('/Game/Modelos/%s/SM_%s' % (c, c))
            sl = [i for i, q in enumerate(bm.static_materials) if str(q.material_slot_name) == slot]; assert sl, (c, [str(q.material_slot_name) for q in bm.static_materials])
            for q, v in dict(Raio=rs[0][2], Meio=(rs[1][0] - rs[0][0]) / 2, Modelo=c, PrecoC=pr, Origem=o, Numero=num if o == 2 else 0, Slots=sl, Pintura=A('/Game/Modelos/Base/Tintas/MI_%s_%s_%s' % (c, slot, cor)), Folhas=[], Dobradica=[], MalaF=[], MalaD=[]).items(): a.set_editor_property(q, v)
            comp = {q.get_name(): q for q in a.get_components_by_class(unreal.SceneComponent)};       # so agora: gravar propriedade recria os componentes
            ca = comp['Carroceria']; ca.set_static_mesh(bm); ca.set_editor_property('override_materials', [])
            for i, q in enumerate(rs): w = comp['Roda%d' % (i + 1)]; w.set_static_mesh(A('/Game/Modelos/%s_roda/SM_%s_roda' % (c, c))); w.set_editor_property('override_materials', []); w.set_relative_location_and_rotation(V(*q[:3]), unreal.Rotator(0, 0, q[3] if len(q) > 3 else 0), False, False)
            alt = 100 * m['max'][1]; cx = comp['Caixa']; cx.set_box_extent(V(100 * m['max'][0] - 5, 100 * m['max'][2] - 8, alt / 2 - 12), False); cx.set_relative_location(V(0, 0, alt / 2 + 6), False, False); [comp[n].set_relative_location(V(0, y, alt + 25), False, False) for n, y in (('LuzA', -40), ('LuzB', 40))]; assert [q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Carroceria'][0].static_mesh == bm, nome; feitos.append((nome, sl, round(rs[0][2], 1)))
    AE = dict(sedan80s=(-205, 88), picape78=(-214, 86), mazda3=(-195, 107), jipe_g=(-172, 192)); n = 0
    for a in AS.get_all_level_actors():
        if a.get_class().get_name().startswith('BP_Carro') and a.get_editor_property('Origem') == 2: x, z = AE.get(str(a.get_editor_property('Modelo')), (0, 0)); a.set_editor_property('AeroP', V(x, 0, z)); a.set_editor_property('NeoCor', [unreal.LinearColor(*c, 1) for c in NEON]); n += 1
    log('moldes', feitos, 'comprados', n, 'salvo', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()