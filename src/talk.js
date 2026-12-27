// ===== Real conversations. Every person carries a few hundred things to say, in five depths. What you hear depends on how well they know you.
// Nobody is shown a meter. You find out where you stand from what they are willing to tell you, and from where they put the second mug.
// tier 1 small talk, 2 work and habits, 3 the past and what they notice about you, 4 what hurts, 5 what is said to a partner
const isP=id=>S_.partner[REGION[id]]===id&&st0(id).ch>=9;
const heardN=id=>(st0(id).ht||[]).reduce((a,l)=>a+(l?l.length:0),0);
function tierOf(id){if(!WHO[id])return 1;const r=st0(id),n=heardN(id);if(r.ch<1)return 0;if(r.ex)return 1;let t=1;
 if(r.cl>=2&&n>=4)t=2;if(t===2&&r.cl>=7&&r.tr>=2&&n>=13&&r.ch>=3)t=3;if(t===3&&r.cl>=14&&r.tr>=5&&n>=26&&r.ch>=4)t=4;if(isP(id)&&r.tr>=3)t=5;
 // people close up from the inside out: the newest door shuts first
 if(r.hurt>=1.5)t=Math.min(t,1);else if(r.hurt>=.8)t=Math.max(1,t-1);return t}
// nobody tells you their life story on an empty stomach
const openTo=id=>{const n=topNeed(id);return Math.max(1,tierOf(id)-(n&&n[1]>1.6?1:0))};
// "said|said ? Question > more|more"
function parseT(s){const m=s.match(/^(.*?)\s\?\s(.+?)>(.*)$/),sp=x=>x.split('|').map(y=>y.trim());if(!m)return{l:sp(s)};const q=m[2].trim();return{l:sp(m[1]),q:/[?.!…]$/.test(q)?q:q+'?',a:sp(m[3])}}
// nobody says good evening at breakfast, or hello halfway through a talk
const HI=/^[“*]?(HEY|Hey|Hi|Hello|Morning|Afternoon|Evening|Good (morning|afternoon|evening)|Come in|You’re back|You knocked|What have you got|Who’s that|High five)\b/;
const clockOK=(s,mid)=>{const h=hour(),a=s.split('|')[0];if(mid&&HI.test(a))return 0;if(/^“?(Good morning|Morning)\b/.test(a)&&!/afternoon/.test(s)&&h>=12)return 0;if(/^“?(Good afternoon|Afternoon)\b/.test(a)&&(h<12||h>=18))return 0;if(/^“?(Good evening|Evening)\b/.test(a)&&!/(eleven in the morning|only four)/.test(s)&&h<16)return 0;if(/It’s eleven in the morning/.test(s)&&(h<10||h>=12))return 0;if(/It’s only four/.test(s)&&(h<15||h>=17.5))return 0;if(/this morning/.test(a)&&h<9)return 0;if(/\btonight\b/.test(a)&&h<15)return 0;if(/(raining|the rain) .*\b(here|today|now)\b/.test(a)&&wx_!=='rain')return 0;return 1};
function nextThread(id){const r=st0(id),t=openTo(id),L=THREADS[id];r.ht??=[[],[],[],[],[],[]];const late=(r.tl||[]).filter(t=>now_()-t<180).length>1,left=k=>{const a=L[k].map((_,i)=>i).filter(i=>!r.ht[k].includes(i)),b=a.filter(i=>clockOK(L[k][i],late));return b.length?b:k>1?a:[]};
 const order=[];for(let k=t;k>=1;k--)order.push(k);if(t>1&&hash(now_()|0,7)<.3)order.push(order.shift());for(const k of order){const l=left(k);if(l.length){const i=l[0];return[k,i,parseT(L[k][i])]}}return null}
