// node scripts/05_render.mjs              -> full render to output/devil-ep1.mp4
// node scripts/05_render.mjs stills 0,1.9 -> output/stills/*.jpg
import {createRequire} from 'module';import fs from 'fs';import path from 'path';import {execFileSync} from 'child_process';import {fileURLToPath} from 'url';
const {chromium}=createRequire('/opt/node22/lib/node_modules/')('playwright');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),stills=process.argv[2]==='stills',FPS=30;
const open=async()=>{const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+root+'/episode/index.html');await p.evaluate(()=>window.ready);return [b,p];};
const shot=(p,t)=>p.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',.95).slice(23);},t);
const dir=root+(stills?'/output/stills':'/output/frames');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
const [b0,p0]=await open();const end=await p0.evaluate(()=>TL.end);await b0.close();
const jobs=stills?process.argv[3].split(',').map(t=>[+t,`${(+t).toFixed(2).padStart(5,'0')}.jpg`]):Array.from({length:Math.round(end*FPS)},(_,i)=>[i/FPS,String(i).padStart(4,'0')+'.jpg']);
let n=0;await Promise.all([0,1,2,3].map(async()=>{const [b,p]=await open();while(n<jobs.length){const [t,f]=jobs[n++];fs.writeFileSync(`${dir}/${f}`,Buffer.from(await shot(p,t),'base64'));}await b.close();}));
if(!stills){execFileSync('ffmpeg',['-v','error','-y','-framerate','30','-i',dir+'/%04d.jpg','-i',root+'/output/mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-shortest','-movflags','+faststart',root+'/output/devil-ep1.mp4'],{stdio:'inherit'});fs.rmSync(dir,{recursive:true});}
