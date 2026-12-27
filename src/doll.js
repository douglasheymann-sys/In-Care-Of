// ===== The player (and passers-by), built from parts at run time: body, skin, face, hair, clothes, hat, and a bike that shows its upgrades.
const rgb=h=>{h=(C[h]||h).replace('#','');return[0,2,4].map(i=>parseInt(h.slice(i,i+2),16))};
const mix=(h,f)=>{const[r,g,b]=rgb(h);return f<1?[r*f*.96,g*f*.96,Math.min(255,b*f*1.1+6)]:[Math.min(255,r*f+8),Math.min(255,g*f+6),Math.min(255,b*f)]};
class Px{constructor(w,h){this.w=w;this.h=h;this.d=new Uint8ClampedArray(w*h*4)}
 p(x,y,c){x=Math.round(x);y=Math.round(y);if(x<0||y<0||x>=this.w||y>=this.h||!c)return;const i=(y*this.w+x)*4;this.d[i]=c[0];this.d[i+1]=c[1];this.d[i+2]=c[2];this.d[i+3]=255}
 r(x,y,w,h,c){for(let j=0;j<h;j++)for(let i=0;i<w;i++)this.p(x+i,y+j,c)}
 has(x,y){return x>=0&&y>=0&&x<this.w&&y<this.h&&this.d[(y*this.w+x)*4+3]>0}
 l(x0,y0,x1,y1,c,w=1){const n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0),1),o=(w-1)/2;for(let i=0;i<=n;i++){const x=x0+(x1-x0)*i/n,y=y0+(y1-y0)*i/n;for(let a=0;a<w;a++)for(let b=0;b<w;b++)this.p(x+a-o,y+b-o,c)}}
 ring(cx,cy,r,c){for(let a=0;a<48;a++)this.p(cx+Math.cos(a*.131)*r,cy+Math.sin(a*.131)*r,c)}
 ink(){const o=[];for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++)if(!this.has(x,y)&&(this.has(x-1,y)||this.has(x+1,y)||this.has(x,y-1)||this.has(x,y+1)))o.push([x,y]);for(const[x,y]of o)this.p(x,y,INK);return this}
 put(s,ox,oy,y0=0,y1=99){for(let y=y0;y<Math.min(s.h,y1);y++)for(let x=0;x<s.w;x++){const i=(y*s.w+x)*4;if(s.d[i+3])this.p(x+ox,y+oy,[s.d[i],s.d[i+1],s.d[i+2]])}return this}
 cv(){const c=document.createElement('canvas');c.width=this.w;c.height=this.h;const x=c.getContext('2d'),m=x.createImageData(this.w,this.h);m.data.set(this.d);x.putImageData(m,0,0);return c}}
