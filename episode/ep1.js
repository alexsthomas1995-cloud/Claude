// EPISODE 1. draw(t) paints one frame. Poses are held at 12fps, camera + captions run at 30.
const {ev:E,lines:L,swipes:SW,end:END}=TL, W=1080,H=1920;
const q=t=>Math.floor(t*12+1e-6)/12;
const between=(t,a,b)=>t>=a&&t<b;
const wob=(t,s,a=.012)=>(hash(Math.floor(t*4)+s*17)-.5)*2*a;            // held cutout wobble
const blink=(t,s=0,every=2.3)=>((t+s)%every)<.13;
const cam=(z,x,y,f)=>{ctx.save();ctx.translate(540,960);ctx.scale(z,z);ctx.translate(-x,-y);f();ctx.restore();};
// ---- lip sync: letters -> 5 swapped mouths, gated by the real loudness
const VIS={a:'A',h:'A',e:'S',i:'S',y:'S',o:'O',u:'O',w:'O',q:'O',m:'M',b:'M',p:'M'};
function lips(t,ids,idle){ for(const id of ids){const l=L[id]; if(t<l.at-.03||t>l.at+l.dur)continue;
  const r=l.rms.slice(Math.max(0,Math.round((t-l.at)*100)),Math.round((t-l.at+.083)*100)),v=Math.max(0,...r); if(v<.13)return 'rest'.replace('rest',idle=='smirk'?'flat':'rest');
  const c=l.chars.filter(c=>c[2]>t&&c[1]<t+.083&&/[a-z]/i.test(c[0])).map(c=>VIS[c[0].toLowerCase()]||'S'); if(!c.length)return v>.5?'A':'S';
  const g=c.includes('M')&&v<.8?'M':c.find(x=>x=='A'||x=='O')||c[0]; return g=='S'&&v>.95?'A':g; } return idle; }
const talking=(t,ids)=>ids.some(i=>between(t,L[i].at,L[i].at+L[i].dur));
// ---- captions: 1-4 word chunks straight from the voice timestamps
const CH={d1:[2,2],d2:[2,3],d3:[3,2,3],d4:[2,3,2,2,2,3],g2:[1,1,3],d5:[3,2],d6:[3],a1:[4,3],d7:[3,2,2],d8:[2,2]}, CAPS=[];
for(const k in CH){let i=0;CH[k].forEach((n,j)=>{const w=L[k].words.slice(i,i+n);i+=n;CAPS.push({k,w,s:Math.max(w[0].s-.02,L[k].at)});});}
CAPS.sort((a,b)=>a.s-b.s).forEach((c,i)=>{const n=CAPS[i+1],e=L[c.k].at+L[c.k].dur+.06;c.e=n&&n.k==c.k?n.s:Math.min(e,n?n.s:END);});
function captions(t){ const c=CAPS.find(c=>between(t,c.s,c.e)); if(!c)return; const y0=1408,guyL=c.k[0]=='g',size=c.k=='d6'?96:112;
  ctx.font=`${size}px Luckiest`; const ws=c.w.map(w=>w.w.toUpperCase()),sp=size*.3,wd=ws.map(w=>ctx.measureText(w).width);
  const rows=[ws.map((_,i)=>i)],fit=Math.min(1,930/(wd.reduce((a,b)=>a+b,0)+sp*(ws.length-1)));
  const pop=t-c.s<.04?.82:t-c.s<.08?1.08:1; grp(540,y0,0,pop*fit,()=>rows.forEach((r,ri)=>{let x=-(r.reduce((a,i)=>a+wd[i],0)+sp*(r.length-1))/2;
    const pass=f=>{let X=x;r.forEach(i=>{f(ws[i],X+wd[i]/2,i);X+=wd[i]+sp;});};
    pass((w,X)=>text(w,X,ri*size*1.02,size,'#17101f',{sw:size*.24}));
    pass((w,X,i)=>text(w,X,ri*size*1.02,size,t>=c.w[i].s-.03?(guyL?'#9df0a8':c.k[0]=='a'?'#a9e4ff':'#ffd23c'):'#ffffff',{sw:0})); })); }
// ---- scenery
function tree(x,y,s,c){grp(x,y,0,s,()=>{cut(poly([[-20,0],[-14,-170],[14,-170],[20,0]]),'#7b4f2e');cut(blob([[-110,-170],[-120,-260],[-60,-340],[20,-370],[100,-310],[125,-220],[80,-150],[-40,-140]]),c);cut(blob([[-60,-230],[-20,-300],[50,-290],[60,-230],[0,-200]]),'rgba(255,255,255,.12)',{shadow:0,tex:0,edge:0});});}
function cloud(x,y,s){grp(x,y,0,s,()=>cut(blob([[-110,20],[-90,-20],[-50,-30],[-20,-62],[40,-56],[64,-24],[110,-16],[116,20]]),'#fdfaf0'));}
function park(t,o={}){ const Q=q(t); cut(rect(-300,-300,1700,1500),'#8fd0ea',{shadow:0,edge:0}); cut(ell(905,395,88),'#ffd94f'); for(let i=0;i<10;i++){const a=i*.628+Math.floor(Q*3)*.1;cut(poly([[905+Math.cos(a-.1)*108,395+Math.sin(a-.1)*108],[905+Math.cos(a)*145,395+Math.sin(a)*145],[905+Math.cos(a+.1)*108,395+Math.sin(a+.1)*108]]),'#ffd94f',{shadow:.5});}
  cloud(150+Math.floor(Q*4)*2,330,1);cloud(660-Math.floor(Q*4)*2,300,.75);
  cut(blob([[-320,900],[-100,770],[180,830],[460,730],[760,820],[1060,740],[1400,860],[1400,1500],[-320,1500]]),'#86bf6b'); tree(80,950,1.05,'#3f8a4c');tree(985,960,1.15,'#4b9a52');tree(560,900,.72,'#5aa85c');
  cut(blob([[-320,980],[0,925],[500,960],[900,920],[1400,980],[1400,2300],[-320,2300]]),'#6bb35a'); cut(blob([[-320,1330],[200,1250],[800,1290],[1400,1230],[1400,1400],[700,1470],[100,1420],[-320,1480]]),'#e2c48c');
  for(let i=0;i<16;i++){const x=hash(i)*1160-40,y=1010+hash(i+30)*190;cut(ell(x,y,8),i%2?'#fff3c4':'#f59ab5',{shadow:.4});} }
