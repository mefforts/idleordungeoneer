"""Prepare original material source atlas for native Blender + game PBR use.
The source is retained untouched. Output is neutral tint multiplier and a
restrained tangent-space relief map, periodic at the UV wrap boundaries."""
from PIL import Image
import numpy as np
from pathlib import Path
import sys
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
im=Image.open(src).convert('RGB');w,h=im.size
for name,pos,target,contrast,relief in [
 ('coal',(0,0),.89,.57,1.9),('obsidian',(1,0),.91,.49,1.25),('ceramic',(0,1),.93,.68,1.00),('leather',(1,1),.89,.51,.80)]:
 x,y=pos;box=(x*w//2+3,y*h//2+3,(x+1)*w//2-3,(y+1)*h//2-3)
 A=np.asarray(im.crop(box).resize((512,512),Image.Resampling.LANCZOS)).astype(np.float32)/255
 # Seam-free blend: the exterior columns/rows share a common edge value
 # and ease gradually to the original quadrant. The source's actual internal
 # artist texture remains the dominant coverage.
 n=512;d=34
 for axis in (0,1):
  Q=np.swapaxes(A,0,axis)
  for i in range(d):
   a,b=Q[i].copy(),Q[-1-i].copy();q=.5*(1-i/(d-1))**2
   Q[i]=a*(1-q)+b*q;Q[-1-i]=b*(1-q)+a*q
  A=np.swapaxes(Q,0,axis)
 lumin=A@np.array([.2126,.7152,.0722],dtype=np.float32)
 L=lumin-lumin.mean();color=np.clip(target+L[...,None]*contrast+(A-lumin[...,None])*.20,.59,.985)
 # A slightly lowered coherent relief height from the original texture,
 # not a photographic illumination map baked into the surface.
 H=L.astype(np.float32);gx=(np.roll(H,-1,axis=1)-np.roll(H,1,axis=1))*relief
 gy=(np.roll(H,-1,axis=0)-np.roll(H,1,axis=0))*relief
 N=np.stack([-gx,gy,np.ones_like(gx)],axis=-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
 Image.fromarray(np.uint8(np.clip(color,0,1)*255+.5),'RGB').save(out/(name+'-color.png'),optimize=True)
 Image.fromarray(np.uint8((N*.5+.5)*255+.5),'RGB').save(out/(name+'-normal.png'),optimize=True)
 print(name,box,round(float(lumin.mean()),4),'color+normal 512²')
