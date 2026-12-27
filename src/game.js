// ===== The game itself: riding, walking, days, needs, shops, saving
const KEY='slowpost-v2';
const fresh=()=>({look:defLook(),name:'',money:12,food:72,water:80,tire:82,chain:78,flat:0,bag:{water:0},up:{},col:'red',camp:{},closet:[],hairown:HAIRFREE.slice(),day:1,min:8*60+10,q:0,jobs:[],done:0,rel:{},f:{},notes:[],seen:{},tent:null,bike:null,x:61.2*16,y:101*16,on:1,room:null,picked:{},steer:0,arrow:1,partner:{},coffee:0,score:0,en:100,me:{},news:[],ni:0,sms:[],smq:[],prom:[],hurt:null});
let S_=fresh(),doll=null,npcDoll={},mode='title',menu=null,near=null,act2=null,cam={x:0,y:0},you={x:0,y:0,a:-Math.PI/2,v:0,ph:0,dir:'back',flip:false,idle:0,jog:0},room=null,drops=[],bellT=-9,busy=false,zone='',zoneT=0,cars=[],anims=[],still=0,scene=null,wx_='clear';
const save=()=>{try{if(mode==='play'){S_.x=room?room.door.x:you.x;S_.y=room?room.door.y+7:you.y;localStorage.setItem(KEY,JSON.stringify(S_))}}catch(e){}};
const hasSave=()=>{try{return !!localStorage.getItem(KEY)}catch(e){return false}};
const load=()=>{try{S_={...fresh(),...JSON.parse(localStorage.getItem(KEY))};if(S_.q===14&&!S_.f.end){S_.q=13;S_.f.danceDay=0}return true}catch(e){return false}};
const bikeU=()=>({...S_.up,col:S_.col,bag:1,tent:!S_.tent});const redoll=()=>{doll=makeDoll(S_.look,bikeU())};
const hour=()=>S_.min/60,night=()=>hour()<6.3||hour()>=18.6;
const have=k=>(S_.bag[k]||0)>0,give=(k,n=1)=>{if(n<0&&/^q_/.test(k)&&k!=='q_key')S_.done++;S_.bag[k]=(S_.bag[k]||0)+n;if(S_.bag[k]<=0)delete S_.bag[k]};
const pay=n=>{S_.money+=n};const note=(s)=>{if(!S_.notes.includes(s)){S_.notes.unshift(s);if(S_.notes.length>40)S_.notes.pop();toast('Noted: '+s,'it_page')}};
const cap=()=>2+(S_.up.rack?2:0)+(S_.up.basket?1:0);
// weather is fixed by the day, so everyone sees the same rain
const weather=()=>S_.f.fair&&S_.f.fair[S_.day]&&hour()>5?'clear':S_.day===1?(hour()>17?'rain':'clear'):['clear','rain','fog','clear','clear','rain'][hash(S_.day,5)*6|0];
// ---- riding. The bike has a heading and a speed; your thumb says where you would like to go.
let nearLine=null;
function trailHelp(x,y,ax,ay){let best=null,bd=30;for(const k of['trail','bikeN','bikeS','lakeloop','linear','over','ridge','wild','salt','salt2','lane3','ridge2','balch']){const L=lines[k];for(let i=0;i<L.length;i+=2){const dx=L[i][0]*16-x,dy=L[i][1]*16-y;if(dx>30||dx<-30||dy>30||dy<-30)continue;const d=Math.hypot(dx,dy);if(d<bd){bd=d;best=[L,i]}}}
 if(!best)return null;const[L,i]=best;const s=(d)=>{const j=clamp(i+d*5,0,L.length-1),p=L[j];return[p[0]*16-x,p[1]*16-y]};const f=s(1),b=s(-1),df=f[0]*ax+f[1]*ay,db=b[0]*ax+b[1]*ay;const p=df>=db?f:b,n=Math.hypot(...p);if(n<8)return null;return[p[0]/n,p[1]/n,bd]}
const surf=(x,y)=>cellAt(x,y);
const SLIP=[4,-4,8,-8,12,-12,16,-16];
function move(dx,dy){const r=S_.on?4:3;let hit=0;const t=(x,y)=>room?roomBlocked(x,y):blocked(x,y,r);
 if(!t(you.x+dx,you.y))you.x+=dx;else{hit=1;if(Math.abs(dx)>.01){for(const s of S_.on?SLIP:SLIP.slice(0,6))if(!t(you.x+dx,you.y+s)&&!t(you.x,you.y+Math.sign(s))){you.y+=Math.sign(s)*Math.min(1,Math.abs(dx)+.2);hit=.4;break}}}
 if(!t(you.x,you.y+dy))you.y+=dy;else{hit=Math.max(hit,1);if(Math.abs(dy)>.01){for(const s of S_.on?SLIP:SLIP.slice(0,6))if(!t(you.x+s,you.y+dy)&&!t(you.x+Math.sign(s),you.y)){you.x+=Math.sign(s)*Math.min(1,Math.abs(dy)+.2);hit=.4;break}}}return hit}
