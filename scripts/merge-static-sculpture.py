"""Replace selected static landmark modules, preserving unrelated packed
geometry, original texture bytes and LODs. Unlike a whole-gallery re-export,
this also avoids Blender-version differences on untouched modules.

Usage: python scripts/merge-static-sculpture.py CATALOG NATIVE.glb MODULE...
The native export is texture-packed into a temporary directory first. The
previous losslessly restored runtime catalog is the source of all unchanged
nodes and their complete dependency graphs.
"""
import copy,gzip,hashlib,json,runpy,struct,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/sculpture'
def digest(b):return hashlib.sha256(b).hexdigest()
def canon(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def decode(raw):
 assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
 n,t=struct.unpack_from('<II',raw,12);assert t==0x4e4f534a
 d=json.loads(raw[20:20+n]);size,t=struct.unpack_from('<II',raw,20+n);assert t==0x004e4942 and size==len(raw)-28-n
 assert len(d['buffers'])==1 and not d.get('animations') and not d.get('skins') and not d['buffers'][0].get('uri')
 return d,raw[28+n:]
def encode(doc,data):
 data=bytes(data)+b'\0'*((-len(data))%4)
 doc=copy.deepcopy(doc);doc['buffers']=[{'byteLength':len(data)}];j=canon(doc).encode();j+=b' '*((-len(j))%4)
 return struct.pack('<4sII',b'glTF',2,28+len(j)+len(data))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(data),0x004e4942)+data
def scene_roots(d):
 return d['scenes'][d.get('scene',0)]['nodes']
def modules(d):
 found={}
 def walk(i):
  n=d['nodes'][i];key=n.get('extras',{}).get('landmark')
  if key:
   assert key not in found,key;found[key]=i
  for j in n.get('children',[]):walk(j)
 for i in scene_roots(d):walk(i)
 return found
def triangle_count(d,i):
 n=d['nodes'][i];total=0
 if 'mesh' in n:
  for p in d['meshes'][n['mesh']]['primitives']:
   assert p.get('mode',4)==4 and 'indices'in p
   total+=d['accessors'][p['indices']]['count']//3
 return total+sum(triangle_count(d,c) for c in n.get('children',[]))
def lod_counts(d,i):
 r={}
 def walk(j):
  n=d['nodes'][j];key=n.get('extras',{}).get('sculpture_lod')
  if key:r[key]=r.get(key,0)+triangle_count(d,j)
  else:
   for c in n.get('children',[]):walk(c)
 walk(i);return r
class Composer:
 def __init__(self,sources,replacements=None):
  self.sources=sources;self.out={};self.data=bytearray();self.maps={};self.dedup={};self.replacements=replacements or {}
 def add(self,k,v,unique=False,key=None):
  arr=self.out.setdefault(k,[])
  if unique:
   tag=(k,canon(v) if key is None else key)
   if tag in self.dedup:return self.dedup[tag]
   self.dedup[tag]=len(arr)
  i=len(arr);arr.append(v);return i
 def item(self,s,k,i):
  key=(s,k,i)
  if key in self.maps:return self.maps[key]
  d,raw=self.sources[s];v=copy.deepcopy(d[k][i]);unique=k not in ('nodes','meshes')
  if k=='nodes':
   n=v.get('extras',{}).get('landmark')
   if s==0 and n in self.replacements:
    dst=self.item(1,k,self.replacements[n]);self.maps[key]=dst;return dst
   assert 'skin' not in v and 'camera' not in v and not v.get('extensions'),v.get('name')
   if 'mesh'in v:v['mesh']=self.item(s,'meshes',v['mesh'])
   if 'children'in v:v['children']=[self.item(s,'nodes',c) for c in v['children']]
  elif k=='meshes':
   assert not v.get('extensions')
   for p in v['primitives']:
    assert not p.get('extensions') and p.get('mode',4)==4
    p['attributes']={a:self.item(s,'accessors',x) for a,x in sorted(p['attributes'].items())}
    if 'indices'in p:p['indices']=self.item(s,'accessors',p['indices'])
    if 'material'in p:p['material']=self.item(s,'materials',p['material'])
    if 'targets'in p:p['targets']=[{a:self.item(s,'accessors',x) for a,x in sorted(t.items())} for t in p['targets']]
  elif k=='materials':
   # All KHR_materials_* textureInfo properties have a *Texture key.
   def textures(o):
    if isinstance(o,dict):
     for a,b in sorted(o.items()):
      if a.lower().endswith('texture') and isinstance(b,dict) and 'index'in b:b['index']=self.item(s,'textures',b['index'])
      else:textures(b)
    elif isinstance(o,list):
     for b in o:textures(b)
   textures(v)
  elif k=='textures':
   if 'source'in v:v['source']=self.item(s,'images',v['source'])
   if 'sampler'in v:v['sampler']=self.item(s,'samplers',v['sampler'])
   for a,b in sorted(v.get('extensions',{}).items()):
    assert a in ('KHR_texture_basisu','EXT_texture_webp','MSFT_texture_dds'),a
    if 'source'in b:b['source']=self.item(s,'images',b['source'])
  elif k=='images':
   assert 'bufferView'in v and 'uri' not in v
   v['bufferView']=self.item(s,'bufferViews',v['bufferView'])
  elif k=='accessors':
   assert not v.get('extensions')
   if 'bufferView'in v:v['bufferView']=self.item(s,'bufferViews',v['bufferView'])
   if 'sparse'in v:
    for o in v['sparse'].values():
     if isinstance(o,dict) and 'bufferView'in o:o['bufferView']=self.item(s,'bufferViews',o['bufferView'])
  elif k=='bufferViews':
   assert v.get('buffer',0)==0 and not v.get('extensions')
   off=v.pop('byteOffset',0);b=raw[off:off+v['byteLength']];assert len(b)==v['byteLength']
   q=(k,canon(v),digest(b))
   if q in self.dedup:
    dst=self.dedup[q];self.maps[key]=dst;return dst
   self.data.extend(b'\0'*((-len(self.data))%4));v['byteOffset']=len(self.data);self.data.extend(b)
   dst=self.add(k,v);self.dedup[q]=dst;self.maps[key]=dst;return dst
  elif k=='samplers':pass
  else:raise ValueError(k)
  dst=self.add(k,v,unique);self.maps[key]=dst;return dst
 def compose(self,roots,metadata=True):
  rr=[self.item(s,'nodes',i) for s,i in roots];o=self.out;o['asset']={'version':'2.0','generator':'Blackglass native static module compositor'}
  o['scene']=0;o['scenes']=[{'nodes':rr}]
  if metadata:
   for field in ('extensionsUsed','extensionsRequired'):
    ext=sorted({e for d,_ in self.sources for e in d.get(field,[])})
    if ext:o[field]=ext
  return encode(o,self.data)
