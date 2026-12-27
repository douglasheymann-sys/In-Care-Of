// ===== The world: one continuous map, Vernonia in the north-west to Hillsboro in the south-east. Units are tiles (16 px); ground is stored in 8 px cells.
const TW=336,TH=362,CW=TW*2,CH=TH*2,cell=new Uint8Array(CW*CH);
const G_={grass:0,forest:1,path:2,gravel:3,road:4,walk:5,water:6,deck:7,field:8,crop:9,plaza:10,tarmac:11,chasm:12,rail:13,meadow:14,mud:15,conc:16,rock:17,deckv:18,thicket:19};
const MAN=new Set([4,5,7,8,9,10,11,13,16,18]);
const hash=(x,y)=>{let h=(x*374761393+y*668265263)|0;h=(h^(h>>>13))*1274126177|0;return((h^(h>>>16))>>>0)/4294967296};
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const cellAt=(px,py)=>{const x=px>>3,y=py>>3;return x<0||y<0||x>=CW||y>=CH?19:cell[y*CW+x]};
const decals=[],objs=[],solids=[],lines={};
function mr(x0,y0,x1,y1,t){for(let y=Math.round(y0*2);y<Math.round(y1*2);y++)for(let x=Math.round(x0*2);x<Math.round(x1*2);x++)if(x>=0&&y>=0&&x<CW&&y<CH)cell[y*CW+x]=t}
function mb(cx,cy,rx,ry,t,j=.12,keep){for(let y=((cy-ry)*2|0)-2;y<(cy+ry)*2+2;y++)for(let x=((cx-rx)*2|0)-2;x<(cx+rx)*2+2;x++){if(x<0||y<0||x>=CW||y>=CH)continue;const u=(x/2-cx)/rx,v=(y/2-cy)/ry,a=Math.atan2(v,u);if(u*u+v*v<1+j*Math.sin(a*3+cx)+j*.7*Math.sin(a*5+cy)){if(keep&&keep.includes(cell[y*CW+x]))continue;cell[y*CW+x]=t}}}
function smooth(p){const o=[];for(let i=0;i<p.length-1;i++){const a=p[Math.max(0,i-1)],b=p[i],c=p[i+1],d=p[Math.min(p.length-1,i+2)],n=Math.max(2,Math.ceil(Math.hypot(c[0]-b[0],c[1]-b[1])*3));for(let k=0;k<n;k++){const t=k/n,t2=t*t,t3=t2*t;o.push([0,1].map(q=>.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t2+(3*b[q]-a[q]-3*c[q]+d[q])*t3)))}}o.push(p[p.length-1]);return o}
function ml(p,w,t,name,keep){const s=smooth(p);if(name)lines[name]=s;for(const[x,y]of s)for(let j=Math.floor((y-w/2)*2);j<=(y+w/2)*2;j++)for(let i=Math.floor((x-w/2)*2);i<=(x+w/2)*2;i++)if(i>=0&&j>=0&&i<CW&&j<CH&&Math.hypot(i/2+.25-x,j/2+.25-y)<=w/2){if(keep&&keep.includes(cell[j*CW+i]))continue;cell[j*CW+i]=t}}
const g_=G_;
cell.fill(1);
// clearings
[[48,50,34,20],[24,53,15,12],[62,73,20,9],[92,42,17,13],[112,61,23,18],[50,31,30,8]].forEach(b=>mb(...b,0));
mb(34,97,15,8,14);mb(108,184,10,7,0);mb(80,112,6,5,0);mb(141,175.5,10,3.4,0,.02);
mb(134,251,24,12,0);mr(104,262,199,334,0);mb(108,276,8,16,0);mb(145,345,32,14,14);mb(150,335,46,5,0);
// water
ml([[162,102],[130,93],[106,91],[88,87],[70,84],[50,85],[30,81],[17,69],[9,48],[13,24],[6,-2]],5.4,6,'nehalem');
ml([[101,-2],[94,14],[86,26],[84,38],[84,47],[86,60],[84,74],[82,86]],2.6,6,'rock');mb(82.5,39,3.6,2.6,6);mb(112,62,13,9,6);
// canyon under the Buxton trestle
mr(128,194,149,208,12);mr(126.5,209,128.5,226,17);mr(148,209,150,226,17);mr(128.5,209,148,228,1);mr(128.5,209.5,148,211,17);
ml([[139,193],[137,204],[138,211],[140,220],[136,230],[124,238],[114,256],[106,276],[104,300]],2.2,6,'mend');
// Vernonia streets
mr(3,45,128,49,4);mr(26,44,76,45,5);mr(26,49,76,50,5);mr(58.5,49,61.5,67,4);mr(44,49,47,57,4);mr(13,57,76,59.5,4);mr(28,30,78,32,4);mr(28,32,30.5,44,4);mr(67.5,32,70,44,4);mr(53,66.5,67,70,3);
mr(26,59.5,58.5,60,5);mr(56,50,58.5,57,0);
ml([[70,30],[71.5,25],[75,21.5]],1.8,2);
// Banks, the valley and Hillsboro
mr(98,252,162,256,4);ml([[148,254],[150,264],[144,274],[146,284],[151.5,291],[153,296]],4.6,4,'hwy');
mr(114,258,138,270,8);mr(158,260,186,270,9);mr(112,272,136,279,9);mr(156,272,164,279,8);
ml([[146,283],[138,285],[127,286.5]],2,3);ml([[147,285],[158,287.5],[170,287.5],[186,293]],2,3);
mr(166,279,178,285.5,8);
mr(192,262,197,293,11);mr(176,288.5,193,293,11);
mr(112,294,198,296,4);mr(112,306,198,310,4);for(const x of[127,151,175])mr(x,294,x+3,333,4);mr(151,294,155,306,4);
mr(112,305,198,306,5);mr(112,310,198,311,5);for(const x of[127,151,175])mr(x,310,x+3,311,4);mr(112,319,180,320,5);mr(106,320,200,322.5,13);mr(112,331,180,333,4);
mr(132,300,150,305,10);mr(132,310,150,318,10);mr(154,311,175,318.5,5);mr(180,322.5,198,334,16);
// Nothing just stops. Every road comes round to another one, or ends at somewhere you'd want to be.
mr(3,49,6.6,59.5,4);mr(6,57,13.2,59.5,4);mr(76,57,82.2,59.5,4);mr(79.6,49,82.2,57.2,4);ml([[77.2,31],[77.4,36],[77.4,45.4]],2.5,4,'elm',[4]);
ml([[127.4,47],[131.5,50],[133.6,57],[131.6,66],[125.4,75],[115,79.6],[104,80.4],[95,79.6],[89.6,77.9]],2.4,3,'lake');
ml([[99.4,254],[95.6,258],[94,267],[95.4,279],[98.4,289],[101.4,298],[106,304.6],[113,308]],4,4,'farm',[7]);ml([[113,295],[106,294.4],[99.6,292.6]],2,4,'farmn',[7]);ml([[113,332],[105.6,330.6],[102.6,325],[102.8,314],[105.4,304.6]],2.2,4,'farms',[7]);
mr(2,320,106,322.5,13);ml([[161,254],[170,254.4],[180,256],[189,257.4],[194,259.6],[194.5,263]],3,4,'aero');mr(101,319.4,104.4,323,4);mr(196.4,295,198.9,309,4);
// wetlands
mb(127,351,9,4.6,6);mb(151,348.5,9,5,6);mb(167,351,8,4,6);mb(139,356,8,2.4,6);
for(const[x,y,a,b]of[[127,351,11,6],[151,348.5,11,6.4],[167,351,10,5.4]])mb(x,y,a,b,15,.2,[6,0,4,5]);
ml([[140,333],[140.5,338],[141.5,341]],1.8,3);ml([[141.5,341],[139.5,346],[139,351],[145,355],[156,355],[160,352.5],[160.5,348]],1.5,7,'board');
// paths that belong to the towns
ml([[62,72],[72,74.5],[80,77.5],[90,78],[96,75],[99,69]],1.8,2,'linear',[4]);ml([[99,69],[98,60],[103,52],[112,50.6],[122,53],[127.5,62],[122,71.5],[112,73.4],[103,71.5],[99,68]],1.8,2,'lakeloop',[4]);ml([[98,48],[99,54]],1.8,2);
mr(83,76.4,87,79,7);ml([[112,73],[112,69]],1.5,18);ml([[78,45],[79,41],[79,38]],1.6,2,0,[4]);
ml([[124,53],[124,50.5]],1.6,2);ml([[66,72],[67,76]],1.4,2);
// the Banks-Vernonia State Trail
const TRAIL=[[60,69],[60,78],[60,87],[61,92],[68,100],[78,106],[84,116],[80,126],[72,134],[70,144],[78,152],[90,156],[100,160],[104,168],[102,176],[106,184],[114,190],[116,198],[118,205],[123,208.5],[128,208.5],[138,208.5],[149,208.5],[154,209.5],[158,215],[156,225],[146,232],[138,240],[135,246],[135,252]];
ml(TRAIL,2.6,2,'trail',[4]);mr(58.6,80,61.4,88.5,18);mr(127.5,207,149.5,210,7);
ml([[103,172],[112,170.5],[122,173.5],[131,176],[141,175.5],[147,175.5]],1.5,2,'over');
ml([[122,210],[120.5,218],[125,227.5],[132,225.5],[134.5,219]],1.3,3,'under');
ml([[162,253.6],[168,252],[176,250],[186,247],[188.5,243.5],[185,240],[179.5,237],[180,232.5],[186,230],[190.5,226.5],[188,222],[182,219],[182.5,214.5],[187,212],[192,211]],1.8,3,'ridge');mb(192,210,5,3.6,14);mb(105,169,3.4,2.6,14,.12,[2,3,4]);
ml([[61,93],[50,95],[38,96]],1.2,2);ml([[84,150],[92,142],[96,132],[104,124]],1.2,2);ml([[70,140],[58,136],[48,128]],1.2,2);ml([[48,128],[43.6,119],[41,108],[37.6,97]],1.2,2,0,[4]);ml([[104,124],[96,119.4],[85,115.4]],1.2,2,0,[4]);mb(48,127,5,4,14);mb(105,122,6,5,14);
// the camping cabins at Stub Stewart, and the last carrier's cabin
mb(115,181.5,8.5,6,0,.08,[2]);mb(48,126.5,7.5,5.4,14,.08,[2]);
// impassable thickets around the overlook and the edges of the map
mr(124,134,160,151,19);mr(122,151,130.5,170,19);mr(152,151,160,179,19);mr(130,178.8,152,182,19);mr(130,150,152,173,12);
mr(0,0,TW,2,19);mr(0,TH-3,TW,TH,19);mr(0,0,2,44,19);mr(0,49,2,TH,19);
for(const[x,y]of[[42,112],[124,126],[80,184],[56,160],[112,106]])mb(x,y-1,3.6,3,14,.1);
eastGround();
// ---- decals: road paint, rails
const dc=(x,y,w,h,c)=>decals.push([x*16,y*16,w,h,c]);
// Big roads: dashed middle, a painted bike lane down each side, green where cars cross it.
const BIKE=['..XX.......','...X...XX..','.XXXXXXX...','X..XX.X.XX.','X..X.XX.X.X','.XX....XXX.'],SHAR=['...X...','..X.X..','.X...X.','X..X..X','..X.X..','.X...X.'];
const sym=(P_,x,y,rot,c='line')=>P_.forEach((r,j)=>[...r].forEach((k,i)=>{if(k==='X')decals.push(rot===1?[x-j,y+i,1,1,c]:rot===2?[x-i,y+j,1,1,c]:rot===3?[x+j,y-i,1,1,c]:[x+i,y+j,1,1,c])}));
const LANE='#3f8a5c',BL=.8;function mainRoad(x0,x1,y0,y1,gaps=[]){const inG=x=>gaps.some(([a,b])=>x>=a&&x<b);for(let x=x0;x<x1;x+=2)if(!inG(x))dc(x,(y0+y1)/2-.06,14,2,'line');
 for(let x=x0;x<x1;x+=.5){const g_=inG(x);if(g_){dc(x,y0+.06,8,11,LANE);dc(x,y1-.75,8,11,LANE)}if(!g_||(x*2|0)%2){dc(x,y0+BL,8,2,'line');dc(x,y1-BL-.12,8,2,'line')}}
 for(let x=x0+3;x<x1;x+=13)if(!inG(x)&&!inG(x+.7)){sym(BIKE,(x+.7)*16,y0*16+4,2);sym(BIKE,x*16,y1*16-10,0)}}
