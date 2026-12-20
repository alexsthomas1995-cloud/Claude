import json,re,subprocess
m=json.load(open('meta.json')); B='/tmp/claude-0/s/462456470915/scratchpad/k1217/'
for n,v in m.items():
    L=[l for l in open(B+f'w{n}/captions.ass') if l.startswith('Dialogue')][1::2]
    lines=[];cur=None
    for l in L:
        p=l.split(',',9); t=re.sub(r'\{[^}]*\}','',p[9]).strip().replace('\\N',' ')
        if 'CONNECTION' in t: continue
        sp='Kel' if p[3] in ('A',) or 'pos(540,960)' in p[9] else 'Guest'
        if sp!=cur: lines.append([sp,[]]); cur=sp
        lines[-1][1].append(t)
    tr='\n'.join(f"{s}: {' '.join(w)}" for s,w in lines)
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',B+f'out/c{n}v1.mp4']).decode())
    mmss=f"0:{int(round(d)):02d}"
    name=f"{v['raw']} cut v1"
    head=f"{name} | {mmss} | Kel street interview 12-17 (raw {v['raw'][-6:-2]}). Q: {v['q']} Music: m2 (calm ambient). Big interviewee captions, questions in big yellow. Story script pass (Alex's scripting playbook). Self-review: two fresh-eyes passes, -14 LUFS."
    cl="\n".join(["CUT LIST",f"Moment: {v['moment']}",f"Hook text: \"{v['q']}\" (Kel's question on screen)"]+[("  "+b if b.startswith(('BUT','THEREFORE')) else b) for b in v['beats']]+[f"Cut: {v['cut']}",f"Est. length: {int(round(d))}s"])
    open(f'{name}.txt','w').write(f"{head}\n\nTRANSCRIPT\n{tr}\n\n{cl}\n\nIG CAPTION\n{v['ig']}\n")
    print(n,mmss,name)