const OLD={skin:'#f0c6a8',hair:'#cfcfd4',style:'bald',stache:1,top:'#8b6f9c',pants:'#5b5147',glasses:1,brows:'#b9b9c0'};
const JOG={skin:'#8a5a3c',hair:'#1f1718',style:'short',top:'#ff7a3d',pants:'#2f3e7a',band:'#ffffff',bare:1};
const LADY={skin:'#c98d62',hair:'#2a1d2c',style:'bun',top:'#3aa6a0',pants:'#31466b',lash:1,ear:'#ffd23c'};
// ---- the "private tab": endless video thumbnails (implied only: everyone is an adult and dressed)
const HAIR=['#c9482c','#1d1418','#1b1a24','#e7c257','#3a2018','#5d3a8c','#231a1a','#8a5a2c'],SKN=['#f3cba9','#7a4a30','#e7bb90','#f6d6bd','#b67a4e','#eec49d','#8f5d3e'],STY=['long','bun','bob','curly'],TOP=['#c0405e','#2f8f86','#e8b92c','#4d6fc4','#8a4fa8','#de6b35','#1f2a44'],CBG=['#f7b9a8','#9fd6c8','#b7c7f0','#f6d98c','#e3b6e0','#a9dcec','#f2a0a0'];
function thumb(i,x,y){ grp(x,y,0,1,()=>{const R=rrect(-136,-120,272,240,16); if(i%7==4){cut(R,'#2a2338');text('18+',0,-16,92,'#ff4f78',{sw:0});grp(0,66,0,1,()=>{ctx.strokeStyle='#b9a9d6';ctx.lineWidth=7;ctx.beginPath();ctx.arc(0,-12,13,3.14,6.28);ctx.stroke();cut(rect(-20,-12,40,30),'#b9a9d6',{shadow:0});});return;}
  cut(R,CBG[(i*3)%7]); clipTo(R,()=>{grp((hash(i)-.5)*30,10,0,.98,()=>bust({skin:SKN[(i*5+1)%7],hair:HAIR[(i*3)%8],style:STY[(i*7+(i>>2))%4],top:TOP[(i*4+2)%7],lash:1,mouth:i%3?'smile':'smirk',lid:.34,look:(hash(i+9)-.5)*.5,tilt:(hash(i+3)-.5)*.22,lips:'#c2303f',ear:i%2?'#ffe08a':null,glasses:i%6==5}));
    flat(rect(40,80,90,34),'rgba(15,10,25,.8)');});text(`${4+i%19}:${String(7+(i*13)%52).padStart(2,'0')}`,85,97,27,'#fff',{sw:0});
  cut(ell(0,28,35),'rgba(20,12,30,.78)',{shadow:0,tex:0});flat(poly([[-11,11],[-11,45],[20,28]]),'#fff'); if(i%5==1){cut(rrect(-126,-110,82,36,8),'#e8324f',{shadow:.4});text('HOT',-85,-92,29,'#fff',{sw:0});} }); }
const scrollPos=t=>SW.reduce((a,s)=>a+330*(1-Math.pow(1-clamp((t-s)/.42),3)),0);
function glow(big){ const g=ctx.createRadialGradient(0,0,60,0,0,big?760:280);g.addColorStop(0,'rgba(170,235,255,.85)');g.addColorStop(1,'rgba(170,235,255,0)');ctx.fillStyle=g;ctx.fillRect(-900,-900,1800,1800);}
function phone(big,t){ if(big)glow(1);
  if(big){cut(rrect(-320,-510,640,1020,60),'#1d1a2b');const scr=rrect(-290,-475,580,950,34);cut(scr,'#120e1c',{shadow:0});
    clipTo(scr,()=>{const y=scrollPos(t),r0=Math.floor(y/262);for(let r=r0;r<r0+5;r++)[0,1].forEach(c=>thumb(r*2+c+1,c?145:-145,-238+r*262-y));
      cut(rect(-300,-490,600,116),'#241b38');cut(rrect(-272,-455,104,58,12),'#e8324f',{shadow:.4});text('18+',-220,-426,44,'#fff',{sw:0});text('PRIVATE TAB',-148,-426,48,'#fff',{sw:0,align:'left'});[0,1,2].forEach(i=>flat(rect(226,-442+i*13,42,6),'#b9a9d6'));
      const h=(y*.09)%700;flat(rrect(277,-350+h,8,110,3),'rgba(255,255,255,.55)');}); }
  else {cut(rrect(-58,-100,116,200,16),'#1d1a2b');cut(rrect(-48,-88,96,176,8),'#d6f7ff',{shadow:0});cut(rrect(-38,-66,76,42,8),'#e8324f',{shadow:0});text('18+',0,-45,33,'#fff',{sw:0});flat(poly([[-22,-6],[-22,54],[32,24]]),'#2a2033');} }
