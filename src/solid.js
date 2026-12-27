// Close-up props, built from real measurements. Everything here is in centimetres and goes through ONE camera
// (30 degrees down, no lens), ONE light (over your left shoulder) and ONE scale per scene, so a mug can't come
// out bigger than a kettle and no two rims disagree. See art-guide.md. Results are cached canvases.
const SE=.5,CE=.866,LT=(()=>{const v=[-.52,.70,.49],m=Math.hypot(...v);return v.map(q=>q/m)})();
const hex3=c=>[parseInt(c.slice(1,3),16),parseInt(c.slice(3,5),16),parseInt(c.slice(5,7),16)];
// five steps, dark to light. Shadows lean violet, lights lean yellow.
const MT={
 red:{r:['#4a1a30','#7c2830','#ac3c34','#cc5a40','#ec9468'],s:1},
 blue:{r:['#18244e','#263f7a','#3a62a6','#5a8aca','#a4cdee'],s:1,pat:(u,v)=>hash(u*46|0,v*230|0)<.028?2:0},
 bone:{r:['#786684','#a8968e','#d2c0a4','#ede0c6','#fffaf0'],s:1},
 steel:{r:['#343450','#5a5c78','#8a8ea4','#bcc2cc','#f6f6f0'],s:1,k:1.25},
 iron:{r:['#0e0e1c','#1c1c2c','#2c2c3c','#44444f','#6a6a72'],s:0},
 black:{r:['#0c0c18','#181824','#262632','#3c3c48','#74747c'],s:1},
 wood:{r:['#3a1e28','#5e3426','#86502f','#a86c3e','#cc9458'],pat:(u,v)=>Math.sin(v*34+Math.sin(u*5)*2.4)>.8?-.55:0},
 dark:{r:['#1c1018','#2e1a1c','#422622','#5a3628','#7a4c34'],s:0},
 paper:{r:['#94809a','#c0ac9c','#e0ceae','#f2e6cc','#fffaf0'],s:0,k:.8},
 brass:{r:['#4a2c28','#80522c','#b8843a','#e0b454','#fff0a8'],s:1,k:1.2},
 stone:{r:['#302c40','#4a4656','#6a6670','#8c8888','#b4b0a4'],pat:(u,v)=>(hash(u*30|0,v*30|0)-.5)*.9},
 fir:{r:['#2c1822','#4a2c26','#6a402c','#885838','#a87850'],pat:(u,v)=>hash(u*26|0,v*3|0)<.36?-1:0},
 hem:{r:['#2a2028','#443634','#605048','#7e6c5e','#a08e78'],pat:(u,v)=>hash(u*26|0,v*3|0)<.36?-1:0},
 alder:{r:['#40323c','#68584e','#94806a','#b8a488','#dccdb0'],pat:(u,v)=>hash(u*9|0,v*7|0)<.2?-1.3:0},
 maple:{r:['#342a34','#584a48','#806e60','#a48f78','#c8b698'],pat:(u,v)=>hash(u*26|0,v*3|0)<.36?-1:0},
 oak:{r:['#281e26','#403430','#5c4c40','#7a6852','#9c8a6c'],pat:(u,v)=>hash(u*30|0,v*4|0)<.42?-1:0},
 mad:{r:['#3e1626','#6c2828','#a0422c','#c8663c','#e89a5c'],pat:(u,v)=>hash(u*8|0,v*3|0)<.18?1:0},
 split:{r:['#6c4238','#9a6840','#c8925a','#e4b87a','#f8dca4'],pat:(u,v)=>hash(u*24|0,v*2|0)<.3?-.6:0},
 brew0:{r:['#3a1810','#562616','#70361a','#8c4a22','#b8763a'],s:1},brew1:{r:['#28100e','#3a1a10','#4e2616','#66341c','#94582c'],s:1},brew2:{r:['#16090c','#220e0e','#32180f','#442216','#6a4028'],s:1},
 water:{r:['#1e3a6c','#2f5c98','#4a86c0','#7ab4dc','#d0ecf8'],s:1}};
