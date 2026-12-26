"""Original Blackglass adventurer anatomical studio finish.

Retain the actual connected head topology, expression rig, existing eye
apertures, hairstyle, equipment mounts and all clips. Give the current
pinna sculpt a closed anatomical cartilage surface; refine lower jaw,
oral and orbital planes, paint the actual iris and corneal vertices, and
shape the original hair locks and close-cropped hairline.
"""
import bpy,bmesh,sys,math,json
import numpy as np
from mathutils import Vector
from math import exp,sin,cos,pi,sqrt
scene=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert rig.get('visage_finish_v2') and not rig.get('cartilage_finish_v1')
rig.hide_set(False);rig.hide_viewport=False
oldact=rig.animation_data.action;oldframe=scene.frame_current
tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def S(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def G(x,c,w):return exp(-((x-c)/w)**2)
def oval(x,z,cx,cz,rx,rz):return G(x,cx,rx)*G(z,cz,rz)
def clamp(x,a=0,b=1):return max(a,min(b,x))
def seg(x,y,a,b):
 v=Vector((b[0]-a[0],b[1]-a[1]));p=Vector((x-a[0],y-a[1]))
 return (p-v*clamp(p.dot(v)/max(1e-8,v.length_squared))).length
def pathdist(x,y,pts):return min(seg(x,y,a,b) for a,b in zip(pts,pts[1:]))
head=next(o for o in bpy.data.objects if o.type=='MESH' and 'continuous craniofacial sculpture' in o.name)
head_parts=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='base' and o.get('equip_slot')=='head']
bone_rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
old_head_xyz=np.array([tuple(v.co) for v in head.data.vertices])
old_head_weights=[[ (g.group,g.weight) for g in v.groups ] for v in head.data.vertices]
# Coherent facial mapping of the labial seam, alar recess and continuous
# skin. The eye aperture and orbital weights retain the original geometry.
def form(p):
 x,y,z=p;s=-1 if x<0 else 1;ax=abs(x);front=S(.016,.047,-y)
 nasal=oval(x,z,0,1.643,.012,.007)*front
 # A smaller tip and formed alar shoulder, without flattening the bridge.
 dy=.00165*nasal-.00115*oval(x,z,0,1.660,.009,.013)*front
 dy-=.00105*oval(ax,z,.012,1.637,.005,.004)*front
 dx=-x*.032*oval(x,z,0,1.638,.022,.008)*front
 # The lower lip has an actual rounded vermilion roll and a broader
 # natural labial plane; a short philtrum leads to the upper lip's bow.
 dy-=.0015*oval(x,z,0,1.6076,.019,.0033)*front
 dy-=.00115*oval(ax,z,.0068,1.6135,.009,.0024)*front
 dy+=.00080*oval(x,z,0,1.6204,.006,.0046)*front
 dy+=.00078*oval(x,z,0,1.6005,.020,.0040)*front
 # The lower cheek flows into a rounded chin and mandibular angle,
 # avoiding both the broad spherical face and an overly pointed chin.
 dx-=s*.00165*oval(ax,z,.045,1.605,.022,.021)*front
 dy-=.0011*oval(ax,z,.041,1.625,.025,.020)*front
 dz=.0009*oval(ax,z,.019,1.581,.021,.012)*front
 dy-=.0013*oval(x,z,0,1.581,.030,.013)*front
 # Give the inherited narrow eye silhouette a broader upper arch without
 # touching the headgear sockets or moving an independent eyelid.
 cx=s*.0375;cz=1.6823+(s>0)*.0006;u=(x-cx)/.0227;mid=cz+s*u*.0038;vv=z-mid
 orbital=(1-S(.020,.036,abs(x-cx)))*(1-S(.009,.024,abs(vv)))*S(.012,.047,-y)
 dz+=vv*(.15 if vv>=0 else .10)*orbital
 return Vector((x+dx,y+dy,z+dz))
for o in head_parts:
 if o.name.startswith('Pinna'):continue
 for v in o.data.vertices:v.co=form(v.co)
 o.data.update()