// guy's own phone in his raised hand; buzzing shakes it and lights it up
function handPhone(t,x,y,bz){ const j=bz?(Math.floor(t*30)%2?7:-7):0; grp(x+j,y,.1+j*.008,.78,()=>{glow(0);phone(0,t);}); cut(ell(x-34+j,y+48,17,15),SKIN,{shadow:.4});
  if(bz){const k=Math.floor(t*12)%2;text('BZZT!',x+104,y-64+(k?-5:5),58,'#ffffff',{rot:k?.1:.02});[1,2].forEach(n=>{ctx.strokeStyle='#fff';ctx.lineWidth=7;ctx.lineCap='round';[0,3.14].forEach(a=>{ctx.beginPath();ctx.arc(x,y,62+n*19+(k?5:0),a-.42,a+.42);ctx.stroke();});});} }
function heart(x,y,s,c,r=0){grp(x,y,r,s,()=>cut(blob([[0,26],[-28,0],[-26,-22],[-10,-26],[0,-12],[10,-26],[26,-22],[28,0]]),c,{shadow:.5}));}
function puff(x,y,k,s=1){ if(k<0||k>=1)return; grp(x,y,k*.5,s,()=>{for(let i=0;i<9;i++){const a=i*.7,d=30+k*120,r=(1-k)*62+6;cut(ell(Math.cos(a)*d,Math.sin(a)*d*.8,r),['#f3ecf7','#d9cbe6','#b9a5cf'][i%3]);}if(k<.45)cut(ell(0,0,80*(1-k)),'#fff7df');}); }
function burst(x,y,k,s=1){if(k<0||k>=1)return;grp(x,y,0,s,()=>{for(let i=0;i<14;i++){const a=i*.449+.2,d=90+k*330;grp(Math.cos(a)*d*1.25,Math.sin(a)*d*.8+k*k*160,a+k*4,1,()=>cut(poly([[-26,-16],[22,-22],[28,14],[-10,24]]),i%3?'#fdfbff':'#ffc4d6'));}if(k<.35)cut(poly(Array.from({length:20},(_,i)=>{const a=i/20*6.283,r=i%2?90:190;return [Math.cos(a)*r,Math.sin(a)*r];})),'#ffe45a');});}
const D_ALL=['d1','d2','d3','d4','d5','d6','d7','d8'];
function devilTalk(t,o={}){ const Q=q(t),on=talking(Q,D_ALL),n=Math.floor(Q*6); // gesturing salesman
  const P=[{lH:[-112,-150],lE:[-92,-100]},{rH:[118,-158],rE:[94,-104]},{lH:[-104,-128],rH:[104,-128]},{}][Math.floor(Q*2.6)%4];
  return {mouth:lips(Q,D_ALL,o.idle||'smirk'),tilt:wob(Q,3,on?.1:.03),hop:on&&n%3==0?7:0,tail:Math.round(Math.sin(Q*7)*2)/2,lid:blink(Q,.7,2.1)?1:.36,...(on?P:{}),...o}; }
// ---- SCENES
function sWide(t){ const Q=q(t),pd=t-E.poof,z=t<L.d2.at-.05?(t<E.poof?1+t*.02:1.07):1.5, cx=t<L.d2.at-.05?540:500,cy=t<L.d2.at-.05?960:1040;
  cam(z,cx,cy,()=>{ park(t);
    const wx=-60+Math.floor(Q*6)*26; if(z<1.2)grp(1180-wx,1090,0,.5,()=>person({...JOG,look:-.9,step:Math.floor(Q*6)%2?1:-1,hop:Math.floor(Q*6)%2?16:0}));
    grp(835,1160,0,1.0,()=>{bench();girlSit({look:-.25,px:-.2,ly:1.2,lid:blink(Q,1,2.6)?1:.42,mouth:'smile',tilt:wob(Q,8),bookY:Math.floor(Q*2)%4==3?3:0});});
    const sees=pd>.1, bz=between(t,E.buzz,E.poof+.05), dn=t>E.buzz+.2&&!sees; grp(250,1580,0,1.58,()=>guy({legs:1,broad:1.34,look:dn?.75:sees?1:.95,ly:dn?1.1:sees?.25:.1,lid:sees?(blink(Q,.9,2)?1:.3):.02,mouth:lips(Q,['g1'],sees?'flat':'O'),browY:sees?0:-9,browA:sees?-.28:-.16,tilt:wob(Q,1,.014)+(Q<.25?.02:0),hop:between(pd,0,.2)?9:0,lH:[-96,-52],...(t>=E.buzz-.04?{rE:[114,-232],rH:[120,-188]}:{rH:[92,-60],rE:[150,-150]})}));
    if(t>=E.buzz-.04)handPhone(t,520,1232,bz);
    if(pd<0)thought(t);
    if(pd>=.06){const k=clamp((q(pd)-.0)/.25),sq=k<.4?.6:k<.8?1.22:1;grp(478,1112,0,.82,()=>devil(devilTalk(t,{look:-.55,sq,...(pd<.25?{lH:[-112,-190],rH:[112,-190],mouth:'laugh'}:{})})));}
    puff(520,1190,q(pd+.09)/.3,.55);puff(478,1000,q(pd)/.42,1.25); }); }
