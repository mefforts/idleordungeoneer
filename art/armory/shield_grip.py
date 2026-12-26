"""Create a genuine shield handle in the existing posed fist, using actual native meshes.
The shield panel, sockets and authored arm motion are preserved. Old loose strips are replaced with a fitted wrist retention band."""
import bpy,sys,math,re,collections,json
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import pathmesh,mesh,rig,scene
P=rig.pose.bones
hand=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Sculpted carpus, thenar and metacarpal fan L'))
shield=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='weapons' and o.get('equip_slot')=='shield']
vis={o:(o.hide_viewport,o.hide_get()) for o in bpy.data.objects if o.type=='MESH'}
old=rig.animation_data.action;old_frame=scene.frame_current;tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.hide_set(False);rig.hide_viewport=False
def update():bpy.context.view_layer.update()
def pose(name,phase):
 a=bpy.data.actions[name];rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 start,end=a.frame_range;scene.frame_set(round(start+phase*(end-start)));update()
def show(objects):
 for o in vis:o.hide_set(o not in objects);o.hide_viewport=o not in objects
 update()
def local_data():
 dg=bpy.context.evaluated_depsgraph_get();dg.update();e=hand.evaluated_get(dg);m=e.to_mesh()
 I=(rig.matrix_world@P['weapon.L'].matrix).inverted();M=I@e.matrix_world
 d=collections.defaultdict(list)
 for v in hand.data.vertices:
  if v.index%4:continue
  g=max(((q.weight,hand.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
  if g[0]>.60 and re.match(r'(index|middle|ring|little|thumb)\.0[23]\.L',g[1]):d[g[1].split('.')[0]].append(tuple(M@m.vertices[v.index].co))
  elif g[0]>.65 and g[1]=='hand.L':d['palm'].append(tuple(M@m.vertices[v.index].co))
 e.to_mesh_clear()
 return {k:np.array(v) for k,v in d.items()}
show({hand})
poses=[]
for name,phase in [('Armory • shield stance',0),('Armory • shield stance',.5),('Armory • shield advance',.5),('Armory • shield riposte',.5)]:
 pose(name,phase);poses.append(local_data())
digits=['index','middle','ring','little','thumb']
assert all(all(len(q.get(d,[]))>25 for d in digits) for q in poses)
# A cylindrical pad follows the diagonal of the four phalanges. Optimize
# the local line, not the shield/world rig. End brackets are outside the fist.
def line(p):
 c=np.array(p[:3]);a=np.array([1,p[3],p[4]]);a/=np.linalg.norm(a);return c,a,p[5]
def distances(v,p):
 c,a,r=line(p);d=v-c;t=np.clip(d@a,-.058,.058)
 return np.linalg.norm(d-t[:,None]*a,axis=1)-r
def objective(p):
 loss=[]
 for q in poses:
  for k in digits:
   d=distances(q[k],p);err=np.sort(np.abs(d-.0008));n=max(4,round(len(d)*.14))
   loss.append(np.mean(err[:n])+4.7*np.sqrt(np.mean(np.maximum(-d-.0015,0)**2))+.0025*max(0,.10-np.mean((d>=-.0015)&(d<=.004))))
  if 'palm' in q:
   p0=distances(q['palm'],p);loss.append(5*np.sqrt(np.mean(np.maximum(-p0-.0015,0)**2)))
 return float(np.mean(loss))+.0007*abs(p[5]-.011)
p=[.000,-.023,.025,.55,.08,.011];bounds=[(-.012,.012),(-.044,-.004),(.008,.050),(.22,.95),(-.30,.40),(.0085,.0145)]
best=objective(p);print('HANDLE INITIAL',best,p,flush=True)
for scale in (1,.68,.40,.20,.10):
 for repeat in range(2):
  for i,step in enumerate((.006,.007,.006,.12,.1,.0018)):
   selected=p[i];v0=p[i]
   for sign in (-1,1):
    p[i]=max(bounds[i][0],min(bounds[i][1],v0+sign*step*scale));v=objective(p)
    if v<best:best=v;selected=p[i]
   p[i]=selected
print('HANDLE SOLVED',best,p,flush=True);assert best<.005,(best,p)
c,a,r=line(p);left,right=[Vector(c+a*u) for u in (-.063,.063)]
# Find actual native shield body so mounts do not float above the inner leaf.
pose('Armory • shield stance',0)
# Forearm axis is measured from the actual shield stance. Existing straps
# were separated from the panel; rebuild them as one properly attached brace.
lengths=[]
for name,phase in [('Armory • shield stance',0),('Armory • shield advance',.5),('Armory • shield riposte',.5)]:
 pose(name,phase)
 I0=(rig.matrix_world@P['weapon.L'].matrix).inverted()
 print('FOREARM LOCAL',name,[(n,list(I0@rig.matrix_world@P[n].head),list(I0@rig.matrix_world@P[n].tail)) for n in ('forearm.L','hand.L','upper_arm.L')],flush=True)
pose('Armory • shield stance',0)
panel=[o for o in shield if not re.search('rim|rivet|strap|inlay|filigree|gem|stud|emblem',o.name,re.I)]
assert panel;show(set(panel)|{hand});dg=bpy.context.evaluated_depsgraph_get();dg.update();I=(rig.matrix_world@P['weapon.L'].matrix).inverted()
V=[];F=[]
for o in panel:
 e=o.evaluated_get(dg);m=e.to_mesh();M=I@e.matrix_world;n=len(V)
 V.extend(M@v.co for v in m.vertices);F.extend(tuple(n+i for i in f.vertices) for f in m.polygons);e.to_mesh_clear()
 print('PANEL',o.name,flush=True)
tree=BVHTree.FromPolygons(V,F)
def anchor(end):
 for dx in (0,.007,-.007,.014,-.014):
  origin=end+Vector((dx,0,0));hit,normal,index,d=tree.ray_cast(origin,Vector((0,0,1)),.20)
  if hit is not None and d>.007:
   print('HANDLE PANEL ANCHOR',list(hit),d,flush=True);return hit+Vector((0,0,.002))
 raise AssertionError('No actual shield panel immediately ahead of fitted handle: '+str(end))
mounts=[anchor(e) for e in (left,right)]
# The padded diagonal bar is a distinct real, rigid component. Bronze gooseneck
# mount pieces sit beyond the skin contacts and terminate inside the native shell.
rest=rig.data.bones['weapon.L'].matrix_local
def G(v):return rest@Vector(v)
leather=next(o.data.materials[0] for o in shield if 'interior leather bracing strap' in o.name)
metal=next(o.data.materials[0] for o in shield if 'hammered perimeter rivet' in o.name)
bar=pathmesh('Shield • fitted hand grip — leather padded crossbar',[G(left),G(Vector(c)),G(right)],[r*.88,r,r*.88],[r*.88,r,r*.88],leather,'weapons','shield','weapon.L',steps=28,n=20)
for i,(end,mount) in enumerate(zip((left,right),mounts)):
 mid=end.lerp(mount,.42);mid.z+=.005
 pathmesh('Shield • fitted hand grip — forged mount '+str(i),[G(end),G(mid),G(mount)],[r*.70,.0075,.011],[r*.70,.0075,.008],metal,'weapons','shield','weapon.L',steps=18,n=16)
 # Cast ferrule at both ends; decorative only outside the fingertips.
 outward=Vector(a)*(1 if i else -1);q=end-outward*.002
 pathmesh('Shield • fitted grip collar '+str(i),[G(q-outward*.005),G(q),G(q+outward*.004)],[r*1.03,r*1.10,r*.98],[r*1.03,r*1.10,r*.98],metal,'weapons','shield','weapon.L',steps=8,n=20)
# Replace the four free-floating legacy strips with an actual flexible
# shield-to-wrist retention band. Both cast anchors remain rigid to weapon.L,
# the leather retention band follows the native left hand via weighted deformation.
pose('Armory • shield stance',0)
W=rig.matrix_world@P['weapon.L'].matrix;I=W.inverted()
fore=P['hand.L'];tail=I@rig.matrix_world@fore.head;head=I@rig.matrix_world@fore.tail
axis=(head-tail).normalized();center=tail.lerp(head,.42)
behind=Vector((0,0,-1));behind=(behind-axis*behind.dot(axis)).normalized()
across=axis.cross(behind).normalized()
# Measure all three existing wearable kits at the actual wrist section.
# Asymmetric padded cross-section accommodates the armored gauntlets.
candidates=[o for o in vis if o.get('asset_set') in ('base','wayfarer','oathbound','riftwarden') and (o==hand or any(x in o.name.lower() for x in ('dorsal','knuckle cap','sewn leather welt'))) and any(g.name=='hand.L' for g in o.vertex_groups)]
print('BRACE SURFACES',[o.name for o in candidates],flush=True)
radius_side=.032;radius_back=.023
for kit in ('wayfarer','oathbound','riftwarden'):
 objects=[o for o in candidates if o.get('asset_set') in ('base',kit)];show(set(objects))
 dg=bpy.context.evaluated_depsgraph_get();dg.update();q=[]
 for o in objects:
  e=o.evaluated_get(dg);m=e.to_mesh();M=I@e.matrix_world
  for v in m.vertices:
   d=M@v.co-center
   if abs(d.dot(axis))<.012 and d.length<.105:q.append((abs(d.dot(across)),d.dot(behind)))
  e.to_mesh_clear()
 if q:
  a,b=np.percentile(np.asarray(q),99,axis=0);radius_side=max(radius_side,float(a)+.0035);radius_back=max(radius_back,float(b)+.004)
  print('BRACE SECTION',kit,len(q),a,b,flush=True)
# Cap the padded cuff only if the native section is within a plausible
# wrist-size range. Exceptionally large/colliding armor must be redesigned.
assert radius_side<.070 and radius_back<.070,(radius_side,radius_back)
print('BRACE RADII',radius_side,radius_back,flush=True)
# Arc runs around the side of the cuff away from the shield. The leads
# are separate flexible spans which do not constrain the existing arm motion.
arc=[center+across*(radius_side*math.sin(math.pi*(i/24-.5)))+behind*(radius_back*math.cos(math.pi*(i/24-.5))) for i in range(25)]
mount_a,mount_b=anchor(arc[0]),anchor(arc[-1])
# Shape the two leads outside the wrist section. Ends attach to actual leaf
# intersections, not a fixed plane; at the cuff they turn organically.
def lead(a,b,i):
 t=i/12;u=t*t*(3-2*t)
 p=a.lerp(b,t)
 p+=across*((-1 if a==mount_a else 1)*.010*math.sin(math.pi*t))
 return p,u
lead_a=[lead(mount_a,arc[0],i) for i in range(12)]
lead_b=[lead(mount_b,arc[-1],i) for i in range(11,-1,-1)]
samples=lead_a+[(q,1.) for q in arc]+lead_b
# Inverse-skin the sculpted posed ribbon to native rest coordinates, using
# the same linear blend that the strap's own armature modifier evaluates.
D={n:P[n].matrix@rig.data.bones[n].matrix_local.inverted() for n in ('weapon.L','hand.L')}
world_to_rig=rig.matrix_world.inverted()
V=[];F=[];UV=[];weights=[]
for i,(q,w) in enumerate(samples):
 t=(samples[min(len(samples)-1,i+1)][0]-samples[max(0,i-1)][0]).normalized()
 normal=t.cross(axis).normalized()
 M=D['weapon.L']*(1-w)+D['hand.L']*w
 inv=M.inverted()
 half_width=.0105 if .02<w<.98 else .012
 for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
  qp=q+axis*(u*half_width)+normal*(v*.0025)
  V.append(inv@(world_to_rig@(W@qp)));UV.append((i/(len(samples)-1),(u+1)/2))
  weights.append({'weapon.L':1-w,'hand.L':w})
for i in range(len(samples)-1):
 for j in range(4):F.append((4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j))
F.extend([(3,2,1,0),tuple(range(4*(len(samples)-1),4*len(samples)))])
brace=mesh('Shield • flexible fitted wrist retention leather',V,F,leather,'weapons','shield',weights,UV,closed=True)
for md in brace.modifiers:
 if md.type=='ARMATURE':md.use_deform_preserve_volume=False
# Anchors are original bronze cast fittings, independently attached to
# the native leaf. They bridge neither the skin nor any unmodeled void.
for i,m in enumerate((mount_a,mount_b)):
 pathmesh('Shield • cast wrist retention mounting foot '+str(i),[G(m-Vector((0,0,.012))),G(m-Vector((0,0,.005))),G(m+Vector((0,0,.003)))],[.010,.015,.012],[.009,.013,.012],metal,'weapons','shield','weapon.L',steps=10,n=18)
for o in shield:
 if 'interior leather bracing strap' in o.name:
  vis.pop(o,None);bpy.data.objects.remove(o,do_unlink=True)
# Check the newly fitted skin has meaningful contributions from both
# actual bones and the pad stays aligned with the hand across the native clips.
assert set(g.name for g in brace.vertex_groups)=={'weapon.L','hand.L'}
show({brace,bar,hand})
for name,phase in [('Armory • shield stance',0),('Armory • shield advance',.5),('Armory • shield riposte',.5)]:
 pose(name,phase);dg=bpy.context.evaluated_depsgraph_get();dg.update();e=brace.evaluated_get(dg);m=e.to_mesh()
 J=(rig.matrix_world@P['weapon.L'].matrix).inverted();points=[J@e.matrix_world@v.co for v in m.vertices]
 # Both mounted ends must remain at the original shield surface even as
 # the middle moves with the hand.
 dist_a=(sum(points[:4],Vector())/4-mount_a).length;dist_b=(sum(points[-4:],Vector())/4-mount_b).length
 total=sum((sum(points[4*i:4*i+4],Vector())/4-sum(points[4*(i+1):4*(i+1)+4],Vector())/4).length for i in range(len(samples)-1))
 assert max(dist_a,dist_b)<.002 and .10<total<.70,(name,dist_a,dist_b,total)
 lengths.append(total)
 print('ACTUAL FLEXIBLE BRACE',name,'mount drift',dist_a,dist_b,'arc length',total,flush=True);e.to_mesh_clear()
assert max(lengths)/min(lengths)<1.15,lengths
for _,q in enumerate(poses):
 print('HANDLE CONTACT',json.dumps({k:{'near':round(float(np.min(np.abs(distances(q[k],p)))),5),'fraction':round(float(np.mean((distances(q[k],p)>=-.0015)&(distances(q[k],p)<=.004))),3),'depth':round(float(np.min(distances(q[k],p))),5)} for k in digits}),flush=True)
for o,(hv,hs) in vis.items():o.hide_viewport=hv;o.hide_set(hs)
for t,m in tracks:t.mute=m
rig.animation_data.action=old
if old and getattr(old,'slots',None):rig.animation_data.action_slot=old.slots[0]
scene.frame_set(old_frame);update()
scene['shield_fitted_handle']='Original diagonal leather crossbar optimized against deformed left-fist surface; mounts intersect native shield panel.'
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
