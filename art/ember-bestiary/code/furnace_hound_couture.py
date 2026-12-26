"""Refine the existing Furnace Hound, preserving the original pose, skin,
four planted paws and creature identity. More legible lupine anatomy, carved
basalt shoulder planes, heat-darkened cast armor and a layered ember plume.
"""
import bpy,bmesh,sys,math,json,hashlib,array
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from math import sin,cos,pi,exp,atan2
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ember_kit import mix,grade,smooth
def sat(t):return max(0.,min(1.,t))
def S(a,b,t):return smooth(sat((t-a)/(b-a)))
def G(t,c,w):return exp(-((t-c)/w)**2)
def P(x,y,a,b,w,h):return G(x,a,w)*G(y,b,h)
def parts(r):return sorted((o for o in r.children if o.type=='MESH'),key=lambda o:o.name)
def buf(c,a,n):
 b=array.array('f',[0])*(len(c)*n);c.foreach_get(a,b);return b.tobytes()
def digest(o,geometry=True):
 m=o.data;h=hashlib.sha256()
 if geometry:
  h.update(buf(m.vertices,'co',3))
  pigment=m.color_attributes.get('Pigment')
  if pigment:h.update(buf(pigment.data,'color',4))
 if m.uv_layers.active:h.update(buf(m.uv_layers.active.data,'uv',2))
 for p in m.polygons:h.update(array.array('I',p.vertices).tobytes());h.update(array.array('I',[p.material_index]).tobytes())
 for v in m.vertices:
  for q in v.groups:h.update(array.array('f',[q.group,q.weight]).tobytes())
 return h.hexdigest()
def bounds(objs):
 lo=Vector((1e7,1e7,1e7));hi=-lo
 for o in objs:
  for v in o.data.vertices:
   for k in range(3):lo[k]=min(lo[k],v.co[k]);hi[k]=max(hi[k],v.co[k])
 return lo,hi
def bvh(objs,filter_faces=None):
 V=[];F=[]
 for o in objs:
  n=len(V);V.extend(v.co.copy() for v in o.data.vertices)
  F.extend(tuple(n+i for i in p.vertices) for p in o.data.polygons if filter_faces is None or filter_faces(o,p))
 return BVHTree.FromPolygons(V,F) if F else None
def closest(tree,p):
 if tree is None:return 1e5
 _,_,_,d=tree.find_nearest(p)
 return d if d is not None else 1e5
