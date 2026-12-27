"""Update one chosen guardian in the existing gallery.

Blender may reorder normals on unedited neighboring sculptures. Retain their
original binary views, skins, animations and all shared texture spans. This
packer is deliberately restricted to edits on the existing skeleton
that preserve its material batches and attribute semantics.
"""
from pathlib import Path
from collections import Counter
import gzip
import json
import runpy
import struct
import sys


ROOT=Path(__file__).resolve().parents[3]
SHARED=runpy.run_path(str(ROOT/'scripts/share-sculpture-images.py'))
COMPACT=runpy.run_path(str(ROOT/'scripts/compact-sculpture.py'))['compact']
digest=SHARED['digest']


def decode(raw):
    assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
    size,kind=struct.unpack_from('<II',raw,12)
    assert kind==0x4e4f534a
    doc=json.loads(raw[20:20+size])
    assert len(doc['buffers'])==1
    views=[]
    for v in doc['bufferViews']:
        assert v['buffer']==0 and not v.get('extensions')
        offset=28+size+v.get('byteOffset',0)
        b=raw[offset:offset+v['byteLength']]
        assert len(b)==v['byteLength']
        views.append(b)
    return doc,views


def encode(doc,views):
    data=bytearray()
    for v,b in zip(doc['bufferViews'],views,strict=True):
        data.extend(bytes(-len(data)%4))
        v['byteOffset']=len(data)
        v['byteLength']=len(b)
        data.extend(b)
    data.extend(bytes(-len(data)%4))
    doc['buffers'][0]['byteLength']=len(data)
    info=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    info+=b' '*(-len(info)%4)
    return (struct.pack('<4sIIII',b'glTF',2,28+len(info)+len(data),len(info),0x4e4f534a)
            + info + struct.pack('<II',len(data),0x004e4942) + data)


def bindings(doc,species):
    return {o['name']:o for o in doc['nodes'] if 'mesh' in o and o['name'].startswith(species+' ')}


def primitives(doc,node):
    prim=doc['meshes'][node['mesh']]['primitives']
    result={doc['materials'][p['material']]['name']:p for p in prim}
    assert len(result)==len(prim)
    return result


def attributes(primitive):
    return dict(primitive['attributes'],INDICES=primitive['indices'])


def replace(old,new,species):
    doc,views=decode(old)
    source,src_views=decode(new)
    original,edited=bindings(doc,species),bindings(source,species)
    assert original.keys()==edited.keys() and len(original)=={'elder_grove':5,'root_sentinel':3,'bramble_warden':3}[species]
    # The original eyes share identical index streams across species. Give
    # the edited creature its own stream instead of altering another creature's eyes.
    uses=Counter(i for m in doc['meshes'] for p in m['primitives'] for i in attributes(p).values())
    visited=set()
    for key,a in original.items():
        b=edited[key]
        left=doc['skins'][a['skin']]
        right=source['skins'][b['skin']]
        assert [doc['nodes'][i]['name'] for i in left['joints']]==[source['nodes'][i]['name'] for i in right['joints']]
        assert views[doc['accessors'][left['inverseBindMatrices']]['bufferView']]==src_views[source['accessors'][right['inverseBindMatrices']]['bufferView']]
        assert a.get('extras',{}).get('sculpture_lod')==b.get('extras',{}).get('sculpture_lod')
        before=primitives(doc,a)
        after=primitives(source,b)
        assert before.keys()==after.keys()
        doc['meshes'][a['mesh']]['name']=source['meshes'][b['mesh']]['name']
        for material,p in before.items():
            x,y=attributes(p),attributes(after[material])
            assert x.keys()==y.keys(),(key,material,x,y)
            for role,i in x.items():
                v=doc['accessors'][i]['bufferView']
                replacement=source['accessors'][y[role]].copy()
                u=replacement['bufferView']
                assert not replacement.get('sparse') and not replacement.get('extensions')
                assert sum(acc.get('bufferView')==v for acc in doc['accessors'])==1
                if uses[i]>1:
                    i=len(doc['accessors'])
                    v=len(views)
                    doc['accessors'].append(None)
                    doc['bufferViews'].append(None)
                    views.append(None)
                    if role=='INDICES':p['indices']=i
                    else:p['attributes'][role]=i
                assert v not in visited
                visited.add(v)
                replacement['bufferView']=v
                doc['accessors'][i]=replacement
                doc['bufferViews'][v]=source['bufferViews'][u].copy()
                views[v]=src_views[u]
    return encode(doc,views)


def pack(path,species='elder_grove'):
    folder=ROOT/'assets/sculpture'
    manifest=folder/'manifest.json'
    catalog=folder/'guardians.glb.gz'
    records=json.loads(manifest.read_bytes())
    entry=records['guardians']
    previous=catalog.read_bytes()
    assert entry['sha256']==digest(previous)
    dictionary=SHARED['DICT'].read_bytes()
    old=SHARED['unpack_streams'](SHARED['restore_inner'](gzip.decompress(previous),dictionary))
    assert digest(old)==entry['restoredSha256']
    source=path.read_bytes()
    compact,precision=COMPACT(source)
    raw=replace(old,compact,species)
    inner=SHARED['STREAMS']['pack'](raw)
    check,spans=SHARED['image_spans'](inner)
    assert check==raw and len(spans)==entry['sharedImageCount']
    rows=[]
    data=bytearray(inner)
    for off,value in spans:
        idx=dictionary.index(value)
        rows.append(struct.pack('<III',off,len(value),idx))
        data[off:off+len(value)]=bytes(len(value))
    out=SHARED['gz'](b'BGL3'+struct.pack('<II',len(data),len(rows))+b''.join(rows)+data)
    assert SHARED['restore_inner'](gzip.decompress(out),dictionary)==inner
    doc,_=decode(raw)
    tris=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
    entry.update(sourceSha256=digest(source),sha256=digest(out),bytes=len(out),glbBytes=len(raw),
                 triangles=tris,precision=precision,restoredSha256=digest(raw))
    catalog.write_bytes(out)
    manifest.write_text(json.dumps(records,indent=2)+'\n')
    print('Packed guardian catalog',len(out),'bytes,',tris,'triangles')


if __name__=='__main__':
    pack(Path(sys.argv[1]),*sys.argv[2:])
