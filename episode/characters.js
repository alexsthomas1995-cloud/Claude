// Reusable cast. Guy origin = hips, Devil origin = feet, people origin = base of neck.
const SKIN='#f2c4a0';
function eye(x,y,rx,ry,px,py,lid,lidCol,ang=0,pr=.4){
  flat(ell(x,y,rx+2.5,ry+2.5),'rgba(60,30,30,.35)',.5);
  clipTo(ell(x,y,rx,ry),()=>{ ctx.fillStyle='#fffdf5';ctx.fillRect(x-rx-4,y-ry-4,rx*2+8,ry*2+8);
    ctx.fillStyle='#1d1620';ctx.beginPath();ctx.arc(x+px*rx*.5,y+py*ry*.5,rx*pr,0,7);ctx.fill();
    if(lid>0) grp(x,y-ry+lid*ry*2,ang,1,()=>{ctx.fillStyle=lidCol;ctx.fillRect(-rx*2,-ry*4,rx*4,ry*4);ctx.fillStyle='rgba(50,20,30,.75)';ctx.fillRect(-rx*2,-3,rx*4,4);}); });
}
// swapped mouths: rest, M, S, A, O  +  sad, smile, laugh, flat
function mouth(x,y,s,k=1,gold=0,lip='#8c4038'){ grp(x,y,0,k,()=>{
  const dark='#4a1420', teeth=(p,w,ty)=>clipTo(p,()=>{flat(rect(-w,ty,w*2,12),'#fffbe9');if(gold)flat(rect(w*.18,ty,w*.34,13),'#ffc31f');});
  const line=(pts)=>{ctx.strokeStyle=lip;ctx.lineWidth=6;ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();pts.length==3?(ctx.moveTo(...pts[0]),ctx.quadraticCurveTo(...pts[1],...pts[2])):(ctx.moveTo(...pts[0]),ctx.lineTo(...pts[1]));ctx.stroke();};
  let p; switch(s){
   case 'M': cut(rrect(-22,-5,44,10,5),lip,{shadow:0,edge:0});break;
   case 'S': p=rrect(-29,-11,58,23,10);cut(p,dark,{shadow:.3});teeth(p,40,-12);break;
   case 'A': p=blob([[-31,-15],[0,-20],[31,-15],[25,20],[0,31],[-25,20]]);cut(p,dark,{shadow:.3});clipTo(p,()=>flat(ell(0,29,19,13),'#e0606a'));teeth(p,40,-21);break;
   case 'O': if(gold)cut(ell(0,2,23,27),'#f0665f',{shadow:.3});cut(ell(0,2,15,19),dark,{shadow:.3});break;
   case 'sad': line([[-24,9],[0,-10],[24,9]]);break;
   case 'smile': line([[-26,-6],[0,16],[26,-6]]);break;
   case 'smirk': line([[-24,4],[6,12],[27,-9]]);if(gold)flat(rect(8,-3,9,9),'#ffc31f');break;
   case 'laugh': p=blob([[-36,-14],[0,-9],[36,-14],[22,20],[0,28],[-22,20]]);cut(p,dark,{shadow:.3});clipTo(p,()=>flat(ell(0,26,18,10),'#e0606a'));teeth(p,44,-16);break;
   default: line([[-20,0],[20,0]]); } }); }
const brow=(x,y,w,a,c,h=9)=>grp(x,y,a,1,()=>cut(poly([[-w,-h/2],[w,-h/2-2],[w,h/2],[-w,h/2+1]]),c,{shadow:.4,rough:1}));

