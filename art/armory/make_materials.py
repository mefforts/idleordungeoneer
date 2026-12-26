"""Build packed physical material maps from the original painted surface sheet."""
import numpy as np
from PIL import Image, ImageFilter
from pathlib import Path
import sys
source=Image.open(sys.argv[1]).convert('RGB')
out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
w,h=source.size
def tile(col,row):
    a=np.asarray(source.crop((col*w//2+3,row*h//2+3,(col+1)*w//2-3,(row+1)*h//2-3)).resize((512,512),Image.Resampling.LANCZOS),dtype=np.float32)/255
    # Correct low-frequency edge disagreement without mirror repetition.
    b=np.zeros_like(a);b[0]=a[-1]-a[0];b[-1]=-b[0]
    b[:,0]+=a[:,-1]-a[:,0];b[:,-1]+=a[:,0]-a[:,-1]
    k=2*np.pi*np.arange(512)/512;d=2*np.cos(k[:,None])+2*np.cos(k[None,:])-4;d[0,0]=1
    f=np.fft.fft2(b,axes=(0,1))/d[:,:,None];f[0,0]=0
    a=np.clip(a-np.fft.ifft2(f,axes=(0,1)).real,0,1)
    for axis in [0,1]:
        t=np.swapaxes(a,axis,0)
        for i in range(12):
            u=.5*(1-i/12)**2;lo=t[i].copy();hi=t[-1-i].copy()
            t[i]=(1-u)*lo+u*hi;t[-1-i]=(1-u)*hi+u*lo
    return a
panels=[tile(0,0),tile(1,0),tile(0,1),tile(1,1)]
# Colors are distinct from lighting baked into the reference; strengths set by
# surface class. Cloth is completely dielectric, worn alloys are metallic.
materials={
'Cloth':(0,(.24,.27,.32),.25,.90,0,.75),
'Wine':(0,(.36,.13,.15),.24,.91,0,.72),
'Wine_cloak':(0,(.34,.115,.135),.21,.91,0,.52),
'Icecloth':(0,(.23,.29,.35),.25,.89,0,.72),
'Iron':(1,(.32,.37,.42),.20,.47,.78,.38),
'Blackiron':(1,(.17,.20,.24),.24,.51,.76,.43),
'Silver':(1,(.65,.67,.67),.15,.40,.82,.27),
'Brass':(2,(.58,.44,.28),.19,.46,.78,.36),
'Leather':(3,(.28,.19,.16),.22,.79,0,.50),
'Darkleather':(3,(.17,.15,.17),.24,.82,0,.50),
}
def save(a,path):Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5)).save(path,optimize=True)
for name,(p,color,contrast,rough,metal,relief) in materials.items():
    a=panels[p];luma=np.dot(a,[.2126,.7152,.0722]);g=np.clip((luma-np.mean(luma))/max(np.std(luma),.01),-2.6,2.6)
    # Keep the original brush and fiber variation, while retaining readable
    # faction palette and avoiding strong pre-baked highlights on metal.
    rgb=np.array(color)[None,None,:]*(1+contrast*g[:,:,None]*.52)
    chroma=(a-luma[:,:,None])-(a-luma[:,:,None]).mean(axis=(0,1))
    rgb+=chroma*.13
    save(rgb,out/(name.lower()+'-base.png'))
    rr=np.clip(rough-g*.036,.18,.98);oc=np.clip(.985+g*.018,.88,1)
    save(np.stack([oc,rr,np.full_like(rr,metal)],axis=-1),out/(name.lower()+'-orm.png'))
    blur=np.asarray(Image.fromarray(np.uint8(luma*255)).filter(ImageFilter.GaussianBlur(3)),dtype=np.float32)/255
    depth=(luma-blur*.48)*relief
    dx=(np.roll(depth,-1,1)-np.roll(depth,1,1))*2.4;dy=(np.roll(depth,-1,0)-np.roll(depth,1,0))*2.4
    n=np.stack([-dx,dy,np.ones_like(dx)],axis=-1);n/=np.linalg.norm(n,axis=2,keepdims=True)
    save(n*.5+.5,out/(name.lower()+'-normal.png'))