const INK=[12,16,32];
// Colour ramps, dark to light or light to dark, with the hue drifting toward violet in the shade as on the sheets.
const RP=s=>s.split(' ').map(h=>rgb(h));
const SKR=['ffe6cc ffdab8 f9c8a2 f0ae8a e09078 c66c62 a84a4c 87343e 5e2432 421a26','fdc486 fdbb7d f8aa64 f69352 eb7844 d75e35 c04325 a3301f 7e2119 63191a','f0c088 e6ae70 d99b5e ca8549 b46c3c 9b5232 813b28 672b22 4a201d 361818','f8aa64 f69352 f08848 eb7844 d75e35 c04325 a3301f 7e2119 5e1a1a 421416','d6925a c67f48 b67040 a35e38 8c4a2e 753927 5e2b21 49201d 351718 261114','a2683f 925a38 834d31 72402b 5f3325 4d2820 3d1f1b 2f1717 221113 180c10','77493a 6a3f33 5e362d 512d27 442522 371d1d 2c1718 221214 180d10 10090c'].map(RP);
const LIPR=['e08a80 cc6468 b04a54 8e3444 6a2434 4a1826','eb7844 d75e35 c04325 a3301f 7e2119 491c17','d08060 bc5e48 a24638 84322e 632526 421a1c','d75e35 c04325 a3301f 86221f 641a1a 421416','b4604a a04a40 883836 6c2a2c 4e1e22 341418','9a4a42 86393a 6e2c30 562228 3e181e 2a1016','7e3e40 6c3036 58262e 441c24 30141a 200d12'].map(RP);
const HRR=['0b0a10 1b1924 2b2632 3d3442 564552 7a6a78','140807 250f0d 361817 4f2820 6b3a2a 8c543a','250f0d 491c17 632d1e 914423 ba6a31 e08a48','2a0c0c 63191a 8e2a1c c04325 eb7844 ffa864','3a1c10 6b3a1c 94562a c4843c e8b05c ffd98c','4a3018 866034 b48a4a dcb468 f4d890 fff0c0','2b2632 564552 7e7480 a89ca4 d2c6c6 f4e6d6','0a1024 16244a 24407a 3a62a4 6690c8 a0c4e8','2e0c20 64203e 9a3a5e c85e80 ec90a4 ffc8cc','0c1c18 1f3a2e 335a40 4e7c50 7aa464 b4d08a'].map(RP);
const EYR=['2a120c 6b3a1c a8642c','090608 2b2632 564552','14261c 355942 6a814b','101c40 344b7e 6f9ad0','2a1a0c 6a5a28 b0953c','1c202c 565e74 98a0b0'].map(RP),EYEN=['Brown','Dark','Green','Blue','Hazel','Grey'];
const FIXC=RP('fff0c0 ffc860 e08a30 5a2a18 4a7a40 ffd878 a86a20 b83a2c e8485a fff8ec');
const hexOf=c=>'#'+c.map(v=>Math.round(v).toString(16).padStart(2,'0')).join('');
const SKIN=SKR.map(r=>hexOf(r[1])),HAIRC=HRR.map(r=>hexOf(r[3])),EYEC=EYR.map(r=>hexOf(r[2]));
const ramps={};const ramp=h=>ramps[h]??=(()=>{const b=rgb(h),m=(o,t)=>b.map((v,i)=>v+(o[i]-v)*t),d=[20,12,44],l=[255,236,178];return[m(d,.76),m(d,.55),m(d,.28),b,m(l,.26),m(l,.5)]})();
const HAIR=['Long waves','Long and straight','Bob with a fringe','Pixie','Ponytail','Side braid','Curls','Locs','Messy bun','Soft layers','Swept back','Tousled','Side part','Curtain','Buzz cut','Curly top','Topknot'];
const HAIRFREE=[0,1,2,3,4,5,6,7,8,10,11,12,14,15];
// Faces. Any face goes with any body, hair, beard and pronoun. [name, jaw, eyes, brow, nose, resting mouth, narrow neck, lashes]
const FACES=[['Soft',0,0,0,0,'f_smile',1,1],['Bright',1,1,1,0,'f_soft',1,1],['Heart',2,2,0,1,'f_full',1,1],['Quiet',3,3,2,1,'f_small',1,1],['Bold',4,2,3,1,'f_full',1,1],['Dreamy',3,0,1,1,'f_soft',1,1],
 ['Square',4,4,3,2,'m_smile',0,0],['Long',5,5,4,3,'m_level',0,0],['Broad',6,6,3,2,'m_side',0,0],['Fine',3,3,5,2,'m_smile',0,0],['Open',4,1,1,2,'m_smile',0,0],['Lean',5,6,5,1,'m_side',0,0]];
