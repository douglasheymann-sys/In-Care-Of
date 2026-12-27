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
def shade(c,f):
    r=rgb(c);return '%02x%02x%02x'%tuple(max(0,min(255,int(v*f))) for v in r)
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
# THE RULER. People stand 29 to 35 px, so 17 px is a metre. Nothing below is drawn by eye:
# doors 36 (2.1 m), a storey 46 (2.7 m), a table 13, a bench seat 8, a car roof 25, lamp posts 52.
# Trees and big buildings are squeezed, evenly, so that a town still fits on a phone. See art-guide.md.
class K(A):
    '''Same drawing calls, coordinates multiplied by k. The pixels themselves stay one size.'''
    def __init__(s,w,h,k):
        s.k=k;super().__init__(round(w*k),round(h*k));s.d0=s.d;q=lambda v:round(v*k)
        class D:
            def ellipse(_,b,**o):s.d0.ellipse(tuple(q(v) for v in b),**o)
            def pieslice(_,b,a,c,**o):s.d0.pieslice(tuple(q(v) for v in b),a,c,**o)
        s.d=D()
    def r(s,x,y,w,h,c):
        q=lambda v:round(v*s.k);a,b=q(x),q(y);w,h=max(1,q(x+w)-a),max(1,q(y+h)-b);s.d0.rectangle((a,b,a+w-1,b+h-1),fill=rgb(c)+(255,))
    def l(s,x0,y0,x1,y1,c,w=1):s.d0.line(tuple(round(v*s.k) for v in(x0,y0,x1,y1)),fill=rgb(c)+(255,),width=w)
    def poly(s,pts,c):s.d0.polygon([(round(x*s.k),round(y*s.k)) for x,y in pts],fill=rgb(c)+(255,))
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
    """A conifer is a stack of drooping skirts: light on each shoulder, dark underneath, ragged at the hem."""
    r=np.random.default_rng(seed);w=int(h*.5)|1;c=w//2;t=A(w,h);trunk=max(4,h//11);tiers=max(5,h//9);ramp=['t0','t1','t2','t3','t4']
    t.r(c-1,h-trunk-3,4,trunk+3,'wood2');t.r(c-1,h-trunk-3,2,trunk+3,'wood')
    H_=h-trunk
    for i in range(tiers-1,-1,-1):
        top=int(H_*(i/tiers)**.94*.93);bot=int(H_*((i+1)/tiers)**.94)+3;hw=(.17+.83*((i+1)/tiers))*c;lean=r.uniform(-1,1)
        for x in range(-int(hw),int(hw)+1):
            a=abs(x)/hw;y0=top+int((bot-top)*a**1.25*.9);y1=min(H_,bot-int((a**2)*2)+int(r.integers(-1,2))-(1 if (x+i)%3==0 else 0))
            for y in range(y0,y1):
                k=(y-y0)/max(1,y1-y0);v=2.7-x/hw*1.15-k*1.9+r.uniform(-.5,.5)-(1-i/tiers)*-.25
                if y>=y1-1:v=0
                t.p(c+x+int(lean*a),y,ramp[int(np.clip(v+tone,0,4 if r.random()<.5 else 3))])
    return outline(t)
