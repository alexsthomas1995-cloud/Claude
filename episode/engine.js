// Paper-cutout drawing kit. Every shape is cut from textured "construction paper".
let ctx;
const hash = n => { const x = Math.sin(n*127.1+311.7)*43758.5453; return x-Math.floor(x); };
const lerp = (a,b,k) => a+(b-a)*k, clamp = (x,a=0,b=1) => Math.max(a,Math.min(b,x));
const ease = k => { k=clamp(k); return k*k*(3-2*k); };
const back = k => { k=clamp(k); return 1+2.7*Math.pow(k-1,3)+1.7*Math.pow(k-1,2); };
let TEX;
function makeTexture(){
  const c=document.createElement('canvas'); c.width=c.height=512; const x=c.getContext('2d');
  const d=x.createImageData(512,512); let s=7; const r=()=>(s=(s*16807)%2147483647)/2147483647;
  for(let i=0;i<512*512;i++){ const v=r(), w=v>.5; d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=w?255:0; d.data[i*4+3]=Math.abs(v-.5)*(w?36:44); }
  x.putImageData(d,0,0);
  for(let i=0;i<900;i++){ x.strokeStyle=r()>.5?`rgba(255,255,255,${.05+r()*.12})`:`rgba(0,0,0,${.04+r()*.09})`; x.lineWidth=.6+r()*1.2;
    const a=r()*512,b=r()*512,t=r()*6.3,l=5+r()*18; x.beginPath(); x.moveTo(a,b); x.quadraticCurveTo(a+Math.cos(t)*l*.5+r()*5,b+Math.sin(t)*l*.5,a+Math.cos(t)*l,b+Math.sin(t)*l); x.stroke(); }
  TEX=ctx.createPattern(c,'repeat');
}
// ---- shape builders (return point lists)
const ell=(cx,cy,rx,ry=rx)=>{const n=Math.max(14,Math.round((rx+ry)/5));return Array.from({length:n},(_,i)=>[cx+rx*Math.cos(i/n*6.2832),cy+ry*Math.sin(i/n*6.2832)]);};
const poly=p=>{const o=[];p.forEach((a,i)=>{const b=p[(i+1)%p.length],l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.round(l/22));for(let k=0;k<n;k++)o.push([lerp(a[0],b[0],k/n),lerp(a[1],b[1],k/n)]);});return o;};
const rect=(x,y,w,h)=>poly([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]);
const blob=(p,n=6)=>{const o=[],L=p.length;for(let i=0;i<L;i++){const a=p[(i+L-1)%L],b=p[i],c=p[(i+1)%L],d=p[(i+2)%L];for(let k=0;k<n;k++){const t=k/n,t2=t*t,t3=t2*t;o.push([0,1].map(j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t2+(3*b[j]-a[j]-3*c[j]+d[j])*t3)));}}return o;};
const rrect=(x,y,w,h,r)=>{const o=[];[[x+w-r,y+r,-90],[x+w-r,y+h-r,0],[x+r,y+h-r,90],[x+r,y+r,180]].forEach(([a,b,s])=>{for(let k=0;k<=4;k++){const t=(s+k*22.5)*Math.PI/180;o.push([a+r*Math.cos(t),b+r*Math.sin(t)]);}});return poly(o);};
const limb=(pts,w0,w1=w0)=>{ // tapered strip through points
  const L=[],R=[],n=pts.length; pts.forEach((p,i)=>{const a=pts[Math.max(0,i-1)],b=pts[Math.min(n-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,w=lerp(w0,w1,i/(n-1))/2,nx=-(b[1]-a[1])/l*w,ny=(b[0]-a[0])/l*w;L.push([p[0]+nx,p[1]+ny]);R.unshift([p[0]-nx,p[1]-ny]);});
  const s=pts[0],e=pts[n-1],c0=Math.atan2(s[1]-pts[1][1],s[0]-pts[1][0]);const cap=[];for(let k=1;k<5;k++)cap.push([s[0]+Math.cos(c0+1.5708-k*.628)*w0/2,s[1]+Math.sin(c0+1.5708-k*.628)*w0/2]);
  return [...L,...R,...cap.reverse().reverse()];};
function path(p,rough=1.4,seed=1){ ctx.beginPath(); p.forEach((q,i)=>{const x=q[0]+(hash(i*3.1+seed)-.5)*2*rough,y=q[1]+(hash(i*5.7+seed+9)-.5)*2*rough; i?ctx.lineTo(x,y):ctx.moveTo(x,y);}); ctx.closePath(); }
function cut(p,color,o={}){
  const {shadow=1,rough=1.4,tex=1,edge=.2,seed=p.length}=o, m=ctx.getTransform(), s=Math.hypot(m.a,m.b);
  path(p,rough,seed); ctx.save();
  if(shadow){ctx.shadowColor='rgba(20,10,30,.42)';ctx.shadowBlur=7*s*shadow;ctx.shadowOffsetX=3*s*shadow;ctx.shadowOffsetY=5*s*shadow;}
  ctx.fillStyle=color;ctx.fill();ctx.restore();
  if(tex){ctx.fillStyle=TEX;ctx.fill();}
  if(edge){ctx.strokeStyle=`rgba(255,255,255,${edge})`;ctx.lineWidth=1.6;ctx.stroke();}
}
const flat=(p,c,rough=.8)=>{path(p,rough,p.length);ctx.fillStyle=c;ctx.fill();};
const grp=(x,y,r,sx,f,sy=sx)=>{ctx.save();ctx.translate(x,y);ctx.rotate(r);ctx.scale(sx,sy);f();ctx.restore();};
const clipTo=(p,f)=>{ctx.save();path(p,1,p.length);ctx.clip();f();ctx.restore();};
const mirror=p=>[...p,...p.slice().reverse().map(([x,y])=>[-x,y])];
function text(s,x,y,size,fill,o={}){ const {stroke='#17101f',sw=size*.2,align='center',rot=0,shadow=1}=o;
  ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.font=`${size}px Luckiest`;ctx.textAlign=align;ctx.textBaseline='middle';ctx.lineJoin='round';
  if(sw){ctx.save();if(shadow){ctx.shadowColor='rgba(0,0,0,.45)';ctx.shadowBlur=8;ctx.shadowOffsetY=7;}ctx.strokeStyle=stroke;ctx.lineWidth=sw;ctx.strokeText(s,0,size*.06);ctx.restore();}
  ctx.fillStyle=fill;ctx.fillText(s,0,size*.06);ctx.restore(); }
