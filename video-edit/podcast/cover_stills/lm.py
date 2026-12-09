import subprocess, numpy as np, json, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
opt=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task'),output_face_blendshapes=True,num_faces=2,running_mode=vision.RunningMode.IMAGE)
det=vision.FaceLandmarker.create_from_options(opt)
W,H=540,960; FPS=2
p=subprocess.Popen(f"ffmpeg -v error -i ../pod/src.mp4 -vf fps={FPS},scale={W}:{H} -f rawvideo -pix_fmt rgb24 -",shell=True,stdout=subprocess.PIPE)
out=[]; i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    img=np.frombuffer(b,np.uint8).reshape(H,W,3)
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=img))
    if len(r.face_blendshapes)==1:
        s={c.category_name:round(c.score,3) for c in r.face_blendshapes[0]}
        lm=r.face_landmarks[0]; xs=[q.x for q in lm]; ys=[q.y for q in lm]
        out.append(dict(t=i/FPS,smile=(s['mouthSmileLeft']+s['mouthSmileRight'])/2,jaw=s['jawOpen'],blink=(s['eyeBlinkLeft']+s['eyeBlinkRight'])/2,
          look=max(s['eyeLookDownLeft'],s['eyeLookDownRight'],s['eyeLookUpLeft'],s['eyeLookOutLeft'],s['eyeLookOutRight'],s['eyeLookInLeft'],s['eyeLookInRight']),
          box=[min(xs)*1080,min(ys)*1920,(max(xs)-min(xs))*1080,(max(ys)-min(ys))*1920],faces=1))
    elif len(r.face_blendshapes)>1: out.append(dict(t=i/FPS,faces=len(r.face_blendshapes)))
    i+=1
    if i%600==0: print(i/FPS,flush=True)
json.dump(out,open('lm.json','w')); print('done',len(out))
