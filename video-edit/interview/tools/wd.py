import json,sys
d=json.load(open(sys.argv[1])); a,b=map(float,sys.argv[2].split('-'))
print(' '.join(f"{w['w'].strip()}@{w['a']:.2f}" for s in d for w in s['w'] if a<=w['a']<=b))
