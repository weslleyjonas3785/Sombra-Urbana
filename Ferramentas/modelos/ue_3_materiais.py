# -*- coding: utf-8 -*-
"""MODELOS 3 (dentro da Unreal, rodar.ps1 modelos/ue_3_materiais.py): refaz os materiais dos modelos importados a partir do proprio .glb.
Materiais-mae em /Game/Modelos/Base (M_Modelo, M_ModeloVidro). PINTURA diz qual parte de cada carro e a lataria; CORES sao as tintas (MI_<carro>_<cor>)."""
import glob, json, os, re, struct, time, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); P = '/Game/Modelos'; BS = P + '/Base'
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); LC = unreal.LinearColor
t0 = time.time(); log = lambda *a: unreal.log('MAPA %5.1fs ' % (time.time() - t0) + ' '.join(map(str, a)))
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
PINTURA = dict(sedan2010=['solar_body'], sedan83=['body'], sedan80s=['Bodycolor'], japones86=['Bodycolor'], mazda3=['Clearcoat'], jipe_g=['Material_001'], picape_jp=['body', 'doorshut'], picape78=['Bodycolour'], van=['Carrosserie'], ranger=['Scene_-_Root'],
               luxo_laranja=['Material_217'], luxo_azul=['COLORR8'], luxo_jdm=['Gallo99_Bodymat'])
CORES = dict(branco=(.75, .75, .73), preto=(.012, .012, .014), prata=(.32, .34, .36), vermelho=(.38, .012, .012), azul=(.015, .06, .3), grafite=(.06, .065, .07), verde=(.02, .13, .06), bege=(.42, .35, .24), laranja=(.6, .16, .015), vinho=(.12, .008, .02))


def tex(nome, origem, comp, srgb):
    p = BS + '/' + nome
    t = E.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(origem, p)
    t.set_editor_property('compression_settings', comp); t.set_editor_property('srgb', srgb); E.save_loaded_asset(t, False); return t


TC = unreal.TextureCompressionSettings; ST = unreal.MaterialSamplerType; MP = unreal.MaterialProperty
rel0 = E.load_asset('/Engine/EngineMaterials/BaseFlattenNormalMap') or E.load_asset('/Engine/EngineMaterials/FlatNormal'); assert rel0
bc = tex('T_Branco', '/Engine/EngineResources/WhiteSquareTexture', TC.TC_DEFAULT, True); mr = tex('T_BrancoMascara', '/Engine/EngineResources/WhiteSquareTexture', TC.TC_MASKS, False)


def mae(nome, vidro):
    p = BS + '/' + nome
    if E.does_asset_exist(p): return E.load_asset(p)
    m = AT.create_asset(nome, BS, unreal.Material, unreal.MaterialFactoryNew())
    def ex(c, x, y, **k):
        e = ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + c), x, y); [e.set_editor_property(a, b) for a, b in k.items()]; return e
    def par(n, t, st, y): return ex('TextureSampleParameter2D', -900, y, parameter_name=n, texture=t, sampler_type=st)
    lig = lambda a, o, b, i: ML.connect_material_expressions(a, o, b, i)
    t, cor = par('Cor', bc, ST.SAMPLERTYPE_COLOR, 0), ex('VectorParameter', -900, 250, parameter_name='Tinta', default_value=LC(1, 1, 1, 1))
    u = ex('Multiply', -500, 0); lig(t, 'RGB', u, 'A'); lig(cor, '', u, 'B'); ML.connect_material_property(u, '', MP.MP_BASE_COLOR)
    o = par('Aspecto', mr, ST.SAMPLERTYPE_MASKS, 450)
    for n, ch, pr, d, y in (('Aspereza', 'G', MP.MP_ROUGHNESS, .6, 450), ('Metal', 'B', MP.MP_METALLIC, 0.0, 600)):
        s, w = ex('ScalarParameter', -700, y + 90, parameter_name=n, default_value=d), ex('Multiply', -500, y); lig(o, ch, w, 'A'); lig(s, '', w, 'B'); ML.connect_material_property(w, '', pr)
    n = par('Relevo', rel0, ST.SAMPLERTYPE_NORMAL, 800); ML.connect_material_property(n, 'RGB', MP.MP_NORMAL)
    em, z = ex('VectorParameter', -900, 1050, parameter_name='Brilho', default_value=LC(0, 0, 0, 0)), ex('Multiply', -500, 1050); lig(em, '', z, 'A'); lig(t, 'RGB', z, 'B'); ML.connect_material_property(z, '', MP.MP_EMISSIVE_COLOR)
    m.set_editor_property('two_sided', True); m.set_editor_property('used_with_instanced_static_meshes', True)
    if vidro:
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        a = ex('ScalarParameter', -500, 300, parameter_name='Opaco', default_value=.45); ML.connect_material_property(a, '', MP.MP_OPACITY)
    ML.recompile_material(m); E.save_loaded_asset(m, False); return m


