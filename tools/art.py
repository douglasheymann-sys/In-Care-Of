"""Builds the sprite atlas: Doug's character sheets (clean.pkl) plus world art drawn here."""
import os,pickle,json,sys,math
import os,numpy as np
from PIL import Image,ImageDraw,ImageFont
SRC,OUT=sys.argv[1],sys.argv[2]
S,pal=pickle.load(open(SRC,'rb'))
rng=np.random.default_rng(7)
C=dict(ink='0c1020',navy='0b1a3a',navy2='1d2f5c',t0='12323c',t1='1a4a48',t2='2c6646',t3='4a8648',t4='86ac4c',
 g0='3d6b43',g1='4f8049',g2='639553',g3='7fae5c',path='d0aa74',path2='b98f5b',path3='e6c590',asp='565f7c',asp2='4a5270',asp3='69738f',
 line='e9d9a2',wat='2c62ac',wat2='3f80cc',wat3='8cc4f2',cream='f8ecd2',tan='dca060',brick='b8543a',brick2='8c3a30',red='a8322c',
 roof='74443c',roof2='593330',slate='5b6488',slate2='454c6e',wood='8a5a3a',wood2='6a4230',wood3='b07c4c',gold='f4c84a',orange='e08838',rust='b85a2c',
 plum='6c3a4c',grey='9a9aa8',grey2='6d7086',white='fbf8ee',glass='23385f',lit='ffd76a',lit2='fff0b0',skin='fdbb80',skin2='f0945a')
def rgb(n):
    h=C.get(n,n);return tuple(int(h[i:i+2],16) for i in(0,2,4))
class A:
    def __init__(s,w,h,bg=None):
        s.i=Image.new('RGBA',(w,h),(0,0,0,0) if bg is None else rgb(bg)+(255,));s.d=ImageDraw.Draw(s.i);s.w,s.h=w,h
    def r(s,x,y,w,h,c):
        if w>0 and h>0:s.d.rectangle((x,y,x+w-1,y+h-1),fill=rgb(c)+(255,))
    def p(s,x,y,c):
        if 0<=x<s.w and 0<=y<s.h:s.i.putpixel((int(x),int(y)),rgb(c)+(255,))
    def l(s,x0,y0,x1,y1,c,w=1):s.d.line((x0,y0,x1,y1),fill=rgb(c)+(255,),width=w)
    def poly(s,pts,c):s.d.polygon(pts,fill=rgb(c)+(255,))
    def paste(s,a,x,y):
        im=a.i if isinstance(a,A) else Image.fromarray(a);s.i.alpha_composite(im,(x,y))
def outline(im,c='ink'):
    a=np.asarray(im.i if isinstance(im,A) else im);a=np.pad(a,((1,1),(1,1),(0,0)));m=a[...,3]>0
    n=np.zeros_like(m);n[1:]|=m[:-1];n[:-1]|=m[1:];n[:,1:]|=m[:,:-1];n[:,:-1]|=m[:,1:]
    o=a.copy();o[n&~m]=rgb(c)+(255,);return o
T={}
# ---------- ground tiles ----------
def speck(base,cols,n,seed,blade=False):
    r=np.random.default_rng(seed);t=A(16,16,base)
    for _ in range(n):
        x,y=r.integers(0,16),r.integers(0,16);c=cols[r.integers(len(cols))];t.p(x,y,c)
        if blade:t.p(x,(y+1)%16,c)
    return t
for i in range(4):
    t=speck('g1',['g0','g2','g2'],7+i*3,20+i,True)
    if i==3:
        for x,y,c in((4,5,'gold'),(11,10,'cream'),(6,12,'orange')):t.p(x,y,c);t.p(x+1,y,c);t.p(x,y+1,'g3')
    T[f'grass{i}']=t
for i in range(2):T[f'path{i}']=speck('path',['path2','path3','path2'],9,40+i)
for i in range(2):T[f'gravel{i}']=speck('path2',['path','wood3','grey','wood'],30,50+i)
for i in range(2):T[f'road{i}']=speck('asp',['asp2','asp3'],9,60+i)
t=speck('asp',['asp2'],6,63);t.r(7,2,2,10,'line');T['roadline']=t
t=A(16,16,'grey');t.r(0,0,16,1,'white');t.r(0,15,16,1,'grey2');t.r(0,0,1,16,'grey2');
for x,y in((4,5),(11,9),(7,12)):t.p(x,y,'grey2')
T['walk']=t
for i in range(4):
    t=A(16,16,'wat')
    for k,(x,y,w) in enumerate(((1,3,5),(9,7,6),(3,12,4))):
        x=(x+i*2)%16
        for j in range(w):t.p((x+j)%16,y,'wat2' if k%2 else 'wat3')
        for j in range(w+2):t.p((x+j+1)%16,y+1,'wat2')
    T[f'water{i}']=t
t=A(16,16,'wood3')
for y in(0,5,10,15):t.r(0,y,16,1,'wood2')
for x,y in((3,2),(10,7),(6,12)):t.r(x,y,3,1,'wood')
T['deck']=t
# ---------- trees ----------
def fir(h,seed,tone=0):
    r=np.random.default_rng(seed);w=int(h*.62)|1;c=w//2;t=A(w,h);tiers=max(4,h//8);trunk=max(3,h//11)
    ramp=['t0','t1','t2','t3','t4'];L=[]
    for y in range(h-trunk):
        f=y/(h-trunk);q=f*tiers;k=q-int(q);half=(.12+.88*f)*(.62+.38*k)*c+r.uniform(-.8,.8);L.append((half,k))
        for x in range(int(c-half),int(c+half)+1):
            u=(x-c)/max(1,half);v=.95+u*.35+(.55-k)*2.2+r.uniform(-.75,.75)
            v=int(np.clip(v+tone,0,4 if r.random()<.55 else 3))
            if k>.82:v=0
            t.p(x,y,ramp[v])
    t.r(c-1,h-trunk,3,trunk,'wood');t.r(c-1,h-trunk,1,trunk,'wood2')
    return outline(t)