const BEARD=['None','Stubble','Goatee','Short beard','Full beard'],EXTRA=['Nothing','Freckles','Round glasses','Square glasses','Hoop earring','Freckles and glasses'];
const TOPS=[['Work jacket','#b8543a'],['Denim jacket','#3e5c98'],['Green flannel','#4a7a48'],['Mustard sweater','#d8a03c'],['Rain shell','#f0c83c'],['Plum cardigan','#7a4468'],['Cream fisherman knit','#e8dcc4'],['Trail vest','#e07838'],['Black band shirt','#343848'],['Velvet dance shirt','#8c2c48']];
const TOPL_=['work','denim','flannel','rib','parka','denim','cable','straps','tee','rib'],TOPS2=['#6a4a34','#c8a878','#3a4a78','#3a4a78','#5a6478','#e8dcc4','#e8dcc4','#5c4030','#e8dcc4','#e8dcc4'];
const BOTS=[['Jeans','#3a5488'],['Work trousers','#7a5a3c'],['Cycling shorts','#2c3040'],['Long skirt','#6a4a72'],['Dungarees','#46609c'],['Moss cords','#5c6a3c']];
const HATS=[['No hat',0],['Bike helmet','#e8a83c'],['Beanie','#6c7c40'],['Cap','#3c6448'],['Straw hat','#d89848'],['Headscarf','#e8dcc4']],HATK=['','helmet','beanie','cap','straw','band'];
const BODY=['Slight','Broad','Curvy'];
const defLook=()=>({body:0,skin:1,face:0,hair:8,hc:2,eye:2,top:0,bot:0,hat:1,beard:0,extra:0,pron:0});
// ---- the part sheet: one grey picture, where each grey says what a pixel is made of
const partImg=new Image(),faceImg=new Image();let PD=null,PDW=0;
function partsReady(){const c=document.createElement('canvas');c.width=PDW=partImg.width;c.height=partImg.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(partImg,0,0);const d=x.getImageData(0,0,c.width,c.height).data;PD=new Uint8Array(c.width*c.height);for(let i=0;i<PD.length;i++)PD[i]=d[i*4]}
const lay=(o,w,k,f)=>{const p=PARTS[k];if(!p)return;for(let y=0;y<p[3];y++)for(let x=0;x<p[2];x++){const v=PD[(p[1]+y)*PDW+p[0]+x];if(v){const i=(p[5]+y)*w+p[4]+x;if(!f||f(o[i],i))o[i]=v}}};
const colorOf=(L,v,hatc)=>v===1?[5,3,6]:v<20?SKR[L.skin][v-10]:v<25?EYR[L.eye??0][v-20]:v===25?[244,230,214]:v===26?[168,156,160]:v<40?HRR[L.hc][v-30]:v<50?LIPR[L.skin][v-40]:v<60?ramp(topC(L))[v-50]:v<70?ramp(secC(L))[v-60]:v<80?ramp(botC(L))[v-70]:v<90?ramp(hatC(L))[v-80]:FIXC[v-90];
const PW=82,PH=83,hatEdge=(o,w,h,k)=>{const p=PARTS[k],e=new Int16Array(w).fill(-1);if(p)for(let x=0;x<p[2];x++)for(let y=p[3]-1;y>=0;y--)if(PD[(p[1]+y)*PDW+p[0]+x]){e[p[4]+x]=p[5]+y;break}return e};
// ---- the big portrait. m: {mouth, eyes:'open'|'shut'|'happy', sad, nohat}
// The head is laid in two passes, hair behind and everything in front, so a body in any clothes can stand between them.
const pcache=new Map();const cached=(k,f)=>{let c=pcache.get(k);if(c)return c;if(pcache.size>90)pcache.clear();c=f();pcache.set(k,c);return c};
function headLay(L,m,back,o){const F_=FACES[L.face||0],hat=m.nohat?0:L.hat,hk=hat?'hat_'+HATK[hat]:'',edge=hat&&hat!==5?hatEdge(o,PW,88,hk):null,hr=edge?(v,i)=>(i/PW|0)>edge[i%PW]:null,masc=!F_[6],ex=L.extra||0;
 if(back){lay(o,PW,'hb'+L.hair,hr);lay(o,PW,masc?'neck1':'neck0');return o}
 lay(o,PW,'jaw'+F_[1]);const sk=v=>v>=10&&v<16;
 if(L.beard===1)lay(o,PW,'beard1',sk);lay(o,PW,'nose'+F_[4]);const mo=m.mouth||F_[5],bd=L.beard>2;
 if(bd)lay(o,PW,'beard'+L.beard);if(L.beard===2)lay(o,PW,'beard2');
 if(!bd||m.mouth){const p=PARTS['m_'+(bd&&(m.mouth==='talk'||m.mouth==='laugh')?'bopen':mo)];if(p&&!(bd&&/^[fm]_|flat|sad/.test(mo))){const q=new Uint8Array(PW*88);lay(q,PW,'m_'+(bd&&mo!=='kiss'?'bopen':mo));const dy=masc?1:0,by=bd&&L.beard===4?1:0;for(let i=0;i<q.length-PW*2;i++)if(q[i])o[i+(dy+by)*PW]=q[i]}}
 if(ex===1||ex===5)lay(o,PW,'freckles',sk);if(m.eyes==='shut')lay(o,PW,F_[7]?'shut1':'shut0');else if(m.eyes==='happy')lay(o,PW,'happy');else lay(o,PW,'eye'+F_[2]);lay(o,PW,(m.sad?'sad':'brow')+F_[3]);
 lay(o,PW,'ear');if(ex===2||ex===5)lay(o,PW,'round');if(ex===3)lay(o,PW,'square');lay(o,PW,'hf'+L.hair,hr);if(ex===4)lay(o,PW,'earring');if(hat)lay(o,PW,hk);return o}
