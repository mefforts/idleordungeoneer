"""Fit the original Burial Court garments over their animated anatomical surfaces.

Work in panel coordinates, transferring every correction to both sides of each
thick UV-identified cloth pair. Keep the original binding, cuts, actions and
skeleton. The 3D cloth in the game is one skinned object, including its embroidery.
Run once on the retained native hip-clearance master in Blender 5.
"""
import bpy, math, sys, json, hashlib, struct, numpy as np
from collections import defaultdict
from math import sin,cos,exp,pi
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'overgrowth'))
import sculpt_kit as sk
scene=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
rigs=[r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')]
rig=next(r for r in rigs if r['creature']=='bone_thrall')
assert len(rigs)==6 and len(rig.data.bones)==44 and rig.get('hip_cloth_contact_corrective_v1')
assert not rig.get('burial_court_tailoring')
sk.COL=rig.users_collection[0];sk.RIG=rig;sk.PREFIX='bone_thrall';sk.PARTS=[]
parts=[o for o in rig.children_recursive if o.type=='MESH']
apron=next(o for o in parts if 'long front burial apron' in o.name.lower())
hip=next(o for o in parts if 'split hip shroud' in o.name.lower())
mantle=next(o for o in parts if 'over-the-shoulder funeral mantle' in o.name.lower())
belt=next(o for o in parts if 'funeral belt' in o.name.lower())
panels=(apron,hip,mantle)
colliders=[o for o in parts if any(s in o.name.lower() for s in ('curved femur shaft','paired distal femoral condyles','heavy triangular tibia','independent fibula','humerus with deltoid ridge','separate radius','separate ulna','triangular shoulder blade','individually curved rib'))]
leg=[o for o in colliders if any(s in o.name.lower() for s in ('curved femur shaft','paired distal femoral condyles','heavy triangular tibia','independent fibula'))]
assert len(leg)>=8
def signature(o,full=True):
 h=hashlib.sha256();m=o.data
 for v in m.vertices:
  if full:h.update(struct.pack('<3f',*v.co))
  for a in v.groups:h.update(struct.pack('<If',a.group,a.weight))
 for p in m.polygons:
  h.update(struct.pack('<I',p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 for uv in m.uv_layers:
  for d in uv.data:h.update(struct.pack('<2f',*d.uv))
 for g in m.materials:h.update(g.name.encode())
 for k in o.vertex_groups:h.update(k.name.encode())
 if full:
  for a in m.color_attributes:
   for v in a.data:h.update(struct.pack('<4f',*v.color))
 return h.digest()
orig={o.name:signature(o,o not in panels) for r in rigs for o in r.children_recursive if o.type=='MESH'}
allclips=sorted(a.name for a in bpy.data.actions if any(a.name.startswith(r['creature']+' • ') for r in rigs))
clips=[bpy.data.actions[k] for k in allclips if k.startswith('bone_thrall • ')]
assert len(clips)==3 and len(allclips)==18
for tr in rig.animation_data.nla_tracks:tr.mute=True
def rest():
 rig.animation_data.action=None
 for pb in rig.pose.bones:pb.matrix_basis.identity()
 scene.frame_set(0);bpy.context.view_layer.update()
rest()
def g(x,c,w):return exp(-((x-c)/w)**2)
def clamp(x):return max(0,min(1,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def weights(o,i):return {o.vertex_groups[a.group].name:a.weight for a in o.data.vertices[i].groups if a.weight>.00001}
def local(o):return rig.matrix_world.inverted()@o.matrix_world
def indexed(o):
 uv=o.data.uv_layers.active.data;v={}
 for l in o.data.loops:v[l.vertex_index]=tuple(round(h,6) for h in uv[l.index].uv)
 grid=defaultdict(list)
 for k,st in v.items():grid[st].append(k)
 assert all(len(v)==2 for v in grid.values()),(o.name,len(grid),[(a,len(b)) for a,b in grid.items() if len(b)!=2][:5])
 return {k:tuple(sorted(v)) for k,v in sorted(grid.items())}
grid={o:indexed(o) for o in panels}
initial={o:[v.co.copy() for v in o.data.vertices] for o in panels}
def mean(o,k):
 i,j=grid[o][k]
 return local(o)@((o.data.vertices[i].co+o.data.vertices[j].co)*.5)
def move(o,k,dp):
 q=local(o).to_3x3().inverted()@dp
 for i in grid[o][k]:o.data.vertices[i].co+=q
def bv(o,dep=None):
 e=o.evaluated_get(dep) if dep else o
 A=rig.matrix_world.inverted()@e.matrix_world
 vs=[A@v.co for v in e.data.vertices]
 return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in e.data.polygons]),[min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]
beltmesh=bv(belt)[0]
# Re-seat both top edges several millimeters inside the existing belt. The
# stitched line wraps around the pelvis; the center buckle stays unobscured.
for o in (apron,hip):
 anchors={u:mean(o,(u,t)) for u,t in grid[o] if t==0}
 for (u,t),ids in grid[o].items():
  if t>=.315:continue
  if o==apron:
   x=.141*(1-2*u)-.004
   ray=Vector((x,-.5,.960))
   q,n,ix,d=beltmesh.ray_cast(ray,Vector((0,1,0)),1.)
   if q is None:q,n,ix,d=beltmesh.find_nearest(Vector((x,-.18+.082*((x/.15)**2),.960)))
   q+=Vector((0,.009,-.003))
  else:
   y=.010+.111*u
   q,n,ix,d=beltmesh.ray_cast(Vector((.45,y,.963)),Vector((-1,0,0)),1.)
   if q is None:q,n,ix,d=beltmesh.find_nearest(Vector((.18,y,.960)))
   q+=Vector((-.008,0,-.002))
  anchor=anchors[u]
  move(o,(u,t),(q-anchor)*(1-smooth(t/.315)))
 o.data.update()
# Soft rolling fabric bunched under the strap. Broad irregular pleats remain
# visible at gameplay distance. Keep the open tears and handheld broken edge.
for o in panels:
 for (u,t),ids in grid[o].items():
  p=mean(o,(u,t));v=2*u-1
  if o==apron:
   raised=g(u,.29+.13*t,.073)-.74*g(u,.43-.02*t,.070)+.90*g(u,.70-.10*t,.066)-.53*g(u,.78-.08*t,.038)
   sweep=.039*smooth((t-.20)/.78)
   d=Vector((.006*sin(t*5.6)*v,-(.009*raised+.0035*g(t,.135,.09))-.019*smooth((t-.38)/.44),.009*g(u,.08,.26)*smooth((t-.46)/.47)-.004*g(u,.50,.17)*t))
   d.x+=sweep*(.15+.38*t)
  elif o==hip:
   raised=g(u,.27+.134*t,.079)-.68*g(u,.51,.081)+.73*g(u,.76-.129*t,.061)
   d=Vector((.018+.009*raised,.010*sin(3.6*t)-.003*v,.011*v*g(t,.81,.26)))
  else:
   raised=g(u,.26,.11)-.67*g(u,.52,.13)+.72*g(u,.68+.075*t,.08)
   d=Vector((-.012*raised,.011*sin(t*6.8)-.006*raised,.010*v*t))
  move(o,(u,t),d*smooth((t-(.50 if o==mantle else .01))/(.42 if o==mantle else .25)))
 o.data.update()
# Broad-phase leg tests use posed geometry. Solve rays in the vertex's posed
# bind direction, backprojecting the skin rotation exactly for the rigid
# action skeleton. The outward UV envelope then spreads each required fit
# over adjacent vertices, preventing isolated dents or spikes.
def frames(dense):
 for action in clips:
  rig.animation_data.action=action
  if getattr(action,'slots',None):rig.animation_data.action_slot=action.slots[0]
  fr0,fr1=map(round,action.frame_range)
  if dense:f=range(fr0,fr1+1) if 'travel' in action.name else sorted({fr0,fr1,*[round(fr0+k*(fr1-fr0)/12) for k in range(13)]})
  else:f=[round(fr0+t*(fr1-fr0)) for t in (0,.17,.33,.5,.67,.83,1)]
  for frame in f:
   scene.frame_set(frame);dep=bpy.context.evaluated_depsgraph_get();dep.update()
   yield action,frame,dep
def pulled_dir(o,index,Q):
 vec=Vector((1,.16,.02)).normalized() if o==hip else Vector((0,-1,.035)).normalized()
 ws=weights(o,index);qq=[Q[k] for k in ws]
 if len(qq)==1:return qq[0]@vec
 vals=list(ws.values())
 return Quaternion(tuple(sum((1 if q.dot(qq[0])>=0 else -1)*w*q[i] for q,w in zip(qq,vals)) for i in range(4))).normalized()@vec
def envelope(o,targets):
 if not targets:return
 # cap the slope of a panel correction instead of averaging out the largest
 # collision. The result remains a connected broad fold with a smooth crown.
 keys=list(grid[o]);g0=np.asarray(keys,float)
 b=np.asarray(list(targets),float);mag=np.asarray(list(targets.values()))
 dx=(g0[:,None,:]-b[None,:,:])/np.asarray((.19,.224) if o==hip else (.142,.17))
 fall=np.exp(-.74*np.sum(dx*dx,axis=2))
 strength=np.max(mag[None,:]*fall,axis=1)
 for k,s in zip(keys,strength):
  if s<.00003:continue
  d=Vector((1,.16,.02)).normalized() if o==hip else Vector((0,-1,.035)).normalized()
  move(o,k,d*min(.058,float(s))*smooth((k[1]-.035)/.216))
 o.data.update()
for iteration in range(4):
 need={o:{} for o in (hip,apron)}
 for a,fr,dep in frames(True):
  surfaces=[bv(o,dep) for o in leg]
  Q={b.name:(b.matrix@b.bone.matrix_local.inverted()).to_quaternion() for b in rig.pose.bones}
  R=rig.matrix_world.inverted()
  for o in (hip,apron):
   e=o.evaluated_get(dep);A=R@e.matrix_world
   for k,ids in grid[o].items():
    if k[1]<.15:continue
    for i in ids:
     p=A@e.data.vertices[i].co
     for tree,lo,hi in surfaces:
      if p.x<lo[0]-.003 or p.x>hi[0]+.003 or p.y<lo[1]-.003 or p.y>hi[1]+.003 or p.z<lo[2]-.003 or p.z>hi[2]+.003:continue
      q,n,_,d=tree.find_nearest(p)
      if q is None or (p-q).dot(n)>-.0004:continue
      direction=pulled_dir(o,i,Q)
      outside=p+direction*.16
      hit=tree.ray_cast(outside,-direction,.17)[0]
      depth=max(d,(hit-p).dot(direction)) if hit is not None else d
      need[o][k]=max(need[o].get(k,0),depth+.0042)
 print('NATIVE CLOTH FIT',iteration,[(o.name,len(d),max(d.values(),default=0)) for o,d in need.items()],flush=True)
 rest()
 if not any(need.values()):break
 for o,target in need.items():envelope(o,target)
# Dye shift into black mulberry and tarnished ochre. The hand-guided threads
# added below sit on top of this mapped pigment, never a substituted sprite.
for o in panels:
 c=o.data.color_attributes['Pigment'];assert c.domain=='POINT'
 for (u,t),ids in grid[o].items():
  edge=min(u,1-u);band=g(edge,.072,.029);seam=g(edge,.015,.030)
  hem=smooth((t-.74)/.23);dust=g(t,.93,.125)
  folds=.97+.08*cos(12.4*u+t*2.26)+.12*g(u,.29+.12*t,.067)-.17*g(u,.45-.08*t,.071)
  for i in ids:
   old=c.data[i].color[:3]
   dye=sk.mix('#30192f' if o==hip else '#421d33','#732f3c',.23+.30*t)
   base=sk.mix(old,dye,.57)
   base=sk.mix(base,'#92734c',.41*seam+.25*band)
   base=sk.mix(base,'#292231',.32*hem)
   c.data[i].color=(*sk.grade(base,folds*(1-.19*dust)),1)
 o.data.update()
# Every set of UV coordinates belongs to both faces of the original cloth.
# Interpolate only the outside face. The existing wear, holes and seams remain.
mat=next(m for m in bpy.data.materials if 'hand burnished bronze' in m.name.lower())
def outer_surface(o,desired):
 uv={i:k for k,ids in grid[o].items() for i in ids}
 A=local(o);coord={v.index:A@v.co for v in o.data.vertices}
 order=1 if sum((coord[ids[1]]-coord[ids[0]]).dot(desired) for ids in grid[o].values())>0 else 0
 selected={v[order] for v in grid[o].values()};opposite={v[order]:v[1-order] for v in grid[o].values()}
 m=o.data;m.calc_loop_triangles()
 triangles=[]
 for tri in m.loop_triangles:
  a,b,c=tri.vertices
  if a not in selected or b not in selected or c not in selected:continue
  x,y=uv[a];bx,by=uv[b][0]-x,uv[b][1]-y;cx,cy=uv[c][0]-x,uv[c][1]-y
  det=bx*cy-by*cx
  if abs(det)>1e-10:triangles.append((x,y,bx,by,cx,cy,det,(a,b,c)))
 def sample(u,t):
  for x,y,bx,by,cx,cy,det,ids in triangles:
   if abs(x-u)>.11 or abs(y-t)>.07:continue
   B=((u-x)*cy-(t-y)*cx)/det;C=((t-y)*bx-(u-x)*by)/det
   if min(B,C,1-B-C)<-1e-5:continue
   p=Vector();n=Vector();skin=defaultdict(float)
   for idx,w in zip(ids,(1-B-C,B,C)):
    p+=coord[idx]*w;n+=(coord[idx]-coord[opposite[idx]])*w
    for key,value in weights(o,idx).items():skin[key.removeprefix('bone_thrall_')]+=w*value
   n.normalize()
   return p,n,dict(skin)
  return None
 return sample
sample=outer_surface(apron,Vector((0,-1,0)));traces=[]
def braid(name,xy,rad,color,lining='#52342a'):
 # Gilt wrapped cord with a slightly flattened cross section. Taper the
 # tips and wrap around corners through successive surface samples.
 uv=[]
 for p,q in zip(xy[:-1],xy[1:]):
  length=math.hypot((p[0]-q[0])*.31,(p[1]-q[1])*.45)
  n=max(1,math.ceil(length/.009))
  for i in range(n):
   u=p[0]+(q[0]-p[0])*(i/n);t=p[1]+(q[1]-p[1])*(i/n)
   uv.append((u,t))
 uv.append(xy[-1]);samples=[sample(*q) for q in uv]
 assert all(s is not None for s in samples),(name,[q for q,s in zip(uv,samples) if s is None])
 vs=[];ws=[];cs=[];uvs=[];fs=[];npart=5
 for i,(p,n,w) in enumerate(samples):
  v=(samples[min(i+1,len(samples)-1)][0]-samples[max(i-1,0)][0]).normalized()
  cross=n.cross(v).normalized();normal=v.cross(cross).normalized()
  assert cross.length>.95
  length=min(i,len(samples)-1-i);f=.46+.54*smooth(length/1.8)
  center=p+normal*.00085
  for j in range(npart):
   a=2*pi*j/npart
   vs.append(tuple(center+cross*(rad*f*sin(a))+normal*(rad*.58*f*cos(a))))
   ws.append(w);cs.append(sk.mix(lining,color,clamp(.64+.40*cos(a))));uvs.append((j/npart,i/(len(samples)-1)))
  if i>0:
   for j in range(npart):
    a=(i-1)*npart+j;b=(i-1)*npart+(j+1)%npart;fs.append((a,b,b+npart,a+npart))
 fs.extend([tuple(reversed(range(npart))),tuple(range(len(vs)-npart,len(vs)))])
 ob=sk.mesh('Warden burial thread '+name,vs,fs,mat,ws,cs,uvs,closed=True)
 ob['fitted_finish']=True;traces.append((ob,samples))
# A broken-wing censer. Its reversed taper echoes the skull, with offset
# forked plumes and a jade drop visually tied to the re-seated soul eyes.
for sign in (-1,1):
 def pair(key,path,r,col):
  braid(key+(' east' if sign>0 else ' west'),[(.5+sign*x,y) for x,y in path],r,col)
 pair('censer frame',[(.015,.125),(.053,.190),(.154,.240),(.106,.314),(.062,.330),(.006,.461)],.00305,'#d1a05d')
 pair('split pinion',[(.047,.296),(.069,.221),(.183,.186),(.248,.125),(.219,.235),(.168,.292)],.00265,'#b38b50')
 pair('torn feather',[(.136,.337),(.198,.316),(.256,.250),(.231,.356),(.135,.415),(.076,.533)],.0022,'#98703e')
 pair('outer woven seam',[(.380,.108),(.380,.232),(.389,.406),(.379,.549),(.35,.648)],.00155,'#8d6646')
braid('soul shard',[(.500,.194),(.468,.253),(.495,.318),(.541,.252),(.504,.207)],.0034,'#80c5a7','#264a43')
braid('falling shard',[(.493,.466),(.48,.526),(.502,.582),(.521,.523),(.505,.483)],.0023,'#b69357')
# A denser contact sweep complements the small fixed test used for the
# comparison between masters. All free panel vertices, not just every third.
total=deep=0;peak=0.;poses=0;thread_samples=0;maxThreadGap=0.;hits=defaultdict(int)
for a,fr,dep in frames(True):
 poses+=1;R=rig.matrix_world.inverted()
 surfaces=[bv(o,dep) for o in colliders]
 for o in panels:
  e=o.evaluated_get(dep);A=R@e.matrix_world
  for k,ids in grid[o].items():
   if k[1] < (.58 if o==mantle else .28):continue
   for i in ids:
    total+=1;p=A@e.data.vertices[i].co;d=0.
    for tree,lo,hi in surfaces:
     if p.x<lo[0]-.003 or p.x>hi[0]+.003 or p.y<lo[1]-.003 or p.y>hi[1]+.003 or p.z<lo[2]-.003 or p.z>hi[2]+.003:continue
     q,n,_,dist=tree.find_nearest(p)
     if q is not None and (p-q).dot(n)<-.0007:d=max(d,dist)
    peak=max(peak,d)
    if d>.004:deep+=1;hits[o.name]+=1
 mesh=bv(apron,dep)[0]
 for tr,samples in traces:
  e=tr.evaluated_get(dep);T=R@e.matrix_world
  for j in range(len(samples)):
   center=sum((T@e.data.vertices[j*5+i].co for i in range(5)),Vector())*.2
   d=mesh.find_nearest(center)[3];thread_samples+=1;maxThreadGap=max(maxThreadGap,d)
rest()
for r in rigs:
 for o in r.children_recursive:
  if o.type!='MESH' or o in sk.PARTS:continue
  assert o.name in orig and orig[o.name]==signature(o,o not in panels),o.name
assert all(len(r.animation_data.nla_tracks)==3 for r in rigs)
anchors=[beltmesh.find_nearest(mean(o,k))[3] for o in (hip,apron) for k in grid[o] if k[1]==0.]
displacement={o.name:max((v.co-initial[o][v.index]).length for v in o.data.vertices) for o in panels}
thickness=max(abs((o.data.vertices[i].co-o.data.vertices[j].co).length-(initial[o][i]-initial[o][j]).length) for o in panels for i,j in grid[o].values())
assert thickness<1e-6 and maxThreadGap<.005
audit=dict(comparisonSource='9567e5dde4738eaed022097dae2b4c1118202e4c',eligibleSamples=total,deepSamples=deep,deepByPanel=dict(hits),maxDepth=peak,threshold=.004,fullPoseCount=poses,frontAndReverseThicknessError=thickness,otherMeshesExact=len(orig)-len(panels),otherCreaturesExact=5,retainedClips=len(allclips),bones=len(rig.data.bones),originalTopologyUVWeightsExact=True,threadMeshes=len(traces),threadSamples=thread_samples,maxThreadGap=maxThreadGap,threePanelVertices=sum(len(o.data.vertices) for o in panels),maxDisplacement=displacement,anchorSamples=len(anchors),maxAnchorSurfaceDistance=max(anchors))
print('NATIVE BURIAL COURT AUDIT '+json.dumps(audit),flush=True)
rig['burial_court_tailoring']=True
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