# A true orbital skin fold on the connected head, kept away from the
# weighted blink aperture. The local sculpt follows the actual canthus.
for v in head.data.vertices:
 x,y,z=v.co;s=-1 if x<0 else 1;cx=s*.0375;cz=1.6823+(s>0)*.0006;u=(x-cx)/.0227
 if abs(u)>1.23:continue
 q=sqrt(max(0,1-min(1,abs(u))**2));mid=cz+s*u*.0038
 lower=mid-.0069*q;upper=mid+.0088*q;window=G(u,0,.77)*S(.014,.045,-y)
 # A gently raised lower-lid cartilage shelf and a narrower upper crease.
 # Fade to nothing at the actual eyelid edge to preserve eye seating.
 below=lower-z;above=z-upper
 if below>0:v.co.y-=.00096*G(below,.0025,.0019)*S(.0005,.0016,below)*window
 if above>0:v.co.y-=.00077*G(above,.0025,.0024)*S(.0005,.0017,above)*window
 v.co.y+=.00048*G(below,.0070,.0025)*window if below>0 else 0
# Masked differential relaxation of the original mandibular surface.
# Avoid the eyes, chin/neck attachment, ear mount, nose, lips and rig weights.
xyz=np.array([tuple(v.co) for v in head.data.vertices],dtype=float);start=xyz.copy()
edges=np.array([tuple(e.vertices) for e in head.data.edges],dtype=int)
a=np.concatenate((edges[:,0],edges[:,1]));b=np.concatenate((edges[:,1],edges[:,0]))
w=1/np.maximum(.00065,np.linalg.norm(start[a]-start[b],axis=1));den=np.maximum(1,np.bincount(a,weights=w,minlength=len(xyz)))
mask=[]
for x,y,z in start:
 ax=abs(x)
 m=oval(ax,z,.049,1.605,.029,.022)*S(.022,.054,-y)*S(1.573,1.591,z)
 m*=1-.94*oval(x,z,0,1.609,.024,.013)
 m*=1-S(.059,.079,ax);mask.append(clamp(m))
mask=np.asarray(mask)[:,None]
for _ in range(9):
 target=np.stack([np.bincount(a,weights=xyz[b,c]*w,minlength=len(xyz))/den for c in range(3)],axis=1)
 delta=(target-xyz)*mask*.38;xyz+=delta
 shift=xyz-start;length=np.linalg.norm(shift,axis=1);xyz=start+shift*np.minimum(1,.0018/np.maximum(length,1e-8))[:,None]
for i,v in enumerate(head.data.vertices):v.co=xyz[i]
pig=head.data.color_attributes.get('Pigment');assert pig and len(pig.data)==len(head.data.vertices)
for v in head.data.vertices:
 x,y,z=v.co;ax=abs(x);s=-1 if x<0 else 1;front=S(.015,.047,-y);c=np.array(pig.data[v.index].color)
 # Warm orbital skin and lower cheek fade into a cooler side plane.
 blush=oval(ax,z,.042,1.638,.027,.017)*front
 orbit=oval(ax,z,.038,1.674,.024,.007)*front
 lipLo=oval(x,z,0,1.6078,.019,.0030)*front
 lipHi=oval(ax,z,.007,1.6134,.010,.0025)*front
 phil=oval(x,z,0,1.621,.006,.004)*front
 c[:3]+=np.array([.033,.006,.004])*blush+np.array([-.010,-.008,.004])*orbit
 c[:3]+=np.array([.035,-.022,-.013])*lipLo+np.array([.010,-.029,-.017])*lipHi
 c[:3]+=np.array([-.011,-.014,-.009])*phil
 pig.data[v.index].color=np.clip(c,.004,1)