// --------------------------------------------------------------- GUY
function guyHead(p){ const {look=0,ly=0,lid=.12,mouth:m='rest',browA=0,browY=0,tilt=0,bags=0}=p, f=look*26, hair='#a9793f', hd='#8d6230';
 grp(0,-322,tilt,1,()=>{
  cut(rect(-32,-34,64,66),'#dfa982',{shadow:.4});
  const hs=[[-98,-130],[-92,-215],[-45,-248],[45,-248],[92,-215],[98,-130],[84,-52],[44,-12],[-44,-12],[-84,-52]];
  cut(blob([[-104,-170],[-98,-250],[-40,-286],[50,-282],[104,-240],[106,-160]]),hd);           // back hair
  cut(ell(-98-f*.15,-122,17,25),'#e5b08a');cut(ell(98-f*.15,-122,17,25),'#e5b08a');
  const H=blob(hs); cut(H,SKIN);
  clipTo(H,()=>{ flat(blob([[-112,-95],[-58+f*.5,-84],[f,-92],[58+f*.5,-84],[112,-95],[100,10],[-100,10]]),'rgba(120,82,56,.26)');  // stubble
    for(let i=0;i<80;i++){const x=(hash(i)-.5)*176,y=-76+hash(i+50)*64;flat(ell(x,y,1.8,1.8),'rgba(92,58,36,.5)',0);} });
  clipTo(H,()=>{
   const ex=36,ey=-134; [-1,1].forEach(s=>{ const x=s*ex+f; if(bags)flat(ell(x,ey+25,23,9),'rgba(95,60,105,.38)'); eye(x,ey,23,25,clamp(look*.9+(p.px||0),-1,1),ly,lid,'#dba57f',-s*browA*.5); brow(x,ey-42+browY,27,-s*browA,hd); });
   mouth(f*1.15,-54,m,1);
   cut(poly([[f*1.35-3,-128],[f*1.35+19*(look<-.2?-1:1),-88],[f*1.35-9,-84]]),'#e3a67e',{shadow:.5}); });
  // messy fringe
  cut(poly([[-106,-176],[-110,-238],[-84,-268],[-92,-296],[-50,-280],[-34,-310],[-4,-286],[28,-312],[40,-284],[82,-292],[80,-264],[112,-236],[106,-178],[86,-212],[62,-190],[44,-218],[16,-186],[-6,-216],[-36,-190],[-54,-214],[-82,-184]]),hair);
 }); }
function guyArm(s,e,h,tee){ const sh=[s*104,-282];
  if(tee){cut(limb([sh,e,h],44,36),SKIN);cut(limb([sh,[lerp(sh[0],e[0],.62),lerp(sh[1],e[1],.62)]],62,64),'#c9cfd8');}
  else {cut(limb([sh,e,h],62,54),'#3f8f4f');}
  cut(ell(h[0],h[1],25,23),SKIN);}
function guy(p={}){ const {tee=0,legs=0,lE=[-150,-165],lH=[-118,-40],rE=[150,-165],rH=[118,-40],broad=1,hop=0}=p;
  ctx.save();ctx.translate(0,-hop);
  if(legs){ [-1,1].forEach(s=>{cut(limb([[s*44,-20],[s*50,150],[s*52,300]],74,60),'#3d5f94');cut(blob([[s*52-34,300],[s*52+34,300],[s*52+44,330],[s*52-44,330]]),'#eee6d6');}); }
  const T=blob([[-62,-328],[-118,-300],[-132,-210],[-126,-60],[-122,18],[122,18],[126,-60],[132,-210],[118,-300],[62,-328]]);
  ctx.save();ctx.scale(broad,1);
  if(!tee) cut(blob([[-88,-318],[-70,-372],[70,-372],[88,-318],[0,-286]]),'#2f7340');
  cut(T,tee?'#dbe0e8':'#46a05a');
  if(tee) cut(blob([[-38,-330],[38,-330],[0,-298]]),'#dfa982',{shadow:0});
  else { cut(poly([[-66,-110],[66,-110],[88,-20],[-88,-20]]),'#3a8a4b',{shadow:.5}); cut(rect(-122,2,244,18),'#3a8a4b',{shadow:.3}); }
  const arms=()=>{guyArm(-1,lE,lH,tee);guyArm(1,rE,rH,tee);}; if(!p.noArms)arms(); ctx.restore();
  guyHead(p);
  if(!tee){ cut(blob([[-84,-326],[-40,-300],[0,-284],[40,-300],[84,-326],[74,-288],[0,-252],[-74,-288]]),'#56b36a');
    [[-26,-205],[24,-198]].forEach(([x,y])=>cut(limb([[x*.8,-268],[x,y]],6),'#f4efe0',{shadow:.5})); }
  ctx.restore(); }