mainRoad(4,127,45,49,[[28,30.5],[44,47],[58.5,61.5],[67.5,70],[97.5,99.5]]);mainRoad(99,162,252,256,[[133,137],[145.5,150.5]]);mainRoad(112,198,306,310,[[127,130],[151,155],[175,178]]);
{const h=lines.hwy,n=h.length;for(let i=0;i<n-1;i++){const[x,y]=h[i],[u,v]=h[i+1],d=Math.hypot(u-x,v-y)||1,nx=-(v-y)/d,ny=(u-x)/d;if(y<256.4||y>295)continue;for(const k of[-1.42,1.42])for(const t of[0,.5])dc(x+(u-x)*t+nx*k,y+(v-y)*t+ny*k,1,3,'line');if(i%6<3)dc(x,y,2,5,'line');if(i%40===20){sym(BIKE,(x-1.95)*16,y*16,1);sym(BIKE,(x+1.6)*16,y*16,3)}}}
for(let y=297;y<305;y+=2)dc(153,y,2,14,'line');for(let y=294;y<306;y+=.5){dc(151+BL,y,1,8,'line');dc(155-BL,y,1,8,'line')}
// Greenways: the quiet back streets. Speed humps, arrows for bikes, and a planter at each end that a bike slips past and a car thinks about.
const HUMP=[],GREEN=[];function planter(x,y){const X=x*16,Y=y*16;decals.push([X-8,Y-10,16,11,'ink'],[X-7,Y-9,14,9,'#9c988f'],[X-7,Y-2,14,2,'#77736c'],[X-6,Y-9,12,6,'#3a5a34'],[X-5,Y-9,3,3,'#6fa04c'],[X+1,Y-8,3,3,'#6fa04c'],[X-2,Y-7,2,2,'#e8485a'],[X+3,Y-9,2,2,'#f0c83c'],[X-5,Y-6,2,2,'#f0c83c']);solids.push([X-6,Y-8,12,8])}
function greenway(x0,y0,x1,y1,ends=[],skip=[]){const hz=x1-x0>y1-y0,L=hz?x1-x0:y1-y0;GREEN.push([x0*16,y0*16,x1*16,y1*16,hz]);const no=q=>skip.some(([a,b])=>q>a-1.5&&q<b+1.5);for(let q=0;q<L;q+=.5){const p=(hz?x0:y0)+q;if(skip.some(([a,b])=>p>=a&&p<b))continue;if(hz){dc(p,y0+.06,8,2,LANE);dc(p,y1-.19,8,2,LANE)}else{dc(x0+.06,p,2,8,LANE);dc(x1-.19,p,2,8,LANE)}}
 for(let q=3;q<L-2;q+=8){const p=(hz?x0:y0)+q;if(no(p))continue;const cx=(x0+x1)/2*16,cy=(y0+y1)/2*16;if(hz){sym(BIKE,p*16,cy-3,0);sym(SHAR,p*16+22,cy-3,1)}else{sym(BIKE,cx-5,p*16,0);sym(SHAR,cx-3,p*16-9,0)}}
 for(let q=7;q<L-3;q+=11){const p=(hz?x0:y0)+q;if(no(p))continue;HUMP.push(hz?[p*16,y0*16,7,(y1-y0)*16]:[x0*16,p*16,(x1-x0)*16,7]);if(hz){dc(p,y0+.2,7,(y1-y0)*16-6,'#6b7190');for(let k=0;k<4;k++)dc(p+.06,y0+.35+k*(y1-y0-.4)/4,5,3,'line')}else{dc(x0+.2,p,(x1-x0)*16-6,7,'#6b7190');for(let k=0;k<4;k++)dc(x0+.35+k*(x1-x0-.4)/4,p+.06,3,5,'line')}}
 for(const[a,b]of ends)planter(a,b)}
