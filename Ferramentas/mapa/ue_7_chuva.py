# -*- coding: utf-8 -*-
"""MAPA 7 (rodar.ps1 mapa/ue_7_chuva.py -Editor): chuva de gotas separadas em volta da camera, com respingos no chao e sem molhar embaixo de telhado.
Malha e contas do pacote gratis "Rain" da LumioLab (Fab). Antes: copie mapa/chuva/SM_LR_RainField.uasset para Content/Roubo/Fx.
Quem liga e move: BP_Mundo (roubo/mundo.bp, Clima e Telhado). Ajustes: BRILHO, FORCA, VENTO (cm/s para o lado)."""
import os, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; FX = '/Game/Roubo/Fx'
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
BRILHO, FORCA, VENTO = .75, .28, (260.0, 120.0)
MPC = E.load_asset('/Game/Mapa/Materiais/MPC_Mundo'); l = list(MPC.get_editor_property('scalar_parameters')); tem = {str(q.get_editor_property('parameter_name')) for q in l}
for n, v in (('TetoX', 0.0), ('TetoY', 0.0), ('TetoZ', -1e7)):
    if n not in tem: q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', v); l.append(q)
MPC.set_editor_property('scalar_parameters', l); E.save_loaded_asset(MPC, False)
RT = FX + '/RT_Teto'
if not E.does_asset_exist(RT): AT.create_asset('RT_Teto', FX, unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
rt = E.load_asset(RT)
for k, v in dict(size_x=512, size_y=512, render_target_format=unreal.TextureRenderTargetFormat.RTF_R32F, clear_color=unreal.LinearColor(1e6, 1e6, 1e6, 1)).items(): rt.set_editor_property(k, v)
E.save_loaded_asset(rt, False)

F = '''struct LR {
 float H12(float2 p){ float3 q=frac(float3(p.xyx)*0.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
 float Teto(float2 xy, Texture2D t, SamplerState s, float3 o){ if(o.z<-1e6) return -1e7; float2 uv=float2((xy.y-o.y)/6000.0+0.5,-(xy.x-o.x)/6000.0+0.5); if(any(uv<0.0)||any(uv>1.0)) return -1e7; float d=t.SampleLevel(s,uv,0).r; if(d>5e5||d<=0) return -1e7; return o.z-d; }
}; LR f; float3 seed=float3(U1.xy,U2.x); float3 cam=C; float3 occ=float3(OX,OY,OZ);
'''
GOTA = F + '''float2 rnd=float2(U2.y,f.H12(seed.xy*61.7+seed.z*13.1)); const float3 Box=float3(4400,4400,2600); float v=lerp(1700,2100,rnd.x);
float3 vel=float3(%.1f*(v/1900.0),%.1f*(v/1900.0),-v); float tt=fmod(T+rnd.y*37.0,Box.z/v); float3 p=seed*Box+vel*tt; float3 world=cam+(frac((p-cam)/Box)-0.5)*Box;
float vis=step(rnd.y,R*0.6)*step(f.Teto(world.xy,Tx,TxSampler,occ),world.z); float3 ax=normalize(vel); float3 lado=normalize(cross(ax,normalize(cam-world))+1e-5);
float len=length(vel)*0.022*lerp(0.8,1.2,rnd.x)*vis; float2 c=U0-0.5; return world+lado*c.x*0.8*vis-ax*c.y*len-W;''' % VENTO
VIDA = 'float per=lerp(0.3,0.55,r2.x); float ph=T/per+r2.y*7.0; float ciclo=floor(ph); float vida=frac(ph);'
RESP = F + 'float2 r2=float2(U2.y,f.H12(seed.xy*61.7+seed.z*13.1)); ' + VIDA + '''
float2 h=float2(f.H12(seed.xy*97.0+ciclo*1.37),f.H12(seed.yz*53.0+ciclo*2.11)); float2 xy=cam.xy+(h-0.5)*2600.0; float z=f.Teto(xy,Tx,TxSampler,occ);
float vis=step(r2.y,R*0.5)*step(-1e6,z)*step(abs(z-cam.z),1500.0); float tam=lerp(7.0,13.0,r2.y)*lerp(0.5,1.5,vida)*vis; float2 c=U0-0.5; return float3(xy+c*tam,z+1.5)-W;'''


def material(nome, wpo, cor, opac):
    p = FX + '/' + nome; m = E.load_asset(p) if E.does_asset_exist(p) else AT.create_asset(nome, FX, unreal.Material, unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m)
    for k, v in dict(shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True).items(): m.set_editor_property(k, v)
    y = [0]

    def e(cls, **k):
        y[0] += 120; x = ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + cls), -700, y[0])
        for a, b in k.items(): x.set_editor_property(a, b)
        return x

    def conta(cod, tipo, **en):
        x = e('Custom', code=cod, output_type=getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % tipo)); ls = []
        for n in en: q = unreal.CustomInput(); q.set_editor_property('input_name', n); ls.append(q)
        x.set_editor_property('inputs', ls)
        for n, a in en.items(): assert ML.connect_material_expressions(a, '', x, n), n
        return x
    mp = lambda n: e('CollectionParameter', collection=MPC, parameter_name=n); uv = [e('TextureCoordinate', coordinate_index=i) for i in range(3)]; T = e('Time'); tx = e('TextureObject', texture=rt, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    g = conta(wpo, 3, U0=uv[0], U1=uv[1], U2=uv[2], T=T, R=mp('Chuva'), C=e('CameraPositionWS'), W=e('WorldPosition', world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), Tx=tx, OX=mp('TetoX'), OY=mp('TetoY'), OZ=mp('TetoZ'))
    ML.connect_material_property(g, '', MP.MP_WORLD_POSITION_OFFSET)
    c = conta(cor, 3, U=uv[0], S=uv[2], N=mp('Noite')); ML.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR)
    o = conta(opac, 1, U=uv[0], U1=uv[1], U2=uv[2], D=e('PixelDepth'), T=T); ML.connect_material_property(o, '', MP.MP_OPACITY); ML.recompile_material(m); E.save_loaded_asset(m, False); return m


