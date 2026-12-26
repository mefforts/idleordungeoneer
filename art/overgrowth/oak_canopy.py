"""Hand-directed revision of both original Overgrowth oak sculptures.
Existing native leaf topology, unique blade count, original UVs and roots are
retained. Warped trunk/branches/leaf anchors share a single sculpted field.
The silhouettes are swept by different prevailing winds, painted blade by
blade, and cut deeper into the existing bark contours. No extra triangles.
"""
import bpy, sys, math, json, hashlib, array
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,atan2,exp
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_kit import col,mix,grade
def sat(t):return max(0,min(1,t))
def ease(t):t=sat(t);return t*t*(3-2*t)
def g(t,m,w):return exp(-((t-m)/w)**2)
def buffer(collection,attribute,n):
 a=array.array('f',[0])*(len(collection)*n);collection.foreach_get(attribute,a);return a.tobytes()
def meshes(r):return sorted((o for o in r.children if o.type=='MESH'),key=lambda o:o.name)
def signature(root):
 h=hashlib.sha256()
 for o in meshes(root):
  m=o.data;h.update(o.name.encode());h.update(buffer(m.vertices,'co',3))
  uv=m.uv_layers.active
  if uv:h.update(buffer(uv.data,'uv',2))
  c=m.color_attributes.get('Pigment')
  if c:h.update(buffer(c.data,'color',4))
  for p in m.polygons:h.update(array.array('I',p.vertices).tobytes())
 return h.hexdigest()
def topology(r):
 h=hashlib.sha256()
 for o in meshes(r):
  m=o.data;h.update(o.name.encode());h.update(str((len(m.vertices),len(m.polygons))).encode())
  uv=m.uv_layers.active
  if uv:h.update(buffer(uv.data,'uv',2))
  for p in m.polygons:h.update(array.array('I',p.vertices).tobytes())
 return h.hexdigest()
def rootbounds(r):
 lo=Vector((1e9,1e9,1e9));hi=lo*-1
 for o in meshes(r):
  T=o.matrix_local
  for v in o.data.vertices:
   p=T@v.co
   for i in range(3):lo[i]=min(lo[i],p[i]);hi[i]=max(hi[i],p[i])
 return lo,hi
def is_crown(o):
 return any(q in o.name for q in ('ancient sculpted trunk','major reaching bough','forked crown branch','densely sculpted leaf canopy','raised bark seam','hanging moss'))
