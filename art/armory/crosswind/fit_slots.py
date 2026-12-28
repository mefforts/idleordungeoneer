"""Sew three new, independently skinned slots into both deployed hero catalogs.

Keep each original animation, image, bind matrix and unrelated surface exact.
The original dictionary stays in place. Only the offsets inside the new hero
catalogs move. The two exported patches are never distributable on their own.
"""
from pathlib import Path
import argparse, copy, gzip, hashlib, json, re, runpy, struct
from collections import Counter
import numpy as np

SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
TOOLS = runpy.run_path(str(SCRIPTS / "share-sculpture-images.py"))
COMPACT = runpy.run_path(str(SCRIPTS / "compact-sculpture.py"))["compact"]
SLOTS = (("wayfarer", "neck"), ("wayfarer", "cloak"), ("wayfarer", "shoulders.R"))
PAINT = {
    "Wayfarer • rose madder wine": "Wine",
    "Wayfarer • blued oak leather": "Darkleather",
    "Wayfarer • laminated welt leather": "Leather",
}


def digest(b):
    return hashlib.sha256(b).hexdigest()


def load_catalog(path, record, dictionary):
    gz = path.read_bytes()
    assert digest(gz) == record["sha256"] and len(gz) == record["bytes"]
    carrier = gzip.decompress(gz)
    assert carrier[:4] == b"BGL3"
    _, count = struct.unpack_from("<II", carrier, 4)
    assert count == record["sharedImageCount"]
    inner = TOOLS["restore_inner"](carrier, dictionary)
    raw, spans = TOOLS["image_spans"](inner)
    assert digest(raw) == record["restoredSha256"] and len(raw) == record["glbBytes"]
    images = dict(spans)
    shared = []
    for i in range(count):
        offset, size, index = struct.unpack_from("<III", carrier, 12 + i*12)
        assert images[offset] == dictionary[index:index+size]
        shared.append((index, size))
    return GLB(raw), shared


def pack_catalog(raw, shared, dictionary):
    """Reuse exact image spans already registered in the shared file."""
    inner = TOOLS["STREAMS"]["pack"](raw)
    decoded, spans = TOOLS["image_spans"](inner)
    assert decoded == raw
    data = bytearray(inner)
    table = []
    pending = list(shared)
    for offset, image in spans:
        ref = next(((i, n) for i, n in pending if n == len(image)
                    and dictionary[i:i+n] == image), None)
        if ref is None:
            continue
        pending.remove(ref)
        start, size = ref
        data[offset:offset+size] = bytes(size)
        table.append(struct.pack("<III", offset, size, start))
    assert not pending and table
    header = b"BGL3" + struct.pack("<II", len(data), len(table))
    payload = header + b"".join(table) + data
    assert TOOLS["restore_inner"](payload, dictionary) == inner
    return TOOLS["gz"](payload)