// a little sculptor: throw points at a depth buffer, then light it, then ink it
function solid(w,h,ox,oy,U,o={}){const N=w*h,z=new Float32Array(N).fill(-1e9),nr=new Float32Array(N*3),mt=new Array(N),pp=new Float32Array(N);
 let M=null;const S={U,
 // turn everything that follows: yaw about the upright, then lean about the line of sight, both round pivot p
 turn(p,yaw=0,lean=0){M=p?{p,cy:Math.cos(yaw),sy:Math.sin(yaw),cl:Math.cos(lean),sl:Math.sin(lean)}:null;return S},
 put(x,y,Z,a,b,c,m,q){if(M){const f=(x,y,Z)=>{const X=x*M.cl-y*M.sl,Y=x*M.sl+y*M.cl;return[X*M.cy+Z*M.sy,Y,-X*M.sy+Z*M.cy]};const v=f(x-M.p[0],y-M.p[1],Z-M.p[2]),n=f(a,b,c);x=v[0]+M.p[0];y=v[1]+M.p[1];Z=v[2]+M.p[2];a=n[0];b=n[1];c=n[2]}
  if(b*SE+c*CE<=0.001)return;const X=Math.floor(ox+x*U+.5),Y=Math.floor(oy-(y*CE-Z*SE)*U+.5);if(X<0||Y<0||X>=w||Y>=h)return;const i=Y*w+X,d=y*SE+Z*CE;if(d>z[i]){z[i]=d;nr[i*3]=a;nr[i*3+1]=b;nr[i*3+2]=c;mt[i]=m;pp[i]=q}},
 // anything thrown on a wheel. Profile is [radius,height] pairs; going up it faces out, coming down it faces in
 lathe(P,m,{at=[0,0,0],a0=0,a1=6.2832,lip}={}){m=MT[m]||m;for(let k=0;k<P.length-1;k++){const[r0,h0]=P[k],[r1,h1]=P[k+1],dr=r1-r0,dh=h1-h0,L=Math.hypot(dr,dh);if(!L)continue;const n=Math.max(1,Math.ceil(L*U*1.7)),nx=dh/L,ny=-dr/L;
   for(let i=0;i<=n;i++){const r=r0+dr*i/n,y=h0+dh*i/n,s=Math.max(4,Math.ceil((a1-a0)*r*U*1.7));for(let j=0;j<=s;j++){const a=a0+(a1-a0)*j/s,ca=Math.cos(a),sa=Math.sin(a);S.put(at[0]+ca*r,at[1]+y+(lip?lip(a,y):0),at[2]+sa*r,ca*nx,ny,sa*nx,m,m.pat?m.pat(a/6.283+1,y/20+2):0)}}}return S},
 // handles, spouts, sticks, logs: a round section swept along a bent line
 tube(P,rad,m,{cap,flat=1}={}){m=MT[m]||m;const R_=typeof rad==='function'?rad:()=>rad;let tot=0;const seg=[];for(let i=0;i<P.length-1;i++){const l=Math.hypot(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1],P[i+1][2]-P[i][2]);seg.push(l);tot+=l}let acc=0;const at=(i,u)=>{const p0=P[Math.max(0,i-1)],p1=P[i],p2=P[i+1],p3=P[Math.min(P.length-1,i+2)],f=k=>.5*(2*p1[k]+(p2[k]-p0[k])*u+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u*u+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*u*u*u);return[f(0),f(1),f(2)]};
  for(let i=0;i<seg.length;i++){const n=Math.max(2,Math.ceil(seg[i]*U*1.6));for(let j=0;j<=n;j++){const u=j/n,c=at(i,u),d=at(i,Math.min(1,u+.01)),e=at(i,Math.max(0,u-.01));let t=[d[0]-e[0],d[1]-e[1],d[2]-e[2]];const tl=Math.hypot(...t)||1;t=t.map(q=>q/tl);let a=Math.abs(t[1])<.9?[t[2],0,-t[0]]:[1,0,0];const al=Math.hypot(...a)||1;a=a.map(q=>q/al);const b=[t[1]*a[2]-t[2]*a[1],t[2]*a[0]-t[0]*a[2],t[0]*a[1]-t[1]*a[0]],w_=(acc+seg[i]*u)/tot,r=R_(w_),s=Math.max(6,Math.ceil(6.283*r*U*1.7));
    for(let k=0;k<s;k++){const q=k/s*6.2832,ca=Math.cos(q),sa=Math.sin(q)*flat,x=a[0]*ca+b[0]*sa,y=a[1]*ca+b[1]*sa,Z=a[2]*ca+b[2]*sa,v=m.pat?m.pat(k/s+1,w_*tot/9+2):0;S.put(c[0]+x*r,c[1]+y*r,c[2]+Z*r,x,y,Z,m,v)}
    if(cap&&(i===0&&j===0||i===seg.length-1&&j===n)){const g_=j?1:-1,M_=MT[cap]||cap,q=Math.ceil(r*U*1.8);for(let ii=-q;ii<=q;ii++)for(let k=-q;k<=q;k++){const X=ii/q,Y=k/q,dd=X*X+Y*Y;if(dd<=1)S.put(c[0]+(a[0]*X+b[0]*Y)*r,c[1]+(a[1]*X+b[1]*Y)*r,c[2]+(a[2]*X+b[2]*Y)*r,t[0]*g_,t[1]*g_,t[2]*g_,M_,Math.sqrt(dd)*r*2.6%1<.3?-.8:0)}}}acc+=seg[i]}return S},
 ball(c,r,m,{sq=[1,1,1],lump=0,seed=1}={}){m=MT[m]||m;const n=Math.ceil(r*U*3.4*Math.max(...sq));for(let i=0;i<=n;i++){const p=i/n*Math.PI,k=Math.max(4,Math.ceil(n*2*Math.sin(p)));for(let j=0;j<k;j++){const a=j/k*6.2832,x=Math.sin(p)*Math.cos(a),y=Math.cos(p),Z=Math.sin(p)*Math.sin(a),l=lump?1+lump*(Math.sin(x*3.1+seed*7)*Math.sin(y*2.7+seed*3)+Math.sin(Z*3.7+seed*5)*.7):1;const nx=x/sq[0],ny=y/sq[1],nz=Z/sq[2],nl=Math.hypot(nx,ny,nz);S.put(c[0]+x*r*sq[0]*l,c[1]+y*r*sq[1]*l,c[2]+Z*r*sq[2]*l,nx/nl,ny/nl,nz/nl,m,m.pat?m.pat(a/6.283+seed,p/3+seed):0)}}return S},
 // x,y,z is the middle of the underside
 box(x,y,Z,w_,h_,d_,m){m=MT[m]||m;const f=(ax,ay,az,bx,by,bz,cx,cy,cz,nx,ny,nz)=>{const la=Math.ceil(Math.hypot(ax,ay,az)*U*1.6),lb=Math.ceil(Math.hypot(bx,by,bz)*U*1.6);for(let i=0;i<=la;i++)for(let j=0;j<=lb;j++){const u=i/la,v=j/lb;S.put(cx+ax*u+bx*v,cy+ay*u+by*v,cz+az*u+bz*v,nx,ny,nz,m,m.pat?m.pat(u*w_/14+1,v*h_/14+x+3):0)}},X=x-w_/2,B=Z-d_/2;
  f(w_,0,0,0,h_,0,X,y,Z+d_/2,0,0,1);f(w_,0,0,0,0,d_,X,y+h_,B,0,1,0);f(0,0,d_,0,h_,0,X,y,B,-1,0,0);f(0,0,d_,0,h_,0,X+w_,y,B,1,0,0);return S},
 done({glass,fire=0}={}){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),im=x.createImageData(w,h),D=im.data,ink=[12,12,28];const set=(i,q,a=255)=>{D[i*4]=q[0];D[i*4+1]=q[1];D[i*4+2]=q[2];D[i*4+3]=a};
  for(let i=0;i<N;i++){const m=mt[i];if(!m)continue;const a=nr[i*3],b=nr[i*3+1],e=nr[i*3+2],l=a*LT[0]+b*LT[1]+e*LT[2],vw=b*SE+e*CE;
   if(glass){const ed=1-vw,hx=2*l*vw-(LT[1]*SE+LT[2]*CE);set(i,hx>.955?[255,255,250]:ed>.55?[150,184,206]:[196,222,232],hx>.955?230:ed>.78?220:ed>.5?120:34);continue}
   let v=1.05+Math.max(0,l)*3.1*(m.k||1)+pp[i]+(l<0?l*.9:0)+(a>.72&&e<.7?.7:0);const hx=2*l*vw-(LT[1]*SE+LT[2]*CE);if(m.s&&hx>.93)v=5;m.c??=m.r.map(hex3);let q=m.c[clamp(Math.floor(v),0,4)];
   if(fire){const f=(-b*.75+e*.55+.1)*fire;if(f>.42)q=[q[0]*.55+255*.45,q[1]*.6+140*.35,q[2]*.55+50*.3]}set(i,q)}
  const has=i=>mt[i]!==undefined;if(!glass)for(let Y=1;Y<h-1;Y++)for(let X=1;X<w-1;X++){const i=Y*w+X;if(has(i)){// a crease where one thing passes in front of another
    for(const k of[1,-1,w,-w])if(has(i+k)&&z[i+k]-z[i]>1.1){m_=mt[i];m_.c??=m_.r.map(hex3);set(i,m_.c[0]);break}}}
  if(!o.bare)for(let Y=0;Y<h;Y++)for(let X=0;X<w;X++){const i=Y*w+X;if(!has(i)&&(X&&has(i-1)||X<w-1&&has(i+1)||Y&&has(i-w)||Y<h-1&&has(i+w)))set(i,ink,glass?200:255)}
  x.putImageData(im,0,0);c.ox=ox;c.oy=oy;return c}};let m_;return S}