function input(){let ax=0,ay=0;if(P.down&&!P.ui&&P.moved){if(S_.steer===1){const X=you.x-(room?room.cx:cam.x),Y=you.y-(room?room.cy:cam.y)-10;ax=(P.x-X)/46;ay=(P.y-Y)/46}
  else{let dx=P.x-P.sx,dy=P.y-P.sy,m=Math.hypot(dx,dy);if(m>26){P.sx+=dx*(m-26)/m;P.sy+=dy*(m-26)/m;dx=P.x-P.sx;dy=P.y-P.sy;m=26}if(m>3){ax=dx/22;ay=dy/22}}const m=Math.hypot(ax,ay);if(m>1){ax/=m;ay/=m}}
 if(keys.ArrowLeft||keys.a)ax=-1;if(keys.ArrowRight||keys.d)ax=1;if(keys.ArrowUp||keys.w)ay=-1;if(keys.ArrowDown||keys.s)ay=1;const m=Math.hypot(ax,ay);return m>1?[ax/m,ay/m]:[ax,ay]}
const wrapA=a=>{while(a>Math.PI)a-=Math.PI*2;while(a<-Math.PI)a+=Math.PI*2;return a};
function rideStep(dt){const[ax,ay]=busy?[0,0]:input(),m=Math.hypot(ax,ay),s=surf(you.x,you.y),dirt=s===2||s===3||s===7||s===18,off=s===0||s===1||s===14||s===15||s===8||s===9;
 let top=s===4||s===5||s===10||s===11||s===16?122:s===2||s===7||s===18?128:s===3?98:58;if(S_.up.tires&&(off||s===3))top*=1.35;if(S_.coffee>0)top*=1.08;if(S_.food<18)top*=.8;if(S_.water<15)top*=.85;if(S_.chain<20)top*=.82;if(S_.flat)top=34;top*=slow_();const gr=gradeNow();top*=gr>0?1/(1+gr*.07):Math.min(1.3,1-gr*.035);if(gr>2)tire(dt*gr*.02);
 if(m>.08){let tx=ax,ty=ay;you.jog=0;
   // the trail takes the bends for you when you are roughly pointing along it
   if((dirt||s===4)&&!S_.noassist){const h=trailHelp(you.x,you.y,ax/m,ay/m);if(h&&(h[0]*ax+h[1]*ay)/m>.62){tx=h[0];ty=h[1]}}
   const want=Math.atan2(ty,tx),d=wrapA(want-you.a),sp=you.v;
   if(Math.abs(d)>2.2&&sp>26)you.v=Math.max(20,you.v-260*dt); // pulling back is the brake
   else{const rate=sp<30?11:7.6-3.2*Math.min(1,sp/130);you.a=wrapA(you.a+clamp(d,-rate*dt,rate*dt));const target=top*(.42+.58*Math.min(1,m))*(1-.28*Math.min(1,Math.abs(d)/1.6));you.v+=(target-you.v)*Math.min(1,dt*(target>you.v?2.3:3.2))}}
 else{ // let go and it rolls on, still following a trail
   const stop=nearNPC&&nearNPC.d<48||doors.some(d=>Math.abs(d.x-you.x)<34&&you.y>d.y-6&&you.y<d.y+34);you.v-=you.v*dt*(stop?5:off?2.2:dirt?.7:1.35)+dt*(off?20:stop?30:9)+dt*clamp(gr,-9,12)*4.2;if(you.v<5)you.v=0;if(you.v>24&&(dirt||s===4)){const h=trailHelp(you.x,you.y,Math.cos(you.a),Math.sin(you.a));if(h&&h[0]*Math.cos(you.a)+h[1]*Math.sin(you.a)>.7){const d=wrapA(Math.atan2(h[1],h[0])-you.a);you.a+=clamp(d,-4*dt,4*dt)}}}
 const vx=Math.cos(you.a)*you.v,vy=Math.sin(you.a)*you.v,ox=you.x,oy=you.y,hit=move(vx*dt,vy*dt);if(hit>=1)you.v*=Math.max(0,1-dt*7);
 const dist=Math.hypot(you.x-ox,you.y-oy);const o=you.ph;you.ph+=dist/8.5;if((o|0)!==(you.ph|0)&&you.v>14){if((off||s===3)&&hash(you.ph|0,3)<.6)drops.push({x:you.x-Math.cos(you.a)*8,y:you.y,vx:-vx*.15,vy:-8,l:.35,c:s===3?'path3':'g3'})}
 if(s===7||s===18)if((o/3|0)!==(you.ph/3|0))Snd.clack();
 if(you.hop>0)you.hop-=dt;else if(you.v>44)for(const h of HUMP)if(you.x>h[0]-4&&you.x<h[0]+h[2]+4&&you.y>h[1]-4&&you.y<h[1]+h[3]+4){you.hop=.24;Snd.clack();break}
 // wear: dirt and rain are hard on a bike, fenders and gravel tires help
 if(!S_.f.nowear){const w=dist/16;tire(w*(off?.045:s===3?.03:.022)*(wx_==='rain'?1.2:1)*(S_.up.gear?.75:1)*(S_.coffee>0?.5:1));S_.chain=Math.max(0,S_.chain-w*(wx_==='rain'&&!S_.up.fend?.028:.011));S_.tire=Math.max(0,S_.tire-w*(off?.03:s===3?.018:.007)*(S_.up.tires?.45:1));S_.water=Math.max(0,S_.water-w*.012*(S_.up.gear?.6:1));S_.food=Math.max(0,S_.food-w*.007*(S_.up.gear?.6:1));if(S_.tire<=0&&!S_.flat){S_.flat=1;Snd.splash();toast('A long hiss. Your back tire is flat.','it_kit')}}
 const deg=you.a*180/Math.PI,ad=Math.abs(deg);
 // eight views, with a little stickiness so the picture never flickers between two
 const sect=Math.round(you.a/(Math.PI/4)),cur=you.sect??sect;if(Math.abs(wrapA(you.a-cur*Math.PI/4))>.5)you.sect=((sect+8)%8);else you.sect=((cur%8)+8)%8}