T['fir0'],T['fir1'],T['fir2']=fir(82,1),fir(66,2),fir(48,3)
def maple(w,h,seed,ramp=('brick2','rust','orange','gold')):
    r=np.random.default_rng(seed);t=A(w,h);th=int(h*.68);
    t.r(w//2-3,th-8,6,h-th+8,'wood');t.r(w//2+1,th-8,2,h-th+8,'wood2');t.r(w//2-4,h-3,8,3,'wood');t.l(w//2,th,w//2+8,th-11,'wood2',2)
    bl=[(w*.5,th*.42,w*.34),(w*.28,th*.6,w*.24),(w*.73,th*.58,w*.25),(w*.5,th*.72,w*.27)]
    for y in range(th+2):
        for x in range(w):
            b=max(((R-math.hypot(x-X,(y-Y)*1.05))/R,(X-x)*0+(Y-y)/R+(x-X)/R*.4) for X,Y,R in bl)
            if b[0]>.03+r.uniform(0,.1):
                v=1.5+b[1]*1.5+r.uniform(-.9,.9);t.p(x,y,ramp[int(np.clip(v,0,3))])
    return outline(t)
T['maple0'],T['maple1']=maple(56,70,11),maple(46,56,12,('rust','orange','gold','lit2'))
def bush(seed,w=20,h=13):
    r=np.random.default_rng(seed);t=A(w,h)
    for y in range(h):
        for x in range(w):
            if ((x-w/2+.5)/(w/2))**2+((y-h*.6)/(h*.62))**2<1-r.uniform(0,.12):t.p(x,y,['t0','t1','t2','t3','t4'][int(np.clip(2.6-(y-h*.4)/h*4+r.uniform(-1,1),0,4))])
    return outline(t)
T['bush0'],T['bush1']=bush(3,24,17),bush(4,18,13)
# ---------- buildings ----------
def window(t,x,y,w=9,h=9,lit=True):
    t.r(x-1,y-1,w+2,h+2,'ink');t.r(x,y,w,h,'cream');t.r(x+1,y+1,w-2,h-2,'lit' if lit else 'glass')
    if lit:t.r(x+1,y+1,w-2,2,'lit2')
    else:t.l(x+2,y+h-3,x+w-3,y+2,'slate')
    t.r(x+w//2,y,1,h,'cream');t.r(x,y+h//2,w,1,'cream')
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
# water tower
t=K(46,92,1.35);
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
t=A(13,52);t.r(5,12,3,40,'navy2');t.r(5,12,1,40,'slate2');t.r(3,46,7,6,'navy2');t.r(2,50,9,2,'ink');t.r(1,2,11,11,'ink');t.r(2,3,9,9,'lit2');t.r(6,3,1,9,'gold');t.r(3,0,7,3,'navy2');T['lamp']=outline(t)
t=A(30,18);t.r(2,10,2,8,'ink');t.r(26,10,2,8,'ink');t.r(1,0,28,3,'wood3');t.r(1,0,28,1,'tan');t.r(1,4,28,3,'wood3');t.r(1,4,28,1,'tan');t.r(0,9,30,4,'wood3');t.r(0,9,30,1,'tan');t.r(0,13,30,1,'wood2');T['bench']=outline(t)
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
def vehicle(w,h,body,body2,front=True,logs=False):
    """A car from the same high camera as everything else: bonnet, glass, roof, glass, boot. 1.8 m wide is 31 px."""
    t=A(w,h);hi=shade(body,1.18);lo=shade(body,.72)
    t.r(2,h-5,6,5,'ink');t.r(w-8,h-5,6,5,'ink')
    if logs:
        q=h-46
        for i in range(4):x=3+i*((w-6)//4);t.r(x,0,(w-6)//4-1,q+4,'wood3');t.r(x,0,2,q+4,'tan');t.r(x+(w-6)//4-2,0,1,q+4,'wood')
        for y in(10,q-10):t.r(1,y,w-2,2,'ink')
    y=h-46
    t.r(3,y+1,w-6,14,body2);t.r(4,y,w-8,2,shade(body2,1.2));t.r(3,y+2,1,12,shade(body2,1.2));t.r(w-4,y+2,1,12,shade(body2,.75))# roof
    t.poly([(4,y+15),(w-5,y+15),(w-3,y+24),(2,y+24)],'glass');t.r(3,y+15,1,9,body);t.r(w-4,y+15,1,9,lo);t.l(8,y+22,14,y+16,'slate',2);t.l(15,y+22,20,y+17,'slate')
    t.r(1,y+24,w-2,14,body);t.r(2,y+24,w-4,1,hi);t.r(6,y+26,1,10,hi);t.r(w-7,y+26,1,10,lo);t.r(1,y+36,w-2,6,lo)# bonnet and nose
    t.r(3,y+36,6,4,'lit2' if front else 'red');t.r(w-9,y+36,6,4,'lit2' if front else 'red')
    if front:t.r(11,y+37,w-22,3,'ink')
    else:t.r(w//2-5,y+37,10,4,'white')
    t.r(1,y+41,w-2,2,'grey');t.r(0,y+18,2,4,body);t.r(w-2,y+18,2,4,lo)
    return outline(t)
T['car_d']=vehicle(31,46,'wat2','wat');T['car_u']=vehicle(31,46,'gold','orange',front=False)
for _i,(_a,_b)in enumerate((('red','brick2'),('wat2','wat'),('cream','tan'))):
    # side on: wheels a fifth of its length, cabin set back, sill, one light from above
    t=A(56,25);lo=shade(_a,.72);hi=shade(_a,1.2)
    t.poly([(14,1),(33,1),(41,10),(9,10)],_b);t.r(14,0,20,2,shade(_b,1.2));t.poly([(16,3),(23,3),(23,10),(12,10)],'glass');t.poly([(26,3),(32,3),(38,10),(26,10)],'glass');t.l(14,9,18,4,'slate');t.l(28,9,31,4,'slate')
    t.r(1,10,54,6,_a);t.r(2,10,52,1,hi);t.r(0,12,56,6,_a);t.r(0,16,56,4,lo);t.r(24,10,1,8,lo);t.r(27,12,4,1,'ink');t.r(53,11,3,4,'lit2');t.r(0,11,3,4,'red');t.r(0,18,56,2,'grey2')
    for _x in(12,43):
        t.d.ellipse((_x-7,11,_x+7,25),fill=rgb('ink')+(255,));t.d.ellipse((_x-5,14,_x+5,24),fill=rgb('navy2')+(255,));t.d.ellipse((_x-3,16,_x+3,22),fill=rgb('grey')+(255,));t.r(_x-1,18,2,2,'ink')
    T['carside%d'%_i]=outline(t)
T['truck_d']=vehicle(35,96,'red','brick2',logs=True)
t=K(44,26,1.7);t.r(0,6,27,13,'grey2');t.r(0,4,27,3,'grey');t.r(28,3,14,16,'red');t.r(31,5,10,6,'glass');t.r(41,12,3,7,'brick2')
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
WS=1.15;DH,DW=36,14
X_=lambda x:round(x*WS)
def pane(t,x,y,w,h,lit,wares=None,seed=0):
    """Shop glass: one big sheet, a reflection, and something behind it."""
    t.r(x-1,y-1,w+2,h+2,'ink');t.r(x,y,w,h,'cream');t.r(x+1,y+1,w-2,h-2,'lit' if lit else 'glass')
    r=np.random.default_rng(seed+w);q=x+2
    while q<x+w-5:
        a=int(r.integers(3,6));b=int(r.integers(4,h//2));t.r(q,y+h-1-b,min(a,x+w-2-q),b,('tan','red','wat2','t3','gold','cream')[int(r.integers(6))] if lit else ('slate2','navy2','wood2','slate')[int(r.integers(4))]);q+=a+1
    if lit:t.r(x+1,y+1,w-2,3,'lit2')
    else:
        for k in range(h-4):
            for o in(0,1,4):
                a=x+w-4-k//2-o
                if x+1<=a<x+w-1:t.p(a,y+2+k,'slate')
    if w>=22:t.r(x+w//2,y,1,h,'cream')
def bld(name,w,wh=32,rh=22,wall='cream',roof='slate',siding='h',door=.5,doorc='brick2',style='gable',awn=None,sg=None,sgc=('cream','ink'),floors=1,porch=None,extra=None,ww=13,hh=None):
    """Every building in the game. Storeys, doors and sills come off the ruler; the caller only picks width, colour and character."""
    w=X_(w);wall2=shade(wall,.86);wall3=shade(wall,.68);roof2=shade(roof,.76);roof3=shade(roof,1.22);flat=style!='gable'
    shop=bool(awn or sg);wh=hh or ((60 if sg else 48)+42*(floors-1));rh=9 if flat else round(rh*1.35)
    for lit in(0,1):
        t=A(w+8,rh+wh);X=4;W=[];B=rh+wh
        t.r(X,rh,w,wh,wall)
        if siding=='h':
            for y in range(rh+4,B,4):t.r(X,y,w,1,wall2)
        elif siding=='v':
            for x in range(X+5,X+w,6):t.r(x,rh,1,wh,wall2)
        elif siding=='b':
            for y in range(rh+1,B,4):
                t.r(X,y,w,1,wall2)
                for x in range(X+(y//4%2)*4,X+w,8):t.r(x,y+1,1,3,wall2)
        t.r(X,rh,2,wh,shade(wall,1.1));t.r(X+w-4,rh,4,wh,wall2);t.r(X+w-1,rh,1,wh,wall3)
        t.r(X,B-4,w,4,'conc2');t.r(X,B-4,w,1,'conc')
        if not flat:
            for y in range(rh):
                ins=int((rh-1-y)*.42);t.r(ins,y,w+8-2*ins,1,roof)
                if y%5==4:t.r(ins,y,w+8-2*ins,1,roof2)
                else:
                    for x in range(ins+(y//5%2)*4,w+8-ins,8):t.p(x,y,roof2)
                t.r(w+8-ins-5,y,5,1,roof2)
            i0=int((rh-1)*.42);t.r(i0,0,w+8-2*i0,2,roof3);t.r(0,rh-3,w+8,1,roof3);t.r(0,rh-2,w+8,2,roof2)
        else:
            t.r(X-3,2,w+6,6,roof);t.r(X-3,2,w+6,1,roof3);t.r(X-3,8,w+6,1,roof2);t.r(X-1,0,w+2,2,roof3)
        t.r(X,rh,w,3,wall3)# the shadow under the eave does more for a wall than any amount of siding
        dx=X+int(w*door)-DW//2;dy=B-DH;t.r(dx-2,dy-2,DW+4,DH+2,'ink');t.r(dx-1,dy-1,DW+2,DH+1,'cream' if wall not in('cream','white','conc3') else wall3);t.r(dx,dy,DW,DH,doorc)
        gh=20 if shop else 10;t.r(dx+3,dy+4,DW-6,gh,'lit' if lit else 'glass')
        if lit:t.r(dx+3,dy+4,DW-6,2,'lit2')
        else:t.l(dx+4,dy+3+gh-2,dx+DW-5,dy+6,'slate')
        t.r(dx+3,dy+gh+7,DW-6,DH-gh-10,shade(doorc,.8));t.r(dx+DW-3,dy+DH//2+2,2,2,'gold');t.r(dx-2,B-2,DW+4,2,'conc3')
        def win(x,y,a=ww,b=16):
            window(t,x,y,a,b,bool(lit));t.r(x-2,y+b+1,a+4,2,shade(wall,1.15) if wall!='white' else 'conc3');t.r(x-2,y+b+3,a+4,1,wall3);W.append([x+a//2+1,y+b//2+1])
        for side in(0,1):
            a,b=(X+4,dx-5) if side==0 else (dx+DW+5,X+w-5);sp=b-a
            if sp<9:continue
            if shop:
                n=max(1,round(sp/38));g_=4;p=(sp-g_*(n-1))//n
                for i in range(n):
                    x=a+i*(p+g_);pane(t,x,B-34,p,21,lit,seed=i*3+side+len(name));t.r(x-1,B-12,p+2,7,wall3);t.r(x,B-11,p,5,wall2);W.append([x+p//2+1,B-22])
            else:
                n=max(1,sp//(ww+7));gap=(sp-n*ww)/(n+1)
                for i in range(n):win(int(a+gap+(ww+gap)*i),B-34)
        for f in range(1,floors):
            n=max(1,w//(ww+11));gap=(w-n*ww)/(n+1);y=B-(62 if sg else 50)-16-42*(f-1)+(0 if sg else 4)
            for i in range(n):win(int(X+gap+(ww+gap)*i),y)
        if awn:
            ay=B-43
            for x in range(X-2,X+w+2):
                q=awn[(x//6)%2];t.r(x,ay,1,6,q);t.p(x,ay,shade(q,1.12));t.r(x,ay+6,1,1+(x%6 not in(0,5)),shade(q,.78));
            t.r(X,ay+8,w,2,wall3)
        if porch:
            t.r(X-4,rh-1,w+8,5,roof);t.r(X-4,rh-1,w+8,1,roof3);t.r(X-4,rh+4,w+8,2,roof2);t.r(X,rh+6,w,2,wall3)
            for x in sorted({X-2,X+w-1,dx-8,dx+DW+5}):t.r(x,rh+5,3,wh-5,porch);t.r(x+2,rh+5,1,wh-5,shade(porch,.75))
            for a,b in((X,dx-8),(dx+DW+7,X+w)):
                t.r(a,B-16,b-a,2,porch);
                for x in range(a+3,b-1,4):t.r(x,B-14,1,12,porch)
            t.r(X-3,B-3,w+6,3,shade(porch,.85))
        if sg:
            ww_=tw(sg)+8;sx=(w+8-ww_)//2;sy=B-57-(6 if porch else 0);t.r(sx-1,sy-1,ww_+2,14,'ink');t.r(sx,sy,ww_,12,sgc[0]);t.r(sx,sy,ww_,1,shade(sgc[0],1.2));tx(t,sx+4,sy+3,sg,sgc[1])
        if extra:extra(t,lit,rh,wh)
        T[name+('_n' if lit else '')]=outline(t)
    META['d'][name]=dx+DW//2+1;META['w'][name]=W
def chim(x):
    def f(t,lit,rh,wh):
        a=X_(x);t.r(a,0,9,16,'brick2');t.r(a,0,3,16,'brick');t.r(a-1,0,11,3,'ink')
        for y in(6,10,14):t.r(a,y,9,1,'roof2')
    return f
# Vernonia
bld('v_june',68,34,22,'cream','brick','h',.5,'brick2','gable',('red','white'),"JUNE'S BREAD",extra=chim(60))
def shedx(t,lit,rh,wh):
    x=X_(40);B=rh+wh;w=t.w-x-9;t.r(x-1,B-39,w+2,38,'ink');t.r(x,B-38,w,36,'wood2');t.r(x,B-38,w,14,'orange' if lit else 'wood');t.r(x,B-38,w,4,'lit' if lit else 'wood3')
    for c in(x+9,x+25):t.d.ellipse((c-6,B-16,c+6,B-4),outline=rgb('ink')+(255,));t.d.ellipse((c-5,B-15,c+5,B-5),outline=rgb('grey')+(255,))
    t.l(x+9,B-10,x+14,B-19,'red',2);t.l(x+14,B-19,x+23,B-19,'red',2);t.l(x+14,B-18,x+17,B-10,'red',2);t.l(x+17,B-10,x+23,B-18,'red',2);t.l(x+22,B-22,x+25,B-10,'red',2);t.r(x+11,B-22,6,2,'ink');t.r(x+20,B-24,6,2,'ink');t.r(x,B-3,w,2,'conc')
bld('v_marit',72,32,22,'wood3','slate','v',.2,'wood2','gable',None,'BIKES',extra=shedx);META['w']['v_marit']=[[62,62]]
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
    bld(f'home{i}',48+(i*7)%13,28+(i%3)*2,22+(i%2)*4,wl,rf,sd,dr,('brick2','gold','cream','navy2')[i%4],extra=chim(38) if i%2 else None,floors=2 if i in(4,6) else 1)
# mill fuel shed: roofless concrete, painted all over
t=A(120,84);t.r(0,8,120,76,'conc');t.r(0,8,120,3,'conc3')
for y in range(18,84,11):t.r(0,y,120,1,'conc2')
r=np.random.default_rng(5)
for x in range(120):
    q=int(4+3*math.sin(x*.21)+r.integers(0,3));t.d.rectangle((x,0,x,q+3),fill=(0,0,0,0))
for x in(10,39,69,99):t.r(x,26,14,34,'ink');t.r(x+1,27,12,33,'t0')
for _ in range(420):t.p(r.integers(0,120),r.integers(12,84),('conc2','conc3')[r.integers(2)])
for (x,y,w_,h_,c) in((1,48,8,20,'mag'),(25,38,13,18,'wat2'),(54,42,14,24,'gold'),(84,36,14,20,'vio'),(114,40,6,26,'orange')):
    for k in range(h_):t.r(x+(k%3),y+k,w_-(k%2)*2,1,c if (k//3)%2 else shade(c,1.25))
tx(t,22,66,'STILL','pink');tx(t,55,52,'HERE','ink');tx(t,84,68,'1924','cream')
for x in range(0,120,5):t.r(x,81-(x*7)%4,2,3+(x*7)%4,'t3')
for x,y in((12,10),(50,11),(80,9)):
    for k in range(10):t.r(x+(k%3)-1,y+k,3,1,('t2','t3')[k%2])
T['fuelshed']=outline(t)
# Banks and farmland
bld('b_cafe',62,34,20,'hz','brick2','h',.5,'wood2','flat',('wat','cream'),'TRAIL CAFE',('cream','navy'))
bld('b_store',70,34,20,'cream','t1','h',.5,'t2','flat',('t2','cream'),'GROCERY',('t1','cream'))
def barn(name,wall,big=1):
    for lit in(0,1):
        w,h=(116,112) if big else (84,80);t=A(w,h);rf=int(h*.5);w2=shade(wall,.8)
        for y in range(rf):
            k=y/rf;half=(w*.24+(w*.18)*(k/.45)) if k<.45 else w*.42+(w*.08)*((k-.45)/.55);t.r(int(w/2-half),y,int(half*2),1,'slate2' if y%3 else 'slate')
        t.r(5,rf-14,w-10,h-rf+14,wall)
        for y in range(rf-14):
            half=(w*.42)*(y/(rf-14))*.98;t.r(int(w/2-half)+3,y+3,max(0,int(half*2)-6),1,wall)
        for x in range(8,w-5,6):
            y=int(max(4,abs(x-w/2)/(w*.41)*(rf-14))+4);t.r(x,y,1,h-y,w2)
        a,q_=(26,48) if big else (19,40);t.r(w//2-a-1,h-q_-2,a*2+2,q_+2,'white');t.r(w//2-a+1,h-q_,a*2-2,q_,('lit' if lit else 'wood2') if big else w2)
        if big and lit:t.r(w//2-a+1,h-q_,a*2-2,8,'lit2');t.r(w//2-a+1,h-12,a*2-2,12,'wood3')
        if big and not lit:
            for q in(w//2-a+1,):t.l(q,h-q_,q+a*2-3,h-1,'white',2);t.l(q+a*2-3,h-q_,q,h-1,'white',2)
        t.r(w//2-7,18,14,14,'white');t.r(w//2-6,19,12,12,'lit' if lit else 'ink')
        T[name+('_n' if lit else '')]=outline(t);META['d'][name]=w//2+1;META['w'][name]=[[w//2,h-20],[w//2,25]]
barn('barn0','barn');barn('barn1','wood',0)
t=K(24,70,1.4);t.r(0,12,24,58,'conc3');t.d.ellipse((0,0,23,24),fill=rgb('conc')+(255,));t.r(0,12,5,58,'white');t.r(18,12,6,58,'conc')
for y in range(18,70,8):t.r(0,y,24,1,'conc2')
T['silo']=outline(t)
for lit in(0,1):
    t=K(76,40,1.3);t.r(0,10,76,30,'wat3');t.d.pieslice((0,0,75,30),180,360,fill=rgb('snow2')+(255,))
    for x in range(0,76,9):t.r(x,4,1,36,'white')
    t.r(0,24,76,1,'white');t.r(2,30,72,9,'t3')
    t=t if True else t
    for x in range(4,92,4):t.p(x,39,('pink','gold','red','cream')[x%4]);t.p(x+1,41,'t4')
    if lit:t.r(2,16,72,8,'lit2')
    t.r(32,12,12,28,'ink');t.r(33,13,10,27,'snow2');t.r(34,14,8,16,'lit' if lit else 'glass');T['green'+('_n' if lit else '')]=outline(t)
META['d']['green']=50;META['w']['green']=[[26,28],[73,28]]
# Hillsboro
def courts(t,lit,rh,wh):
    cx=t.w//2;t.poly([(cx-44,30),(cx+44,30),(cx,6)],'white');t.poly([(cx-34,27),(cx+34,27),(cx,11)],'conc3');t.r(cx-44,30,88,5,'white');t.r(cx-44,35,88,2,'conc2')
    for x in(-40,-24,-13,9,20,36):t.r(cx+x,37,5,rh+wh-43,'white');t.r(cx+x+4,37,2,rh+wh-43,'conc2')
    t.r(cx-46,rh+wh-7,92,3,'conc3');t.r(cx-49,rh+wh-4,98,4,'white')
bld('h_court',138,58,26,'conc3','conc2','b',.5,'wood2','flat',None,None,floors=3,extra=courts)
def marq(t,lit,rh,wh):
    y=rh+wh-58;t.r(6,y,t.w-12,17,'ink');t.r(7,y+1,t.w-14,15,'cream');tx(t,(t.w-tw('BARN DANCE SAT'))//2,y+5,'BARN DANCE SAT','red')
    for x in range(7,t.w-7,4):t.p(x,y,'lit2' if lit else 'gold');t.p(x,y+16,'lit2' if lit else 'gold')
    t.r(6,y+17,t.w-12,2,shade('tan',.6));t.r(t.w//2-9,0,18,y-3,'mag');t.r(t.w//2-7,1,14,y-6,'red')
    for k,ch in enumerate('VEN'):tx(t,t.w//2-2,8+k*10,ch,'lit2')
bld('h_theatre',92,40,28,'tan','brick2','b',.5,'gold','flat',None,None,extra=marq,hh=92)
bld('h_bike',62,36,24,'brick','slate2','b',.3,'t2','flat',('wat2','white'),'SPOKES',('cream','navy'),2)
bld('h_out',70,36,24,'conc3','t1','b',.5,'orange','flat',('t2','t3'),'OUTFITTER',('t0','cream'),2)
bld('h_taco',56,34,20,'orange','wat','h',.6,'wat2','flat',('pink','gold'),'TAQUERIA',('wat2','cream'))
bld('h_salon',52,36,24,'vio','navy2','b',.35,'gold','flat',None,'PARLOR',('ink','pink'),2)
bld('h_rec',58,36,24,'slate2','ink','b',.6,'red','flat',('ink','grey'),'RECORDS',('gold','ink'),2)
bld('h_brick',66,38,24,'brick2','roof2','b',.4,'wood2','flat',('gold','brick'),None,('cream','ink'),2)
def steep(t,lit,rh,wh):
    cx=t.w//2;t.r(cx-14,14,28,rh-6,'conc2');t.r(cx-14,14,3,rh-6,'conc');t.r(cx+10,14,4,rh-6,shade('conc2',.8))
    for y in range(18,rh+8,6):t.r(cx-14,y,28,1,'conc')
    t.r(cx-14,rh+8,28,2,'ink');t.r(0,0,cx-16,0,'ink');t.poly([(cx-18,15),(cx+18,15),(cx,0)],'plum');t.l(cx,0,cx-18,15,shade('plum',1.3));t.d.ellipse((cx-8,19,cx+8,35),fill=rgb('lit' if lit else 'wat2')+(255,),outline=rgb('ink')+(255,));t.l(cx,19,cx,35,'ink');t.l(cx-8,27,cx+8,27,'ink')
bld('h_arts',84,36,34,'conc','slate2','b',.5,'brick2','gable',None,None,extra=steep)
bld('h_nature',86,32,20,'wood3','t1','v',.5,'cream','flat',None,'WETLANDS',('t1','cream'),porch=None)
def hang(t,lit,rh,wh):
    a,b=X_(20),t.w-X_(8);B=rh+wh;t.r(a-1,B-57,b-a+2,56,'ink');t.r(a,B-56,b-a,55,'lit' if lit else 'slate2');t.r(a,B-10,b-a,9,'conc');c=(a+b)//2
    t.r(c-42,B-38,84,8,'white');t.r(c-42,B-31,84,1,'grey');t.d.ellipse((c-9,B-44,c+9,B-14),fill=rgb('red')+(255,));t.r(c-7,B-42,14,8,'wat3');t.r(c-1,B-34,2,14,'grey');t.r(c-14,B-14,3,8,'ink');t.r(c+12,B-14,3,8,'ink')
bld('h_hangar',128,38,24,'hz','slate','v',.075,'gold','gable',None,None,('white','navy'),extra=hang,hh=64)
for q in('','_n'):
    im=Image.fromarray(T['h_hangar'+q]);t=A(im.width,im.height);t.i.paste(im,(0,0),im);k=tw('GRAHAM AERO')+10;x=(t.w-k)//2;t.r(x-1,8,k+2,16,'ink');t.r(x,9,k,14,'white');tx(t,x+5,13,'GRAHAM AERO','navy');T['h_hangar'+q]=np.asarray(t.i)
t=K(34,74,1.7);t.r(10,24,14,50,'conc3');t.r(10,24,4,50,'white');t.poly([(2,8),(32,8),(27,26),(7,26)],'wat2');t.r(1,4,32,5,'slate2');t.r(12,0,2,6,'grey');t.r(4,14,26,1,'white')
for x in(12,20):t.l(x,9,x,25,'white')
T['ctower']=outline(t)
for lit in(0,1):
    t=A(210,104);t.r(0,12,210,92,'snow2');t.r(0,12,210,4,'white');t.r(0,30,210,4,'wat2');t.r(0,34,210,2,shade('snow2',.8));t.r(204,16,6,88,shade('snow2',.85));t.r(0,100,210,4,'conc2')
    for x in range(8,200,16):
        for y in(42,70):t.r(x-1,y-1,13,16,'ink');t.r(x,y,11,14,('lit' if (x*y)%5 else 'wat3') if lit else 'glass');lit or t.l(x+2,y+11,x+8,y+3,'slate')
    for x in(24,70,118,170):t.r(x,2,16,11,'grey');t.r(x+4,0,8,3,'grey2')
    t.r(93,64,26,40,'ink');t.r(94,65,24,37,'lit2' if lit else 'wat3');t.r(105,65,2,37,'ink');t.r(90,60,32,4,'wat');tx(t,140,18,'CHIPWORKS','navy');T['h_plant'+('_n' if lit else '')]=outline(t)
META['d']['h_plant']=107;META['w']['h_plant']=[[30,60],[75,60],[135,60],[180,60]]
# MAX train and station
t=A(168,62);t.r(2,8,164,44,'white');t.r(2,8,164,3,shade('white',.9));t.r(2,38,164,10,'wat');t.r(2,35,164,3,'orange');t.r(2,48,164,4,'wat2');t.r(4,14,160,17,'glass');t.r(4,14,160,2,'navy')
for x in range(8,164,13):t.l(x,29,x+6,17,'slate')
for x in(26,56,102,132):
    t.r(x-1,12,16,40,'ink');t.r(x,13,14,38,'snow2');t.r(x+1,15,5,34,'glass');t.r(x+8,15,5,34,'glass');t.r(x+1,15,5,2,'wat3');t.r(x+8,15,5,2,'wat3')
t.r(81,6,6,48,'ink');t.r(82,6,1,48,'grey2');t.r(0,52,168,4,'ink');t.r(54,2,16,6,'grey2');t.r(58,0,8,2,'grey');t.r(100,3,26,5,'grey2');t.r(2,8,2,44,'conc3');t.r(164,8,2,44,'conc3');t.r(3,40,4,4,'lit2');t.r(161,40,4,4,'lit2')
for x in(16,58,96,138):t.r(x,56,14,5,'grey2');t.r(x+2,57,3,4,'ink');t.r(x+9,57,3,4,'ink')
T['max']=outline(t)
t=K(70,34,1.35);t.r(0,0,70,6,'t1');t.r(0,6,70,2,'t0')
for x in(6,60):t.r(x,8,3,26,'grey2')
t.r(16,24,34,4,'wood3');t.r(18,28,2,6,'ink');t.r(46,28,2,6,'ink');t.r(20,10,28,11,'wat');tx(t,39,17,'MAX','white');T['station']=outline(t)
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
giant('sequoia',56,150,3,['t0','t1','t2','moss','t3']);giant('redwood',46,130,8,['t0','t0','t1','t2','t3'])
T['oak']=maple(70,74,15,('t2','moss','g1','t4'));T['hazel']=maple(34,40,16,('t1','t2','g1','g3'))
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
t=A(42,30);t.poly([(14,2),(0,29),(27,29)],'orange');t.poly([(14,2),(33,0),(41,25),(27,29)],'rust');t.poly([(14,2),(33,0),(36,8),(18,11)],'orange');t.poly([(14,8),(7,29),(20,29)],'ink');t.poly([(14,8),(14,29),(18,29)],'wood2');t.l(14,2,0,29,'gold');t.l(14,2,33,0,'gold');t.l(20,12,27,29,'brick2');T['tent']=outline(t)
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
t=A(14,18);t.l(2,9,11,17,'grey2');t.l(11,9,2,17,'grey2');t.r(1,0,12,8,'wat');t.r(1,0,12,1,'wat3');t.r(1,8,12,4,'wat2');t.r(1,8,12,1,'wat3');t.r(0,6,2,3,'grey');t.r(12,6,2,3,'grey');T['campchair']=outline(t)
t=A(7,11);t.r(1,3,5,6,'lit');t.r(2,4,2,3,'lit2');t.r(0,9,7,2,'ink');t.r(1,2,5,1,'ink');t.r(2,0,3,1,'grey');T['lantern']=outline(t)
t=A(40,26);t.r(6,8,3,16,'wood2');t.r(31,8,3,16,'wood2');t.r(3,0,34,9,'wood3');t.r(3,0,34,1,'tan');t.r(3,3,34,1,'wood');t.r(3,6,34,1,'wood');t.r(3,9,34,2,'wood');t.r(0,14,40,4,'wood3');t.r(0,14,40,1,'tan');t.r(0,18,40,2,'wood2');T['picnic']=outline(t)
t=K(28,30,1.3);t.r(2,8,3,22,'wood2');t.r(23,8,3,22,'wood2');t.r(3,8,22,15,'cream');t.r(0,0,28,6,'t1');t.r(2,5,24,3,'t2')
for x,y,c in((5,10,'gold'),(12,10,'pink'),(18,11,'wat3'),(6,16,'white'),(13,17,'orange'),(19,17,'gold')):t.r(x,y,5,5,c);t.r(x+1,y+2,3,1,'ink')
T['kiosk']=outline(t)
t=K(18,28,1.2);t.r(8,4,3,24,'wat2');t.r(2,2,14,4,'wat2');t.r(1,5,3,5,'grey');t.r(14,5,3,5,'grey');t.r(4,26,11,2,'wat');t.r(11,12,5,8,'orange');T['fixit']=outline(t)
t=A(12,20);t.r(3,6,6,14,'conc');t.r(1,3,10,5,'conc3');t.r(3,4,6,2,'wat3');t.p(8,2,'grey');T['tap']=outline(t)
t=K(38,28,1.3);t.r(2,12,34,14,'conc');t.d.ellipse((0,14,37,27),fill=rgb('conc')+(255,));t.d.ellipse((3,15,34,24),fill=rgb('wat2')+(255,));t.r(17,4,4,14,'conc3')
for k in range(-7,8,2):t.r(19+k,int(4+k*k*.22),.7,int(12-k*k*.18),'wat3')
T['fount']=outline(t)
for i,c in enumerate(('red','wat2','t3','gold')):
    t=K(40,34,1.3);t.r(3,8,2,26,'wood2');t.r(35,8,2,26,'wood2');t.r(2,20,36,10,'wood3');t.r(2,28,36,6,'wood')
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
def lightplane(stripe,stripe2):
    # a four-seat high-wing, to the ruler: 8.3 m long (141 px), 2.7 m tall, 11 m of wing seen from 30 degrees up, so the span lies back into the picture
    t=A(146,96);d=t.d;W_,S_,D_=rgb('white')+(255,),rgb('wat3')+(255,),rgb('grey')+(255,)
    d.polygon([(66,2),(92,2),(92,30),(66,30)],fill=(206,214,226,255));d.line([(66,2),(66,30)],fill=D_)                      # far wing
    d.polygon([(6,18),(16,18),(27,45),(12,47)],fill=W_);d.polygon([(6,18),(10,18),(16,34),(9,36)],fill=rgb(stripe)+(255,))   # fin
    d.polygon([(6,40),(24,40),(24,46),(6,46)],fill=(206,214,226,255))                                                       # far tailplane
    d.polygon([(8,42),(60,30),(98,30),(108,38),(134,42),(137,50),(130,57),(96,62),(60,60),(10,49)],fill=W_)                  # body
    d.polygon([(10,47),(60,55),(96,58),(131,54),(130,57),(96,62),(60,60),(10,49)],fill=(196,206,220,255))
    d.polygon([(62,33),(96,33),(105,41),(62,41)],fill=rgb('glass')+(255,));
    for x in(74,86,96):d.line([(x,33),(x,41)],fill=W_)
    d.polygon([(64,34),(70,34),(66,40),(63,40)],fill=rgb('white')+(255,))
    d.polygon([(16,45),(62,48),(134,47),(135,50),(62,52),(14,47)],fill=rgb(stripe)+(255,));d.line([(16,48),(62,53),(130,52)],fill=rgb(stripe2)+(255,))
    d.rectangle((78,42,91,56),outline=(206,214,226,255));d.rectangle((88,49,89,50),fill=D_)                                  # door
    d.rectangle((137,45,141,51),fill=D_);d.rectangle((141,34,142,62),fill=rgb('ink')+(255,));d.rectangle((141,34,142,37),fill=rgb('gold')+(255,));d.rectangle((141,59,142,62),fill=rgb('gold')+(255,))
    d.line([(84,58),(80,68)],fill=D_,width=3);d.line([(126,56),(127,66)],fill=D_,width=2)                                    # legs
    for x,y in((79,70),(127,68),(92,65)):d.ellipse((x-5,y-5,x+5,y+5),fill=rgb('ink')+(255,));d.ellipse((x-2,y-2,x+2,y+2),fill=D_)
    d.line([(80,56),(78,82)],fill=D_,width=2)                                                                               # strut
    d.polygon([(64,31),(93,31),(93,88),(90,92),(68,92),(64,88)],fill=W_);d.line([(65,31),(65,90)],fill=(206,214,226,255),width=2);d.rectangle((66,60,68,88),fill=(196,206,220,255));d.rectangle((68,80,92,85),fill=rgb(stripe)+(255,));d.rectangle((92,31,93,88),fill=(240,246,252,255))   # near wing
    return outline(t)
T['planeside']=lightplane('red','orange');T['plane']=lightplane('wat2','wat3')[:,::-1]
t=K(40,34,1.35);t.r(2,12,36,20,'wood3')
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
def cervid(name,k,coat,mane,rump,horn):
    for i in range(2):
        w,h=round(38*k),round(40*k);t=A(w+2,h+2);q=lambda *v:tuple(round(z*k) for z in v);dn=9*i# head up, head down to graze
        legs=((9,24),(13,24),(25,24),(28,24))
        for j,(x,y) in enumerate(legs):
            a,b=q(x+(1 if (i and j%2) else 0),y);t.r(a,b,max(2,round(2.6*k)),h-b,shade(mane,.8 if j%2 else 1))
        t.d.ellipse(q(5,13,32,27),fill=rgb(coat)+(255,));t.d.ellipse(q(5,13,30,20),fill=rgb(shade(coat,1.14))+(255,));t.d.ellipse(q(7,16,31,26),fill=rgb(coat)+(255,));t.d.ellipse(q(4,14,10,23),fill=rgb(rump)+(255,))
        t.poly([q(24,15),q(31,20),q(34,9+dn*1.3),q(30,7+dn*1.3)],mane);t.poly([q(29,6+dn*1.5),q(33,5+dn*1.5),q(38,10+dn*1.5),q(36,12+dn*1.5),q(30,11+dn*1.5)],shade(coat,.95));t.p(*q(33,8+dn*1.5),'ink');t.r(*q(28,4+dn*1.5),max(1,round(3*k)),max(1,round(1.6*k)),mane)
        if horn:
            y=5+dn*1.5
            for a,b,c,d in((31,y,27,y-6),(27,y-6,29,y-13),(28,y-8,33,y-11),(28,y-4,33,y-7),(29,y-13,33,y-15)):t.l(*q(a,b+3,c,d+3),'cream',1)
        T[f'{name}{i}']=outline(t)
cervid('elk',1.12,'path2','wood','cream',True);cervid('deer',.78,'tan','path2','white',False)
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
it('i_counter',16,24,[(0,0,16,8,'wood3'),(0,0,16,1,'tan'),(0,7,16,2,'tan'),(0,9,16,1,'wood2'),(0,10,16,14,'wood'),(1,12,14,10,'wood2'),(2,13,12,8,'wood'),(0,23,16,1,'ink')],False)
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
TB=[(3,12,3,12,'wood2'),(22,12,3,12,'wood2'),(4,10,2,8,'roof2'),(22,10,2,8,'roof2'),(0,0,28,10,'wood3'),(0,0,28,1,'tan'),(1,3,26,1,'wood'),(1,6,26,1,'wood'),(0,10,28,3,'wood'),(0,13,28,1,'wood2')]
it('i_table',28,24,TB)
it('i_tablec',28,24,TB+[(6,3,5,4,'white'),(7,4,3,1,'wood2'),(11,4,1,2,'white'),(16,2,8,5,'cream'),(18,3,4,3,'tan')])
it('i_chair',12,18,[(1,0,2,18,'wood2'),(9,0,2,18,'wood2'),(1,1,10,2,'wood3'),(1,4,10,2,'wood3'),(0,8,12,5,'wood3'),(0,8,12,1,'tan'),(0,13,12,1,'wood2'),(0,13,2,5,'wood'),(10,13,2,5,'wood')])
it('i_bench',44,26,[(0,0,44,10,'wood3'),(0,10,44,2,'wood'),(2,12,4,14,'wood2'),(38,12,4,14,'wood2'),(5,2,8,3,'grey'),(17,1,3,7,'red'),(24,3,10,3,'orange'),(37,2,4,4,'grey2')])
def wh2(t):wheel(t,12,12,10,1)
it('i_wheel',25,34,[(11,20,3,14,'t2'),(5,31,15,3,'t2'),wh2])
def hb(t):
    wheel(t,8,16,7,1);wheel(t,30,16,7,2);t.l(8,16,14,7,'wat2',2);t.l(14,7,25,7,'wat2',2);t.l(14,7,19,16,'wat2',2);t.l(8,16,19,16,'wat2',2);t.l(19,16,25,7,'wat2',2);t.l(25,5,30,16,'wat2',2);t.r(11,4,6,2,'ink');t.r(23,3,6,2,'ink')
it('i_bike',38,26,[hb])
it('i_saw',36,26,[(0,4,36,12,'grey'),(0,16,36,3,'grey2'),(3,19,4,7,'ink'),(29,19,4,7,'ink'),(17,0,3,8,'white'),(8,6,22,1,'grey2')])
it('i_barber',18,24,[(2,0,14,11,'red'),(1,10,16,5,'red'),(1,14,16,2,'brick2'),(7,16,4,5,'grey'),(3,21,12,3,'grey2'),(0,8,3,5,'grey')])
it('i_mirror',22,26,[(0,0,22,26,'gold'),(2,2,18,22,'wat3'),(4,4,3,12,'white')])
it('i_piano',44,36,[(0,0,44,5,'wood'),(0,0,44,1,'wood3'),(0,5,44,12,'wood2'),(4,7,16,8,'roof2'),(24,7,16,8,'roof2'),(16,4,12,8,'cream'),(17,6,10,1,'ink'),(17,9,10,1,'ink'),(0,17,44,7,'ink'),(2,18,40,5,'white'),(0,24,44,10,'wood2'),(2,24,40,8,'roof2'),(0,24,3,12,'wood'),(41,24,3,12,'wood'),(19,31,2,3,'gold'),(23,31,2,3,'gold')]+[(x,18,2,3,'ink') for x in range(4,41,4)]+[(x,18,1,5,'conc') for x in range(3,42,3)])
it('i_bed',28,44,[(0,0,28,10,'wood'),(0,0,28,2,'wood3'),(2,3,24,6,'wood2'),(1,9,26,27,'cream'),(2,10,11,7,'white'),(15,10,11,7,'white'),(2,16,11,1,'conc3'),(15,16,11,1,'conc3'),(1,19,26,17,'wat2'),(1,19,26,4,'wat3'),(1,23,26,1,'wat'),(8,24,1,12,'wat'),(19,24,1,12,'wat'),(1,34,26,4,'wat'),(0,37,28,7,'wood'),(0,37,28,1,'wood3')])
it('i_stove',22,30,[(0,8,22,18,'ink'),(3,12,16,9,'orange'),(5,15,12,6,'gold'),(8,0,5,9,'grey2'),(2,26,4,4,'ink'),(16,26,4,4,'ink')])
it('i_plant',14,24,[(3,16,8,8,'rust'),(1,6,5,10,'t2'),(8,4,5,12,'t3'),(5,0,4,16,'t2'),(2,3,3,5,'t4')])
it('i_case',34,26,[(0,0,34,14,'snow2'),(1,1,32,12,'hz'),(4,5,8,5,'wood'),(16,3,3,8,'grey'),(23,6,7,4,'gold'),(0,14,34,12,'wood2')])
it('i_desk',42,28,[(0,5,42,9,'wood3'),(0,5,42,1,'tan'),(0,14,42,2,'wood'),(0,16,42,12,'wood2'),(2,17,11,4,'wood'),(2,22,11,5,'wood'),(29,17,11,4,'wood'),(29,22,11,5,'wood'),(7,18,2,1,'gold'),(7,24,2,1,'gold'),(34,18,2,1,'gold'),(34,24,2,1,'gold'),(15,17,12,11,'ink'),(5,3,9,7,'cream'),(6,5,7,1,'grey'),(6,7,5,1,'grey'),(20,0,2,8,'t1'),(17,0,8,3,'t3'),(29,7,9,5,'white')])
it('i_screen',34,28,[(0,14,34,14,'slate2'),(3,0,13,12,'ink'),(18,0,13,12,'ink'),(4,1,11,10,'t2'),(19,1,11,10,'wat'),(5,3,7,1,'t4'),(5,6,5,1,'t4'),(20,4,8,1,'wat3')])
it('i_sofa',44,26,[(3,0,38,12,'t2'),(3,0,38,2,'t3'),(21,2,1,9,'t1'),(3,11,38,6,'t3'),(3,11,38,1,'t4'),(21,11,1,6,'t2'),(3,17,38,5,'t1'),(0,5,6,17,'t2'),(0,5,6,3,'t3'),(38,5,6,17,'t2'),(38,5,6,3,'t3'),(2,22,3,3,'wood2'),(39,22,3,3,'wood2')])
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

# ---------- Forest Park and Linnton ----------
def mossy(x0,x1,seed=4):
    def f(t,lit,rh,wh):
        r=np.random.default_rng(seed)
        for _ in range(60):
            x=int(r.integers(x0,x1));y=int(r.integers(1,rh-2));t.r(x,y,int(r.integers(2,5)),1,('t2','t3','moss')[int(r.integers(3))])
        chim(x1-6)(t,lit,rh,wh)
    return f
bld('f_gate',60,34,20,'wood3','t1','v',.3,'gold','flat',('t2','cream'),'GATEHOUSE',('ink','cream'),porch=None)
bld('f_ranger',72,32,28,'g2','roof','h',.5,'wood2','gable',None,'RANGER',('t1','gold'),porch='wood3',extra=chim(60))
bld('f_shed',66,30,30,'wood2','moss','v',.35,'gold','gable',None,None,porch='wood',extra=mossy(6,60))
def mast(t,lit,rh,wh):
    t.r(46,0,1,rh,'grey');t.d.ellipse((40,2,52,14),fill=rgb('conc3')+(255,),outline=rgb('ink')+(255,));t.d.ellipse((44,6,48,10),fill=rgb('grey2')+(255,));t.r(8,0,1,rh-6,'grey');t.r(4,3,9,1,'grey');t.r(5,6,7,1,'grey')
bld('f_hut',54,32,24,'slate','t0','v',.4,'t3','flat',None,None,extra=mast)
def slabs(t,lit,rh,wh):
    for i,(x,h_) in enumerate(((5,12),(13,9),(19,14))):stones(t,x,rh+wh-h_-2,7,h_,3+i)
bld('f_yard',90,36,24,'conc2','slate2','b',.55,'wat2','flat',None,'STONEWORK',('cream','ink'),extra=slabs)
bld('f_slip',58,34,20,'wat2','brick2','h',.5,'cream','flat',('white','wat3'),'THE SLIP',('cream','navy'))
bld('f_store',68,34,20,'brick','t0','h',.5,'cream','flat',('gold','cream'),'RIDGE STORE',('cream','brick'))
bld('f_hall',70,36,26,'white','navy2','h',.5,'red','gable',None,'LINNTON',('navy2','cream'))
t=K(62,38,1.15);t.r(2,8,56,22,'orange');t.r(2,8,56,9,'cream');t.r(4,4,40,4,'cream');t.r(8,2,30,2,'grey')
t.r(46,10,10,8,'glass');t.r(8,10,12,8,'glass');t.r(24,10,18,20,'ink');t.r(25,11,16,19,'wood2');t.r(26,20,14,6,'red');t.r(26,18,6,3,'cream');t.r(54,24,6,5,'grey');t.r(58,19,2,3,'lit2')
for x in(8,44):t.d.ellipse((x,25,x+11,36),fill=rgb('ink')+(255,));t.d.ellipse((x+3,28,x+8,33),fill=rgb('grey')+(255,))
t.r(23,30,20,2,'grey2');T['van']=outline(t)
# the stone house: two storeys of moss, no roof since 1962
t=A(78,66);stones(t,4,8,70,58,11)
r=np.random.default_rng(8)
for x in range(78):
    q=int(3+4*math.sin(x*.17)+r.integers(0,3));t.d.rectangle((x,0,x,q+6),fill=(0,0,0,0))
for x,y,w_,h_ in((12,18,10,12),(34,16,10,12),(56,18,10,12),(12,40,10,13)):t.r(x,y,w_,h_,'ink');t.r(x+1,y+1,w_-2,h_-2,'t0')
t.d.pieslice((33,34,51,54),180,360,fill=rgb('ink')+(255,));t.r(33,44,19,22,'ink')
for _ in range(170):
    x=int(r.integers(4,72));y=int(r.integers(6,62));
    if t.i.getpixel((x,y))[3] and t.i.getpixel((x,y))[:3]!=rgb('ink'):t.r(x,y,int(r.integers(1,5)),1+int(r.integers(0,2)),('moss','t2','t3')[int(r.integers(3))])
for x in range(54,72,3):t.r(x,56-(x-54)//2,3,10+(x-54)//2,'conc2')
T['stonehouse']=outline(t)
t=A(44,24);t.r(2,4,4,20,'conc');t.r(38,4,4,20,'conc');t.r(4,9,36,3,'gold');t.r(4,16,36,2,'gold');t.l(6,17,37,10,'gold');t.r(18,6,9,8,'white');t.r(20,8,5,4,'t2');T['lgate']=outline(t)
t=A(30,34);t.r(3,10,3,24,'wood');t.r(24,10,3,24,'wood');t.r(4,9,22,16,'path3');t.poly([(0,9),(15,0),(29,9)],'wood2');t.r(6,12,18,1,'ink');t.r(6,15,14,1,'ink');t.r(6,18,17,1,'ink');t.r(6,21,10,1,'ink');T['lboard']=outline(t)
t=A(9,20);t.r(1,2,7,18,'conc3');t.r(2,0,5,3,'conc3');t.r(1,16,7,4,'conc');T['milep']=outline(t)
# St Johns Bridge: two green towers with pointed arches
t=A(46,120);c='t3';c2='t2'
for x in(4,32):t.r(x,18,10,102,c);t.r(x+7,18,3,102,c2);t.r(x,18,2,102,'t4');t.poly([(x+1,18),(x+9,18),(x+5,0)],c);t.r(x+4,0,2,18,c2)
for y in(28,62,92):
    t.r(14,y,18,5,c);t.r(14,y+5,18,2,c2)
    for k in range(9):t.r(14,y+7+k,max(0,9-k-1),1,c2);t.r(32-max(0,9-k-1),y+7+k,max(0,9-k-1),1,c2)
t.r(0,82,46,5,'conc');t.r(0,82,46,1,'conc3');t.r(20,6,6,3,'red');T['brtower']=outline(t)
t=K(58,40,1.5);t.d.ellipse((0,0,57,16),fill=rgb('conc3')+(255,));t.r(0,8,58,24,'white');t.d.ellipse((0,24,57,39),fill=rgb('white')+(255,));t.d.ellipse((2,1,55,14),fill=rgb('snow2')+(255,));t.r(8,14,1,20,'grey')
for y in range(15,34,3):t.r(6,y,5,1,'grey')
T['tank']=outline(t)
for nm,s1,s2 in(('sg_leif','LEIF ERIKSON','DRIVE'),('sg_wild','WILDWOOD','ON FOOT'),('sg_germ','GERMANTOWN','ROAD'),('sg_sky','SKYLINE','BLVD'),('sg_linn','LINNTON','POP. FEW'),('sg_salt','SALTZMAN','TO THE RIVER'),('sg_lane3','FIRELANE 3','TO SKYLINE'),('sg_corn','CORNELL RD','HILLSBORO'),('sg_scap','SCAPPOOSE RD','VERNONIA')):
    w=max(tw(s1),tw(s2))+8;t=A(w,34);t.r(4,22,3,99,'wood2');t.r(w-7,22,3,99,'wood2');t.r(0,0,w,22,'wood');t.r(1,1,w-2,20,'t1' if nm!='sg_wild' else 'red');tx(t,(w-tw(s1))//2,3,s1,'cream');tx(t,(w-tw(s2))//2,12,s2,'gold');T[nm]=outline(t)
it('i_racks',40,38,[(0,0,40,38,'wood2'),(2,2,36,34,'ink')]+[(2,8+i*8,36,1,'grey') for i in range(4)]+[(3+k*5,5+i*8,4,3,('gold','tan','cream','orange','path3')[(k+i)%5]) for i in range(4) for k in range(7)])
def reel(t):
    t.r(0,0,40,30,'grey2');t.r(1,1,38,28,'slate')
    for x in(3,22):t.d.ellipse((x,3,x+14,17),fill=rgb('cream')+(255,),outline=rgb('ink')+(255,));t.d.ellipse((x+5,8,x+9,12),fill=rgb('red')+(255,))
    t.r(8,18,24,2,'wood');t.r(4,22,10,5,'lit2');t.r(9,22,1,4,'red');t.r(20,23,3,3,'red');t.r(26,23,3,3,'t3');t.r(32,23,3,3,'gold')
it('i_reel',40,30,[reel])
it('i_slab',44,26,[(0,4,44,10,'conc3'),(0,14,44,3,'conc'),(3,17,6,9,'wood2'),(35,17,6,9,'wood2'),(8,2,10,5,'conc'),(24,0,3,8,'wood3'),(22,0,7,3,'grey2'),(34,5,6,3,'cream')])
it('i_map',44,32,[(0,0,44,32,'wood'),(2,2,40,28,'path3'),(20,2,4,28,'t3'),(24,2,6,28,'t2'),(32,2,6,28,'wat2'),(22,8,1,18,'red'),(8,12,8,1,'ink'),(6,20,10,1,'ink')])
it('i_shoes',36,22,[(0,0,36,3,'wood'),(0,10,36,3,'wood'),(0,19,36,3,'wood')]+[(2+i*7,5+(i//5)*9,6,4,('orange','wat2','red','t3','vio')[i%5]) for i in range(5)]+[(2+i*7,14,6,4,('gold','grey','pink','cream','wat3')[i%5]) for i in range(5)])

# ---------- West Portland ----------
def bay(xs,c='white'):
    """Bay windows on the upper floors of the old houses off 23rd."""
    def f(t,lit,rh,wh):
        for x in xs:
            a=X_(x)
            for y in(rh+wh-78,):
                t.r(a-1,y-1,24,34,'ink');t.r(a,y,22,32,c);t.r(a+2,y+5,5,18,'lit' if lit else 'glass');t.r(a+9,y+5,5,18,'lit' if lit else 'glass');t.r(a+16,y+5,4,18,'lit' if lit else 'glass');t.r(a,y,22,3,shade(c,1.1));t.r(a,y+27,22,5,shade(c,.8));t.r(a+20,y,2,32,shade(c,.8))
    return f
def cornice(c='cream'):
    def f(t,lit,rh,wh):
        t.r(2,rh-1,t.w-4,3,c);t.r(2,rh+2,t.w-4,1,shade(c,.7))
        for x in range(5,t.w-6,7):t.r(x,rh+2,3,3,c)
    return f
bld('w_vict0',56,34,30,'wat3','plum','h',.24,'red','gable',None,None,porch='white',extra=bay((27,)),floors=2)
bld('w_vict1',54,34,30,'pink','slate2','h',.76,'navy2','gable',None,None,porch='cream',extra=bay((9,),'cream'),floors=2)
bld('w_apt0',66,34,20,'brick','roof2','b',.5,'t1','flat',None,None,floors=3,extra=cornice())
bld('w_apt1',60,34,20,'yel','slate2','b',.35,'brick2','flat',None,None,floors=3,extra=cornice('white'))
bld('w_apt2',58,34,20,'conc3','navy2','b',.6,'gold','flat',None,None,floors=2,extra=cornice('conc'))
bld('w_b84',54,34,20,'white','t1','h',.3,'orange','flat',('orange','cream'),'NUMBER 84',('t1','cream'),2)
bld('w_market',72,34,20,'g2','brick2','h',.5,'cream','flat',('t2','cream'),'NOB HILL MARKET',('cream','t1'))
bld('w_donut',54,34,20,'pink','mag','h',.7,'cream','flat',('white','pink'),'NIGHT DOZEN',('mag','white'))
bld('w_bind',62,34,20,'brick2','ink','b',.3,'wat2','flat',None,'CASE & SPINE',('path3','brick2'),2,extra=cornice('conc'))
bld('w_shelf',112,34,20,'conc3','brick2','b',.5,'red','flat',('red','white'),'LONG SHELF BOOKS',('ink','white'),3,extra=cornice('red'))
bld('w_marq',68,34,20,'ink','slate2','b',.68,'gold','flat',None,'MARQUEE COFFEE',('red','lit2'),2)
def lantern(t,lit,rh,wh):
    B=rh+wh;t.r(6,B-60,t.w-12,17,'ink');t.r(7,B-59,t.w-14,15,'cream');q='THE LAMPLIGHTERS';tx(t,(t.w-tw(q))//2,B-55,q,'ink')
    for x in range(7,t.w-7,4):t.p(x,B-60,'lit2' if lit else 'gold');t.p(x,B-44,'lit2' if lit else 'gold')
    t.r(6,B-43,t.w-12,2,shade('conc',.6));c=t.w//2
    t.r(c-9,2,18,B-64,'navy2');t.r(c-7,3,14,B-67,'navy')
    for k,ch in enumerate('LANTERN'):tx(t,c-2,6+k*9,ch,'lit2' if lit else 'gold')
    for x in(X_(12),t.w-X_(12)-10):
        for y in(rh+10,):t.r(x-1,y-1,12,40,'ink');t.d.pieslice((x-1,y-7,x+10,y+5),180,360,fill=rgb('ink')+(255,));t.r(x,y,10,38,'lit' if lit else 'glass');t.r(x+4,y,1,38,'ink')
bld('w_lantern',104,40,28,'conc3','brick2','b',.5,'red','flat',None,None,extra=lantern,hh=132)
bld('w_second',66,34,20,'vio','ink','b',.5,'gold','flat',('gold','vio'),'SECOND STORY',('cream','plum'),2)
bld('w_hotel',72,34,20,'path3','brick2','b',.5,'navy2','flat',('navy2','navy2'),None,('cream','ink'),4,extra=cornice('white'))
bld('w_tower',62,34,20,'slate','slate2','b',.5,'wat3','flat',None,None,floors=5)
bld('w_pile',74,36,20,'orange','ink','b',.2,'ink','flat',None,'SMALL WHEELS',('ink','orange'),2)
bld('w_shed',58,30,24,'t2','roof','v',.4,'cream','gable',None,'ROSES',('cream','mag'),extra=chim(46))
def wipe(t,x0,x1,y0,y1,wall):
    w2=shade(wall,.86);t.r(x0,y0,x1-x0,y1-y0,wall)
    for y in range(y0+(1-(y0-1)%4)%4,y1,4):
        t.r(x0,y,x1-x0,1,w2)
        for x in range(x0+(y//4%2)*4,x1,8):t.r(x,y+1,1,3,w2)
def statn(t,lit,rh,wh):
    c=t.w//2;B=rh+wh;wipe(t,6,c-12,rh+4,B-4,'brick');wipe(t,c+12,t.w-9,rh+4,B-4,'brick');t.r(c-13,0,26,rh+8,'brick');t.r(c+8,0,5,rh+8,'brick2');t.r(c-15,0,30,3,'conc3')
    t.d.ellipse((c-9,8,c+9,26),fill=rgb('lit' if lit else 'cream')+(255,),outline=rgb('ink')+(255,));t.l(c,17,c,11,'ink');t.l(c,17,c+5,19,'ink')
    q='GO BY TRAIN';t.r(c-tw(q)//2-4,30,tw(q)+8,13,'navy2');tx(t,c-tw(q)//2,33,q,'lit' if lit else 'gold')
    for x in(-52,-34,34-12,52-12):t.r(c+x-1,B-46,14,34,'ink');t.d.pieslice((c+x-1,B-53,c+x+12,B-39),180,360,fill=rgb('ink')+(255,));t.r(c+x,B-45,12,32,'lit' if lit else 'glass')
bld('w_union',118,40,46,'brick','roof','b',.5,'wood2','gable',None,None,extra=statn,hh=66)
def pitt(t,lit,rh,wh):
    B=rh+wh;c=t.w//2;wipe(t,40,c-12,rh+4,B-4,'path3');wipe(t,c+12,t.w-40,rh+4,B-4,'path3');wipe(t,c-12,c+12,rh+4,B-40,'path3')
    for x in(c-34,c-6,c+22):window(t,x,rh+14,13,18,bool(lit));t.r(x-2,rh+33,17,2,'cream')
    for x in(c-42,c+30):window(t,x,B-34,13,16,bool(lit))
    for cx in(20,t.w-21):
        t.d.pieslice((cx-19,rh-24,cx+19,rh+16),180,360,fill=rgb('brick2')+(255,));t.r(cx-18,rh-4,37,wh+4,'path3');t.r(cx+12,rh-4,7,wh+4,shade('path3',.85))
        for y in(rh+8,rh+50):
            for x in(cx-13,cx-3,cx+7):t.r(x-1,y-1,9,20,'ink');t.r(x,y,7,18,'lit' if lit else 'glass')
        t.r(cx-18,rh+34,37,3,'cream');t.r(cx-18,B-4,37,4,'conc2')
    c=t.w//2;t.r(c-26,B-46,52,5,'cream')
    for x in(-24,-12,9,21):t.r(c+x,B-41,4,38,'white')
bld('w_pitt',146,40,40,'path3','brick2','b',.5,'wood2','gable',None,None,extra=pitt,hh=96)
def elevs(t,lit,rh,wh):
    B=rh+wh;t.r(8,B-46,t.w-16,42,'glass' if not lit else 'lit');t.r(8,B-46,t.w-16,3,'wat3')
    for x in range(12,t.w-12,12):t.r(x,B-46,1,42,'grey')
    c=t.w//2
    for x in(c-19,c+3):t.r(x-1,B-41,18,38,'ink');t.r(x,B-40,16,37,'grey');t.r(x+7,B-40,2,37,'grey2');t.r(x,B-40,16,2,'white')
    q='WASHINGTON PARK';t.r(4,B-61,t.w-8,12,'wat');tx(t,(t.w-tw(q))//2,B-58,q,'white')
bld('w_elev',76,40,14,'conc3','wat','b',.5,'grey','flat',None,None,extra=elevs,hh=70)
def dock(hi):
    def f(t,lit,rh,wh):
        B=rh+wh;t.r(4,B-60,t.w-8,56,'slate2');t.r(4,B-60,t.w-8,3,'grey');t.r(8,B-54,t.w-16,40,'lit' if lit else 'glass')
        for x in range(8,t.w-8,14):t.r(x,B-54,2,50,'white')
        t.r(4,B-14,t.w-8,10,'conc3');q='UPPER DECK' if hi else 'TRAM';t.r(t.w//2-tw(q)//2-4,B-75,tw(q)+8,12,'white');tx(t,t.w//2-tw(q)//2,B-72,q,'wat')
        c=t.w//2;t.r(c-8,B-38,16,34,'ink');t.r(c-7,B-37,14,33,'wat3');t.r(c,B-37,1,33,'ink')
        t.r(6,2,t.w-12,5,'white');t.r(10,7,3,10,'grey2');t.r(t.w-14,7,3,10,'grey2')
    return f
bld('w_tramlo',84,40,18,'white','slate','v',.5,'wat3','flat',None,None,extra=dock(0),hh=86)
bld('w_tramhi',92,40,18,'white','slate','v',.5,'wat3','flat',None,None,extra=dock(1),hh=86)
bld('w_hosp',128,34,20,'snow2','wat','h',.5,'wat2','flat',None,None,floors=4)
# the cabin: about 7.6 m long and 3.4 high, a polished bubble under a hanger
t=A(130,104);t.r(62,0,6,46,'grey2');t.r(52,2,26,5,'grey');t.d.ellipse((50,0,58,8),fill=rgb('ink')+(255,));t.d.ellipse((72,0,80,8),fill=rgb('ink')+(255,));t.r(56,38,18,8,'slate2')
t.d.rounded_rectangle((0,44,129,103),18,fill=rgb('grey')+(255,));t.d.rounded_rectangle((2,45,127,66),14,fill=rgb('white')+(255,));t.r(4,60,122,26,'glass');t.r(4,60,122,2,'navy')
for x in(32,62,94):t.r(x,58,3,30,'grey')
for x in range(8,122,17):t.l(x,84,x+9,63,'slate')
t.r(3,88,124,3,'snow2');t.r(10,96,110,3,'grey2');t.r(50,58,14,40,'grey2');t.r(66,58,14,40,'grey2');t.r(52,60,10,30,'glass');t.r(68,60,10,30,'glass');T['tramcar']=outline(t)
im=Image.fromarray(T['tramcar']).copy();dd=ImageDraw.Draw(im)
for a,b in((5,33),(36,50),(53,63),(69,79),(82,94),(98,126)):dd.rectangle((a,62,b,86),fill=rgb('lit')+(255,));dd.rectangle((a,62,b,65),fill=rgb('lit2')+(255,))
T['tramcar_n']=np.asarray(im)
t=A(48,170);t.poly([(17,16),(30,16),(38,169),(9,169)],'white');t.poly([(26,16),(30,16),(38,169),(29,169)],'snow2');t.r(2,6,44,7,'grey');t.r(2,6,44,2,'white');t.r(20,0,8,16,'white');t.r(5,166,38,4,'conc');T['ttower']=outline(t)
# the hill over the tunnel mouth, one for each side
def portal(fl):
    t=A(96,92);r=np.random.default_rng(12)
    pts=[(0,91),(0,40),(14,22),(38,8),(66,4),(95,2),(95,91)];t.poly(pts,'t1');t.poly([(0,52),(16,30),(40,18),(70,13),(95,11),(95,20),(60,22),(30,32),(0,60)],'t2')
    for _ in range(90):
        x,y=int(r.integers(8,94)),int(r.integers(14,60))
        if t.i.getpixel((x,y))[3]:t.r(x,y,3,2,('t2','t3','moss')[int(r.integers(3))])
    t.r(0,26,26,66,'conc3');t.r(0,26,26,3,'white');t.r(22,29,4,63,'conc');t.r(0,32,18,60,'ink');t.r(0,32,18,3,'conc2')
    for y in range(40,90,12):t.p(16,y,'lit');t.p(17,y,'gold')
    q='1998';t.r(26,60,3,30,'conc2');a=outline(t);return a[:,::-1] if fl else a
T['portal_e']=portal(1);T['portal_w']=portal(0)
# lift bridge: one leaf up
t=A(62,130);t.r(8,46,46,84,'conc3');t.r(42,46,12,84,'conc');t.r(4,42,54,6,'cream');t.r(4,48,54,2,'conc2');t.poly([(8,42),(54,42),(46,22),(16,22)],'brick2');t.r(16,22,30,2,'brick');t.r(29,6,4,17,'grey2');t.r(26,4,10,4,'red')
for x in(14,28):t.r(x-1,58,11,20,'ink');t.r(x,59,9,18,'glass')
t.r(18,92,16,38,'ink');t.r(19,93,14,37,'wood2');T['burnt']=outline(t)
t=A(60,132);t.poly([(4,131),(0,122),(36,0),(59,6),(28,131)],'t2');t.poly([(8,124),(38,8),(54,12),(24,126)],'asp2')
for k in range(9):
    y=16+k*13;x=37-k*3.3;t.l(x,y,x+15,y+4,'line',1)
T['leaf']=outline(t)
# Benson bubbler, four bowls
t=A(24,20);t.r(10,8,4,12,'wood2');t.r(7,18,10,2,'wood2')
for x,y in((1,4),(17,4),(5,7),(13,7)):t.d.ellipse((x,y,x+6,y+3),fill=rgb('path')+(255,));t.r(x+2,y+3,2,3,'wood2');t.p(x+3,y-1,'wat3');t.p(x+3,y-2,'white')
T['bubbler']=outline(t)
t=A(15,26);t.r(6,12,3,14,'wood2');t.r(0,2,15,12,'white');t.r(1,3,13,10,'path3')
for y in(5,7,9,11):t.r(3,y,(9,7,8,5)[(y-5)//2],1,'ink')
t.r(0,0,15,2,'t2');T['poem']=outline(t)
t=A(18,30);t.r(8,16,3,14,'wood2');t.r(1,5,16,12,'red');t.poly([(0,5),(17,5),(9,0)],'wood2');t.r(3,7,12,8,'lit2')
for i,c in enumerate(('wat2','t3','gold','plum','cream','brick')):t.r(3+i*2,8+(i%2),2,7-(i%2),c)
T['llib']=outline(t)
# the elk on his fountain: 2.7 m of bronze on 1.8 m of stone
el=T['elk0'] if 'elk0' in T else None
t=A(70,92);t.d.ellipse((2,70,67,91),fill=rgb('conc2')+(255,));t.d.ellipse((4,70,65,87),fill=rgb('wat2')+(255,));t.r(20,46,30,34,'conc3');t.r(44,46,6,34,'conc');t.r(17,44,36,4,'conc3');t.r(24,54,18,8,'conc2')
_e=np.asarray(T['elk0']).copy();_m=_e[...,3]>0;_l=_e[...,:3].astype(float)@np.array([.3,.59,.11])/255
_c1,_c2=np.array(rgb('t0')),np.array(rgb('g3'))
_e[_m,:3]=(_c1+(_c2-_c1)*_l[_m][:,None]).astype(np.uint8);_i=Image.fromarray(_e);t.i.alpha_composite(_i.crop((0,0,min(70,_i.width),_i.height)),(max(0,(70-_i.width)//2),max(0,48-_i.height)));T['elkst']=outline(t)
t=A(56,46)
for i in range(17):
    x=6+(i*13)%40;y=40-(i//4)*9-(i%3);c=('red','gold','wat2','t3','mag','orange','vio')[i%7]
    t.d.ellipse((x-4,y-4,x+3,y+3),outline=rgb('ink')+(255,));t.d.ellipse((x+4,y-3,x+11,y+4),outline=rgb('ink')+(255,));t.l(x,y,x+7,y,c,2);t.l(x+1,y-5,x+3,y,c)
t.r(26,0,4,45,'grey');t.r(22,43,12,3,'conc');t.r(24,0,8,3,'gold');T['pyle']=outline(t)
for q,(c1,c2,s) in enumerate((('red','cream','NOODLE'),('t2','gold','TAMALE'),('wat2','white','PIEROGI'),('gold','red','CURRY'))):
    t=A(50,52);t.r(1,10,48,36,c1);t.r(1,10,48,3,shade(c1,1.2));t.r(1,40,48,6,shade(c1,.75));t.r(6,19,30,14,'ink');t.r(7,20,28,12,'lit');t.r(7,20,28,2,'lit2');t.r(5,33,32,3,'wood3')
    for x in range(3,40):t.r(x,14,1,5,(c2 if (x//5)%2 else 'white'))
    t.r(39,19,8,24,'ink');t.r(40,20,6,23,shade(c1,.85));t.r(4,0,tw(s)+6,10,'ink');tx(t,7,2,s,'lit2')
    for x in(9,33):t.d.ellipse((x,41,x+9,50),fill=rgb('ink')+(255,));t.d.ellipse((x+3,44,x+6,47),fill=rgb('grey')+(255,))
    T[f'cart{q}']=outline(t)
for q,cs in enumerate((('red','mag'),('pink','white'),('gold','orange'),('wood3','t2'))):
    t=A(46,20);r=np.random.default_rng(30+q);t.r(0,15,46,5,'wood2')
    for i in range(7):
        x=3+i*6
        for k in range(4):t.l(x+1,17,x+int(r.integers(-4,6)),int(r.integers(4,9)),'t1' if q<3 else 'wood')
        for k in range(5 if q<3 else 0):
            a,b=x+int(r.integers(-3,4)),int(r.integers(2,12));t.r(a,b,3,3,cs[k%2]);t.p(a,b,shade(cs[k%2],1.25));t.p(a+1,b+3,'t3')
    T[f'rose{q}']=outline(t)
t=A(7,12);t.r(3,5,1,7,'grey');t.r(0,0,7,5,'white');t.r(1,2,5,1,'ink');T['tagp']=outline(t)
# Keller-style fountain: concrete steps you can walk out on, and a lot of water
t=A(142,84);t.r(0,0,142,84,'conc')
for x,y,w_,h_ in((0,0,46,30),(46,0,40,20),(86,0,56,36),(8,30,30,16),(100,36,34,14)):
    t.r(x,y,w_,h_,'conc3');t.r(x,y+h_-7,w_,7,'conc2')
t.r(0,58,142,26,'wat');t.r(0,58,142,2,'wat3')
for x0,x1,y0 in((10,40,24),(48,84,14),(92,128,30)):
    for x in range(x0,x1):t.r(x,y0+(x%3),1,60-y0,('wat3','white','wat3','snow2')[(x*7)%4])
    t.r(x0-2,56,x1-x0+4,5,'white')
for x,y in((14,68),(48,72),(84,66),(112,71)):t.r(x,y,16,6,'conc3');t.r(x,y+5,16,2,'conc2')
T['keller']=outline(t)
t=A(12,8);t.r(1,3,10,5,'conc2');t.r(2,2,8,4,'t2');t.r(4,0,2,3,'t3');t.p(8,1,'red');t.p(8,2,'white');T['tinypark']=outline(t)
t=A(15,38);t.r(5,16,6,20,'wood2');t.r(4,14,8,14,'path');t.r(5,9,6,6,'path');t.r(4,34,9,4,'conc');t.l(12,18,12,5,'wood2');t.d.pieslice((0,0,14,12),180,360,fill=rgb('path')+(255,));t.r(4,8,8,2,'wood2');T['umbman']=outline(t)
t=A(112,66)
deer=[(16,30),(24,22),(38,19),(54,21),(64,17),(70,9),(74,4),(81,5),(88,9),(86,12),(79,12),(77,18),(75,26),(82,31),(92,33),(97,30),(98,33),(92,37),(80,36),(68,34),(54,34),(42,33),(33,37),(22,43),(10,45),(9,42),(18,38),(24,32),(16,30)]
for (a,b),(c,d) in zip(deer,deer[1:]):t.l(a,b,c,d,'white')
for q in(((76,4),(74,0)),((74,2),(70,1)),((79,4),(80,0)),((80,2),(84,1))):t.l(*q[0],*q[1],'white')
t.r(88,8,3,3,'red');q='PORTLAND';t.r(56-tw(q)//2-5,50,tw(q)+10,13,'ink');tx(t,56-tw(q)//2,53,q,'gold')
for x in(30,56,82):t.r(x,40,1,10,'grey2')
T['stagsign']=t
for q in('','_n'):
    b=Image.fromarray(T['w_apt1'+q]);o=Image.new('RGBA',(max(b.width,112),b.height+62),(0,0,0,0));o.alpha_composite(b,((o.width-b.width)//2,62));o.alpha_composite(t.i,((o.width-112)//2,0));T['w_stag'+q]=np.asarray(o)
_o=(max(b.width,112)-b.width)//2;META['d']['w_stag']=META['d']['w_apt1']+_o;META['w']['w_stag']=[[a+_o,c+62] for a,c in META['w']['w_apt1']]
for nm,s1,s2 in(('sg_burn','BURNSIDE','TO THE RIVER'),('sg_rose','ROSE GARDEN','KEEP TO PATHS'),('sg_pitt','THE MANSION','ALL WELCOME'),('sg_deep','WASHINGTON PK','260 FT DOWN'),('sg_tram','AERIAL TRAM','EVERY 6 MIN'),('sg_pearl','THE PEARL','WALK BIKES'),('sg_naito','WATERFRONT','PATH'),('sg_wild2','WILDWOOD','CARRIES ON'),('sg_24','NW 23RD','SLOW STREET')):
    w=max(tw(s1),tw(s2))+8;t=A(w,34);t.r(4,22,3,99,'grey2');t.r(w-7,22,3,99,'grey2');t.r(0,0,w,22,'white');t.r(1,1,w-2,20,'wat' if nm not in('sg_wild2','sg_rose') else 't1');tx(t,(w-tw(s1))//2,3,s1,'white');tx(t,(w-tw(s2))//2,12,s2,'gold');T[nm]=outline(t)
# indoors
it('i_press',34,38,[(2,34,30,4,'ink'),(4,6,4,30,'slate2'),(26,6,4,30,'slate2'),(2,3,30,6,'slate'),(15,0,4,18,'grey'),(5,1,24,3,'red'),(7,17,20,4,'slate'),(8,21,18,10,'path3'),(8,23,18,1,'brick2'),(8,27,18,1,'wat'),(7,31,20,4,'slate2')])
it('i_frame',34,30,[(0,14,34,4,'wood3'),(0,18,34,2,'wood'),(2,20,3,10,'wood2'),(29,20,3,10,'wood2'),(3,0,3,14,'wood'),(28,0,3,14,'wood'),(3,1,28,3,'wood3'),(10,4,1,11,'cream'),(15,4,1,11,'cream'),(20,4,1,11,'cream'),(8,10,16,5,'path3'),(8,12,16,1,'path2')])
it('i_spools',28,30,[(0,0,28,30,'wood'),(1,1,26,28,'wood2')]+[(3+k*6,3+j*9,4,6,('cream','red','wat2','gold','t3','plum','tan','slate')[(k+j*3)%8]) for k in range(4) for j in range(3)])
it('i_board',46,28,[(0,8,46,8,'slate2'),(1,8,44,1,'grey'),(2,0,14,8,'ink'),(3,1,12,6,'wat3'),(18,1,14,7,'ink'),(19,2,12,5,'t3')]+[(3+k*4,11,2,3,('red','lit2','wat3','gold')[k%4]) for k in range(11)]+[(3,16,3,12,'ink'),(40,16,3,12,'ink')])
it('i_ghost',12,54,[(5,10,2,40,'grey2'),(1,50,10,3,'ink'),(3,2,6,8,'lit2'),(4,1,4,2,'white'),(2,9,8,2,'grey')])
it('i_seats',46,22,[(k*15,4,13,12,'red') for k in range(3)]+[(k*15,4,13,3,'mag') for k in range(3)]+[(k*15,14,13,5,'brick2') for k in range(3)]+[(k*15+2,19,2,3,'ink') for k in range(3)])
it('i_minis',56,30,[(0,26,56,4,'wood2')]+[p for k,c in enumerate(('red','gold','wat2','t3')) for p in((3+k*13,18,2,8,'ink'),(11+k*13,18,2,8,'ink'),(3+k*13,15,10,3,c),(10+k*13,9,2,7,'grey'),(4+k*13,12,5,2,'ink'))])
it('i_core',66,40,[(0,0,66,40,'conc2')]+[(3+k*6,3,5,34,('path2','brick2','slate','ink','path','slate2','rust','grey2','wood','slate')[k%10]) for k in range(10)]+[(33,8,5,2,'cream')])
it('i_trainwin',84,46,[(0,0,84,46,'white'),(0,30,84,7,'wat'),(0,28,84,2,'orange'),(3,6,78,18,'lit'),(3,6,78,2,'lit2'),(33,3,20,43,'ink'),(34,4,8,41,'snow2'),(44,4,8,41,'snow2'),(35,6,6,24,'lit'),(45,6,6,24,'lit')])
it('i_sheave',52,52,[lambda t:(t.d.ellipse((0,0,51,51),fill=rgb('gold')+(255,),outline=rgb('ink')+(255,)),t.d.ellipse((7,7,44,44),fill=rgb('slate2')+(255,),outline=rgb('ink')+(255,)),[t.l(26,26,26+int(20*math.cos(a)),26+int(20*math.sin(a)),'gold',3) for a in(0,1.05,2.1,3.14,4.19,5.24)],t.d.ellipse((20,20,32,32),fill=rgb('ink')+(255,)))])
it('i_conrol',44,30,[(0,10,44,20,'grey'),(0,10,44,2,'white'),(3,2,16,10,'ink'),(4,3,14,8,'t2'),(22,2,16,10,'ink'),(23,3,14,8,'wat2'),(5,15,4,4,'red'),(12,15,4,4,'t3'),(19,15,4,4,'gold'),(28,14,3,9,'ink'),(27,13,5,3,'red')])
it('i_pots',40,30,[(0,12,40,3,'wood3'),(0,26,40,3,'wood3'),(1,15,2,15,'wood2'),(37,15,2,15,'wood2')]+[(3+k*9,5,6,7,'rust') for k in range(4)]+[(4+k*9,0,4,5,('t3','t2','t4','t3')[k]) for k in range(4)]+[(5+k*11,18,7,8,'rust') for k in range(3)])
it('i_donuts',36,28,[(0,14,36,14,'pink'),(0,14,36,2,'white'),(1,2,34,12,'glass')]+[(3+k*8,5,6,4,('mag','path','cream','wood2')[k]) for k in range(4)]+[(3+k*8,10,6,3,('gold','mag','wood2','pink')[k]) for k in range(4)])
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
