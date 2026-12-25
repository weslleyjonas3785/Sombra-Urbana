# -*- coding: utf-8 -*-
"""PERSONAGENS 1 (dentro da Unreal, commandlet serve): importa os personagens Rocketbox (MIT, Microsoft) e as animacoes.
Origem: Ferramentas/personagens/original. Destino: /Game/Pessoas/{Modelos,Texturas,Materiais,Animacoes}.
Variavel PESSOAS_SO=Nome1,Nome2 refaz so alguns; PESSOAS_SO=anim refaz so as animacoes."""
import os, glob, time, unreal
AQUI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
ORI, PG = AQUI + '/original', '/Game/Pessoas'
E, T = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools()
ML = unreal.MaterialEditingLibrary
t0 = time.time()
log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(str(x) for x in a))
so = [s for s in os.environ.get('PESSOAS_SO', '').split(',') if s]
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')


def importar(arq, pasta, nome, op=None):
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = arq, pasta, nome
    t.automated, t.replace_existing, t.save = True, True, False
    if op: t.options = op
    T.import_asset_tasks([t])
    return [unreal.load_asset(p) for p in t.imported_object_paths]


# ------------------------------------------------ material mestre
def mestre(nome, mascara):
    p = PG + '/Materiais/' + nome
    if E.does_asset_exist(p): return E.load_asset(p)
    m = T.create_asset(nome, PG + '/Materiais', unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('used_with_skeletal_mesh', True)
    c = ML.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 0)
    c.set_editor_property('parameter_name', 'Cor')
    ML.connect_material_property(c, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    if mascara:
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
        m.set_editor_property('two_sided', True)
        m.set_editor_property('opacity_mask_clip_value', .4)
        ML.connect_material_property(c, 'A', unreal.MaterialProperty.MP_OPACITY_MASK)
    else:
        n = ML.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 300)
        n.set_editor_property('parameter_name', 'Relevo')
        n.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        n.set_editor_property('texture', unreal.load_asset('/Engine/EngineMaterials/DefaultNormal'))
        ML.connect_material_property(n, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    r = ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 600)
    r.set_editor_property('parameter_name', 'Aspereza'); r.set_editor_property('default_value', .72)
    ML.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    e = ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 700)
    e.set_editor_property('parameter_name', 'Brilho'); e.set_editor_property('default_value', .3)
    ML.connect_material_property(e, '', unreal.MaterialProperty.MP_SPECULAR)
    ML.recompile_material(m)
    E.save_loaded_asset(m, False)
    return m


solido, cabelo = mestre('M_Pessoa', False), mestre('M_PessoaRecorte', True)


def textura(arq):
    nome = 'T_' + os.path.basename(arq)[:-4]
    t = importar(arq, PG + '/Texturas', nome)[0]
    t.set_editor_property('max_texture_size', 1024)
    if '_normal' in nome:
        t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property('srgb', False)
        t.set_editor_property('flip_green_channel', True)
    E.save_loaded_asset(t, False)
    return t


esq = {}
for g in 'MF':
    p = PG + '/Modelos/SKEL_' + g
    esq[g] = E.load_asset(p) if E.does_asset_exist(p) else None

for d in sorted(glob.glob(ORI + '/*/*.fbx')):
    d = d.replace('\\', '/')
    nome = os.path.basename(d)[:-4]
    if '/anim/' in d or (so and nome not in so): continue
    g = 'F' if 'Female' in nome else 'M'
    op = unreal.FbxImportUI()
    for k, v in dict(automated_import_should_detect_type=False, import_mesh=True, import_as_skeletal=True, import_animations=False, import_materials=False, import_textures=False, create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH, skeleton=esq[g]).items(): op.set_editor_property(k, v)
    sk = op.skeletal_mesh_import_data
    sk.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    r = [a for a in importar(d, PG + '/Modelos', 'SKM_' + nome, op) if isinstance(a, unreal.SkeletalMesh)]
    if not r: unreal.log_error('MAPA nao importou ' + nome); continue
    sm = r[0]
    if esq[g] is None:
        s = sm.skeleton
        E.rename_loaded_asset(s, PG + '/Modelos/SKEL_' + g)
        esq[g] = sm.skeleton
    tex = {}
    novos = []
    for m in sm.materials:
        slot = str(m.material_slot_name).lower()
        cands = [a.replace('\\', '/') for a in glob.glob(os.path.dirname(d) + '/*_color*.tga')]
        # nomes fora do padrao no pacote original (letra no meio, erro de digitacao)
        chave = slot.replace('_a_', '_').replace('equpiment', 'equipment')
        cor = next((a for a in cands if os.path.basename(a).lower().startswith(chave + '_')), None)
        if not cor: unreal.log_error('MAPA %s: sem textura para %s' % (nome, slot))
        else:
            rec = 'opacity' in slot
            mi = T.create_asset('MI_' + slot, PG + '/Materiais', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()) if not E.does_asset_exist(PG + '/Materiais/MI_' + slot) else E.load_asset(PG + '/Materiais/MI_' + slot)
            ML.set_material_instance_parent(mi, cabelo if rec else solido)
            ML.set_material_instance_texture_parameter_value(mi, 'Cor', textura(cor))
            nm = os.path.dirname(d) + '/' + slot + '_normal.tga'
            if not rec and os.path.exists(nm): ML.set_material_instance_texture_parameter_value(mi, 'Relevo', textura(nm))
            E.save_loaded_asset(mi, False)
            m.set_editor_property('material_interface', mi)
        novos.append(m)
    sm.set_editor_property('materials', novos)
    E.save_loaded_asset(sm, False)
    b = sm.get_bounds()
    log(nome, [str(m.material_slot_name) for m in sm.materials], 'altura %.0f' % (b.box_extent.z * 2), 'verts', unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).get_num_verts(sm, 0))
for g in 'MF': E.save_loaded_asset(esq[g], False)

if not so or 'anim' in so:
    AL = unreal.AnimationLibrary
    for d in sorted(glob.glob(ORI + '/anim/*.fbx')):
        nome = os.path.basename(d)[:-4]
        if E.does_asset_exist(PG + '/Animacoes/A_' + nome) and not os.environ.get('ANIM_TUDO'): continue      # ja importada e ajustada
        op = unreal.FbxImportUI()
        for k, v in dict(automated_import_should_detect_type=False, import_mesh=False, import_as_skeletal=True, import_animations=True, import_materials=False, import_textures=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION, skeleton=esq[nome[0].upper()]).items(): op.set_editor_property(k, v)
        r = [a for a in importar(d.replace('\\', '/'), PG + '/Animacoes', 'A_' + nome, op) if isinstance(a, unreal.AnimSequence)]
        if not r: unreal.log_error('MAPA nao importou ' + nome); continue
        a = r[0]
        n, tt = AL.get_num_frames(a), a.get_play_length()
        E.save_loaded_asset(a, False)
        f = lambda b, k: AL.get_bone_pose_for_frame(a, b, k, False).translation
        c, e, q = f('Bip01', 0), f('Bip01', n - 1), f('Bip01_Pelvis', 0)
        log('%-28s %5.2fs quadros %4d  raiz (%.0f %.0f %.0f) -> (%.0f %.0f %.0f)  quadril (%.0f %.0f %.0f)' % (nome, tt, n, c.x, c.y, c.z, e.x, e.y, e.z, q.x, q.y, q.z))
log('pessoas ok')