function walkStep(dt){const[ax,ay]=busy?[0,0]:input(),m=Math.hypot(ax,ay),slow=S_.food<10||S_.water<8?.75:1,v=(room?66:72)*slow*(room?1:slow_());you.v=0;if(m>.1){you.idle=0;const k=v*(.55+.45*m)*dt;move(ax/m*k,ay/m*k);const o=you.ph;you.ph+=k/7;if((o|0)!==(you.ph|0)&&(you.ph|0)%2===0)Snd.tyre(.5,'gravel');if(Math.abs(ax)>Math.abs(ay)*1.05){you.dir='side';you.flip=ax<0}else if(Math.abs(ay)>Math.abs(ax)*1.05)you.dir=ay>0?'front':'back'}else{you.ph=0;you.idle+=dt}}
function youDraw(x,y){if(you.hop>0)y-=Math.sin(you.hop/.24*Math.PI)*3;if(aboard)return;const fl=you.fall;if(fl){shadow(x,y,10);const k=Math.min(1,fl.t*4),z=Math.sin(Math.min(1,fl.t*1.7)*Math.PI)*(10+fl.sev*26);g.save();g.translate(R(x),R(y-8-z));g.rotate((fl.vx<0?-1:1)*(k*Math.PI/2+(fl.t<.55?fl.t*fl.sev*7:0)));g.drawImage(doll.side0,-12,-20);g.restore();if(fl.t>.6)for(let i=0;i<3;i++){const a=T*4+i*2.1;rect(x+Math.cos(a)*11,y-20+Math.sin(a)*4,2,2,'gold')}return}if(!S_.on){const i=you.idle===0?1+(you.ph|0)%2:0;const c=doll[you.dir+(you.idle===0&&(you.ph|0)%2===0&&!0?1:i?2:0)];shadow(x,y,6);cvs(c,x-12,y-35,you.dir==='side'&&you.flip);return}
 const ph=(you.ph|0)%8,s=you.sect??6;bikeShade(x,y,s===0||s===1||s===7?1:s===2||s===6?0:-1,s===1||s===3?3:s===5||s===7?-3:0);
 if(s===0||s===4)cvs(doll['ride'+ph],x-20,y-42,s===4);else if(s===1||s===3)cvs(doll['rided'+ph],x-20,y-42,s===3);else if(s===7||s===5)cvs(doll['rideu'+ph],x-20,y-42,s===5);else cvs(doll[(s===2?'ridef':'rideb')+ph%4],x-20,y-42)}
// each wheel has its own small shadow, right where it touches
const bikeShade=(x,y,d,k=0)=>{g.fillStyle='rgba(12,16,40,.32)';if(!d){g.fillRect(R(x-6),R(y-2),12,3);g.fillRect(R(x-4),R(y-3),8,5);return}for(let i=0;i<=20;i++){const u=i/20,yy=y-1+k*Math.max(0,(u-.1)/.9),w=u<.28||u>.72;g.fillRect(R(x+d*(-13+u*25)),R(yy-(w?1:0)),2,w?3:1)}};
const shadow=(x,y,r)=>{g.fillStyle='rgba(12,16,40,.3)';g.fillRect(R(x-r),R(y-2),r*2,3);g.fillRect(R(x-r+2),R(y-3),r*2-4,5)};
// ---- people in the world: who is where, by the clock
let nearNPC=null;const at_=(p,h)=>{for(const s of SCHED[p])if(s[0]<s[1]?h>=s[0]&&h<s[1]:h>=s[0]||h<s[1])return s;return null};
const npcs=[];for(const id in SCHED_IDS)npcs.push({id,x:0,y:0,room:null,face:'front',home:null,wt:0});
function npcStep(dt){const h=hour();for(const p of npcs){if(p.lock)continue;let s=PLACE(p.id,h)||at_(p.id,h);const tr=s?s[2]:'gone',tx=s?s[3]:0,ty=s?s[4]:0,key=tr+tx+','+ty;
  if(p.key!==key){const seen=p.room===(room?room.id:null)&&p.key&&dist2(p,you)<200;if(!seen||!p.key||S_.jump){p.key=key;p.room=tr==='world'?null:tr;p.x=tx*16;p.y=ty*16;p.act=s&&s[5]}}
  const here=p.room===(room?room.id:null);p.here=here;if(!here){p.d=999;continue}const d=Math.hypot(p.x-you.x,(p.y-you.y)*1.1);p.d=d;
  // small tells: hands stay busy; some look up only once you are leaving
  const vx=Math.cos(you.a)*you.v,vy=Math.sin(you.a)*you.v,leaving=S_.on&&(vx*(you.x-p.x)+vy*(you.y-p.y))>300,to=()=>Math.abs(you.x-p.x)>Math.abs(you.y-p.y)?(you.x>p.x?'r':'l'):you.y>p.y?'front':'back';const r=S_.rel[p.id]?.ch||0;
  p.face=dlg&&dlg.with===p.id?to():T-bellT<1.6&&d<190?to():d<(r>1?80:48)?to():leaving&&d<150?to():p.act||'front'}
 if(S_.jump)S_.jump=0}
