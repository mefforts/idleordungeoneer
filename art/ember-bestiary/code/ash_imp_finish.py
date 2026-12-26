"""A second-pass native Ash Imp sculpture, not a replacement creature.
The fired-ceramic mask is cut with real ridges and scorching, horns carry
growth lines, ears have tapered cartilage, and articulated digits have
actual tendon and knuckle contours. Existing rig, pose curves, foot soles,
eyes and all five other Embervault creature sculptures remain intact.
"""
import bpy,bmesh,sys,math,json,hashlib,array
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp,atan2
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ember_kit import mix,grade,col,smooth
def sat(x):return max(0,min(1,x))
def g(x,m,w):return exp(-((x-m)/w)**2)
def blend(x):return smooth(sat(x))
def unwarp(p):
 x,y,z=p;a=z;b=z+.086
 for _ in range(22):
  t=(a+b)*.5;w=blend((t-.50)/.55)
  if t-.085*w<z:a=t
  else:b=t
 t=(a+b)*.5;w=blend((t-.50)/.55)
 return Vector((x/(1+.16*blend((.55-t)/.42)),y+.137*w,t))
def warp(p):
 x,y,z=p;a=blend((z-.50)/.55)
 return Vector((x*(1+.16*blend((.55-z)/.42)),y-.137*a,z-.085*a))
def parts(r):return sorted((o for o in r.children if o.type=='MESH'),key=lambda o:o.name)
def buf(c,a,n):
 b=array.array('f',[0])*(len(c)*n);c.foreach_get(a,b);return b.tobytes()
def sig(o):
 m=o.data;h=hashlib.sha256();h.update(buf(m.vertices,'co',3))
 if m.uv_layers.active:h.update(buf(m.uv_layers.active.data,'uv',2))
 a=m.color_attributes.get('Pigment')
 if a:h.update(buf(a.data,'color',4))
 for p in m.polygons:h.update(array.array('I',p.vertices).tobytes())
 for v in m.vertices:
  for q in v.groups:h.update(array.array('f',[q.group,q.weight]).tobytes())
 return h.hexdigest()
def weighttop(o):
 h=hashlib.sha256()
 for p in o.data.polygons:h.update(array.array('I',p.vertices).tobytes())
 if o.data.uv_layers.active:h.update(buf(o.data.uv_layers.active.data,'uv',2))
 for v in o.data.vertices:
  for q in v.groups:h.update(array.array('f',[q.group,q.weight]).tobytes())
 return h.hexdigest()
def bounds(oo):
 lo=Vector((1e9,1e9,1e9));hi=-lo
 for o in oo:
  for v in o.data.vertices:
   for i in range(3):lo[i]=min(lo[i],v.co[i]);hi[i]=max(hi[i],v.co[i])
 return lo,hi
