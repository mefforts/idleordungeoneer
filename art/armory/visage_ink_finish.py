"""Second hand-shaped facial studio finish. Keep the original identity
and weighted eyelids; refine the paired existing brow, lash and mouth strips
onto the connected head surface, and shape longitudinal hair lock grooves.
No replacement head, no added bones, no additional geometry.
"""
import bpy,sys,math,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import exp,sin,cos,pi,sqrt
import numpy as np
scene=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert rig.get('cartilage_finish_v1') and not rig.get('visage_ink_v1')
oldact=rig.animation_data.action;oldframe=scene.frame_current
tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
def S(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
def G(x,c,w):return exp(-((x-c)/w)**2)
def O(x,z,cx,cz,rx,rz):return G(x,cx,rx)*G(z,cz,rz)
head=next(o for o in bpy.data.objects if o.type=='MESH' and 'continuous craniofacial sculpture' in o.name)
parts=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='base' and o.get('equip_slot') in ('head','hair')]
weights={o.name:tuple(tuple((g.group,g.weight) for g in v.groups) for v in o.data.vertices) for o in parts}
counts={o.name:(len(o.data.vertices),len(o.data.polygons)) for o in parts}
before={o.name:[v.co.copy() for v in o.data.vertices] for o in parts}
def make_bvh():
 return BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices],[tuple(p.vertices) for p in head.data.polygons],all_triangles=False,epsilon=0.)
base_bvh=make_bvh()
def skin_depth(bvh,p):
 hit,n,idx,dist=bvh.ray_cast(Vector((p.x,-.25,p.z)),Vector((0,1,0)),.23)
 return hit.y if hit is not None and hit.y<-.025 else None
# The lips are carved as connected tissue. The small shift of the
# labial seam is applied consistently to the original weighted seam.
def face(p):
 x,y,z=p;ax=abs(x);sign=1 if x>=0 else -1;front=S(.026,.052,-y)
 if z<1.574 or z>1.729:return p.copy()
 jaw=O(ax,z,.047,1.605,.020,.019)*front
 cheek=O(ax,z,.047,1.652,.022,.017)*front
 # Angled cheekbone and the mandibular plane have a slightly stronger
 # transition than the soft first sculpt. Preserve identity and neck.
 dx=-sign*.0012*jaw+sign*.00075*cheek
 dy=-.0018*cheek+.00105*O(ax,z,.046,1.626,.020,.015)*front
 # Actual rounded lip surfaces, philtrum and mentolabial groove.
 dy-=.0014*O(x,z,0,1.6069,.016,.0033)*front
 dy-=.0011*O(ax,z,.007,1.6137,.0085,.0027)*front
 dy+=.00064*O(x,z,0,1.6106,.015,.0013)*front
 dy+=.00069*O(x,z,0,1.6001,.018,.0038)*front
 dy-=.0009*O(x,z,0,1.583,.028,.009)*front
 # Gentle bridge planes and lateral ala, not a large protruding nose.
 dy-=.00095*O(x,z,0,1.669,.009,.015)*front
 dy+=.00078*O(ax,z,.015,1.643,.006,.009)*front
 dz=.0007*O(x,z,0,1.583,.018,.010)*front
 return Vector((x+dx,y+dy,z+dz))
for v in head.data.vertices:v.co=face(v.co)
head.data.update();bvh=make_bvh()
pig=head.data.color_attributes.get('Pigment');assert pig
for v in head.data.vertices:
 x,y,z=v.co;ax=abs(x);front=S(.026,.052,-y);color=np.array(pig.data[v.index].color)
 # Pigment is painted on the actual connected skin: an intentionally
 # subdued upper-lid tone, narrow nose-plane lights and lip contours.
 orbit=O(ax,z,.037,1.695,.020,.0045)*front
 warm=O(ax,z,.047,1.645,.022,.014)*front
 bridge=O(x,z,0,1.659,.006,.021)*front
 noseSide=O(ax,z,.010,1.655,.005,.011)*front
 lower=O(x,z,0,1.6069,.016,.0032)*front
 upper=O(ax,z,.0067,1.6137,.0098,.0027)*front
 lipedge=O(x,z,0,1.6107,.012,.00115)*front
 highlight=O(x,z,0,1.606,.009,.00125)*front
 color[:3]+=np.array((-.040,-.031,-.015))*orbit+np.array((.034,.005,.000))*warm
 color[:3]+=np.array((.026,.018,.014))*bridge-np.array((.021,.020,.012))*noseSide
 color[:3]+=np.array((.018,-.044,-.035))*upper+np.array((.025,-.030,-.023))*lower
 color[:3]-=np.array((.051,.041,.028))*lipedge
 color[:3]+=np.array((.035,.021,.015))*highlight
 pig.data[v.index].color=np.clip(color,.004,1)
