# -*- coding: utf-8 -*-
"""MENU 2 (rodar.ps1 menu/ue_2_menu.py -Editor): importa menu/pronto (feito por 4_limpa.py e 5_camadas28.py) e cria M_Menu, a tela inicial que se mexe.
Tudo acontece no codigo CENA: camera que balanca, nuvens, chuva, agua, asfalto molhado, luzes, relampago e o personagem respirando.
Dia, Tarde e Chuva (0 a 1) vem de hud.bp (Inicio): a cena acompanha a hora e a chuva do jogo salvo. O painel da esquerda nao se mexe nem clareia (mv)."""
import glob, os, unreal
A = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); P = '/Game/Roubo/Menu'; E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
CENA = r"""
#define PEGA(t,p) Texture2DSampleLevel(t,t##Sampler,p,0)
float T=Tempo; float3 col; float mv=smoothstep(.36,.46,UV.x);
float4 M=PEGA(Mapa,UV); float4 N=PEGA(Mapa2,UV);
float2 cam=float2(sin(T*.31),.55*cos(T*.23)); float2 p=lerp(UV,(UV-float2(.65,.5))*.985+float2(.65,.5),mv);
p+=mv*cam*(.0012+.0075*M.r);
p+=N.r*float2(sin(T*2.1+UV.x*70+UV.y*45)*.0011,sin(T*2.9+UV.x*90)*.0005);
p+=N.g*float2(sin(UV.y*620+T*2.4)*.0011,sin(UV.x*240+UV.y*400+T*1.7)*.0008);
p.y=clamp(p.y,.004,.996);
// nuvens correndo: duas fases que se misturam
float f1=frac(T*.018),f2=frac(T*.018+.5); float lm=lerp(.22,.12,smoothstep(.6,.72,UV.x)); float2 v=float2(.075,.004)*M.g*(1-smoothstep(lm,lm+.06,UV.y));      // perto dos predios a nuvem para
 float3 a=PEGA(Fundo,float2(min(.999,p.x-v.x*(f1-.5)),p.y-v.y*(f1-.5))).rgb; float3 b=PEGA(Fundo,float2(min(.999,p.x-v.x*(f2-.5)),p.y-v.y*(f2-.5))).rgb;
col=lerp(a,b,abs(f1-.5)*2);
float h=frac(sin(dot(floor(UV*float2(46,27)),float2(12.98,78.23)))*43758.5);
float lamp=1-.92*Dia*(1-.6*Tarde);
col*=1+lamp*M.b*(.55+.35*sin(T*(1.5+h*3)+h*40)+(h>.86?.5*step(.5,frac(T*9+h*7)):0));
col+=lamp*float3(1,.55,.2)*M.b*.012;
// asfalto molhado
float r1=sin(UV.x*310+T*1.3)*sin(UV.y*480-T*1.9)+sin(UV.x*170-T*1.1+UV.y*330); col*=1+N.b*.10*r1; 
// a tela mostra o valor sem corrigir o brilho: .49 foi medido na foto do jogo contra a imagem
float3 lin=max(col,0); col=pow(lin,.49);
// dia e entardecer a partir da mesma foto
if(Dia>.001){
 float3 k0=lin; float lum=dot(k0,float3(.3,.59,.11)); float am=saturate((min(k0.r,k0.g)-k0.b*1.3)/max(k0.r,1e-4)*1.8)*smoothstep(.025,.09,lum); am=max(am,saturate(M.b*1.6)*smoothstep(.05,.45,(k0.r-k0.b)/max(k0.r,1e-4)))*.85*(1-.75*Tarde);      // luz amarela da noite vira claridade comum
 k0=lerp(k0,lum/(1+3.5*lum)*float3(1.02,1,.95),am); lum=dot(k0,float3(.3,.59,.11));
 float3 g=max(0,lerp(lum.xxx,k0,1.3)); g=pow(max(1e-5,1-exp(-g*13)),.72)*lerp(float3(1.06,1,.93),float3(1.22,.82,.58),Tarde)*lerp(1,.72,Tarde); g=lerp(g,dot(g,float3(.3,.59,.11))*float3(.86,.93,1)*.8,Chuva*.65);
 float y=saturate(UV.y/.33); float l2=dot(lin,float3(.3,.59,.11)); float3 ceu=lerp(lerp(float3(.16,.36,.70),float3(.60,.77,.92),pow(y,.8)),lerp(float3(.20,.24,.46),float3(1,.50,.22),pow(y,1.6)),Tarde);
 float3 s=lerp(ceu,lerp(float3(.93,.95,.98),float3(1,.62,.42),Tarde),smoothstep(.03,.22,l2)*.8); s=lerp(s,float3(.40,.44,.50)*(.6+2.6*l2),Chuva*.9);
 g=lerp(g,lerp(ceu,float3(.55,.6,.65),Chuva),saturate((.50-UV.y)/.19)*lerp(.30,.18,Tarde));
 col=lerp(col,lerp(g,s,M.g),Dia*mv); }
// relampago distante
float q=frac(T/11.0); float ra=(exp(-q*90)+.7*exp(-abs(q-.018)*160))*step(.35,frac(floor(T/11.0)*.618))*step(.4,Chuva); col+=M.g*ra*float3(.45,.55,.8)*(.35+col*2);
// personagem: respira, balanca e sente o vento
float2 u=(UV-float2(.65,.5))*.985+float2(.65,.5); float alt=saturate((1.0-UV.y)/.6); float resp=sin(T*1.55);
u+=cam*.0105; u.x+=sin(T*.62)*.0034*alt*alt+sin(T*.37+1)*.0016*alt; u.y+=(1-UV.y)*(.0052*resp+.0018*sin(T*.62)); u.x+=(UV.x-.843)*-.010*resp*exp(-pow((UV.y-.62)*7,2)); u.x+=sin(T*5.2+UV.y*42)*.0005*alt;
float4 H=PEGA(Pessoa,u); H.rgb=min(1,pow(max(H.rgb,0)*lerp(2.8,7,Dia),.49))*lerp(1,float3(1.1,.95,.85),Tarde*Dia); /* mais claro que na foto, para aparecer bem */ float bor=PEGA(Pessoa,u+float2(-.0016,-.0022)).a; col=lerp(col,H.rgb*(1+ra*.6)+float3(.30,.36,.45)*lerp(.225,.175,Dia)*saturate(H.a-bor)*2,H.a);
// chuva em tres distancias
float ch=0; for(int j=0;j<3;j++){ float e=1+j*.75; float2 g=UV*float2(95*e,5.5*e); g.x+=UV.y*(5+j); float id=frac(sin(floor(g.x)*91.7+j*31)*4375.5); g.y-=T*(5.2+2.4*id+j); float w=frac(sin(dot(floor(g),float2(12.9,78.2)))*43758.5); float2 z=frac(g); ch+=step(.70,w)*smoothstep(.5,.42,abs(z.x-.5)*1.0+.38)*smoothstep(0,.6,z.y)*smoothstep(1,.7,z.y)/(1+j*.6); }
col+=ch*Chuva*float3(.55,.65,.8)*.07;
float2 vg=(UV-float2(.65,.5))*float2(1.1,1.0); col*=1-.18*dot(vg,vg);
return col;
"""

