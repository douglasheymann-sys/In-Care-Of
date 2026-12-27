// ===== Screen, text, touch
const F=ATLAS.f,G=ATLAS.g,C=ATLAS.c,M=ATLAS.m,img=new Image(),cv=document.getElementById('c');let g=cv.getContext('2d',{alpha:false});
let W=195,H=422,SC=6,DPR=3,T=0,SB=50,ST=24;const R=Math.round;
function size(){const d=window.devicePixelRatio||1,vv=window.visualViewport,iw=innerWidth,ih=Math.min(innerHeight,vv?vv.height*(vv.scale||1):1e9);let w=iw,h=ih;if(w/h>.66)w=h*.52;
 SC=Math.max(1,Math.floor(w*d/186));DPR=d;W=Math.ceil(w*d/SC);H=Math.ceil(h*d/SC);cv.width=W;cv.height=H;cv.style.width=W*SC/d+'px';cv.style.height=H*SC/d+'px';g.imageSmoothingEnabled=false;
 // keep every button well clear of the phone's own bars, top and bottom
 const cs=getComputedStyle(document.documentElement),sb=parseFloat(cs.getPropertyValue('--sb'))||0,st=parseFloat(cs.getPropertyValue('--st'))||0;SB=Math.ceil((Math.max(sb,0)+(iw<600?72:20))*d/SC);ST=Math.ceil((Math.max(st,0)+(iw<600?14:10))*d/SC);mask=null}
let mask=null;
function spr(n,x,y,flip,s=1){const f=F[n];if(!f)return;x=R(x);y=R(y);if(flip){g.save();g.translate(x+f[2]*s,y);g.scale(-1,1);g.drawImage(img,f[0],f[1],f[2],f[3],0,0,f[2]*s,f[3]*s);g.restore()}else g.drawImage(img,f[0],f[1],f[2],f[3],x,y,f[2]*s,f[3]*s)}
const foot=(n,x,y,flip)=>{const f=F[n];if(f)spr(n,x-f[2]/2,y-f[3],flip)};
function cvs(c,x,y,flip,s=1){x=R(x);y=R(y);if(flip){g.save();g.translate(x+c.width*s,y);g.scale(-1,1);g.drawImage(c,0,0,c.width*s,c.height*s);g.restore()}else g.drawImage(c,x,y,c.width*s,c.height*s)}
const rect=(x,y,w,h,c)=>{g.fillStyle=C[c]||c;g.fillRect(R(x),R(y),R(w),R(h))};
const fonts={};function fontImg(col){if(fonts[col])return fonts[col];const c=document.createElement('canvas');c.width=img.width;c.height=img.height;const x=c.getContext('2d');x.drawImage(img,0,0);x.globalCompositeOperation='source-in';x.fillStyle=C[col]||col;x.fillRect(0,0,c.width,c.height);
 // keep only the letters, so each colour costs little to draw from
 return fonts[col]=c}
