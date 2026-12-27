"""Line sprites up beside a person to check their size: python3 audit.py "home0 v_june/carside0 elk0" out.png"""
import json,os,sys
from PIL import Image
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')
a=Image.open(S+'/atlas.png').convert('RGBA');F=json.load(open(S+'/atlas.json'))['f']
def get(k):x,y,w,h=F[k];return a.crop((x,y,x+w,y+h))
rows=[r.split() for r in sys.argv[1].split('/')];P=get('marit_front0')
W=max(sum(F[k][2]+22 for k in r) for r in rows)+8;H=sum(max(max(F[k][3] for k in r),29)+8 for r in rows)+8
o=Image.new('RGBA',(W,H),(79,128,73,255));y=4
for r in rows:
    h=max(max(F[k][3] for k in r),29);x=4
    for k in r:
        im=get(k);o.paste(im,(x,y+h-im.height),im);x+=im.width+2;o.paste(P,(x,y+h-29),P);x+=20
    y+=h+8
o.resize((W*3,H*3),0).convert('RGB').save(sys.argv[2])