const inkIn=(p,o,L,dx,h)=>{for(let i=0;i<PW*Math.min(88,h);i++)if(o[i]){const q=colorOf(L,o[i]);p.p(i%PW+dx,i/PW|0,q)}};
// the whole person, head to boots, at the same fineness as the face
function wholeP(L,m={},H_=FH){const p=new Px(FW,H_),bk_=headLay(L,m,1,new Uint8Array(PW*88)),fr=headLay(L,m,0,new Uint8Array(PW*88));inkIn(p,bk_,L,HX,H_);dress(L).onto(p);inkIn(p,fr,L,HX,H_);return p}
const whole=(L,m={})=>cached('W'+JSON.stringify(L)+JSON.stringify(m),()=>wholeP(L,m).ink().cv());
function portrait(L,m={}){return cached(JSON.stringify(L)+JSON.stringify(m),()=>{if(L.w){const f=wholeP(L,m,PH+1).ink(),p=new Px(PW,PH);for(let y=0;y<PH;y++)for(let x=0;x<PW;x++){const i=(y*FW+x+HX)*4;if(f.d[i+3])p.p(x,y,[f.d[i],f.d[i+1],f.d[i+2]])}return p.cv()}
  const o=headLay(L,m,1,new Uint8Array(PW*88));lay(o,PW,'top_'+(L.bot===4&&L.top!==2?'over':TOPL_[L.top]));headLay(L,m,0,o);const p=new Px(PW,PH);inkIn(p,o,L,0,PH);return p.cv()})}
// ---- the same person at the size of the world. 24x38, feet at y=35, centre x=12
function figure(L,v,step=0,shut=0,headOnly=0){const w=24,h=38,b=new Uint8Array(w*h),o=new Uint8Array(w*h),V=v[0],side=v==='side',back=v==='back';
 if(!headOnly){lay(b,w,'sb'+(L.body||0)+V+step);
  for(let y=18;y<36;y++)for(let x=0;x<w;x++){const i=y*w+x,q=b[i];if(botK_(L)===2&&q>=70&&q<80&&y>30)b[i]=12+(q<72?2:0);if(botK_(L)===4&&q>=50&&q<60&&y>21&&x>8&&x<15)b[i]=q+20;}
  if(botK_(L)===3)for(let y=26;y<33;y++){const n=4+((y-26)>>1),x0=12-n,x1=11+n;for(let x=x0;x<=x1;x++)b[y*w+x]=x===x0||x===x1?1:72+((x+(y>>1))%3===0?-1:(x*2)%5===0?1:0);if(y===32)for(let x=x0;x<=x1;x++)b[33*w+x]=1}
  if(patW(L))for(let y=20;y<28;y++)for(let x=0;x<w;x++){const i=y*w+x;if(b[i]>=50&&b[i]<60&&((x+y*2)%4===0))b[i]=51}}
 const S=(x,y,q)=>o[y*w+x]=q,sx=side?1:0;
 if(!back){for(let y=9;y<20;y++){const l=y<17?9:y<18?10:y<19?11:12,r=y<11?14:y<17?15:y<18?15:y<19?14:13;for(let x=l;x<=r;x++)S(x+sx,y,x===l?14:11)}
  if(side)S(17,16,12);for(const yy of[15,16])S(8+sx,yy,yy===15?13:15);
  if(L.beard>1){for(const[x,y]of L.beard===2?[[12,18],[13,18],[12,19],[13,19]]:[[9,16],[9,17],[10,17],[10,18],[11,18],[14,18],[11,19],[12,19],[13,19],[14,17],[15,17],[12,18],[13,18]])S(x+sx,y,31+(x+y)%2);if(L.beard>2)S(12+sx,17,33),S(13+sx,17,33)}
  else S(side?15:12,17,15),S(side?14:13,17,15);
  const E=shut?[[11,15],[12,15],[14,15]]:side?[[15,14],[15,15]]:[[11,14],[11,15],[14,14],[14,15]];if(shut&&side)E.splice(0,3,[14,15],[15,15]);for(const[x,y]of E)S(x,y,1);if(!side&&!shut){S(10,13,FACES[L.face||0][7]?1:31);S(14,13,31)}
  }
 else for(let y=12;y<20;y++)for(let x=y<17?8:10;x<=(y<17?15:13);x++)S(x,y,13);
 const hat=L.hat,hk='sH_'+HATK[hat]+'_'+V,edge=hat&&hat!==5?hatEdge(o,w,h,hk):null;lay(o,w,'sh'+L.hair+V,edge?(q,i)=>(i/w|0)>edge[i%w]:null);if(hat)lay(o,w,hk);
 const up=step?-1:0,p=new Px(w,h),put=(a,dy,ol)=>{for(let y=0;y<h;y++)for(let x=0;x<w;x++){const q=a[y*w+x],Y=y+dy;if(q)p.p(x,Y,colorOf(L,q));else if(ol&&((x&&a[y*w+x-1])||(x<w-1&&a[y*w+x+1])||(y&&a[(y-1)*w+x])||(y<h-1&&a[(y+1)*w+x])))p.p(x,Y,INK)}};
 put(b,0);put(o,headOnly?0:up,1);return p}