function guyBack(){ cut(blob([[-70,-328],[-275,-306],[-325,-200],[-330,500],[210,500],[205,-180],[150,-300],[70,-328]]),'#46a05a'); cut(blob([[-112,-322],[-80,-370],[80,-370],[112,-322],[0,-200]]),'#3a8a4b');
  cut(ell(-100,-440,16,25),'#e5b08a'); cut(poly([[-98,-350],[-112,-470],[-104,-560],[-70,-600],[-52,-588],[-30,-626],[0,-600],[34,-628],[50,-598],[92,-600],[110,-540],[108,-450],[96,-350],[60,-366],[30,-344],[0,-364],[-34,-342],[-62,-366]]),'#a9793f'); }

// --------------------------------------------------------------- PEOPLE (girl, extras, portraits). bust = neck origin
function head(o){ const {skin=SKIN,hair='#6b3f26',style='bob',look=0,lid=.15,mouth:m='rest',glare=0,tilt=0,px=null,w=1,brows=null,ly=0,lips='#a8484a',lash=0}=o,f=look*44;
 grp(0,0,tilt,1,()=>{
  if(style=='long')cut(blob([[-88,-130],[-60,-212],[60,-212],[88,-130],[100,30],[62,58],[-62,58],[-100,30]]),hair);
  if(style=='bun'){cut(ell(0,-226,40,36),hair);cut(ell(0,-130,84,86),hair);}
  if(style=='bob')cut(blob([[-94,-120],[-62,-204],[62,-204],[94,-120],[98,-20],[50,-4],[-50,-4],[-98,-20]]),hair);
  if(style=='curly')for(let i=0;i<13;i++){const a=2.5+i/12*4.4;cut(ell(Math.cos(a)*78,-118+Math.sin(a)*74,38,36),hair);}
  cut(rect(-21,-26,42,48),skin,{shadow:.3});
  const H=blob([[-70*w,-112],[-58*w,-182],[0,-200],[58*w,-182],[70*w,-112],[52*w,-38],[0,-12],[-52*w,-38]]); cut(H,skin);
  clipTo(H,()=>{ [-1,1].forEach(s=>{const x=s*29+f;eye(x,-112,17,19,px??clamp(look*1.3,-1,1),ly,glare?.4:lid,shade(skin),glare?s*-.32:0);if(lash)flat(poly([[x+s*13,-124],[x+s*26,-133],[x+s*19,-117]]),'#1d1620');
      brow(x,-142+(glare?9:0),19,glare?s*-.38:s*.08,brows||hair,7);});
    cut(poly([[f*1.25-2,-104],[f*1.25+11*(look<0?-1:1),-76],[f*1.25-7,-74]]),shade(skin),{shadow:.3}); mouth(f*1.15,-46,glare?'sad':m,.72,0,lips); });
  const fr={long:[[-82,-96],[-84,-176],[-30,-220],[40,-218],[86,-172],[82,-96],[62,-150],[10,-176],[-52,-148]],bun:[[-74,-128],[-70,-186],[0,-214],[70,-186],[74,-128],[44,-168],[-10,-178],[-46,-166]],
    bob:[[-88,-88],[-84,-176],[-20,-216],[50,-212],[88,-168],[88,-88],[66,-146],[-60,-146]],curly:null,short:[[-76,-124],[-82,-190],[-30,-222],[46,-220],[82,-182],[76,-124],[58,-166],[-56,-166]],
    spiky:[[-76,-124],[-84,-190],[-58,-214],[-46,-240],[-14,-216],[12,-246],[34,-214],[66,-230],[84,-180],[76,-124],[56,-170],[-56,-170]]}[style];
  if(fr)cut((style=='spiky'?poly:blob)(fr),hair); if(style=='curly')[-48,-16,18,50].forEach((x,i)=>cut(ell(x,-184+(i%2)*6,25,21),hair));
  if(style=='bald'){[-1,1].forEach(s=>cut(ell(s*72,-118,15,26),hair));}
  if(o.hat)cut(poly([[-96,-166],[-58,-174],[-50,-232],[50,-232],[58,-174],[96,-166],[90,-152],[-90,-152]]),o.hat);
  if(o.band)cut(poly([[-76,-176],[76,-176],[74,-152],[-74,-152]]),o.band,{shadow:.4});
  if(o.glasses)clipTo(H,()=>{ctx.strokeStyle='#2a2030';ctx.lineWidth=5;[-1,1].forEach(s=>{ctx.beginPath();ctx.arc(s*29+f,-112,24,0,7);ctx.stroke();});});
  if(o.stache)clipTo(H,()=>cut(blob([[f*1.15-36,-52],[f*1.15,-70],[f*1.15+36,-52],[f*1.15,-58]]),hair,{shadow:.4}));
  if(o.ear)[-1,1].forEach(s=>cut(ell(s*70*w,-76,6,9),o.ear,{shadow:.4}));
 }); }
