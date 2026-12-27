// ===== Your own life. Nobody hands you a biography: it comes up in conversation, you say which it was, and from then on it is true.
// Five parts, each told at three depths. How far they can meet you depends on how well they know you; too much too soon is remembered, and answered later.
const PDIM=['before','home','love','why','night'],PHIST=Object.fromEntries(PDIM.map(k=>[k,PAST.hist[k].map(s=>{const p=s.split('|');return{l:p[0],k:p[1],d:p.slice(2).map(x=>x.split(' / '))}})]));
const PMENU={before:'What I did before',home:'Where I grew up',love:'Somebody I loved',why:'Why the bike',night:'What keeps me up'},PMORE={before:'More about before',home:'More about home',love:'More about somebody',why:'More about the bike',night:'More about nights'};
const pastOf=d=>S_.past?.[d]===undefined?null:PHIST[d][S_.past[d]];
const tellCap=id=>{const t=tierOf(id);return t>=4?3:t>=2?2:1};
const kn_=id=>st0(id).kn??={};
const pastLeft=id=>PDIM.filter(d=>(kn_(id)[d]||0)<3&&!(st0(id).owe||{})[d]);
const mine1=s=>new Promise(r=>{dlg={...(dlg||{}),k:'you',s,n:0,t:.05,r,ch:null,hold:0}});
const meSay=async l=>{for(const s of l)await mine1(s)};
const hearLine=(id,d,n)=>{const L=PAST[id],h=S_.past[d]+1;return pickOf(L[d+n+'.'+h]||L[d+n],1).split('|')};
async function tellPast(id,d,asked){const r=st0(id),L=PAST[id],K=kn_(id);r.pD=S_.day;if(asked)await speak(id,L['ask.'+d][0].split('|'),'warm');
 if(!pastOf(d)){const h=PHIST[d],i=await ask0(...h.map(x=>x.l),'Not today');if(i>2||i<0){(r.nay??={})[d]=1;await act(pron(pickOf(['{n} nods. {they} won’t ask twice. You could always say it another time.','“Okay,” says {n}, and puts it down, gently, right where it was.','{n} lets it go by. It’s nice, how it’s let go by.'],Object.keys(r.nay).length-1),id).replace(/\. they/g,'. They').replace(/\. he /g,'. He ').replace(/\. she /g,'. She '),'warm');return}(S_.past??={})[d]=i;await mine1(h[i].l)}else if(!K[d]){if(asked&&await ask0('Tell '+pron('{them}',id),'Not today')!==0){(r.nay??={})[d]=1;await act(pickOf(['It goes by. You let it.',pron('{n} looks at you, and then finds something else to look at. It’s a kindness.',id),pron('{n} says it doesn’t matter. It’s said so that it really doesn’t.',id)],S_.day+idN(id)),'warm');return}await mine1(pastOf(d).l)}
 else if(asked&&await ask0('Tell '+pron('{them}',id),'Not today')!==0){await act('It goes by. It’ll come round again.','warm');return}
 const h=pastOf(d);let n=(K[d]||0)+1;
 for(;n<=3;n++){const cap=tellCap(id);S_.min+=4+n*4;if(n===3)Snd.play('close');await meSay(h.d[n-1]);K[d]=n;
  if(n>cap){(r.owe??={})[d]=n;await speak(id,L.early[((r.er=(r.er||0)+1)-1)%L.early.length].split('|'),'away');T_(id,.1);save();return}
  await speak(id,hearLine(id,d,n),n>1?'down':'warm');T_(id,.25+.3*n);if(n===3){note(`${NAME(id)} knows, now. Nobody else does, unless you’ve said.`);await go(()=>{S_.min+=15;rest_(6)});break}
  if(n<3&&await ask0(n===1?'Tell the rest':'Tell the thing under that','Leave it there')!==0)break}
 save()}
// something you said too soon comes back, once they have somewhere to put it
async function oweTalk(id){const r=st0(id),d=Object.keys(r.owe||{}).find(d=>tellCap(id)>=r.owe[d]);if(!d||r.owD===S_.day)return 0;r.owD=S_.day;const n=r.owe[d];delete r.owe[d];await speak(id,PAST[id].late[0].split('|'),'away');await act(`${PRO[id]===2?'They mean':PRO[id]?'He means':'She means'} ${pastOf(d).k}.`);await speak(id,hearLine(id,d,n),'down');T_(id,1.2);save();return 1}
// they carry it about with them, and it turns up
async function backTalk(id){const r=st0(id),K=kn_(id),l=PDIM.filter(d=>K[d]>=2&&!(r.owe||{})[d]&&!((r.bk??={})[d]>S_.day-6));if(!l.length||r.bD>S_.day-2||r.pD===S_.day||tierOf(id)<2)return 0;const d=l[(S_.day+r.n)%l.length];r.bk[d]=r.bD=S_.day;const k=pastOf(d).k,K_=k[0].toUpperCase()+k.slice(1);await speak(id,PAST[id]['back.'+d][0].replace(/\{k\}/g,k).replace(/\{K\}/g,K_).split('|'),'warm');T_(id,.3);return 1}
async function askPast(id){const r=st0(id),l=pastLeft(id).filter(d=>!kn_(id)[d]&&!(r.nay||{})[d]);if(!PAST[id]||!l.length||r.pD===S_.day||S_.day-(r.aD??-99)<1+4*Object.keys(r.nay||{}).length||r.ch<1||r.ex||r.hurt>=.8)return 0;if(heardN(id)<2+3*(5-l.length)||hash(S_.day,r.n+id.length)>.6)return 0;r.aD=S_.day;await tellPast(id,l[(id.charCodeAt(0)+id.length)%l.length],1);return 1}
async function pastMenu(id){let pg=0;dlg={...(dlg||{}),k:'act',s:pickOf(['There’s a quiet bit. You could put something in it.',pron('You could say something. {n} would stop, and listen.',id),'It’s on the tip of your tongue. It has been since the bridge.'],S_.day+id.length),n:99,r:null,ch:null};const l=pastLeft(id);for(;;){const s=l.slice(pg,pg+2),o=s.map(d=>kn_(id)[d]?PMORE[d]:PMENU[d]);if(l.length>2)o.push('Something else');const c=await ask0(...o,'Never mind');if(c===s.length&&l.length>2){pg=pg+2>=l.length?0:pg+2;continue}if(c>=s.length||c<0)return;await tellPast(id,s[c]);return}}
