"""Original hand-defined oak leaf PBR pigments.
A single leaf UV carries a tapered midrib, five asymmetric primary veins
and fine vascular branching. The leaf's own actual geometry and native
per-blade pigments supply all silhouettes and canopy coloration.
"""
from pathlib import Path
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parent/'materials';out.mkdir(exist_ok=True)
S=512;y,x=np.mgrid[0:S,0:S]/(S-1);v=1-y;u=x-.5
q=np.abs(u)*2;w=(.011*(1-v)**.65+.002)
mid=np.exp(-(u/w)**2)*np.sin(np.pi*np.clip(v,.001,.999))**.38
primary=np.zeros_like(x);secondary=np.zeros_like(x)
for i,t in enumerate((.15,.31,.47,.62,.76)):
 for sign in (-1,1):
  local=np.clip(sign*u*2,0,1);mask=(sign*u>=0)
  rise=.22*local+.065*local*local
  vv=t+rise+.012*np.sin(local*np.pi+i+sign)
  f=np.exp(-((v-vv)/(.007-.003*local))**2)*(1-.70*local)*mask
  f*=np.sin(np.pi*np.clip((local+.08)/1.15,0,1))**.36
  primary=np.maximum(primary,f)
  for j in (.28,.53,.76):
   local2=np.clip((local-j)/(.91-j),0,1)
   attached=t+.22*j+.065*j*j+.012*np.sin(j*np.pi+i+sign)
   path=attached+.11*local2+.05*local2**2
   r=np.exp(-((v-path)/.0032)**2)*(1-local2)*mask*(local>=j)*(local<.94)
   secondary=np.maximum(secondary,r)
# Imperceptible cell grain and broad soft pigment transitions, never
# photographic-looking rock/moss blobs or arbitrary repeating noise.
cells=(np.sin(55*v+34*u)*np.sin(49*v-38*u)+.35*np.sin(111*v+51*u))/1.35
old=.90+.035*np.sin(np.pi*v)-.038*q**1.7+.015*cells
albedo=np.clip(old+.085*mid+.047*primary+.021*secondary,.75,1.)
rgb=np.stack((albedo*.985,albedo,albedo*.968),axis=2)
height=.40+.108*mid+.042*primary+.014*secondary+.007*cells-.055*q*q
dy,dx=np.gradient(height)
nx=-dx*7.2;ny=dy*7.2;nz=np.ones_like(nx);mag=np.sqrt(nx*nx+ny*ny+nz*nz)
norm=np.stack((nx/mag*.5+.5,ny/mag*.5+.5,nz/mag*.5+.5),axis=2)
Image.fromarray(np.uint8(np.clip(rgb,0,1)*255),'RGB').save(out/'oak-leaf-color.png')
Image.fromarray(np.uint8(np.clip(norm,0,1)*255),'RGB').save(out/'oak-leaf-normal.png')
