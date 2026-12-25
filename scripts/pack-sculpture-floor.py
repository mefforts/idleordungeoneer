"""Prepare the authored cathedral floor bake for repeating world coordinates.
Usage: python scripts/pack-sculpture-floor.py floor.png
Desaturate the ornamental court to separate it from combat telegraph colors."""
import sys
from pathlib import Path
from PIL import Image,ImageEnhance,ImageOps
out=Path(__file__).resolve().parents[1]/'assets/sculpture'
p=Image.open(sys.argv[1]).convert('RGB')
p=p.resize((1024,1024),Image.Resampling.LANCZOS)
# Match each opposing boundary (mirrored wrapping in the renderer), tone down
# the brass inlay so no gold directional mechanic is implied.
court=ImageEnhance.Color(p).enhance(.22)
court=ImageEnhance.Contrast(court).enhance(.77)
court=ImageEnhance.Brightness(court).enhance(.88)
court.save(out/'crypt-court.jpg',quality=91,subsampling=0,optimize=True)
# Use the pavers outside the court, keeping the real surface sculpt texture.
top=p.crop((0,0,1024,133));bottom=p.crop((0,891,1024,1024))
stone=Image.new('RGB',(1024,1064))
for i in range(8):
    row=top if i%3==0 else bottom if i%3==1 else ImageOps.mirror(top)
    if i%2:row=ImageOps.flip(row)
    stone.paste(row,(0,i*133))
stone=stone.resize((1024,1024),Image.Resampling.LANCZOS)
stone=ImageEnhance.Color(stone).enhance(.66)
stone=ImageEnhance.Contrast(stone).enhance(.82)
stone.save(out/'crypt-stone.jpg',quality=90,subsampling=0,optimize=True)