tarefas = []
for f in glob.glob(A + '/pronto/*.png'): t = unreal.AssetImportTask(); t.filename = f; t.destination_path = P; t.destination_name = os.path.basename(f)[:-4]; t.automated = t.replace_existing = True; t.save = False; tarefas.append(t)
AT.import_asset_tasks(tarefas); X = {t.destination_name: E.load_asset(P + '/' + t.destination_name) for t in tarefas}
for n, x in X.items():
    mapa = 'Mapa' in n; x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON if n in ('T_MenuTitulo', 'T_MenuBotao', 'T_MenuBotaoOn', 'T_MenuIcones', 'T_MenuLetras', 'T_MenuRodape') else unreal.TextureCompressionSettings.TC_BC7); x.set_editor_property('srgb', not mapa); x.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); x.set_editor_property('never_stream', True); x.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI); E.save_loaded_asset(x, False)
c = P + '/M_Menu'
if E.does_asset_exist(c): m = E.load_asset(c); ML.delete_all_material_expressions(m)
else: m = AT.create_asset('M_Menu', P, unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property('material_domain', unreal.MaterialDomain.MD_UI); e = lambda k, y: ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + k), -600, y)
u = e('Custom', 0); u.set_editor_property('code', CENA); u.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); ns = ['UV', 'Tempo', 'Fundo', 'Pessoa', 'Mapa', 'Mapa2', 'Dia', 'Tarde', 'Chuva']; ins = []
for n in ns: i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
u.set_editor_property('inputs', ins); ML.connect_material_expressions(e('TextureCoordinate', 0), '', u, 'UV'); ML.connect_material_expressions(e('Time', 100), '', u, 'Tempo')
for k, n in enumerate(ns[6:]):
    o = e('ScalarParameter', 800 + 90 * k); o.set_editor_property('parameter_name', n); o.set_editor_property('default_value', 0.0); assert ML.connect_material_expressions(o, '', u, n), n
for k, n in enumerate(ns[2:6]):
    o = e('TextureObject', 200 + 120 * k); o.set_editor_property('texture', X['T_Menu' + n]); o.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if 'Mapa' in n else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR); assert ML.connect_material_expressions(o, '', u, n), n
assert ML.connect_material_property(u, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR); ML.recompile_material(m); E.save_loaded_asset(m, False); unreal.log('MAPA menu ok')
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