function shade(h){const n=parseInt(h.slice(1),16);return '#'+[16,8,0].map(s=>Math.round(((n>>s)&255)*.86).toString(16).padStart(2,'0')).join('');}
function bust(o){ cut(blob([[-34,2],[-98,26],[-122,110],[-126,330],[126,330],[122,110],[98,26],[34,2]]),o.top||'#d65a4a'); if(o.neck)cut(blob([[-36,0],[36,0],[0,46]]),shade(o.skin||SKIN),{shadow:0});
  if(o.collar)cut(poly([[-46,2],[0,50],[46,2],[62,26],[0,92],[-62,26]]),o.collar); head(o); }
function person(o){ // full standing figure, origin = ground
  const {h=0,top='#d65a4a',pants='#4a4a6a',skin=SKIN,hop=0,step=0}=o; grp(0,-hop,0,1,()=>{
   [-1,1].forEach(s=>{const k=s*step*26;cut(limb([[s*30,-170],[s*32+k*.5,-90],[s*34+k,-14]],44,36),o.bare?skin:pants);cut(blob([[s*34+k-24,-16],[s*34+k+22,-16],[s*34+k+30,4],[s*34+k-28,4]]),'#3a2b2b');});
   if(o.bare)cut(poly([[-62,-200],[62,-200],[66,-120],[4,-120],[0,-150],[-4,-120],[-66,-120]]),pants);
   const T=blob([[-34,-392],[-78,-372],[-84,-280],[-74,-165],[74,-165],[84,-280],[78,-372],[34,-392]]);cut(T,top);
   const aL=o.aL||[[-104,-280],[-88,-200]],aR=o.aR||[[104,-280],[88,-200]];
   if(o.behind)o.behind(); [[-1,aL],[1,aR]].forEach(([s,a])=>{cut(limb([[s*68,-352],...a],40,34),top);cut(ell(...a[a.length-1],17,16),skin);}); if(o.prop)o.prop(aL,aR);
   grp(0,-388,0,1,()=>head(o)); }); }
