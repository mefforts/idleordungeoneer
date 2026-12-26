"""Original anime-stylized adventurer strand and gaze sculpture.
Retain the established identity, eyes, fitted headgear and facial rig. Refine
the major locks into flatter tapered planes, add six physical tapered strands
seated in the original locks, and paint iris radial fibers and orbital planes.
No new character, no facial control or equipment change.
"""
import bpy,bmesh,sys,hashlib,struct,json,math
from pathlib import Path
from mathutils import Vector
from math import exp,sin,cos,pi,atan2,sqrt
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import rig,scene,mesh
assert rig.get('visage_ink_v1') and not rig.get('strand_gaze_v1')
oldact=rig.animation_data.action;oldframe=scene.frame_current;tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def sat(t):return max(0.,min(1.,t))
def S(a,b,t):t=sat((t-a)/(b-a));return t*t*(3-2*t)
def G(x,c,w):return exp(-((x-c)/w)**2)
def O(x,z,cx,cz,rx,rz):return G(x,cx,rx)*G(z,cz,rz)
def sig(o,geo=True):
 h=hashlib.sha256()
 for v in o.data.vertices:
  if geo:h.update(struct.pack('<3f',*v.co))
  for q in v.groups:h.update(struct.pack('<If',q.group,q.weight))
  h.update(b'\xff')
 for p in o.data.polygons:h.update(struct.pack('<II',len(p.vertices),p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 if o.data.uv_layers.active:
  for q in o.data.uv_layers.active.data:h.update(struct.pack('<2f',*q.uv))
 return h.hexdigest()
head=next(o for o in bpy.data.objects if o.type=='MESH' and 'continuous craniofacial sculpture' in o.name)
locks=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='base' and o.get('equip_slot')=='hair' and o.name.startswith('Hair • ') and 'close crown' not in o.name.lower()]
irises=[o for o in bpy.data.objects if o.type=='MESH' and 'Jade iris • convex cropped limbus' in o.name]
assert len(locks)==42 and len(irises)==2
targets=locks+irises+[head];before={o.name:sig(o,False) for o in targets}
other={o.name:sig(o) for o in bpy.data.objects if o.type=='MESH' and o not in targets}
rest={b.name:b.matrix_local.copy() for b in rig.data.bones};assert len(rest)==213
clips={a.name:tuple(a.frame_range) for a in bpy.data.actions if a.name.startswith(('Armory •','Attack •','Defeat •','Evade •','Guard •','Idle •','Run •'))};assert len(clips)==21
def paint(pig,i,rgb):
 old=pig.data[i].color;old[:3]=[max(.002,min(.97,v)) for v in rgb];pig.data[i].color=old
pivot=Vector((0,.013,1.722))
allMoves=0;maxHair=0.;frames={}
for o in locks:
 v=o.data.vertices;pig=o.data.color_attributes.get('Pigment');assert pig and len(v)%32==0
 n=len(v)//32;centers=[sum((v[i*32+j].co for j in range(32)),Vector())/32 for i in range(n)]
 order=list(range(n));reverse=centers[0].z<centers[-1].z
 if reverse:order.reverse()
 seed=(sum(ord(q) for q in o.name)%57)/57;silver='silver' in o.name.lower();split='split' in o.name.lower()
 rel=[]
 for idx,i in enumerate(order):
  u=idx/max(1,n-1);c=centers[i]
  tang=(centers[order[min(n-1,idx+1)]]-centers[order[max(0,idx-1)]]).normalized()
  out=c-pivot;out-=tang*tang.dot(out)
  if out.length<1e-6:out=Vector((0,-1,0));out-=tang*tang.dot(out)
  out.normalize();side=tang.cross(out).normalized()
  sect=[v[i*32+j].co-c for j in range(32)]
  width=max(.0001,max(abs(q.dot(side)) for q in sect));depth=max(.0001,max(abs(q.dot(out)) for q in sect))
  midColor=tuple(pig.data[i*32+max(range(32),key=lambda j:sect[j].dot(out))].color)
  rel.append((c,tang,out,side,width,depth,midColor))
  for j,q in enumerate(sect):
   lat=q.dot(side)/width;rad=q.dot(out)/depth;outer=S(.18,.72,rad)
   envelope=S(.06,.24,u)*(1-S(.78,.99,u))
   # Flatten the high tubular crest into one broad swept outer plane,
   # then chisel two tapered partings, staggered on independent locks.
   flatten=-.00115*G(lat,0,.34)*outer*envelope
   shoulder=.00060*G(abs(lat),.51,.18)*outer*envelope
   t1=-.39+.18*sin(u*pi+seed);t2=.28-.14*sin(pi*u*1.17+.6*seed)
   ridge=(.00045*G(lat,t1+.10,.10)-.00068*G(lat,t1,.08)-.00050*G(lat,t2,.08))*outer*envelope
   delta=(flatten+shoulder+ridge)*(.57 if split else 1)
   # Slightly turn each taper out of a uniform cylindrical section.
   lateral=.00060*sin(pi*u)**1.5*sin(u*4.3+seed*4.8)*outer*(1-abs(lat))
   v[i*32+j].co+=out*delta+side*lateral
   d=math.hypot(delta,lateral);allMoves+=d>1e-6;maxHair=max(maxHair,d)
   current=tuple(pig.data[i*32+j].color[:3])
   # One brushed satin sheen along the major plane, then narrow contrast
   # lines; preserve selected hair hue via a luminance-only pigment factor.
   sheen=G(lat,-.12+.23*sin(pi*u+seed*2),.33)*G(u,.43+.12*seed,.24)*outer
   low=G(lat,t1,.10)*envelope*outer+G(lat,t2,.10)*envelope*outer
   end=S(.66,.96,u)
   f=.89+.29*sheen-.13*low-.07*end
   if silver:f=.91+.20*sheen-.10*low-.04*end
   paint(pig,i*32+j,[x*f for x in current])
 o.data.update();frames[o.name]=rel
totalHair=sum(len(o.data.vertices) for o in locks)
print('HAIR SHAPING',allMoves,totalHair,maxHair,flush=True)
assert allMoves>totalHair*.24 and 0.0006<maxHair<.003
# Six small actual closed taper volumes attach at outer portions of the
# original locks. Their cross-sections flatten like anime hair blades, not
# uniform wire curves. No sprite, alpha hair card or duplicate large lock.
specs=[('Hair • crown sweep A',-1),('Hair • crown sweep B',1),('Hair • right fringe',1),('Hair • left temple',-1),('Hair • silver underside',1),('Hair • center nape',1)]
new=[];material=bpy.data.materials['Oathbound • charcoal ink hair, directional lacquer']
for index,(name,sign) in enumerate(specs):
 frame=frames[name];n=len(frame)
 def at(t):
  f=sat(t)*(n-1);i=min(n-2,int(f));s=f-i;a,b=frame[i],frame[i+1]
  return [a[j].lerp(b[j],s) if j<4 else a[j]*(1-s)+b[j]*s if j<6 else tuple(x*(1-s)+y*s for x,y in zip(a[j],b[j])) for j in range(7)]
 N=12;M=26;V=[];F=[];UV=[];C=[]
 for i in range(M+1):
  t=i/M;u=.54+.46*min(1,t/.89)
  c,tang,out,side,w,d,color=at(u);tang.normalize();out.normalize();side.normalize()
  # Start inside the host lock; the strand emerges and splits diagonally
  # close to its final tip, continuing only a few millimeters.
  spread=S(.12,.75,t);extension=max(0,(t-.87)/.13)*(.0065+.0018*(index%3))
  p=c+side*(sign*w*(.36+.23*spread))+out*(d*(.57+.33*spread)+.0019*spread)+tang*extension
  width=.00035+.0020*sin(pi*t)**.75*(1+.13*(index%2))
  depth=.00024+.00075*sin(pi*t)**.67
  if i==M:width=.00016;depth=.00012
  for j in range(N):
   a=j/N*2*pi;v=p+side*(width*cos(a))+out*(depth*sin(a))
   V.append(tuple(v));UV.append((j/N,t));grade=.92+.16*max(0,sin(a))*sin(pi*t)
   C.append(tuple(max(.003,min(.95,c*grade)) for c in color[:3])+(1.,))
 for i in range(M):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;F.append((a,b,b+N,a+N))
 F.extend([tuple(reversed(range(N))),tuple(M*N+j for j in range(N))])
 ob=mesh('Hair • physically tapered loose strand '+str(index+1),V,F,material,'base','hair','head',UV,C,closed=True)
 bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges);bm.free();new.append(ob)
