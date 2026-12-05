G=$1
ffmpeg -v error -y -i dialog_stem.wav -af "volume=12dB,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:knee=6:makeup=1,acompressor=threshold=-10dB:ratio=4:attack=3:release=80:knee=4,volume=${G}dB,aresample=192000,alimiter=limit=0.70:attack=2:release=60:level=false:asc=1,aresample=48000,pan=stereo|c0=c0|c1=c0" -c:a pcm_s24le master.wav
ffmpeg -hide_banner -i master.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2 | tr -s ' ' | tr '\n' ' '; echo