try:
    a = material('M_ChuvaGota', GOTA, 'float x=abs(U.x-0.5)*2; return float3(0.72,0.78,0.86)*%.2f*(0.85+0.35*smoothstep(0.5,0,x))*(0.8+0.4*S.y)*lerp(1,0.2,N);' % BRILHO,
                 'float x=abs(U.x-0.5)*2; float l=smoothstep(0,0.3,U.y)*smoothstep(1,0.6,U.y); return saturate(%.2f*(1-x)*l*(0.6+0.4*U2.y)*(1-smoothstep(1400,2100,D))*smoothstep(150,480,D));' % FORCA)
    b = material('M_ChuvaRespingo', RESP, 'return float3(0.75,0.8,0.86)*%.2f*lerp(1,0.2,N);' % BRILHO,
                 F.replace('float3 cam=C; float3 occ=float3(OX,OY,OZ);', '') + 'float2 r2=float2(U2.y,f.H12(seed.xy*61.7+seed.z*13.1)); ' + VIDA + ' float d=length(U-0.5)*2; float anel=smoothstep(0.16,0,abs(d-lerp(0.25,0.85,vida))); return 0.3*anel*(1-vida)*(1-smoothstep(900,1400,D));')
    p = FX + '/SM_LR_RainField'; m = E.load_asset(p); bb = m.get_bounding_box(); log('malha', m.get_num_triangles(0), 'uvs', m.get_num_tex_coords(0) if hasattr(m, 'get_num_tex_coords') else '?', bb.min, bb.max); m.set_material(0, a); E.save_loaded_asset(m, False)
    for x in (a, b): s = ML.get_statistics(x); log(x.get_name(), 'instrucoes', s.num_vertex_shader_instructions, s.num_pixel_shader_instructions)
    log('chuva ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