greenway(28,30,78,32,[[76.6,31.3]],[[28,30.5],[67.5,71.5]]);greenway(13,57,76,59.5,[[14.6,58.6],[74.8,58.6]],[[44,47],[58.5,61.5]]);greenway(28,32,30.5,44,[[29.25,43.2]]);greenway(67.5,32,70,44,[[68.75,43.2]]);greenway(44,50,47,57,[[45.5,51.2]]);greenway(58.5,50,61.5,66.5,[[58.9,51.4]],[[57,59.5]]);
greenway(112,294,151,296,[[149,295.3]],[[127,130]]);greenway(155,294,198,296,[[157,295.3]],[[175,178]]);greenway(112,331,180,333,[[113.6,332.3]],[[127,130],[151,154],[175,178]]);for(const x of[127,175]){greenway(x,296,x+3,305,[[x+1.5,304]]);greenway(x,311,x+3,331,[[x+1.5,312.6]],[[319.5,323]])}greenway(151,311,154,331,[[152.5,312.8]],[[319.5,323]]);
const onGreen=(x,y)=>GREEN.some(r=>x>r[0]&&y>r[1]&&x<r[2]&&y<r[3]);
for(let y=264;y<292;y+=2.4)dc(194.4,y,3,20,'white');
for(const[x,y]of[[58.7,45.2],[43.8,45.2],[127.4,306.2],[151.4,306.2],[175.4,306.2]])for(let k=0;k<8;k++)dc(x,y+k*.46,40,4,'white');
for(const y of[320.6,321.7])decals.push([2*16,y*16,198*16,2,'grey']);
{const mid=(L,g_=6)=>L.forEach((p,i)=>{if(i%g_<g_/2)dc(p[0]-.05,p[1],2,4,'line')});mid(lines.farm);for(const k of[-1.5,1.5])lines.farm.forEach((p,i,L)=>{const q=L[Math.min(L.length-1,i+1)],o=L[Math.max(0,i-1)],d=Math.hypot(q[0]-o[0],q[1]-o[1])||1;dc(p[0]-(q[1]-o[1])/d*k,p[1]+(q[0]-o[0])/d*k,2,4,'line')})}
eastPaint();
// ---- things standing in the world. solid boxes are at their feet.
function add(n,x,y,o={}){x*=16;y*=16;const f=F[n];if(!f){console.error('no sprite',n);return}const e={n,x,y,w:f[2],h:f[3],...o};objs.push(e);if(o.s!==0){const w=o.sw||f[2]-6,h=o.sh||8;solids.push([x-w/2,y-h,w,h])}return e}
const doors=[];
function build(n,x,y,o={}){const f=F[n],e=add(n,x,y,{b:1,sw:f[2]-6,sh:Math.min(40,f[3]*.62),...o});e.lights=(M.w[n]||[]).map(([a,b])=>[a-f[2]/2,b-f[3]]);if(o.room){const dx=M.d[n]-f[2]/2;doors.push({x:e.x+dx,y:e.y,room:o.room,e,name:o.name})}return e}
build('v_hall',33.7,43.8,{room:'hall'});build('v_hard',39.8,43.8,{room:'hard'});build('v_june',45.5,43.8,{room:'june'});build('v_coffee',50.7,43.8,{room:'coffee'});build('v_thrift',56,43.8,{room:'thrift'});build('v_cuts',61,43.8,{room:'cuts'});
build('home3',73.3,43.8,{room:'dellhome',id:'dellhome'});build('v_market',51.5,56.8,{room:'market'});build('v_marit',65.5,56.8,{room:'marit'});build('home5',72.5,56.8);build('home1',33,56.8);build('home7',39,56.8);build('v_school',19.5,56.8,{room:'school'});
[[32.5,'home2'],[38,'home0'],[45,'home6'],[52,'home4'],[58.5,'home7'],[64,'home1'],[74.5,'home2']].forEach(([x,n])=>build(n,x,29.8));
build('v_museum',95.5,43.8,{room:'museum'});build('v_cabin',75.5,21,{room:'cabin'});build('fuelshed',124.5,50.3,{sh:22});add('tower',34,24,{sw:32,sh:10});
build('b_cafe',128.5,251.6,{room:'bcafe'});build('b_store',142,251.6,{room:'bstore'});build('home3',149.5,251.6);build('home0',155.5,251.6);build('home6',121.5,251.6);
build('barn0',125.5,285.6,{room:'barn'});add('silo',119.5,284.6,{sh:14});build('barn1',116,273.4);build('green',171,278.6,{room:'green'});build('barn1',188,260);
build('h_taco',116,304.8,{room:'taco'});build('h_salon',122.5,304.8,{room:'parlor'});build('h_court',141,301.4,{room:'court'});build('h_theatre',159,304.8);build('h_rec',165.3,304.8,{room:'rec'});build('h_brick',171,304.8,{room:'owl'});build('h_arts',184,304.8);build('h_out',191.5,304.8,{room:'out'});
build('h_bike',122.5,318.8,{room:'spokes'});build('home5',116,318.8);build('home2',182,318.8);build('home0',188.5,318.8);build('home4',194,318.8);
[[115,'home7'],[122,'home3'],[133.5,'home6'],[147,'home1'],[157,'home2'],[163.5,'home5'],[170.5,'home0']].forEach(([x,n])=>build(n,x,330.8));
[[116,'home1'],[122,'home6'],[134,'home4'],[147,'home2'],[158,'home7'],[165,'home3']].forEach(([x,n])=>build(n,x,293.8));
build('h_hangar',184.5,288.3,{room:'hangar'});add('ctower',178.8,287.6,{sh:12});add('plane',194.6,276,{sh:12,sw:126});add('planeside',190.6,293,{sh:12,sw:126});build('h_plant',188.8,331.6,{id:'plant'});build('h_nature',133.5,340.2,{room:'nature'});add('blind',160.5,347.4,{sh:16,id:'blind'});
for(const[x,y]of[[133.4,304.4],[136,305.2],[146,305.2],[148.6,304.4],[131.2,300.6]])add('sequoia',x,y,{sw:10,sh:8});
[['redwood',70.5,19],['redwood',79.5,19.6],['redwood',73,15.5],['redwood',78,14.8],['redwood',69,23.5],['redwood',81,23.4]].forEach(a=>add(a[0],a[1],a[2],{sw:8,sh:6}));
add('fount',141,314.6,{sh:14});[[134.6,313],[134.6,317],[147.4,313],[147.4,317]].forEach(([x,y],i)=>add('stall'+(i==1?3:i),x,y,{sh:12,id:i==1?'teostall':0}));add('kiosk',151.2,312.2,{sh:6,id:'board2'});add('station',163,319.8,{sh:6});
add('kiosk',57.2,69.4,{sh:6,id:'board1'});add('fixit',63.2,69.6,{sh:4,id:'fix'});add('tap',64.8,69.8,{sh:4,id:'tap'});add('picnic',69,72,{sh:8});add('picnic',55,74,{sh:8});add('tap',137.2,250.6,{sh:4,id:'tap'});add('fixit',138.8,250.6,{sh:4,id:'fix'});add('tap',103,186,{sh:4,id:'tap'});add('picnic',110,183,{sh:8});add('tap',151,315,{sh:4,id:'tap'});add('fixit',151.2,317.4,{sh:4,id:'fix'});add('tap',107,74.8,{sh:4,id:'tap'});
add('sg_vern',55.5,92,{sh:4});add('sg_ander',53.5,71.5,{sh:4});add('sg_lake',95,51,{sh:4});add('sg_hawk',75.8,43.4,{sh:4});add('sg_stub',109,181.2,{sh:4});add('sg_hood',106.4,173.4,{sh:4});add('sg_bux',120,204.6,{sh:4});add('sg_banks',131.6,247.6,{sh:4});add('sg_hill',148.6,290.8,{sh:4});add('sg_nobike',144.6,340,{sh:4});add('sg_wet',137,335.6,{sh:4});add('sg_teo',163.6,287,{sh:4});
add('roztruck',77.5,56.6,{sh:10});add('bench',75.3,53.4,{sh:6});add('bench',141,174.7,{sh:5,id:'overlook'});add('bench',109,75.4,{sh:5});add('bench',35,47.95+1.6,{sh:4});add('bench',160,318.9,{sh:4});add('bench',116,49.6,{sh:5});
add('firepit',71.5,77,{sh:6,id:'parkfire'});add('log',69.6,77.4,{sh:4});add('log',73.6,77.2,{sh:4});add('log',71.5,79.2,{sh:4});
add('railcar',98,131,{sh:14,id:'railcar'});add('logs',76.6,110.4);add('stump',80.6,112.6);add('branch',79,107.5,{s:0,id:'limb'});add('logs',42.6,127.6);add('crate',69.4,57.4);add('board',46.9,44.2,{sh:3,id:'bakeb'});add('crate',42,44.1);
add('dahl0',168.5,281.2,{s:0});add('dahl1',171.8,281.2,{s:0});add('dahl2',175,281.2,{s:0});add('dahl1',168.5,283,{s:0});add('dahl2',171.8,283,{s:0});add('dahl0',175,283,{s:0});add('dahl0',168.5,284.8,{s:0});add('dahlx',171.5,284.9,{s:0,id:'dahlx'});
for(let y=274;y<279;y+=1.1)for(let x=113.5;x<136;x+=3)add('corn',x,y,{s:0});
for(let i=0;i<26;i++)add('pumpkin',115+hash(i,1)*22,259+hash(i,2)*10.6,{s:0});for(let i=0;i<6;i++)add('bale',159+hash(i,3)*26,262+(i%3)*3,{sh:6});
for(let y=262;y<282;y+=2.2)for(let x=166;x<190;x+=2.4)if(y>271&&x>178&&y<285&&x<191)add('hazel',x,y,{sw:4,sh:4});
for(const[x0,x1,y]of[[114,138,257.6],[158,186,259.6],[165,179,278.9],[130.5,140.5,173],[141.5,151.5,173]])for(let x=x0;x<x1;x+=1)add('fence',x+.5,y,{sw:16,sh:4});
for(let x=127.5;x<149.5;x+=3)add('trrail',x+1.5,207.25,{s:0});solids.push([127.5*16,206.6*16,22*16,8],[127.5*16,209.7*16,22*16,6]);
for(const y of[81.6,82.6,83.6,84.6,85.4]){solids.push([58.3*16,y*16,6,16],[61.2*16,y*16,6,16])}
for(const[x,y]of[[27,49.6],[36,43.9],[48,43.9],[58,49.7],[70.6,43.9],[82,44],[88,49],[104,44.3],[42.6,56.9],[57.6,56.9],[30,33],[50,33],[66.8,33],[55,66.4],[66.6,66.6],[125,252],[138.6,256],[146,251.8],[126.4,305.2],[131,310.8],[150.8,305.2],[154.8,310.8],[162,305],[174.4,305.2],[179,310.6],[187.6,305],[195.4,305],[126.4,331],[150.6,331],[174.6,331],[126.4,319],[155,319.2],[175,319.2],[180.6,330],[196.6,330],[176.6,293.8],[191,288]])add('lamp',x,y,{sw:4,sh:4,light:1});
for(let i=0;i<26;i++){const a=i*.242,x=112+Math.cos(a)*13.4,y=62+Math.sin(a)*9.5;if(cellAt(x*16,y*16)!==2&&!(Math.abs(x-112)<1.6&&y>68))add('reed'+i%2,x,y+.4,{s:0})}
for(let i=0;i<90;i++){const x=116+hash(i,31)*60,y=342+hash(i,32)*15,c=cellAt(x*16,y*16);if(c===15||c===14)add('reed'+i%2,x,y,{s:0})}
[['car_d',26.4,37.6],['car_u',71.8,38],['car_d',42.6,54],['car_u',126,299.6],['car_d',125.4,327],['car_u',155.8,326],['car_d',173.4,315],['truck_d',197.4,326],['car_d',183,334],['car_u',186.4,334.6]].forEach(([n,x,y])=>add(n,x,y,{sh:18}));
for(const[k,x,y]of[[0,42,44],[1,48,44],[2,53.4,44],[1,59.4,44],[0,31,57],[2,37,57],[1,75,57],[0,131.6,252],[2,139,252],[1,119,305],[0,161.6,305],[2,168,305],[0,136,306],[1,146,306],[2,97.6,44.2],[0,92,44.2],[1,116,331],[2,146,331],[0,159,331],[1,72,30],[0,43,30],[2,57,30]])add('flowers'+k,x,y,{s:0});
for(const[x,y]of[[34,33.4],[56,33.4],[74,60.6],[36,60.8],[140,297.6],[160,298],[118,297.4]])add('garden',x,y,{s:0});
for(const[x,y,a,b]of[[42,112,26,14],[124,126,10,8],[80,184,28,12],[56,160,6,6],[112,106,40,18]])solids.push([x*16-a/2,y*16-b,a,b]);
build('cab',112.6,180.6,{room:'stub1'});build('cab',118.6,182.6,{room:'stub2'});build('cabr',47.6,125.4,{room:'home',id:'home'});
for(const[x,y]of[[115.6,184],[190,211.4],[38,100],[51.6,128.4],[131.4,223.6],[104.6,56]])add('firepit',x,y,{sh:6});add('log',113.4,184.8,{sh:4});add('log',117.9,185,{sh:4});add('stump',53.8,128.8);
// things you can pick up. they come back after a night.
const pick=[];[['berry',86,54],['berry',66,79.6],['berry',118,48.9],['berry',58,98],['berry',76,128],['berry',100,182],['berry',152,214],['berry',112,262],['berry',152,336],['chant',48,130],['chant',52,126.4],['chant',101,121],['chant',108,125.4],['chant',74,17],['chant',131,214],['chant',90,140],['chant',119,176]].forEach(([k,x,y],i)=>pick.push(add(k,x,y,{s:k==='berry'?1:0,sh:5,pick:k,i})));
// firewood: windfall, a little way off the path. What's lying there depends on what grows there.
{const drop=(L,n,set,seed,lo=2.4,hi=7)=>{for(let k=0;k<n;k++){const p=L[(hash(k,seed)*L.length)|0],s=hash(k,seed+1)<.5?-1:1,r=lo+hash(k,seed+2)*(hi-lo),x=p[0]+s*r,y=p[1]+(hash(k,seed+3)-.5)*4,c=cellAt(x*16,y*16);if(c!==1&&c!==14&&c!==0||cellAt(x*16-10,y*16)===6||cellAt(x*16+10,y*16)===6||solids.some(s=>x*16>s[0]-10&&x*16<s[0]+s[2]+10&&y*16>s[1]-6&&y*16<s[1]+s[3]+8))continue;const w=set[(hash(k,seed+4)*set.length)|0];pick.push(add('stk_'+w,x,y,{s:0,pick:'w',wood:w,i:pick.length,big:hash(k,seed+5)<.4?1:0}))}};
drop(lines.trail,54,['fir','fir','hem','alder','maple'],41);drop(lines.ridge,9,['oak','fir','mad'],47);drop(lines.over,6,['fir','hem'],53);drop(lines.under,6,['alder','maple'],59);drop([[48,127],[44,128],[52,125]],7,['fir','maple','alder'],61,4,9);drop([[115,182],[108,184]],7,['fir','hem','alder'],67,5,10);drop([[62,62],[100,66],[30,60]],5,['alder','maple'],71,2,8);drop([[130,262],[110,284],[145,340]],8,['oak','oak','alder'],73,2,9)}
eastThings();
// ---- trees: thick in the woods, a few in town, never on a path
const nearT=(x,y,r,f)=>{for(let j=-r;j<=r;j+=8)for(let i=-r;i<=r;i+=8)if(f(cellAt(x+i,y+j)))return true;return false};
const bx=objs.filter(o=>o.b||o.w>26&&!o.n.startsWith('sg_'));
const clear=(x,y)=>!objs0.some(o=>Math.abs(o.x-x)<o.w/2+14&&y>o.y-o.h+2&&y<o.y+34);let objs0=objs.slice();const grid0={};objs0.forEach(o=>{for(let j=(o.y-o.h-40)>>7;j<=(o.y+80)>>7;j++)for(let i=(o.x-o.w/2-20)>>7;i<=(o.x+o.w/2+20)>>7;i++)(grid0[i+','+j]??=[]).push(o)});
const free=(x,y)=>!(x>253*16&&x<266*16&&[[229.4,237],[177,188],[119,130],[60,71]].some(([a,b])=>y>a*16&&y<b*16)&&Math.abs(x-260*16)<72)&&![[42,112],[124,126],[80,184],[56,160],[112,106],[178,92],[186,150],[170,186],[200,134]].some(([a,b])=>Math.abs(x-a*16)<32&&y>b*16-50&&y<b*16+58)&&!(grid0[(x>>7)+','+(y>>7)]||[]).some(o=>Math.abs(o.x-x)<o.w/2+13&&y>o.y-Math.min(o.h,60)&&y<o.y+(o.b?56:/^(sg_|kiosk|lboard|board)/.test(o.n)?74:20));
// a tall tree must not stand in front of a road: if its crown would cover one, a shorter one grows there
const ROADC=new Set([2,3,4,5,7,13,18]),covers=(x,y,h)=>{for(let q=40;q<h;q+=10)if(ROADC.has(cellAt(x-8,y-q))||ROADC.has(cellAt(x+8,y-q)))return true;return false},SHORT={fir0:'fir1',fir1:'fir2',oak:'maple0',maple0:'maple1',maple1:'bush0'},short=(n,x,y)=>{while(SHORT[n]&&covers(x,y,F[n][3]))n=SHORT[n];return n};
for(let j=1;j<TH*16/22;j++)for(let i=0;i<TW*16/25;i++){const h=hash(i,j),x=i*25+(j%2)*12+(hash(i,j+999)-.5)*16,y=j*22+(hash(i+999,j)-.5)*12,c=cellAt(x,y);if(c===19&&(x>3680&&x<4640&&(y>1056&&y<1840||y>2080&&y<2768||y>3008&&y<3664)))continue;
 if(c===12&&y>180*16){objs.push({n:'fir2',x,y,w:26,h:50,deep:1});continue}
 if(c===12)continue;if(c===19){objs.push({n:'fir'+(h*3|0),x,y,w:42,h:84});continue}
 if(c===1){if(h<.17)continue;if(nearT(x,y,14,t=>t===2||t===3||t===4||t===7||t===6||t===18||t===5))continue;if(!free(x,y))continue;
  if(h<.25){add('fern'+(i%2),x/16,y/16,{s:0});continue}if(h<.285){add('rock'+(i%2),x/16,y/16,{sh:6});continue}if(h<.31){add(i%2?'log':'stump',x/16,y/16,{sh:5});continue}
  const n=short(h<.5?'fir0':h<.74?'fir1':h<.86?'fir2':h<.93?'maple0':'maple1',x,y);add(n,x/16,y/16,{sw:6,sh:5,tree:1})}
 else if(c===0||c===14){const town=x<200*16&&(y<100*16||y>240*16)||x>262*16,d=c===14?.03:town?.1:.2;if(h>d)continue;if(nearT(x,y,18,t=>t!==0&&t!==14&&t!==1)||!free(x,y))continue;const k=h/d;add(short(k<.2?'fir1':k<.52?'maple0':k<.72?'maple1':k<.86?'bush0':'oak',x,y),x/16,y/16,{sw:7,sh:5,tree:1})}}