// the few letters the font sheet lacks are a plain letter with a mark over it
const ACC={233:101,237:105,225:97,241:110,243:111,324:110};for(const k in ACC)G[k]=G[ACC[k]];
// quarters and halves, for a road that measures itself
const FRA={188:['X.....X...','XX...X....','.X..X.....','.X.X..X.X.','...X..X.X.','..X...XXX.','.X......X.'],189:['X.....X...','XX...X....','.X..X.....','.X.X..XX..','...X....X.','..X....X..','.X....XXX.'],190:['XXX...X...','.XX..X....','..X.X.....','XX.X..X.X.','...X..X.X.','..X...XXX.','.X......X.']};for(const k in FRA)G[k]=10;
const tw=s=>{let a=0;for(const c of s)a+=G[c.codePointAt(0)]||3;return a};
function text(s,x,y,col='cream',al){if(al==='c')x-=tw(s)/2;if(al==='r')x-=tw(s);x=R(x);const f=fontImg(col);for(const c of s){const k=c.codePointAt(0),p=F['f'+(ACC[k]||k)];if(ACC[k]){if(k===241)rect(x+1,y+1,3,1,col);else{rect(x+2,y+1,1,1,col);rect(x+3,y,1,1,col)}}if(FRA[k])FRA[k].forEach((r,j)=>{for(let i=0;i<10;i++)if(r[i]==='X')rect(x+i,y+1+j,1,1,col)});if(p)g.drawImage(f,p[0],p[1],p[2],p[3],x,R(y),p[2],p[3]);x+=G[k]||3}}
const wc=new Map();function wrap(s,w){const k=w+s;if(wc.has(k))return wc.get(k);const o=[];let l='';for(const q of s.split(' ')){const t=l?l+' '+q:q;if(tw(t)>w&&l){o.push(l);l=q}else l=t}if(l)o.push(l);if(wc.size>300)wc.clear();wc.set(k,o);return o}
function para(s,x,y,w,col,lh=11){const l=wrap(s,w);l.forEach((q,i)=>text(q,x,y+i*lh,col));return y+l.length*lh}
function box(x,y,w,h,fill='navy',edge='cream'){x=R(x);y=R(y);w=R(w);h=R(h);rect(x+2,y,w-4,h,'ink');rect(x,y+2,w,h-4,'ink');rect(x+3,y+1,w-6,h-2,edge);rect(x+1,y+3,w-2,h-6,edge);rect(x+3,y+2,w-6,h-4,fill);rect(x+2,y+3,w-4,h-6,fill)}
// ---- touch
const P={down:false,x:0,y:0,sx:0,sy:0,t:0,tap:null,ui:false,stick:false};
const ev=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left)/r.width*W,(e.clientY-r.top)/r.height*H]};
addEventListener('pointerdown',e=>{e.preventDefault();Snd.start();if(P.down)return;[P.x,P.y]=ev(e);P.sx=P.ox=P.x;P.sy=P.oy=P.y;P.down=true;P.t=T;P.id=e.pointerId;P.moved=false;P.ui=hits.some(h=>P.x>=h[0]&&P.x<=h[0]+h[2]&&P.y>=h[1]&&P.y<=h[1]+h[3])},{passive:false});
addEventListener('pointermove',e=>{if(P.down&&e.pointerId===P.id){[P.x,P.y]=ev(e);if(Math.hypot(P.x-P.ox,P.y-P.oy)>7)P.moved=true}});
addEventListener('pointerup',e=>{Snd.start();if(!P.down||e.pointerId!==P.id)return;P.down=false;if(!P.moved&&(T-P.t<.4||P.ui))P.tap=[P.ox,P.oy];P.ui=false});
addEventListener('pointercancel',()=>{P.down=false;P.ui=false});for(const e of['touchmove','gesturestart','contextmenu'])addEventListener(e,x=>x.preventDefault(),{passive:false});
const keys={};addEventListener('keydown',e=>{Snd.start();keys[e.key]=1;if(e.key===' '||e.key==='Enter')P.key=1;if(e.key==='Escape')P.esc=1});addEventListener('keyup',e=>keys[e.key]=0);
let hits=[],hits2=[];
// a button: draws, remembers its place, and reports a tap
function btn(x,y,w,h,label,o={}){const p=P.down&&P.ui&&P.ox>=x&&P.ox<=x+w&&P.oy>=y&&P.oy<=y+h;hits2.push([x,y,w,h]);if(!o.bare)box(x,y,w,h,p?'t2':o.fill||'navy2',p?'gold':o.edge||'slate');
 if(o.icon)spr(o.icon,x+5,y+h/2-7);const L=Array.isArray(label)?label:label?[label]:[];const lh=11,y0=y+(h-L.length*lh)/2+2;L.forEach((l,i)=>text(l,o.left?x+(o.icon?22:9):x+w/2,y0+i*lh,o.col||'cream',o.left?'':'c'));if(o.right)text(o.right,x+w-8,y0,o.rcol||'gold','r');
 if(P.tap&&P.tap[0]>=x&&P.tap[0]<=x+w&&P.tap[1]>=y&&P.tap[1]<=y+h&&!o.off){P.tap=null;Snd.pick();return true}return false}