const GIRL={skin:'#e9b48c',hair:'#5a2c20',style:'long',top:'#f7c92e',lash:1,lips:'#c2413f',ear:'#35a7a0',neck:1};
function bench(){ [-150,150].forEach(x=>{cut(rect(x-9,-10,18,135),'#4a4f5c');}); cut(rect(-205,-128,410,34),'#a8693c');cut(rect(-205,-82,410,34),'#9a5d33');[-170,170].forEach(x=>cut(rect(x-8,-140,16,140),'#4a4f5c',{shadow:.5})); cut(rect(-215,-14,430,28),'#b87544'); }
function girlSit(o={}){ // origin = bench seat
  cut(limb([[-26,0],[-30,30],[-34,128]],32,26),GIRL.skin);cut(limb([[24,0],[28,30],[16,130]],32,26),GIRL.skin); [-36,14].forEach(x=>cut(blob([[x-18,122],[x+18,122],[x+26,140],[x-22,140]]),'#c2413f'));
  cut(blob([[-30,-196],[-62,-180],[-58,-90],[-88,34],[-60,52],[60,52],[88,34],[58,-90],[62,-180],[30,-196]]),GIRL.top); cut(rect(-56,-96,112,15),'#d9a516',{shadow:.3});
  const by=o.bookY??0; grp(0,-198,0,.92,()=>head({...GIRL,...o}));
  [-1,1].forEach(s=>{cut(limb([[s*54,-170],[s*84,-112],[s*44,-84+by]],27,23),GIRL.skin);cut(ell(s*55,-166,24,22),GIRL.top,{shadow:.4});});
  cut(poly([[-60,-122+by],[0,-112+by],[60,-122+by],[60,-52+by],[0,-42+by],[-60,-52+by]]),'#3c6fb5');cut(rect(-3,-113+by,6,70),'#2c548d',{shadow:0}); [-1,1].forEach(s=>cut(ell(s*50,-74+by,13,12),GIRL.skin,{shadow:.4})); }
function dog(o={}){ const {look=-1,glare=0,tail=0}=o,c='#c98a4b',d='#8a552b',f=look*26; // origin ground
  cut(limb([[92,-92],[128,-128],[134+tail*8,-166]],20,12),c);[-62,-30,46,78].forEach(x=>cut(limb([[x,-60],[x,-6]],26,24),d)); cut(blob([[-92,-118],[-40,-128],[60,-124],[104,-100],[98,-48],[-86,-44]]),c);cut(ell(30,-90,34,24),d,{shadow:.2});
  cut(rect(-106,-132,42,18),'#d3343f',{shadow:.5});
  grp(-92,-168,0,1,()=>{ const H=blob([[-58,-20],[-46,-58],[0,-68],[46,-58],[58,-20],[42,34],[0,48],[-42,34]]);cut(H,c);
    clipTo(H,()=>{cut(ell(f,16,31,26),'#f1ddbd',{shadow:.3});[-1,1].forEach(s=>{eye(s*23+f,-22,12,13,clamp(look,-1,1),0,glare?.42:.1,d,glare?s*-.35:0);if(glare)brow(s*23+f,-42,15,s*-.4,d,6);});cut(ell(f*1.3,4,13,9),'#2a1a1a',{shadow:.3});
      ctx.strokeStyle='#4a2a20';ctx.lineWidth=4;ctx.beginPath();ctx.arc(f*1.2,glare?40:18,12,glare?3.6:.4,glare?5.8:2.7);ctx.stroke();});
    [-1,1].forEach(s=>cut(blob([[s*42,-56],[s*72,-40],[s*76,16],[s*54,20]]),d)); }); }
function pigeon(o={}){ const {look=-1,glare=0}=o; [-8,10].forEach(x=>cut(limb([[x,-18],[x,0]],5),'#d98040',{shadow:.3})); cut(blob([[-38,-44],[0,-62],[40,-40],[66,-26],[30,-14],[-26,-16]]),'#8c93a8');cut(ell(10,-38,26,14),'#6f768c',{shadow:.4});cut(ell(-32,-70,20,21),'#5d7f86');
  const e=glare?[-9,9]:[-6];e.forEach(s=>eye(-32+s,-74,7,7,glare?0:-1,0,glare?.35:0,'#45626a',s>0?-.3:.3,.45));cut(glare?poly([[-37,-66],[-27,-66],[-32,-54]]):poly([[-48,-72],[-64,-66],[-48,-62]]),'#e0a040',{shadow:.3}); }

