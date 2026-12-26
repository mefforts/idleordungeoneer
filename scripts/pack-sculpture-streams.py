"""Exact, reversible stream preconditioning for existing standalone GLBs.

BGL2 contains a small table and the original GLB length. Only dense, exclusive
accessor streams are transposed/delta coded; textures and the GLB JSON remain
unchanged. The packer verifies a byte-for-byte round trip before committing.
A normal gzip GLB remains supported. Use after pack-sculpture/compact-sculpture.
"""
import gzip,json,struct,zlib,numpy as np,hashlib,sys
from pathlib import Path
COMPS={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
SIZES={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}
GRID={'POSITION':16384,'NORMAL':2048,'TANGENT':2048,'TEXCOORD':8192}
def pack(raw):
 size=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+size]);acc=j['accessors'];views=j['bufferViews'];roles={};counts={}
 for mesh in j['meshes']:
  for pr in mesh['primitives']:
   for k,n in pr['attributes'].items():roles[n]=k.split('_')[0]
   if 'indices' in pr:roles[pr['indices']]='INDEX'
 for a in acc:
  v=a.get('bufferView');counts[v]=counts.get(v,0)+1
 data=bytearray(raw);table=[]
 for i,a in enumerate(acc):
  v=a.get('bufferView');n=COMPS.get(a['type']);s=SIZES.get(a['componentType']);count=a['count']
  if not n or not s or v is None or counts[v]!=1 or count<30 or a.get('sparse'):continue
  view=views[v];stride=view.get('byteStride',n*s)
  if stride!=n*s:continue
  start=28+size+view.get('byteOffset',0)+a.get('byteOffset',0);length=count*n*s
  bytesrc=raw[start:start+length]
  words=np.frombuffer(bytesrc,dtype='<u'+str(s)).reshape(count,n)
  # one byte plane per component and byte significance; contextual spatial
  # prediction preserves every source integer including float bit patterns.
  def planes(arr):return np.ascontiguousarray(arr.view(np.uint8).reshape(count,n*s).T).tobytes()
  candidates=[(0,0,bytesrc),(1,0,planes(words))]
  xor=words.copy();xor[1:]=words[1:]^words[:-1]
  candidates.append((2,0,planes(xor)))
  diff=words.copy();diff[1:]=words[1:]-words[:-1]
  candidates.append((3,0,planes(diff)))
  scale=GRID.get(roles.get(i))
  if s==4 and a['componentType']==5126 and scale:
   f=words.view('<f4');integer=np.rint(f*scale).astype('<i4')
   if ((integer.astype('<f4')/scale).view('<u4')==words).all():
    candidates.append((4,scale,planes(integer)))
    diff=integer.astype('<u4');diff[1:]=diff[1:]-diff[:-1]
    candidates.append((5,scale,planes(diff)))
  # select fast approximate compression per stream, then do full gzip once
  mode,scale,packed=min(candidates,key=lambda q:len(zlib.compress(q[2],3))+(20 if q[0] else 0))
  if mode:
   data[start:start+length]=packed;table.append((start,count,n,s,mode,scale))
 return b'BGL2'+struct.pack('<II',len(raw),len(table))+b''.join(struct.pack('<IIBBBBI',off,count,n,s,mode,0,scale) for off,count,n,s,mode,scale in table)+data
def unpack(packed):
 if packed[:4]!=b'BGL2':return packed
 size,count=struct.unpack_from('<II',packed,4);data=bytearray(packed[12+count*16:])
 assert len(data)==size
 for i in range(count):
  off,rows,n,s,mode,_,scale=struct.unpack_from('<IIBBBBI',packed,12+i*16)
  chunk=data[off:off+rows*n*s];arr=np.ascontiguousarray(np.frombuffer(chunk,np.uint8).reshape(n*s,rows).T).view('<u'+str(s)).reshape(rows,n)
  if mode==2:arr=np.bitwise_xor.accumulate(arr,axis=0)
  elif mode in (3,5):arr=np.add.accumulate(arr,axis=0,dtype='<u'+str(s))
  if mode in (4,5):arr=(arr.view('<i4').astype('<f4')/scale).astype('<f4')
  data[off:off+rows*n*s]=arr.tobytes()
 return bytes(data)

def main():
 out=Path(__file__).resolve().parents[1]/'assets/sculpture'
 mf=out/'manifest.json';manifest=json.loads(mf.read_text())
 for name in sys.argv[1:] or list(manifest):
  path=out/(name+'.glb.gz');before=path.read_bytes();inner=gzip.decompress(before)
  if inner[:4]==b'BGL3':
   print(name,'already shares exact texture bytes; rerun shared packer after adding catalogs',flush=True);continue
  raw=unpack(inner)
  assert raw[:4]==b'glTF'
  restored_sha=hashlib.sha256(raw).hexdigest()
  previous=manifest[name].get('restoredSha256')
  if previous:assert restored_sha==previous
  packed=pack(raw)
  assert unpack(packed)==raw,'Stream round trip changed source bytes'
  gz=gzip.compress(packed,compresslevel=9,mtime=0)
  if len(gz)<len(before):
   path.write_bytes(gz);manifest[name].update(bytes=len(gz),sha256=hashlib.sha256(gz).hexdigest(),glbBytes=len(raw),restoredSha256=restored_sha,streamPacking='BGL2')
   print(name,len(before),'->',len(gz),flush=True)
  else:print(name,'existing compression retained',len(before),flush=True)
 mf.write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