const dist2=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
// Ansel (or whoever) riding along beside you
let buddy=null;function buddyStep(dt){const b=buddy;if(!b)return;if(b.over){if(b.li<b.lines.length&&T-b.over>1.4){b.li=b.lines.length;bark(b.id,b.lines[b.lines.length-1])}if(room||Math.hypot(you.x-b.x,you.y-b.y)>250){const n=npcs.find(n=>n.id===b.id);if(n)n.lock=0;buddy=null;S_.jump=1}return}const L=lines.trail;const p=L[Math.round(b.i)];const tx=p[0]*16,ty=p[1]*16+5;const d=Math.hypot(you.x-tx,you.y-ty),yi=nearestI(you);if(d>900||room){npcs.find(n=>n.id===b.id).lock=0;buddy=null;S_.jump=1;return}const lead=(b.i-yi)*b.s;let want=d>220?0:lead>9?45:lead<-6?165:Math.max(56,you.v*1.02);if(d>150)want=lead>0?0:170;b.v+=(want-b.v)*Math.min(1,dt*2);const st=b.v*dt/ (16/3);b.i=clamp(b.i+b.s*st,0,L.length-1);b.x=tx;b.y=ty;b.ph=(b.ph||0)+b.v*dt/8.5;const q=L[clamp(Math.round(b.i+b.s*3),0,L.length-1)];b.a=Math.atan2(q[1]-p[1],q[0]-p[0]);
 b.t=(b.t??2)-(d<64&&you.v>20?dt:0);if(b.t<0&&b.li<b.lines.length){bark(b.id,b.lines[b.li++]);b.t=5.4}if(b.i<=0||b.i>=L.length-1||Math.abs(b.i-b.end)<4){const f=b.done,n=npcs.find(n=>n.id===b.id);b.over=T;b.v=0;if(n)n.lock=1;f&&f()}}
const nearestI=o=>{let k=0,bd=1e9;const L=lines.trail;for(let i=0;i<L.length;i+=3){const d=Math.hypot(L[i][0]*16-o.x,L[i][1]*16-o.y);if(d<bd){bd=d;k=i}}return k};
// overheard talk floats over whoever is talking
let bk=null,barks=[];const bark=(who,s)=>{bk={who,s,n:0,t:0,l:s.length*.045+1.6}},barkQ=l=>{barks.push(...l);if(barks.length>8)barks.length=8};
function barkPos(w){if(w==='*')return[W/2,H*.4];const f=clm&&clm.id===w?clm.w:clm&&clm.riv&&w[0]==='@'?clm.riv.find(r=>r.seed===+w.slice(1)):w[0]==='@'?folk.find(f=>f.seed===+w.slice(1)&&!f.in):buddy&&buddy.id===w?buddy:npcs.find(p=>p.id===w&&p.here);if(!f)return null;return[f.x-(room?room.cx:R(cam.x)),f.y-(room?room.cy:R(cam.y))-39]}
function barkDraw(dt){if(!bk&&barks.length){const b=barks.shift();if(aboard||barkPos(b[0]))bark(...b);else barks=[]}if(!bk)return;if(!aboard&&!barkPos(bk.who)){bk=null;barks=[];return}if(dlg||menu||beat||mode2){bk=null;barks=[];return}bk.t+=dt;const o=bk.n;bk.n=Math.min(bk.s.length,bk.t*34);if((o/3|0)!==(bk.n/3|0)&&bk.n<bk.s.length)Snd.blip(VO(bk.who),.4);
 const l=wrap(bk.s,118),nm=bk.who[0]==='@'||bk.who==='*'?'':NAME(bk.who),w=Math.max(nm?tw(nm):0,...l.map(tw))+13,h=l.length*11+(nm?18:7);let p=barkPos(bk.who);if(p&&(p[0]<-30||p[0]>W+30||p[1]<10||p[1]>H-SB+20))p=null;const x=p?clamp(p[0]-w/2,4,W-w-4):R(W/2-w/2),y=p?clamp(p[1]-h,ST+30,H-SB-60):H-SB-40-h;box(x,y,w,h,'cream','cream');if(p){rect(p[0]-3,y+h-1,7,2,'ink');rect(p[0]-2,y+h-2,5,2,'cream');rect(p[0]-1,y+h,3,2,'cream');rect(p[0],y+h+2,1,1,'ink')}if(nm)text(nm,x+7,y+4,'#a8412f');let k=bk.n|0;l.forEach((q,i)=>{text(q.slice(0,Math.max(0,k)),x+7,y+(nm?15:4)+i*11,'ink');k-=q.length+1});if(bk.t>bk.l)bk=null}