class GLB:
    def __init__(self,raw):
        assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
        n=struct.unpack_from('<I',raw,12)[0]
        self.doc=d=json.loads(raw[20:20+n])
        self.parts=[]
        for v in d['bufferViews']:
            assert v.get('buffer',0)==0
            i=28+n+v.get('byteOffset',0)
            self.parts.append(raw[i:i+v['byteLength']])
        assert len(d['skins'])==1
        self.skin=d['skins'][0]
        self.names=[d['nodes'][i]['name'] for i in self.skin['joints']]
        self.slots={(n['extras']['asset_set'],n['extras']['equip_slot']):n['mesh'] for n in d['nodes'] if 'mesh' in n and 'asset_set' in n.get('extras',{})}
        assert len(self.slots)==len(d['meshes'])
        assert len(d['bufferViews'])==len(d['accessors'])+len(d['images'])
        assert all('sparse' not in a and not a.get('byteOffset') for a in d['accessors'])
    def primitive(self,k):
        return self.doc['meshes'][self.slots[k]]['primitives']
    def raw(self,index):
        return self.parts[self.doc['accessors'][index]['bufferView']]
    def accessor_hash(self,i):
        a=self.doc['accessors'][i].copy()
        del a['bufferView']
        return digest(json.dumps(a,sort_keys=True).encode()+self.raw(i))
    def identity(self,k):
        materials=self.doc['materials']
        rows=[]
        for p in self.primitive(k):
            rows.append([materials[p['material']]['name'],self.accessor_hash(p['indices']),{k:self.accessor_hash(v) for k,v in p['attributes'].items()}])
        return rows
    def animation(self):
        return [(a['name'],a['channels'],[(s.get('interpolation'),self.accessor_hash(s['input']),self.accessor_hash(s['output']))for s in a['samplers']]) for a in self.doc['animations']]
    def images(self):
        return [(im['name'],im['mimeType'],digest(self.parts[im['bufferView']]))for im in self.doc['images']]
    def material(self,m,patch):
        source=copy.deepcopy(patch.doc['materials'][m])
        name=source['name']
        ids={row['name']:i for i,row in enumerate(self.doc['materials'])}
        if name in ids:return ids[name]
        # Each new material is a painted copy. Its normals, roughness and
        # any remaining weave map must still refer to the same source image
        # and sampler as the original dye. Reuse the deployed encoded bytes.
        assert name in PAINT, name
        original=self.doc["materials"][ids[PAINT[name]]]

        def rebind(obj, origin):
            for key,val in obj.items():
                if key.endswith("Texture"):
                    ref=origin[key]["index"]
                    old=self.doc["textures"][ref]
                    candidate=patch.doc["textures"][val["index"]]
                    img=self.doc["images"][old["source"]]["name"]
                    assert img==patch.doc["images"][candidate["source"]]["name"], (name, key, img)
                    def sampler(doc, tex):
                        return doc["samplers"][tex["sampler"]] if "sampler" in tex else {}
                    assert sampler(patch.doc, candidate)==sampler(self.doc, old)
                    val["index"]=ref
                elif isinstance(val,dict):
                    rebind(val, origin.get(key,{}))
        rebind(source,original)
        assert set(source.get('extensions',{}))<=set(self.doc['extensionsUsed'])
        self.doc['materials'].append(source)
        return len(self.doc['materials'])-1
    def accept(self,i,patch):
        a=copy.deepcopy(patch.doc['accessors'][i])
        v=copy.deepcopy(patch.doc['bufferViews'][a['bufferView']])
        a['bufferView']=len(self.parts)
        self.parts.append(patch.raw(i))
        self.doc['bufferViews'].append(v)
        self.doc['accessors'].append(a)
        return len(self.doc['accessors'])-1
    def fit(self,patch,slots):
        assert len(self.names)==213 and self.names==patch.names
        bind=[np.frombuffer(g.raw(g.skin['inverseBindMatrices']),'<f4') for g in [self,patch]]
        assert np.max(np.abs(bind[0]-bind[1]))<2e-6
        for k in slots:
            rows=copy.deepcopy(patch.primitive(k))
            for p in rows:
                assert set(p)=={'indices','attributes','material'}
                assert {'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}<=p['attributes'].keys()
                p['indices']=self.accept(p['indices'],patch)
                p['material']=self.material(p['material'],patch)
                p['attributes']={k:self.accept(i,patch) for k,i in p['attributes'].items()}
            self.doc['meshes'][self.slots[k]]['primitives']=rows
    def trim(self):
        d=self.doc
        refs=[(self.skin,'inverseBindMatrices')]
        for a in d['animations']:
            for s in a['samplers']:refs.extend([(s,"input"),(s,"output")])
        for m in d['meshes']:
            for p in m['primitives']:
                refs.append((p,"indices"))
                refs.extend((p["attributes"],k) for k in p["attributes"])
        def retain(table,refs):
            keys=sorted({obj[key] for obj,key in refs})
            new={n:k for k,n in enumerate(keys)}
            for obj,key in refs:obj[key]=new[obj[key]]
            d[table]=[d[table][i] for i in keys]
            return keys
        retain("accessors",refs)
        keep=retain('bufferViews',[(o,"bufferView") for o in d["accessors"]+d["images"]])
        self.parts=[self.parts[i] for i in keep]
    def encode(self):
        data=bytearray()
        for view,raw in zip(self.doc['bufferViews'],self.parts,strict=True):
            assert len(raw)==view['byteLength']
            view['byteOffset']=len(data)
            data+=raw
            data+=b'\x00'*(-len(data)%4)
        self.doc['buffers'][0]['byteLength']=len(data)
        j=json.dumps(self.doc,separators=(',',':'),ensure_ascii=False).encode()
        j+=b' '*(-len(j)%4)
        return struct.pack('<4sII',b'glTF',2,28+len(j)+len(data))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\x00')+data

def arrays(model,i):
    a=model.doc['accessors'][i]
    dim={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
    dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    arr=np.frombuffer(model.raw(i),dtype=dt).reshape(a["count"],dim)
    if a.get("normalized"):arr=arr.astype(float)/np.iinfo(dt).max
    assert np.isfinite(arr).all()
    return arr

def wardrobe(model,slots):
    results={}
    for key in slots:
        parts=[]
        used=set()
        triangles=0
        for p in model.primitive(key):
            attrs={k:arrays(model,n) for k,n in p['attributes'].items()}
            triangles3=arrays(model,p['indices']).reshape(-1,3)
            triangles+=len(triangles3)
            assert triangles3.max()<len(attrs["POSITION"])
            weights=attrs["WEIGHTS_0"];joints=attrs["JOINTS_0"]
            assert joints.max()<len(model.names) and weights.min()>=0
            assert np.max(np.abs(weights.sum(axis=1)-1))<.002
            used.update(model.names[i] for i in np.unique(joints[weights>0]))
            assert np.max(np.abs(np.linalg.norm(attrs["NORMAL"],axis=1)-1))<.008
            mat=model.doc['materials'][p['material']]
            name=mat['name']
            c=attrs.get("COLOR_0")
            color=None
            if c is not None:
                assert c.min()>=0
                color=[float(round(float(v),4)) for v in (c[:,:3].min(),c[:,:3].max(),c[:,:3].mean())]
            if name.startswith("Wayfarer • ") and any(s in name for s in ("rose madder","blued oak","laminated")):
                assert c is not None,name
                assert mat.get("normalTexture") and mat.get("pbrMetallicRoughness",{}).get("metallicRoughnessTexture")
                if "rose madder" in name:assert mat['pbrMetallicRoughness'].get("baseColorTexture")
            parts.append(dict(name=name,triangles=len(triangles3),color=color))
        results[":".join(key)]=dict(materials=parts,triangles=triangles,joints=sorted(used))
    return results

def verify(before,after,keys):
    assert before.slots==after.slots and len(after.slots)==48
    assert before.names==after.names and len(after.names)==213
    assert before.animation()==after.animation() and len(after.animation())==21
    assert before.images()==after.images()
    for k in before.slots:
        assert (before.identity(k)!=after.identity(k))==(k in keys),k
    report=wardrobe(after,keys)
    return dict(edited=report,unchanged=len(before.slots)-len(keys),joints=len(after.names),clips=len(after.animation()),images=len(after.images()))

def clean_labels(glb):
    assert not any("uri" in im for im in glb.doc["images"])
    # Only local buffer views are permitted. Review text separately from
    # the binary image payload, which can contain arbitrary byte sequences.
    assert not any("uri" in buf for buf in glb.doc["buffers"])
    text=json.dumps(glb.doc,ensure_ascii=False)
    assert not re.search(r'(?i)(?:"|\s)(?:[a-z]:[\\/]|file:|/(?:[\w.-]+/){2,})',text)


def assemble(name, source, raw, output, manifest, dictionary):
    record=manifest[name]
    filename=name+".glb.gz"
    prev,shared=load_catalog(source/filename,record,dictionary)
    assembly=copy.deepcopy(prev)
    fragment=(raw/(name+".glb")).read_bytes()
    patch=GLB(fragment)
    assert set(patch.slots)==set(SLOTS)
    clean_labels(patch)
    assembly.fit(patch,SLOTS)
    assembly.trim()
    merged=assembly.encode()
    restored,precision=COMPACT(merged)
    # Existing static surfaces remain on the exact same precision grid.
    old=record["precision"]
    assert precision["fixedGrid"]==old["fixedGrid"]
    for attr,error in old["maxError"].items():
        precision["maxError"][attr]=max(error,precision["maxError"][attr])
    encoded=pack_catalog(restored,shared,dictionary)
    (output/filename).write_bytes(encoded)
    triangles=sum(assembly.doc["accessors"][p["indices"]]["count"]//3
                  for key in assembly.slots for p in assembly.primitive(key))
    assert triangles<=record["triangles"]*1.02
    delta=len(encoded)-record["bytes"]
    record.update(sourceSha256=digest(merged), restoredSha256=digest(restored),
                  sha256=digest(encoded), bytes=len(encoded), glbBytes=len(restored),
                  triangles=triangles, precision=precision)
    final, refs=load_catalog(output/filename,record,dictionary)
    assert Counter(refs)==Counter(shared)
    clean_labels(final)
    assert prev.accessor_hash(prev.skin["inverseBindMatrices"])==final.accessor_hash(final.skin["inverseBindMatrices"])
    report=verify(prev,final,SLOTS)
    pigments={m["name"] for s in report["edited"].values() for m in s["materials"]}
    assert set(PAINT)<=pigments,pigments
    for slot in SLOTS:
        assert patch.identity(slot)==assembly.identity(slot)
    report.update(bytes=len(encoded),delta=delta,triangles=triangles,
                  sharedImages=len(refs),patchSha256=digest(fragment))
    print("FITTED",name,"unchanged",report["unchanged"],"edited",len(SLOTS),
          "actions",report["clips"],"joints",report["joints"],
          "triangles",triangles,"bytes",len(encoded),"change",delta,flush=True)
    return report


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    for item in ("base","raw","output","audit"):
        cli.add_argument(item,type=Path)
    args=cli.parse_args()
    assert args.output.resolve() not in (args.base.resolve(),args.raw.resolve())
    args.output.mkdir(parents=True,exist_ok=True)
    dictionary=(args.base/"shared-images.bin").read_bytes()
    manifest=json.loads((args.base/"manifest.json").read_text())
    audit={"sharedDictionarySha256":digest(dictionary)}
    for k in ("heroCombat","hero"):
        audit[k]=assemble(k,args.base,args.raw,args.output,manifest,dictionary)
    (args.output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    args.audit.write_text(json.dumps(audit,indent=2,ensure_ascii=False)+"\n")


if __name__=="__main__":
    main()