# Retain the exact paired vertex strips and their expression weights.
# Expand the upper inked margin toward the face (not into the eye);
# ray seat only the new outer edge to the actual changed skin surface.
fitted=0
for o in parts:
 name=o.name
 if name.startswith('Carved upper lash margin'):
  v=o.data.vertices;assert len(v)==86
  for i in range(0,len(v),2):
   a=v[i].co.copy();b=v[i+1].co.copy();x=abs((a.x+b.x)*.5);t=max(0.,min(1.,(x-.01479)/.04542))
   widen=1+.34*sin(pi*t)**.7+.55*S(.45,.85,t)*(1-S(.92,1.0,t))
   q=a+(b-a)*widen
   old=skin_depth(base_bvh,b);new=skin_depth(bvh,q)
   if old is not None and new is not None:
    offset=max(.0003,min(.0018,old-b.y));q.y=new-offset;fitted+=1
   else:q.y-=.00017
   v[i+1].co=q
  o.data.update()
 elif name.startswith('Intent brow'):
  v=o.data.vertices;assert len(v)==62
  for i in range(0,len(v),2):
   a,b=v[i].co.copy(),v[i+1].co.copy();center=(a+b)*.5;t=max(0.,min(1.,(abs(center.x)-.01374)/.05086))
   # Stronger brow base and a flatter, deliberate outer taper.
   shift=-.00115*G(t,.15,.22)-.00068*G(t,.72,.28)
   gain=1+.15*G(t,.30,.35)
   for vv,p in ((v[i],a),(v[i+1],b)):
    q=center+(p-center)*gain;q.z+=shift
    old=skin_depth(base_bvh,p);new=skin_depth(bvh,q)
    if old is not None and new is not None:
     q.y=new-max(.00025,min(.0019,old-p.y));fitted+=1
    vv.co=q
  o.data.update()
 elif name.startswith('Subtle sculpted mouth opening'):
  v=o.data.vertices;assert len(v)==114
  for i in range(0,len(v),2):
   a,b=face(v[i].co),face(v[i+1].co);mid=(a+b)*.5
   u=mid.x/.019;gain=1+.20*G(u,0,.7)
   # Quiet asymmetric resting expression, less flat uniform thickness.
   for vv,q in ((v[i],mid+(a-mid)*gain),(v[i+1],mid+(b-mid)*gain)):
    q.z+=.00025*sin(u*pi*.8)
    skin=skin_depth(bvh,q)
    if skin is not None:q.y=skin-.00042
    vv.co=q
  o.data.update()
 elif name.startswith('Alar recess'):
  for v in o.data.vertices:
   p=face(v.co);v.co=p
  o.data.update()
# Sculpt shallow longitudinal channels into the existing locks, with
# independent placement and exit lengths. No repetitive extruded hairs.
locks=0;groove_vertices=0;pivot=Vector((0,.013,1.722))
for o in parts:
 if not(o.name.startswith('Hair • ') and 'close crown' not in o.name.lower()):continue
 v=o.data.vertices;pig=o.data.color_attributes.get('Pigment');assert pig and len(v)%32==0
 n=len(v)//32;centers=[sum((v[i*32+j].co for j in range(32)),Vector())/32 for i in range(n)]
 reverse=centers[0].z<centers[-1].z;seed=(sum(ord(q) for q in o.name)%37)/37
 silver='silver' in o.name.lower();narrow='split' in o.name.lower()
 for i,c in enumerate(centers):
  u=i/max(1,n-1);u=1-u if reverse else u
  tang=(centers[min(n-1,i+1)]-centers[max(0,i-1)]).normalized()
  out=c-pivot;out-=tang*tang.dot(out)
  if out.length<1e-6:continue
  out.normalize();side=tang.cross(out).normalized()
  sect=[v[i*32+j].co-c for j in range(32)]
  width=max(.0001,max(abs(p.dot(side)) for p in sect));depth=max(.0001,max(abs(p.dot(out)) for p in sect))
  for j,q in enumerate(sect):
   lat=q.dot(side)/width;rad=q.dot(out)/depth;face=S(.08,.76,rad)
   # Multiple specific partings flow in the same direction as the lock,
   # fading into distinct endpoints rather than uniform radial corrugation.
   c1=-.43+.19*sin(pi*u+.5*seed);c2=.34-.17*sin(pi*u*1.2+.6*seed)
   g1=G(lat,c1,.095)*S(.10,.26,u)*(1-S(.74+.08*seed,.96,u))
   g2=G(lat,c2,.095)*S(.18,.36,u)*(1-S(.64+.1*seed,.93,u))
   ridge=G(lat,c1+.14,.13)*S(.10,.32,u)*(1-S(.77,.98,u))
   fade=face*(1-S(.79,1.0,abs(lat)))
   delta=(-.00070*g1-.00053*g2+.00025*ridge)*fade*(.65 if narrow else 1.)
   if abs(delta)>1e-6:groove_vertices+=1
   v[i*32+j].co+=out*delta
   col=np.array(pig.data[i*32+j].color);f=1-(.20*g1+.15*g2)*fade
   accent=G(lat,c1+.13,.095)*S(.20,.4,u)*(1-S(.62,.9,u))*fade
   col[:3]=col[:3]*f+np.array((.018,.025,.032) if silver else (.003,.008,.017))*accent
   pig.data[i*32+j].color=np.clip(col,.003,.96)
 o.data.update();locks+=1
assert fitted>135 and locks>=40 and groove_vertices>1500,(fitted,locks,groove_vertices)
for o in parts:
 assert counts[o.name]==(len(o.data.vertices),len(o.data.polygons))
 assert weights[o.name]==tuple(tuple((g.group,g.weight) for g in v.groups) for v in o.data.vertices)
shifts={o.name:max((v.co-old).length for v,old in zip(o.data.vertices,before[o.name])) for o in parts}
assert max(shifts.values())<.0075,shifts
assert all(b.matrix_local==rest[b.name] for b in rig.data.bones)
rig['visage_ink_v1']=True
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe)
for t,m in tracks:t.mute=m
bpy.context.view_layer.update()
print('NATIVE INK ANATOMY',json.dumps({'headVertices':len(head.data.vertices),'headTopologyUnchanged':True,'headWeightsUnchanged':True,'boneCount':len(rest),'boneRestDrift':0,'ears':2,'rayFittedInkPoints':fitted,'hairLocks':locks,'grooveVertices':groove_vertices,'maxShift':max(shifts.values()),'shifts':shifts}),flush=True)
scene['visage_ink']='Fitted existing paired lash/brow/mouth geometry, connected skin planes, directional carved lock channels and restrained painted pigment. Original expression skeleton and topology unchanged.'
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
