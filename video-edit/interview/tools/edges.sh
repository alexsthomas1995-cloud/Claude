# edges.sh NN : filler-prompted transcription of 2.5 s at each cut start and end
k=$1; W=$(python3 -c "
import json;s=json.load(open('c${k}a.json'))
print(' '.join(f'{c[0]-0.3:.2f}-{min(c[1],c[0]+2.5):.2f} {max(c[0],c[1]-2.5):.2f}-{c[1]+0.6:.2f}' for c in s['cuts']))")
~/.shorts-skill/bin/python bin/ftx.py a00$k.wav $W 2>/dev/null