rigs={r['creature']:r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')}
assert len(rigs)==6;rig=rigs['furnace_hound'];assert len(rig.data.bones)==20 and not rig.get('furnace_hound_couture_v1')
P0=parts(rig);skin=next(o for o in P0 if 'continuous sculpted canine skin' in o.name)
def plate(o):
 n=o.name.lower()
 return any(k in n for k in ('fitted bronze-edged scapular plate','fitted bronze-edged haunch plate','fitted overlapping rib scale','fitted upper canine temple blade','fitted cheek blade','seated swept dorsal fang','tail seated sintered scute','canine brow armor','angular cheek bone shield','chased front limb armor')) and not any(k in n for k in ('chase','bronze rim')) or 'chased front limb armor' in n and 'obsidian face' in n
plates=[o for o in P0 if plate(o) and any('quenched dark carapace' in m.name for m in o.data.materials if m)]
horns=[o for o in P0 if 'back-swept sintered horn' in o.name]
ears=[o for o in P0 if 'tapered outer ear' in o.name or 'fired orange inner ear' in o.name]
plume=[o for o in P0 if 'tail flame' in o.name or 'forked ember tongue' in o.name]
jaw=[o for o in P0 if 'separate articulated lower jaw and chin' in o.name]
claws=[o for o in P0 if 'obsidian claw' in o.name]
assert len(plates)>=18 and len(horns)==2 and len(ears)==4 and len(plume)==4 and len(jaw)==1 and len(claws)==12,(len(plates),len(horns),len(ears),len(plume),len(jaw),len(claws))
# All non-target and other species meshes are locked by geometry/UV/color/weight hash.
target=set(plates+horns+ears+plume+jaw+claws+[skin])
intact={o.name:digest(o) for o in P0 if o not in target}
others={o.name:digest(o) for r in rigs.values() if r!=rig for o in parts(r)}
top={o.name:digest(o,False) for o in target if o not in plates}
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
clips={a.name:tuple(a.frame_range) for a in bpy.data.actions if a.name.startswith('furnace_hound • ')}
assert len(clips)==3
oldBounds=bounds(P0)
# Protect the original teeth, eyes, molten seams, tack and armor boundary.
# Surface deformation is weighted by distance to those fitted meshes.
surfaces=bvh([o for o in P0 if o!=skin and o not in plume],None)
m=skin.data;m.update();pig=m.color_attributes['Pigment'];hot=set()
for p in m.polygons:
 mat=m.materials[p.material_index]
 if mat and ('furnace core' in mat.name or 'white-hot' in mat.name):hot.update(p.vertices)
heat=KDTree(len(hot));assert hot
for idx in hot:heat.insert(m.vertices[idx].co,idx)
heat.balance()
base=[v.co.copy() for v in m.vertices];norm=[v.normal.copy() for v in m.vertices]
anatomy=0;maxMove=0.;limbs=0;headCount=0;backCount=0;hotKept=0;colorCount=0
bones=rig.data.bones
for v,p,n in zip(m.vertices,base,norm):
 x,y,z=p;ax=abs(x);front=max(0.,-n.y);side=max(0.,abs(n.x));up=max(0.,n.z);v0=tuple(pig.data[v.index].color[:3])
 if v.index in hot:hotKept+=1;continue
 _,_,hd=heat.find(p)
 # Maintain the original soles, sockets, carapace seating and thin glowing cuts.
 protection=S(.010,.052,closest(surfaces,p))*S(.007,.044,hd)*S(.085,.20,z)
 dominant=max(v.groups,key=lambda q:q.weight) if v.groups else None
 if dominant is None:continue
 name=skin.vertex_groups[dominant.group].name;tag=name.removeprefix('furnace_hound_');b=bones.get(name)
 if b is None:continue
 delta=0.;ridge=0.;groove=0.
 if tag in ('body','neck'):
  # Tapered scapular ridges, sternum and the lower ribcage are distinct
  # volumes. A recessed flank helps the high pelvis read as a real joint.
  chest=P(y,z,-.37,.57,.16,.15)*front
  scap=P(y,z,-.30,.57,.18,.11)*side
  ribs=P(y,z,-.04,.49,.22,.13)*side
  waist=P(y,z,.23,.49,.15,.10)*side
  neck=P(y,z,-.45,.78,.12,.20)*(side+.40*up)
  ridge=G(z-(.65-.20*(y+.45)),0,.023)*P(y,z,-.39,.68,.20,.26)*side
  groove=G(z-(.57-.14*(y+.35)),0,.018)*P(y,z,-.29,.56,.21,.19)*side
  delta=.024*chest+.021*scap+.010*ribs-.015*waist+.012*neck+.010*ridge-.006*groove
  # A few tapered striations along the existing nape, not a fur card.
  flow=sin(54*y+21*z+3*ax)*P(y,z,-.44,.82,.13,.18)*side
  delta+=.0033*flow;backCount+=abs(delta*protection)>.0004
 elif tag=='head':
  # Stronger zygomatic arch, cheek hollow and tapered nasal bridge.
  # Sculpt only where the actual face plate and eye remain clear.
  cheek=P(y,z,-.77,.83,.16,.09)*side
  bridge=P(y,z,-.91,.84,.13,.11)*up
  temple=P(y,z,-.58,.96,.14,.12)*side
  muzzle=P(y,z,-.99,.80,.095,.07)*side
  delta=.018*cheek+.011*bridge-.010*temple-.008*muzzle
  headCount+=abs(delta*protection)>.0004
 elif tag.startswith(('leg','shin')) or tag.startswith('tail'):
  A=b.tail_local-b.head_local;L=A.length
  if L<.002:continue
  A.normalize();rel=p-b.head_local;t=rel.dot(A)/L;rad=rel-A*rel.dot(A)
  if not .02<t<.98 or rad.length<.001:continue
  along=S(.04,.22,t)*(1-S(.76,.97,t));front=max(0.,-rad.y/rad.length);medial=max(0.,rad.x/rad.length*(-1 if x>0 else 1))
  if tag.startswith('leg'):
   delta=(.021*G(t,.31,.26)*(.45+.55*front)-.009*G(t,.72,.14)*medial)*along
  elif tag.startswith('shin'):
   delta=(.010*G(t,.34,.20)*front-.006*G(t,.68,.18)*(1-front))*along
  else:
   delta=.0038*sin(27*t+atan2(rad.z,rad.x)*2)*along
  limbs+=abs(delta*protection)>.0004
 # Cool, basalt skin with warm furrows by the retained emissive fractures.
 # Preserve the actual hot core and keep the original tint in the seam.
 amount=max(-.022,min(.022,delta*protection))
 if abs(amount)>1e-6:v.co=p+n*amount;anatomy+=1;maxMove=max(maxMove,abs(amount))
 warm=G(hd,.019,.025);lit=.16*up+.10*max(0.,n.y)+.10*sat(ridge)+.07*max(0.,delta/.024)
 cool=mix(v0,'#352b42',.36+.14*(1-up))
 cool=mix(cool,'#937687',lit)
 cool=mix(cool,'#492940',.17*groove)
 cool=mix(cool,'#b76242',.29*warm)
 keep=S(.006,.018,hd)
 pig.data[v.index].color=(*grade(mix(v0,cool,keep),.91+.10*up),1);colorCount+=1
m.update()
# Refine the existing dark carapace/metal plates at the actual native location.
# Dense closed faces allow cutting shallow relief without altering the fitted rim.
carved=0;maxPlate=0.
for o in plates:
 m=o.data;original=[v.co.copy() for v in m.vertices];faces=[tuple(p.vertices) for p in m.polygons];idx=[p.material_index for p in m.polygons];lo,hi=bounds([o]);c=(lo+hi)*.5;isTop='dorsal' in o.name or 'tail seated' in o.name
 out=Vector((0,0,1)) if isTop else Vector((1 if c.x>0 else -1,0,0))
 if 'brow armor' in o.name:out=Vector((.55 if c.x>0 else -.55,-.47,.47)).normalized()
 if 'chased front limb armor' in o.name:out=Vector((.52 if c.x>0 else -.52,-.80,.12)).normalized()
 tree=BVHTree.FromPolygons(original,faces);mat=[p.material_index for p in m.polygons]
 dark={i for i,a in enumerate(m.materials) if a and 'quenched dark carapace' in a.name}
 assert dark
 bronze=bvh([o],lambda ob,p:p.material_index not in dark)
 # Rigid weights remain exact, including the original plate seating bone.
 weights=list(o.vertex_groups);assert len(weights)==1,(o.name,[q.name for q in weights])
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
 assert all(e.is_manifold for e in bm.edges),o.name
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
 weights[0].add(list(range(len(m.vertices))),1,'REPLACE')
 pg=m.color_attributes['Pigment'];changed=0
 for v in m.vertices:
  q=v.co.copy();hit,no,ix,dist=tree.find_nearest(q)
  if hit is None or mat[ix] not in dark or no.dot(out)<.30:continue
  if isTop:
   u=(q.x-c.x)/max(.02,(hi.x-lo.x)*.5);t=(q.y-lo.y)/max(.02,hi.y-lo.y)
  else:
   u=(q.y-c.y)/max(.02,(hi.y-lo.y)*.5);t=(q.z-lo.z)/max(.02,hi.z-lo.z)
  border=(1-S(.56,.89,abs(u)))*S(.08,.23,t)*(1-S(.78,.94,t))*S(.004,.014,closest(bronze,q))
  if border<.001:continue
  # A centered elongated swept chisel ridge, three unequal cuts and blackened
  # edge planes. Individual plate proportions determine the carving flow.
  crease=G(u-(.31-.49*t+.08*sin(6*t)),0,.074)*G(t,.52,.30)
  branch=G(u-(.12+.63*(t-.49)),0,.075)*G(t,.71,.18)
  notch=G(t-(.31+.12*u),0,.085)*G(u,.10,.50)
  keel=G(u-(-.18+.16*t),0,.20)*sin(pi*sat(t))
  shallow=(.0045*keel-.0034*crease-.0024*branch-.0017*notch)*border
  v.co+=out*shallow;maxPlate=max(maxPlate,abs(shallow));changed+=abs(shallow)>.0001
  old=tuple(pg.data[v.index].color[:3])
  col=mix(old,'#322b40',.28+.22*crease)
  col=mix(col,'#928399',.35*keel+.15*notch)
  col=mix(col,'#bc8060',.16*branch+.12*max(0.,1-abs(u)*2)*G(t,.3,.12))
  pg.data[v.index].color=(*grade(mix(old,col,border),.80+.25*keel),1)
 m.update();carved+=changed
# Ear cartilage, swept horns and layered tongue of flame retain original
# topology and all native outer bounds. Distinct dark fracture planes,
# amber inner folds and peach-hot inner flame are authored per constituent.
detail=0
for o in horns+ears+plume+jaw+claws:
 m=o.data;pg=m.color_attributes['Pigment'];lo,hi=bounds([o]);c=(lo+hi)*.5
 isHorn=o in horns;isEar=o in ears;isPlume=o in plume;isJaw=o in jaw;isClaw=o in claws
 for v in m.vertices:
  x,y,z=v.co;old=tuple(pg.data[v.index].color[:3]);t=sat((z-lo.z)/max(1e-5,hi.z-lo.z));u=sat((y-lo.y)/max(1e-5,hi.y-lo.y));n=v.normal
  if isHorn:
   ang=atan2(y-c.y,x-c.x);stripe=.5+.5*sin(32*t+2.3*ang);broad=.5+.5*sin(15*t+ang)
   col=mix('#282b3d','#6a5267',.26+.34*broad+.12*max(0,n.z))
   col=mix(col,'#b89581',.36*S(.76,.99,t)+.10*stripe)
  elif isEar:
   if 'inner' in o.name:col=mix('#91383c','#db8752',.33+.4*t+.17*max(0,-n.y))
   else:col=mix('#322b40','#765365',.21+.30*t+.24*max(0,n.z))
   col=mix(old,col,.68)
  elif isPlume:
   inner='inner flame' in o.name
   f=S(.13,.58,t)*(1-.32*S(.85,1,t))
   col=mix('#ff7330','#ffe6a0',.40+.31*f+.17*max(0,-n.y)) if inner else mix('#a32e1d','#ffad42',.42+.47*f+.08*max(0,n.z))
   col=mix(old,col,.75)
  elif isJaw:
   col=mix(old,'#3e3045',.46);col=mix(col,'#8c635f',.20*P(y,z,c.y,c.z,.15,.06)*max(0,abs(n.x)))
  else:
   col=mix('#44333e','#c19873',.26+.45*(1-t)+.12*max(0.,n.z))
  pg.data[v.index].color=(*grade(col,.88+.18*max(0,n.z)),1);detail+=1
 m.update()
assert anatomy>900 and limbs>300 and maxMove<.026 and .003<maxMove and headCount>35 and backCount>100,(anatomy,limbs,maxMove,headCount,backCount)
assert carved>400 and maxPlate<.006 and detail>2500,(carved,maxPlate,detail)
assert all(digest(bpy.data.objects[n])==h for n,h in intact.items())
assert all(digest(bpy.data.objects[n])==h for n,h in others.items())
assert all(digest(bpy.data.objects[n],False)==h for n,h in top.items())
assert all(b.matrix_local==rest[b.name] for b in rig.data.bones)
assert all(tuple(bpy.data.actions[n].frame_range)==r for n,r in clips.items())
newBounds=bounds(P0);drift=max(abs(a[k]-b[k]) for a,b in zip(oldBounds,newBounds) for k in range(3));assert abs(oldBounds[0].z-newBounds[0].z)<1e-6 and drift<.025
rig['furnace_hound_couture_v1']=True
audit=dict(continuousSkinVertices=len(skin.data.vertices),sculptedSkinVertices=anatomy,lupineHeadVertices=headCount,chestAndBackVertices=backCount,limbVertices=limbs,hotCoreVerticesExact=hotKept,maxSkinMotion=maxMove,carvedArmorPlates=len(plates),carvedPlateVertices=carved,maxPlateMotion=maxPlate,materialDetailVertices=detail,originalFittedPartsExact=len(intact),otherCreaturesExact=5,originalWeightsUVTopologyExact=True,originalFloorExact=True,maxBoundDrift=drift,bones=len(rest),clips=list(clips))
print('FURNACE HOUND COUTURE AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
