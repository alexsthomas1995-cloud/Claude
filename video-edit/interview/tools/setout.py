import json,sys
# setout.py spec old_out=new_out[f] ...  (f = add 40 ms fade-out)
s=json.load(open(sys.argv[1]))
for a in sys.argv[2:]:
    o,n=a.split('='); f=n.endswith('f'); n=float(n.rstrip('f')); o=float(o)
    hit=[c for c in s['cuts'] if abs(c[1]-o)<0.005]; assert len(hit)==1,a
    c=hit[0]; c[1]=n
    if f:
        while len(c)<4: c.append(None)
        if len(c)<5: c.append([0.008,0.04])
json.dump(s,open(sys.argv[1],'w'),indent=1)