const PROP=new Map(),prop=(k,f)=>{let c=PROP.get(k);if(!c){if(PROP.size>260)PROP.clear();PROP.set(k,c=f())}return c};
// put a prop down: x,y is where the middle of its base touches
const stand=(c,x,y)=>g.drawImage(c,R(x-c.ox),R(y-c.oy));
// where a point in centimetres lands on screen, from the same base point
const at3=(U,x,y,z)=>[x*U,-(y*CE-z*SE)*U];
// what it stands in: a soft dark patch that slides away from the light
function under(x,y,rx,a=.34){const n=Math.ceil(rx*.5);for(let j=-n;j<=n;j++){const w=Math.sqrt(Math.max(0,1-j*j/(n*n)))*rx;g.fillStyle=`rgba(16,10,34,${a})`;g.fillRect(R(x-w+rx*.16),R(y+j+rx*.05),R(w*2),1)}}

// where a point on a turned prop ends up, on screen, from its base
const turned=(U,p,piv,lean,yaw)=>{const x=p[0]-piv[0],y=p[1]-piv[1],z=p[2]-piv[2],X=x*Math.cos(lean)-y*Math.sin(lean),Y=x*Math.sin(lean)+y*Math.cos(lean);return at3(U,X*Math.cos(yaw)+z*Math.sin(yaw)+piv[0],Y+piv[1],-X*Math.sin(yaw)+z*Math.cos(yaw)+piv[2])};
// a thread of liquid from one point to another, thinning as it falls
function thread(x0,y0,x1,y1,w,c,hi){const n=Math.max(1,R(y1-y0));for(let i=0;i<=n;i++){const u=i/n,x=x0+(x1-x0)*Math.sqrt(u),q=Math.max(1,R(w*(1-u*.45)));rect(R(x-q/2),R(y0+i),q,1,c);if(hi&&(i+(T*40|0))%7<4)rect(R(x-q/2),R(y0+i),1,1,hi)}}