def isolated(source,i):
 # Rebuild just this local subtree and all material/geometry dependencies.
 # Index remapping and byte offsets are canonical, so equality is a strong
 # independent assertion that no unselected module changed.
 return Composer([source]).compose([(0,i)],metadata=False)
def main():
 name,native,*keys=sys.argv[1:];assert name in ('foundry','rift','landmarks','grove') and keys and len(set(keys))==len(keys)
 mp=OUT/'manifest.json';manifest=json.loads(mp.read_text());old=manifest[name];payload=(OUT/(name+'.glb.gz')).read_bytes()
 assert digest(payload)==old['sha256']
 sharing=runpy.run_path(str(ROOT/'scripts/share-sculpture-images.py'));raw=sharing['unpack_streams'](sharing['restore_inner'](gzip.decompress(payload),(OUT/'shared-images.bin').read_bytes()))
 if old.get('restoredSha256'):assert digest(raw)==old['restoredSha256']
 # Reuse the exact project texture packing policy only on the new native
 # module source. Previously packed JPEG/PNG bytes are never re-encoded.
 with tempfile.TemporaryDirectory() as tmp:
  p=runpy.run_path(str(ROOT/'scripts/pack-sculpture.py'))['pack'];p.__globals__['OUT']=Path(tmp);p(native,name)
  revised=gzip.decompress((Path(tmp)/(name+'.glb.gz')).read_bytes())
 a,b=decode(raw),decode(revised);am,bm=modules(a[0]),modules(b[0]);assert set(keys)<=set(am)&set(bm),(keys,list(am),list(bm))
 replacement={k:bm[k] for k in keys}
 combined=Composer([a,b],replacement).compose([(0,i) for i in scene_roots(a[0])])
 c=decode(combined);cm=modules(c[0]);assert set(cm)==set(am)
 for k,i in am.items():
  if k in replacement:
   assert isolated(c,cm[k])==isolated(b,bm[k]),k
   prior=lod_counts(a[0],i);now=lod_counts(c[0],cm[k]);assert prior.keys()==now.keys(),(k,prior,now)
   assert all(now[l]<=max(prior[l]*1.12,prior[l]+80) for l in now),(k,prior,now)
   print('REPLACED MODULE',name,k,prior,'->',now,flush=True)
  else:
   assert isolated(c,cm[k])==isolated(a,i),(name,k,'untouched module must remain byte-exact')
   print('PRESERVED MODULE',name,k,triangle_count(a[0],i),flush=True)
 total=sum(triangle_count(c[0],i) for i in scene_roots(c[0]))
 assert total<=old['triangles']*1.12,(name,total,old['triangles'])
 # The normal project precision pass is idempotent for already packed
 # original modules. Confirm the fixed grid result still preserves them.
 compact=runpy.run_path(str(ROOT/'scripts/compact-sculpture.py'))['compact'];final,precision=compact(combined);fc=decode(final);fm=modules(fc[0])
 for k,i in am.items():
  if k not in replacement:assert isolated(fc,fm[k])==isolated(a,i),(k,'precision pass changed preserved asset')
 zipped=gzip.compress(final,compresslevel=9,mtime=0)
 manifest[name]={'sourceSha256':digest(combined),'sha256':digest(zipped),'bytes':len(zipped),'glbBytes':len(final),'images':len(fc[0].get('images',[])),'clips':[],'triangles':total,'precision':precision,'moduleRefinement':{'priorRuntimeSha256':digest(raw),'nativeExportSha256':digest(Path(native).read_bytes()),'modules':keys}}
 (OUT/(name+'.glb.gz')).write_bytes(zipped);mp.write_text(json.dumps(manifest,indent=2)+'\n')
 print('SELECTIVE STATIC PACK',name,'triangle count',old['triangles'],total,'bytes',old['bytes'],len(zipped),flush=True)
if __name__=='__main__':main()
