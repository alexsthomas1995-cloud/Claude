# px.py id <ID>...  -> downloads broll/px<ID>.mp4 (1080p 'small' rendition)
# px.py q "<query>" [n] -> lists top hits: id dur tags
import sys, os, json, urllib.request, urllib.parse
UA={'User-Agent':'curl/8.5.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA))
K=os.environ['PIXABAY_API_KEY']
def api(**p):
    return json.load(get("https://pixabay.com/api/videos/?"+urllib.parse.urlencode(dict(key=K,**p))))
if sys.argv[1]=='q':
    n=int(sys.argv[3]) if len(sys.argv)>3 else 8
    for h in api(q=sys.argv[2],per_page=max(3,n),safesearch='true')['hits'][:n]: print(h['id'],h['duration'],h['tags'])
else:
    for i in sys.argv[2:]:
        f=f"broll/px{i}.mp4"
        if os.path.exists(f): continue
        h=api(id=i)['hits'][0]; v=h['videos']['small'] if h['videos']['small']['url'] else h['videos']['medium']
        open(f,'wb').write(get(v['url']).read()); print("got",f,h['tags'])