// ---- the kit, measured. A gooseneck is 27 cm nose to handle; a cone is 13 across and 9 deep; a mug is 8.6 by 9.4
const KTIP=[-15.4,10.2,0];
const kettleP=(U,lean=0,yaw=0,fire=0)=>prop('ket'+[U,R(lean*50),R(yaw*20),fire],()=>{const w=R(34*U),h=R(27*U),s=solid(w,h,R(w*.52),R(h*.76),U);if(lean||yaw)s.turn([0,0,0],yaw,lean);
 s.lathe([[0,0],[6.9,0],[7.3,.5],[7.1,2.4],[6.4,6],[5.6,8.6],[5.1,9.5],[5.5,9.7],[5.5,10.1],[5,10.3]],'red').lathe([[5.1,10.2],[4.6,10.9],[2.4,11.6],[0,11.8]],'red').lathe([[.7,11.6],[.6,12.3],[1.25,12.8],[1.3,13.6],[.8,14.1],[0,14.2]],'black');
 s.tube([[-6.3,2,0],[-8.8,2.2,0],[-10.5,4.2,0],[-11,7.4,0],[-12.3,9.9,0],[-14.2,10.7,0],[-15.4,10.2,0]],u=>1.15-.62*u,'red',{cap:'iron'});
 s.tube([[5.2,9.1,0],[7.6,11.2,0],[10.4,11.3,0],[11.7,9.2,0],[11.5,6,0],[10.4,3.4,0]],u=>.62+.22*Math.sin(u*3.14),'black',{cap:'black',flat:1.3});return s.done({fire})});
