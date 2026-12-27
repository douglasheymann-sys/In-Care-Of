// ===== East of the ridge: the Scappoose road, Skyline, Forest Park, Linnton and the river. world.js calls these at the right moments.
// Leif Erikson Drive itself is not here. It is laid by leif.js, every time, and never the same way.
function eastGround(){
 // clearings first
 for(const b of[[262,236,11,6],[293,46,11,12],[206,118,7,6],[206,85,6,5],[206,161,6,5],[205,197,6,5],[218,98,6,5],[250,57.6,9,4.4],[264,180,11,6.4],[291,76,6,9],[170,45,8,5]])mb(...b,0);
 for(const b of[[219,149,6.4,5.4],[256,122,11,6.4],[196,209,7,4]])mb(...b,14,.12,[2,3,4]);
 mr(262,231,298,241,0);mr(296,34,308,244,0);
 mr(308,0,TW,246,6);mr(304,2,306.6,246,13);
 ml([[216,212],[223,223],[232,231],[238,238],[240,248]],1.8,6,'balch');
 // roads. All of them come round again.
 ml([[127,47],[138,45],[152,49],[166,46.6],[180,50],[194,53],[206,57]],3.6,4,'scapp',[7]);
 ml([[206,57],[212,66],[210,84],[214,104],[211,124],[214,146],[210,168],[213,190],[211,212],[214,232],[215.4,248],[213,264],[210,280],[206,294],[201,302],[196,307]],3.8,4,'sky');
 ml([[206,57],[222,60],[238,56],[254,62],[272,58],[288,62],[301,60]],3.8,4,'germ');
 mr(298,36,303,241,4);mr(284,36,303,39.4,4);mr(284,36,287.4,55.6,4);mr(284,52.4,303,55.6,4);
 mr(303,67,327,71,4);mr(303,66.4,327,67,16);mr(303,71,327,71.6,16);mr(326,64.6,330.6,73.4,16);
 ml([[300,239],[284,239],[270,239.4],[258,239.4],[247,243],[234,244.6],[224,249],[215.4,249]],3.6,4,'corn');
 // gravel and trail
 ml([[211,124],[224,121],[236,124],[247,121.4],[256,122]],2,3,'salt',[4]);ml([[256,122],[270,120],[284,123.4],[299,119]],2,3,'salt2',[4]);
 ml([[211.6,181],[226,178],[240,182.4],[258,180]],1.9,3,'lane3',[4]);ml([[192,211],[200,209],[211,206]],1.8,3,'ridge2',[4]);
 ml([[222,249],[224.6,232],[219,214],[225,196],[221,180],[226,162],[220.6,146],[226,128],[221,110],[226,92],[222,76],[224,60.6]],1.4,2,'wild',[4,3]);
 ml([[262,236.6],[254,235.6],[247,234.4]],1.4,2,0,[4]);ml([[214,150],[220,149.4]],1.4,2,0,[4]);ml([[212,99],[218,99]],1.4,2,0,[4]);
 // what grows thick stays shut: the corridor that Leif moves about in, the far south, and the edges
 for(const[a,b]of[[66,115],[130,173],[188,229]])mr(230,a,290,b,19);
 mr(217.4,251,TW,TH,19);mr(200,325,TW,TH,19);mr(200,251,217.4,326,1);mr(199,320,211,322.5,13);mr(212,296,217.4,326,19);
 mr(0,0,TW,2,19);mr(TW-1,0,TW,TH,19);ml(lines.sky.filter(p=>p[1]>250),3.8,4)}
function eastPaint(){const side=(L,k,n=[3,1])=>L.forEach((p,i)=>{const q=L[Math.min(L.length-1,i+1)],o=L[Math.max(0,i-1)],d=Math.hypot(q[0]-o[0],q[1]-o[1])||1,ax=(q[0]-o[0])/d,ay=(q[1]-o[1])/d,hz=Math.abs(ax)>.7;dc(p[0]-ay*k,p[1]+ax*k,hz?6:2,hz?2:6,'line')}),mid=(L,g_=8)=>L.forEach((p,i)=>{if(i%g_<g_/2){const q=L[Math.min(L.length-1,i+1)],hz=Math.abs(q[0]-p[0])>Math.abs(q[1]-p[1]);dc(p[0],p[1],hz?6:2,hz?2:6,'line')}});
 for(const n of['scapp','sky','germ','corn']){const L=lines[n];mid(L);side(L,1.55);side(L,-1.55)}
 // US 30: wide bike lanes, because the trucks are wide too
 for(let y=56;y<238;y+=2)dc(300.4,y,2,14,'line');for(let y=36;y<240;y+=.5)for(const x of[298.95,301.95])dc(x,y,1,8,'line');for(let y=44;y<236;y+=13){sym(BIKE,298.2*16,y*16,1);sym(BIKE,302.7*16,(y+5)*16,3)}
 for(let x=303.4;x<326;x+=2)dc(x,68.95,14,2,'line');for(const y of[304.6,305.9])decals.push([y*16,2*16,2,242*16,'grey']);for(const y of[320.6,321.7])decals.push([200*16,y*16,11*16,2,'grey']);
 greenway(284,36,298,39.4,[[285.4,38.2]]);greenway(284,39.4,287.4,52.4)}