function thought(t){ const Q=q(t),s=L.g1.words; [[392,655,15],[440,628,24]].forEach(([x,y,r])=>cut(ell(x,y,r),'#fffdf6'));
  grp(560,440,wob(Q,5,.008),1,()=>{cut(blob([[-400,20],[-410,-80],[-310,-150],[-180,-140],[-60,-172],[90,-150],[220,-168],[350,-120],[410,-30],[380,70],[290,130],[150,120],[20,152],[-120,126],[-260,145],[-370,100]]),'#fffdf6');
    if(t<s[1].s-.03)text('WHOA.',0,-8,t<.07?170:180,'#2a2233',{sw:0}); else {const a=s.slice(1,4).filter(w=>t>=w.s-.04).map(w=>w.w.toUpperCase()).join(' '),b=s.slice(4).filter(w=>t>=w.s-.04).map(w=>w.w.toUpperCase()).join(' ');
      text(a,-290,-58,112,'#2a2233',{sw:0,align:'left'});text(b,-290,58,112,'#2a2233',{sw:0,align:'left'});} }); }
function sCrowd(t){ const Q=q(t),d=Q-E.smash, turn=n=>{const k=clamp((d-n)/.55);return Math.round(k*4)/4;}, k=ease((t-E.smash)/3.2);
  const face=(n,from)=>{const r=turn(n);return {look:from*(1-r),glare:r>=1,lid:.15,mouth:'flat',px:r>=1?0:null};};
  cam(1.0+k*.16,540,880,()=>{ park(1);
   grp(175,1120,0,1.0,()=>person({...OLD,...face(.12,1),aL:[[-96,-270],[-34,-238]],aR:[[96,-270],[34,-238]],prop:()=>{cut(poly([[-74,-300],[0,-286],[74,-300],[74,-200],[0,-186],[-74,-200]]),'#efe9da');for(let i=0;i<5;i++)[-1,1].forEach(s=>flat(rect(s*37-26,-280+i*16,52,6),'#8f8a86'));}}));
   grp(905,1120,0,1.0,()=>person({...LADY,...face(.3,-1),aR:[[106,-270],[62,-300]],prop:()=>{cut(poly([[44,-314],[80,-314],[62,-262]]),'#d9a05a');cut(ell(62,-330,24,22),'#f7a8c0');}}));
   grp(735,1000,0,.84,()=>person({...JOG,...face(.45,-1)}));
   grp(480,1130,0,1.28,()=>{bench();girlSit({...face(.02,-.7),ly:turn(.02)<1?.8:0,bookY:turn(.02)*14});});
   grp(235,1275,0,1.12,()=>dog({...face(.2,-1),tail:0}));grp(318,958,0,1.0,()=>pigeon({glare:turn(.38)>=1}));
  });
  grp(1130,1775,0,1.4,()=>guyBack()); const up=clamp((t-L.d3.at+.2)*6);
  if(up>0)grp(858,1346+(1-Math.ceil(up*3)/3)*340,0,1.15,()=>devil(devilTalk(t,{look:-.1,lid:.2,lH:[-118,-172],lE:[-96,-112],rH:[104,-150]})));
  grp(1130,1775,0,1.4,()=>{cut(blob([[-70,-328],[-275,-306],[-325,-200],[-330,500],[0,500],[0,-300]]),'#46a05a',{shadow:.6});cut(blob([[-112,-322],[-80,-350],[20,-350],[20,-180]]),'#3a8a4b');cut(poly([[-98,-350],[-112,-470],[-104,-560],[-70,-600],[-52,-588],[-30,-626],[0,-600],[34,-628],[50,-598],[92,-600],[110,-540],[108,-450],[96,-350],[60,-366],[30,-344],[0,-364],[-34,-342],[-62,-366]]),'#a9793f');}); }
function sShoulder(t){ const Q=q(t); if(between(t,E.insert,E.insert_end))return sInsert(t);
  const pd=t-E.dream, popd=t-E.pin, dream=pd>=0&&popd<0;
  cam(1,540,960,()=>{ cam(1.25,620,900,()=>park(t));
   const ph=t>=E.phone&&t<E.dream, pin=between(t,E.pin-.34,E.pin+.5), lk=dream?.35:popd>=0?.7:ph?.9:.75;
   grp(260,2040,0,2.3,()=>guy({broad:1.6,look:lk,ly:dream?-.9:ph?.5:.35,px:0,lid:blink(Q,.4,2.2)?1:dream?.06:.24,mouth:lips(Q,['g2'],dream?'smile':popd>=0?'sad':'flat'),browA:dream||popd>=0?-.3:-.16,browY:dream?-8:0,tilt:wob(Q,2,.012)+(dream?-.04:0),hop:between(popd,0,.12)?5:0,noArms:0,lH:[-120,10],rH:[120,10]}));
   if(dream)bubble(t,clamp(Math.ceil(pd*12)/3)); 
   const o={look:-.7}; if(ph)Object.assign(o,{rE:[96,-120],rH:[112,-168],propBack:()=>grp(122,-200,0,.62,()=>glow(0)),prop:()=>grp(122,-200,.08,clamp(Math.ceil((t-E.phone)*12)/2,.4)*.62,()=>phone(0,t))});
   if(dream&&!pin)Object.assign(o,{look:-.2,ly:-1,lid:.5,mouth:'flat',lE:[-78,-96],lH:[10,-98],rE:[78,-96],rH:[-10,-90]});
   if(pin)Object.assign(o,{look:-.4,ly:-.9,hop:popd>-.17&&popd<.1?125:0,lE:[-92,-172],lH:[-104,-236],mouth:popd>.05?'laugh':'smirk',prop:()=>{cut(limb([[-104,-236],[-112,-312]],6,3),'#e7edf5');cut(ell(-103,-232,12),'#ff4f78');}});
   grp(705,1326,0,1.62,()=>devil(devilTalk(t,o)));
   burst(570,450,q(popd)/.5,1.1); }); }
