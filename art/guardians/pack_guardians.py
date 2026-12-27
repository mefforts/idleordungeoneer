"""Compact a standalone regional guardian GLB without rewriting any other catalog.

Example:
    python art/guardians/pack_guardians.py build/emberGuardians.glb build/review
The output pair is emberGuardians.glb.gz and its individual manifest record.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import runpy
import struct

CATALOGS={
    'emberGuardians':('cinder_guard','ash_knight','magma_heart'),
    'cryptGuardians':('crypt_keeper','spectral_knight'),
    'riftGuardians':('rift_watcher','star_eater','unmade'),
}
CLIPS=('idle','travel','attack','invocation','stagger')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def inspect(raw, catalog, partial):
    assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
    size=struct.unpack_from('<I',raw,12)[0]
    d=json.loads(raw[20:20+size])
    nodes=d['nodes']
    actors={n['extras']['creature'] for n in nodes if 'creature' in n.get('extras',{})}
    expected=set(CATALOGS[catalog])
    assert actors and actors<=expected and (partial or actors==expected),(catalog,actors)
    names=[a['name'] for a in d['animations']]
    assert sorted(names)==sorted(k+' • '+s for k in actors for s in CLIPS),names
    assert all('bufferView' in im for im in d.get('images',[]))
    for clip in d['animations']:
        prefix=clip['name'].split(' • ')[0]+'_'
        for c in clip['channels']:
            target=nodes[c['target']['node']]['name']
            assert target.startswith(prefix),(clip['name'],target)
    triangles=0
    for k in sorted(actors):
        meshes=[n for n in nodes if 'mesh' in n and n['name'].startswith(k+' ')]
        assert len(meshes) in (2,3)
        counts={};calls={}
        for n in meshes:
            lod=n.get('extras',{}).get('sculpture_lod','both')
            assert lod in ('near','far','both') and lod not in counts
            joints=d['skins'][n['skin']]['joints']
            assert all(nodes[i]['name'].startswith(k+'_') for i in joints)
            parts=d['meshes'][n['mesh']]['primitives']
            calls[lod]=len(parts)
            counts[lod]=0
            for p in parts:
                a=p['attributes']
                assert {'POSITION','COLOR_0','JOINTS_0','WEIGHTS_0','NORMAL'}<=set(a)
                size=d['accessors'][a['POSITION']]['count']
                assert all(d['accessors'][i]['count']==size for i in a.values())
                total=d['accessors'][p['indices']]['count']
                assert total%3==0
                counts[lod]+=total//3
        triangles+=sum(counts.values())
        assert counts['near']>=counts['far']>0
        print(k,[(tier,counts[tier]+counts.get('both',0),calls[tier]+calls.get('both',0))
                 for tier in ('near','far')])
    return len(d.get('images',[])),names,triangles


def pack(source, dest, root, catalog, partial=False):
    scripts=root/'scripts'
    compact=runpy.run_path(str(scripts/'compact-sculpture.py'))['compact']
    streams=runpy.run_path(str(scripts/'pack-sculpture-streams.py'))
    original=source.read_bytes()
    raw,precision=compact(original)
    images,clips,triangles=inspect(raw,catalog,partial)
    payload=streams['pack'](raw)
    out=gzip.compress(payload,compresslevel=9,mtime=0)
    assert streams['unpack'](gzip.decompress(out))==raw
    entry=dict(sourceSha256=digest(original),sha256=digest(out),bytes=len(out),glbBytes=len(raw),
               images=images,clips=clips,triangles=triangles,precision=precision,
               restoredSha256=digest(raw),streamPacking='BGL2',sharedImageCount=0)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/(catalog+'.glb.gz')).write_bytes(out)
    (dest/(catalog+'.json')).write_text(json.dumps(entry,indent=2)+'\n')
    print(catalog,len(out),'compressed bytes',triangles,'catalog triangles',images,'images')
    return entry


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument('--catalog',choices=CATALOGS)
    parser.add_argument('--partial',action='store_true')
    args=parser.parse_args()
    pack(args.source,args.dest,args.root.resolve(),args.catalog or args.source.stem,args.partial)
