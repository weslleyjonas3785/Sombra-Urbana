# -*- coding: utf-8 -*-
"""ROUPA DE LADRAO (dentro da Unreal, rodar.ps1 personagens/ue_6_ladrao.py -Editor): cria SKM_Ladrao (corpo inteiro que o jogador veste no Modo Roubo),
a mochila e o encaixe da mochila e do alicate (ladrao.json, lido por roubo/2_blueprints.py). Antes: 6_ladrao_texturas.py. Troca de roupa: jogador.bp, Veste."""
import json, math, os, sys, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); sys.path.insert(0, os.path.join(os.path.dirname(A), 'mapa')); import malha
E, T, ML, KM = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary, unreal.MathLibrary; V, R = unreal.Vector, unreal.Rotator
O, PG = A + '/original/Military_Male_01/', '/Game/Pessoas'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True); unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')


def importar(arq, pasta, nome, op=None):
    t = unreal.AssetImportTask(); t.filename, t.destination_path, t.destination_name = arq, pasta, nome; t.automated, t.replace_existing, t.save = True, True, False
    if op: t.options = op
    T.import_asset_tasks([t]); return [unreal.load_asset(p) for p in t.imported_object_paths]


def textura(arq, nome, normal=False):
    t = importar(O + arq, PG + '/Texturas', nome)[0]; t.set_editor_property('max_texture_size', 2048 if 'head' in nome else 1024)
    if normal: t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False); t.set_editor_property('flip_green_channel', True)
    E.save_loaded_asset(t, False); return t


def inst(nome, pai, asp, bri, cor, rel=None):
    p = PG + '/Materiais/' + nome; mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(nome, PG + '/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, E.load_asset(PG + '/Materiais/' + pai)); ML.set_material_instance_texture_parameter_value(mi, 'Cor', cor)
    if rel: ML.set_material_instance_texture_parameter_value(mi, 'Relevo', rel)
    ML.set_material_instance_scalar_parameter_value(mi, 'Aspereza', asp); ML.set_material_instance_scalar_parameter_value(mi, 'Brilho', bri); E.save_loaded_asset(mi, False); return mi


sumiu = E.load_asset('/Game/Roubo/Modelos/M_invisivel')
MT = {'sm002_body': inst('MI_ladrao_roupa', 'M_Pessoa', .48, .42, textura('lad_body_color.tga', 'T_ladrao_body'), textura('sm002_body_normal.tga', 'T_ladrao_body_normal', True)),
      'sm002_head': inst('MI_ladrao_touca', 'M_PessoaRecorte', .85, .25, textura('lad_head_color.tga', 'T_ladrao_head')),
      'sm002_equipment': inst('MI_ladrao_cinto', 'M_PessoaRecorte', .6, .35, textura('lad_equipment_color.tga', 'T_ladrao_equipment'))}
op = unreal.FbxImportUI()
for k, v in dict(automated_import_should_detect_type=False, import_mesh=True, import_as_skeletal=True, import_animations=False, import_materials=False, import_textures=False, create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH, skeleton=E.load_asset(PG + '/Modelos/SKEL_M')).items(): op.set_editor_property(k, v)
op.skeletal_mesh_import_data.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
sm = [a for a in importar(O + 'Military_Male_01.fbx', PG + '/Modelos', 'SKM_Ladrao', op) if isinstance(a, unreal.SkeletalMesh)][0]; ms = []
for m in sm.materials: m.set_editor_property('material_interface', MT.get(str(m.material_slot_name).lower(), sumiu)); ms.append(m)
sm.set_editor_property('materials', ms); SM = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
if SM.get_lod_count(sm) < 3: SM.regenerate_lod(sm, 3, True, False)
E.save_loaded_asset(sm, False); E.save_asset(PG + '/Modelos/SKEL_M', False); log('SKM_Ladrao', [str(m.material_slot_name) for m in sm.materials], sm.skeleton.get_name(), 'altura', round(sm.get_bounds().box_extent.z * 2))

# ---- mochila: almofadas de cantos redondos, em metros, centro nas costas; para fora = -y
M = malha.Malha(); s = lambda v, e: math.copysign(abs(v) ** e, v)


def almofada(c, t, m, e=.42, nu=20, nv=12):
    def p(i, j):
        u, v = 2 * math.pi * i / nu, math.pi * (j / nv - .5); return (c[0] + t[0] / 2 * s(math.cos(v), e) * s(math.cos(u), e), c[1] + t[1] / 2 * s(math.cos(v), e) * s(math.sin(u), e), c[2] + t[2] / 2 * s(math.sin(v), e))

    def n(q):
        d = [(q[k] - c[k]) / (t[k] / 2) for k in range(3)]; return malha.norm(tuple(s(d[k], 2 / e - 1) / t[k] + 1e-6 * d[k] for k in range(3)))
    for i in range(nu):
        for j in range(nv):
            q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]
            if j == 0: q = [q[0], q[2], q[3]]
            elif j == nv - 1: q = q[:3]
            f = tuple(sum(z[k] for z in q) / len(q) - c[k] for k in range(3)); M.face(q, m, malha.norm(f), None, [n(z) for z in q])