const SRV_H=11.2;
const serverP=(U,lv,B)=>prop('srv'+[U,R(lv*60),B],()=>{const w=R(26*U),h=R(22*U),c=document.createElement('canvas');c.width=w;c.height=h;c.ox=R(w*.46);c.oy=R(h*.74);const x=c.getContext('2d'),O=[[0,0],[5.6,0],[6.2,.6],[6.25,2.4],[5.9,5],[4.9,7.8],[4.2,9.4],[4.3,SRV_H]],rAt=y=>{for(let i=1;i<O.length-1;i++)if(y<=O[i+1][1])return O[i][0]+(O[i+1][0]-O[i][0])*(y-O[i][1])/(O[i+1][1]-O[i][1]);return 4.2};
 const back=solid(w,h,c.ox,c.oy,U);back.lathe(O.slice().reverse().map(p=>[p[0]*.98,p[1]]),'steel');x.drawImage(back.done({glass:1}),0,0);
 if(lv>.02){const t=.5+lv*6.6,q=[[0,.4],[5.4,.4]];for(let y=.7;y<t;y+=.35)q.push([rAt(y)-.28,y]);q.push([rAt(t)-.28,t]);const s=solid(w,h,c.ox,c.oy,U,{bare:1});s.lathe(q,'brew'+B);s.lathe([[rAt(t)-.28,t],[0,t]],{r:MT['brew'+B].r.map((_,i,a)=>a[Math.min(4,i+1)]),s:0});x.drawImage(s.done(),0,0)}
 const f=solid(w,h,c.ox,c.oy,U);f.lathe(O,'steel');x.drawImage(f.done({glass:1}),0,0);
 const k=solid(w,h,c.ox,c.oy,U);k.tube([[5.2,8.2,0],[8.2,8.8,0],[9.7,7,0],[9.2,4.2,0],[6.6,2.6,0]],.55,'black',{flat:1.2}).lathe([[4.5,8.4],[4.75,8.5],[4.75,9.5],[4.5,9.6]],'black');x.drawImage(k.done(),0,0);return c});
// the cone, standing on its collar. Its rim is CONE_H up and CONE_R out
const CONE_H=9.2,CONE_R=6.6;
const coneP=U=>prop('cone'+U,()=>{const w=R(24*U),h=R(18*U),s=solid(w,h,R(w*.46),R(h*.72),U);const rib={...MT.bone,pat:(u,v)=>v>2.09?(Math.sin(u*6.283*18+v*46)>.45?-.8:0):0};
 s.lathe([[0,0],[5.6,0],[5.9,.25],[5.9,.8],[5.4,1.05],[3,1.2]],'bone').lathe([[2.5,1.1],[2.9,1.9],[CONE_R,CONE_H-.35],[CONE_R+.25,CONE_H-.1],[CONE_R+.2,CONE_H+.1],[CONE_R-.25,CONE_H],[CONE_R-.6,CONE_H-.8]],rib);
 s.lathe([[CONE_R-.35,CONE_H-.3],[CONE_R-.1,CONE_H+.75],[CONE_R-.25,CONE_H+.75],[CONE_R-.6,CONE_H-.4],[3.2,2.4],[0,2.2]],'paper');
 s.tube([[5.7,7.4,0],[8.3,7.9,0],[9.4,6.2,0],[8.4,3.6,0],[4.6,3,0]],.62,'bone',{flat:1.35});return s.done()});