rigs={r['creature']:r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')}
assert len(rigs)==6
rig=rigs['ash_imp'];P=parts(rig)
assert len(P)>35 and len(rig.data.bones)==26
if rig.get('ash_imp_finish_v1'):raise RuntimeError('already refined')
def match(o,names):return any(n in o.name for n in names)
mask=[o for o in P if match(o,('kiln mask central sculpted nose finial','ivory angular frontal mask','curved pointed ceramic cheek'))]
horn=[o for o in P if 'obsidian swept imp horn' in o.name];ear=[o for o in P if match(o,('swept outer imp ear','inner imp ear anatomical fold'))]
skin=[o for o in P if 'continuous anatomically sculpted ash imp' in o.name]
cloth=[o for o in P if match(o,('central torn imp loin drape','imp ragged flank tab','imp longer tapered side leather'))]
assert len(mask)==5 and len(horn)==2 and len(ear)==4 and len(skin)==1 and len(cloth)==5,(len(mask),len(horn),len(ear),len(skin),len(cloth))
skin=skin[0];changed=set(mask+horn+ear+cloth+[skin]);untouched={o.name:sig(o) for o in P if o not in changed}
other={k:{o.name:sig(o) for o in parts(r)} for k,r in rigs.items() if r!=rig}
nativeTopo={o.name:weighttop(o) for o in changed if o not in mask}
rest={b.name:tuple(x for row in b.matrix_local for x in row) for b in rig.data.bones}
clips={a.name:tuple(a.frame_range) for a in bpy.data.actions if a.name.startswith('ash_imp • ')}
assert len(clips)==3
originalBounds=bounds(P)
# Projected ceramic: subdivide the actual existing five closed plates,
# then sculpt their front surfaces and paint the exposed scorched edges.
plateVertices=0
for o in mask:
 m=o.data;vs=[v.co.copy() for v in m.vertices];faces=[tuple(p.vertices) for p in m.polygons];tree=BVHTree.FromPolygons(vs,faces)
 a0,b0=bounds([o]);w=(b0.x-a0.x);h=(b0.z-a0.z);mid=(a0+b0)*.5
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
 assert all(e.is_manifold for e in bm.edges),o.name
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
 pig=m.color_attributes['Pigment'];assert pig.domain=='POINT'
 head=[q for q in o.vertex_groups if q.name.endswith('head')];assert len(head)==1
 head[0].add(list(range(len(m.vertices))),1,'REPLACE')
 for v in m.vertices:
  p=v.co.copy();x,y,z=p;u=(x-mid.x)/max(w*.5,1e-5);t=sat((z-a0.z)/max(h,1e-5))
  front,_,_,_=tree.ray_cast(Vector((x,-3,z)),Vector((0,1,0)),5)
  if front is None or abs(front.y-y)>.0038:continue
  edge=sat(abs(u)**1.2*.74+abs(t-.50)*.54)
  central='central' in o.name
  # Narrow projecting nasal keel, receding side planes and individually
  # gouged kiln fractures taper toward the outer fired edge.
  ridge=(.0125*g(u,-.03,.19)*sin(pi*t)**.6 if central else .009*g(u,.08,.31)*sin(pi*t))
  crack=g(u-(.46-.58*t+.12*sin(5*t)),0,.070)*g(t,.55,.30)
  if 'cheek' in o.name:crack=g(t-(.36+.18*u),0,.12)*g(u,.02,.65)
  dy=-ridge+.0065*crack
  v.co.y+=dy
  old=tuple(pig.data[v.index].color[:3])
  pale='#dac09a' if central else '#bda58b'
  color=mix(old,pale,.51+.12*ridge/.0125)
  color=mix(color,'#6c5140',.26*edge+.51*crack)
  color=mix(color,'#f1d9af',.12*g(u,0,.20)*sin(pi*t))
  pig.data[v.index].color=(*grade(color,.85+.19*sin(pi*t)),1);plateVertices+=1
 m.update()
# Rig weights and old molten fracture geometry remain original. Darkened
# obsidian carries coherent spiral growth planes and tiny physical ridges;
# suppress any displacement near the actual glowing fracture.
hornSculpt=0
for o in horn:
 m=o.data;pig=m.color_attributes['Pigment'];sign=1 if sum(v.co.x for v in m.vertices)>0 else -1
 for v in m.vertices:
  p=unwarp(v.co);x,y,z=p;t=sat((z-1.207)/.292)
  cx=sign*(.10+.069*sin(pi*t*.95));cy=-.049+.088*t
  a=atan2(y-cy,x-cx);stripe=sin(36*t+3*a+.65*sin(6*t));band=sin(16*t+1.7*a)
  protection=g(y,-.081+.045*t,.034)*g(t,.42,.29)
  d=.0036*sin(pi*t)**.60*(.56*stripe+.44*band)*(1-.88*protection)
  n=Vector((x-cx,y-cy,0))
  if n.length>.012:v.co=warp(p+n.normalized()*d);hornSculpt+=1
  base=mix('#272833','#65505e',.35+.25*(1-t)+.16*max(0,cos(a)))
  base=mix(base,'#b29283',.38*blend((t-.77)/.23))
  base=mix(base,'#7f5e57',.16*max(0,stripe))
  pig.data[v.index].color=(*grade(base,.75+.31*max(0,band)+.08*stripe),1)
 m.update()
# The ear's outer and inner cartilage use the same deformation, so the
# real inset remains seated along the pointed outline.
earSculpt=0
for o in ear:
 m=o.data;piG=m.color_attributes['Pigment'];inner='inner imp ear' in o.name
 for v in m.vertices:
  p=unwarp(v.co);x,y,z=p;s=1 if x>0 else -1;t=blend((abs(x)-.133)/.22)
  up=.044*t*t;back=.027*t
  v.co=warp(Vector((x+s*.013*t,y+back,z+up)));earSculpt+=t>.1
  old=tuple(piG.data[v.index].color[:3])
  color=mix(old,'#8e514e' if inner else '#5a4650',.38+.22*t)
  rim=g(z,1.13+.105*t,.022)
  color=mix(color,'#c28567' if inner else '#b07e70',(.33 if inner else .16)*rim)
  piG.data[v.index].color=(*grade(color,.83+.20*t+.10*rim),1)
 m.update()
# True continuous skin wrinkles and muscles, using the real weighted
# finger/limb skeleton rather than adding disconnected primitive blobs.
m=skin.data;pig=m.color_attributes['Pigment'];m.update()
bones=rig.data.bones;skinMoves=0;digitMoves=0;displacement=0.
for v in m.vertices:
 p=v.co.copy();x,y,z=p;old=tuple(pig.data[v.index].color[:3])
 if not v.groups:continue
 q=max(v.groups,key=lambda q:q.weight);name=skin.vertex_groups[q.group].name;b=bones.get(name)
 if b is None:continue
 suffix=name.split('.')[-1]
 tag=next((k for k in ('digit','thumb','hand','fore','upper','leg','shin','foot') if k in suffix),None)
 if not tag or q.weight<.45:continue
 axis=b.tail_local-b.head_local;length=axis.length
 if length<.01:continue
 axis.normalize();rel=p-b.head_local;t=(rel.dot(axis))/length;r=rel-axis*(rel.dot(axis))
 if r.length<.0002:continue
 if tag in ('digit','thumb'):
  # Knuckle ridge, proximal flexion groove, tapered pad; the real nail
  # attachment and distal end are untouched.
  amt=(.0037*g(t,.31,.15)-.0022*g(t,.49,.075)+.0025*g(t,.64,.12))*g(t,.44,.43)*q.weight
  tint=.18*g(t,.3,.15)+.11*g(t,.64,.15)
  if abs(amt)>.0003:digitMoves+=1
 elif tag=='hand':
  amt=.0030*g(t,.47,.31)*max(0,-r.y/r.length)*q.weight;tint=.10*g(t,.42,.3)
 elif tag in ('fore','upper','leg','shin'):
  # Directional muscle ridge kept away from original tightly fitted plate
  # surface and fissures on the front; use medial/posterior anatomy.
  medial=max(0,r.y/r.length)
  amt=.0068*g(t,.38,.23)*medial*q.weight-.0025*g(t,.69,.13)*medial*q.weight
  tint=.19*g(t,.39,.22)*medial
 else:continue
 if abs(amt)>1e-6:v.co=p+r.normalized()*amt;skinMoves+=1;displacement=max(displacement,abs(amt))
 shadow=mix(old,'#4a3848',.31+.10*max(0,r.y/r.length))
 c=mix(shadow,'#bb8275',tint)
 pig.data[v.index].color=(*grade(c,.94+.12*tint),1)
m.update()
# Sculpt the original torn cloth in double-sided material-space. Only the
# free central drape projects a deeper fold; leg-weighted side pieces keep
# their original contact envelope, seam topology and original weights.
clothMoves=0
for o in cloth:
 m=o.data;c=m.color_attributes['Pigment'];uv=m.uv_layers.active
 uvBy={l.vertex_index:uv.data[l.index].uv.copy() for l in m.loops}
 for v in m.vertices:
  u,t=uvBy[v.index];edge=abs(u-.5)*2
  old=tuple(c.data[v.index].color[:3]);central='central' in o.name
  fold=sin(3.5*pi*u+1.5*t)*sin(pi*t*.89)
  if central:
   v.co.y-=.008*(.5+.5*fold)*sin(pi*t*.89);clothMoves+=1
  warm=mix('#57323a','#ae6648',.18+.48*(1-t))
  warm=mix(warm,'#d49a64',.17*g(edge,.87,.16)+.09*g(t,.84,.13))
  c.data[v.index].color=(*grade(mix(old,warm,.53),.89+.18*fold),1)
 m.update()
assert plateVertices>250 and hornSculpt>1000 and earSculpt>800 and skinMoves>100 and digitMoves>30 and clothMoves>100
assert all(sig(bpy.data.objects[name])==value for name,value in untouched.items())
assert all(sig(bpy.data.objects[name])==value for k,v in other.items() for name,value in v.items())
assert all(weighttop(bpy.data.objects[name])==value for name,value in nativeTopo.items())
assert all(tuple(x for row in b.matrix_local for x in row)==rest[b.name] for b in rig.data.bones)
assert {a.name:tuple(a.frame_range) for a in bpy.data.actions if a.name.startswith('ash_imp • ')}==clips
newBounds=bounds(P);drift=max(abs(a[i]-b[i]) for a,b in zip(originalBounds,newBounds) for i in range(3))
assert abs(originalBounds[0].z-newBounds[0].z)<1e-6 and drift<.065,(originalBounds,newBounds,drift)
rig['ash_imp_finish_v1']=True
audit=dict(maskPlateVertices=plateVertices,hornVertices=hornSculpt,earVertices=earSculpt,skinVertices=skinMoves,digitCreases=digitMoves,clothVertices=clothMoves,maxAnatomicalDisplacement=displacement,maxBoundDrift=drift,otherCreaturesExact=5,originalBoneCount=len(rig.data.bones),oldClips=list(clips),unchangedParts=len(untouched),originalSkinWeightsUVTopologyExact=True,originalGroundMinExact=True)
print('ASH IMP NATIVE AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