assert len(new)==6
# Actual iris from the retained seated corneal geometry. Rich radial fiber
# pigment in a darker limbal ring and brighter lower iris, maintaining
# every vertex and expression weight and the established customizable hue.
# The retained irises use a genuine packed, radially painted texture,
# not vertex colors. Refine that existing image rather than replacing it.
import numpy as np
irisV=sum(len(o.data.vertices) for o in irises);irisMaps=0
materials={m for o in irises for m in o.data.materials}
assert len(materials)==1
for material in materials:
 nt=material.node_tree;bs=nt.nodes.get('Principled BSDF')
 node=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and n.outputs['Color'].is_linked)
 original=node.image;w,h=original.size;assert w>=64 and h>=64,(original.name,w,h)
 px=np.zeros(w*h*4,dtype=np.float32);original.pixels.foreach_get(px);px=px.reshape(h,w,4)
 x,y=np.meshgrid(np.linspace(-1,1,w,dtype=np.float32),np.linspace(-1,1,h,dtype=np.float32))
 r=np.sqrt(x*x+y*y);angle=np.arctan2(y,x)
 def sm(a,b,v):
  t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
 band=sm(.22,.43,r)*(1-sm(.77,.97,r))
 fibers=(.5+.5*np.sin(31*angle+4.1*r+.38*np.sin(9*angle)))**1.7
 lower=np.exp(-((y+.40)/.37)**2)*np.exp(-((r-.61)/.30)**2)
 upper=np.exp(-((y-.54)/.38)**2)*np.exp(-((r-.59)/.46)**2)
 factor=(.99+.15*band*fibers+.14*lower-.09*upper-.08*sm(.79,1.02,r))
 # The original pupil, limbus and pigment colors are retained.
 mask=sm(.03,.12,np.max(px[:,:,:3],axis=2))*sm(.18,.31,r)*(1-sm(.94,1.04,r))
 newPixels=px.copy();newPixels[:,:,:3]=np.clip(px[:,:,:3]*(1+(factor-1)*mask)[:,:,None],0,1)
 im=bpy.data.images.new('Oathbound • jade radial iris refined',width=w,height=h,alpha=True)
 im.colorspace_settings.name=original.colorspace_settings.name
 im.pixels.foreach_set(newPixels.reshape(-1));im.update();im.pack();assert im.packed_file
 node.image=im;irisMaps+=1
 print('ORIGINAL IRIS MAP REFINED',original.name,w,h,int(np.count_nonzero(np.abs(newPixels-px)>.001)),flush=True)
