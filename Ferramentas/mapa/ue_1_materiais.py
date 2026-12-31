# -*- coding: utf-8 -*-
"""Passo 2 (dentro da Unreal): importa texturas e cria os materiais em /Game/Mapa."""
import os, sys, unreal
AQUI = os.path.dirname(os.path.abspath(__file__))
E = unreal.EditorAssetLibrary
ML = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
TX, MT = '/Game/Mapa/Texturas', '/Game/Mapa/Materiais'
MP = unreal.MaterialProperty

# ---------------------------------------------------------------- texturas
tarefas = []
for f in sorted(os.listdir(os.path.join(AQUI, 'texturas'))):
    if not f.endswith('.png'): continue
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = os.path.join(AQUI, 'texturas', f), TX, f[:-4]
    t.automated, t.replace_existing, t.save = True, True, False
    tarefas.append(t)
AT.import_asset_tasks(tarefas)
for t in tarefas:
    a = E.load_asset(TX + '/' + t.destination_name)
    assert a, t.destination_name
    if t.destination_name.endswith('_N'):
        a.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        a.set_editor_property('srgb', False)
    E.save_loaded_asset(a, False)
T = lambda n: E.load_asset(TX + '/T_' + n)


def novo(nome):
    p = MT + '/' + nome
    if E.does_asset_exist(p):
        m = E.load_asset(p)
        ML.delete_all_material_expressions(m)
        return m
    return AT.create_asset(nome, MT, unreal.Material, unreal.MaterialFactoryNew())