// --------------------------------------------------------------- DEVIL  (~300 tall, origin = feet)
const DRED='#d8322f',DSUIT='#3f7fd0';
function devil(p={}){ const {look=0,ly=0,lid=.36,mouth:m='smirk',tilt=0,lE=[-82,-98],lH=[-66,-62],rE=[82,-98],rH=[66,-62],sq=1,hop=0,tail=0,browUp=14,browA=.22,prop,propBack,frown=0}=p,f=look*17;
 ctx.save();ctx.translate(0,-hop);ctx.scale(2-sq,sq);
  cut(limb([[20,-50],[78,-34],[108,-64],[100+tail*6,-112]],12,8),'#b52422');grp(100+tail*6,-114,.1,1,()=>cut(poly([[0,-34],[20,-2],[0,-9],[-20,-2]]),'#b52422'));
  [-1,1].forEach(s=>{cut(limb([[s*21,-62],[s*23,-12]],30,27),'#3568ad');cut(poly([[s*23-16,-14],[s*23+14,-14],[s*23+(s>0?42:16),2],[s*23-(s<0?42:16),2]]),'#6b3a1e');});
  if(propBack)propBack();
  cut(blob([[-34,-150],[-62,-138],[-60,-84],[-54,-42],[54,-42],[60,-84],[62,-138],[34,-150]]),DSUIT);
  cut(poly([[-22,-150],[22,-150],[0,-66]]),'#ffe9c9',{shadow:.3}); cut(poly([[-12,-146],[12,-146],[9,-128],[25,-76],[0,-54],[-25,-76],[-9,-128]]),'#ff9320',{shadow:.6});
  clipTo(poly([[-9,-128],[9,-128],[25,-76],[0,-54],[-25,-76]]),()=>[-118,-98,-78].forEach(y=>flat(poly([[-30,y+8],[30,y-10],[30,y-3],[-30,y+15]]),'#7c2f9c')));
  [-1,1].forEach(s=>cut(poly([[s*20,-152],[s*48,-142],[s*40,-112],[s*50,-106],[s*16,-62]]),'#5a98e6',{shadow:.6}));
  const arm=(s,e,h)=>{cut(limb([[s*52,-132],e,h],28,26),DSUIT);cut(ell(h[0],h[1],15,14),DRED);};
  arm(-1,lE,lH);arm(1,rE,rH);
  grp(0,-146,tilt,1,()=>{
   [-1,1].forEach(s=>cut(blob([[s*34,-112],[s*58,-118],[s*66,-154],[s*50,-136]]),'#f6d9a0'));
   [-1,1].forEach(s=>cut(poly([[s*62,-84],[s*96,-104],[s*72,-54]]),'#bd2826'));
   const H=blob([[-70,-82],[-56,-120],[0,-130],[56,-120],[70,-82],[56,-32],[22,2],[-22,2],[-56,-32]]);cut(H,DRED);
   clipTo(H,()=>{ [-1,1].forEach(s=>{const x=s*27+f;eye(x,-74,18,19,clamp(look+(p.px||0),-1,1),ly,lid,'#a8211f',frown?s*-.2:0);brow(x,-103-(s>0?browUp:0),21,frown?s*-.3:s>0?-browA:browA*.7,'#1d1420',9);});
     cut(poly([[f*1.3-3,-72],[f*1.3+15*(look<-.2?-1:1),-42],[f*1.3-8,-42]]),'#b92624',{shadow:.4});
     cut(poly([[f*1.2-30,-32],[f*1.2,-39],[f*1.2+30,-32],[f*1.2,-34]]),'#1d1420',{shadow:.2,rough:.6}); });
   cut(poly([[-16+f,-5],[16+f,-5],[f+3,32]]),'#1d1420',{shadow:.6}); mouth(f*1.15,-17,m,.78,1,'#5c0f14');
   cut(poly([[-66,-88],[-62,-122],[-20,-142],[30,-140],[64,-120],[66,-88],[46,-112],[0,-92],[-46,-112]]),'#1d1420',{shadow:.6}); ctx.strokeStyle='rgba(255,255,255,.3)';ctx.lineWidth=4;ctx.beginPath();ctx.moveTo(-36,-124);ctx.quadraticCurveTo(0,-136,36,-124);ctx.stroke();
  });
  if(prop)prop(); ctx.restore(); }

