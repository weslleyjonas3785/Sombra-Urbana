# desenha os esqueletos de poses6.json: python ver_poses.py saida.png nome1,nome2
import json,os,sys
from PIL import Image,ImageDraw
A=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(A+'/poses6.json')); N=sys.argv[2].split(',')
W,H,S=150,165,.78; im=Image.new('RGB',(W*max(len(R[n]['q']) for n in N),(H+12)*len(N)),'white'); d=ImageDraw.Draw(im)
C=[['Bip01-Pelvis','Bip01-Spine','Bip01-Spine1','Bip01-Spine2','Bip01-Neck','Bip01-Head']]+[['Bip01-Neck']+['Bip01-%s-%s'%(q,k) for k in ('Clavicle','UpperArm','Forearm','Hand')] for q in 'LR']+[['Bip01-Pelvis']+['Bip01-%s-%s'%(q,k) for k in ('Thigh','Calf','Foot','Toe0')] for q in 'LR']
for l,n in enumerate(N):
    y0=l*(H+12); d.text((3,y0),'%s %ss'%(n,R[n]['seg']),fill='black')
    for k,q in enumerate(R[n]['q']):
        cx=W*k+W/2; ch=y0+H; d.line((W*k,ch,W*k+W,ch),fill='#bbb')
        for c,cor in zip(C,('black','#d22','#22d','#e80','#08a')):
            P=[(cx+(q[b][1]*.94+q[b][0]*.34)*S,ch-q[b][2]*S) for b in c]; d.line(P,fill=cor,width=3)
        x,y=[(cx+(q['Bip01-Head'][1]*.94+q['Bip01-Head'][0]*.34)*S,ch-q['Bip01-Head'][2]*S)][0]; d.ellipse((x-7,y-12,x+7,y+4),outline='black')
im.save(sys.argv[1])