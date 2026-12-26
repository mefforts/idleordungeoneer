"""Pack GLB attribute streams with deterministic subpixel fixed-grid precision.
Preserves topology, UV charts, skinning weights, joints, morphs, animation,
texture images, materials and native source assets. No new runtime extension.
The position error is bounded by 0.5/16384 authored units; normals and tangent
directions by 0.5/2048 per component; UVs by 0.5/8192 (1/32 texel at 512 px).
The resulting float32 streams contain fewer insignificant mantissa bits and
gzip more efficiently. No vertex is removed or reindexed.

Usage: python scripts/compact-sculpture.py [catalog ...]
"""
import gzip,hashlib,json,struct,sys
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parents[1]/"assets/sculpture"
COMPONENTS={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
SCALE={'POSITION':16384,'NORMAL':2048,'TANGENT':2048,'TEXCOORD':8192}
def compact(raw):
    assert raw[:4]==b"glTF"
    size,typ=struct.unpack_from("<II",raw,12);assert typ==0x4e4f534a
    doc=json.loads(raw[20:20+size]);data=bytearray(raw[28+size:]);views=doc['bufferViews'];accessors=doc['accessors']
    roles={}
    for mesh in doc['meshes']:
        for primitive in mesh['primitives']:
            for semantic,idx in primitive['attributes'].items():
                role=semantic.split('_')[0]
                if role in SCALE:roles.setdefault(idx,set()).add(role)
    # Some index/accessors can be shared. Never modify an accessor serving
    # different semantic roles or the same data view as a non-target accessor.
    role_views={accessors[i]['bufferView'] for i in roles if 'bufferView' in accessors[i]}
    others={a['bufferView'] for i,a in enumerate(accessors) if i not in roles and 'bufferView' in a}
    seen=set();count=0;errors={k:0. for k in SCALE}
    for idx,sem in roles.items():
        a=accessors[idx]
        if len(sem)!=1 or a['componentType']!=5126 or 'bufferView' not in a or a.get('sparse') or a['type'] not in COMPONENTS:continue
        v=views[a['bufferView']]
        if a['bufferView'] in others:continue
        role=next(iter(sem));factor=SCALE[role];n=COMPONENTS[a['type']];offset=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',4*n)
        tag=(offset,stride,a['count'],n)
        if tag in seen:continue
        seen.add(tag)
        arr=np.ndarray((a['count'],n),dtype='<f4',buffer=data,offset=offset,strides=(stride,4))
        if not np.all(np.isfinite(arr)):raise ValueError('Invalid vertex attribute')
        before=arr.copy();q=(np.rint(before*factor)/factor).astype('<f4')
        error=float(np.max(np.abs(q-before),initial=0))
        assert error<=.5001/factor,(idx,role,error)
        errors[role]=max(errors[role],error);arr[:]=q;count+=arr.size
        if 'min' in a:a['min']=np.min(q,axis=0).astype(float).tolist()
        if 'max' in a:a['max']=np.max(q,axis=0).astype(float).tolist()
    # Quantization is exact on the documented binary fractions. No compressed
    # texture or non-target accessor content is rewritten.
    j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    glb=struct.pack('<4sII',b'glTF',2,28+len(j)+len(data))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(data),0x004e4942)+data
    return glb,{'fixedGrid':SCALE,'scalarCount':count,'maxError':errors}
def main():
    manifest=json.loads((OUT/'manifest.json').read_text())
    for name in (sys.argv[1:] or list(manifest)):
        path=OUT/(name+'.glb.gz');original=path.read_bytes();raw=gzip.decompress(original)
        if raw[:4] in (b'BGL2',b'BGL3'):
            print(name,'already stream-packed; repack from native GLB before changing precision');continue
        result,quality=compact(raw);packed=gzip.compress(result,compresslevel=9,mtime=0)
        if len(packed)>=len(original):
            print(name,'kept existing compression',len(original));continue
        path.write_bytes(packed);meta=manifest[name];meta.update(sha256=hashlib.sha256(packed).hexdigest(),bytes=len(packed),glbBytes=len(result),precision=quality)
        print(name,len(original),'->',len(packed),'error',quality['maxError'],flush=True)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
