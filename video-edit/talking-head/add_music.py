# add_music.py <video.mp4> <voice.wav> <track.mp3> <out.mp4> [start_offset_s]
# Music bed under the RØDE voice: evened out, bed ≈ -34 LUFS = ~20 LU under the -14 LUFS voice, ducked further while speaking,
# looped with a crossfade if the video is longer than the track. Video stream is copied (no re-render).
import sys, subprocess, json
vid, voice, track, out = sys.argv[1:5]; off = float(sys.argv[5]) if len(sys.argv) > 5 else 4.0
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vid],capture_output=True,text=True).stdout)
tl = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",track],capture_output=True,text=True).stdout)
loops = 1 if dur + off < tl - 1 else 2
src = f"[1:a]atrim={off}:{tl-2},asetpts=PTS-STARTPTS[t0];[1:a]atrim=2:{tl-2},asetpts=PTS-STARTPTS[t1];[t0][t1]acrossfade=d=3[mus0]" if loops == 2 \
      else f"[1:a]atrim={off},asetpts=PTS-STARTPTS[mus0]"
fc = (f"{src};[mus0]aresample=48000,aformat=channel_layouts=stereo,acompressor=threshold=-28dB:ratio=3:attack=200:release=1000,"
      f"loudnorm=I=-30:TP=-9:LRA=5,aresample=48000,atrim=0:{dur:.3f},afade=t=in:d=0.3,afade=t=out:st={dur-1.5:.3f}:d=1.5[mus];"
      f"[0:a]aformat=channel_layouts=stereo,asplit[v1][v2];"
      f"[mus][v2]sidechaincompress=threshold=0.08:ratio=2.5:attack=60:release=600:makeup=1[duck];"
      f"[v1][duck]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=false[a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",voice,"-i",track,"-i",vid,"-filter_complex",fc,
                "-map","2:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],check=True)
print("music", track, "->", out)
# cut gate: the mix keeps the gated voice and picture, so register it if the input passed (upload refuses it otherwise)
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); import cutgate
cutgate.derive(vid, out)
