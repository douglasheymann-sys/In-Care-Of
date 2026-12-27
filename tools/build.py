import base64,pathlib,json,re
d=pathlib.Path(__file__).parent.parent;s=d/'src'
def q(t):  # typed quotes to printed ones
    t=re.sub(r'(^|[\s(|*])"',r'\1“',t);t=t.replace('"','”');t=re.sub(r"(^|[\s(|“])'(?=\w)",r'\1‘',t);return t.replace("'",'’')
def lines(f):return [q(l.strip()) for l in (s/'lines'/f).read_text().split('\n') if l.strip()]
WHO='marit dell june ansel roz teo priya hollis linh graham oona rafael bea tomasz kit celeste omar vivian jonah imani'.split();TH={};n=0
for w in WHO:
    t=[[],[],[],[],[],[]];k=0
    for l in lines(w+'.txt'):
        if l.startswith('## '):k=int(l[3])
        else:t[k].append(re.sub(r'\s*([|>])\s*',r'\1',l))
    TH[w]=t
TOWN=[]
for l in lines('town.txt'):
    if l.startswith('## '):
        r,*nm=l[3:].split();fl=[x for x in nm if x in('old','dog','kid')];TOWN.append({'r':r,'n':' '.join(x for x in nm if x not in fl),**{x:1 for x in fl},'l':[]})
    else:TOWN[-1]['l'].append(re.sub(r'\s*([|>])\s*',r'\1',l))
AR=[l.split('|',1) for l in lines('around.txt')]
RE={};cur=None
for l in lines('react.txt'):
    if l.startswith('## '):cur=l[3:];RE[cur]={}
    else:
        k,v=l.split('|',1);RE[cur].setdefault(k,[]).append(re.sub(r'\s*\|\s*','|',v))
CARE=[l.split('|',4) for l in lines('care.txt')]
def sect(f):
    o={};c=None
    for l in lines(f):
        if l.startswith('## '):c=l[3:];o[c]={}
        else:
            k,v=l.split('|',1);o[c].setdefault(k,[]).append(re.sub(r'\s*\|\s*','|',v))
    return o
CR=sect('care_re.txt');CR['back']={k:v for k,v in CR['back'].items()}
CLB=sect('climb.txt')
for l in lines('climb.txt'):
    if l.startswith('## '):cur=l[3:]
    elif l.startswith('ask|'):CLB[cur]['ask']=[[[a.strip(),[z.strip() for z in b.split('¦')]] for a,b in (o.split('>',1) for o in l[4:].replace(' | ','¦').split('|'))]]
SUM={}
for l in lines('summit.txt'):
    k,v=l.split('|',1);SUM.setdefault(k,[]).append(v.replace("—",','))
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
js='const ATLAS='+(s/'atlas.json').read_text()+';const ATLAS_IMG="data:image/png;base64,'+base64.b64encode((s/'atlas.png').read_bytes()).decode()+'";\n'
for nn,j,p in [('PARTS','parts.json','parts.png'),('FACEP','faces.json','faces.png')]:js+='const '+nn+'='+(s/j).read_text()+';const '+{'PARTS':'PARTS_IMG','FACEP':'FACES_IMG'}[nn]+'="data:image/png;base64,'+base64.b64encode((s/p).read_bytes()).decode()+'";\n'
js+='const THREADS='+J(TH)+';\nconst NEIGH='+J(TOWN)+';\nconst AROUND='+J(AR)+';\nconst REACT='+J(RE)+';\nconst CARE_RAW='+J(CARE)+';\nconst CARE_RE='+J(CR)+';\nconst CLIMBL='+J(CLB)+';\nconst STYLE='+J(sect('style.txt'))+';\nconst SUMMIT='+J(SUM)+';\nconst TELL='+J(sect('tell.txt'))+';\nconst COFFEE='+J(sect('coffee.txt'))+';\nconst PAST='+J(sect('past.txt'))+';\nconst VOICE='+J(sect('voice.txt'))+';\n'
for f in ['audio','engine','solid','east','west','world','doll','wear','rooms','forest','leif','life','story','people','talk','voices','past','care','hills','style','brew','hearth','bond','folkf','folkw','wsecret','wstory','city','game','main']:
    p=s/(f+'.js')
    if p.exists():js+='// ---- '+f+'\n'+p.read_text()+'\n'
(d/'index.html').write_text((s/'page.html').read_text().replace('/*CODE*/',js));print(len(js)//1024,'KB',{w:sum(map(len,TH[w])) for w in WHO})