function eastThings(){
 build('f_ranger',269,236.8,{room:'ranger',id:'ranger'});build('f_gate',277.6,236.8,{room:'gate'});build('home3',285,236.8);build('home6',292,236.8);
 build('f_store',204,121.6,{room:'ridge'});build('home1',204,88);build('home5',204,164);build('home7',203,199.6);
 build('f_shed',220.5,148.4,{room:'shed'});build('f_hut',219,97.6,{room:'hut'});build('cab',269,178.6,{room:'lane3'});
 build('f_yard',293,46.6,{room:'yard'});build('f_slip',293,51.9,{room:'slip'});build('f_hall',292,35.7);build('home0',298.4,35.7);build('home2',280.6,47.4);build('home4',281,54);
 add('van',246.6,58,{sh:14,sw:52,id:'van'});add('stonehouse',246,233.4,{sh:20,sw:74,id:'stoneh'});add('tank',291,74,{sh:20});add('tank',291,80.6,{sh:20});
 add('brtower',310,73.4,{sh:6,sw:40});add('brtower',322,73.4,{sh:6,sw:40});add('lgate',328,69.6,{sh:10,id:'brclosed'});add('bench',328.4,66.2,{sh:5});
 add('lgate',263.4,232.6,{sh:4,sw:20});add('lgate',259.8,66.8,{sh:4,sw:20});
 for(const[n,x,y]of[['sg_leif',266.4,233.4],['sg_leif',250.6,64.6],['sg_wild',226.6,63.8],['sg_wild',219.4,246.4],['sg_germ',209.6,54.6],['sg_sky',215.6,63.4],['sg_linn',289.6,57.6],['sg_salt',215.4,118.4],['sg_salt',294.4,117],['sg_lane3',216,176.8],['sg_corn',218.6,243.6],['sg_scap',198,49.6],['sg_scap',134,42.6]])add(n,x,y,{sh:4});
 add('tap',273,236.5,{sh:4,id:'tap'});add('fixit',264.6,237,{sh:4,id:'fix'});add('tap',208.4,121.8,{sh:4,id:'tap'});add('fixit',253,58,{sh:4,id:'fix'});add('tap',288.6,46.8,{sh:4,id:'tap'});add('tap',262.6,176.6,{sh:4,id:'tap'});
 add('kiosk',273.4,241.6,{sh:6,id:'board3'});add('bench',281,241.8,{sh:4});add('bench',207.4,206,{sh:4});add('picnic',270.4,232.6,{sh:8});add('bench',262.4,125,{sh:4});add('bench',246.4,60.2-.6,{sh:4});
 for(const[x,y]of[[261,183.4],[262,119.6],[250,232.8],[223.4,151.4],[251.6,56.4]])add('firepit',x,y,{sh:6});
 for(const[x,y]of[[258.8,183.8],[263.2,183.6],[264.2,120],[248,231.2]])add('log',x,y,{sh:4});
 for(const[x,y]of[[204,60.4],[215,82],[208.6,110],[215.8,132],[208.4,150],[214.6,170],[208.6,186],[215,204],[210,226],[222,57.6],[270,55.4],[284,59],[288.6,43],[297.2,48],[297.2,66],[297.2,96],[297.2,120],[297.2,150],[297.2,180],[297.2,210],[266.8,236.9],[282,236.9],[266,241.8],[290,241.8]])add('lamp',x,y,{sw:4,sh:3,light:1});
 for(const[k,x,y]of[[0,267,237.2],[2,280.4,237.2],[1,290,52.2],[0,296,52.2],[2,205.8,121.8]])add('flowers'+k,x,y,{s:0});
 for(let i=0;i<40;i++)add('reed'+i%2,307+hash(i,71)*.9,20+hash(i,72)*220,{s:0});
 [['berry',208,72],['berry',207.6,140],['berry',225,186],['berry',294,130],['berry',295,200],['berry',282,57],['chant',223,154],['chant',216.6,146.6],['chant',228,170],['chant',227.6,106],['chant',222,222],['chant',206,176],['chant',190,120],['chant',176,160]].forEach(([k,x,y])=>pick.push(add(k,x,y,{s:k==='berry'?1:0,sh:5,pick:k,i:pick.length})));
 const drop=(L,n,set,seed,lo=2.2,hi=6)=>{for(let k=0;k<n;k++){const p=L[(hash(k,seed)*L.length)|0],s=hash(k,seed+1)<.5?-1:1,r=lo+hash(k,seed+2)*(hi-lo),x=p[0]+s*r,y=p[1]+(hash(k,seed+3)-.5)*4,c=cellAt(x*16,y*16);if(c!==1&&c!==14&&c!==0)continue;const w=set[(hash(k,seed+4)*set.length)|0];pick.push(add('stk_'+w,x,y,{s:0,pick:'w',wood:w,i:pick.length,big:hash(k,seed+5)<.4?1:0}))}};
 drop(lines.sky.filter(p=>p[1]<244),26,['fir','maple','alder','hem'],81,3.4,7);drop(lines.wild,16,['fir','hem','maple'],83);drop(lines.lane3,4,['fir','alder'],85);drop([[256,122],[264,180],[262,234],[250,58]],10,['fir','maple','alder'],87,3,8);drop(lines.scapp,8,['fir','alder'],89,3.4,7)}