// ---- buckets, so each frame only looks at what is near
const BK=128,bkt=new Map(),sbk=new Map(),kk=(x,y)=>x*4096+y;
for(const o of objs){const k=kk(o.x>>7,o.y>>7);bkt.has(k)?bkt.get(k).push(o):bkt.set(k,[o])}
for(const s of solids)for(let j=s[1]>>7;j<=(s[1]+s[3])>>7;j++)for(let i=s[0]>>7;i<=(s[0]+s[2])>>7;i++){const k=kk(i,j);sbk.has(k)?sbk.get(k).push(s):sbk.set(k,[s])}
const hard=t=>t===6||t===12||t===17||t===19;
function blocked(x,y,r=5){for(const[a,b]of[[-r,-1],[r,-1],[-r,-6],[r,-6]])if(hard(cellAt(x+a,y+b)))return true;const l=sbk.get(kk(x>>7,y>>7));if(l)for(const s of l)if(x+r>s[0]&&x-r<s[0]+s[2]&&y>s[1]&&y-6<s[1]+s[3])return true;
 for(const[dx,dy]of[[-12,0],[12,0],[0,-8],[0,8]]){const k=kk((x+dx)>>7,(y+dy)>>7);if(k!==kk(x>>7,y>>7)){const m=sbk.get(k);if(m)for(const s of m)if(x+r>s[0]&&x-r<s[0]+s[2]&&y>s[1]&&y-6<s[1]+s[3])return true}}return false}
