"""Pack original overhead woodland swatches as repeating game material tiles.
A periodic boundary correction removes hard mirrored seams while preserving
interior brushwork. Normals are derived from the same periodic albedo.
Usage: python make_floor.py reference/woodland-surface-source.png ../../assets/sculpture
"""
from PIL import Image,ImageEnhance,ImageFilter
from pathlib import Path
import numpy as np,sys
src=Image.open(sys.argv[1]).convert("RGB");w,h=src.size
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def periodic_image(pix):
    # Solve for the low-frequency nonperiodic boundary component of each
    # color channel, leaving the brush-painted detail in the periodic tile.
    a=np.asarray(pix,dtype=np.float32)/255;H,W=a.shape[:2]
    border=np.zeros_like(a);border[0,:,:]=a[-1,:,:]-a[0,:,:];border[-1,:,:]=-border[0,:,:]
    border[:,0,:]+=a[:,-1,:]-a[:,0,:];border[:,-1,:]+=a[:,0,:]-a[:,-1,:]
    kx=2*np.pi*np.arange(W)/W;ky=2*np.pi*np.arange(H)/H
    den=2*np.cos(kx)[None,:]+2*np.cos(ky)[:,None]-4;den[0,0]=1
    f=np.fft.fft2(border,axes=(0,1))/den[:,:,None];f[0,0,:]=0
    correction=np.fft.ifft2(f,axes=(0,1)).real
    a=np.clip(a-correction,0,1)
    # Match opposite edges smoothly within a narrow margin; this is texture
    # preparation, not a reflected/repeated image of the original quadrant.
    margin=18
    for axis in (0,1):
        b=np.swapaxes(a,0,axis)
        for i in range(margin):
            f=(1-i/margin)**2*.5;lo=b[i].copy();hi=b[-1-i].copy()
            b[i]=lo*(1-f)+hi*f;b[-1-i]=hi*(1-f)+lo*f
    return Image.fromarray(np.uint8(np.clip(a*255+.5,0,255)))
for name,col,row in [('grove-earth',0,0),('grove-stone',1,0),('grove-moss',0,1),('grove-autumn',1,1)]:
    im=src.crop((col*w//2+2,row*h//2+2,(col+1)*w//2-2,(row+1)*h//2-2)).resize((640,640),Image.Resampling.LANCZOS)
    im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(.96)).enhance(.95)
    im=periodic_image(im)
    im.save(out/(name+'.jpg'),quality=88,optimize=True,subsampling=0)
    g=np.asarray(im.convert('L'),dtype=np.float32)/255
    # Wrapped sampling keeps normal gradients continuous at the tile boundary.
    padded=np.pad(np.asarray(im.convert('L')),((16,16),(16,16)),mode='wrap')
    blur=np.asarray(Image.fromarray(padded).filter(ImageFilter.GaussianBlur(4)),dtype=np.float32)[16:-16,16:-16]/255
    field=g*.75-blur*.35
    dx=(np.roll(field,-1,axis=1)-np.roll(field,1,axis=1))*2.1
    dy=(np.roll(field,-1,axis=0)-np.roll(field,1,axis=0))*2.1
    n=np.stack((-dx,dy,np.ones_like(dx)),axis=-1);n/=np.maximum(.001,np.linalg.norm(n,axis=2,keepdims=True))
    Image.fromarray(np.uint8(np.clip(n*.5+.5,0,1)*255)).save(out/(name+'-normal.jpg'),quality=87,optimize=True,subsampling=0)
