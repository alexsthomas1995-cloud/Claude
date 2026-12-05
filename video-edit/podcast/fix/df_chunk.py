import sys, torch, soundfile as sf, numpy as np
from df.enhance import init_df, enhance
from safetensors.torch import load_file
model, state, _ = init_df('/tmp/claude-0/s/721306574645/scratchpad/dfmodel', log_level='ERROR')
r = model.load_state_dict(load_file('/tmp/claude-0/s/721306574645/scratchpad/dfmodel/model.safetensors'), strict=True); model.eval()
print('weights', r, flush=True)
x, sr = sf.read(sys.argv[1], dtype="float32"); assert sr==state.sr()
C=60*sr; O=sr  # 60 s chunks, 1 s overlap
out=np.zeros(len(x),dtype=np.float32); w=np.zeros(len(x),dtype=np.float32)
pos=0
while pos<len(x):
    a=max(0,pos-O); b=min(len(x),pos+C+O)
    y=enhance(model,state,torch.from_numpy(x[a:b][None].copy()))[0].numpy()
    win=np.ones(b-a,dtype=np.float32)
    if a>0: win[:2*O if b-a>2*O else b-a]=np.linspace(0,1,min(2*O,b-a))
    if b<len(x): win[-2*O:]=np.minimum(win[-2*O:],np.linspace(1,0,2*O))
    out[a:b]+=y[:b-a]*win; w[a:b]+=win
    pos+=C; print(round(pos/sr/60,1),'min',flush=True)
sf.write(sys.argv[2], out/np.maximum(w,1e-6), sr, subtype="FLOAT")
print("ok")