async function speak(id,l,e){for(const s of l){if(!s.trim())continue;if(s[0]==='*')await act(s.slice(1).trim(),e==='down'?'':'warm');else await say(id,s,e)}}
// How each of them takes it when you share, stay quiet, or make a joke, at each depth. g lands, o is fine, b shuts a door.
const TAKE={marit:{share:'ooggg',quiet:'ggggg',joke:'bogbg'},dell:{share:'ggggg',quiet:'oobgg',joke:'gggbg'},june:{share:'ogggg',quiet:'boogg',joke:'gggog'},ansel:{share:'oogog',quiet:'ggggg',joke:'oogbg'},roz:{share:'ooggg',quiet:'boogg',joke:'ggggg'},teo:{share:'ogggg',quiet:'gggog',joke:'ooobg'},priya:{share:'ggggg',quiet:'boogg',joke:'gggbg'},hollis:{share:'ogggg',quiet:'boggg',joke:'gobbg'},linh:{share:'oogog',quiet:'ggggg',joke:'bogbg'},graham:{share:'ogggg',quiet:'ooogg',joke:'ogggg'}};
const SHARE_L=['Tell a small thing back','Tell something about yourself','Tell one from before all this','Tell the thing you don’t tell','Say what’s true'],QUIET_L=['Just nod','Let it be quiet','Say nothing. Stay close','Don’t fill it. Stay','Hold on, and say nothing'],JOKE_L=['Make a joke of it','Say something silly','Lighten it','Make a joke','Tease a little'];
async function mineT(id,t){const r=st0(id),u=S_.me.told??={},k='u'+t,l=REACT.you[t],s=u[id+k]??=[];let i=l.findIndex((_,j)=>!s.includes(j));if(i<0){s.length=0;i=0}s.push(i);await act(l[i],'warm')}
async function chat(id,auto){const r=st0(id),n=nextThread(id);r.tl=(r.tl||[]).filter(t=>now_()-t<180);r.tl.push(now_());
 if(!n){await act(REACT.silence.all[(S_.day+r.n)%3],'warm');T_(id,.4);await go(()=>{S_.min+=20;rest_(4)});return}
 if(await askPast(id))return;
 const[t,i,c]=n,e=t===4?'down':t===3?'away':t===5?'grin':r.n%3?'warm':'';const before=tierOf(id);S_.min+=6+t*2;await speak(id,c.l,e);r.ht[t].push(i);r.cl+=.08*t;
 const kinds=['share','quiet','joke'];let opts=[],f=[];if(c.q){opts.push(c.q);f.push('q')}
 if(c.q||t>=3||hash(r.n+i,t)<(t===1?.35:.55)){const a=kinds.filter(k=>k!=='joke'||t<5||id!=='linh');const drop=c.q?hash(i,r.n+t)*3|0:-1;a.forEach((k,j)=>{if(j===drop)return;opts.push({share:SHARE_L,quiet:QUIET_L,joke:JOKE_L}[k][t-1]);f.push(k)})}
 if(opts.length){let k=f[await ask(...opts)];if(k==='q'){await speak(id,c.a,e);T_(id,.16+.06*t);if(t>=3&&hash(i,3)<.6){const k2=['share','quiet'][await ask(SHARE_L[t-1],QUIET_L[t-1])];await take_(id,t,k2)}}else if(k)await take_(id,t,k)}else T_(id,.1);
 const now=tierOf(id);if(now>before&&now>(r.top||1)){r.top=now;const s=REACT.sign[id+now];if(s){Snd.play(now>3?'close':room?'inside':zoneMusic());await act(s[0],'warm')}}save()}
// when somebody has used up their sayings they still hear you
const GEST={share:['{n} nods, slowly, and keeps looking at you after the nod is finished.','{n} doesn’t say anything. {n} moves over, so there’s more room.','{n} takes that in. You can see it being put somewhere.','“Mm,” says {n}. It’s a good one. It has a lot in it.','{n} touches your sleeve with one finger, and takes the finger back.'],quiet:['{n} lets it be quiet, too.','You both watch the same nothing for a while. It’s good.','{n} breathes out. So do you, it turns out.'],joke:['{n} groans, and is delighted.','{n} shakes {their} head at the ground, smiling at it.','{n} points at you. No words. Just the pointing.']};
async function take_(id,t,k){const R_=REACT[id],r=st0(id),v=TAKE[id][k][t-1];if(k==='share')await mineT(id,t);if(k==='share'&&t>=4&&(r.gv=(r.gv||0)+1)<=2){await speak(id,VOICE[id].grave[r.gv-1].split('|'),'down');T_(id,.16+.09*t);return}const p=v==='g'?R_[k+'+']:v==='b'?R_[k+'-']:hash(r.n,heardN(id))<.5?R_[k+'+']:R_[k+'-'];const l=p||R_[k+'+'];
 const rk=(r.rk??={})[k]=(r.rk[k]||0)+1;r.rx=rk-1;if(rk<=l.length||hash(rk,r.n)<.35||v==='b')await speak(id,l[r.rx%l.length].split('|'),v==='b'?'flat':k==='joke'?'grin':'warm');else await act(pron(GEST[k][hash(rk*7,r.n)*GEST[k].length|0],id),'warm');if(v==='g')T_(id,.16+.09*t);else if(v==='o')T_(id,.1);else{A_(id,.12*t);r.cl=Math.max(0,r.cl-.1)}}