// ---- light over the day
const SKY=[[0,'#343f82'],[5,'#39468c'],[6.4,'#a887a8'],[7.6,'#f0d2b8'],[9,'#ffffff'],[16,'#fff6e2'],[17.4,'#ffd09a'],[18.4,'#c88a98'],[19.4,'#6a68ae'],[21,'#3c4890'],[24,'#343f82']];
const lerpC=(a,b,t)=>{const x=rgb(a),y=rgb(b);return x.map((v,i)=>v+(y[i]-v)*t)};function sky(){const h=hour();for(let i=1;i<SKY.length;i++)if(h<=SKY[i][0]){const a=SKY[i-1],b=SKY[i];let c=lerpC(a[1],b[1],(h-a[0])/(b[0]-a[0]));if(wx_==='rain')c=c.map((v,k)=>v*[.8,.85,.96][k]);if(wx_==='fog')c=c.map((v,k)=>v*[.92,.95,1][k]);return c}return[255,255,255]}
const lt={};function lampSpr(n,c){const k=n+c;if(lt[k])return lt[k];const f=F[n],o=document.createElement('canvas');o.width=f[2];o.height=f[3];const x=o.getContext('2d');x.drawImage(img,f[0],f[1],f[2],f[3],0,0,f[2],f[3]);x.globalCompositeOperation='source-in';x.fillStyle=c;x.fillRect(0,0,f[2],f[3]);return lt[k]=o}
function lightPass(L,amb){if(!mask){mask=document.createElement('canvas');mask.width=W;mask.height=H}const m=mask.getContext('2d');m.globalCompositeOperation='source-over';m.fillStyle=`rgb(${amb.map(v=>v|0)})`;m.fillRect(0,0,W,H);if(amb[0]+amb[1]+amb[2]<640){m.globalCompositeOperation='lighter';for(const[x,y,n,c]of L){const s=lampSpr(n,c||'#ffcf86');if(x<-60||y<-60||x>W+60||y>H+60)continue;m.drawImage(s,R(x-s.width/2),R(y-s.height/2))}}g.globalCompositeOperation='multiply';g.drawImage(mask,0,0);g.globalCompositeOperation='source-over'}
// ---- the overlook: real sky and the mountain, painted into the north side of the ledge
function vista(X,Y){const x=130*16-X,y=146*16-Y,w=22*16,h=27*16;if(x>W||x+w<0||y>H||y+h<0)return;g.save();g.beginPath();g.rect(R(x),R(y),w,h);g.clip();const hh=hour(),n=night(),gold=hh>16.4&&hh<18.9||hh>6&&hh<8,bands=n?['#141a44','#1b2454','#233066','#2e3d78','#3c4c88','#50609a']:gold?['#4a5aa8','#7a6cb4','#b47ca8','#e08c80','#f4b070','#fbd894']:['#5c94d8','#74a8e2','#8cbcea','#a8cef0','#c4def4','#dcecf6'];const bh=36;const top=y+h-bh*7;rect(x,y,w,h,bands[0]);bands.forEach((c,i)=>{rect(x,top+i*bh,w,bh+1,c);for(let k=0;k<w;k+=2)rect(x+k+(i%2),top+i*bh-1,1,1,c)});if(n)for(let i=0;i<60;i++)if((T*1.2+hash(i,8)*9|0)%8)rect(x+hash(i,1)*w,top+hash(i,2)*140-40,1,1,'cream');
 const out=wx_==='clear',px=(you.x-141*16)*.12,by=y+h;if(out){const mx=x+w/2-95-px*.4;spr('hood',mx,by-176);if(gold||n){g.save();g.globalCompositeOperation='source-atop';g.globalAlpha=n?.45:.28;rect(mx,by-176,190,84,n?'#1c2860':'#f08a70');g.restore()}}else{for(let i=0;i<9;i++)rect(x+((i*61+T*4)%(w+80))-80,by-170+i*8,110,9,'rgba(226,232,244,.35)')}
 for(let i=0;i<3;i++)for(let k=-1;k<3;k++)spr('rdg'+i,x+k*194-px*(.6+i*.5)-20,by-104+i*20);for(let i=0;i<4;i++)rect(x+((i*97+T*3)%(w+120))-120,by-66+i*7,120,4,'rgba(230,236,246,.25)');rect(x,by-26,w,30,n?'#16283c':'#1f4640');for(let i=0;i<17;i++)foot('fir'+(i%3),x+i*22,by+16+(i%2)*9);if(n||gold){g.fillStyle=n?'rgba(20,26,70,.45)':'rgba(240,150,110,.14)';g.fillRect(R(x),R(by-104),w,120)}g.restore()}