head.data.update()
assert old_head_weights==[[(g.group,g.weight) for g in v.groups] for v in head.data.vertices]
face_drift=float(np.max(np.linalg.norm(xyz-old_head_xyz,axis=1)));assert face_drift<.007,face_drift
# Closed individualized cartilage with helix, scapha, antihelix and its
# superior/inferior crura, concha, tragus, antitragus and lobule. The old
# head-only weight and material carry unchanged; original outer bounds
# and ear-ring location are retained.
def ear(o):
 old=o.data;V=np.array([tuple(v.co) for v in old.vertices]);sign=-1 if V[:,0].mean()<0 else 1
 xlo=float(np.min(V[:,0]*sign));xhi=float(np.max(V[:,0]*sign));ylo,zlo=V[:,1:].min(axis=0);yhi,zhi=V[:,1:].max(axis=0)
 yc=(yhi+ylo)/2;zc=(zhi+zlo)/2;wy=(yhi-ylo)*.5;hz=(zhi-zlo)*.5
 N=44;R=12;vs=[];fs=[];colors=[];uv=[]
 def shape(r,a):
  u=r*cos(a);v=r*sin(a)
  # Rounded upper helix and narrower fleshy lobule, with a slight natural
  # forward lean at the superior root. Keep the original bounding box.
  u=u*(.94+.06*S(-.68,.38,v))-.045*v
  v=v*(.993-.018*max(0,-u))
  return clamp(u,-1,1),clamp(v,-1,1)
 def point(r,a,back):
  u,v=shape(r,a);y=yc+wy*u;z=zc+hz*v
  # Posterior antihelix follows a continuous Y-shaped cartilage curve.
  main=pathdist(u,v,[(.22,-.57),(.30,-.28),(.29,.05),(.15,.28),(-.05,.42),(-.25,.52)])
  crura=pathdist(u,v,[(.15,.28),(.36,.42),(.30,.66)])
  helix=G(r,.86,.16)*(.83+.17*S(-.6,.45,v))
  anti=.13*G(main,0,.15)+.11*G(crura,0,.14)
  bowl=oval(u,v,-.19,-.08,.31,.34);scapha=G(r,.66,.078)*S(-.42,.50,v)
  tragus=oval(u,v,-.57,-.08,.16,.20)
  antitragus=oval(u,v,.29,-.46,.17,.15)
  lobe=oval(u,v,-.08,-.76,.46,.27)
  if back:depth=.04+.29*r**1.45
  else:depth=.46+.41*helix+anti-.15*bowl-.043*scapha+.19*tragus+.14*antitragus+.17*lobe
  if not back:depth=max(depth,.04+.29*r**1.45+.14)
  depth=clamp(depth,.025,.99);x=sign*(xlo+(xhi-xlo)*depth)
  warm=.040*helix+.028*lobe+.022*tragus
  shade=.042*bowl+.013*scapha
  color=(.485+warm-shade,.298+warm*.24-shade*.72,.235+warm*.19-shade*.55,1)
  return (x,y,z),color,((u+1)*.5,(v+1)*.5)
 for back in (False,True):
  q,c,t=point(0,0,back);vs.append(q);colors.append(c);uv.append(t)
  for j in range(1,R+1):
   for i in range(N):
    q,c,t=point(j/R,i*2*pi/N,back);vs.append(q);colors.append(c);uv.append(t)
 S0=1+R*N
 for back in (False,True):
  off=S0 if back else 0
  for i in range(N):
   a=off+1+i;b=off+1+(i+1)%N;fs.append((off,a,b) if not back else (off,b,a))
  for j in range(R-1):
   for i in range(N):
    a=off+1+j*N+i;b=off+1+j*N+(i+1)%N;fs.append((a,b,b+N,a+N) if not back else (a,a+N,b+N,b))
 for i in range(N):
  a=1+(R-1)*N+i;b=1+(R-1)*N+(i+1)%N;fs.append((a,b,b+S0,a+S0))
 me=bpy.data.meshes.new(o.name+' • continuous cartilage')
 me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),o.name;bm.to_mesh(me);bm.free();me.update()
 me.materials.append(old.materials[0])
 lay=me.uv_layers.new(name='UVMap')
 for p in me.polygons:
  p.use_smooth=True
  for li in p.loop_indices:lay.data[li].uv=uv[me.loops[li].vertex_index]
 ca=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
 ca.data.foreach_set('color',np.asarray(colors,dtype=np.float32).reshape(-1));me.color_attributes.active_color=ca
 o.data=me
 for g in list(o.vertex_groups):o.vertex_groups.remove(g)
 grp=o.vertex_groups.new(name='head');grp.add(list(range(len(vs))),1,'REPLACE')
 if old.users==0:bpy.data.meshes.remove(old)
 o['cartilage_finish']='closed native pinna with helix, antihelix/crura, conchal bowl, tragus and lobule'
 n=np.array(vs);oldext=np.stack((V.min(axis=0),V.max(axis=0)));newext=np.stack((n.min(axis=0),n.max(axis=0)))
 assert np.max(np.abs(newext-oldext))<.006,(o.name,oldext,newext)
 print('NATIVE PINNA SCULPT',o.name,len(vs),len(fs),newext.tolist(),flush=True)