T['fir0'],T['fir1'],T['fir2']=fir(54,1),fir(44,2),fir(34,3)
def maple(w,h,seed,ramp=('brick2','rust','orange','gold')):
    r=np.random.default_rng(seed);t=A(w,h);th=int(h*.68);
    t.r(w//2-2,th-6,4,h-th+6,'wood');t.r(w//2-2,th-6,1,h-th+6,'wood2');t.l(w//2,th,w//2+6,th-9,'wood2')
    bl=[(w*.5,th*.42,w*.34),(w*.28,th*.6,w*.24),(w*.73,th*.58,w*.25),(w*.5,th*.72,w*.27)]
    for y in range(th+2):
        for x in range(w):
            b=max(((R-math.hypot(x-X,(y-Y)*1.05))/R,(X-x)*0+(Y-y)/R+(x-X)/R*.4) for X,Y,R in bl)
            if b[0]>.03+r.uniform(0,.1):
                v=1.5+b[1]*1.5+r.uniform(-.9,.9);t.p(x,y,ramp[int(np.clip(v,0,3))])
    return outline(t)
T['maple0'],T['maple1']=maple(42,50,11),maple(34,40,12,('rust','orange','gold','lit2'))
def bush(seed,w=20,h=13):
    r=np.random.default_rng(seed);t=A(w,h)
    for y in range(h):
        for x in range(w):
            if ((x-w/2+.5)/(w/2))**2+((y-h*.6)/(h*.62))**2<1-r.uniform(0,.12):t.p(x,y,['t0','t1','t2','t3','t4'][int(np.clip(2.6-(y-h*.4)/h*4+r.uniform(-1,1),0,4))])
    return outline(t)
T['bush0'],T['bush1']=bush(3),bush(4,15,11)
# ---------- buildings ----------
def window(t,x,y,w=9,h=9,lit=True):
    t.r(x-1,y-1,w+2,h+2,'ink');t.r(x,y,w,h,'cream');t.r(x+1,y+1,w-2,h-2,'lit' if lit else 'glass')
    if lit:t.r(x+1,y+1,w-2,2,'lit2')
    else:t.l(x+2,y+h-3,x+w-3,y+2,'slate')
    t.r(x+w//2,y,1,h,'cream');t.r(x,y+h//2,w,1,'cream')
def house(w,wall,wall2,roof,roof2,lit=(1,1),door=.5,rh=24,wh=30,siding='h',doorc='brick2'):
    t=A(w+8,rh+wh);X=4
    t.r(X,rh,w,wh,wall)
    if siding=='h':
        for y in range(rh+3,rh+wh,4):t.r(X,y,w,1,wall2)
    else:
        for x in range(X+4,X+w,5):t.r(x,rh,1,wh,wall2)
    t.r(X,rh,w,3,wall2);t.r(X,rh+wh-3,w,3,'grey2')
    for y in range(rh):
        ins=max(0,int((rh-1-y)*.42));t.r(ins,y,w+8-2*ins,1,roof if (y//2)%2 else roof2)
        for x in range(ins+(y//4%2)*3,w+8-ins,6):t.p(x,y,roof2)
    t.r(int(rh*.42),0,w+8-2*int(rh*.42),1,'cream' if False else roof);t.r(0,rh-2,w+8,2,roof2)
    dx=X+int(w*door)-6;t.r(dx-1,rh+8,14,wh-8,'ink');t.r(dx,rh+9,12,wh-9,doorc);t.r(dx+2,rh+11,8,7,'lit' if lit[0] else 'glass');t.p(dx+9,rh+21,'gold')
    for k,x in enumerate((X+5,X+w-15)):
        if abs(x+4-(dx+6))>11:window(t,x,rh+9,10,10,lit[min(k,len(lit)-1)])
    return t
def sign(t,x,y,w,kind):
    t.r(x-1,y-1,w+2,11,'ink');t.r(x,y,w,9,'cream')
    if kind=='bike':
        for cx in(x+w//2-6,x+w//2+4):
            t.d.ellipse((cx-2,y+3,cx+3,y+8),outline=rgb('navy')+(255,))
        t.l(x+w//2-4,y+5,x+w//2-1,y+2,'red');t.l(x+w//2-1,y+2,x+w//2+4,y+5,'red');t.l(x+w//2-4,y+5,x+w//2+2,y+5,'red')
    if kind=='bread':
        t.d.ellipse((x+w//2-7,y+2,x+w//2+7,y+7),fill=rgb('tan')+(255,),outline=rgb('wood2')+(255,))
        for q in(-4,0,4):t.l(x+w//2+q,y+3,x+w//2+q-1,y+5,'cream')
    if kind=='saw':
        for q in range(0,14,2):t.p(x+w//2-7+q,y+7,'grey2')
        t.r(x+w//2-7,y+3,14,4,'grey');t.r(x+w//2+5,y+2,4,5,'wood')
h=house(64,'wood3','wood','slate','slate2',(1,1),.32,22,32,'v','wood2')
# open workshop front
h.r(38,31,27,23,'ink');h.r(39,32,25,22,'wood2');h.r(39,32,25,9,'orange');h.r(39,32,25,4,'lit');h.r(39,50,25,4,'wood')
for cx in(46,57):h.d.ellipse((cx-4,35,cx+4,43),outline=rgb('navy')+(255,))
h.r(41,46,21,2,'wood3');sign(h,20,8,22,'bike');T['shed']=outline(h)
h=house(66,'cream','tan','brick','brick2',(1,1),.5,24,32,'h','brick2')
for x in range(4,70):h.r(x,24,1,6,'red' if (x//5)%2 else 'white')
h.r(4,30,66,1,'brick2');sign(h,27,12,20,'bread')
h.r(58,0,8,10,'brick2');h.r(57,0,10,2,'ink');T['bakery']=outline(h)
h=house(58,'brick','brick2','roof','roof2',(0,0),.5,24,30,'h','navy2');sign(h,24,12,18,'saw');T['dell']=outline(h)
T['house0']=outline(house(54,'tan','wood3','roof','roof2',(1,0),.7))
T['house1']=outline(house(50,'slate','slate2','plum','roof2',(0,1),.3,22,28,'h','gold'))
T['house2']=outline(house(56,'g2','g0','slate','slate2',(1,1),.5,22,28,'v','cream'))
# water tower
t=A(46,92);
for x,y in((7,46),(37,46)):
    t.l(x,y,x+(-3 if x<20 else 3),91,'ink',4);t.l(x,y,x+(-3 if x<20 else 3),91,'white',2)
t.r(21,46,4,46,'ink');t.r(22,46,2,46,'grey')
for y in(58,74):t.r(6,y,34,2,'grey2')
t.l(7,60,38,74,'grey2');t.l(38,60,7,74,'grey2')
t.d.ellipse((3,30,42,54),fill=rgb('slate2')+(255,));t.r(2,16,42,28,'cream');t.r(2,16,4,28,'white');t.r(37,16,7,28,'path');t.r(1,42,44,3,'ink')
t.poly([(12,38),(18,30),(22,34),(28,27),(36,38)],'t2')
t.poly([(1,17),(45,17),(36,8),(23,2),(10,8)],'slate');t.poly([(23,2),(45,17),(30,17)],'slate2')
T['tower']=outline(t)
# props
t=A(9,34);t.r(3,6,2,28,'navy2');t.r(1,32,6,2,'navy2');t.r(1,0,6,7,'ink');t.r(2,1,4,5,'lit2');T['lamp']=outline(t)
t=A(26,14);t.r(1,1,24,3,'wood3');t.r(1,5,24,3,'wood3');t.r(0,8,26,3,'wood');t.r(3,11,2,3,'ink');t.r(21,11,2,3,'ink');T['bench']=outline(t)
t=A(16,15);
for x in(2,12):t.r(x,1,3,14,'wood')
t.r(0,3,16,2,'wood3');t.r(0,8,16,2,'wood3');T['fence']=t
t=A(20,22);t.r(8,10,3,12,'wood');t.r(0,0,20,11,'t2');t.r(1,1,18,9,'t3');t.d.ellipse((3,4,7,8),outline=(251,248,238,255));t.d.ellipse((11,4,15,8),outline=(251,248,238,255));t.l(5,5,9,3,'white');t.l(9,3,13,5,'white');T['trailsign']=outline(t)
t=A(28,16)
for i,(x,y) in enumerate(((2,9),(10,9),(18,9),(6,2),(14,2))):
    t.d.ellipse((x,y,x+7,y+6),fill=rgb('tan')+(255,),outline=rgb('wood2')+(255,));t.p(x+3,y+3,'wood')
T['logs']=outline(t)
t=A(24,9);t.l(1,6,20,3,'wood',2);t.l(12,4,17,0,'wood');t.l(6,5,9,8,'wood');
for x,y in((17,0),(20,2),(9,8),(22,4)):t.r(x,y,2,2,'t3')
T['branch']=outline(t)
for k,cs in enumerate((('red','orange'),('gold','cream'),('plum','wat3'))):
    t=A(20,9)
    for i in range(7):x=1+i*3-(i%2);y=(i*5)%4;t.r(x,y+2,1,6,'g1');t.r(x-1,y+1,3,2,cs[i%2]);t.p(x,y,cs[i%2])
    t.r(0,7,20,2,'g0');T['flowers%d'%k]=t
t=A(30,16);t.r(0,0,30,16,'wood2');t.r(1,1,28,14,'path2')
for x in(4,12,20):
    for y in(2,6,10):t.r(x,y+1,5,3,'g1');t.r(x+1,y,3,2,'g3');t.p(x+2,y+2,'orange')
T['garden']=t
t=A(16,16);t.r(0,2,16,13,'ink');t.r(1,3,14,11,'wood3');t.r(1,8,14,1,'wood');t.r(7,3,2,11,'wood');T['crate']=t
t=A(13,18);t.r(0,0,13,12,'ink');t.r(1,1,11,10,'navy2');t.r(2,2,4,3,'cream');t.r(7,2,4,5,'gold');t.r(2,6,4,4,'orange');t.r(7,8,4,2,'cream');t.r(5,12,3,6,'wood2');T['board']=t
t=A(7,12);t.r(3,5,1,7,'wood2');t.r(0,0,7,5,'red');t.r(0,0,7,1,'orange');T['mailbox']=outline(t)
def vehicle(w,h,body,body2,cab=None,front=True,logs=False):
    t=A(w,h);t.r(1,3,w-2,h-7,body)
    if logs:
        for i in range(3):t.r(3+i*((w-6)//3),0,(w-6)//3-1,h-26,'wood3');t.r(3+i*((w-6)//3),0,1,h-26,'wood');t.r(3+i*((w-6)//3),h-28,(w-6)//3-1,2,'tan')
        t.r(1,h-26,w-2,20,body)
    y=h-24 if logs else 0
    t.r(2,y+1,w-4,9,body2);t.r(4,y+6,w-8,7,'glass');t.l(6,y+11,10,y+7,'slate')
    t.r(1,h-9,w-2,4,body2);t.r(3,h-9,4,3,'lit2' if front else 'red');t.r(w-7,h-9,4,3,'lit2' if front else 'red')
    t.r(2,h-4,5,4,'ink');t.r(w-7,h-4,5,4,'ink');return outline(t)
T['car_d']=vehicle(24,28,'wat2','wat');T['car_u']=vehicle(24,28,'gold','orange',front=False)
for _i,(_a,_b)in enumerate((('red','brick2'),('wat2','wat'),('cream','tan'))):
    t=A(36,18);t.r(0,7,36,7,_a);t.r(6,1,21,7,_b);t.r(7,0,19,1,_b);t.r(8,2,8,5,'glass');t.r(18,2,8,5,'glass');t.r(9,2,2,1,'wat3');t.r(0,11,36,3,_b);t.r(34,8,2,3,'lit2');t.r(0,8,2,3,'red');t.r(17,8,1,5,'ink');t.r(19,9,3,1,'ink')
    for _x in(5,25):t.r(_x,12,6,5,'ink');t.r(_x+1,11,4,7,'ink');t.r(_x+2,13,2,3,'grey')
    T['carside%d'%_i]=outline(t)
T['truck_d']=vehicle(28,58,'red','brick2',logs=True)
t=A(44,26);t.r(0,6,27,13,'grey2');t.r(0,4,27,3,'grey');t.r(28,3,14,16,'red');t.r(31,5,10,6,'glass');t.r(41,12,3,7,'brick2')
for x in(4,17,32):t.d.ellipse((x,16,x+8,24),fill=rgb('ink')+(255,));t.r(x+3,19,3,3,'grey')
T['roztruck']=outline(t)
t=A(22,8)
t.d.ellipse((0,0,21,7),fill=rgb('wat3')+(255,));t.d.ellipse((1,1,20,6),fill=rgb('slate')+(255,));t.r(5,2,5,1,'wat3');T['puddle']=t
# ---------- people ----------
def lum(c):return int(c[0])+int(c[1])+int(c[2])
def recolor(a,rows,test,ramp):
    a=a.copy()
    for y in rows:
        for x in range(a.shape[1]):
            c=a[y,x]
            if c[3] and test(*[int(v) for v in c[:3]]):
                k=int(np.clip((lum(c)-60)/330*len(ramp),0,len(ramp)-1));a[y,x,:3]=rgb(ramp[k])
    return a
green=lambda r,g,b:g>=r*.93 and g>b and lum((r,g,b))>70
brown=lambda r,g,b:r>g>b and 60<lum((r,g,b))<330 and r-b>25
P={}
for v in('front','side','back'):
    a=S[f'ansel_{v}'];n=a.shape[0]
    a=recolor(a,range(0,11),green,['orange','gold','gold','lit2']);a=recolor(a,range(11,n-8),green,['brick2','red','brick','brick'])
    if v=='front':
        for y in range(8,13):
            for x in range(3,a.shape[1]-3):
                r,g,b,al=[int(q) for q in a[y,x]]
                if al and brown(r,g,b):a[y,x,:3]=rgb('skin' if y<12 else 'skin2')
    if v=='side':
        for y in range(8,13):
            for x in range(6,a.shape[1]-1):
                r,g,b,al=[int(q) for q in a[y,x]]
                if al and brown(r,g,b) and lum((r,g,b))<260:a[y,x,:3]=rgb('skin')
    P[v]=a
for v,a in P.items():S[f'you_{v}']=a
who=['you','marit','dell','june','ansel','roz','teo','priya','hollis','linh','graham','oona','rafael','bea','tomasz','kit','celeste','omar','vivian','jonah','imani']
def steps(a):
    h,w=a.shape[:2];o=[a]
    for side in(0,1):
        b=np.zeros_like(a);b[1:h-5]=a[0:h-6];leg=a[h-6:].copy();c=w//2
        half=np.zeros_like(leg);half[:-1]=leg[1:]
        m=np.zeros(w,bool);m[:c]=side==0;m[c:]=side==1
        b[h-6:]=np.where(m[None,:,None],half,leg);b[h-6]=np.where(b[h-6][:,3:]>0,b[h-6],a[h-7]);o.append(b)
    return o
for n in who:
    for v in('front','side','back'):
        a=S[f'{n}_{v}']
        for i,f in enumerate(steps(a)):T[f'{n}_{v}{i}']=f
# bikes: side view with real crank positions
def wheel(t,cx,cy,r,ph):
    t.d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=rgb('ink')+(255,));t.d.ellipse((cx-r+1,cy-r+1,cx+r-1,cy+r-1),outline=rgb('grey')+(255,))
    for k in range(2):
        a=ph*math.pi/4+k*math.pi/2;t.l(round(cx-math.cos(a)*(r-2)),round(cy-math.sin(a)*(r-2)),round(cx+math.cos(a)*(r-2)),round(cy+math.sin(a)*(r-2)),'grey2')
    t.p(cx,cy,'white')
def ik(hx,hy,fx,fy,l1,l2):
    d=min(math.hypot(fx-hx,fy-hy),l1+l2-.01);a=math.acos(max(-1,min(1,(l1*l1+d*d-l2*l2)/(2*l1*d))));b=math.atan2(fy-hy,fx-hx)-a
    return hx+math.cos(b)*l1,hy+math.sin(b)*l1
def ride_side(n,frame,frame2,leg,leg2,shoe='wood2',bag=False):
    a=S[f'{n}_side'];h,w=a.shape[:2];top=a[:h-9]
    for ph in range(8):
        t=A(36,40);gy=33;rw,fw=8,27;cx,cy=17,33;ang=ph*math.pi/4
        for back in(1,0):
            an=ang+(math.pi if back else 0);fx,fy=cx+math.cos(an)*3,cy+math.sin(an)*3;hx,hy=14,23;kx,ky=ik(hx,hy,fx,fy,6.4,6.4)
            col=leg2 if back else leg
            for (x0,y0,x1,y1) in((hx,hy,kx,ky),(kx,ky,fx,fy)):t.l(round(x0),round(y0),round(x1),round(y1),'ink',5 if not back else 4)
            for (x0,y0,x1,y1) in((hx,hy,kx,ky),(kx,ky,fx,fy)):t.l(round(x0),round(y0),round(x1),round(y1),col,3 if not back else 2)
            t.r(round(fx)-1,round(fy),5,2,shoe);t.r(round(fx)-1,round(fy)+2,5,1,'ink')
            if back:
                wheel(t,rw,gy,5,ph);wheel(t,fw,gy,5,ph)
                for q in((rw,gy,13,26),(13,26,cx,cy),(rw,gy,cx,cy),(cx,cy,24,26),(13,26,24,25)):t.l(*q,frame)
                t.l(24,23,fw,gy,frame2,1);t.r(23,22,5,2,'ink');t.r(11,24,6,2,'ink');t.r(2,25,8,1,'grey2')
                if bag:t.r(2,18,8,7,'ink');t.r(3,19,6,5,'wood3');t.r(3,21,6,1,'wood2')
        up=np.zeros((40,36,4),np.uint8);ox=14-w//2+1
        up[4:4+top.shape[0],ox:ox+w]=top;m=up[...,3]>0;base=np.asarray(t.i).copy();base[m]=up[m]
        t.i=Image.fromarray(base);t.d=ImageDraw.Draw(t.i)
        # arm to the bars
        ac=tuple(int(v) for v in np.median(S[f'{n}_back'][14:19,3:5].reshape(-1,4)[:,:3],0));t.l(16,18,24,22,'ink',4);t.d.line((16,18,23,21),fill=ac+(255,),width=2);t.r(23,21,3,2,'skin')
        T[f'{n}_ride{ph}']=np.asarray(t.i)
def ride_fb(n,frame,leg):
    for v in('front','back'):
        a=S[f'{n}_{v}'];h,w=a.shape[:2];top=a[:h-8]
        for ph in range(2):
            t=A(24,40);c=12
            t.r(c-2,27,4,12,'ink');t.r(c-1,28,2,10,'grey2' if ph else 'grey');
            t.r(c-1,22,2,7,frame)
            for s_,x in((0,c-7),(1,c+3)):
                up=2 if s_==ph else 0;t.r(x,22,4,11-up,'ink');t.r(x+1,22,2,9-up,leg);t.r(x,32-up,4,3,'ink');t.r(x+1,32-up,2,2,'wood')
            m=Image.fromarray(top);t.i.alpha_composite(m,(c-w//2,4))
            if v=='front':t.r(c-8,22,16,2,'ink');t.r(c-7,22,3,1,'grey');t.r(c+4,22,3,1,'grey');t.r(c-1,23,3,3,'lit2')
            else:t.r(c-5,24,10,6,'ink');t.r(c-4,25,8,4,'wood3');t.r(c-1,30,2,2,'red')
            T[f'{n}_ride{v[0]}{ph}']=np.asarray(t.i)
ride_side('you','red','brick2','navy2','ink',bag=True);ride_fb('you','red','navy2')
ride_side('ansel','t3','t2','slate2','ink');ride_fb('ansel','t3','slate2')
# ---------- portraits & Marit's expressions ----------
for n in who[1:]:T[f'{n}_port']=S[f'{n}_port']
M=S['marit_port'];sk=M[35,40].copy();ink=np.array([0,0,0,255],np.uint8)
def px(a,x,y,c):a[y,x]=(np.array(rgb(c)+(255,),np.uint8) if isinstance(c,str) else c)
def eyes(kind):
    a=M.copy()
    a[28:33,29:39]=sk;a[28:33,44:51]=sk
    if kind=='shut':
        for x in range(30,38):px(a,x,31,ink)
        for x in range(45,50):px(a,x,31,ink)
        for x,y in((29,30),(38,30),(44,30),(50,30),(31,32),(48,32)):px(a,x,y,'brick2')
    if kind in('down','away'):
        dy=1 if kind=='down' else 0
        for x in range(29,39):px(a,x,28+dy,ink)
        for x in range(30,38):px(a,x,29+dy,ink)
        for x in range(45,51):px(a,x,28+dy,ink)
        for x in range(45,50):px(a,x,29+dy,ink)
        for y in range(30+dy,33):
            for x in range(31,37):px(a,x,y,'e6d6cc' if y>30+dy else 'b8a09c')
            for x in range(45,49):px(a,x,y,'e6d6cc' if y>30+dy else 'b8a09c')
        # she looks to our left, away from you
        for y in range(30+dy,33):
            for x in(31,32,33,34):px(a,x,y,'t2' if y>30+dy else ink)
            for x in(45,46,47):px(a,x,y,'t2' if y>30+dy else ink)
        px(a,31,31+dy,'white');px(a,45,31+dy,'white')
        
        if kind=='down':
            for x in(31,37,45,49):px(a,x,32,sk)
    return a
def mouth(a,kind):
    a=a.copy();a[40:45,35:47]=sk
    if kind=='flat':
        for x in range(38,46):px(a,x,42,'brick2')
        for x in range(40,44):px(a,x,44,'skin2')
    if kind=='talk':
        for x in range(38,45):px(a,x,41,'plum')
        for x in range(39,44):px(a,x,42,ink);px(a,x,43,'brick')
        for x in range(40,43):px(a,x,44,'skin2')
    if kind=='grin':
        for x in range(36,47):px(a,x,41,'plum')
        for x in(35,46):px(a,x,40,'plum')
        for x in range(38,45):px(a,x,42,'white')
        for x in range(39,44):px(a,x,43,'brick')
    return a
def blush(a):
    a=a.copy()
    for x,y in((31,36),(32,35),(33,36),(34,35),(35,36),(47,36),(48,35),(49,36)):px(a,x,y,'skin2')
    return a
sm=lambda a:a
E_={'warm':M,'shut':eyes('shut'),'talk':mouth(M,'talk'),'flat':mouth(M,'flat'),'away':mouth(eyes('away'),'flat'),'awaytalk':mouth(eyes('away'),'talk'),
 'down':eyes('down'),'downflat':mouth(eyes('down'),'flat'),'grin':blush(mouth(M,'grin')),'downsmile':blush(eyes('down')),'flatshut':mouth(eyes('shut'),'flat')}
for k,a in E_.items():T['marit_e_'+k]=a
# ---------- close-up workshop backdrop (84x112, shown at 2x) ----------
t=A(84,112,'wood')
for x in range(0,84,9):t.r(x,0,1,112,'wood2');t.r(x+1,0,1,112,'wood3') if x%18 else None
t.r(0,74,84,3,'wood2');t.r(0,77,84,35,'roof2')
t.r(55,14,26,38,'ink');t.r(57,16,22,34,'navy2');t.r(57,38,22,12,'t0')
for x,h in((60,9),(66,14),(73,8)):t.poly([(x-5,50),(x+5,50),(x,50-h-6)],'t1')
t.r(67,16,2,34,'wood3');t.r(57,31,22,2,'wood3');t.r(54,51,28,3,'wood3')
for cx,cy,r in((13,18,12),(37,9,13)):
    t.d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=rgb('ink')+(255,),width=2);t.d.ellipse((cx-r+2,cy-r+2,cx+r-2,cy+r-2),outline=rgb('grey')+(255,))
    for k in range(8):
        a=k*math.pi/8;t.l(cx-math.cos(a)*(r-3),cy-math.sin(a)*(r-3),cx+math.cos(a)*(r-3),cy+math.sin(a)*(r-3),'grey2')
    t.r(cx-1,cy-1,3,3,'white')
for x,h in((5,12),(10,9),(15,14),(20,8)):t.r(x,42,2,h,'grey');t.r(x-1,42,4,3,'red')
t.r(2,40,24,1,'ink')
t.r(46,0,1,10,'ink');t.poly([(39,16),(55,16),(50,9),(44,9)],'t2');t.r(41,16,13,2,'lit2')
T['shopbg']=t
# foreground: wheel in the truing stand
t=A(84,34)
t.d.ellipse((14,2,74,62),outline=rgb('ink')+(255,),width=4);t.d.ellipse((17,5,71,59),outline=rgb('grey')+(255,),width=1);t.d.ellipse((18,6,70,58),outline=rgb('ink')+(255,),width=1)
T['bigwheel']=t
# ---------- trestle scene ----------
B=[Image.open(f'{os.path.dirname(os.path.abspath(SRC))}/{q}_ban.png').convert('RGB') for q in('V',)][0]
t=A(168,74)
for y in range(74):
    for x in range(168):
        pk=max(0,58-abs(x-104)*.62);top=74-pk-6*math.sin(x*.09)*(.3)-10
        if y>top:
            d=y-top;sn=d<15-abs(x-104)*.32+3*math.sin(x*1.7);t.p(x,y,'white' if sn else ('slate' if (x-104)<-d*.25 else 'slate2'))
T['mtn']=t
t=A(168,40);r=np.random.default_rng(5)
xs=list(range(-4,172,7))
for x in xs:
    h=int(r.integers(16,34));c=x+int(r.integers(0,4))
    for y in range(h):
        hw=(y/h)*6*(.7+.3*((y%6)/6));
        for q in range(int(c-hw),int(c+hw)+1):t.p(q,40-h+y,'t1')
t.r(0,34,168,6,'t1');T['ridge']=t
t=A(48,16)
for y in(0,1):t.r(0,y,48,1,'wood3')
for x in range(0,48,6):t.r(x,2,5,3,'wood');t.r(x,5,5,1,'wood2')
t.r(0,6,48,2,'ink');t.r(0,8,48,5,'wood2');t.r(0,9,48,1,'wood');t.r(0,13,48,1,'ink')
T['trdeck']=t
t=A(48,150)
for x in(4,40):t.l(x,0,x+(-3 if x<20 else 3),150,'ink',5);t.l(x,0,x+(-3 if x<20 else 3),150,'wood',3);t.l(x-1,0,x-1+(-3 if x<20 else 3),150,'wood3',1)
for y in range(6,150,44):
    t.l(2,y,44,y+36,'wood2',2);t.l(44,y,2,y+36,'wood2',2);t.r(0,y+38,48,4,'ink');t.r(0,y+39,48,2,'wood')
T['trleg']=t
t=A(48,18);t.r(0,2,48,2,'wood3');t.r(0,4,48,1,'wood2');t.r(0,9,48,2,'wood3');t.r(0,11,48,1,'wood2')
for x in(2,26):t.r(x,0,3,18,'wood');t.r(x+2,0,1,18,'wood2')
T['trrail']=t
for i,c in enumerate(('gold','orange','rust')):
    t=A(4,4);t.r(1,0,2,4,c);t.r(0,1,4,2,c);T[f'leaf{i}']=t

# ==================== Vernonia, the trail and Hillsboro ====================
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))) if 'os' in globals() else None
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from font import glyphs as _gl
GL=_gl();META={'d':{},'w':{},'h':{}}
def tx(t,x,y,s,c='ink'):
    for ch in s:
        g=GL.get(ch)
        if not g:x+=3;continue
        for j,r_ in enumerate(g):
            for i,v in enumerate(r_):
                if v=='#':t.p(x+i,y+j,c)
        x+=len(g[0])+1
    return x
def tw(s):return sum(len(GL[c][0])+1 if c in GL else 3 for c in s)-1
C.update(yel='e8c25c',yel2='c99a3c',barn='9c3a30',barn2='7a2a28',conc='a8a49c',conc2='86837e',conc3='c4c0b4',pink='d8788c',mag='b8446c',vio='7a5a9c',
 moss='5c7a3c',straw='e0c070',snow='f4f6fb',snow2='c8d4ec',rk='6c7ca8',rk2='505e8c',hz='8ea6cc')
def shade(c,f):
    r=rgb(c);return '%02x%02x%02x'%tuple(max(0,min(255,int(v*f))) for v in r)
def bld(name,w,wh=32,rh=22,wall='cream',roof='slate',siding='h',door=.5,doorc='brick2',style='gable',awn=None,sg=None,sgc=('cream','ink'),floors=1,porch=None,extra=None,ww=10):
    wall2=shade(wall,.84);roof2=shade(roof,.78)
    for lit in(0,1):
        t=A(w+8,rh+wh);X=4;W=[]
        if style=='gable':
            t.r(X,rh,w,wh,wall)
            for y in range(rh):
                ins=max(0,int((rh-1-y)*.42));t.r(ins,y,w+8-2*ins,1,roof if (y//2)%2 else roof2)
                for x in range(ins+(y//4%2)*3,w+8-ins,6):t.p(x,y,roof2)
            t.r(0,rh-2,w+8,2,roof2);top=rh
        else:
            t.r(X,4,w,rh+wh-4,wall);top=rh if floors==1 else 10
            t.r(X-2,2,w+4,4,roof);t.r(X-2,6,w+4,1,roof2);t.r(X-1,0,w+2,2,shade(roof,1.15))
        y0=8 if style!='gable' else rh
        if siding=='h':
            for y in range(y0+3,rh+wh,4):t.r(X,y,w,1,wall2)
        elif siding=='v':
            for x in range(X+4,X+w,5):t.r(x,y0,1,rh+wh-y0,wall2)
        elif siding=='b':
            for y in range(y0,rh+wh,3):
                t.r(X,y,w,1,wall2)
                for x in range(X+(y//3%2)*3,X+w,6):t.p(x,y+1,wall2)
        t.r(X,rh+wh-3,w,3,'grey2');t.r(X,y0,2,rh+wh-y0-3,shade(wall,1.08));t.r(X+w-2,y0,2,rh+wh-y0-3,wall2)
        dx=X+int(w*door)-6;dy=rh+wh-23;t.r(dx-1,dy-1,14,24,'ink');t.r(dx,dy,12,23,doorc);t.r(dx+2,dy+2,8,8,'lit' if lit else 'glass');t.r(dx+2,dy+13,8,7,shade(doorc,.8));t.p(dx+9,dy+12,'gold')
        def win(x,y,a,b):
            window(t,x,y,a,b,bool(lit));W.append([x+a//2+1,y+b//2+1])
        n=max(1,(w-14)//2//(ww+5))
        for side in(0,1):
            a,b=(X+3,dx-3) if side==0 else (dx+15,X+w-3);k=(b-a+3)//(ww+5)
            if k>0:
                gap=(b-a-k*ww)/(k+1)
                for i in range(k):win(int(a+gap+(ww+gap)*i),rh+wh-22,ww,11)
        for f in range(1,floors):
            k=w//(ww+8);gap=(w-k*ww)/(k+1)
            for i in range(k):win(int(X+gap+(ww+gap)*i),rh+wh-22-20*f,ww,11)
        if awn:
            ay=rh+wh-28
            for x in range(X-1,X+w+1):
                q=awn[(x//5)%2];t.r(x,ay,1,5,q);t.p(x,ay+5,shade(q,.75))
        if sg:
            ww_=tw(sg)+6;sx=(w+8-ww_)//2;sy=(rh+wh-41 if style!='gable' else max(3,rh-14))
            t.r(sx-1,sy-1,ww_+2,13,'ink');t.r(sx,sy,ww_,11,sgc[0]);tx(t,sx+3,sy+2,sg,sgc[1])
        if porch:
            py=rh+wh-3;t.r(X-3,rh-1,w+6,5,roof);t.r(X-3,rh+4,w+6,1,roof2)
            for x in(X-1,X+w//3,X+2*w//3,X+w-2):t.r(x,rh+4,2,wh-4,porch)
            t.r(X-2,py-6,dx-X-1,1,porch);t.r(dx+14,py-6,X+w-dx-13,1,porch)
        if extra:extra(t,lit,rh,wh)
        T[name+('_n' if lit else '')]=outline(t)
    META['d'][name]=dx+7;META['w'][name]=W
def chim(x):
    def f(t,lit,rh,wh):t.r(x,0,7,11,'brick2');t.r(x-1,0,9,2,'ink')
    return f
# Vernonia
bld('v_june',68,34,22,'cream','brick','h',.5,'brick2','gable',('red','white'),"JUNE'S BREAD",extra=chim(60))
def shedx(t,lit,rh,wh):
    t.r(44,31,26,23,'ink');t.r(45,32,24,22,'wood2');t.r(45,32,24,9,'orange' if lit else 'wood');t.r(45,32,24,3,'lit' if lit else 'wood3');t.r(45,50,24,4,'wood')
    for cx in(51,62):t.d.ellipse((cx-4,35,cx+4,43),outline=rgb('navy')+(255,))
    t.r(47,46,20,2,'wood3')
bld('v_marit',68,32,22,'wood3','slate','v',.22,'wood2','gable',None,'BIKES',extra=shedx);META['w']['v_marit']=[[58,42]]
bld('v_hard',74,34,20,'brick','roof2','b',.5,'navy2','flat',('t2','cream'),'HARDWARE',('t1','cream'))
bld('v_coffee',58,34,20,'t2','roof','h',.32,'wood3','flat',None,'LITTLE BEAR',('ink','gold'))
bld('v_thrift',66,34,20,'pink','plum','h',.66,'cream','flat',('gold','cream'),'SECOND WIND',('cream','mag'))
bld('v_cuts',44,34,20,'slate','navy2','h',.3,'red','flat',None,'CUTS',('white','red'))
bld('v_market',84,34,20,'yel','brick2','h',.5,'wood2','flat',('red','cream'),'CORNER MARKET',('red','cream'))
bld('v_hall',78,38,20,'conc3','slate2','b',.5,'wood2','flat',None,'CITY HALL',floors=1)
bld('v_museum',88,30,30,'yel','moss','h',.5,'brick2','gable',None,None,porch='cream')
bld('v_school',118,54,16,'brick','roof2','b',.5,'gold','flat',None,None,floors=2)
bld('v_cabin',56,30,26,'wood','moss','h',.35,'t2','gable',None,None,porch='wood2',extra=chim(46))
for i,(wl,rf,sd,dr) in enumerate((('tan','roof','h',.7),('slate','plum','h',.3),('g2','slate','v',.5),('cream','brick2','h',.35),('hz','slate2','h',.6),('barn','roof2','v',.45),('white','t1','h',.5),('yel2','slate2','h',.3))):
    bld(f'home{i}',48+(i*7)%13,28+(i%3)*2,22+(i%2)*4,wl,rf,sd,dr,('brick2','gold','cream','navy2')[i%4],extra=chim(38) if i%2 else None)
# mill fuel shed: roofless concrete, painted all over
t=A(104,64);t.r(0,8,104,56,'conc');t.r(0,8,104,3,'conc3')
r=np.random.default_rng(5)
for x in range(104):
    q=int(4+3*math.sin(x*.21)+r.integers(0,3));t.d.rectangle((x,0,x,q+3),fill=(0,0,0,0))
for x in(8,34,60,86):t.r(x,24,11,24,'ink');t.r(x+1,25,9,23,'t0')
for _ in range(260):t.p(r.integers(0,104),r.integers(12,64),('conc2','conc3')[r.integers(2)])
for (x,y,w_,h_,c) in((1,40,7,14,'mag'),(20,30,12,12,'wat2'),(46,34,13,18,'gold'),(72,28,13,14,'vio'),(98,30,6,20,'orange')):
    for k in range(h_):t.r(x+(k%3),y+k,w_-(k%2)*2,1,c if (k//3)%2 else shade(c,1.25))
tx(t,20,50,'STILL','pink');tx(t,48,40,'HERE','ink');tx(t,72,52,'1924','cream')
for x in range(0,104,5):t.r(x,61-(x*7)%4,2,3+(x*7)%4,'t3')
for x,y in((12,10),(50,11),(80,9)):
    for k in range(10):t.r(x+(k%3)-1,y+k,3,1,('t2','t3')[k%2])
T['fuelshed']=outline(t)
# Banks and farmland
bld('b_cafe',62,34,20,'hz','brick2','h',.5,'wood2','flat',('wat','cream'),'TRAIL CAFE',('cream','navy'))
bld('b_store',70,34,20,'cream','t1','h',.5,'t2','flat',('t2','cream'),'GROCERY',('t1','cream'))
def barn(name,wall,big=1):
    for lit in(0,1):
        w,h=(96,84) if big else (70,64);t=A(w,h);rf=int(h*.5);w2=shade(wall,.8)
        for y in range(rf):
            k=y/rf;half=(w*.24+(w*.18)*(k/.45)) if k<.45 else w*.42+(w*.08)*((k-.45)/.55);t.r(int(w/2-half),y,int(half*2),1,'slate2' if y%3 else 'slate')
        t.r(5,rf-14,w-10,h-rf+14,wall)
        for y in range(rf-14):
            half=(w*.42)*(y/(rf-14))*.98;t.r(int(w/2-half)+3,y+3,max(0,int(half*2)-6),1,wall)
        for x in range(8,w-5,5):t.r(x,12,1,h-12,w2)
        a=22 if big else 16;t.r(w//2-a-1,h-34,a*2+2,34,'white');t.r(w//2-a+1,h-32,a*2-2,32,('lit' if lit else 'wood2') if big else w2)
        if big and lit:t.r(w//2-a+1,h-32,a*2-2,6,'lit2');t.r(w//2-a+1,h-10,a*2-2,10,'wood3')
        if big and not lit:
            for q in(w//2-a+1,):t.l(q,h-32,q+a*2-3,h-1,'white');t.l(q+a*2-3,h-32,q,h-1,'white')
        t.r(w//2-5,16,10,10,'white');t.r(w//2-4,17,8,8,'lit' if lit else 'ink')
        T[name+('_n' if lit else '')]=outline(t);META['d'][name]=w//2+1;META['w'][name]=[[w//2,h-16],[w//2,22]]
barn('barn0','barn');barn('barn1','wood',0)
t=A(24,70);t.r(0,12,24,58,'conc3');t.d.ellipse((0,0,23,24),fill=rgb('conc')+(255,));t.r(0,12,5,58,'white');t.r(18,12,6,58,'conc')
for y in range(18,70,8):t.r(0,y,24,1,'conc2')
T['silo']=outline(t)
for lit in(0,1):
    t=A(76,40);t.r(0,10,76,30,'wat3');t.d.pieslice((0,0,75,30),180,360,fill=rgb('snow2')+(255,))
    for x in range(0,76,9):t.r(x,4,1,36,'white')
    t.r(0,24,76,1,'white');t.r(2,30,72,9,'t3')
    for x in range(3,72,4):t.p(x,30,('pink','gold','red','cream')[x%4]);t.p(x+1,31,'t4')
    if lit:t.r(2,16,72,8,'lit2')
    t.r(33,18,11,22,'ink');t.r(34,19,9,21,'snow2');T['green'+('_n' if lit else '')]=outline(t)
META['d']['green']=39;META['w']['green']=[[20,22],[56,22]]
# Hillsboro
def courts(t,lit,rh,wh):
    cx=t.w//2;t.poly([(cx-34,18),(cx+34,18),(cx,2)],'white');t.poly([(cx-26,16),(cx+26,16),(cx,5)],'conc3');t.r(cx-34,18,68,4,'white')
    for x in(-30,-18,-9,6,15,27):t.r(cx+x,22,4,rh+wh-28,'white');t.r(cx+x+3,22,1,rh+wh-28,'conc3')
    t.r(cx-36,rh+wh-6,72,3,'conc3');t.r(cx-39,rh+wh-3,78,3,'white')
bld('h_court',138,58,26,'conc3','conc2','b',.5,'wood2','flat',None,None,floors=3,extra=courts)
def marq(t,lit,rh,wh):
    t.r(8,rh+4,t.w-16,14,'ink');t.r(9,rh+5,t.w-18,12,'cream');tx(t,(t.w-tw('BARN DANCE SAT'))//2,rh+7,'BARN DANCE SAT','red')
    for x in range(9,t.w-9,4):t.p(x,rh+4,'lit2' if lit else 'gold');t.p(x,rh+17,'lit2' if lit else 'gold')
    t.r(t.w//2-7,-2,14,rh+4,'mag');t.r(t.w//2-6,0,12,rh+1,'red')
    for k,ch in enumerate('VEN'):tx(t,t.w//2-2,1+k*8,ch,'lit2')
bld('h_theatre',92,40,28,'tan','brick2','b',.5,'gold','flat',None,None,extra=marq)
bld('h_bike',62,36,24,'brick','slate2','b',.3,'t2','flat',('wat2','white'),'SPOKES',('cream','navy'),2)
bld('h_out',70,36,24,'conc3','t1','b',.5,'orange','flat',('t2','t3'),'OUTFITTER',('t0','cream'),2)
bld('h_taco',56,34,20,'orange','wat','h',.6,'wat2','flat',('pink','gold'),'TAQUERIA',('wat2','cream'))
bld('h_salon',52,36,24,'vio','navy2','b',.35,'gold','flat',None,'PARLOR',('ink','pink'),2)
bld('h_rec',58,36,24,'slate2','ink','b',.6,'red','flat',('ink','grey'),'RECORDS',('gold','ink'),2)
bld('h_brick',66,38,24,'brick2','roof2','b',.4,'wood2','flat',('gold','brick'),None,('cream','ink'),2)
def steep(t,lit,rh,wh):
    cx=t.w//2;t.r(cx-10,0,20,rh+8,'conc2')
    for y in range(4,rh+8,5):t.r(cx-10,y,20,1,'conc')
    t.poly([(cx-12,6),(cx+12,6),(cx,-6)],'slate2');t.d.ellipse((cx-5,12,cx+5,22),fill=rgb('lit' if lit else 'wat2')+(255,),outline=rgb('ink')+(255,));t.l(cx,12,cx,22,'ink');t.l(cx-5,17,cx+5,17,'ink')
bld('h_arts',84,36,34,'conc','slate2','b',.5,'brick2','gable',None,None,extra=steep)
bld('h_nature',86,32,20,'wood3','t1','v',.5,'cream','flat',None,'WETLANDS',('t1','cream'),porch=None)
def hang(t,lit,rh,wh):
    t.r(14,rh-2,t.w-28,wh+2,'ink');t.r(16,rh,t.w-32,wh,'lit' if lit else 'slate2');t.r(16,rh+wh-9,t.w-32,9,'conc')
    t.r(30,rh+12,46,7,'white');t.r(48,rh+8,10,20,'red');t.r(52,rh+4,3,10,'wat2')
bld('h_hangar',110,38,24,'hz','slate','v',.12,'gold','gable',None,'GRAHAM AERO',('white','navy'),extra=hang)
t=A(34,74);t.r(10,24,14,50,'conc3');t.r(10,24,4,50,'white');t.poly([(2,8),(32,8),(27,26),(7,26)],'wat2');t.r(1,4,32,5,'slate2');t.r(12,0,2,6,'grey');t.r(4,14,26,1,'white')
for x in(12,20):t.l(x,9,x,25,'white')
T['ctower']=outline(t)
for lit in(0,1):
    t=A(190,70);t.r(0,12,190,58,'snow2');t.r(0,12,190,3,'white');t.r(0,28,190,3,'wat2')
    for x in range(6,184,12):
        for y in(36,50):t.r(x,y,8,6,('lit' if (x*y)%5 else 'wat3') if lit else 'glass')
    for x in(20,60,100,150):t.r(x,2,12,11,'grey');t.r(x+3,0,6,3,'grey2')
    t.r(88,46,16,24,'ink');t.r(89,47,14,23,'lit2' if lit else 'wat3');tx(t,120,17,'CHIPWORKS','navy');T['h_plant'+('_n' if lit else '')]=outline(t)
META['d']['h_plant']=97;META['w']['h_plant']=[[30,45],[70,45],[120,45],[160,45]]
# MAX train and station
t=A(120,34);t.r(0,4,120,24,'white');t.r(0,20,120,6,'wat');t.r(0,17,120,3,'orange');t.r(4,7,112,9,'glass')
for x in(20,56,92):t.r(x,7,10,19,'snow2');t.r(x+1,8,3,14,'glass');t.r(x+6,8,3,14,'glass')
t.r(58,2,4,28,'ink');t.r(0,28,120,3,'ink');t.r(40,0,12,4,'grey2')
for x in(12,44,72,104):t.r(x,28,8,4,'grey2')
T['max']=outline(t)
t=A(70,34);t.r(0,0,70,6,'t1');t.r(0,6,70,2,'t0')
for x in(6,60):t.r(x,8,3,26,'grey2')
t.r(16,24,34,4,'wood3');t.r(18,28,2,6,'ink');t.r(46,28,2,6,'ink');t.r(20,10,28,11,'wat');tx(t,24,12,'MAX','white');T['station']=outline(t)
# trees with names
def giant(name,w,h,seed,ramp):
    r=np.random.default_rng(seed);t=A(w,h);c=w/2;th=int(h*.2)
    t.r(int(c-w*.1),h-th-10,int(w*.2),th+10,'rust');
    for k in range(int(c-w*.1),int(c+w*.1),2):t.r(k,h-th-10,1,th+10,'brick2')
    for k in range(5):t.r(int(c-w*.1)-k//2,h-5+k,int(w*.2)+k,1,'brick2')
    for y in range(h-th):
        f=y/(h-th);half=(w*.48)*math.sin(min(1,f*1.12+.05)*math.pi*.52)**.8*(.86+.14*math.sin(f*34))
        if f>.9:half*=(1-(f-.9)*5)
        for x in range(int(c-half),int(c+half)):
            u=(x-c)/max(1,half);v=2.1-u*-.7-.9*((f*9)%1)+r.uniform(-.8,.8);t.p(x,y,ramp[int(np.clip(v,0,4))])
    T[name]=outline(t)
giant('sequoia',46,112,3,['t0','t1','t2','moss','t3']);giant('redwood',40,96,8,['t0','t0','t1','t2','t3'])
giant('oak',54,58,5,['t1','moss','g1','yel2','gold']);giant('hazel',26,28,6,['t1','t2','g1','g2','g3'])
# Mount Hood, drawn from the banner's blue peak
def peak(w,h,seed):
    r=np.random.default_rng(seed);t=A(w,h);cx=w*.47;L=[]
    rid=[(-.9,.0),(-.45,.35),(-.12,.7),(.16,.55),(.5,.3),(.95,.0)];n=np.cumsum(r.uniform(-1,1,(h,8)),0)
    for y in range(h):
        k=y/h;l=cx-(k**1.18)*w*.47-n[y,0]*.5;rr=cx+(k**1.1)*w*.53+n[y,1]*.5
        for x in range(int(l),int(rr)):
            u=(x-cx)/max(1,(rr-l)/2);z=u*3.1+n[y,2]*.25+math.sin(y*.22+u*5)*.35;sun=(math.sin(z*2.4)+u*1.3)>-.15
            snow=k<.42+.2*math.sin(x*.33)+.16*math.sin(x*.13+2)+(.1 if sun else 0)
            c=('snow' if sun else 'snow2') if snow else (('hz' if sun else 'rk') if k<.8+.08*math.sin(x*.4) else ('rk' if sun else 'rk2'))
            if snow and not sun and r.random()<.12:c='hz'
            t.p(x,y,c)
    return t
T['hood']=peak(190,84,4)
def rdg(w,h,seed,c,c2):
    r=np.random.default_rng(seed);t=A(w,h);x=0;base=np.interp(np.arange(w),np.linspace(0,w,9),np.r_[r.uniform(.2,.6,8),0]);base[-1]=base[0]
    for x in range(w):t.r(x,int(h*base[x]),1,h,c)
    for _ in range(w//3):
        x=int(r.integers(0,w));q=int(r.integers(6,13));y=int(h*base[min(w-1,x)])-q+3
        for k in range(q+2):t.r(x-k//3,y+k,1+2*(k//3),1,c if r.random()<.8 else c2)
    return t
T['rdg0']=rdg(195,40,1,'8a9cc0','9cacd0');T['rdg1']=rdg(195,46,2,'54749c','6484a8');T['rdg2']=rdg(195,60,3,'2f5a66','3c6a70')
# outdoors props
t=A(30,24);t.poly([(15,0),(0,23),(29,23)],'orange');t.poly([(15,0),(29,23),(20,23)],'rust');t.poly([(14,6),(9,23),(19,23)],'ink');t.poly([(14,6),(14,23),(19,23)],'wood2');t.l(15,0,15,3,'cream');T['tent']=outline(t)
t=A(44,34);t.r(0,0,44,34,'orange');t.r(2,2,40,30,'gold');t.r(4,4,36,26,'rust');T['tentin']=t
for i in range(3):
    t=A(20,20)
    for a in range(0,360,45):
        x=9+math.cos(math.radians(a))*8;y=14+math.sin(math.radians(a))*4;t.r(round(x),round(y),3,3,'grey2');t.p(round(x),round(y),'grey')
    t.l(5,16,15,13,'wood',2);t.l(5,13,15,16,'wood2',2)
    for k,(c,hh) in enumerate((('orange',11),('gold',8),('lit2',4))):
        for x in range(-4+k,5-k):
            q=int((hh-abs(x)*1.6)+((x*7+i*5)%3));
            if q>0:t.r(10+x,15-q,1,q,c)
    T[f'fire{i}']=outline(t)
t=A(20,20)
for a in range(0,360,45):t.r(round(9+math.cos(math.radians(a))*8),round(14+math.sin(math.radians(a))*4),3,3,'grey2')
t.l(5,16,15,13,'ink',2);T['firepit']=outline(t)
t=A(12,10);t.r(1,5,10,4,'grey2');t.r(0,3,12,2,'grey');t.r(3,0,6,3,'red');T['stove']=outline(t)
t=A(12,14);t.r(1,6,10,3,'wat2');t.r(1,0,10,6,'wat');t.l(1,9,3,13,'grey2');t.l(10,9,8,13,'grey2');T['campchair']=outline(t)
t=A(7,11);t.r(1,3,5,6,'lit');t.r(2,4,2,3,'lit2');t.r(0,9,7,2,'ink');t.r(1,2,5,1,'ink');t.r(2,0,3,1,'grey');T['lantern']=outline(t)
t=A(34,20);t.r(2,0,30,7,'wood3');t.r(2,7,30,2,'wood');t.r(0,12,34,3,'wood3');t.r(7,9,2,10,'wood2');t.r(25,9,2,10,'wood2');T['picnic']=outline(t)
t=A(28,30);t.r(2,8,3,22,'wood2');t.r(23,8,3,22,'wood2');t.r(3,8,22,15,'cream');t.r(0,0,28,6,'t1');t.r(2,5,24,3,'t2')
for x,y,c in((5,10,'gold'),(12,10,'pink'),(18,11,'wat3'),(6,16,'white'),(13,17,'orange'),(19,17,'gold')):t.r(x,y,5,5,c);t.r(x+1,y+2,3,1,'ink')
T['kiosk']=outline(t)
t=A(18,28);t.r(8,4,3,24,'wat2');t.r(2,2,14,4,'wat2');t.r(1,5,3,5,'grey');t.r(14,5,3,5,'grey');t.r(4,26,11,2,'wat');t.r(11,12,5,8,'orange');T['fixit']=outline(t)
t=A(12,20);t.r(3,6,6,14,'conc');t.r(1,3,10,5,'conc3');t.r(3,4,6,2,'wat3');t.p(8,2,'grey');T['tap']=outline(t)
t=A(38,28);t.r(2,12,34,14,'conc');t.d.ellipse((0,14,37,27),fill=rgb('conc')+(255,));t.d.ellipse((3,15,34,24),fill=rgb('wat2')+(255,));t.r(17,4,4,14,'conc3')
for k in range(-7,8,2):t.r(19+k,int(4+k*k*.22),1,int(12-k*k*.18),'wat3')
T['fount']=outline(t)
for i,c in enumerate(('red','wat2','t3','gold')):
    t=A(40,34);t.r(3,8,2,26,'wood2');t.r(35,8,2,26,'wood2');t.r(2,20,36,10,'wood3');t.r(2,28,36,6,'wood')
    for x in range(40):t.r(x,2+(0 if 3<x<36 else 2),1,8,c if (x//5)%2 else 'white');t.p(x,10,shade(c,.7) if (x//5)%2 else 'conc3')
    for x in range(4,36,4):
        q=(('orange','gold','red'),('cream','tan','wood3'),('t3','red','vio'),('pink','gold','mag'))[i][x//4%3];t.r(x,18,3,4,q);t.p(x,17,shade(q,1.2))
    T[f'stall{i}']=outline(t)
def flowerrow(name,cs,w=48):
    t=A(w,16);r=np.random.default_rng(len(cs));t.r(0,10,w,6,'wood2');t.r(0,13,w,2,'wood')
    for x in range(1,w-3,4):
        c=cs[(x//4)%len(cs)];y=int(r.integers(1,5));t.r(x+1,y+3,1,9-y,'t2');t.r(x,y+6,3,2,'t3');t.r(x,y,3,3,c);t.p(x+1,y+1,'lit2');t.p(x+1,y,shade(c,1.2))
    T[name]=t
flowerrow('dahl0',['mag','red','pink']);flowerrow('dahl1',['gold','orange','rust']);flowerrow('dahl2',['white','cream','pink']);flowerrow('dahlx',['vio','plum','vio'],32);flowerrow('dahlb',['wood3','wood','moss'],32)
t=A(48,18)
for x in range(0,48,5):t.r(x+1,3,2,15,'g1');t.r(x,1,3,4,'straw');t.l(x,8,x+4,5,'g2');t.l(x+3,12,x-1,9,'g2')
T['corn']=t
t=A(9,8);t.d.ellipse((0,1,8,7),fill=rgb('orange')+(255,));t.r(2,1,1,6,'rust');t.r(6,1,1,6,'rust');t.r(4,0,1,2,'t2');T['pumpkin']=outline(t)
t=A(18,14);t.d.ellipse((0,0,17,13),fill=rgb('straw')+(255,));t.d.ellipse((4,3,13,10),outline=rgb('yel2')+(255,));T['bale']=outline(t)
for n_,c in(('chant','gold'),('berry','vio')):
    if n_=='chant':
        t=A(11,8)
        for x in(0,5,8):t.r(x,2,3,2,'gold');t.r(x+1,4,1,3,'tan');t.p(x,1,'orange')
        T['chant']=outline(t)
    else:
        t=bush(9,22,14)
        im=t.copy()
        for x,y in((5,5),(9,8),(13,4),(16,8),(8,11),(14,11)):im[y,x]=rgb('vio')+(255,);im[y,x+1]=rgb('plum')+(255,)
        T['berry']=im;T['berry_e']=t
t=A(54,30);t.r(2,16,50,5,'red');t.r(2,20,50,2,'brick2');t.r(24,4,3,13,'grey2');t.r(12,3,27,3,'wood3');t.r(12,2,27,1,'tan')
for x in(6,38):t.d.ellipse((x,18,x+10,28),fill=rgb('ink')+(255,));t.d.ellipse((x+2,20,x+8,26),outline=rgb('grey')+(255,));t.p(x+5,23,'white')
T['handcar']=outline(t)
t=A(70,36);t.r(0,8,70,18,'rust');t.r(0,8,70,2,'orange')
for x in range(3,70,7):t.r(x,10,1,16,'brick2')
for x in(8,50):t.d.ellipse((x,24,x+9,33),fill=rgb('ink')+(255,));t.d.ellipse((x+2,26,x+7,31),outline=rgb('grey2')+(255,))
for x in range(2,68,6):t.r(x,5-(x%4),4,5,'t3')
T['railcar']=outline(t)
for i in range(2):
    t=A(16,16);r=np.random.default_rng(i+4)
    for x in range(1,15,2):
        q=int(r.integers(7,14));t.r(x,16-q,1,q,('g2','t3','straw')[x%3]);
        if x%3==0:t.r(x,16-q-1,2,4,'wood')
    T[f'reed{i}']=t
for i in range(2):
    t=A(14+i*6,10+i*4);t.d.ellipse((0,0,t.w-1,t.h+2),fill=rgb('conc2')+(255,));t.d.ellipse((2,0,t.w-6,t.h-3),fill=rgb('conc')+(255,));t.r(3,1,4,1,'conc3');T[f'rock{i}']=outline(t)
for i in range(2):
    t=A(14,12);r=np.random.default_rng(i)
    for a in range(5):
        x1=int(7+(a-2)*3);t.l(7,11,x1,3+abs(a-2)*2,('t2','t3','g2')[a%3]);t.p(x1,2+abs(a-2)*2,'t4')
    T[f'fern{i}']=t
t=A(20,8);t.l(1,5,18,3,'wood',4);t.r(0,3,3,5,'tan');t.r(6,2,8,1,'t3');T['log']=outline(t)
t=A(12,10);t.r(1,3,10,7,'wood');t.d.ellipse((0,0,11,5),fill=rgb('tan')+(255,));t.p(5,2,'wood');T['stump']=outline(t)
t=A(50,18);t.r(0,4,50,14,'white');t.r(20,0,10,18,'white');t.r(22,1,6,9,'glass');t.r(0,8,50,2,'red');t.r(46,2,4,8,'red');t.r(30,10,14,2,'grey');T['planeside']=outline(t)
t=A(46,42);t.r(20,4,7,34,'white');t.r(2,14,42,8,'white');t.r(2,14,42,2,'red');t.r(14,34,19,4,'white');t.r(21,8,5,6,'glass');t.r(17,2,13,2,'grey');T['plane']=outline(t)
t=A(40,34);t.r(2,12,36,20,'wood3')
for x in range(2,38,4):t.r(x,12,1,20,'wood')
t.r(6,17,28,4,'ink');t.r(0,8,40,5,'moss');t.r(2,4,36,5,'t1');T['blind']=outline(t)
t=A(30,22);t.r(13,8,4,14,'wood');t.r(0,0,30,11,'wood3');t.r(1,1,28,9,'wood');T['signb']=outline(t)
for nm,s1,s2 in(('sg_vern','VERNONIA','POP. 2,151'),('sg_ander','ANDERSON','PARK'),('sg_lake','VERNONIA','LAKE'),('sg_hawk','HAWKINS','PARK'),('sg_stub','STUB','STEWART'),('sg_hood','OVERLOOK','ON FOOT'),('sg_bux','BUXTON','TRESTLE'),('sg_banks','BANKS','MILE 0'),('sg_hill','HILLSBORO',''),('sg_nobike','WALK YOUR','BIKE'),('sg_wet','JACKSON','BOTTOM'),('sg_teo','DAHLIAS','')):
    w=max(tw(s1),tw(s2))+8;t=A(w,34 if s2 else 24);hh=22 if s2 else 12;t.r(4,hh,3,99,'wood2');t.r(w-7,hh,3,99,'wood2');t.r(0,0,w,hh,'wood');t.r(1,1,w-2,hh-2,'t1' if nm!='sg_nobike' else 'red')
    tx(t,(w-tw(s1))//2,3,s1,'cream');s2 and tx(t,(w-tw(s2))//2,12,s2,'gold' if nm!='sg_nobike' else 'cream');T[nm]=outline(t)
# animals
def beast(name,w,h,parts):
    for i in range(2):
        t=A(w,h)
        for p_ in parts:
            x,y,a,b,c=p_[:5];
            if len(p_)>5:x+=p_[5]*i;y+=(p_[6] if len(p_)>6 else 0)*i
            t.r(x,y,a,b,c)
        T[f'{name}{i}']=outline(t)
beast('elk',26,24,[(6,9,14,7,'path2'),(6,9,14,2,'tan'),(4,10,3,3,'cream'),(19,5,4,8,'wood',0,2),(20,3,5,4,'wood2',0,3),(7,16,2,8,'wood2'),(17,16,2,8,'wood2'),(11,16,2,7,'wood2',1),(19,0,1,4,'cream',0,3),(24,0,1,4,'cream',0,3)])
beast('deer',18,18,[(4,7,9,5,'tan'),(3,7,2,2,'white'),(12,3,3,6,'tan',0,3),(13,2,4,3,'path2',0,4),(5,12,1,6,'wood'),(11,12,1,6,'wood')])
beast('heron',12,20,[(3,7,6,5,'slate'),(3,7,6,1,'hz'),(8,2,2,6,'hz',0,1),(8,1,3,2,'white',0,1),(10,2,2,1,'gold',0,1),(5,12,1,8,'wood3'),(7,12,1,8,'wood3')])
beast('duck',10,7,[(1,3,7,3,'path2'),(6,1,3,3,'t2'),(9,2,1,1,'gold'),(2,4,4,1,'wood',1)])
beast('cat',12,10,[(2,4,6,4,'orange'),(7,2,4,4,'orange'),(7,1,1,1,'orange'),(10,1,1,1,'orange'),(1,1,1,5,'rust',-1),(3,8,1,2,'rust'),(6,8,1,2,'rust')])
beast('crow',8,6,[(1,2,5,3,'ink'),(5,1,2,2,'navy2',0,1),(7,2,1,1,'grey',0,1)])
beast('salmon',14,5,[(1,1,10,3,'red'),(10,0,3,5,'t2',0,0),(0,2,1,1,'t2')])
# ---------- indoors ----------
def it(name,w,h,ps,ol=True):
    t=A(w,h)
    for p_ in ps:
        if callable(p_):p_(t)
        else:t.r(*p_)
    T[name]=outline(t) if ol else t;return t
it('i_counter',16,22,[(0,0,16,9,'wood3'),(0,8,16,1,'tan'),(0,9,16,13,'wood'),(2,12,12,8,'wood2')],False)
it('i_glass',32,26,[(0,0,32,26,'wood2'),(1,1,30,6,'snow2'),(1,7,30,12,'glass')]+[(3+i*7,9,5,3,'tan') for i in range(4)]+[(3+i*7,14,5,3,('wood3','gold','rust','cream')[i]) for i in range(4)])
it('i_oven',40,40,[(0,0,40,40,'brick'),(0,0,40,3,'brick2'),(8,16,24,16,'ink'),(10,20,20,11,'orange'),(12,25,16,6,'gold'),(6,13,28,3,'conc'),(14,0,12,4,'conc2')]+[(x+(y//4%2)*4,y,1,4,'brick2') for y in range(3,40,4) for x in range(0,40,8) if y<12 or y>32])
def shelf(name,cs,w=32,h=36,wood='wood'):
    r=np.random.default_rng(len(cs)+w);ps=[(0,0,w,h,wood),(2,2,w-4,h-4,shade(wood,.6))]
    for y in(12,23,h-2):ps.append((1,y,w-2,2,shade(wood,1.2)))
    for y in(12,23,h-2):
        x=3
        while x<w-5:
            a=int(r.integers(2,6));b=int(r.integers(4,9));ps.append((x,y-b,a,b,cs[int(r.integers(len(cs)))]));x+=a+int(r.integers(0,2))
    it(name,w,h,ps)
shelf('i_bread',['tan','wood3','gold','rust','cream']);shelf('i_books',['red','wat2','t2','gold','plum','cream']);shelf('i_tools',['grey','red','grey2','orange','wat2']);shelf('i_cans',['red','gold','t3','wat2','cream','orange']);shelf('i_vinyl',['ink','mag','gold','wat2','slate','red']);shelf('i_parts',['grey','ink','grey2','red'],32,36,'slate2')
it('i_rack',34,34,[(1,3,32,2,'grey'),(2,3,2,31,'grey2'),(30,3,2,31,'grey2')]+[(5+i*5,5,4,17+(i%2)*4,('red','wat2','gold','t2','pink')[i]) for i in range(5)])
it('i_table',26,20,[(0,0,26,11,'wood3'),(0,11,26,2,'wood'),(3,13,3,7,'wood2'),(20,13,3,7,'wood2')])
it('i_tablec',26,20,[(0,0,26,11,'wood3'),(0,11,26,2,'wood'),(3,13,3,7,'wood2'),(20,13,3,7,'wood2'),(6,2,4,4,'white'),(7,3,2,2,'wood2'),(16,3,6,4,'cream')])
it('i_chair',11,15,[(1,0,9,7,'wood'),(1,7,9,3,'wood3'),(1,10,2,5,'wood2'),(8,10,2,5,'wood2')])
it('i_bench',44,26,[(0,0,44,10,'wood3'),(0,10,44,2,'wood'),(2,12,4,14,'wood2'),(38,12,4,14,'wood2'),(5,2,8,3,'grey'),(17,1,3,7,'red'),(24,3,10,3,'orange'),(37,2,4,4,'grey2')])
def wh2(t):wheel(t,12,12,10,1)
it('i_wheel',25,34,[(11,20,3,14,'t2'),(5,31,15,3,'t2'),wh2])
def hb(t):
    wheel(t,8,16,7,1);wheel(t,30,16,7,2);t.l(8,16,14,7,'wat2',2);t.l(14,7,25,7,'wat2',2);t.l(14,7,19,16,'wat2',2);t.l(8,16,19,16,'wat2',2);t.l(19,16,25,7,'wat2',2);t.l(25,5,30,16,'wat2',2);t.r(11,4,6,2,'ink');t.r(23,3,6,2,'ink')
it('i_bike',38,26,[hb])
it('i_saw',36,26,[(0,4,36,12,'grey'),(0,16,36,3,'grey2'),(3,19,4,7,'ink'),(29,19,4,7,'ink'),(17,0,3,8,'white'),(8,6,22,1,'grey2')])
it('i_barber',18,24,[(2,0,14,11,'red'),(1,10,16,5,'red'),(1,14,16,2,'brick2'),(7,16,4,5,'grey'),(3,21,12,3,'grey2'),(0,8,3,5,'grey')])
it('i_mirror',22,26,[(0,0,22,26,'gold'),(2,2,18,22,'wat3'),(4,4,3,12,'white')])
it('i_piano',40,30,[(0,0,40,14,'ink'),(0,14,40,5,'white'),(0,19,40,11,'navy')]+[(x,14,1,3,'ink') for x in range(3,40,4)])
it('i_bed',28,40,[(0,0,28,6,'wood'),(1,6,26,30,'cream'),(1,16,26,20,'wat2'),(1,16,26,3,'wat3'),(3,8,10,6,'white'),(15,8,10,6,'white'),(0,36,28,4,'wood')])
it('i_stove',22,30,[(0,8,22,18,'ink'),(3,12,16,9,'orange'),(5,15,12,6,'gold'),(8,0,5,9,'grey2'),(2,26,4,4,'ink'),(16,26,4,4,'ink')])
it('i_plant',14,24,[(3,16,8,8,'rust'),(1,6,5,10,'t2'),(8,4,5,12,'t3'),(5,0,4,16,'t2'),(2,3,3,5,'t4')])
it('i_case',34,26,[(0,0,34,14,'snow2'),(1,1,32,12,'hz'),(4,5,8,5,'wood'),(16,3,3,8,'grey'),(23,6,7,4,'gold'),(0,14,34,12,'wood2')])
it('i_desk',40,24,[(0,4,40,9,'wood3'),(0,13,40,11,'wood'),(5,0,8,6,'cream'),(20,0,4,8,'t2'),(18,0,8,3,'t3'),(28,5,8,4,'white')])
it('i_screen',34,28,[(0,14,34,14,'slate2'),(3,0,13,12,'ink'),(18,0,13,12,'ink'),(4,1,11,10,'t2'),(19,1,11,10,'wat'),(5,3,7,1,'t4'),(5,6,5,1,'t4'),(20,4,8,1,'wat3')])
it('i_sofa',40,22,[(0,0,40,10,'t2'),(0,10,40,7,'t3'),(0,6,5,14,'t2'),(35,6,5,14,'t2'),(3,19,3,3,'wood2'),(34,19,3,3,'wood2')])
it('i_hay',26,18,[(0,0,26,18,'straw'),(0,5,26,1,'yel2'),(0,12,26,1,'yel2'),(8,0,1,18,'wood3'),(17,0,1,18,'wood3')])
it('i_mic',10,28,[(4,4,2,22,'grey2'),(1,25,8,2,'ink'),(3,0,4,5,'ink')])
it('i_nest',60,34,[(4,10,52,20,'wood'),(0,15,60,12,'wood2')]+[(x,8+(x*5)%16,9,1,('wood3','tan','wood')[x%3]) for x in range(2,52,3)])
it('i_engine',30,30,[(8,6,14,14,'grey2'),(11,9,8,8,'grey'),(3,10,5,6,'grey'),(22,10,5,6,'grey'),(12,1,6,5,'grey'),(12,20,6,5,'grey'),(13,25,4,5,'wat2'),(5,28,20,2,'ink')])
it('i_fridge',22,36,[(0,0,22,36,'white'),(0,13,22,1,'grey'),(17,4,2,6,'grey'),(17,17,2,10,'grey'),(3,18,8,8,'wat3')])
it('i_radio',14,10,[(0,2,14,8,'wood'),(1,3,6,6,'wood2'),(9,4,3,3,'gold'),(11,0,1,3,'grey')])
it('i_pot',12,9,[(1,3,10,6,'grey2'),(0,2,12,2,'grey'),(4,0,4,2,'ink')])
it('i_flood',40,12,[(0,8,40,1,'grey2'),(2,3,7,1,'ink'),(12,3,5,1,'ink'),(20,2,10,3,'tan'),(33,3,6,1,'ink')],False)
for i,(a,b) in enumerate((('red','gold'),('wat2','cream'),('t2','tan'))):it(f'i_rug{i}',48,28,[(0,0,48,28,a),(3,3,42,22,b),(6,6,36,16,a),(12,10,24,8,b)],False)
it('i_mat',18,8,[(0,0,18,8,'brick2'),(2,2,14,4,'rust')],False)
for lit in(0,1):
    t=A(24,20);window(t,2,2,20,16,bool(lit));
    if not lit:t.r(3,3,18,14,'wat3');t.r(3,11,18,6,'t2');t.r(12,2,1,16,'cream');t.r(2,10,20,1,'cream')
    T['i_win'+('_n' if lit else '')]=t
# ---------- round four: fire, coffee, cabins ----------
def stones(t,x0,y0,w,h,seed=5,c=('conc','grey','conc2','grey2')):
    r=np.random.default_rng(seed)
    for j in range(0,h,5):
        x=-(j//5%2)*4
        while x<w:
            q=int(r.integers(6,10));a=max(0,x);b=min(w,x+q-1)
            if b>a:t.r(x0+a,y0+j,b-a,4,c[int(r.integers(4))]);t.r(x0+a,y0+j,b-a,1,shade(c[0],1.12))
            x+=q
t=A(44,42);t.r(0,8,44,34,'ink');stones(t,1,9,42,33);t.r(11,20,22,22,'ink');t.r(13,22,18,20,'plum');t.r(13,22,18,18,'ink');t.r(14,37,16,3,'wood2');t.r(16,35,12,2,'wood');t.r(0,6,44,4,'wood');t.r(0,6,44,1,'wood3');t.r(8,0,28,6,'ink');stones(t,9,0,26,6,9);t.r(5,2,4,4,'red');t.r(36,1,3,5,'wat2');T['i_hearth']=outline(t)
t=A(32,44);t.r(0,2,32,42,'wood2');t.r(1,3,30,40,'wood');t.r(3,6,26,34,'cream');t.r(5,7,22,8,'white');t.r(3,16,26,24,'red')
for y in range(16,40,6):
    for x in range(3,29,6):
        if (x//6+y//6)%2:t.r(x,y,min(6,29-x),6,'cream' if (x+y)%4 else 'gold')
t.r(3,16,26,2,'white');t.r(0,0,32,4,'wood3');t.r(0,40,32,4,'wood3');T['i_bunk']=outline(t)
t=A(34,24);t.r(0,20,34,3,'wood');t.r(0,9,34,2,'wood')
for i in range(5):
    c=('tan','wood2','red','cream','wat2')[i];t.r(1+i*7,12,5,8,c);t.r(1+i*7,12,5,2,'grey');t.r(2+i*7,15,3,3,'cream')
    if i<4:t.r(3+i*8,2,5,7,('cream','brick','wood3','t3')[i]);t.r(3+i*8,2,5,1,'white')
T['i_jars']=t
t=A(22,20);t.r(0,4,22,13,'grey');t.r(0,4,22,3,'white');t.r(2,0,5,4,'cream');t.r(9,0,5,4,'red');t.r(3,9,4,3,'ink');t.r(13,9,4,3,'ink');t.r(3,14,4,3,'cream');t.r(0,17,22,3,'grey2');t.p(19,6,'gold');T['i_press']=outline(t)
t=A(22,18)
for j,row in enumerate(((4,10,16),(1,7,13,18),(4,10,16))[::-1]):
    for x in row:
        t.d.ellipse((x-1,12-j*6,x+4,17-j*6),fill=rgb('tan')+(255,),outline=rgb('wood2')+(255,));t.p(x+1,14-j*6,'wood')
T['i_wood']=outline(t)
t=A(30,16);t.poly([(2,4),(12,0),(26,2),(29,9),(20,15),(5,13)],'ink');t.r(6,5,16,6,'plum');T['i_hole']=t
for n,(a,b,c) in dict(fir=('wood2','wood','t2'),hem=('grey2','wood2','t1'),alder=('conc2','grey','t3'),maple=('wood','tan','gold'),oak=('grey2','wood2','t4'),mad=('brick','orange','t2')).items():
    t=A(20,9);t.l(1,6,17,3,a,3);t.l(2,5,16,2,b,1);t.l(9,4,13,0,a,1);t.l(6,5,4,8,a,1);t.r(16,1,3,4,'path3');t.p(17,2,'wood');t.r(12,0,3,2,c);T['stk_'+n]=outline(t)
def smoke_(x):return chim(x)
bld('cab',60,30,28,'wood3','t1','h',.36,'red','gable',None,None,porch='wood',extra=chim(48))
def patch(ok):
    def f(t,lit,rh,wh):
        t.r(46,0,9,13,'ink');stones(t,47,1,7,12,3)
        if ok:t.poly([(18,4),(38,4),(42,18),(16,18)],'t3');t.l(18,4,16,18,'t4');t.l(16,18,42,18,'t2');t.p(17,18,'wat2')
        else:t.poly([(20,6),(33,5),(38,16),(24,17)],'ink');t.l(24,6,27,16,'wood2');t.l(32,6,32,15,'wood2')
    return f
bld('cabr',58,28,28,'wood2','moss','h',.36,'wood','gable',None,None,porch='wood2',extra=patch(0))
bld('cabh',58,28,28,'wood','moss','h',.36,'wat','gable',None,None,porch='wood3',extra=patch(1))
# item icons, 12x12
def ic(n,ps):it('it_'+n,12,12,ps)
ic('loaf',[(1,4,10,6,'tan'),(2,3,8,2,'gold'),(3,5,1,3,'wood3'),(6,5,1,3,'wood3')]);ic('parcel',[(1,2,10,9,'path2'),(1,2,10,2,'path3'),(5,2,2,9,'red'),(1,6,10,1,'red')]);ic('odd',[(1,2,10,9,'cream'),(5,2,2,9,'wat'),(1,6,10,1,'wat')])
ic('saw',[(0,3,8,4,'grey'),(8,2,3,6,'wood'),(0,7,8,1,'grey2')]);ic('water',[(4,0,4,2,'grey'),(3,2,6,10,'wat2'),(4,4,1,6,'wat3')]);ic('soup',[(1,4,10,5,'red'),(2,3,8,2,'orange'),(3,9,6,2,'brick2')]);ic('chant',[(2,2,8,4,'gold'),(4,6,4,5,'tan')]);ic('berry',[(3,3,3,3,'vio'),(6,4,3,3,'plum'),(4,6,4,4,'vio'),(5,1,2,2,'t3')])
ic('apple',[(2,3,8,7,'red'),(5,1,1,2,'wood'),(3,4,2,2,'pink')]);ic('taco',[(1,4,10,5,'gold'),(2,2,8,3,'t3'),(3,3,6,1,'red')]);ic('coffee',[(3,2,6,9,'cream'),(3,2,6,2,'wood2'),(3,6,6,2,'t2')]);ic('kit',[(1,3,10,7,'red'),(4,1,4,2,'ink'),(4,5,4,3,'white')]);ic('lube',[(4,1,3,3,'grey'),(3,4,5,8,'gold')]);ic('knob',[(3,3,6,6,'gold'),(5,4,1,3,'ink')]);ic('cedar',[(1,3,10,3,'rust'),(1,7,10,3,'tan')]);ic('tape',[(1,3,10,7,'ink'),(3,5,2,2,'white'),(7,5,2,2,'white')])
ic('rosin',[(2,4,8,5,'orange'),(3,5,3,1,'lit2')]);ic('bulb',[(3,0,6,7,'lit2'),(4,7,4,4,'grey')]);ic('bearing',[(2,2,8,8,'grey'),(4,4,4,4,'ink')]);ic('page',[(2,0,8,12,'cream'),(4,3,4,1,'ink'),(4,5,4,1,'ink'),(4,7,3,1,'ink')]);ic('feather',[(5,0,3,9,'hz'),(4,4,2,6,'slate'),(3,9,1,3,'white')]);ic('butter',[(1,4,10,5,'lit2'),(1,8,10,1,'gold')]);ic('socks',[(2,1,3,7,'red'),(2,7,5,3,'red'),(7,1,3,7,'red'),(7,7,5,3,'red')]);ic('stew',[(1,4,10,6,'ink'),(2,4,8,2,'orange'),(4,3,2,2,'gold')])
ic('beans',[(2,2,8,10,'tan'),(2,1,8,2,'wood3'),(4,5,4,4,'wood2'),(5,6,1,2,'cream')]);ic('wood',[(1,3,10,3,'wood'),(1,3,3,3,'tan'),(2,7,10,3,'wood2'),(2,7,3,3,'tan')]);ic('flask',[(4,0,4,3,'ink'),(3,3,6,9,'grey'),(3,5,6,1,'white'),(4,7,1,4,'white')])
ic('coin',[(2,2,8,8,'gold'),(4,4,2,4,'lit2')])
# generic people parts for lights: dithered ring sprite
def lamp(R_,name):
    a=np.zeros((R_*2,R_*2,4),np.uint8);B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
    for y in range(R_*2):
        for x in range(R_*2):
            d=math.hypot(x-R_+.5,y-R_+.5)/R_;v=max(0,1-d)**.8*4;q=int(v)+(1 if v-int(v)>B4[y%4,x%4] else 0)
            if q>0:a[y,x]=(255,255,255,min(255,q*58))
    T[name]=a
lamp(22,'L22');lamp(36,'L36');lamp(56,'L56')
# ---------- font (drawn in font.py) ----------
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from font import glyphs
G={32:3}
for ch,rows in glyphs().items():
    o=np.zeros((len(rows),len(rows[0]),4),np.uint8)
    for y,r_ in enumerate(rows):
        for x,v in enumerate(r_):
            if v=='#':o[y,x]=255
    T['f'+str(ord(ch))]=o;G[ord(ch)]=len(rows[0])+1
# ---------- pack ----------
items=[(k,(v.i if isinstance(v,A) else Image.fromarray(v)).convert('RGBA')) for k,v in T.items()]
items.sort(key=lambda q:(-q[1].height,-q[1].width));W=1024;x=y=rowh=0;pos={}
for k,i in items:
    if x+i.width>W:x=0;y+=rowh+1;rowh=0
    pos[k]=[x,y,i.width,i.height];x+=i.width+1;rowh=max(rowh,i.height)
at=Image.new('RGBA',(W,y+rowh));[at.paste(i,tuple(pos[k][:2])) for k,i in items]
q=at.quantize(255,method=Image.Quantize.FASTOCTREE) if False else at
q.save(OUT+'/atlas.png');json.dump({'f':pos,'m':META,'g':G,'c':{k:'#'+v for k,v in C.items()}},open(OUT+'/atlas.json','w'))
print(at.size,len(items))
