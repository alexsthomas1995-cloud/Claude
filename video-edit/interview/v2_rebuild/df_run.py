import sys, torch, soundfile as sf, numpy as np
from df.enhance import init_df, enhance
from df.io import resample
model, state, _ = init_df("/tmp/claude-0/s/721306574645/scratchpad/dfmodel", log_level="ERROR")
x, sr = sf.read(sys.argv[1], dtype="float32", always_2d=True)
t = torch.from_numpy(x.T.copy())
if sr != state.sr(): t = resample(t, sr, state.sr())
y = enhance(model, state, t)
sf.write(sys.argv[2], y.T.numpy(), state.sr(), subtype="FLOAT")
print("ok", state.sr())