# Subtle connected cheek and chin planes and painted lower orbital detail.
# Keep the previously ray-fitted eye/mouth/ear geometry entirely untouched.
m=head.data;p=m.color_attributes.get('Pigment');assert p
skinV=0;maxSkin=0.
for v in m.vertices:
 x,y,z=v.co;ax=abs(x);sgn=1 if x>=0 else -1;front=S(.025,.057,-y)
 if front<=0 or not 1.574<z<1.725:continue
 cheek=O(ax,z,.045,1.643,.017,.011)*front
 under=O(ax,z,.039,1.663,.019,.0052)*front
 jaw=O(ax,z,.043,1.594,.015,.011)*front
 ala=O(ax,z,.015,1.643,.0058,.0065)*front
 lip=O(x,z,0,1.6057,.013,.0032)*front
 # Sculpt outside the ray-fitted ink and beyond the ocular aperture only.
 delta=Vector((-sgn*.00083*jaw,-.00115*cheek+.00068*jaw,0))
 v.co+=delta;maxSkin=max(maxSkin,delta.length);skinV+=delta.length>1e-6
 color=tuple(p.data[v.index].color[:3])
 rgb=[color[i]+(.015,.007,.002)[i]*cheek-(.024,.020,.012)[i]*under-(.016,.014,.008)[i]*ala-(.005,.012,.011)[i]*lip for i in range(3)]
 paint(p,v.index,rgb)
m.update()
print('FACE SHAPING',irisV,irisMaps,skinV,maxSkin,flush=True)
assert irisV>80 and irisMaps==1 and skinV>100 and maxSkin<.002
assert all(sig(o,False)==before[o.name] for o in targets)
assert all(sig(bpy.data.objects[name])==v for name,v in other.items())
assert all(b.matrix_local==rest[b.name] for b in rig.data.bones)
assert all(tuple(bpy.data.actions[k].frame_range)==v for k,v in clips.items())
rig['strand_gaze_v1']=True
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe)
for t,m in tracks:t.mute=m
bpy.context.view_layer.update()
print('NATIVE STRAND GAZE AUDIT '+json.dumps(dict(locks=len(locks),shapedHairVertices=allMoves,totalHairVertices=totalHair,maxHairMotion=maxHair,newClosedStrands=len(new),irisNativeVertices=irisV,irisPigmentVertices=irisV,refinedIrisMaps=irisMaps,connectedSkinVertices=skinV,maxSkinMotion=maxSkin,otherMeshesExact=len(other),originalWeightsUVTopologyExact=True,bones=len(rest),clips=len(clips))),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
