"""Prepare original painted Embervault floor and forged surface material maps.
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
# Four periodic ground swatches: soot-darkened basalt, warm brick, clinker
# fragments and hammered plate. All use the same coherent tangent relief.
swatches={
 'foundry-basalt':(crop(.002,.002,.498,.498,(640,640)),2.8),
 'foundry-brick':(crop(.502,.002,.998,.498,(640,640)),2.2),
 'foundry-slag':(crop(.002,.502,.498,.998,(512,512)),3.2),
 'foundry-iron':(crop(.502,.502,.998,.998,(640,640)),1.5)
}
for name,(im,strength) in swatches.items():
 a=periodic(im);save(a,out/(name+'.jpg'));g=np.dot(a,[.2126,.7152,.0722]);save(normal(g,strength),out/(name+'-normal.jpg'),91)
# Use selected continuous grain regions on physical sculpted plates and bricks.
# Masonry seams and plate rims are modeled, not duplicated in their grain map.
grain=Image.open(sys.argv[3]).convert('RGB') if len(sys.argv)>3 else src
gw,gh=grain.size
def graincrop(a,b,c,d):return periodic(grain.crop((round(a*gw),round(b*gh),round(c*gw),round(d*gh))).resize((384,384),Image.Resampling.LANCZOS))
stone=graincrop(.002,.002,.498,.498)
brick=graincrop(.502,.002,.998,.498)
iron=graincrop(.002,.502,.498,.998)
copper=graincrop(.502,.502,.998,.998)
slag=stone
mats=out/'materials';mats.mkdir(exist_ok=True)
for name,c,source,rough,met,strength in [
 ('basalt',(.17,.166,.185),stone,.88,0,2.1),
 ('basalt_edge',(.31,.282,.285),stone,.78,0,1.6),
 ('firebrick',(.27,.119,.077),brick,.86,0,2.3),
 ('firebrick_ash',(.205,.15,.121),brick,.94,0,2.0),
 ('iron',(.172,.175,.190),iron,.46,.81,1.7),
 ('blackiron',(.087,.095,.116),iron,.57,.83,1.5),
 ('tarnished_copper',(.34,.182,.103),copper,.49,.78,1.85),
 ('worn_brass',(.45,.30,.156),copper,.44,.81,1.4),
 ('slag',(.095,.081,.092),slag,.91,.03,2.8),
 ('obsidian',(.060,.064,.083),stone,.64,.14,1.55),
 ('coal',(.035,.031,.043),stone,.96,.0,2.65),
 ('soot',(.073,.065,.071),stone,.96,0,1.0)
]:
 g=np.dot(source,[.2126,.7152,.0722]);h=np.clip((g-g.mean())/max(.008,g.std()),-2.7,2.7)
 a=np.array(c)[None,None,:]*(1+h[:,:,None]*.21);a+=(source-g[:,:,None]-(source-g[:,:,None]).mean((0,1)))*.26
 save(a,mats/(name+'-base.png'));save(normal(g,strength),mats/(name+'-normal.png'))
 save(np.stack([np.clip(.94+h*.028,.80,1),np.clip(rough-h*.039,.28,.99),np.full_like(g,met)],axis=-1),mats/(name+'-orm.png'))