almofada((0, -.085, 0), (.31, .17, .47), 'pano'); almofada((0, -.175, -.075), (.25, .10, .25), 'pano'); almofada((0, -.165, .125), (.23, .07, .12), 'pano'); almofada((0, -.09, .225), (.30, .18, .07), 'fita', .55)
for q in (-1, 1): almofada((q * .165, -.08, -.10), (.07, .12, .22), 'pano'); almofada((q * .085, -.13, .02), (.026, .215, .43), 'fita', .3); M.caixa(q * .085, -.232, .055, .034, .012, .03, 'ferro', fundo=True)
for z in (-.13, -.05): almofada((0, -.225, z), (.24, .014, .022), 'fita', .3)
almofada((0, -.09, .27), (.10, .03, .035), 'fita', .5)


def liso(n, c, a):
    p = '/Game/Roubo/Modelos/M_' + n
    if E.does_asset_exist(p): return E.load_asset(p)
    x = T.create_asset('M_' + n, '/Game/Roubo/Modelos', unreal.Material, unreal.MaterialFactoryNew()); k = ML.create_material_expression(x, unreal.MaterialExpressionConstant3Vector, -300, 0); k.set_editor_property('constant', unreal.LinearColor(c[0], c[1], c[2], 1)); ML.connect_material_property(k, '', unreal.MaterialProperty.MP_BASE_COLOR)
    k = ML.create_material_expression(x, unreal.MaterialExpressionConstant, -300, 200); k.set_editor_property('r', a); ML.connect_material_property(k, '', unreal.MaterialProperty.MP_ROUGHNESS); ML.recompile_material(x); E.save_loaded_asset(x, False); return x


mt = {'pano': liso('mochila_pano', (.016, .017, .02), .8), 'fita': liso('mochila_fita', (.03, .031, .035), .62), 'ferro': liso('mochila_ferro', (.09, .09, .1), .4)}
malha.salvar(M, '/Game/Roubo/Modelos/SM_mochila_ladrao', lambda n: mt[n], nanite=False, colisao=False)

M = malha.Malha(); almofada((0, 0, 0), (.17, .035, .23), 'pano', .6); malha.salvar(M, '/Game/Roubo/Modelos/SM_touca', lambda n: mt[n], nanite=False, colisao=False)      # balaclava na mao

# ---- encaixes (posicao na pose parada, relativa ao osso)
an = E.load_asset('/Game/Roubo/Anim/MM_Idle_RB')


def pose(osso, an=an):
    t, b = None, osso
    while b and b != 'None':
        x = unreal.AnimationLibrary.get_bone_pose_for_frame(an, b, 0, False); t = x if t is None else KM.compose_transforms(t, x); b = str(SM.get_bone_parent(sm, b))
    return t


def encaixe(osso, d, giro, esc, m, an=an):
    b = pose(osso, an); rel = KM.make_relative_transform(unreal.Transform(b.translation + V(*d), giro, V(esc, esc, esc)), b); ro = KM.quat_rotator(rel.rotation) if isinstance(rel.rotation, unreal.Quat) else rel.rotation; log(osso, [round(v) for v in b.translation.to_tuple()])
    return dict(malha=m, pos=[round(v, 2) for v in rel.translation.to_tuple()], giro=[round(ro.roll, 2), round(ro.pitch, 2), round(ro.yaw, 2)], esc=round(esc, 3))


COSTAS, CINTO = json.loads(os.environ.get('COSTAS', '[0, -13, 0]')), json.loads(os.environ.get('CINTO', '[-19.5, -3, -6]'))      # cm: lado, frente, altura a partir do osso
al = '/Game/Modelos/alicate/SM_alicate'; b = E.load_asset(al).get_bounding_box(); t = [b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z]; log('alicate', [round(v, 1) for v in t]); g = [R(0, 90, 0), R(90, 0, 0), R(0, 0, 0)][t.index(max(t))]
MAO = json.loads(os.environ.get('MAO', '[2, 2, -36]'))      # mochila pela alca, na mao esquerda (pose A_m_furtivo de ue_4_acoes.py, POSES=bandido)
json.dump(dict(mao=encaixe('Bip01-L-Hand', MAO, R(0, 0, 90), 1.0, '/Game/Roubo/Modelos/SM_mochila_ladrao', E.load_asset(PG + '/Animacoes/A_m_furtivo')), costas=encaixe('Bip01-Spine2', COSTAS, R(0, 0, 0), 1.0, '/Game/Roubo/Modelos/SM_mochila_ladrao'), alicate=encaixe('Bip01-Pelvis', CINTO, g, 27.0 / max(t), al)), open(A + '/ladrao.json', 'w'), indent=1); log('ladrao ok')
if os.environ.get('MAPA_SAIR'): unreal.SystemLibrary.quit_editor()
