set -e
S=/tmp/claude-0/s/721306574645/scratchpad; cd $S/pod
ffmpeg -v error -y -i src.mp4 -vn -c:a pcm_f32le a48.wav
python3 -I - <<'PY'
import json, numpy as np, soundfile as sf
FPS=50; keep=json.load(open('edl.json'))['keep']
x,sr=sf.read('a48.wav',dtype='float64')
for a,b in [(225.88,226.14),(2145.59,2145.83)]:   # bleeps (from build.py)
    i,j=int(a*sr),int(b*sr); rms=np.sqrt((x[i:j]**2).mean()); t=np.arange(j-i)/sr; tone=np.sin(2*np.pi*1000*t)*rms*1.2
    f=int(0.005*sr); env=np.ones(j-i); env[:f]=np.linspace(0,1,f); env[-f:]=np.linspace(1,0,f)
    x[i:j]=(tone*env)[:,None]*np.ones((1,x.shape[1]))
out=[]; fd=int(0.008*sr)
for a,b in keep:
    n=round((b-a)*FPS)*sr//FPS; s=x[int(round(a*sr)):int(round(a*sr))+n].copy()
    s[:fd]*=np.linspace(0,1,fd)[:,None]; s[-fd:]*=np.linspace(1,0,fd)[:,None]; out.append(s)
y=np.concatenate(out); sf.write('cut_audio.wav',y,sr,subtype='PCM_24'); print("audio dur",len(y)/sr)
expr='+'.join(f'gte(t,{a-0.001:.3f})*lt(t,{b-0.001:.3f})' for a,b in keep)
open('select.txt','w').write(expr)
PY
# v2 audio fix (podcast/fix/full.sh): skip 1.12 s keyboard clacking, declick, DF3 85/15, EQ/comp, loudnorm -16
ffmpeg -v error -y -ss 1.12 -i cut_audio.wav -ac 1 -af "adeclick=w=55:o=75:t=2,afade=t=in:d=0.03" -c:a pcm_f32le full_dc.wav
$S/dfenv/bin/python df_chunk.py full_dc.wav full_df.wav | tail -1
python3 -I -c "
import soundfile as sf
d,sr=sf.read('full_df.wav'); r,_=sf.read('full_dc.wav'); n=min(len(d),len(r))
sf.write('full_bl.wav',0.85*d[:n]+0.15*r[:n],sr,subtype='FLOAT')"
ffmpeg -v error -y -i full_bl.wav -af "highpass=f=80,equalizer=f=300:t=o:w=1.2:g=-4,equalizer=f=4200:t=o:w=1.5:g=3,highshelf=f=10000:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:knee=6,loudnorm=I=-16:TP=-1.5:LRA=8,pan=stereo|c0=c0|c1=c0" -ar 48000 -c:a pcm_s24le full_master.wav
python3 -I - <<'PY'
import subprocess,re
o=subprocess.run("ffmpeg -hide_banner -i full_master.wav -af ebur128 -f null - 2>&1",shell=True,capture_output=True,text=True).stdout
I=float(re.findall(r"I:\s+(-?[0-9.]+) LUFS",o)[-1]); g=-16-I
subprocess.run(f"ffmpeg -v error -y -i full_master.wav -af volume={g:.2f}dB -c:a pcm_s24le full_master16.wav && mv full_master16.wav full_master.wav",shell=True,check=True)
print("loudness trim dB",round(g,2))
PY
ffmpeg -hide_banner -i full_master.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
# video: EDL select, skip same 1.12 s, 9:16 -> 16:9 crop on head+mic, 1080p50
nice -n 5 ffmpeg -v error -y -i src.mp4 -i full_master.wav -filter_complex "[0:v]select='$(cat select.txt)',setpts=N/50/TB,trim=start=1.12,setpts=PTS-STARTPTS,crop=1080:608:0:380,scale=1920:1080:flags=lanczos,format=yuv420p[v]" -map "[v]" -map 1:a -r 50 -c:v libx264 -preset medium -crf 18 -threads 3 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart $S/deliver/podcast/Alex_podcast_1_16x9_v2_1080p.mp4
ffprobe -v error -show_entries format=duration:stream=codec_type,duration -of compact $S/deliver/podcast/Alex_podcast_1_16x9_v2_1080p.mp4
echo POD-DONE
