"""Refine the actual original Wraithwood tree in the crypt gallery. The
dead tree retains every existing branch and root, split-timber silhouette,
ground contact and original material slots. Sculpt directional fissures along
the individual branch axes and paint weathered ash/sapwood on actual vertices.
"""
import bpy,sys,math,json,hashlib,array,numpy as np
from pathlib import Path
from mathutils import Vector
from math import pi,sin,cos,exp,atan2
def S(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
def G(x,c,w):return exp(-((x-c)/w)**2)
def wrap(a):return (a+pi)%(2*pi)-pi
def buf(c,a,n):
 v=array.array('f',[0])*(len(c)*n);c.foreach_get(a,v);return v.tobytes()
def digest(o,geometry=True):
 m=o.data;h=hashlib.sha256()
 h.update(array.array('f',[x for row in o.matrix_local for x in row]).tobytes())
 if geometry:
  h.update(buf(m.vertices,'co',3))
  p=m.color_attributes.get('Pigment')
  if p:h.update(buf(p.data,'color',4))
 if m.uv_layers.active:h.update(buf(m.uv_layers.active.data,'uv',2))
 for f in m.polygons:h.update(array.array('I',f.vertices).tobytes());h.update(array.array('I',[f.material_index]).tobytes())
 for mat in m.materials:h.update((mat.name if mat else '').encode())
 return h.hexdigest()
def parts(r):return [o for o in r.children if o.type=='MESH']
def bounds(meshes):
 ps=[o.matrix_local@v.co for o in meshes for v in o.data.vertices]
 return [Vector(tuple(min(v[k] for v in ps) for k in range(3))),Vector(tuple(max(v[k] for v in ps) for k in range(3)))]
def srgb(c):
 c=c.lstrip('#');v=[int(c[i:i+2],16)/255 for i in (0,2,4)]
 return [q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4 for q in v]
def mix(a,b,f):
 if isinstance(a,str):a=srgb(a)
 if isinstance(b,str):b=srgb(b)
 f=max(0,min(1,f));return [(1-f)*a[i]+f*b[i] for i in range(3)]
roots={o['landmark']:o for o in bpy.data.objects if o.get('landmark')}
root=roots['dead_tree'];assert not root.get('wraithwood_refine_v1')
objs=parts(root);old=bounds(objs);assert len(objs)>=15
before={o.name:digest(o,False) for o in objs}
other={o.name:digest(o) for r in roots.values() if r!=root for o in parts(r)}
sculpted=0;trunkCount=0;branchCount=0;rootCount=0;painted=0;maxMove=0.;axisCount=0;partsCount=0
for o in objs:
 m=o.data;pig=m.color_attributes.get('Pigment');name=o.name.lower();m.update()
 if not pig:continue
 T=o.matrix_local.copy();I=T.inverted_safe();N=T.to_3x3().inverted_safe().transposed();inv=T.to_3x3().inverted_safe()
 pts=[T@v.co for v in m.vertices]
 if len(pts)<8:continue
 data=np.array([p[:] for p in pts],np.float64);mean=data.mean(axis=0);center=Vector(mean.tolist())
 _,vec=np.linalg.eigh(np.cov(data.T));axis=Vector(vec[:,-1].tolist()).normalized()
 if axis.z<-.08:axis=-axis
 if abs(axis.z)<.08 and axis.dot(Vector((center.x,center.y,0)))<0:axis=-axis
 along=np.array([(p-center).dot(axis) for p in pts]);lo,hi=float(along.min()),float(along.max());span=max(.001,hi-lo)
 ts=(along-lo)/span
 # Actual local cross-section centers down the pre-existing branch axis.
 bins=np.linspace(0,1,20);centers=[]
 for t in bins:
  weights=np.exp(-((ts-t)/.071)**2);centers.append(Vector(((weights[:,None]*data).sum(axis=0)/max(.00001,weights.sum())).tolist()))
 front=Vector((0,-1,0));front-=axis*front.dot(axis)
 if front.length<.1:front=Vector((1,0,0))-axis*axis.x
 front.normalize();side=axis.cross(front).normalized();axisCount+=1
 trunk='ancient sculpted trunk' in name;branch=any(q in name for q in ('forked crown branch','major reaching bough'));isroot=any(q in name for q in ('sculpted spreading buttress','secondary exposed root'));detail='raised bark seam' in name or 'split hollow timber lip' in name
 geom=trunk or branch or isroot
 choices=[]
 for i,(v,p) in enumerate(zip(m.vertices,pts)):
  t=float(ts[i]);j=min(18,int(t*19));c=centers[j].lerp(centers[j+1],t*19-j);rad=p-c;rad-=axis*rad.dot(axis)
  n=(N@v.normal).normalized()
  angle=atan2(rad.dot(side),rad.dot(front));flow=angle-.12*sin(t*7.2)-.06*sin(t*16.1+center.x)
  # Split follows the real raised trunk, then forks partway up. Asymmetric
  # long ribs and secondary erosion are limited to the actual existing wood.
  path=.11*sin(t*7.3)+.04*sin(t*22.4)
  fissure=G(wrap(angle-path),0,.076)*(S(.06,.18,t)*(1-S(.80,.97,t))) if trunk else 0.
  fork=G(wrap(angle-path-.33*S(.29,.72,t)),0,.060)*S(.29,.42,t)*(1-S(.82,.96,t)) if trunk else 0.
  groove=max(fissure,fork);channel=(.5+.5*cos(flow*12+sin(t*16)*.70))**5
  grain=(.5+.5*cos(flow*24+t*9+sin(t*18)*.45))**7
  rib=(.5+.5*cos(flow*9+.52*sin(t*11)))**3
  tip=S(.73,.95,t) if branch else .0
  expose=(.48*groove+.25*G(wrap(angle-path-.11),0,.10)*S(.09,.28,t)*(1-S(.80,.97,t)) if trunk else .0)+tip*(.37+.17*max(0,n.z))
  expose=max(0,min(1,expose))
  if geom:
   thickness=rad.length
   edge=min(min(p[k]-old[0][k],old[1][k]-p[k]) for k in range(3))
   protected=S(.025,.12,p.z)*S(.008,.043,edge)*S(.018,.080,t)*(1-S(.92,.995,t))
   dr=protected*min(.016,max(-.016,(.0045*rib-.0068*channel-.0024*grain-.0105*groove)*min(1.,thickness/.14)))
   v.co+=inv@(n*dr);maxMove=max(maxMove,abs(dr))
   if abs(dr)>.00012:
    sculpted+=1;trunkCount+=trunk;branchCount+=branch;rootCount+=isroot
  choices.append((expose,channel,grain,rib,groove,tip,p.z,n.z));painted+=1
 def paint(idx,point):
  ex,ch,gr,rb,cr,tip,z,nz=choices[idx];prev=tuple(point.color[:3])
  # Weathering follows geometry and root height. Thin pale splinters on
  # broken ends and shadowed fissures contrast with desaturated violet bark.
  tone=.22+.22*max(0,nz)+.14*rb+.17*S(.28,old[1].z*.73,z)
  wood=mix('#25242a','#857b77',tone);wood=mix(wood,'#a3a092',min(.78,ex*.82+tip*.13))
  wood=mix(wood,'#161b20',min(.75,.33*ch+.13*gr+.56*cr));wood=mix(wood,'#494451',.18*(1-S(.08,.7,z)))
  if detail:wood=mix(wood,'#9e9290',.25*rb+.10*tip)
  point.color=(*mix(prev,wood,.70),1.)
 if pig.domain=='POINT':
  for i,q in enumerate(pig.data):paint(i,q)
 elif pig.domain=='CORNER':
  for i,q in enumerate(pig.data):paint(m.loops[i].vertex_index,q)
 else:raise RuntimeError(pig.domain)
 m.update();partsCount+=1
assert sculpted>1800 and trunkCount>350 and branchCount>400 and rootCount>100 and painted>3500 and maxMove<.017 and axisCount>=12,(sculpted,trunkCount,branchCount,rootCount,painted,maxMove,axisCount)
assert all(digest(bpy.data.objects[n],False)==h for n,h in before.items())
assert all(digest(bpy.data.objects[n])==h for n,h in other.items())
after=bounds(objs);drift=max(abs(a[k]-b[k]) for a,b in zip(old,after) for k in range(3));assert abs(old[0].z-after[0].z)<1e-6 and drift<.02
root['wraithwood_refine_v1']=True
audit=dict(originalNativeParts=len(objs),axisGuidedParts=axisCount,sculptedOriginalVertices=sculpted,trunkVertices=trunkCount,branchVertices=branchCount,rootVertices=rootCount,paintedOriginalVertices=painted,maxNativeMotion=maxMove,originalTopologyUVMaterialSlotsExact=True,otherLandmarksExact=len(roots)-1,originalFloorExact=True,maxBoundsDrift=drift)
print('WRAITHWOOD NATIVE AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
