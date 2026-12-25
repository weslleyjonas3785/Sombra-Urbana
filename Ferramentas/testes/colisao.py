# -*- coding: utf-8 -*-
# TESTE (rodar.ps1 testes\colisao.py -Editor): raios no meio de cada rua e ponte e na entrada das lojas; nada pode bloquear.
import json, os, time, unreal
unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas')
_t=time.time()
def _corpo():
    # raios de cima para baixo no meio de cada rua e ponte: a pista tem de ser o primeiro obstaculo ate 3 m de altura
    import collections, math
    L=json.load(open('E:/jogo da Unreal engine de roubar/Ferramentas/mapa/layout.json',encoding='utf-8'))
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    def raio(x,y,z0,z1):
        h=unreal.SystemLibrary.line_trace_single(w,unreal.Vector((x-1008)*100,(y-567)*100,z0*100),unreal.Vector((x-1008)*100,(y-567)*100,z1*100),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
        if not h: return None
        t=h.to_tuple(); return t[9].get_actor_label() if t[9] else '?', t[4].z/100
    c=collections.Counter(); ruins=[]; n=0
    eixos=[(r['p'],'rua') for r in L['ruas']]+[([p['a'],p['b']],'ponte') for p in L['pontes']]
    for p,tipo in eixos:
        for a,b in zip(p,p[1:]):
            d=math.dist(a,b); m=max(1,int(d/5))
            for i in range(m):
                x,y=a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m
                baixo=raio(x,y,45,-20); n+=1
                k=baixo[0].split('_')[0] if baixo else 'NADA'
                c[k]+=1
                if k not in('Rua','Ponte','Carros'): ruins.append((tipo,round(x),round(y),baixo))
    unreal.log('MAPA colisao pontos %d %s'%(n,dict(c))); unreal.log('MAPA ruins %d %s'%(len(ruins),ruins[:14]))
    for l in L['locais']:
        if l['tipo']=='loja':
            r=raio(l['x'],l['y'],l['z']+3,l['z']-2)
            if not r or abs(r[1]-l['z']-.12)>.05: unreal.log('MAPA loja piso estranho %s %s'%(l['nome'],r))
            f=(math.sin(l['ang']),-math.cos(l['ang'])); q=lambda d:unreal.Vector((l['x']+f[0]*d-1008)*100,(l['y']+f[1]*d-567)*100,(l['z']+1.2)*100)
            h=unreal.SystemLibrary.sphere_trace_single(w,q(11),q(0),42,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
            if h: unreal.log('MAPA entrada bloqueada %s por %s'%(l['nome'],h.to_tuple()[9].get_actor_label()))
    unreal.log('MAPA lojas conferidas')
    
def _d(dt):
    if time.time()-_t<4: return
    unreal.unregister_slate_post_tick_callback(_h)
    try: _corpo()
    except Exception as e: unreal.log_error('MAPA '+repr(e))
    if os.environ.get('MAPA_SAIR')=='1': unreal.SystemLibrary.quit_editor()
_h=unreal.register_slate_post_tick_callback(_d)