const chatLeft=id=>3-(st0(id).tl||[]).filter(t=>now_()-t<180).length;
// ---- the neighbours. Each has a life that moves on a little every time you stop.
const nb=s=>s>=1000?NEIGH[s-1000]:null;
const TAGS={hurt:()=>S_.hurt&&S_.hurt.d>S_.day,tired:()=>(S_.en??100)<30,hungry:()=>S_.food<25,thirsty:()=>S_.water<25,rain:()=>wx_==='rain',fog:()=>wx_==='fog',clear:()=>wx_==='clear'&&hour()>8&&hour()<17,night:()=>hour()>20||hour()<5,morn:()=>hour()>=5&&hour()<10,eve:()=>hour()>=17&&hour()<=20,bike:()=>S_.on||S_.bike&&dist2(S_.bike,you)<160,carrier:()=>S_.jobs.length>0||S_.done>3,tent:()=>!!S_.tent,lane:()=>1,any:()=>1};
function aroundLine(){const n=(S_.news||[]).filter(n=>now_()-n.t<1.5*1440),u=S_.ar??=[],c=[];AROUND.forEach(([t,s],i)=>{if(u.includes(i))return;const N=n.find(x=>x.k===t);let w=0;if(TAGS[t]){if(!TAGS[t]())return;w=t==='any'||t==='lane'?1:['bike','carrier','tent'].includes(t)?2:['hurt','tired','hungry','thirsty'].includes(t)?6:4}else{if(!N||/\{A\}/.test(s)&&!N.a)return;w=8}c.push([w+Math.random(),i,N?fill(s,N):s])});
 if(!c.length){S_.ar=[];return pickOf(['Nice to see you. I’ve said everything I know.','Still going round, then? Good. Somebody ought to.','Hello again. I had something to tell you, and it’s gone.'],now_())}c.sort((a,b)=>b[0]-a[0]);u.push(c[0][1]);return c[0][2]}
const PLANS=/tomorrow|next (week|month|time)|going to|I’ll (try|ask|tell)|on (Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|this week|might/i;
async function folkTalk(f){f.w=9;f.st='stand';f.dir='front';const s='@'+f.seed,N=nb(f.seed),k=N?(S_.tf??={})[N.n]??={i:0,d:-9}:null,say_=async(l)=>{for(const q of l)await(q[0]==='*'?act(q.slice(1)):say(s,q,'warm'))};busy=true;dlg={with:s,nm:k&&k.i?N.n:f.kid?'Kid':'Neighbor',k:'act',s:'',n:0,e:'warm'};
 try{const hot=['hurt'].some(t=>TAGS[t]())&&(f.hh=(f.hh||0)+1)<2,story=N&&k.i<N.l.length&&now_()-k.d>200;
  if(story&&!hot){const c=parseT(N.l[k.i]),first=k.i===0;await say_(c.l);k.i++;k.d=now_();if(first){dlg.nm=N.n;await say(s,pickOf([`I’m ${N.n}, by the way.`,`${N.n}. You’ll see me about.`,`${N.n}, that’s me.`],f.seed),'warm')}
   if(c.q){if(await ask(c.q,'Take care.')===0)await say_(c.a)}else if(!first&&!f.kid&&k.i<N.l.length&&PLANS.test(c.l.join(' '))){if(await ask0('“Let me know how it goes.”','Just wave')===0)await say(s,pickOf(['You’ll be the first. Well, the third.','I will. You ride careful.','Oh, you’ll hear. Everybody hears.','That’s kind. Most people just nod.'],k.i+f.seed),'warm')}
   if(k.i>=N.l.length)note(`${N.n} has run out of news. You’ve heard the whole of it, start to finish.`)}
  else if(f.kid)await say(s,pickOf(['Is that your bike? How fast does it go? Faster than a DOG?','I’m allowed to go as far as the stop sign.','Do you live in a tent? That’s so good.','Do it again. The bell.'],f.seed+S_.day+(f.k=(f.k||0)+1)),'warm');
  else{const l=fitTown()||aroundLine().split('|');await say_(l)}}finally{dlg=null;busy=false;f.w=.5;P.tap=null;save()}}