function sInsert(t){ const Q=q(t); cut(rect(-50,-50,1200,2100),'#4b2f78',{shadow:0,edge:0}); for(let i=0;i<14;i++){const a=i*.449+Math.floor(Q*6)*.06;flat(poly([[540,790],[540+Math.cos(a)*1700,790+Math.sin(a)*1700],[540+Math.cos(a+.22)*1700,790+Math.sin(a+.22)*1700]]),'#5f3d95');}
  cam(1+ease((t-E.insert)/2.5)*.03,540,900,()=>grp(585,795,.025+wob(Q,4,.006),.98,()=>phone(1,t)));
  const n=SW.filter(s=>t>=s).length,k=n?clamp((Q-SW[n-1]+.03)/.2):1,ty=k<1?lerp(1120,800,k):lerp(800,1120,clamp((Q-SW[n-1]-.2)/.16)); // his thumb, flicking
  cut(limb([[1240,ty+330],[1010,ty+190],[846,ty]],150,104),SKIN);cut(ell(842,ty-8,33,40),'#f9dcc4',{shadow:.3});
  cut(blob([[-60,1330],[140,1306],[330,1330],[420,1400],[420,2000],[-60,2000]]),'#46a05a');
  grp(178,1326,0,1.42,()=>devil(devilTalk(t,{look:.6,lid:.22,rE:[98,-122],rH:[134,-158],lH:[-66,-62],lE:[-82,-98],mouth:lips(Q,D_ALL,'laugh')}))); }
// will he / won't he: HER or the PHONE? She never notices; he leans in... buzz. Cut to bed.
function orBubble(t,ph,k){ const out=blob([[-430,10],[-440,-90],[-340,-165],[-200,-160],[-70,-190],[100,-172],[240,-188],[380,-135],[440,-30],[410,90],[310,155],[160,145],[20,175],[-130,152],[-280,170],[-400,110]]);
  [[500,655,13],[530,618,22]].forEach(([x,y,r])=>cut(ell(x,y,r),'#fffdf6')); grp(540,420,wob(q(t),5,.008),k,()=>{cut(out,'#fffdf6');clipTo(out,()=>{
    if(ph)flat(rect(40,-220,420,420),'#bfe9ff');else flat(rect(-460,-220,420,420),'#ffd3df');
    grp(-225,20,0,ph?.72:.98,()=>{bust({...GIRL,mouth:'smile',lid:.3});heart(104,-150,1,'#ff4f78',.2);}); grp(225+(ph?(Math.floor(t*30)%2?6:-6):0),0,.08,ph?1.38:.95,()=>phone(0,t)); text('OR',0,0,92,'#2a2233',{sw:0}); });}); }
function sSusp(t){ const Q=q(t),d=t-E.susp;
  if(between(t,E.dart,E.step)){ const e=Q-E.dart,ph=between(e,.45,.98)||e>1.34; cam(1.5,640,880,()=>park(t));
     const z=1+ease((t-E.dart)/1.6)*.06; ctx.save();ctx.translate(540,1500);ctx.scale(z,z);ctx.translate(-540,-1500);
     grp(520,2270,0,2.6,()=>guy({broad:1.5,look:ph?-.1:1,ly:ph?1.2:.05,lid:ph?.22:.04,mouth:'flat',browA:-.34,browY:-7,tilt:ph?.03:-.02,lH:[-120,10],rH:[120,10]}));
     if(ph){ctx.save();ctx.globalCompositeOperation='screen';const g=ctx.createRadialGradient(540,1600,40,540,1450,850);g.addColorStop(0,'rgba(120,200,255,.7)');g.addColorStop(1,'rgba(90,170,255,0)');ctx.fillStyle=g;ctx.fillRect(-200,0,1500,2100);ctx.restore();} ctx.restore();
     if(ph){const k=Math.floor(t*12)%2;text('BZZT!',560,1440+(k?-6:6),120,'#fff',{rot:k?.05:-.03});}
     orBubble(t,ph,Math.min(1,.5+Math.ceil(e*12)/4)); return; }
  const w=Q-E.step,late=w>=0,bz=t>=E.buzz2,lean=late&&!bz?Math.min(1,Math.ceil(w*12)/5)*.05:0;
  const inn=late?1.14:1.07; cam(inn,500,975,()=>{ park(t); grp(835,1160,0,1,()=>{bench();girlSit({look:-.1,px:-.1,ly:1.2,lid:.42,mouth:'rest',tilt:wob(Q,8)});});
    grp(250,1580,lean,1.58,()=>guy({legs:1,broad:1.34,look:bz?.5:1,ly:bz?1.2:.1,lid:bz?.42:.04,mouth:bz?'sad':'flat',browA:-.3,browY:bz?3:-8,tilt:bz?.05:0,lH:[-96,-52],rE:[114,-232],rH:[120,-188]}));
    handPhone(t,520+lean*350,1232+lean*260,bz);
    grp(478+lean*470,1112+lean*220,lean,.82,()=>devil({look:bz?-.2:-.7,ly:bz?.6:0,lid:bz?.4:.05,mouth:bz?'laugh':'flat',browUp:bz?14:4,tilt:wob(Q,3,.03),tail:Math.round(Math.sin(Q*7)),...(late&&!bz?{lE:[-50,-120],lH:[-14,-136],rE:[50,-120],rH:[14,-136]}:{})})); }); }
