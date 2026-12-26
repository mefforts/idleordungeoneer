"""Prepare original painted Fractured Firmament floor and celestial surface material maps.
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
# Four periodic ground swatches: fractured slate, observatory paving, crystal
# talus, and subdued silver inlays. All use the same coherent tangent relief.
swatches={
 'rift-slate':(crop(.002,.002,.498,.498,(640,640)),2.8),
 'rift-observatory':(crop(.502,.002,.998,.498,(640,640)),2.2),
 'rift-shards':(crop(.002,.502,.498,.998,(512,512)),3.2),
 'rift-inlay':(crop(.502,.502,.998,.998,(640,640)),1.5)
}
for name,(im,strength) in swatches.items():
 a=periodic(im);save(a,out/(name+'.jpg'));g=np.dot(a,[.2126,.7152,.0722]);save(normal(g,strength),out/(name+'-normal.jpg'),91)
# Use selected continuous grain regions on physical sculpted plates and bricks.
# Masonry seams and plate rims are modeled, not duplicated in their grain map.
grain=Image.open(sys.argv[3]).convert('RGB') if len(sys.argv)>3 else src
gw,gh=grain.size
def graincrop(a,b,c,d):return periodic(grain.crop((round(a*gw),round(b*gh),round(c*gw),round(d*gh))).resize((384,384),Image.Resampling.LANCZOS))
stone=graincrop(.002,.002,.498,.498)
moon=graincrop(.502,.002,.998,.498)
silver=graincrop(.002,.502,.498,.998)
quartz=graincrop(.502,.502,.998,.998)
mats=out/'materials';mats.mkdir(exist_ok=True)
for name,c,source,rough,met,strength,chroma in [
 ('slate',(.104,.128,.172),stone,.83,.02,1.9,.30),
 ('slate_edge',(.20,.227,.285),stone,.68,.015,1.55,.30),
 ('moonstone',(.307,.322,.385),moon,.84,.04,2.6,.38),
 ('moon_shadow',(.198,.213,.276),moon,.90,.01,2.35,.30),
 ('silver',(.49,.475,.436),silver,.37,.65,1.45,.40),
 ('aged_silver',(.31,.296,.278),silver,.48,.66,1.63,.48),
 ('crystal',(.154,.205,.30),quartz,.26,.20,1.12,.95),
 ('violet',(.188,.168,.277),quartz,.30,.19,1.32,.85),
 ('aqua',(.168,.27,.332),quartz,.25,.16,1.02,.90),
 ('crystal_dark',(.10,.139,.22),quartz,.42,.17,1.40,.70),
 ('crystal_edge',(.246,.297,.379),quartz,.35,.14,.92,.67),
 ('cloth',(.21,.16,.29),moon,.93,0,1.2,.20)
]:
 g=np.dot(source,[.2126,.7152,.0722]);h=np.clip((g-g.mean())/max(.008,g.std()),-2.7,2.7)
 a=np.array(c)[None,None,:]*(1+h[:,:,None]*.23);a+=(source-g[:,:,None]-(source-g[:,:,None]).mean((0,1)))*chroma
 save(a,mats/(name+'-base.png'));save(normal(g,strength),mats/(name+'-normal.png'))
 save(np.stack([np.clip(.94+h*.028,.80,1),np.clip(rough-h*.055,.18,.99),np.full_like(g,met)],axis=-1),mats/(name+'-orm.png'))
