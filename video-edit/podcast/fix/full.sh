set -e
S=/tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad; P=$S/pod/fix; cd $P
ffmpeg -v error -y -ss 1.12 -i ../cut_audio.wav -ac 1 -af "adeclick=w=55:o=75:t=2,afade=t=in:d=0.03" -c:a pcm_f32le full_dc.wav
$S/dfenv/bin/python $S/df_chunk.py full_dc.wav full_df.wav | tail -1
python3 -I -c "
import soundfile as sf
d,sr=sf.read('full_df.wav'); r,_=sf.read('full_dc.wav'); n=min(len(d),len(r))
sf.write('full_bl.wav',0.85*d[:n]+0.15*r[:n],sr,subtype='FLOAT')"
ffmpeg -v error -y -i full_bl.wav -af "highpass=f=80,equalizer=f=300:t=o:w=1.2:g=-4,equalizer=f=4200:t=o:w=1.5:g=3,highshelf=f=10000:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:knee=6,loudnorm=I=-16:TP=-1.5:LRA=8,pan=stereo|c0=c0|c1=c0" -ar 48000 -c:a pcm_s24le full_master.wav
ffmpeg -hide_banner -i full_master.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
ffmpeg -v error -y -ss 1.12 -i $S/deliver/podcast/Alex_podcast_1_cut_16x9.mp4 -i full_master.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart $S/deliver/podcast/Alex_podcast_1_cut_16x9_v2.mp4
ffmpeg -v error -y -i $S/deliver/podcast/Alex_podcast_1_cut_16x9_v2.mp4 -vf scale=1280:720 -c:v libx264 -preset fast -crf 24 -c:a aac -b:a 160k -movflags +faststart $S/deliver/podcast/Alex_podcast_1_cut_16x9_v2_review720.mp4
ls -la $S/deliver/podcast/
echo FULL-DONE
