"""Original restrained material microstructure for the native Firmament
creatures. Neutral albedo multiplies sculpted pigment; tangent microrelief
is intentionally subtle at mobile combat scale. Only authored local maps."""
from pathlib import Path
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parents[1]/'materials';out.mkdir(parents=True,exist_ok=True)
n=384;y,x=np.mgrid[:n,:n]/n
rng=np.random.default_rng(43032)
def wave(a,b,p=0):return np.sin(2*np.pi*(a*x+b*y)+p)
def fnoise(seed,scales):
 g=np.random.default_rng(seed);v=np.zeros((n,n))
 for f,k in scales:
  for j in range(8):
   a=int(g.integers(-f,f+1));b=int(g.integers(-f,f+1))
   if a==b==0:b=1
   v+=k*wave(a,b,g.uniform(0,6.28))/8
 return v
grain=fnoise(42,[(3,.7),(9,.6),(24,.5),(48,.24)])
detail=fnoise(245,[(16,.7),(36,.5),(67,.24)])
def maps(name,h,albedo,tint=(1,1,1),scale=.55):
 rgb=np.clip(np.stack([albedo*q for q in tint],-1),0,255).astype('uint8')
 Image.fromarray(rgb).save(out/(name+'-color.png'),optimize=True)
 dx=(np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*scale
 dy=(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*scale
 a=np.stack([-dx,dy,np.ones_like(h)],-1);a/=np.linalg.norm(a,axis=-1,keepdims=True)
 Image.fromarray(np.clip((a*.5+.5)*255,0,255).astype('uint8')).save(out/(name+'-normal.png'),optimize=True)
# Anatomical longitudinal strain and quiet capillary grain, not uniform noise.
skin=.52*grain+.18*detail+.17*np.sin(2*np.pi*(x*21+.16*wave(2,3)+.04*wave(5,7)))
maps('living-skin',skin,239+18*grain+8*detail,(.99,1,1),.36)
# Hardened sculpted chitin has a hand-oriented repeating fine edge and
# minor interruptions. Bright edges derive from physical geometry, not baked shine.
ridge=(.5+.5*np.cos(2*np.pi*(x*29+.14*wave(3,2)+.03*wave(5,7))))**8
chitin=.60*grain+.18*detail+.23*ridge
maps('astral-chitin',chitin,239+19*grain+4*detail-6*ridge,(.995,1,1),.48)
silk=(.5+.5*wave(58,2))*(.5+.5*wave(-2,53))
maps('star-silk',.26*grain+.12*detail+.17*silk,239+12*grain+7*silk,(1,.995,1),.45)
# Worn moonstone intentionally reads as porcelain, with microscopic
# crystalline irregularity, not decorative cracks covering the face.
maps('moonstone',.20*grain+.15*detail,247+10*grain+5*detail,(1,1,.995),.24)
layer=.5+.5*np.sin(2*np.pi*(x*9+y*13+.08*wave(4,3)))
maps('opal-crystal',.11*grain+.10*detail+.06*layer,240+15*grain+8*layer,(.99,1,1),.19)
maps('celestial-alloy',.29*grain+.16*detail+.10*ridge,239+14*grain+4*detail,(1,1,1),.32)
