# qa.py <take...>: one strip per take: hook frame + mid-frame of each b-roll -> ../qa_<take>.png
import sys,subprocess,re,json
from PIL import Image
for t in sys.argv[1:]:
    out=json.load(open(f'cfg{t}.json'))['out']
    br=eval(re.search(r"broll (\[.*\])",open(f'r{t}.log').read()).group(1))
    ts=[1.0]+[b[0]+b[2]/2 for b in br]; im=Image.new('RGB',(150*len(ts),267))
    for i,x in enumerate(ts):
        subprocess.run(f"ffmpeg -v error -y -ss {x} -i {out} -frames:v 1 -vf scale=150:267 ../q.png",shell=True,stdin=subprocess.DEVNULL); im.paste(Image.open('../q.png'),(i*150,0))
    im.save(f'../qa_{t}.png'); print(t,len(br),'broll')