// ---- talk: promises, so a scene reads like a script
const V={marit:210,dell:130,june:330,ansel:118,roz:180,teo:150,priya:260,hollis:170,linh:240,graham:105};
let dlg=null;const NAME=s=>s[0]==='@'?(+s.slice(1)>=1000&&!(dlg&&dlg.with===s)?(S_.tf&&S_.tf[NEIGH[+s.slice(1)-1000].n]?.i?NEIGH[+s.slice(1)-1000].n:'Neighbor'):dlg&&dlg.with===s&&dlg.nm||(aboard?'Passenger':'Passerby')):s[0].toUpperCase()+s.slice(1),VO=w=>w&&w[0]==='@'?120+(+w.slice(1)*37)%210:V[w]||240;
const say=(who,s,e='warm')=>new Promise(r=>{dlg={...(dlg||{}),k:'say',who,e,s,n:0,t:.08,r,ch:null}});
const act=(s,e='')=>new Promise(r=>{dlg={...(dlg||{}),k:'act',e,s,n:0,t:.08,r,ch:null}});
const ask0=(...o)=>new Promise(r=>{dlg={...(dlg||{k:'act',s:'',who:null}),ch:o.filter(Boolean),r,t0:T}});
// what you choose to say, you are seen saying. Lines that end in punctuation are speech; the rest are things you do.
const ask=async(...o)=>{const i=await ask0(...o),l=o.filter(Boolean)[i]||'';if(dlg&&dlg.with&&!bed&&/[.?!…”]$/.test(l))await new Promise(r=>{dlg={...dlg,k:'you',s:/^Say “.*”$/.test(l)?l.slice(5,-1):/^“[^“]*”$/.test(l)?l.slice(1,-1):l,n:0,t:.05,r,ch:null,hold:0}});return i};
// a person's face: the resting portrait, with a changed brow, eyes or mouth laid over it
const EXPR={grin:'glad',laugh:'laugh',down:'sad',sad:'sad',flat:'flat',cold:'flat',shut:'shut'};
function face_(n,e,x,y,flip,s=1,talking,blink){if(n[0]==='@'){const L=lookOf(+n.slice(1));cvs(portrait(L,talking?{mouth:'talk',sad:e==='down'?1:0}:e==='down'?{mouth:'sad',sad:1}:blink?{eyes:'shut'}:{}),x,y,flip,s);return}const f=F[n+'_port'];if(!f)return;let k=EXPR[e]||(e==='warm'&&!talking&&typeof tierOf==='function'&&tierOf(n)>=3?'glad':'');if(talking&&e!=='laugh')k=e==='down'||e==='sad'?'sadtalk':'talk';else if(blink&&!k)k='shut';const p=k&&FACEP[n+'.'+k];x=R(x);y=R(y);g.save();if(flip){g.translate(x+f[2]*s,y);g.scale(-1,1)}else g.translate(x,y);g.drawImage(img,f[0],f[1],f[2],f[3],0,0,f[2]*s,f[3]*s);if(p)g.drawImage(faceImg,p[0],p[1],p[2],p[3],p[4]*s,p[5]*s,p[2]*s,p[3]*s);g.restore()}
const mine=(e,talking)=>portrait(S_.look,talking?{mouth:'talk',sad:e==='down'?1:0}:e==='down'?{mouth:'sad',sad:1}:e==='grin'?{eyes:'happy'}:T%4.3<.12?{eyes:'shut'}:{});
function talkStep(dt){const d=dlg;if(!d||d.ch)return;d.t-=dt;while(d.t<=0&&d.n<d.s.length){const c=d.s[d.n++];d.t+='.?!'.includes(c)?.2:c===','?.12:c==='…'?.4:.022;if(c!==' '&&d.n%2)Snd.blip(d.k==='act'?90:d.k==='you'?[210,250,140][S_.look.pron]:VO(d.who))}
 if(d.k==='you'&&d.n>=d.s.length){d.hold=(d.hold||0)+dt;if(d.hold>.75&&d.r){const r=d.r;d.r=null;r();return}}
 if(P.tap||P.key){P.tap=null;P.key=0;if(d.n<d.s.length)d.n=d.s.length;else{const r=d.r;d.r=null;d.wait=T;r&&r()}}}