function bubble(t,k){ const Q=q(t),out=blob([[-430,10],[-440,-90],[-340,-165],[-200,-160],[-70,-195],[100,-172],[240,-190],[380,-135],[440,-30],[410,90],[310,160],[160,148],[20,185],[-130,158],[-280,175],[-400,115]]);
  [[330,712,13],[385,672,22]].forEach(([x,y,r])=>cut(ell(x,y,r),'#fffdf6')); grp(570,450,wob(Q,5,.008),k,()=>{ cut(out,'#fffdf6'); grp(0,0,0,.93,()=>clipTo(out,()=>{cut(rect(-460,-220,920,460),'#ffd3df',{shadow:0});cut(ell(0,250,420,190),'#a9dba0');
     const b=Math.floor(Q*6)%2; grp(-135,325+(b?-7:0),.03,.9,()=>guy({look:.8,lid:.55,mouth:'laugh',browA:-.25,browY:-5,tilt:b?.07:.02,rE:[165,-190],rH:[215,-250]})); grp(135,65+(b?0:-7),0,1.0,()=>bust({...GIRL,look:-.8,lid:.55,mouth:'laugh',tilt:b?-.02:-.08}));
     [[-320,0],[310,.4],[-250,.7],[250,.2],[0,.55]].forEach(([x,o],i)=>{const h=(Q*.6+o)%1;heart(x+Math.sin(h*9+i)*14,120-h*270,.8+i%2*.4,i%2?'#ff5f86':'#e8324f',.2*Math.sin(h*8));}); })); }); }