class G:
    """atalhos para montar o grafo de um material"""
    def __init__(s, m): s.m, s.y = m, 0
    def e(s, cls, **k):
        s.y += 130
        x = ML.create_material_expression(s.m, getattr(unreal, 'MaterialExpression' + cls), -900 + (s.y // 1300) * -350, s.y % 1300)
        for a, b in k.items(): x.set_editor_property(a, b)
        return x
    def l(s, a, b, pino='', sai=''):
        assert ML.connect_material_expressions(a, sai, b, pino), 'ligacao %s.%s -> %s.%s' % (a.get_name(), sai, b.get_name(), pino)
        return b
    def op(s, cls, a, b, **k):
        x = s.e(cls, **k)
        s.l(a, x, 'A'); s.l(b, x, 'B')
        return x
    def esc(s, n, v): return s.e('ScalarParameter', parameter_name=n, default_value=v)
    def cor(s, n, v): return s.e('VectorParameter', parameter_name=n, default_value=unreal.LinearColor(*v))
    def const(s, v): return s.e('Constant', r=v)
    def tex(s, n, t, uv, normal=False, param=True):
        k = dict(texture=t, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
        x = s.e('TextureSampleParameter2D', parameter_name=n, **k) if param else s.e('TextureSample', **k)
        s.l(uv, x, 'UVs')
        return x
    def fim(s, a, p, sai=''): assert ML.connect_material_property(a, sai, p), str(p)
    def mundo(s, escala):
        w = s.e('WorldPosition')
        c = s.l(w, s.e('ComponentMask', r=True, g=True, b=False, a=False))
        return s.op('Multiply', c, escala)
    def lerp(s, a, b, t, sa='', sb='', st=''):
        x = s.e('LinearInterpolate')
        s.l(a, x, 'A', sa); s.l(b, x, 'B', sb); s.l(t, x, 'Alpha', st)
        return x


def salvar(m):
    ML.recompile_material(m)
    E.save_loaded_asset(m, False)


# ---------------------------------------------------------------- controles do tempo (BP_Mundo muda estes numeros durante o jogo)
MPC = MT + '/MPC_Mundo'
if not E.does_asset_exist(MPC):
    c = AT.create_asset('MPC_Mundo', MT, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); l = []
    for n, v in (('Noite', 0.0), ('Chuva', 0.0), ('Vento', 1.0)): q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', v); l.append(q)
    c.set_editor_property('scalar_parameters', l); E.save_loaded_asset(c, False)
MPC = E.load_asset(MPC)


def tempo(g, n): return g.e('CollectionParameter', collection=MPC, parameter_name=n)


def conta(g, codigo, tipo, **entradas):
    x = g.e('Custom', code=codigo, output_type=getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % tipo)); ls = []
    for n in entradas: q = unreal.CustomInput(); q.set_editor_property('input_name', n); ls.append(q)
    x.set_editor_property('inputs', ls)
    for n, a in entradas.items(): g.l(a, x, n)
    return x


VENTO = 'float a=T*1.25+P.x*.0021+P.y*.0017; float r=T*4.3+P.x*.021+P.y*.017+P.z*.013; float f=V*(.55+.45*sin(a*.6)); return float3(f*(sin(a)*9+sin(r)*3.2), f*(cos(a*.83)*5+sin(r*1.31)*3.0), f*sin(r*.9)*2.2);'


def venta(g): g.fim(conta(g, VENTO, 3, P=g.e('WorldPosition'), T=g.e('Time'), V=tempo(g, 'Vento')), MP.MP_WORLD_POSITION_OFFSET)


# ---------------------------------------------------------------- mestre: UV em metros (predios) ou mundo (ruas)
def mestre(nome, no_mundo, vento=False):
    m = novo(nome)
    m.set_editor_property('two_sided', False)
    for u in ('used_with_nanite', 'used_with_instanced_static_meshes'):
        m.set_editor_property(u, True)
    g = G(m)
    esc = g.esc('Escala', 0.5)
    if no_mundo:
        uv = g.mundo(g.op('Multiply', esc, g.const(.01)))
        uv2 = g.mundo(g.const(.01 * .021))
    else:
        tc = g.e('TextureCoordinate')
        uv = g.op('Multiply', tc, esc)
        uv2 = g.op('Multiply', tc, g.const(.043))
    c = g.tex('Textura', T('parede_C'), uv)
    n = g.tex('Relevo', T('parede_N'), uv, True)
    mac = g.tex('Mancha', T('concreto_C'), uv2, param=False)
    var = g.lerp(g.const(1.0), g.op('Multiply', mac, g.const(1.75), ), g.esc('ForcaMancha', .35), '', '', '')
    cc = g.op('Multiply', g.op('Multiply', c, g.cor('Cor', (1, 1, 1, 1))), var)
    molha = tempo(g, 'Chuva')
    g.fim(g.op('Multiply', cc, g.lerp(g.const(1), g.const(.55), molha)) if no_mundo else cc, MP.MP_BASE_COLOR)
    fl = g.lerp(g.e('Constant3Vector', constant=unreal.LinearColor(0, 0, 1, 0)), n, g.esc('ForcaRelevo', 1.0))
    g.fim(fl, MP.MP_NORMAL)
    asp = g.esc('Aspereza', .85); g.fim(g.lerp(asp, g.const(.16), molha) if no_mundo else asp, MP.MP_ROUGHNESS)
    g.fim(g.esc('Metal', 0), MP.MP_METALLIC)
    jan = conta(g, 'float3 c=floor(P/310); float h=frac(sin(dot(c,float3(12.9,78.2,37.7)))*43758.5); return J*N*step(.52,h)*lerp(float3(1,.62,.28),float3(1,.86,.62),frac(h*7));', 3, P=g.e('WorldPosition'), J=g.esc('Janela', 0), N=tempo(g, 'Noite'))
    g.fim(g.op('Add', g.op('Multiply', cc, g.esc('Brilho', 0)), jan), MP.MP_EMISSIVE_COLOR)
    if vento: venta(g)
    salvar(m)
    return m


MS, MW, MF = mestre('M_Superficie', False), mestre('M_SuperficieMundo', True), mestre('M_Folhagem', False, True)

INST = {
    # nome: (mestre, textura, escala, cor, aspereza, extras)
    'telha': (MS, 'telha', .4, (1, 1, 1), .8, {}), 'concreto': (MS, 'concreto', .3, (.85, .85, .85), .9, {}), 'branco': (MS, 'parede', .4, (.92, .92, .9), .7, {}),
    'vidro': (MS, 'parede', .1, (.035, .06, .085), .08, dict(Metal=.6, ForcaRelevo=0, ForcaMancha=0, Janela=1.6)), 'porta': (MS, 'madeira', .8, (.62, .42, .28), .6, {}),
    'madeira': (MS, 'madeira', .5, (.75, .68, .6), .85, {}), 'madeira_clara': (MS, 'madeira', .5, (1.1, 1.05, 1), .8, {}),
    'ouro': (MS, 'parede', .3, (1.0, .6, .12), .24, dict(Metal=1.0, ForcaRelevo=.05, ForcaMancha=0)), 'aco': (MS, 'parede', .3, (.5, .52, .55), .3, dict(Metal=.9, ForcaRelevo=.05)),
    'chapa': (MS, 'chapa', .5, (.75, .77, .8), .5, dict(Metal=.35)), 'telhado_metal': (MS, 'chapa', .5, (.42, .45, .48), .5, dict(Metal=.4)),
    'escuro': (MS, 'concreto', .5, (.12, .12, .13), .5, {}), 'toldo': (MS, 'chapa', 1.0, (.75, .12, .08), .8, dict(ForcaRelevo=.1)), 'placa': (MS, 'parede', .3, (.06, .06, .07), .45, dict(ForcaRelevo=0)),
    'piso_loja': (MS, 'calcada', .5, (1.15, 1.12, 1.05), .35, dict(ForcaRelevo=.4)), 'luz': (MS, 'parede', .3, (1, .95, .85), .5, dict(Brilho=9)), 'luz_farol': (MS, 'parede', .3, (1, .85, .5), .5, dict(Brilho=40)),
    'marmore': (MS, 'concreto', .2, (1.25, 1.21, 1.13), .45, dict(ForcaRelevo=.3)), 'cobre': (MS, 'concreto', .3, (.28, .62, .5), .55, dict(Metal=.2)), 'tijolo': (MS, 'telha', 1.1, (.85, .7, .65), .9, dict(ForcaRelevo=.4)),
    'azul_claro': (MS, 'parede', .4, (.22, .45, .72), .6, {}), 'vermelho': (MS, 'parede', .4, (.72, .06, .05), .5, {}), 'amarelo': (MS, 'parede', .4, (.9, .55, .05), .55, {}),
    'piscina': (MS, 'parede', .3, (.05, .45, .6), .06, dict(ForcaRelevo=.2)), 'asfalto': (MS, 'asfalto', .3, (1, 1, 1), .9, {}), 'calcada': (MS, 'calcada', .25, (1, 1, 1), .85, {}),
    'cont_azul': (MS, 'chapa', 1.2, (.06, .2, .48), .55, {}), 'cont_vermelho': (MS, 'chapa', 1.2, (.6, .08, .05), .55, {}), 'cont_verde': (MS, 'chapa', 1.2, (.07, .32, .17), .55, {}), 'cont_laranja': (MS, 'chapa', 1.2, (.8, .28, .05), .55, {}), 'azul_navio': (MS, 'chapa', .3, (.05, .1, .2), .5, dict(ForcaRelevo=.1)),
    'bronze': (MS, 'parede', .3, (.62, .33, .13), .38, dict(Metal=.85, ForcaRelevo=.05)), 'parede_noite': (MS, 'parede', .35, (.17, .22, .36), .88, {}), 'parede_barro': (MS, 'parede', .35, (.6, .27, .18), .88, {}),      # iguais em roubo/3w2_interiores.py
    'tronco': (MS, 'madeira', 1.5, (.62, .55, .46), .95, {}),
    'folha': (MF, 'grama', .45, (.62, .8, .55), .9, {}), 'folha_clara': (MF, 'grama', .45, (.95, 1.05, .6), .9, {}), 'folha_pinho': (MF, 'grama', .5, (.38, .62, .5), .92, {}),
    'rua': (MW, 'asfalto', .22, (1, 1, 1), .88, dict(ForcaMancha=.5)), 'passeio': (MW, 'calcada', .25, (1, 1, 1), .85, {}), 'faixa_branca': (MW, 'concreto', .8, (1.35, 1.35, 1.32), .7, dict(ForcaMancha=.6)), 'faixa_amarela': (MW, 'concreto', .8, (1.35, .92, .18), .7, dict(ForcaMancha=.6)),
}
PAREDES = [(1, .97, .9), (.95, .84, .66), (.86, .9, .92), (.93, .72, .6), (.8, .87, .74), (.98, .92, .74)]
for i, c in enumerate(PAREDES): INST['parede_%d' % i] = (MS, 'parede', .35, tuple(v * .92 for v in c), .88, {})
INST['parede'] = INST['parede_0']
TOLDOS = dict(pizza=(.75, .1, .06), burger=(.9, .42, .04), lanche=(.85, .6, .05), roupa=(.62, .12, .45), joia=(.1, .2, .6), carro=(.1, .3, .7), bebida=(.3, .05, .35), restaurante=(.45, .08, .08), oficina=(.85, .35, .02), armas=(.16, .19, .14),
              surf=(.02, .55, .62), mar=(.04, .3, .55), farmacia=(.05, .5, .18), posto=(.8, .1, .05), hotel=(.1, .25, .4), casa=(.7, .1, .08), generico=(.15, .35, .3))
for n, c in TOLDOS.items(): INST['toldo_' + n] = (MS, 'chapa', 1.0, c, .8, dict(ForcaRelevo=.1))
for n, (pai, t, esc, cor, asp, ex) in INST.items():
    p = MT + '/MI_' + n
    mi = E.load_asset(p) if E.does_asset_exist(p) else AT.create_asset('MI_' + n, MT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, pai)
    ML.set_material_instance_texture_parameter_value(mi, 'Textura', T(t + '_C'))
    ML.set_material_instance_texture_parameter_value(mi, 'Relevo', T(t + '_N'))
    ML.set_material_instance_vector_parameter_value(mi, 'Cor', unreal.LinearColor(*cor, 1))
    for k, v in dict(Escala=esc, Aspereza=asp, **ex).items(): ML.set_material_instance_scalar_parameter_value(mi, k, v)
    ML.update_material_instance(mi)
    E.save_loaded_asset(mi, False)

# ---------------------------------------------------------------- vidro transparente das lojas
m = novo('M_VidroLoja')
m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
g = G(m)
g.fim(g.e('Constant3Vector', constant=unreal.LinearColor(.25, .4, .42, 0)), MP.MP_BASE_COLOR)
g.fim(g.const(.16), MP.MP_OPACITY); g.fim(g.const(.05), MP.MP_ROUGHNESS); g.fim(g.const(.9), MP.MP_SPECULAR)
salvar(m)

# ---------------------------------------------------------------- folha do coqueiro
m = novo('M_FolhaCoqueiro')
m.set_editor_property('two_sided', True)
m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
for u in ('used_with_nanite', 'used_with_instanced_static_meshes'): m.set_editor_property(u, True)
g = G(m)
tc = g.e('TextureCoordinate')
u, v = g.l(tc, g.e('ComponentMask', r=True, g=False)), g.l(tc, g.e('ComponentMask', r=False, g=True))
# recorta em tiras: serra ao longo do comprimento, mais funda na ponta da folha
tri = g.l(g.op('Multiply', u, g.const(26)), g.e('Frac'))
corte = g.op('Subtract', g.op('Add', tri, g.const(.62)), g.op('Multiply', v, g.const(.95)))
g.fim(corte, MP.MP_OPACITY_MASK)
g.fim(g.lerp(g.e('Constant3Vector', constant=unreal.LinearColor(.07, .15, .025, 0)), g.e('Constant3Vector', constant=unreal.LinearColor(.16, .25, .05, 0)), u), MP.MP_BASE_COLOR)
g.fim(g.e('Constant3Vector', constant=unreal.LinearColor(.1, .16, .02, 0)), MP.MP_SUBSURFACE_COLOR)
g.fim(g.const(.55), MP.MP_ROUGHNESS)
venta(g)
salvar(m)

# ---------------------------------------------------------------- terreno: cor do vertice = pesos (grama, areia, rocha, concreto)
m = novo('M_Terreno')
m.set_editor_property('used_with_nanite', True)
g = G(m)
vc = g.e('VertexColor')
tam = dict(grama=.16, areia=.2, rocha=.07, concreto=.12)
cam = {}
for n, s in tam.items():
    uv = g.mundo(g.const(.01 * s))
    cam[n] = (g.tex('', T(n + '_C'), uv, param=False), g.tex('', T(n + '_N'), uv, True, param=False))
longe = g.tex('', T('grama_C'), g.mundo(g.const(.01 * .012)), param=False)
gr = g.op('Multiply', cam['grama'][0], g.lerp(g.const(.75), g.const(3.2), longe, '', '', 'G'))
soma = [('areia', 'G'), ('rocha', 'B'), ('concreto', 'A')]
c, n = gr, cam['grama'][1]
mancha = g.op('Multiply', g.op('Subtract', cam['rocha'][0], g.const(.25)), g.const(.8))
mancha = g.l(mancha, g.e('ComponentMask', r=True, g=False))
for k, ch in soma:
    w = g.op('Add', g.op('Multiply', g.l(vc, g.e('Saturate'), '', ch), g.const(1.35)), g.op('Subtract', mancha, g.const(.17)))
    a = g.l(g.op('Multiply', w, g.l(g.op('Multiply', g.l(vc, g.e('Saturate'), '', ch), g.const(8)), g.e('Saturate'))), g.e('Saturate'))
    c, n = g.lerp(c, cam[k][0], a), g.lerp(n, cam[k][1], a)
# molhado perto do nivel do mar
z = g.l(g.e('WorldPosition'), g.e('ComponentMask', r=False, g=False, b=True))
seco = g.l(g.op('Divide', g.op('Subtract', z, g.const(10)), g.const(90)), g.e('Saturate'))
g.fim(g.op('Multiply', c, g.lerp(g.const(.55), g.const(1), seco)), MP.MP_BASE_COLOR)
g.fim(n, MP.MP_NORMAL)
g.fim(g.lerp(g.const(.35), g.const(.92), seco), MP.MP_ROUGHNESS)
salvar(m)

# ---------------------------------------------------------------- mar
m = novo('M_Mar')
m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
g = G(m)
ns = []
for esc, vx, vy in ((1 / 1900., .012, .007), (1 / 760., -.017, .013), (1 / 9000., .003, -.004)):
    pan = g.e('Panner', speed_x=vx, speed_y=vy)
    g.l(g.mundo(g.const(esc)), pan, 'Coordinate')
    ns.append(g.tex('', T('ondas_N'), pan, True, param=False))
s = g.op('Add', g.op('Add', ns[0], ns[1]), ns[2])
nn = g.l(g.op('Multiply', s, g.e('Constant3Vector', constant=unreal.LinearColor(.22, .22, 1, 0))), g.e('Normalize'))
g.fim(nn, MP.MP_NORMAL)
g.fim(g.e('Constant3Vector', constant=unreal.LinearColor(0, 0, 0, 0)), MP.MP_BASE_COLOR)
g.fim(g.const(.07), MP.MP_ROUGHNESS)
g.fim(g.const(.35), MP.MP_SPECULAR)
g.fim(g.const(0.0), MP.MP_OPACITY)
# delete_all_material_expressions nao apaga este no: tira o antigo, senao o material nao compila
velhos = [x for x in unreal.ObjectIterator(unreal.MaterialExpressionSingleLayerWaterMaterialOutput) if x.get_path_name().startswith(m.get_path_name() + ':')]
for x in velhos: ML.delete_material_expression(m, x)
unreal.log('MAPA nos de agua antigos: %d' % len(velhos))
ag = g.e('SingleLayerWaterMaterialOutput')
nomes = [str(x) for x in ML.get_material_expression_input_names(ag)]
unreal.log('MAPA entradas da agua: %s' % nomes)
val = dict(scattering=(.00006, .00032, .00042), absorption=(.0042, .00085, .00048), phase=.2, behind=1.0)
for nome in nomes:
    for k, v in val.items():
        if k in nome.lower().replace(' ', ''):
            g.l(g.e('Constant3Vector', constant=unreal.LinearColor(*v, 0)) if isinstance(v, tuple) else g.const(v), ag, nome)
salvar(m)
unreal.log('MAPA materiais ok')


# ---------------------------------------------------------------- efeitos: fogo, fumaca, explosao (folhas de quadros) e riscos de chuva
FX = '/Game/Roubo/Fx'


def quadros(nome, tex_, n, soma, ritmo, cor):
    p = FX + '/' + nome
    m = E.load_asset(p) if E.does_asset_exist(p) else AT.create_asset(nome, FX, unreal.Material, unreal.MaterialFactoryNew())
    ML.delete_all_material_expressions(m); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('two_sided', True)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE if soma else unreal.BlendMode.BLEND_TRANSLUCENT)
    g = G(m); d = lambda n_, i, v: g.e('ScalarParameter', parameter_name=n_, default_value=v, use_custom_primitive_data=True, primitive_data_index=i)
    op, fase = d('Opaco', 0, 1.0), d('Quadro', 1, 0.0)
    uv = conta(g, 'float q=floor(frac(F+T*R)*%d.0); return (U+float2(fmod(q,%d.0),floor(q/%d.0)))/%d.0;' % (n * n, n, n, n), 2, U=g.e('TextureCoordinate'), F=fase, T=g.e('Time'), R=g.const(ritmo))
    x = g.tex('', E.load_asset(FX + '/' + tex_), uv, param=False); c = g.e('Constant3Vector', constant=unreal.LinearColor(*cor, 0))
    claro = g.lerp(g.const(1), g.const(.12), tempo(g, 'Noite')) if not soma else g.const(1)
    g.fim(g.op('Multiply', g.op('Multiply', g.op('Multiply', x, c), claro), op if soma else g.const(1)), MP.MP_EMISSIVE_COLOR)
    if not soma:
        a = g.e('Multiply'); g.l(x, a, 'A', 'A'); g.l(op, a, 'B'); g.fim(a, MP.MP_OPACITY)
    salvar(m)


quadros('M_Fumaca', 'T_Smoke_SubUV', 8, False, .5, (.05, .05, .05)); quadros('M_Vapor', 'T_Smoke_SubUV', 8, False, .5, (.35, .35, .36))
quadros('M_Fogo', 'T_Fire_SubUV', 6, True, .9, (9, 5, 2)); quadros('M_Explosao', 'T_Explosion_SubUV', 6, True, 0.0, (22, 13, 6))
p = FX + '/M_Chuva'; m = E.load_asset(p) if E.does_asset_exist(p) else AT.create_asset('M_Chuva', FX, unreal.Material, unreal.MaterialFactoryNew())
ML.delete_all_material_expressions(m); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True); g = G(m)
r = conta(g, 'float2 q=float2(U.x*150,U.y*3.2-T*2.6); float c=floor(q.x); float h=frac(sin(c*127.1)*43758.5); float y=frac(q.y*(.7+h*.6)+h*9); float l=smoothstep(.5,.1,abs(frac(q.x)-.5)*2.2); return l*step(.35,frac(h*13))*smoothstep(.0,.12,y)*smoothstep(.34,.12,y);', 1, U=g.e('TextureCoordinate'), T=g.e('Time'))
g.fim(g.op('Multiply', g.e('Constant3Vector', constant=unreal.LinearColor(.62, .7, .8, 0)), g.lerp(g.const(1), g.const(.16), tempo(g, 'Noite'))), MP.MP_EMISSIVE_COLOR); g.fim(g.op('Multiply', g.op('Multiply', r, g.const(.42)), tempo(g, 'Chuva')), MP.MP_OPACITY); salvar(m)
m = novo('M_Queimado'); [m.set_editor_property(u, True) for u in ('used_with_nanite', 'used_with_instanced_static_meshes')]; g = G(m); g.fim(g.e('Constant3Vector', constant=unreal.LinearColor(.006, .005, .005, 0)), MP.MP_BASE_COLOR); g.fim(g.const(.95), MP.MP_ROUGHNESS); salvar(m)
unreal.log('MAPA efeitos ok')

if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