let bed=null;
function talkDraw(){const d=dlg,w=W-12,bot=H-SB;let oh=0;const ol=d.ch?d.ch.map(o=>wrap(o,w-24)):[];for(const l of ol)oh+=l.length*11+13;
 const TL=wrap(d.s,w-18).length*11,TH2=Math.max(58,TL+(d.k==='act'?16:27)),ty=Math.min(bot-TH2-(d.ch?oh+4:42),H*.6),sp=d.n<d.s.length&&(T*9|0)%2===1;
 if(d.with){g.fillStyle='rgba(10,14,36,.42)';g.fillRect(0,0,W,H)}
 if(d.with&&!bed){const s=2,n=d.with,f=F[n+'_port']||[0,0,PW,PH],br=(T*.9|0)%2;g.save();g.beginPath();g.rect(0,0,W,ty+3);g.clip();
  if(d.k==='you')cvs(mine(d.e,sp),W/2-PW,ty-PH*s+br*2+2,1,s);
  else{const e=d.ch?((T-d.t0)%5>3.4&&d.e!=='flat'?'away':d.e):d.e,turn=e==='away'||e==='cold';face_(n,e,W/2-f[2],ty-f[3]*s+br*2+(e==='down'?4:0),turn,s,d.k==='say'&&sp,T%3.7<.12)}g.restore()}
 else if(!bed&&!d.with&&d.k==='say'&&F[d.who+'_port']){const f=F[d.who+'_port'];g.save();g.beginPath();g.rect(0,0,W,ty+2);g.clip();box(10,ty-f[3]-2,f[2]+8,f[3]+10,'navy2','slate');face_(d.who,d.e,14,ty-f[3]+2,0,1,sp,T%3.7<.12);g.restore()}
 if(bed){bed(ty);rect(0,ty+4,W,H-ty,'#0b1024')}
 const you_=d.k==='you';box(6,ty,w,TH2,you_?'t1':'navy');if((d.k==='say'&&d.who)||you_){text(you_?'You':NAME(d.who),14,ty+7,'gold');let k=d.n,y=ty+20;for(const l of wrap(d.s,w-18)){text(l.slice(0,Math.max(0,k)),14,y);k-=l.length+1;y+=11}}else{let k=d.n??999,y=ty+9;for(const l of wrap(d.s,w-18)){text(l.slice(0,Math.max(0,k)),14,y,'wat3');k-=l.length+1;y+=11}}
 if(!d.ch){if(d.n>=d.s.length&&(T*2|0)%2)rect(W-20,ty+TH2-9,5,3,'gold')}
 else{let y=ty+TH2+3;ol.forEach((l,i)=>{const h=l.length*11+10;if(btn(6,y,w,h,l,{left:1,off:T-d.t0<.2})){const r=d.r;d.ch=null;d.s='';d.n=0;d.k='act';r(i)}y+=h+3});P.tap=null}}
// small message that does not stop play
let toasts=[];const toast=(s,ic)=>{if(toasts.some(t=>t.s===s))return;toasts.push({s,ic,t:3.6});Snd.pick()};
function toastDraw(dt){if(bed||dlg||brew||blaze||mode2==='card')return;const lf=!menu&&!room&&onLeif();let y=menu?H-SB-92:lf?H-SB-118:ST+27;for(const t of toasts.slice(0,lf?1:3)){t.t-=dt;const l=wrap(t.s,W-60),h=l.length*11+9;box(18,y,W-36,h,'navy',t.ic?'gold':'slate');if(t.ic==='phone')phoneIc(23,y+h/2-7);else if(t.ic==='moon')moonIc(23,y+h/2-6);else if(t.ic)spr(t.ic,23,y+h/2-7);l.forEach((q,i)=>text(q,t.ic?40:26,y+6+i*11));y+=h+3}toasts=toasts.filter(t=>t.t>0)}
let fade=1,fadeTo=null;const go=f=>new Promise(r=>{fadeTo=()=>{f&&f();r()}});
function drawFade(dt){if(fadeTo){fade+=dt*4;if(fade>=1.1){const f=fadeTo;fadeTo=null;fade=1;f()}}else if(fade>0)fade-=dt*3;if(fade>0){g.fillStyle=`rgba(8,10,24,${Math.min(1,Math.ceil(fade*4)/4)})`;g.fillRect(0,0,W,H)}}
// a tiny beat game, used for pumping a tire and for dancing
let beat=null;const playBeat=(n,label,bpm=80,o={})=>new Promise(r=>{beat={n,label,bpm,hit:0,miss:0,t:0,r,...o,fx:0,last:-1}});
function beatDraw(dt){const b=beat;b.t+=dt;const per=60/b.bpm,ph=(b.t%per)/per,near=Math.min(ph,1-ph)*per,cx=W/2,cy=H*.62;b.fx=Math.max(0,b.fx-dt*4);g.fillStyle='rgba(10,14,36,.3)';g.fillRect(0,0,W,H);const k=Math.floor(b.t/per+.5);
 box(cx-62,cy-46,124,94,'navy');text(b.label,cx,cy-38,'cream','c');const ringr=(r,c)=>{for(let a=0;a<60;a++)rect(cx+Math.cos(a*.105)*r-1,cy+Math.sin(a*.105)*r-1,2,2,c)};ringr(12,b.fx>0?'gold':'slate');ringr(12+(1-ph)*18,'wat3');if(b.fx>0)rect(cx-5,cy-5,10,10,'gold');
 for(let i=0;i<b.n;i++)rect(cx-b.n*4+i*8,cy+36,6,5,i<b.hit?'gold':'slate2');if(P.tap||P.key){P.tap=null;P.key=0;if(near<.17&&b.last!==k){b.hit++;b.last=k;b.fx=1;Snd.clack();Snd.pick()}else{b.miss++;Snd.clack()}if(b.hit>=b.n){beat=null;b.r(b.miss)}}}