// --------------------------------------------------------------- ANGEL (~300 tall, origin = feet): cardigan, slippers, coffee, wire halo
function angel(p={}){ const {look=0,ly=0,lid=.38,mouth:m='rest',tilt=0,lE=[-72,-96],lH=[-52,-62],rE=[78,-92],rH=[52,-116],hop=0,flap=0,sip=0,steam=0}=p;
 ctx.save();ctx.translate(0,-hop);
  [-1,1].forEach(s=>grp(s*26,-118,s*(-.1-flap*.16),1,()=>{cut(blob([[0,-6],[s*44,-64],[s*98,-76],[s*112,-44],[s*94,-16],[s*84,8],[s*58,20],[s*40,38],[0,24]]),'#fffaf0');[[72,-44],[62,-14],[46,10]].forEach(([x,y])=>cut(limb([[s*26,y*.5],[s*x,y]],7,4),'#e4dccb',{shadow:0}));}));
  [-1,1].forEach(s=>{cut(limb([[s*17,-50],[s*18,-12]],24,22),'#6f6a86');cut(blob([[s*18-22,-16],[s*18+22,-16],[s*18+30,3],[s*18-30,3]]),'#f3a9bd');cut(ell(s*18,-14,9,8),'#fff',{shadow:.3});});
  cut(blob([[-28,-150],[-54,-136],[-56,-84],[-62,-34],[62,-34],[56,-84],[54,-136],[28,-150]]),'#fdf6e6'); [-1,1].forEach(s=>cut(blob([[s*24,-151],[s*56,-136],[s*60,-84],[s*66,-26],[s*24,-26],[s*14,-90]]),'#e88a6c'));
  [-100,-74,-48].forEach(y=>cut(ell(22,y,5,5),'#fff3d6',{shadow:.3}));
  const arm=(s,e,h)=>{cut(limb([[s*47,-130],e,h],28,25),'#d97a5d');cut(ell(h[0],h[1],13,13),'#9c6644');};
  arm(-1,lE,lH);
  grp(0,-140,tilt,1,()=>{ cut(limb([[10,-120],[16,-166]],5),'#8a8f9c',{shadow:.3}); ctx.save();ctx.translate(14,-170);ctx.rotate(.17);ctx.shadowColor='rgba(0,0,0,.35)';ctx.shadowBlur=6;ctx.shadowOffsetY=4;ctx.strokeStyle='#ffd23c';ctx.lineWidth=13;ctx.beginPath();ctx.ellipse(0,0,52,15,0,0,7);ctx.stroke();ctx.restore();
    grp(0,0,0,.66,()=>head({skin:'#9c6644',hair:'#2b1a1e',style:'curly',lash:1,lips:'#b8434f',ear:'#ffd23c',look,ly,lid,mouth:m})); });
  const H=sip?[22,-162]:rH,E=sip?[78,-112]:rE; arm(1,E,H); cut(rect(H[0]-17,H[1]-26,34,36),'#4aa3b8');ctx.strokeStyle='#4aa3b8';ctx.lineWidth=7;ctx.beginPath();ctx.arc(H[0]+20,H[1]-8,10,-1.5,1.5);ctx.stroke();
  if(!sip)[-7,7].forEach((x,i)=>{const o=(steam+i*.5)%1;cut(ell(H[0]+x,H[1]-38-o*26,6*(1-o*.6),9*(1-o*.5)),'rgba(255,255,255,.65)',{shadow:0,tex:0,edge:0});});
 ctx.restore(); }