function tissue(x,y,s,r=0){grp(x,y,r,s,()=>{cut(poly([[-26,-6],[-16,-24],[2,-19],[16,-27],[27,-7],[20,8],[25,20],[4,18],[-10,26],[-20,13]]),'#f3f4fb');ctx.strokeStyle='rgba(80,90,140,.4)';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(-12,-8);ctx.lineTo(4,2);ctx.lineTo(14,-10);ctx.moveTo(4,2);ctx.lineTo(-4,14);ctx.stroke();});}
function sBed(t){ const Q=q(t),d=t-E.bed, ang=t>=E.angel, ad=t-E.angel, flipped=t>=E.flip, pk=ang?.35:ease((t-E.hold+.1)/1.4), z=ang?1.2:1+pk*.72, peek=t-E.peek, held=t>=E.hold;
  cam(z,ang?430:lerp(540,508,pk),ang?805:lerp(960,830,pk),()=>{
   cut(rect(-200,-200,1500,1600),'#41518f',{shadow:0,edge:0}); for(let i=0;i<9;i++)flat(rect(-180+i*170,-200,60,1500),'rgba(255,255,255,.035)');
   cut(rect(780,330,260,330),'#26305f');cut(rect(798,348,224,294),'#141c44',{shadow:0});cut(ell(935,440,46),'#f2f0d0');cut(ell(956,428,40),'#141c44',{shadow:0,tex:0,edge:0});[[830,390],[845,560],[980,590],[900,530]].forEach(([x,y])=>cut(ell(x,y,4),'#fff',{shadow:0}));cut(rect(902,348,12,294),'#3a4680');cut(rect(798,490,224,12),'#3a4680');
   cut(rect(-200,1230,1500,1000),'#333c6b',{edge:.1});
   cut(blob([[60,1500],[60,640],[120,575],[430,545],[740,575],[800,640],[800,1500]]),'#6b4a3c');cut(blob([[110,1400],[110,680],[160,628],[430,602],[700,628],[750,680],[750,1400]]),'#7d5847',{shadow:.4});
   if(peek>-.01&&!(t>=L.d7.at-.08)){const up=Math.ceil(clamp(peek*5)*4)/4;grp(668,880-up*112,.1*up,1.02,()=>devil({...devilTalk(t,{look:-.75,lid:.3,rH:[104,-90]}),tilt:wob(Q,3,.05)+.08,lE:[-82,-98],lH:[-66,-62],hop:0}));}
   cut(blob([[130,760],[150,655],[260,625],[430,640],[600,625],[720,655],[738,760],[715,905],[430,925],[150,905]]),'#cfd8f2');
   const th=t-E.toss, cov=clamp(Math.ceil((t-E.covers)*12)/4), sighK=clamp((Q-E.sigh)/.85);
   const breath=between(Q,E.sigh,E.toss-.05)?(sighK<.15?-7:lerp(0,11,ease(sighK))):held?6+(Math.floor(Q*1.5)%2)*1.5:6;
   let rE=[146,-176],rH=[52,-124],lE=[-146,-176],lH=[-56,-118]; if(between(th,-.3,.0)){rE=[168,-240];rH=[150,-345];} if(between(th,0,.35)){rE=[190,-230];rH=[262,-240];} if(cov>0){lE=[-140,-190];rE=[140,-190];const y=lerp(-100,-190,cov);lH=[-84,y];rH=[84,y];}
   const gl=ang?(t>=L.a3.at?(flipped?-.7:-.15):t>=L.d8.at?.9:t>=L.a2.at?-.9:t>=L.d7.at?.9:ad>.25?-.9:.3):0; const look=ang?gl:peek>.25?.85:between(th,-.1,.75)?.9:0, bl=held?between(t,E.hold+.55,E.hold+.72):blink(Q,.6,3.1);
   grp(430,1390+breath,0,1.68,()=>guy({tee:1,bags:1,broad:ang?1.35:1,look,ly:ang?(t>=L.a3.at&&!flipped?1:.15):held&&peek<.25?.25:peek>.25?-.05:.4,lid:(ang?blink(Q,.2,2.6):bl)?1:flipped?.16:ang?(t>=L.a3.at?.3:.36):.46,browA:flipped?-.12:-.36,browY:flipped?-6:5,mouth:flipped?'smile':ang&&t>=L.d8.at?'flat':between(Q,E.sigh,E.sigh+.85)?(sighK<.75?'O':'M'):'sad',tilt:held?-.03:.02*sighK,lE,lH,...(ang&&t>=L.a3.at?{rE:[128,-150],rH:[50,-118]}:{rE,rH})}));
   if(ang)shoulderPals(t);
   const by=lerp(1318,1092,cov); cut(blob([[40,by+60],[90,by+6],[260,by-12],[430,by],[600,by-12],[770,by+6],[820,by+60],[850,1700],[870,2200],[-10,2200],[10,1700]]),'#4f66b8');cut(blob([[60,by+34],[100,by-6],[260,by-18],[430,by-6],[600,by-18],[760,by-6],[800,by+34],[790,by+84],[430,by+66],[70,by+84]]),'#8ea3e6',{shadow:.6});
   [[190,1480,-.1],[420,1560,.08],[650,1470,.12],[300,1720,0],[600,1740,-.1]].forEach(([x,y,r])=>grp(x,y,r,1,()=>cut(rect(-52,-52,104,104),'#5d76ca',{shadow:.3})));
   if(cov>0)[-1,1].forEach(s=>{if(!(s>0&&ang&&t>=L.a3.at))cut(ell(430+s*(ang?191:142),by+8,42,32),SKIN);});
   if(ang&&t>=L.a3.at-.05){const k=clamp(Math.ceil((t-E.flip)*12)/3),px=530,py=by+12;grp(px,py,.1,1.25*(Math.abs(1-2*k)*.92+.08),()=>{if(k<.5){glow(0);phone(0,t);}else{cut(rrect(-58,-100,116,200,16),'#2b2f45');cut(rrect(-44,-86,40,52,10),'#171a2b',{shadow:.3});[[-32,-72],[-32,-50]].forEach(([x,y])=>cut(ell(x,y,8),'#56608a',{shadow:0}));}},1.25);cut(ell(px+62,py+46,40,31),SKIN);}
   else if(!(ang&&t>=L.d8.at-.05)){grp(230,1395+ (by-1318)*.3,-.35,1.0,()=>{const g=ctx.createRadialGradient(0,0,20,0,0,240);g.addColorStop(0,'rgba(150,215,255,.75)');g.addColorStop(1,'rgba(150,215,255,0)');ctx.fillStyle=g;ctx.fillRect(-260,-260,520,520);cut(rrect(-42,-72,84,144,12),'#15182c');cut(rrect(-34,-62,68,124,6),'#bfeaff',{shadow:0});});}
   // overfull bin
   const bx=945,br=1262; cut(ell(bx,1448,120,18),'rgba(10,10,40,.35)',{shadow:0,tex:0,edge:0}); [[-58,4],[58,2],[-22,-10],[26,-12],[-2,-42],[-38,-36],[38,-38]].forEach(([x,y],i)=>tissue(bx+x,br+y,1.1,i)); cut(poly([[bx-98,br],[bx+98,br],[bx+76,1450],[bx-76,1450]]),'#8a93ad');cut(rect(bx-106,br-10,212,26),'#a3acc6');for(let i=-2;i<3;i++)flat(poly([[bx+i*34-5,br+34],[bx+i*34+5,br+34],[bx+i*29+4,1430],[bx+i*29-4,1430]]),'rgba(40,45,80,.35)'); [[-128,1452,2],[-170,1490,4]].forEach(([x,y,r])=>tissue(bx+x,y,.95,r));
   if(th<-.3)tissue(430+50*1.68,1390+breath-142*1.68,1.1);else if(th<0)tissue(430+150*1.68,1390-368*1.68,1.1); else if(th>=0){const k=clamp(q(th)/.5),x=lerp(870,bx+4,k),y=lerp(985,br-76,k)-Math.sin(k*3.14)*190;tissue(x,y,1.1,k*7+1);}
   ctx.save();ctx.globalCompositeOperation='multiply';ctx.fillStyle=ang?(flipped?'#f0dcd0':ad<.17?'#a9a8e0':'#c9bfe2'):'#8f9fe8';ctx.fillRect(-300,-300,1800,2700);ctx.restore();
   ctx.save();ctx.globalCompositeOperation='screen';const g=ctx.createRadialGradient(250,1390,20,300,1150,620);g.addColorStop(0,`rgba(90,170,255,${flipped?0:.38})`);g.addColorStop(1,'rgba(60,120,255,0)');ctx.fillStyle=g;ctx.fillRect(-300,-300,1800,2700);
   if(ang){const h=ctx.createRadialGradient(165,720,30,165,720,flipped?1100:620);h.addColorStop(0,`rgba(255,205,120,${Math.min(.24,Math.ceil(ad*12)*.06)})`);h.addColorStop(1,'rgba(255,170,80,0)');ctx.fillStyle=h;ctx.fillRect(-300,-300,1800,2700);}ctx.restore(); }); if(ang)ctaPanel(t); }
