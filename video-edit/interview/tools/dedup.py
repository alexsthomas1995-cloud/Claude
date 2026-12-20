import json,sys
s=json.load(open(sys.argv[1])); c=s['cuts']
i=0
while i<len(c):
    caps=c[i][3] if len(c[i])>3 else None
    j=i
    while j+1<len(c) and len(c[j+1])>3 and c[j+1][3] is caps or (j+1<len(c) and len(c[j+1])>3 and c[j+1][3]==caps and caps): j+=1
    if caps and j>i:
        grp=c[i:j+1]
        for g in grp: g[3]=[]
        for e in caps:
            t=e[1]; k=next((g for g in grp if t<g[1]), grp[-1])
            if t<k[0]: e=[e[0],k[0]+0.02]
            k[3].append(e)
        for g in grp:
            if not g[3]: g[3]=None
    i=j+1
json.dump(s,open(sys.argv[1],'w'),indent=1)
for x in c: print(x[:2],x[3] if len(x)>3 else '')