const mugP=(U,col,lv,B,tin,flip,fire=0)=>prop('mug'+[U,col,R(lv*20),B,tin,flip,fire],()=>{const w=R(19*U),h=R(17*U),s=solid(w,h,R(w/2),R(h*.72),U),H_=tin?8.2:9.4,r=tin?4.5:4.3,f=flip?-1:1,t=1+lv*(H_-2.2);
 s.lathe(tin?[[0,0],[r-.35,0],[r-.25,.3],[r,H_-.25],[r+.25,H_],[r-.12,H_],[r-.3,H_-.4],[r-.45,.5],[0,.4]]:[[0,0],[3.6,0],[4,.5],[r,1.5],[r,H_-.3],[r-.05,H_],[r-.35,H_],[r-.5,H_-.5],[r-.55,1],[0,.7]],col);
 if(lv>.03)s.lathe([[r-.5,t],[0,t]],{r:MT['brew'+B].r.map((_,i,a)=>a[Math.max(1,i-1)]),pat:(u,v)=>0});
 s.tube([[f*(r-.15),H_-1.7,0],[f*(r+2),H_-1.6,0],[f*(r+3),H_-3.8,0],[f*(r+2.2),H_-6,0],[f*(r-.15),H_-6.6,0]],tin?.38:.6,col,{flat:tin?2:1.3});return s.done({fire})});
// the box mill: a drawer, a brass bowl with the beans in, and a crank as long as your hand
const MILL_H=17.4;
const millP=(U,full,B,out)=>prop('mill'+[U,R(full*12),B,R(out*12)],()=>{const w=R(26*U),h=R(33*U),s=solid(w,h,R(w/2),R(h*.76),U);s.box(0,0,0,13.4,1,13.4,'wood').box(0,1,0,12,9.4,12,'wood').box(0,10.4,0,13,.8,13,'wood');
 const z=6+.2;s.box(0,2.2,z,8.6,4.2,.6,{...MT.wood,r:MT.wood.r.map((c,i,a)=>a[Math.min(4,i+1)])});s.ball([0,4.3,z+1.1],.75,'brass');
 s.lathe([[5.6,11.2],[5.7,11.6],[4.9,12],[5,13],[5.4,14.8],[5.6,15],[5.3,15],[5,14.6],[4.4,13.2],[3,12.6],[0,12.5]],'brass');
 const bn={r:MT['brew'+B].r.map((_,i,a)=>a[Math.min(4,i+0)]),s:0};for(let i=0;i<70*(1-full);i++){const a=hash(i,1)*6.283,r=Math.sqrt(hash(i,2))*4.2;s.ball([Math.cos(a)*r,13.1+hash(i,3)*1.3,Math.sin(a)*r],.62,{r:bn.r.map((c,j,l)=>l[Math.min(4,j+1)]),pat:()=>0},{sq:[1.15,.75,.8]})}
 s.lathe([[.45,12],[.45,MILL_H]],'steel');return s.done()});
const crankP=(U,k)=>prop('crank'+[U,k],()=>{const w=R(30*U),h=R(22*U),s=solid(w,h,R(w/2),R(h*.6),U),a=k/40*6.2832,c=Math.cos(a),q=Math.sin(a),L=10.8;s.tube([[0,0,0],[c*L*.5,.5,q*L*.5],[c*L,0,q*L]],.48,'steel',{flat:.7}).lathe([[1,-.4],[1.1,.5],[.6,1],[0,1.1]],'brass').lathe([[.5,0],[.6,.8],[1.35,1.5],[1.6,2.8],[1.2,3.9],[0,4.3]],'red',{at:[c*L,0,q*L]});return s.done()});
// blue enamel, fifteen high. The one everybody's grandmother had
const POT_H=15;
const potP=(U,lean,open,fire=0)=>prop('pot'+[U,R(lean*40),open,fire],()=>{const w=R(36*U),h=R(36*U),s=solid(w,h,R(w*.54),R(h*.66),U);if(lean)s.turn([-7,POT_H-1,0],0,lean);
 s.lathe([[0,0],[7.4,0],[7.9,.5],[7.8,1.4],[6.3,POT_H-.4],[6.5,POT_H],...(open?[[6.1,POT_H],[6,POT_H-.6],[7,3],[0,2.8]]:[])],'blue');if(!open)s.lathe([[6.4,POT_H],[6.6,POT_H+.3],[5.8,POT_H+.9],[2.5,POT_H+1.9],[0,POT_H+2.1]],'blue').ball([0,POT_H+2.9,0],.95,'black');
 s.tube([[-6.4,8.6,0],[-8.6,10.6,0],[-10.4,13.6,0]],u=>1.7-.75*u,'blue',{cap:'iron'});s.tube([[6.2,13,0],[9.4,13.4,0],[10.8,10.4,0],[10.2,6.4,0],[7.2,4.4,0]],.62,'black',{flat:1.4});return s.done({fire})});