function shoulderPals(t){ const Q=q(t),ad=t-E.angel,drop=(1-clamp(Math.ceil(ad*12)/4))*420, d7=t-L.d7.at+.08, gone=q(t-E.gone);
  grp(190,886-drop,0,.96,()=>angel({look:t>=L.d7.at&&t<L.a2.at?-.3:t>=L.d8.at&&t<L.a3.at?0:.7,lid:blink(Q,.5,2.2)?1:.38,mouth:lips(Q,A_IDS,flippedSmile(t)),tilt:wob(Q,4,talking(Q,A_IDS)?.06:.02),flap:drop?Math.floor(Q*12)%2:Math.floor(Q*3)%2,steam:(Q*.8)%1,sip:between(t,L.d7.at+.6,L.a2.at-.1)||between(t,L.d8.at+.35,L.a3.at-.2)}));
  if(d7>=0&&gone<.17){const k=clamp(Math.ceil(d7*12)/3),sh=t>=E.flip?clamp(1-(Q-E.flip)/.45,.25,1):1,hug=t>=L.d8.at-.05&&t<L.a3.at, n=Math.floor(Q*8)%2;
    grp(672,886,0,.95*k*sh,()=>devil({look:hug?0:-.8,lid:.02,mouth:lips(Q,['d7','d8'],'O'),browA:-.25,browUp:16,tilt:(n?.07:-.05),hop:n&&talking(Q,['d7','d8'])?10:0,tail:n?1:-1,
      ...(hug?{lE:[-82,-92],lH:[-24,-96],rE:[82,-92],rH:[26,-70],prop:()=>{grp(2,-92,.18,.52,()=>phone(0,t));cut(ell(-26,-84,15,14),DRED);cut(ell(30,-72,15,14),DRED);}}:t>=L.a3.at?{lE:[-60,-150],lH:[-50,-196],rE:[60,-150],rH:[50,-196]}:n?{lE:[-96,-150],lH:[-118,-190],rE:[92,-104],rH:[118,-150]}:{lE:[-92,-104],lH:[-118,-150],rE:[96,-150],rH:[118,-190]})}));}
  puff(672,800,gone/.45,.95); }
const flippedSmile=t=>t>=E.flip?'smile':'rest';

// ---- the angel turns up. ctaPanel builds the offer while she says it.
const WA=L.a2.words, A_IDS=['a1','a2','a3'];
function ctaPanel(t){ const s=i=>t>=WA[i].s-.03; if(t<L.a2.at)return;
  if(t>=L.a3.at-.02){const k=t-L.a3.at,z=k<.05?1.06:1;grp(540,385,-.015,z,()=>{cut(rect(-450,-135,900,270),'#e0362f');text('COMMENT',0,-66,92,'#fff',{sw:0});if(t>=L.a3.words[3].s-.05)text('DETOX',0,52,160,'#ffe14d',{sw:0});});return;}
  grp(540,385,.01,1,()=>{cut(rect(-450,-135,900,270),'#3a2a5e');if(s(0))text('JOIN THE',-235,-62,74,'#fff',{sw:0});if(s(2))text('30-DAY',165,-62,126,'#ffe14d',{sw:0});if(s(3))text(s(4)?'DOPAMINE DETOX':'DOPAMINE',0,66,98,'#fff',{sw:0});}); }
function sCard(t){ const Q=q(t),c=t-E.cta,b=t-E.card2;
  cut(rect(-50,-50,1200,2100),'#f6c944',{shadow:0,edge:0});for(let i=0;i<7;i++)cut(poly([[-60,i*330-60],[1140,i*330-260],[1140,i*330-120],[-60,i*330+80]]),'#f9d566',{shadow:.3,edge:.1});
  const pop=k=>k<.05?1.06:k<.1?.97:1, strip=(s,y,size,rot,k,bg='#fffaf0',fg='#2a2233')=>{if(k<0)return;grp(540,y,rot,pop(k),()=>{ctx.font=`${size}px Luckiest`;const w=ctx.measureText(s).width;cut(rect(-w/2-34,-size*.58,w+68,size*1.15),bg);text(s,0,0,size,fg,{sw:0});});};
  grp(800,278,0,.72,()=>angel({look:-.2,ly:.3,mouth:'smile',lid:blink(Q,.3,1.7)?1:.34,tilt:wob(Q,3,.03),flap:Math.floor(Q*3)%2,steam:(Q*.8)%1}));
  strip('FIGHT BACK',365,176,-.02,c,'#e0362f','#ffffff'); strip('AGAINST PHONE ADDICTION',515,70,.01,c-.12);
  if(c>.25)grp(540,835,.006,pop(c-.25),()=>{cut(rect(-450,-235,900,470),'#3a2a5e');text('JOIN THE',0,-176,66,'#fff',{sw:0});text('30-DAY',0,-62,170,'#ffe14d',{sw:0});text('DOPAMINE DETOX',0,70,98,'#fff',{sw:0});text('CHALLENGE',0,170,98,'#fff',{sw:0});});
  if(b>=0){const beat=b>.3&&Math.floor(b*12)%12<2?1.04:1;grp(540,1300,-.02,pop(b)*beat,()=>{cut(rect(-440,-148,880,296),'#e0362f');text('COMMENT',0,-72,100,'#fff',{sw:0});text('DETOX',0,58,178,'#ffe14d',{sw:0});});} }
function draw(t){ ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,W,H);
  if(t<E.smash)sWide(t);else if(t<E.shoulder)sCrowd(t);else if(t<E.susp)sShoulder(t);else if(t<E.bed)sSusp(t);else if(t<E.cta)sBed(t);else sCard(t); captions(t); }
ctx=document.getElementById('c').getContext('2d'); makeTexture();
window.ready=document.fonts.load('100px Luckiest').then(()=>{ if(!navigator.webdriver){const s=performance.now();(function f(){draw(((performance.now()-s)/1000)%END);requestAnimationFrame(f);})();} });
