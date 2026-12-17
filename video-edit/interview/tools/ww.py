# ww.py t.json a b : words with times in [a,b]
import json,sys
w=[x for s in json.load(open(sys.argv[1])) for x in s['w']]
a,b=float(sys.argv[2]),float(sys.argv[3])
print(' '.join(f"{x['w'].strip()}[{x['a']:.2f}-{x['b']:.2f}]" for x in w if a<=x['a']<=b))
