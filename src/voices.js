// ===== What only this person would say. lines/voice.txt has a dozen lines each for the moments that must never sound like a form letter:
// any (thanks for something odd), grave (you told them something heavy), ex, ex2, exhi, extx (after it ended), rival, lean (the first kiss), found (learned it from somebody else).
const voice=(id,k,a)=>pickOf(VOICE[id][k],st0(id).n||0).replace(/\{A\}/g,a?NAME(a):'').split('|');
const othersOf=id=>Object.keys(S_.partner).filter(k=>k!==REGION[id]).map(k=>S_.partner[k]).filter(o=>o&&o!==id&&st0(o).ch>=9);
// some kinds of help are the obvious one (soup for the hungry), and have their own replies. These are the sideways ones.
const SIDE=new Set([36,39,40,42,57,60,69,70,71,73,80,81,83,84,85,86,87,88,91,92,94,96,98,100,101,102,103,105,106,107,110,112,115,133,142,147,149,154,156,163,164,165,166,167,168,169,170,172,173,174,175,176,177,178,179,180,181,183,184,185,186,187,188,189,190,191,192,193,194,195,204,205,207,208,209,210,211,214,216,217,218,219,220,221,222,223,226,228,230,231,232,233]);
const literal=i=>!SIDE.has(i+1);
const plainThanks=async id=>{const r=st0(id),n=r.an=(r.an||0)+1,l=VOICE[id].any;if(n<=l.length||n%4===0)await speak(id,l[(n<=l.length?n-1:n/4)%l.length].split('|'),'warm');else await act(pron(pickOf(GEST.quiet.concat(GEST.share),n),id),'warm')};
// it ended, and now there is news of you with someone else
async function exNews(id,n){const r=st0(id),k=(r.xn=(r.xn||0)+1)===1?'ex':'ex2';if(r.xn>2)return 0;await speak(id,fill(VOICE[id][k][0],n).split('|'),'down');const c=await ask('I wanted you to hear it from me.','I know.','Say nothing. Stay a minute');
 await act(pron(c===0?'{n} nods. It was a small town before you got here, and it’s smaller now.':c===1?'“I know you know,” says {n}. It’s almost a joke. It’s nearly somewhere to stand.':'You stay a minute. It’s a long one. {n} lets you.',id),'down');T_(id,.3);return 1}
// a partner over the hill. They will hear. The only question is who from.
function twoNews(id,o){const go_=(a,to,h)=>{const n=news('two',a);n.kn[to]??=now_()+h*60;return n};go_(id,o,7+hash(S_.day,idN(o))*9);if(!st0(id).tw?.[o])go_(o,id,9+hash(S_.day,idN(id))*9)}
async function tellTwo(id,k){const r=st0(id),m=s_(id),W_=WHO[id];(r.tw??={})[k]=1;for(const n of S_.news||[])if(n.k==='two'&&n.a===k)n.said[id]=1;
 const c=await ask('There’s somebody I want you to know about.','I’d rather that you heard this from me.');await mine1(c?`It’s ${NAME(k)}. I’m not hiding either one of you.`:`${NAME(k)}. I care about you both. I didn’t want it to come round by phone.`);
 await act(pron('{n} is quiet for as long as it takes. You don’t fill it.',id));await m(fill(W_.hear.two,{a:k,kn:{},by:{}},id),'warm');T_(id,2);r.hurt=Math.max(0,r.hurt-.4);note(`You told ${NAME(id)} about ${NAME(k)} yourself.`);return 1}
async function hearTwo(id){const r=st0(id);if(!isP(id))return 0;const t=now_(),n=(S_.news||[]).find(n=>n.k==='two'&&n.a!==id&&n.kn[id]<=t&&!n.said[id]&&S_.partner[REGION[n.a]]===n.a&&!r.tw?.[n.a]);if(!n)return 0;n.said[id]=1;(r.tw??={})[n.a]=1;
 await speak(id,fill(VOICE[id].found[0],n).split('|'),'down');const W_=WHO[id],c=await ask(...HQ.two.map(s=>fill(s,n,id)));if(c===0){await s_(id)(W_.re.own,'away');A_(id,.5);r.hurt=Math.max(0,r.hurt-.05)}else if(c===1){await s_(id)(W_.re.dodge,'flat');A_(id,1.6);r.why='rude'}else{await s_(id)(W_.re.mine,'flat');A_(id,1);r.why='rude'}
 note(`${NAME(id)} had to hear about ${NAME(n.a)} from somebody else.`);return 1}
