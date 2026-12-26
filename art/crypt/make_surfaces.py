"""Prepare original painted Crypt floor and architectural material maps.
All derived maps are from the supplied, original source sheet. No external assets."""
from PIL import Image,ImageFilter
import numpy as np
from pathlib import Path
import sys
src=Image.open(sys.argv[1]).convert('RGB');w,h=src.size;out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def periodic(im,axes=(0,1)):
    a=np.asarray(im,dtype=np.float32)/255;H,W=a.shape[:2];b=np.zeros_like(a)
    if 0 in axes:b[0]=a[-1]-a[0];b[-1]=-b[0]
    if 1 in axes:b[:,0]+=a[:,-1]-a[:,0];b[:,-1]+=a[:,0]-a[:,-1]
    kx=2*np.pi*np.arange(W)/W;ky=2*np.pi*np.arange(H)/H
    den=2*np.cos(kx)[None,:]+2*np.cos(ky)[:,None]-4;den[0,0]=1
    f=np.fft.fft2(b,axes=(0,1))/den[:,:,None];f[0,0]=0
    a=np.clip(a-np.fft.ifft2(f,axes=(0,1)).real,0,1)
    for axis in axes:
        t=np.swapaxes(a,0,axis)
        for i in range(14):
            k=.5*(1-i/14)**2;lo=t[i].copy();hi=t[-1-i].copy();t[i]=lo*(1-k)+hi*k;t[-1-i]=hi*(1-k)+lo*k
    return a
def save(a,p,quality=90):
    im=Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5))
    if p.suffix=='.jpg':im.save(p,quality=quality,optimize=True,subsampling=0)
    else:im.save(p,optimize=True)
def normal(lum,strength,alpha=.42,wrap=(0,1)):
    # Blur only the very short wavelength. This preserves original surface
    # seams and fracture lines as shallow, coherent tangent-space relief.
    border=np.pad(np.uint8(lum*255),((6,6),(6,6)),mode='wrap')
    blur=np.asarray(Image.fromarray(border).filter(ImageFilter.GaussianBlur(2.1)),dtype=np.float32)[6:-6,6:-6]/255
    f=lum-blur*alpha
    dx=(np.roll(f,-1,1)-np.roll(f,1,1))*strength;dy=(np.roll(f,-1,0)-np.roll(f,1,0))*strength
    n=np.stack([-dx,dy,np.ones_like(dx)],axis=-1);n/=np.linalg.norm(n,axis=2,keepdims=True);return n*.5+.5
def crop(a,b,c,d,size):
    return src.crop((round(a*w),round(b*h),round(c*w),round(d*h))).resize(size,Image.Resampling.LANCZOS)
# Narrow bronze inlay is mapped crosswise only, with wrapped horizontal brushwork.
swatches={
'crypt-stone':(crop(.002,.002,.498,.498,(640,640)),(0,1),2.6),
'crypt-court':(crop(.502,.002,.998,.498,(640,640)),(0,1),1.6),
'crypt-debris':(crop(.002,.502,.498,.998,(512,512)),(0,1),2.7),
'crypt-trim':(crop(.502,.578,.998,.852,(640,352)),(1,),1.2)
}
for name,(im,axes,strength) in swatches.items():
    a=periodic(im,axes);save(a,out/(name+'.jpg'));g=np.dot(a,[.2126,.7152,.0722])
    save(normal(g,strength,wrap=axes),out/(name+'-normal.jpg'),91)
# Individual stone and marble face grain, not a tile of joints painted onto a
# pillar. The larger-scale masonry seams remain in the actual module sculpture.
stone=periodic(crop(.147,.025,.235,.105,(384,384)))
marble=periodic(crop(.64,.14,.725,.23,(384,384)))
mats=out/'architectural';mats.mkdir(exist_ok=True)
for name,c,p,rough in [
 ('stone',(.29,.34,.39),stone,.82),('stone_dark',(.18,.21,.25),stone,.87),('stone_blue',(.25,.33,.39),stone,.82),
 ('stone_hi',(.49,.51,.52),marble,.72),('stone_mid',(.35,.38,.41),marble,.79)]:
    g=np.dot(p,[.2126,.7152,.0722]);norm=np.clip((g-g.mean())/max(.008,g.std()),-2.6,2.6)
    a=np.array(c)[None,None,:]*(1+norm[:,:,None]*.125);a+=(p-g[:,:,None]-(p-g[:,:,None]).mean((0,1)))*.28
    save(a,mats/(name+'-base.png'));save(normal(g,1.8),mats/(name+'-normal.png'))
    save(np.stack([np.clip(.97+norm*.02,.87,1),np.clip(rough-norm*.035,.4,.98),np.zeros_like(g)],axis=-1),mats/(name+'-orm.png'))
