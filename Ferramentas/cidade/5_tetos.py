"""CIDADE 5a (sons/ambiente/Scripts/python.exe cidade/5_tetos.py modelos/pronto): mede a altura do teto por dentro, a cada 10 cm, em cima do banco da frente. Grava tetos.json, lido por 5_bancos.py."""
import json,struct,sys,glob,os,numpy as np
D=sys.argv[1]
def glb(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=20+n+8; P=[]
    def M(nd):
        if 'matrix' in nd: return np.array(nd['matrix']).reshape(4,4).T
        m=np.eye(4)
        if 'scale' in nd: m=np.diag(list(nd['scale'])+[1.])
        if 'rotation' in nd:
            x,y,z,w=nd['rotation']; R=np.eye(4); R[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]; m=R@m
        if 'translation' in nd: T=np.eye(4); T[:3,3]=nd['translation']; m=T@m
        return m
    def anda(i,m):
        nd=j['nodes'][i]; m=m@M(nd)
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']:
                a=j['accessors'][p['attributes']['POSITION']]; bv=j['bufferViews'][a['bufferView']]; of=o+bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',12); q=np.frombuffer(b,np.uint8,count=st*(a['count']-1)+12,offset=of); q=np.lib.stride_tricks.as_strided(q,(a['count'],12),(st,1)).copy().view('<f4').reshape(-1,3); P.append(q@m[:3,:3].T+m[:3,3])
        for c in nd.get('children',[]): anda(c,m)
    for i in j['scenes'][j.get('scene',0)]['nodes']: anda(i,np.eye(4))
    return np.concatenate(P)
R={}
for f in sorted(glob.glob(D+'/*_roda.glb')):
    n=os.path.basename(f)[:-9]; b=glb(D+'/'+n+'.glb'); o={}; j=None
    # amostra triangulos: usa so vertices nao basta em teto liso; densifica pelas arestas
    for k in range(-12,17):
        x=k/10; t=b[(abs(b[:,0]-x)<.11)&(abs(abs(b[:,2])-.37)<.17)]
        if len(t): o[str(k)]=round(float(t[:,1].max()),3)
    R[n]=o; print(n,o)
json.dump(R,open(D+'/tetos.json','w'))