const DEEP=new Set();
function rainFx(a){g.fillStyle=`rgba(190,214,250,${a*.45})`;for(let i=0;i<52;i++){const s=1+hash(i,2)*.6,x=(hash(i,1)*W*1.3-T*46*s)%(W+20),y=(hash(i,3)*H+T*250*s)%H;g.fillRect(R((x+W+20)%(W+20)),R(y),1,4)}}
function fogFx(){for(let i=0;i<8;i++){const w=90+hash(i,1)*90,x=((i*83+T*(4+i%3))%(W+220))-200;g.fillStyle='rgba(222,230,240,.16)';g.fillRect(R(x),R(hash(i,4)*H),R(w),12);g.fillRect(R(x+14),R(hash(i,4)*H)-4,R(w-34),20)}}
function world(dt){const sk=shake>0?shake*7:0;if(shake>0)shake=Math.max(0,shake-dt);const X=R(cam.x+(sk?Math.sin(T*61)*sk:0)),Y=R(cam.y+(sk?Math.cos(T*47)*sk*.7:0));
 for(let y=Y>>8;y<=(Y+H)>>8;y++)for(let x=X>>8;x<=(X+W)>>8;x++)if(x>=0&&y>=0&&x*256<TW*16&&y*256<TH*16)g.drawImage(chunk(x,y),x*256-X,y*256-Y);
 for(let y=(Y>>4)-1;y<=(Y+H)>>4;y++)for(let x=X>>4;x<=(X+W)>>4;x++){const h=hash(x,y);if(h<.34&&cellAt(x*16+8,y*16+8)===6&&cellAt(x*16+8,y*16-4)===6){const s=T*(.5+h)+h*20,k=s%2;if(k<1.2)rect(x*16-X+(h*40|0)%9,y*16-Y+4+((s|0)*5%9),4+(h*30|0)%5,1,k<.6?'wat3':'wat2')}}
 vista(X,Y);const L=[],lights=[];if(night())for(let i=0;i<4;i++)for(let k=0;k<3;k++)lights.push([(132.5+i*5.6)*16-X,(163+k*4)*16-Y,'L56','#56649c']);const ex=70,ey=120;
 for(let j=(Y-20)>>7;j<=(Y+H+ey)>>7;j++)for(let i=(X-ex)>>7;i<=(X+W+ex)>>7;i++){const b=bkt.get(kk(i,j));if(b)for(const o of b){if(o.x+o.w/2<X-2||o.x-o.w/2>X+W+2||o.y-o.h>Y+H||o.y<Y-2)continue;if(o.pick&&S_.picked[o.i]===S_.day){if(o.pick==='berry')L.push([o.y,()=>foot('berry_e',o.x-X,o.y-Y)]);continue}if(o.id==='limb'&&S_.q>1)continue;if(o.id==='home')o.n=S_.home&&S_.home.roof?'cabh':'cabr';if(o.deep){L.push([-1,()=>{g.globalAlpha=.8;foot(o.n,o.x-X,o.y-Y);g.globalAlpha=1}]);continue}
   const lit=o.b&&(night()||hour()>17.6)&&F[o.n+'_n']&&!(o.id==='dellhome'&&0);
   // step behind a tree or a roof and it fades, so you never lose yourself
   const hide=o.y>you.y+2&&o.h>34&&Math.abs(o.x-you.x)<o.w/2+2&&o.y-o.h<you.y-12&&!room;
   L.push([o.y,()=>{if(hide)g.globalAlpha=.42;foot(o.n+(lit?'_n':''),o.x-X,o.y-Y);if(hide)g.globalAlpha=1}]);if(lit)for(const[a,c]of o.lights)lights.push([o.x+a-X,o.y+c-Y+4,o.lights.length>4?'L22':'L36','#c89a58']);if(o.light)lights.push([o.x-X,o.y-46-Y,'L56'],[o.x-X,o.y-2-Y,'L36','#a07848'])}}
 // the bridge you see from below
 if(X+W>127*16&&X<150*16&&Y+H>207*16&&Y<222*16){for(let x=127.5;x<149.5;x+=3){L.push([210.1*16,()=>spr('trdeck',x*16-X,210*16-Y-12)])}for(let x=130;x<148;x+=5.6){const f=F.trleg;L.push([215.5*16,()=>g.drawImage(img,f[0],f[1],f[2],88,R(x*16-X),R(210.1*16-Y),f[2],88)])}}
 const ex_=extras();{const ad=o=>ex_.push(o);folkExtras(ad);flocks(dt,ad);woodExtras(ad);leifExtras(ad);climbExtras(ad);fireExtras(ad)}for(const e of ex_)L.push([e.y,()=>{if(e.draw)e.draw(e.x-X,e.y-Y);else foot(e.n,e.x-X,e.y-Y,e.flip)}]),e.light&&lights.push([e.x-X,e.y-(e.ly||8)-Y,e.light,e.lc]);
 for(const c of cars)if(inView(c.x,c.y,40)){const ca=Math.cos(c.a),sa=Math.sin(c.a),hz=Math.abs(ca)>.62;L.push([c.y+3,()=>{shadow(c.x-X,c.y-Y+2,hz?27:15);foot(hz?'carside'+c.c:sa<0?'car_u':'car_d',c.x-X,c.y-Y+4,hz&&ca<0);if(c.br>T&&hz){rect(c.x-X-(ca>0?28:-26),c.y-Y-10,3,4,'#ff5040')}if(c.br>T&&!hz&&sa<0){rect(c.x-X-13,c.y-Y-6,6,4,'#ff5040');rect(c.x-X+7,c.y-Y-6,6,4,'#ff5040')}if(c.say>T)emote(c.x-X,c.y-Y-(hz?28:48),'!')}]);if(night()||wx_!=='clear')lights.push([c.x+46*ca-X,c.y-5+30*sa-Y,'L56','#e8d8a0'],[c.x-X,c.y-6-Y,'L22'])}
 for(const p of npcs)if(p.here&&!p.lock)L.push([p.y,()=>person(p,p.x-X,p.y-Y)]);
 if(buddy)L.push([buddy.y,()=>{const x=buddy.x-X,y=buddy.y-Y,a=buddy.a;rideAt(npcRide('ansel'),1,x,y,a,buddy.ph)}]);
 if(!S_.on&&S_.bike&&!room){const b=S_.bike;L.push([b.y-1,()=>{shadow(b.x-X,b.y-Y,9);if(b.down){g.save();g.translate(R(b.x-X),R(b.y-Y-6));g.rotate(.5);g.scale(1,.6);g.drawImage(doll.bike,-20,-32);g.restore()}else cvs(doll.bike,b.x-X-20,b.y-Y-42)}])}
 L.push([you.y,()=>youDraw(you.x-X,you.y-Y)]);
 L.sort((a,b)=>a[0]-b[0]);for(const l of L)l[1]();
 for(let i=drops.length;i--;){const d=drops[i];d.l-=dt;if(d.l<=0){drops.splice(i,1);continue}d.x+=d.vx*dt;d.y+=d.vy*dt;d.vy+=(d.gr||0)*dt;rect(d.x-X,d.y-Y,2,2,d.c)}
 airDraw();if(aboard)0;else if(S_.up.light&&S_.on){lights.push([you.x+Math.cos(you.a)*42-X,you.y+Math.sin(you.a)*40-14-Y,'L56'],[you.x-X,you.y-14-Y,'L36'])}else lights.push([you.x-X,you.y-14-Y,'L36','#7c6a58']);
 lightPass(lights,sky());if(wx_==='rain')rainFx(.9);if(wx_==='fog')fogFx();leifMist();woodDraw();tunnelDraw();tiredDraw()}
