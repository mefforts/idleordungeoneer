"""Build small, self-contained, deterministic gameplay GLBs from original art exports.
Usage: python scripts/pack-sculpture.py HERO.glb REGENT.glb LANDMARKS.glb
Native sculpt master files remain at authoring resolution. No external asset requests."""
import gzip, hashlib, io, json, struct, sys
from pathlib import Path
from PIL import Image
OUT=Path(__file__).resolve().parents[1]/"assets/sculpture"
OUT.mkdir(parents=True,exist_ok=True)
def pack(path,name):
    raw=Path(path).read_bytes()
    size,typ=struct.unpack_from("<II",raw,12)
    assert raw[:4]==b"glTF" and typ==0x4e4f534a
    doc=json.loads(raw[20:20+size])
    data=raw[28+size:]
    assert len(doc["buffers"])==1
    views=doc["bufferViews"]
    images={im["bufferView"]:im for im in doc.get("images",[])}
    roles={}
    def role(info,key):
        if info:
            im=doc["textures"][info["index"]]["source"]
            roles.setdefault(im,set()).add(key)
    for mat in doc["materials"]:
        p=mat.get("pbrMetallicRoughness",{})
        role(p.get("baseColorTexture"),"color")
        role(p.get("metallicRoughnessTexture"),"data")
        role(mat.get("normalTexture"),"normal")
        role(mat.get("occlusionTexture"),"data")
        role(mat.get("emissiveTexture"),"color")
    output=bytearray()
    for i,v in enumerate(views):
        start=v.get("byteOffset",0); chunk=data[start:start+v["byteLength"]]
        if i in images:
            im=images[i]; idx=doc["images"].index(im)
            kind=roles.get(idx,{"data"})
            pic=Image.open(io.BytesIO(chunk)); pic.load()
            cap=(256 if "color" in kind else 128) if name in ("understory","heroCombat") else (512 if "color" in kind else 256)
            pic.thumbnail((cap,cap),Image.Resampling.LANCZOS)
            f=io.BytesIO()
            if kind=={"color"} and ("A" not in pic.getbands() or pic.getchannel("A").getextrema()==(255,255)):
                pic.convert("RGB").save(f,format="JPEG",quality=93,subsampling=0,optimize=True)
                im["mimeType"]="image/jpeg"
            else:
                pic.save(f,format="PNG",optimize=True)
                im["mimeType"]="image/png"
            chunk=f.getvalue()
        output.extend(b"\0"*((-len(output))%4))
        v["byteOffset"]=len(output); v["byteLength"]=len(chunk)
        output.extend(chunk)
    output.extend(b"\0"*((-len(output))%4));doc["buffers"][0]["byteLength"]=len(output)
    j=json.dumps(doc,separators=(",",":"),ensure_ascii=False).encode()
    j+=b" "*((-len(j))%4)
    glb=struct.pack("<4sII",b"glTF",2,28+len(j)+len(output))+struct.pack("<II",len(j),0x4e4f534a)+j+struct.pack("<II",len(output),0x004e4942)+output
    packed=gzip.compress(glb,compresslevel=9,mtime=0)
    (OUT/(name+".glb.gz")).write_bytes(packed)
    meta={"sourceSha256":hashlib.sha256(raw).hexdigest(),"sha256":hashlib.sha256(packed).hexdigest(),"bytes":len(packed),"glbBytes":len(glb),"images":len(images),"clips":[a["name"] for a in doc.get("animations",[])],"triangles":sum(doc["accessors"][p["indices"]]["count"]//3 for m in doc["meshes"] for p in m["primitives"])}
    print(name,meta,flush=True);return meta
if __name__=="__main__":
    if len(sys.argv)==4 and sys.argv[1]!="--add":
        manifest={name:pack(p,name) for name,p in zip(("hero","regent","landmarks"),sys.argv[1:])}
    elif len(sys.argv)>=4 and sys.argv[1]=="--add" and (len(sys.argv)-2)%2==0:
        manifest=json.loads((OUT/"manifest.json").read_text())
        for name,p in zip(sys.argv[2::2],sys.argv[3::2]):
            if name not in ("regent","hero","forest","grove","guardians","understory","heroCombat","landmarks","foundry","rift","cryptCreatures","emberCreatures","riftCreatures"):raise SystemExit("Unsupported additional catalog name")
            manifest[name]=pack(p,name)
    else:raise SystemExit(__doc__+"\nOr: python scripts/pack-sculpture.py --add forest FOREST.glb grove GROVE.glb")
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