def oak(root,twisted):
 before=rootbounds(root);lo,hi=before;top=hi.z;origin=(lo+hi)*.5
 parts=meshes(root);foliage=[o for o in parts if 'densely sculpted leaf canopy' in o.name];assert len(foliage)==1
 leaf=foliage[0];m=leaf.data;assert len(m.vertices)%9==0
 count=len(m.vertices)//9;assert count>2000
 # The two tree crowns must read differently: one spreads into an ancient
 # layered umbrella, the other leans into a hooked windswept crown.
 # Outward movement falls to zero exactly on the original boundary.
 def crown(p):
  x,y,z=p
  q=ease((z-1.27)/.76)
  if not q:return p.copy()
  nx=(x-origin.x)/max(.10,(hi.x-lo.x)*.5);ny=(y-origin.y)/max(.10,(hi.y-lo.y)*.5)
  dx=x-origin.x;dy=y-origin.y
  sign=1 if twisted else -1
  spread=(.23 if twisted else .33)*q
  xx=x+spread*dx*max(0,1-abs(nx))+.17*sign*q*max(0,1-nx*nx)*g(z,2.65,.80)
  yy=y+spread*dy*max(0,1-abs(ny))-.065*q*max(0,1-ny*ny)*g(z,2.45,.73)
  zz=z-(.28 if twisted else .37)*q*g(z,2.52,.73)*max(0,(top-z)/(top-1.4)) + .10*sign*nx*q*max(0,(top-z)/(top-1.4))
  return Vector((max(lo.x,min(hi.x,xx)),max(lo.y,min(hi.y,yy)),max(lo.z,min(hi.z,zz))))
 moved=0;db=0.;folddelta=0.;leafdark=0;leaftip=0
 for ob in parts:
  if not is_crown(ob):continue
  data=ob.data;T=ob.matrix_local.copy();inv=T.inverted();pigment=data.color_attributes.get('Pigment')
  assert pigment is not None and pigment.domain=='POINT',ob.name
  if ob==leaf:
   for i in range(0,len(data.vertices),9):
    p=[T@data.vertices[i+j].co for j in range(9)]
    center=p[0];length=(p[7]-center).length;assert length>.005
    axis=(p[7]-center).normalized();side=p[3]-p[1];side-=axis*side.dot(axis);side.normalize()
    normal=axis.cross(side).normalized()
    if normal.dot(p[5]-(p[4]+p[6])*.5)<0:normal=-normal
    f=.5+.5*sin(i*1.618+center.x*7.3-center.y*5.5)
    width=(1.06+.26*f) if twisted else (.96+.24*f)
    # Narrow base, broader body, tapered asymmetrical terminal edges.
    # Raise the rib into an articulated ridge above the folded margins.
    edge=(1,.81,1,.86,1.12,1,1.08,1,.86)
    offs=(0,-.047,.01,-.035,-.065,.079,-.064,0,-.055)
    for j,v in enumerate(p):
     d=v-center;a=d.dot(axis);b=d.dot(side);n=d.dot(normal)
     shaped=center+axis*a+side*(b*width*edge[j])+normal*(n+length*offs[j]*(.7+.55*f))
     new=crown(shaped)
     data.vertices[i+j].co=inv@new
     dd=(new-v).length;moved+=dd>1e-5;folddelta+=dd
    # Layered native pigmentation follows height, illumination, leaf
    # position and local direction. The yellow is sap at exposed tips,
    # never an all-over monotone checker pattern.
    crownHeight=ease((center.z-1.9)/1.17)
    exposure=ease((abs(center.x-origin.x)+.82*abs(center.y-origin.y))/.9)
    phase=.5+.5*sin(center.x*6.1+center.y*4.7+center.z*5.9+i*.039)
    if twisted:
     shadow='#364639';middle='#6b7942';highlight='#c2a65c';warm='#b67e37'
    else:
     shadow='#263d38';middle='#577245';highlight='#aabf72';warm='#bca466'
    c=mix(shadow,middle,.25+.48*crownHeight+.13*phase)
    c=mix(c,highlight,crownHeight*(.18+.34*exposure)*phase)
    if f>.78:c=mix(c,warm,(f-.78)*2.5*(.35+.65*exposure));leaftip+=1
    if crownHeight<.3:leafdark+=1
    for j,k in enumerate((.71,.84,.91,.82,.88,1.19,.93,1.14,.93)):
     pigment.data[i+j].color=(*grade(c,k*(.92+.16*f)),1)
  else:
   trunk='ancient sculpted trunk' in ob.name
   for v in data.vertices:
    p=T@v.co;z=p.z;np=crown(p)
    if trunk:
     # Fine meandering furrows in the actual trunk surface. Inhibit the
     # displacement through the old carved hollow and at the ground.
     cx=(-.21-.14*sin(z*1.7)+.16*ease((z-1.53)/.76)) if twisted else (-.055+.096*sin(z*2.6)-.12*ease((z-1.72)/.73))
     radial=Vector((p.x-cx,p.y-.05,0))
     a=atan2(radial.y,radial.x)
     grain=sin(20*a+2.7*z+1.05*sin(z*6.3+a*3))
     finer=sin(34*a-3.1*z+.75*sin(8*z))
     hollow=g(z,1.02 if twisted else .84,.30)*g(p.y,-.28,.18)*g(p.x,-.27 if twisted else -.12,.22)
     amp=.010*(.25+.75*ease(z/.46))*(1-.93*hollow)*max(0,1-ease((z-2.55)/.41))
     if radial.length>.08:np+=radial.normalized()*amp*(.62*grain+.38*finer)
     base=tuple(pigment.data[v.index].color[:3])
     dark='#473c35' if twisted else '#41453d';light='#b5966a' if twisted else '#a99d82'
     color=mix(base,dark,.24+.14*max(0,-grain))
     color=mix(color,light,.18*max(0,grain)+.055*max(0,finer))
     pigment.data[v.index].color=(*grade(color,.82+.20*max(0,grain)),1)
    elif 'bough' in ob.name or 'forked crown' in ob.name:
     base=tuple(pigment.data[v.index].color[:3])
     grain=.5+.5*sin(21*p.x+17*p.y+11*p.z)
     color=mix(base,'#4e4639' if twisted else '#3f4c40',.23+.13*(1-grain))
     pigment.data[v.index].color=(*grade(color,.89+.16*grain),1)
    np.x=max(lo.x,min(hi.x,np.x));np.y=max(lo.y,min(hi.y,np.y));np.z=max(lo.z,min(hi.z,np.z))
    data.vertices[v.index].co=inv@np;moved+=(np-p).length>1e-5;db=max(db,(np-p).length)
  data.update()
 after=rootbounds(root)
 drift=max(abs(a[i]-b[i]) for a,b in zip(before,after) for i in range(3))
 assert drift<.08,(root.name,drift,before,after)
 assert moved>count*7 and leafdark>0 and leaftip>0 and folddelta/count>.035
 return dict(nativeBlades=count,changedVertices=moved,meanLeafVertexMotion=folddelta/(count*9),maxBoughMotion=db,maxBoundDrift=drift,hiddenCrownBlades=leafdark,warmTipBlades=leaftip)
roots={r['landmark']:r for r in bpy.data.objects if r.get('landmark')}
assert len(roots)==12
targets=('ancient_oak','twisted_oak')
untouched={k:signature(v) for k,v in roots.items() if k not in targets}
topos={k:topology(roots[k]) for k in targets}
# Roots, ferns, fungi, hollow lip and vegetation at foot must remain exact.
ground={k:{ob.name:hashlib.sha256(buffer(ob.data.vertices,'co',3)).hexdigest() for ob in meshes(roots[k]) if not is_crown(ob)} for k in targets}
out={k:oak(roots[k],k=='twisted_oak') for k in targets}
assert all(signature(roots[k])==v for k,v in untouched.items())
assert all(topology(roots[k])==v for k,v in topos.items())
assert all(hashlib.sha256(buffer(ob.data.vertices,'co',3)).hexdigest()==ground[k][ob.name] for k in targets for ob in meshes(roots[k]) if not is_crown(ob))
audit=dict(trees=out,untouchedLandmarks=len(untouched),originalTopologyAndUVExact=True,groundRootGeometryExact=True)
print('OAK CANOPY AUDIT '+json.dumps(audit),flush=True)
target=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.save_as_mainfile(filepath=target,compress=True)