ears=[o for o in head_parts if o.name.startswith('Pinna')];assert len(ears)==2
for o in ears:ear(o)
# Put the pigment on the actual iris/cornea surface so the color survives
# the viewport-quality materials, the shared skin and the mobile exports.
def vertexpaint(o,matname,fn):
 old=o.data.color_attributes.get('Pigment')
 if old and (old.domain!='POINT' or len(old.data)!=len(o.data.vertices)):o.data.color_attributes.remove(old);old=None
 ca=old or o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
 o.data.color_attributes.active_color=ca
 for v in o.data.vertices:ca.data[v.index].color=fn(v.co)
 for mat in o.data.materials:
  assert mat and mat.use_nodes
  nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
  for link in list(bs.inputs['Base Color'].links):nt.links.remove(link)
  node=next((n for n in nt.nodes if n.bl_idname=='ShaderNodeVertexColor' and n.layer_name=='Pigment'),None)
  if node is None:node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='Pigment'
  nt.links.new(node.outputs['Color'],bs.inputs['Base Color'])
  bs.inputs['Base Color'].default_value=(1,1,1,1)
  bs.inputs['Roughness'].default_value=.29 if 'iris' in matname else .33
  bs.inputs['Specular IOR Level'].default_value=.29
 o.data.update()
for o in head_parts:
 if o.name.startswith('Jade iris'):
  # Preserve the actual original high-contrast limbal texture, its radial
  # authored image and mapping. Coherent orbital mapping above broadens
  # the aperture; do not replace fine iris paint by a coarse vertex ramp.
  for mat in o.data.materials:
   bs=mat.node_tree.nodes.get('Principled BSDF')
   if bs:bs.inputs['Roughness'].default_value=.34
  o.data.update()
 elif o.name.startswith('Seated corneal'):
  V=np.array([tuple(v.co) for v in o.data.vertices]);lo=V.min(axis=0);hi=V.max(axis=0);c=(lo+hi)*.5;sign=1 if c[0]>0 else -1
  def sclera(p):
   u=(p.x-c[0])/max(.001,(hi[0]-lo[0])*.50);v=(p.z-c[2])/max(.001,(hi[2]-lo[2])*.50)
   shadow=S(.05,.98,v)*(.70+.30*G(u,0,.8));corner=G(u,-sign*.88,.23)
   base=np.array([.73,.76,.74])*(1-shadow*.34)+np.array([-.03,-.005,.016])*shadow
   base+=np.array([.04,-.06,-.07])*corner
   return (*np.clip(base,.02,.90),1)
  vertexpaint(o,'sclera',sclera)
 elif o.name.startswith('Soft eye reflection'):
  center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
  for v in o.data.vertices:v.co=center+(v.co-center)*.96
  o.data.update()
