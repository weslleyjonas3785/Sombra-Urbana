# -*- coding: utf-8 -*-
"""MAPA 8 (rodar.ps1 mapa/ue_8_ceu.py -Editor): cupula de nuvens que andam com o vento, e estrelas de noite. Texturas da propria Unreal (EngineSky).
Fica no componente Nuvens de BP_Mundo e segue a camera. No tempo bom as nuvens sao as volumetricas do nivel (VolumetricCloud); esta cupula fecha o ceu na chuva e poe as estrelas."""
import os, traceback, unreal
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; FX = '/Game/Roubo/Fx'; COBRE = .46
ST = unreal.MaterialSamplerType
def amostra(q):
    c, s = str(q.get_editor_property('compression_settings')), q.get_editor_property('srgb')
    if 'GRAY' in c: return ST.SAMPLERTYPE_GRAYSCALE if s else ST.SAMPLERTYPE_LINEAR_GRAYSCALE
    if 'MASKS' in c: return ST.SAMPLERTYPE_MASKS
    return ST.SAMPLERTYPE_COLOR if s else ST.SAMPLERTYPE_LINEAR_COLOR


log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game', '/Engine/EngineSky'], True)
try:
    p = FX + '/M_Nuvens'; m = E.load_asset(p) if E.does_asset_exist(p) else AT.create_asset('M_Nuvens', FX, unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m)
    for k, v in dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True, use_translucency_vertex_fog=False).items():
        try: m.set_editor_property(k, v)
        except Exception as x: log('sem', k)
    y = [0]

    def e(cls, **k):
        y[0] += 130; x = ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + cls), -700, y[0])
        for a, b in k.items(): x.set_editor_property(a, b)
        return x

    def conta(cod, tipo, **en):
        x = e('Custom', code=cod, output_type=getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % tipo)); ls = []
        for n in en: q = unreal.CustomInput(); q.set_editor_property('input_name', n); ls.append(q)
        x.set_editor_property('inputs', ls)
        for n, a in en.items(): assert ML.connect_material_expressions(a, '', x, n), n
        return x
    MPC = E.load_asset('/Game/Mapa/Materiais/MPC_Mundo'); mp = lambda n: e('CollectionParameter', collection=MPC, parameter_name=n)
    nu, es = E.load_asset('/Engine/EngineSky/T_Sky_Clouds_M'), E.load_asset('/Engine/EngineSky/T_Sky_Stars'); tn, te = (e('TextureObject', texture=q, sampler_type=amostra(q)) for q in (nu, es))
    BASE = '''float3 d=normalize(W-C); float h=saturate(d.z); float2 u=d.xy/(h+0.16);
float a=Tn.SampleLevel(TnSampler,u*0.085+T*float2(0.0011,0.0004),0).r; float b=Tn.SampleLevel(TnSampler,u*0.19+T*float2(0.0019,-0.0006)+0.37,0).r; float c=Tn.SampleLevel(TnSampler,u*0.41-T*float2(0.0013,0.0011),0).r;
float s=a*0.6+b*0.28+c*0.2; float cob=lerp(%.2f,1.25,saturate(R)); float o=saturate(R*1.4)*smoothstep(1.02-cob,1.38-cob,s)*smoothstep(0.0,0.14,d.z);''' % COBRE
    ent = dict(W=e('WorldPosition'), C=e('CameraPositionWS'), T=e('Time'), R=mp('Chuva'), N=mp('Noite'), Tn=tn, Te=te)
    cor = conta(BASE + '''float som=saturate(1.15-0.55*s*o); float3 dia=lerp(float3(0.62,0.68,0.78),float3(1.15,1.13,1.1),som); dia=lerp(dia,float3(0.3,0.33,0.38)*(0.75+0.5*som),saturate(R)); float3 nt=float3(0.018,0.024,0.04)*(0.6+som);
float3 f=lerp(dia*1.4,nt,N); float3 z=Te.SampleLevel(TeSampler,u*0.9,0).rgb; float br=pow(saturate(z.r),3)*N*(1-o)*2.2; return f*o/(max(o,0.001))*step(0.001,o)*saturate(o*50)+br*float3(0.8,0.9,1.0);''', 3, **ent)
    opa = conta(BASE + 'float br=pow(saturate(Te.SampleLevel(TeSampler,u*0.9,0).r),3)*N*(1-o)*saturate(d.z*4); return saturate(max(o*0.94,br))+N*0.0;', 1, **ent)
    ML.connect_material_property(cor, '', MP.MP_EMISSIVE_COLOR); ML.connect_material_property(opa, '', MP.MP_OPACITY); ML.recompile_material(m); E.save_loaded_asset(m, False); s = ML.get_statistics(m); log('ceu ok', s.num_pixel_shader_instructions, nu.get_editor_property('compression_settings'), nu.get_editor_property('srgb'), es.get_editor_property('srgb'))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()