function person(p,x,y){const f=p.face,side=f==='l'||f==='r',st=p.act==='back'&&f==='back'?(T*1.6|0)%2:0;shadow(x,y,6);if(F[p.id+'_front0'])foot(p.id+'_'+(side?'side':f)+st,x,y,f==='l');needDraw(p,x,y-38)}
// ---- inside
function roomBlocked(x,y){const r=room;if(x<8||x>r.w*16-8||y<3.05*16||y>r.h*16-2)return true;for(const s of r.sol)if(x+4>s[0]&&x-4<s[0]+s[2]&&y>s[1]&&y-5<s[1]+s[3])return true;return false}
function enter(id,door){const d=ROOMS[id];Snd.door();return go(()=>{S_.bikeAt=null;if(id==='home')homeRoom();const r={id,...ROOMS[id],sol:[],door};for(const[n,x,y,o]of d.it){if(o&&o.s===0)continue;const f=F[n];r.sol.push([x*16-f[2]/2+1,y*16-9,f[2]-2,9])}room=r;you.x=r.w*8;you.y=r.h*16-6;you.dir='back';you.idle=1;S_.jump=1;npcStep(0);zone=d.t;zoneT=2.4;Snd.play(roomMusic())})}
function leave(){const d=room.door;Snd.door();return go(()=>{room=null;you.x=d.x;you.y=d.y+7;you.dir='front';S_.jump=1;npcStep(0);snapCam();zoneT=0;save()})}
function roomDraw(dt){const r=room,w=r.w*16,h=r.h*16;rect(0,0,W,H,'#0b1024');const cx=w<W?(w-W)/2:clamp(you.x-W/2,0,w-W),cy=h<H-SB?(h-H)/2+10:clamp(you.y-H/2,0,h-H);r.cx=R(cx);r.cy=R(cy);const X=r.cx,Y=r.cy;
 const FL={wood:['wood3','#a4704a','#94623e'],tile:['#d8d0c0','#c8bca8','#b8a890'],check:['#d8d8e0','#8890a8','#d8d8e0'],conc:['conc','#9c988f','conc2'],dirt:['path2','#a88050','#c09868']}[r.fl];
 // the back wall is a real storey, taller than the tallest person; the other three are cut away so you can see in
 const wt=-18,c1=shadeH(r.wall,.94),c2=shadeH(r.wall,.74),c3=shadeH(r.wall,.5),n=night(),ex=shadeH(r.wall,.34);
 for(let k=5;k>0;k--){g.fillStyle=`rgba(255,196,120,${n?.022:.012})`;g.fillRect(-X-8-k*9,wt-Y-8-k*9,w+16+k*18,h-wt+16+k*18)}
 rect(-X-7,wt-Y-7,w+14,h-wt+14,'ink');rect(-X-6,wt-Y-6,w+12,h-wt+12,ex);rect(-X-6,wt-Y-6,w+12,1,c2);rect(-X-6,wt-Y-6,1,h-wt+12,c3);rect(-X-1,wt-Y-1,w+2,h-wt+2,'ink');
 for(let y=2;y<r.h;y++)for(let x=0;x<r.w;x++){const a=x*16-X,b=y*16-Y;if(r.fl==='check'){rect(a,b,16,16,(x+y)%2?FL[0]:FL[1])}else{rect(a,b,16,16,FL[0]);if(r.fl==='wood'){for(let k=0;k<16;k+=4)rect(a,b+k,16,1,FL[1]);rect(a+(y*7+x*5)%16,b+((x*3+y)%4)*4,1,4,FL[2])}else if(r.fl==='tile'){rect(a,b,16,1,FL[1]);rect(a,b,1,16,FL[1])}else for(let k=0;k<4;k++)rect(a+hash(x*9+k,y)*15,b+hash(x,y*9+k)*15,2,1,FL[2])}}
 rect(-X,wt-Y,w,34-wt,r.wall);for(let x=8;x<w;x+=16)rect(x-X,wt+4-Y,1,34-wt-4,c1);rect(-X,wt-Y,w,4,c3);rect(-X,wt+4-Y,w,1,c2);rect(-X,13-Y,w,2,c2);rect(-X,13-Y,w,1,shadeH(r.wall,1.08));rect(-X,15-Y,w,15,shadeH(r.wall,.87));for(let x=4;x<w;x+=16)rect(x-X,18-Y,9,9,c1);rect(-X,30-Y,w,4,c2);rect(-X,30-Y,w,1,shadeH(r.wall,1.05));
 g.fillStyle='rgba(20,10,40,.22)';g.fillRect(-X,34-Y,w,4);g.fillStyle='rgba(20,10,40,.10)';g.fillRect(-X,38-Y,w,4);g.fillRect(-X,34-Y,3,h-34);g.fillRect(w-3-X,34-Y,3,h-34);
 for(const x of r.win){spr('i_win',x*16-12-X,-13-Y);if(!n){g.fillStyle='rgba(255,238,180,.17)';for(let k=0;k<30;k++)g.fillRect(R(x*16-9-X-k*.35),40-Y+k,18,1)}}
 {const B_=[...r.win.map(x=>[x*16-15,x*16+15]),...r.it.filter(o=>o[2]<3.6&&F[o[0]][3]>28).map(o=>[o[1]*16-F[o[0]][2]/2-2,o[1]*16+F[o[0]][2]/2+2])];for(let x=12,k=0;x<w-12&&k<3;x+=11){const q=9+(hash(x,r.w)*4|0);if(B_.some(b=>x+q>b[0]&&x-1<b[1]))continue;const a=x-X,b=-9-Y+(hash(x,3)*3|0);rect(a-1,b-1,q+2,11,'ink');rect(a,b,q,9,'#b07c4c');rect(a+1,b+1,q-2,7,['#8cc4f2','#f0d8a8','#c8d4b0'][x%3]);rect(a+1,b+5,q-2,3,['#4a8648','#b8543a','#5b6488'][x%3]);k++;x+=q+14}}
 spr('i_mat',w/2-9-X,h-10-Y);rect(w/2-10-X,h-Y,20,6,n?'navy':'lit2');rect(w/2-11-X,h-Y,1,6,'ink');rect(w/2+10-X,h-Y,1,6,'ink');
 const L=[];for(const[nn,x,y,o]of r.it)L.push([o&&o.fl?-1:y*16,o&&o.id==='dtrain'?()=>deepTrain(x*16-X,y*16-Y):o&&o.dr?()=>DEADART[o.dr](x*16-X,y*16-Y,nn):()=>foot(nn,x*16-X,y*16-Y)]);{const f=roomFire();if(f)L.push([f.y*16+1,()=>{fireArt(f.x*16-X,f.y*16-Y-1,1,.85,0)}])}if(r.keep)L.push([r.keep.y*16,()=>{const k=r.keep,d=keepDoll(k.seed);shadow(k.x*16-X,k.y*16-Y,6);cvs(d[Math.hypot(you.x-k.x*16,you.y-k.y*16)<60?'front0':'front0'],k.x*16-X-12,k.y*16-Y-35)}]);
 for(const p of npcs)if(p.here&&!p.lock)L.push([p.y,()=>person(p,p.x-X,p.y-Y)]);for(const e of extras())L.push([e.y,()=>foot(e.n,e.x-X,e.y-Y,e.flip)]);L.push([you.y,()=>youDraw(you.x-X,you.y-Y)]);L.sort((a,b)=>a[0]-b[0]);for(const l of L)l[1]();
 const li=[[w/2-X,h/2-Y,'L56'],[w/2-X,h/2-Y,'L56','#806040']];for(const[nn,x,y]of r.it)if(/oven|i_stove/.test(nn))li.push([x*16-X,y*16-14-Y,'L56','#ff9c50']);{const f=roomFire();if(f)li.push([f.x*16-X,f.y*16-Y,'L56','#ff9c50'],[f.x*16-X,f.y*16+16-Y,'L56',(T*9|0)%3?'#e08040':'#c87038'])}for(const x of r.win)li.push([x*16-X,30-Y,'L36',n?'#4058a0':'#fff0c8']);lightPass(li,n?[150,140,176]:[236,228,220])}
const shc={};const shadeH=(c,f)=>shc[c+f]??=(()=>{const[r,g_,b]=rgb(c);return`rgb(${r*f|0},${g_*f|0},${b*f|0})`})();
const keepDoll=s=>npcDoll[s]??=makeDoll(lookOf(s+3));
function snapCam(){const[x,y]=camWant();cam.x=x;cam.y=y}
function camWant(){if(aboard)return[clamp(train.x+train.d*34-W/2,0,TW*16-W),clamp(RY-H*.5,0,TH*16-H)];const la=S_.on?you.v*.36:0;let ty=you.y-14-H*.5+Math.sin(you.a)*la;const ov=!room&&you.x>131*16&&you.x<151*16&&you.y>172*16&&you.y<179*16;if(ov)ty-=ov?70+Math.min(30,still*12):0;if(dlg&&dlg.with===undefined)ty+=30;return[clamp(you.x-W/2+Math.cos(you.a)*la*.8,0,TW*16-W),clamp(ty,0,TH*16-H)]}
