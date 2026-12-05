import sys, numpy as np, warnings; warnings.filterwarnings("ignore")
import colour
kind, gain, sat, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
N=33; g=np.linspace(0,1,N)
B,G,R=np.meshgrid(g,g,g,indexing='ij')   # .cube order: R fastest
rgb=np.stack([R,G,B],-1).reshape(-1,3)
code=(rgb*876+64)/1023.0                 # legal-range RGB -> 10-bit full code
if kind=='slog3':
    lin=colour.models.log_decoding_SLog3(code); src='S-Gamut3.Cine'
else:
    lin=colour.models.log_decoding_FLog2(code); src='F-Gamut'
lin=colour.RGB_to_RGB(lin, colour.RGB_COLOURSPACES[src], colour.RGB_COLOURSPACES['ITU-R BT.709'])
x=np.clip(lin*gain,0,None)
y=np.clip(x*(2.51*x+0.03)/(x*(2.43*x+0.59)+0.14),0,1)     # filmic tone curve (display-linear)
L=(0.2126*y[:,0]+0.7152*y[:,1]+0.0722*y[:,2])[:,None]
y=np.clip(L+(y-L)*sat,0,1)
v=y**(1/2.4)
with open(out,'w') as f:
    f.write(f'LUT_3D_SIZE {N}\n')
    for r in v: f.write(f'{r[0]:.6f} {r[1]:.6f} {r[2]:.6f}\n')
