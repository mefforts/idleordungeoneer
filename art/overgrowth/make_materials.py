"""Prepare PBR surface maps from the original hand-directed woodland swatches."""
from PIL import Image,ImageFilter
from pathlib import Path
import numpy as np,sys
src=Image.open(sys.argv[1]).convert('RGB')
dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
a,b=src.width//2,src.height//2
regions={'bark':(2,2,a-3,b-3),'moss':(a+3,2,src.width-2,b-3),'cap':(2,b+3,a-3,src.height-2),'stone':(a+3,b+3,src.width-2,src.height-2)}
for name,box in regions.items():
    img=src.crop(box).resize((512,512),Image.Resampling.LANCZOS)
    v=np.asarray(img,dtype=np.float64)/255
    lum=v@np.array([.28,.57,.15])
    # Neutralized color multiplier preserves the artist's per-vertex species
    # pigment while carrying all the painted grain, crevices and local chroma.
    lo,hi=np.percentile(lum,[5,95]);level=np.clip((lum-lo)/max(.001,hi-lo),0,1)
    gray=.51+.49*level
    chroma=v/(lum[:,:,None]+.12)
    out=np.clip(gray[:,:,None]*(.90+.10*chroma),0,1)
    Image.fromarray(np.uint8(out*255),'RGB').save(dest/(name+'-color.png'))
    # Tangent-space height gradients from the material painting; no baked
    # directional light on the actual character albedo.
    h=np.array(Image.fromarray(np.uint8(level*255)).filter(ImageFilter.GaussianBlur(.60)),dtype=np.float32)/255
    dy,dx=np.gradient(h)
    strength={'bark':7.0,'moss':6.5,'cap':4.4,'stone':5.9}[name]
    n=np.stack([-dx*strength,-dy*strength,np.ones_like(h)],axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(np.uint8((n*.5+.5)*255),'RGB').save(dest/(name+'-normal.png'))

# Pale fungal/root fiber uses the same longitudinal painted source with a much
# gentler surface normal and albedo multiplier.
v=np.asarray(Image.open(dest/'bark-color.png'),dtype=float)/255
Image.fromarray(np.uint8((.82+.18*v)*255),'RGB').save(dest/'fiber-color.png')
n=np.asarray(Image.open(dest/'bark-normal.png'),dtype=float)/255*2-1
n[:,:,:2]*=.26;n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(np.uint8((n*.5+.5)*255),'RGB').save(dest/'fiber-normal.png')