# The original hairstyle remains recognizable. The hand-shaped swept
# masses have less inflated roots and a single coherent specular pigment
# ribbon along their actual surface; no additional repeated strand meshes.
hair=[];pivot=Vector((0,.013,1.722))
for o in bpy.data.objects:
 if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot')!='hair' or not o.name.startswith('Hair • '):continue
 c=o.data.color_attributes.get('Pigment');assert c and len(c.data)==len(o.data.vertices)
 name=o.name.lower();silver='silver' in name;secondary='split' in name
 if 'close crown' in name:
  n=72;bins=[[] for _ in range(n)]
  for v in o.data.vertices:
   x,y,z=v.co;a=(math.atan2(y-.013,x)+2*pi)%(2*pi);bins[min(n-1,int(a/(2*pi)*n))].append(z)
  global_low=min(v.co.z for v in o.data.vertices)
  mins=[min(x) if x else global_low for x in bins]
  for v in o.data.vertices:
   x,y,z=v.co;a=(math.atan2(y-.013,x)+2*pi)%(2*pi);j=int(a/(2*pi)*n)%n
   floor=(mins[(j-1)%n]+2*mins[j]+mins[(j+1)%n])/4
   fade=S(floor-.0005,floor+.015,z)
   # Natural taper along temple and nape rather than the hard black line.
   u=(1-fade)*(.80+.20*sin(a*7+.5))
   v.co.z+=.00105*sin(a*13+.7*sin(a*4))*u
   radial=Vector((x,y-.013,0));v.co-=radial.normalized()*(.0006*u)
   old=np.array(c.data[v.index].color)
   skin=np.array([.285,.177,.137]);stubble=.49*u
   vcol=old[:3]*(1-stubble)+skin*stubble
   c.data[v.index].color=(*np.clip(vcol,.003,.94),1)
  o.data.update();hair.append(o.name);continue
 N=32;V=o.data.vertices
 assert len(V)%N==0,(o.name,len(V));rings=len(V)//N
 centers=[sum((V[i*N+j].co for j in range(N)),Vector())/N for i in range(rings)]
 reverse=centers[0].z<centers[-1].z
 phase=(sum(ord(q) for q in name)%31)/31
 for i,z in enumerate(centers):
  t=i/max(1,rings-1);u=1-t if reverse else t
  tangent=(centers[min(i+1,rings-1)]-centers[max(0,i-1)]).normalized()
  no=z-pivot;no-=tangent*tangent.dot(no)
  if no.length<1e-6:continue
  no.normalize();side=tangent.cross(no).normalized()
  section=[V[i*N+j].co-z for j in range(N)]
  width=max(.0002,max(abs(p.dot(side)) for p in section))
  depth=max(.0002,max(abs(p.dot(no)) for p in section))
  for j,q in enumerate(section):
   lat=q.dot(side);rad=q.dot(no);p=lat/width;out=S(-.05,.78,rad/depth)
   root=1-S(.06,.29,u);middle=sin(pi*u)**.80;flat=1-(.14*root+.10*middle)*out*(.75 if secondary else 1)
   spread=1+(.09*root+.04*middle)*out*(.40 if secondary else 1)
   rootLower=.00070*root*out
   V[i*N+j].co=z+side*lat*spread+no*(rad*flat-rootLower)+tangent*q.dot(tangent)
   if secondary:root*=.8
   ribbon=G(u+.095*p,.39+.09*(phase-.5),.13)*(.40+.60*G(p,-.24,.55))*out
   fine=G(u-.07*p,.67,.16)*G(p,.41,.14)*out
   grain=.94+.06*cos(j*2*pi/N*7+.28*sin(u*14+phase*3))
   old=np.array(c.data[i*N+j].color)
   if silver:
    base=np.array([.168,.214,.257])*(.68+.32*S(.04,.35,u))
    target=base+np.array([.135,.159,.182])*ribbon+np.array([.035,.044,.050])*fine
   else:
    base=np.array([.011,.020,.034])*(.83+.17*S(.03,.36,u))
    target=base+np.array([.026,.049,.090])*ribbon+np.array([.009,.017,.032])*fine
   vcol=(old[:3]*.35+target*.65)*grain
   c.data[i*N+j].color=(*np.clip(vcol,.003,.93),1)
 o.data.update();hair.append(o.name)
m=bpy.data.materials.get('Oathbound • charcoal ink hair, directional lacquer')
if m:
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.66;bs.inputs['Specular IOR Level'].default_value=.20
assert len(hair)>=30,len(hair)
drift=max(abs(rig.data.bones[n].matrix_local[i][j]-M[i][j]) for n,M in bone_rest.items() for i in range(4) for j in range(4))
assert drift==0 and len(rig.data.bones)==len(bone_rest),drift
rig['cartilage_finish_v1']=True
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe)
for t,m in tracks:t.mute=m
bpy.context.view_layer.update()
print('NATIVE ANATOMY FINISH',json.dumps({'headVertices':len(head.data.vertices),'headTopologyUnchanged':True,'headWeightsUnchanged':True,'maxHeadContourShift':face_drift,'ears':len(ears),'hairSurfaces':len(hair),'boneRestDrift':drift,'boneCount':len(bone_rest)}),flush=True)
scene['cartilage_finish']='Original closed anatomical pinna cartilage; coherent fitted facial planes, actual shaded sclera and retained original iris texture; shaped existing hair lock roots and stubble taper; all original rig controls retained.'
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