// ---- ground painting, 256 px chunks, baked once and kept
const hx=n=>{const c=(C[n]||n).replace('#','');return 0xff000000|parseInt(c.slice(4,6),16)<<16|parseInt(c.slice(2,4),16)<<8|parseInt(c.slice(0,2),16)};
const PAL={0:['g1','g0','g2','g3'],1:['#2f5a3a','#274c36','#3a6a3c','#6a5a3a'],2:['path','path2','path3','#c49c66'],3:['path2','path','wood3','grey'],4:['asp','asp2','asp3','asp'],5:['grey','#90909e','#a8a8b4','grey'],6:['wat','wat','wat2','wat'],7:['wood3','wood2','#a57246','wood3'],8:['#7a5236','wood2','#8e6442','#6a4630'],9:['#7a5236','t3','t4','t2'],10:['#b06a52','#96543f','#c07c60','#a86049'],11:['asp2','#454c68','#525a78','asp2'],12:['#1d4448','#17383f','#25534e','#1d4448'],13:['#7c7a80','#66646c','#918e92','wood2'],14:['#a89a4c','#93883f','#c2b25c','#7f8a44'],15:['#6a7a44','#56683c','#7f8a4c','#4c5a3a'],16:['conc','conc2','conc3','conc'],17:['#5c564e','#474440','#746c60','#3a3836'],18:['wood3','wood2','#a57246','wood3'],19:['#22452f','#1c3a2c','#2a5434','#1c3a2c']};
const PC={};for(const k in PAL)PC[k]=PAL[k].map(hx);const cSand=hx('path3'),cFoam=hx('wat3'),cShade=hx('#234c8c'),cEdge=hx('#a8844e'),cW2=hx('wat2');
const N=128,wx=new Float32Array(N*N),wy=new Float32Array(N*N);{const vn=(x,y,s,o)=>{const m=N/s,X=x/s,Y=y/s,x0=X|0,y0=Y|0,f=X-x0,e=Y-y0,h=(a,b)=>hash((a%m)+o,(b%m)+o*3);const u=f*f*(3-2*f),v=e*e*(3-2*e);return(h(x0,y0)*(1-u)+h(x0+1,y0)*u)*(1-v)+(h(x0,y0+1)*(1-u)+h(x0+1,y0+1)*u)*v};for(let y=0;y<N;y++)for(let x=0;x<N;x++){wx[y*N+x]=(vn(x,y,16,11)-.5)*15+(vn(x,y,4,17)-.5)*4;wy[y*N+x]=(vn(x,y,16,23)-.5)*15+(vn(x,y,4,29)-.5)*4}}
const typ=(x,y)=>{const a=cellAt(x,y);if(MAN.has(a))return a;const i=(y&127)*N+(x&127),b=cellAt(Math.round(x+wx[i]),Math.round(y+wy[i]));return MAN.has(b)?a:b};
const CK=256,chunks=new Map(),tb=new Uint8Array((CK+8)*(CK+8));
function chunk(cx,cy){const key=cx*999+cy;let c=chunks.get(key);if(c){c.t=T;return c.c}
 if(chunks.size>26){let o=null;for(const[k,v]of chunks)if(!o||v.t<o[1])o=[k,v.t];chunks.delete(o[0])}
 const cv=document.createElement('canvas');cv.width=cv.height=CK;const x2=cv.getContext('2d'),im=x2.createImageData(CK,CK),d=new Uint32Array(im.data.buffer),X=cx*CK,Y=cy*CK,Q=CK+8;
 for(let y=0;y<Q;y++)for(let x=0;x<Q;x++)tb[y*Q+x]=typ(X+x-4,Y+y-4);
 for(let y=0;y<CK;y++)for(let x=0;x<CK;x++){const i=(y+4)*Q+x+4,t=tb[i],wxx=X+x,wyy=Y+y,p=PC[t]||PC[0];let h=hash(wxx,wyy),k=0;
  if(t===0||t===1||t===14||t===15||t===19){const h2=hash(wxx,wyy>>1),z=wx[((wyy>>1)&127)*N+((wxx>>1)&127)];k=h2<.045?1:h2<.09?2:h2>.992?3:0;if(z>3.4&&h<.35)k=1;if(z<-3.6&&h<.3)k=2}
  else if(t===2)k=h<.03?1:h<.055?2:h<.09?3:0;else if(t===3)k=h<.16?1:h<.26?2:h<.3?3:0;else if(t===4||t===11||t===16)k=h<.03?1:h<.05?2:0;
  else if(t===5)k=wxx%16===0||wyy%16===0?1:wyy%16===1?2:0;else if(t===7)k=wxx%5===0?1:h<.05?2:0;else if(t===18)k=wyy%5===0?1:h<.05?2:0;
  else if(t===8)k=wyy%7<2?1:wyy%7===3?2:h<.08?3:0;else if(t===9)k=wyy%9<4?(hash(wxx>>1,wyy)<.55?1:hash(wxx,wyy)<.4?2:3):0;
  else if(t===10)k=wyy%5===0||(wxx+((wyy/5|0)%2)*5)%10===0?1:hash((wxx+((wyy/5|0)%2)*5)/10|0,wyy/5|0)<.2?2:0;
  else if(t===13)k=wxx%7<3&&wyy%36>2?3:h<.2?1:h<.3?2:0;else if(t===17)k=h<.1?1:((wyy+(wx[(wyy&127)*N+(wxx&127)]|0))%7)===0?1:h<.2?2:0;else if(t===12)k=h<.2?1:h<.3?2:0;
  let c=p[k];
  if(t===6){if(tb[i-Q]!==6||tb[i-Q*2]!==6||tb[i-Q*3]!==6)c=cShade;else if((tb[i+Q]!==6||tb[i+Q*2]!==6)&&h<.75)c=cFoam;else if((tb[i-1]!==6||tb[i+1]!==6)&&h<.6)c=cFoam;else if(h<.012)c=cW2}
  else if(!MAN.has(t)&&t!==12&&t!==17&&(tb[i+Q]===6||tb[i+Q*2]===6||tb[i-Q]===6||tb[i-1]===6||tb[i+1]===6||tb[i+2]===6||tb[i-2]===6))c=h<.8?cSand:p[1];
  else if((t===2||t===3)&&(tb[i+Q]<2||tb[i-1]<2||tb[i+1]<2||tb[i-Q]<2||tb[i+Q]===14||tb[i-Q]===14))c=cEdge;
  else if((t===4||t===10)&&tb[i-Q]===5)c=hx('#474f6c');else if(t===5&&tb[i+Q]===4)c=hx('#c8c8d0');
  d[y*CK+x]=c}
 x2.putImageData(im,0,0);for(const e of decals)if(e[0]<X+CK&&e[0]+e[2]>X&&e[1]<Y+CK&&e[1]+e[3]>Y){x2.fillStyle=C[e[4]]||e[4];x2.globalAlpha=.8;x2.fillRect(Math.round(e[0]-X),Math.round(e[1]-Y),e[2],e[3])}
 chunks.set(key,{c:cv,t:T});return cv}