M, MV = mae('M_Modelo', False), mae('M_ModeloVidro', True)
norma = lambda s: re.sub(r'[^A-Za-z0-9\-]', '_', s)
sem = []; so = [x for x in os.environ.get('MODELOS_SO', '').split(',') if x]
for f in sorted(glob.glob(A + '/pronto/*.glb')):
    n = os.path.basename(f)[:-4]
    if so and n.replace('_roda', '') not in so: continue
    b = open(f, 'rb').read(); g = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    pasta = P + '/' + n; arq = {a.split('/')[-1].split('.')[0]: a.split('.')[0] for a in E.list_assets(pasta, True)}; sm = E.load_asset(pasta + '/SM_' + n)
    if not sm: sem.append(n); continue
    mats = {norma(m.get('name', 'material')): m for m in g.get('materials', [])}
    def tx(d, tipo):
        if not d: return None
        i = d['index']; t = None
        for c in ('%s_texture_%d' % (n, i), '%s_texture_%d' % (n, g['textures'][i].get('source', i)), norma(g['images'][g['textures'][i].get('source', i)].get('name', '?'))):
            if c in arq: t = E.load_asset(arq[c]); break
        if not t: return None
        q = dict(cor=(TC.TC_DEFAULT, True), rel=(TC.TC_NORMALMAP, False), asp=(TC.TC_MASKS, False))[tipo]
        if t.get_editor_property('compression_settings') != q[0] or t.get_editor_property('srgb') != q[1]: t.set_editor_property('compression_settings', q[0]); t.set_editor_property('srgb', q[1]); E.save_loaded_asset(t, False)
        return t
    novos = []; r = []
    for i, s in enumerate(sm.static_materials):
        nome = norma(str(s.material_slot_name)); d = mats.get(nome) or next((v for k, v in mats.items() if k.startswith(nome) or nome.startswith(k)), None)
        if d is None: sem.append(n + ':' + nome); d = {}
        pb = d.get('pbrMetallicRoughness', {}); fc = pb.get('baseColorFactor', [1, 1, 1, 1]); t = tx(pb.get('baseColorTexture'), 'cor')
        vid = d.get('alphaMode') == 'BLEND' and (fc[3] < .97 or 'lass' in nome or 'itre' in nome or 'indow' in nome) and 'mp5' not in n
        q = pasta + '/MI_%s_%s' % (n, nome); mi = E.load_asset(q) if E.does_asset_exist(q) else AT.create_asset(q.split('/')[-1], pasta, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(mi, MV if vid else M); lat = nome in PINTURA.get(n, []); poli = n.startswith('pol_') and 'roda' not in n
        ML.set_material_instance_vector_parameter_value(mi, 'Tinta', LC(fc[0], fc[1], fc[2], 1))
        ML.set_material_instance_scalar_parameter_value(mi, 'Aspereza', .28 if lat else .12 if vid else min(1, max(.2, pb.get('roughnessFactor', 1.0 if pb.get('metallicRoughnessTexture') else .55))))
        ML.set_material_instance_scalar_parameter_value(mi, 'Metal', .15 if lat else 0.0 if (vid or n not in ('ak47', 'escopeta2', 'mp5', 'cofre', 'alicate', 'pulseira', 'colar', 'furadeira', 'lockpick') and not pb.get('metallicRoughnessTexture')) else pb.get('metallicFactor', 1.0 if pb.get('metallicRoughnessTexture') else 0.0))
        if vid: ML.set_material_instance_scalar_parameter_value(mi, 'Opaco', max(.38, min(.8, fc[3])))
        for k, v in (('Cor', t), ('Relevo', tx(d.get('normalTexture'), 'rel')), ('Aspecto', tx(pb.get('metallicRoughnessTexture'), 'asp'))):
            if v: ML.set_material_instance_texture_parameter_value(mi, k, v)
        if 'Police_Glass' in nome: ML.set_material_instance_parent(mi, M); ML.set_material_instance_vector_parameter_value(mi, 'Brilho', LC(6 if 'Red' in nome else 0, 0, 8 if 'Blue' in nome else 0, 1))
        ML.update_material_instance(mi); E.save_loaded_asset(mi, False); novos.append(mi); r.append('%s%s%s' % (nome, '+T' if t else '', '(vidro)' if vid else ''))
        if lat and n != 'ranger':
            for c, v in CORES.items():
                q = P + '/Base/Tintas/MI_%s_%s_%s' % (n, nome, c); mc = E.load_asset(q) if E.does_asset_exist(q) else AT.create_asset(q.split('/')[-1], P + '/Base/Tintas', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
                ML.set_material_instance_parent(mc, mi); ML.set_material_instance_vector_parameter_value(mc, 'Tinta', LC(*v, 1)); ML.update_material_instance(mc); E.save_loaded_asset(mc, False)
    for i, mi in enumerate(novos): sm.set_material(i, mi)
    E.save_loaded_asset(sm, False); log(n, ' '.join(r)[:200])
log('sem achar', sem); log('materiais ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
