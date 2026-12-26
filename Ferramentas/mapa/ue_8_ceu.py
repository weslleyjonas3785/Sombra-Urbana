# -*- coding: utf-8 -*-
"""MAPA 8 (rodar.ps1 mapa/ue_8_ceu.py -Editor): cupula de nuvens que andam com o vento, e estrelas de noite. Texturas da propria Unreal (EngineSky).
Fica no componente Nuvens de BP_Mundo e segue a camera. No tempo bom as nuvens sao as volumetricas do nivel (VolumetricCloud); esta cupula fecha o ceu na chuva e poe as estrelas."""
import os, traceback, unreal
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; FX = '/Game/Roubo/Fx'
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
    MPC = E.load_asset('/Game/Mapa/Materiais/MPC_Mundo'); ls = list(MPC.get_editor_property('scalar_parameters'))
    if not any(str(q.get_editor_property('parameter_name')) == 'Nublado' for q in ls): q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', 'Nublado'); q.set_editor_property('default_value', 0.0); MPC.set_editor_property('scalar_parameters', ls + [q]); E.save_loaded_asset(MPC, False)
    mp = lambda n: e('CollectionParameter', collection=MPC, parameter_name=n)
    nu, es = E.load_asset('/Engine/EngineSky/T_Sky_Clouds_M'), E.load_asset('/Engine/EngineSky/T_Sky_Stars'); te = e('TextureObject', texture=es, sampler_type=amostra(es))
    # nuvens calculadas (ruido em 5 camadas), sem textura: nao tem emenda. R = Nublado: 0 limpo, 1 fechado de chuva
    BASE = '''struct Nv { float ha(float2 p){ p=frac(p*float2(0.1031,0.1030)); p+=dot(p,p.yx+33.33); return frac((p.x+p.y)*p.x*7.13); }
float no(float2 p){ float2 i=floor(p), k=p-i; k=k*k*(3-2*k); return lerp(lerp(ha(i),ha(i+float2(1,0)),k.x),lerp(ha(i+float2(0,1)),ha(i+1),k.x),k.y); }
float fb(float2 p){ float v=0,a=0.5; for(int q=0;q<5;q++){ v+=a*no(p); p=float2(p.x*1.6+p.y*1.2,p.y*1.6-p.x*1.2)+17.3; a*=0.5; } return v; } }; Nv nv;
float3 d=normalize(W-C); float h=saturate(d.z); float2 u=d.xy/(h+0.16); float s=0.5,g=0.5,o=0;
if(R>0.001&&d.z>0){ float2 v=u*0.9+T*float2(0.02,0.008)+40; float2 w=float2(nv.fb(v+3.1),nv.fb(v+9.7)); s=nv.fb(v+w*0.9); g=nv.fb(u*0.45+T*float2(0.012,0.004)+w*0.6+80); float cob=lerp(0.3,1.25,saturate(R)); o=saturate(R*3)*smoothstep(1.0-cob,1.25-cob,s)*smoothstep(0.0,0.06,d.z); }'''
    ent = dict(W=e('WorldPosition'), C=e('CameraPositionWS'), T=e('Time'), R=mp('Nublado'), N=mp('Noite'), Te=te)
    cor = conta(BASE + '''float som=saturate((s*0.55+g*0.45-0.28)*2.4); float3 dia=lerp(float3(0.42,0.45,0.5),float3(0.95,0.96,0.98),1-som); dia=lerp(dia,lerp(float3(0.30,0.32,0.36),float3(0.085,0.095,0.115),som),smoothstep(0.1,0.85,R)); dia=lerp(dia,float3(0.27,0.29,0.32),0.6*exp(-d.z*9)); float3 nt=float3(0.018,0.024,0.04)*(1.5-som);
float3 f=lerp(dia,nt,N); float3 z=Te.SampleLevel(TeSampler,u*0.9,0).rgb; float br=pow(saturate(z.r),3)*N*(1-o)*2.2; return f*step(0.001,o)*saturate(o*50)+br*float3(0.8,0.9,1.0);''', 3, **ent)
    opa = conta(BASE + 'float br=pow(saturate(Te.SampleLevel(TeSampler,u*0.9,0).r),3)*N*(1-o)*saturate(d.z*4); return saturate(max(o*0.97,br))+N*0.0;', 1, **ent)
    ML.connect_material_property(cor, '', MP.MP_EMISSIVE_COLOR); ML.connect_material_property(opa, '', MP.MP_OPACITY); ML.recompile_material(m); E.save_loaded_asset(m, False); s = ML.get_statistics(m); log('ceu ok', s.num_pixel_shader_instructions, nu.get_editor_property('compression_settings'), nu.get_editor_property('srgb'), es.get_editor_property('srgb'))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()