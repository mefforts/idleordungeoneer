"""Pack the Cathedral normal bake using exactly the color map crop/mirror
layout, flipping the correct normal-map channels in transformed pavers."""
import sys
from pathlib import Path
from PIL import Image,ImageOps
out=Path(__file__).resolve().parents[1]/'assets/sculpture'
p=Image.open(sys.argv[1]).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
p.save(out/'crypt-court-normal.jpg',quality=96,subsampling=0,optimize=True)
def mirror_normal(im):
 im=ImageOps.mirror(im);r,g,b=im.split();return Image.merge('RGB',(ImageOps.invert(r),g,b))
def flip_normal(im):
 im=ImageOps.flip(im);r,g,b=im.split();return Image.merge('RGB',(r,ImageOps.invert(g),b))
top=p.crop((0,0,1024,133));bottom=p.crop((0,891,1024,1024));stone=Image.new('RGB',(1024,1064))
for i in range(8):
 row=top if i%3==0 else bottom if i%3==1 else mirror_normal(top)
 if i%2:row=flip_normal(row)
 stone.paste(row,(0,i*133))
stone=stone.resize((1024,1024),Image.Resampling.LANCZOS);stone.save(out/'crypt-stone-normal.jpg',quality=96,subsampling=0,optimize=True)