// the wire grate you stand things on, over coals
const grateP=(U,H_)=>prop('grate'+[U,H_],()=>{const w=R(34*U),h=R((H_+16)*U),s=solid(w,h,R(w/2),R(h*.7),U);for(const x of[-12,12])for(const z of[-8,8])s.tube([[x,0,z],[x,H_*.5,z],[x,H_,z]],.42,'iron');for(const z of[-8,8])s.tube([[-13,H_,z],[0,H_,z],[13,H_,z]],.42,'iron');for(let x=-12;x<=12;x+=3)s.tube([[x,H_,-8],[x,H_,0],[x,H_,8]],.28,'iron');return s.done({fire:.8})});
const burnerP=U=>prop('burn'+U,()=>{const w=R(34*U),h=R(22*U),s=solid(w,h,R(w/2),R(h*.72),U);s.box(0,0,0,27,3.6,18,'steel').lathe([[5,3.6],[5,4.6],[4.4,5],[0,5]],'iron');for(let i=0;i<4;i++){const a=i*1.571+.785;s.tube([[Math.cos(a)*10,3.8,Math.sin(a)*8],[Math.cos(a)*9,6.4,Math.sin(a)*7],[Math.cos(a)*3,6.4,Math.sin(a)*3]],.5,'iron')}s.lathe([[0,0],[1.5,0],[1.5,1],[0,1.1]],'black',{at:[10,1,9.4]});return s.done()});
const logP=(U,sp,L,r,a,rise,half)=>prop('log'+[U,sp,L,r,R(a*40),R(rise*40),half],()=>{const w=R((L+r*4)*U),h=R((L+r*4)*U),s=solid(w,h,R(w/2),R(h/2),U),c=Math.cos(a)*Math.cos(rise)*L/2,z=Math.sin(a)*Math.cos(rise)*L/2,y=Math.sin(rise)*L/2;s.tube([[-c,-y,-z],[0,r*.08,0],[c,y,z]],r,half?'split':sp,{cap:'split',flat:half?.72:1});return s.done()});
const rockP=(U,r,k)=>prop('rock'+[U,r,k],()=>{const w=R(r*3.8*U),h=R(r*3*U),s=solid(w,h,R(w/2),R(h*.62),U);s.ball([0,r*.35,0],r,'stone',{sq:[1.15+hash(k,1)*.3,.68+hash(k,2)*.2,.9],lump:.09,seed:k+1});return s.done()});
// flame, one pixel at a time: tongues that narrow as they climb and tear off at the top
let flC=null;function flame(x,y,w,h,k=1,seed=0){w=R(w);h=R(h*Math.min(1,.35+k*.65));if(k<.04||h<3)return;if(!flC)flC=document.createElement('canvas');const c=flC;if(c.width<w)c.width=w;if(c.height<h)c.height=h;const q=c.getContext('2d'),im=q.createImageData(w,h),D=im.data,C_=[[176,44,52],[232,104,44],[250,178,64],[255,238,160]],n=(a,b)=>{const i=Math.floor(a),j=Math.floor(b),u=a-i,v=b-j,s=u*u*(3-2*u),t=v*v*(3-2*v),A=hash(i+seed,j),B=hash(i+1+seed,j),E=hash(i+seed,j+1),F_=hash(i+1+seed,j+1);return A+(B-A)*s+(E-A)*t+(A-B-E+F_)*s*t};
 for(let j=0;j<h;j++){const v=1-j/h,sway=Math.sin(T*2.1+v*3+seed)*v*v*w*.10;for(let i=0;i<w;i++){const u=(i+.5-w/2-sway)/(w/2),ed=1-Math.abs(u)/(Math.pow(1-v,.62)*.92+.08);if(ed<=0)continue;const e=ed*1.05+(1-v)*.42-v*.35+(n(i*7/w+3,v*4.2-T*2.6)-.5)*1.05*(0.35+v)+(n(i*15/w,v*8-T*4.4)-.5)*.42;const m=e*k+(k-1)*.3;if(m<.24)continue;const l=C_[m>1.02?3:m>.74?2:m>.46?1:0],o=(j*w+i)*4;D[o]=l[0];D[o+1]=l[1];D[o+2]=l[2];D[o+3]=255}}
 q.clearRect(0,0,c.width,c.height);q.putImageData(im,0,0);g.drawImage(c,0,0,w,h,R(x-w/2),R(y-h),w,h)}