function wheelP(p,cx,cy,r,ph,fat){p.ring(cx,cy,r,INK);p.ring(cx,cy,r-1,fat?[110,78,52]:[154,154,168]);for(let k=0;k<2;k++){const a=ph*Math.PI/4+k*Math.PI/2;p.l(cx-Math.cos(a)*(r-2),cy-Math.sin(a)*(r-2),cx+Math.cos(a)*(r-2),cy+Math.sin(a)*(r-2),[109,112,134])}p.p(cx,cy,[251,248,238])}
function bikeSide(p,ph,U,f,ox=0,k=0){const rw=8+ox,fw=27+ox-Math.abs(k)*.6,gy=36,fy=36+k,fc=rgb(U.col||'red'),fd=mix(U.col||'red',.7);wheelP(p,rw,gy,5,ph,U.tires);wheelP(p,fw,fy,5,ph,U.tires);
 for(const q of[[rw,gy,13+ox,29],[13+ox,29,17+ox,gy],[rw,gy,17+ox,gy],[17+ox,gy,24+ox,29+k*.7],[13+ox,29,24+ox,28+k*.7]])p.l(...q,fc);p.l(24+ox,26+k*.7,fw,fy,fd);p.r(23+ox,25+k*.7,5,2,INK);p.r(11+ox,27,6,2,INK);
 if(U.fend){p.l(rw-5,gy-4,rw-2,gy-7,[240,236,220]);p.l(rw-2,gy-7,rw+3,gy-6,[240,236,220]);p.l(fw-4,fy-6,fw+2,fy-7,[240,236,220]);p.l(fw+2,fy-7,fw+5,fy-4,[240,236,220])}
 if(U.rack){p.r(2+ox,29,10,1,[154,154,168]);p.l(4+ox,30,rw,gy,[154,154,168])}
 if(U.light){p.r(28+ox,24+k*.8,3,3,[244,200,74]);p.p(30+ox,25+k*.8,[255,240,176]);p.r(3+ox,30,2,2,[208,48,44])}
 if(U.basket){p.r(26+ox,21+k*.8,8,5,[176,124,76]);p.r(26+ox,23+k*.8,8,1,[106,66,48])}
 if(U.bag){p.r(2+ox,21,9,8,INK);p.r(3+ox,22,7,6,[176,124,76]);p.r(3+ox,24,7,1,[106,66,48]);p.r(6+ox,22,1,6,[208,170,116])}
 if(U.tent){p.r(1+ox,18,10,4,INK);p.r(2+ox,19,8,2,[224,136,56]);p.p(4+ox,19,[184,90,44]);p.p(8+ox,19,[184,90,44])}}
