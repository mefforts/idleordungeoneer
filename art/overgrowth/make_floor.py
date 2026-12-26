"""Pack the four original overhead woodland material swatches into repeating
albedo and tangent-space normal maps. No runtime dependencies.
Usage: python make_floor.py reference/woodland-surface-source.png ../../assets/sculpture"""
from PIL import Image,ImageEnhance,ImageFilter
from pathlib import Path
import numpy as np,sys
src=Image.open(sys.argv[1]).convert("RGB");w,h=src.size
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
for name,col,row in [('grove-earth',0,0),('grove-stone',1,0),('grove-moss',0,1),('grove-autumn',1,1)]:
    im=src.crop((col*w//2+2,row*h//2+2,(col+1)*w//2-2,(row+1)*h//2-2)).resize((640,640),Image.Resampling.LANCZOS)
    im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(.96)).enhance(.95)
    im.save(out/(name+'.jpg'),quality=87,optimize=True,subsampling=0)
    g=np.asarray(im.convert('L'),dtype=np.float32)/255
    low=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(4)),dtype=np.float32)/255
    dy,dx=np.gradient(g*.75-low*.35);dx*=4.2;dy*=4.2
    n=np.stack((-dx,dy,np.ones_like(dx)),axis=-1);n/=np.maximum(.001,np.linalg.norm(n,axis=2,keepdims=True))
    Image.fromarray(np.uint8(np.clip(n*.5+.5,0,1)*255)).save(out/(name+'-normal.jpg'),quality=87,optimize=True,subsampling=0)
