"""Refine the actual original individually modeled Overgrowth blades.
Narrowed elongated silhouettes, less angular ridge, original vascular
albedo/normal texture and hand-directed leaf colors. No billboard or extra
geometry and no change to the trunk, branches, roots or other landmarks.
"""
import bpy,sys,hashlib,array,json
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_kit import material,mix,grade,col,smooth
def buf(c,a,n):
 b=array.array('f',[0])*(len(c)*n);c.foreach_get(a,b);return b.tobytes()
def sig(o):
 m=o.data;h=hashlib.sha256();h.update(buf(m.vertices,'co',3));uv=m.uv_layers.active
 if uv:h.update(buf(uv.data,'uv',2))
 a=m.color_attributes.get('Pigment')
 if a:h.update(buf(a.data,'color',4))
 for p in m.polygons:h.update(array.array('I',p.vertices).tobytes())
 return h.hexdigest()
def bounds(r):
 lo=Vector((1e9,1e9,1e9));hi=-lo
 for o in r.children:
  if o.type!='MESH':continue
  T=o.matrix_local
  for v in o.data.vertices:
   p=T@v.co
   for i in range(3):lo[i]=min(lo[i],p[i]);hi[i]=max(hi[i],p[i])
 return lo,hi
roots={r['landmark']:r for r in bpy.data.objects if r.get('landmark')}
trees=('ancient_oak','twisted_oak')
assert len(roots)==12
target={k:next(o for o in roots[k].children if o.type=='MESH' and 'densely sculpted leaf canopy' in o.name) for k in trees}
old={o.name:sig(o) for r in roots.values() for o in r.children if o.type=='MESH' and o not in target.values()}
leaf=material('Overgrowth • articulated oak leaf vascular pigment',.76,texture='oak-leaf')
leaf.use_backface_culling=False
for n in leaf.node_tree.nodes:
 if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.48
assert len([n for n in leaf.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'oak-leaf-' in n.image.name])==2
audit={}
uvTemplate=((.5,0),(.14,.21),(.5,.22),(.83,.27),(0,.63),(.5,.59),(.94,.64),(.5,1),(.71,.78))
for k,o in target.items():
 tw=k=='twisted_oak';r=roots[k];a,b=bounds(r);m=o.data;T=o.matrix_local;inv=T.inverted()
 m.materials.clear();m.materials.append(leaf)
 pig=m.color_attributes['Pigment'];uv=m.uv_layers.active
 assert uv and len(m.vertices)%9==0
 n=len(m.vertices)//9;assert n>2000
 faces=tuple(tuple(p.vertices) for p in m.polygons)
 moved=0;motion=0.;warmN=0
 for i in range(0,len(m.vertices),9):
  points=[T@m.vertices[i+j].co for j in range(9)]
  base=points[0];axis=(points[7]-base).normalized();L=(points[7]-base).length
  side=points[3]-points[1];side-=axis*side.dot(axis);side.normalize()
  normal=axis.cross(side).normalized()
  if normal.dot(points[5]-(points[4]+points[6])*.5)<0:normal=-normal
  seed=.5+.5*sin(i*1.717+base.x*4.8+base.y*8.1);width=.70+.18*seed
  edge=(1,.78,1,.78,.91,1,.92,1,.73)
  for j,p in enumerate(points):
   d=p-base;t=d.dot(axis)/L
   # Strong taper, softly curled edge and much finer rib. Retain all leaf
   # attachment anchors and tips, so the original crown is still coherent.
   q=base+axis*d.dot(axis)+side*d.dot(side)*width*edge[j]+normal*d.dot(normal)*(.57+.16*seed)
   if j in (0,7):q=p.copy()
   for ii in range(3):q[ii]=min(b[ii],max(a[ii],q[ii]))
   m.vertices[i+j].co=inv@q;moved+=(p-q).length>1e-6;motion+=(p-q).length
  high=smooth((base.z-1.85)/1.15)
  outer=smooth((abs(base.x)+.77*abs(base.y))/.91)
  hue=.5+.5*sin(base.x*5.2+base.y*3.5+base.z*3.7+i*.015)
  c=mix('#303a24' if tw else '#223824','#69733c' if tw else '#506e39',.31+.39*high+.15*hue)
  c=mix(c,'#aa9251' if tw else '#84994e',.09+.20*outer*high*seed)
  if seed>.87:
   c=mix(c,'#ad7938' if tw else '#9a8b43',(seed-.87)*4.1*(.40+.60*outer));warmN+=1
  for j,f in enumerate((.76,.86,.98,.86,.88,1.10,.90,1.04,.94)):
   pig.data[i+j].color=(*grade(c,f*(.84+.17*hue)),1)
 # Leaf UV is not a cylindrical seam. Author its exact lamina coordinates
 # for each native vertex so the small veins follow the real midrib.
 for l in m.loops:uv.data[l.index].uv=uvTemplate[l.vertex_index%9]
 assert faces==tuple(tuple(p.vertices) for p in m.polygons)
 m.update();aa,bb=bounds(r);drift=max(abs(x[i]-y[i]) for x,y in ((a,aa),(b,bb)) for i in range(3))
 assert drift<.07 and moved>n*5 and warmN>0
 audit[k]=dict(individualNativeLeaves=n,verticesRefined=moved,meanOffset=motion/(n*9),boundDrift=drift,warmTips=warmN,topologyExact=True)
assert all(sig(bpy.data.objects[name])==v for name,v in old.items())
print('OAK VENOUS AUDIT '+json.dumps(dict(trees=audit,unchangedOtherMeshes=len(old),additionalTriangles=0,leafMaps=2)),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
