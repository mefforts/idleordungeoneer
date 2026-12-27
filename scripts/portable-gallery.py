"""Make packed Blender production files portable, retaining all block offsets.

Use a distinct destination. Requires zstd and Python zstandard 0.25.0.
Verify that the gallery reopens and its packed images are available afterwards.
"""
import re, subprocess, sys
import zstandard
from pathlib import Path

HOST=re.compile(rb'/(?:home|tmp|workspace|mnt|opt|usr|Users|private|var)/')
def unpack(path):
    return subprocess.check_output(['zstd','-qdc',str(path)])

def clean(source,destination):
    assert source.resolve()!=destination.resolve()
    raw=bytearray(unpack(source))
    assert raw.startswith(b'BLENDER')
    cursor=0
    count=0
    while True:
        match=HOST.search(raw,cursor)
        if not match:break
        a=match.start()
        back=a
        while back>0 and 32<=raw[back-1]<=126 and a-back<4096:
            back-=1
        if raw[back:back+2]==b'//':a=back
        b=raw.find(b'\x00',a,a+8193)
        assert b>a and all(32<=c<=126 for c in raw[a:b]),'Unexpected path record'
        original=bytes(raw[a:b])
        filename=original.rsplit(b'/',1)[-1]
        # A studio save may have remapped the external filename repeatedly,
        # truncating it. This gallery also stores the original PNG identifier
        # in the image ID. Preserve its name for future unpacking.
        if original.startswith(b'//') and not filename.endswith(b'.png') and len(original)>980:
            match=re.match(rb'IM([A-Za-z0-9_.-]+\.png)\0',raw[a-376:a])
            if match:filename=match[1]
        relative=b'//'
        if filename.lower().endswith((b'.png',b'.jpg',b'.jpeg',b'.exr',b'.tga')):
            relative=b'//textures/'+filename
        elif filename.endswith(b'.blend'):
            relative=b'//' +filename
        if len(relative)>b-a:relative=b'//'+filename
        assert len(relative)<=b-a
        raw[a:b]=relative.ljust(b-a,b'\0')
        cursor=b+1
        count+=1
    assert not HOST.search(raw)
    destination.write_bytes(zstandard.ZstdCompressor(level=6,write_checksum=True).compress(raw))
    assert unpack(destination)==raw
    print(destination.name,'portable fields',count,'decoded bytes',len(raw))

if __name__=='__main__':
    clean(Path(sys.argv[1]),Path(sys.argv[2]))