function ik(hx,hy,fx,fy,a,b){const d=Math.min(Math.hypot(fx-hx,fy-hy),a+b-.01),A=Math.acos(clamp((a*a+d*d-b*b)/(2*a*d),-1,1)),B=Math.atan2(fy-hy,fx-hx)-A;return[hx+Math.cos(B)*a,hy+Math.sin(B)*a]}
function rideSide(L,U,ph,k=0){const p=new Px(40,44),bc=botC(L),b=rgb(bc),bd=mix(bc,.7),an=ph*Math.PI/4,hx=16,hy=26,cx=19,cy=36,top=figure(L,k<0?'back':'side');
 const leg=(back)=>{const a=an+(back?Math.PI:0),fx=cx+Math.cos(a)*3,fy=cy+Math.sin(a)*3,[kx,ky]=ik(hx,hy,fx,fy,6.4,6.4),c=back?bd:b;for(const[w,k]of[[back?5:4,INK],[back?3:2,c]]){p.l(hx,hy,kx,ky,k,w);p.l(kx,ky,fx,fy,k===INK?INK:botK_(L)===2?rgb(SKIN[L.skin]):c,w)}p.r(fx-1,fy,5,2,[92,58,36])};
 leg(1);bikeSide(p,ph,U,1,2,k);leg(0);p.ink();const q=new Px(40,44);q.put(top,4,-1,0,28);for(let y=0;y<44;y++)for(let x=0;x<40;x++)if(q.has(x,y)){const i=(y*40+x)*4;p.p(x,y,[q.d[i],q.d[i+1],q.d[i+2]])}
 p.l(18,21,25,25+k*.6,INK,4);p.l(18,21,24,24+k*.6,rgb(topC(L)),2);p.r(25,24+k*.6,3,2,rgb(SKIN[L.skin]));return p}
// A wheel seen end on: a narrow upright oval with tread that rolls, held in a fork, touching the ground at one point.
function wheelFB(p,c,U,ph,back){const fc=rgb(U.col||'red'),t0=U.tires?[74,52,38]:[40,42,56],t1=U.tires?[136,100,66]:[92,95,116];for(let y=30;y<=41;y++){const e=y===30||y===41?1:y===31||y===40?2:3;p.r(c-e,y,e*2,1,INK);if(e>1){const w=e-1;p.r(c-w,y,w*2,1,t0);if((y+ph)%3===0)p.r(c-w,y,w*2,1,t1);p.p(c-w,y,(y+ph)%3===0?[150,152,170]:t1)}}
 p.l(c-4,26,c-4,35,back?mix(U.col||'red',.75):fc);p.l(c+3,26,c+3,35,back?mix(U.col||'red',.75):fc);p.r(c-4,35,1,2,[214,214,224]);p.r(c+3,35,1,2,[214,214,224])}
function rideFB(L,U,v,n){const ph=n>>1;const p=new Px(40,44),c=20,bc=botC(L),b=rgb(bc),fc=rgb(U.col||'red');
 wheelFB(p,c,U,n,v==='back');p.r(c-4,26,8,2,fc);
 for(const[s,x]of[[0,c-9],[1,c+5]]){const u=s===ph%2?2:0;p.r(x,25,4,11-u,INK);p.r(x+1,25,2,9-u,b);p.r(x+1,34-u,2,2,[92,58,36])}
 p.ink();p.put(figure(L,v),8,-1,0,28);
 if(v==='front'){p.r(c-8,26,16,2,INK);p.r(c-7,26,3,1,[154,154,168]);p.r(c+4,26,3,1,[154,154,168]);if(U.fend){p.r(c-3,28,6,2,INK);p.r(c-2,28,4,2,[240,236,220])};if(U.basket){p.r(c-5,25,10,6,INK);p.r(c-4,26,8,4,[176,124,76])}if(U.light){p.r(c-1,28,3,3,[255,240,176])}}
 else{if(U.rack||U.bag){p.r(c-6,24,12,8,INK);p.r(c-5,25,10,6,[176,124,76]);p.r(c-5,27,10,1,[106,66,48]);p.r(c-1,25,2,6,[208,170,116])}if(U.tent){p.r(c-7,21,14,4,INK);p.r(c-6,22,12,2,[224,136,56])}if(U.fend)p.r(c-1,33,2,5,[240,236,220]);p.r(c-1,32,2,2,U.light?[255,80,60]:[120,40,40])}return p}
function parked(U){const p=new Px(40,44);bikeSide(p,1,U,1,2);p.l(20,36,17,41,[109,112,134]);return p.ink().cv()}
function makeDoll(L,U){const d={};for(const v of['front','side','back'])for(let i=0;i<3;i++)d[v+i]=figure(L,v,i).cv();d.shut=figure(L,'front',0,1).cv();if(U){for(let i=0;i<8;i++){d['ride'+i]=rideSide(L,U,i).cv();d['rided'+i]=rideSide(L,U,i,3).cv();d['rideu'+i]=rideSide(L,U,i,-3).cv()}for(let i=0;i<4;i++){d['ridef'+i]=rideFB(L,U,'front',i).cv();d['rideb'+i]=rideFB(L,U,'back',i).cv()}d.bike=parked(U)}return d}
