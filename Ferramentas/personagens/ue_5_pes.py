# -*- coding: utf-8 -*-
"""PES 5 (rodar.ps1 personagens/ue_5_pes.py -Editor): pes no chao e joelho que dobra na calcada.
Copia o controle de pes da Unreal (CR_Mannequin_FootIK), troca para os ossos Bip01 e liga nas animacoes do jogador e da policia."""
import os, unreal
E = unreal.EditorAssetLibrary; R = '/Game/Roubo/Anim/CR_Pes_RB'; D = lambda *a: unreal.log('MAPA ' + ' '.join(str(x) for x in a))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
if E.does_asset_exist(R): E.delete_asset(R)
cr = E.duplicate_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK', R)
sk = [E.load_asset(a.split('.')[0]) for a in E.list_assets('/Game/Pessoas', True) if '/ABP_' not in a]; sk = [a for a in sk if isinstance(a, unreal.Skeleton)]; D('esqueletos', [a.get_path_name() for a in sk])
h = cr.hierarchy; hc = h.get_controller(); BONE = unreal.RigElementType.BONE; K = lambda n: unreal.RigElementKey(type=BONE, name=n)
hc.import_bones(sk[0], 'None', False, False, False, False)
nomes = [str(k.name) for k in h.get_all_keys() if k.type == BONE]; D('ossos', len(nomes), [n for n in nomes if 'Bip01' in n and any(p in n for p in ('Foot', 'Calf', 'Thigh', 'Pelvis', 'Spine'))])
for n in nomes: 
    if n.startswith('Bip01') and any(p in n for p in ('Foot', 'Calf', 'Thigh', 'Pelvis')): D(n, h.get_global_transform(K(n), True).translation)
# os ossos ik_foot_l, ik_foot_r e root do boneco padrao ficam so como apoio de conta; o resto do controle nao muda
troca = {'pelvis': 'Bip01-Pelvis', 'foot_l': 'Bip01-L-Foot', 'foot_r': 'Bip01-R-Foot'}
c = [x for x in [cr.get_controller_by_name('RigVMModel') if hasattr(cr, 'get_controller_by_name') else None, cr.get_controller()] if x][0]; g = c.get_graph()
def pinos(p):
    yield p
    for q in p.get_sub_pins(): yield from pinos(q)
n1 = 0
for n in g.get_nodes():
    for p in n.get_pins():
        for q in pinos(p):
            v = q.get_default_value().strip('"')
            if not q.get_sub_pins() and v in troca: n1 += 1; D('troca', q.get_pin_path(), v, c.set_pin_default_value(q.get_pin_path(), troca[v]))
D('trocas', n1)
# inicio do controle: poe os ossos de apoio onde a animacao deixou os pes
b = g.find_node('RigUnit_BeginExecution'); saida = [p for p in b.get_pins() if p.get_name().startswith('Execut')][0]; alvo = saida.get_linked_target_pins()[0].get_pin_path(); D('primeiro', saida.get_pin_path(), alvo); ant = saida.get_pin_path(); c.break_link(ant, alvo)
for a, o in (('ik_foot_l', 'Bip01-L-Foot'), ('ik_foot_r', 'Bip01-R-Foot')):
    x = c.add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_GetTransform', 'Execute', unreal.Vector2D(-900, 0), 'Le_' + a); y = c.add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_SetTransform', 'Execute', unreal.Vector2D(-600, 0), 'Poe_' + a)
    c.set_pin_default_value('Le_%s.Item' % a, '(Type=Bone,Name="%s")' % o); c.set_pin_default_value('Poe_%s.Item' % a, '(Type=Bone,Name="%s")' % a)
    ex = [p.get_name() for p in y.get_pins() if p.get_name().startswith('Execut')][0]; D(a, c.add_link('Le_%s.Transform' % a, 'Poe_%s.Value' % a), c.add_link(ant, 'Poe_%s.%s' % (a, ex))); ant = 'Poe_%s.%s' % (a, ex)
D('fim da entrada', c.add_link(ant, alvo))
p = [q for q in g.get_nodes() if q.get_name() == 'PBIK'][0]
D('coluna', c.set_pin_default_value('PBIK.BoneSettings', '((Bone="Bip01-Spine",RotationStiffness=1.0,PositionStiffness=1.0))'), g.find_pin('PBIK.Effectors').get_default_value()[:600])
unreal.BlueprintEditorLibrary.compile_blueprint(cr) if hasattr(unreal, 'BlueprintEditorLibrary') else None
try: cr.recompile_vm()
except Exception as e: D('vm', e)
E.save_loaded_asset(cr, False); cls = E.load_blueprint_class(R); D('classe', cls)
for ab in ('/Game/Roubo/Anim/ABP_Unarmed_RB', '/Game/Roubo/Anim/ABP_TP_Pistol_RB', '/Game/Roubo/Anim/ABP_TP_Rifle_RB'):
    bp = E.load_asset(ab); ok = 0
    for i in range(12):
        for gr in ('AnimGraph',):
            o = unreal.find_object(None, '%s:%s.AnimGraphNode_ControlRig_%d' % (bp.get_path_name(), gr, i))
            if o:
                nd = o.get_editor_property('node'); rf = nd.get_editor_property('control_rig_asset_reference'); D(ab, i, rf.export_text())
                rf.import_text('(BlueprintRigClass="%s")' % cls.get_path_name()); nd.set_editor_property('control_rig_asset_reference', rf); o.set_editor_property('node', nd); ok += 1; D('ficou', o.get_editor_property('node').get_editor_property('control_rig_asset_reference').export_text())
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp, False); D(ab, 'nos de pe', ok)
D('pes ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()