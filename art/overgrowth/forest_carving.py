"""Non-destructive contour and inspection helpers for the last three forest creatures.
Each edit reads the preceding native master. Keep rig transforms, anatomy,
physical extremities, NLA clips and the other five original sculptures.
"""
import bpy,bmesh,sys,array,hashlib,json
from pathlib import Path
from mathutils import Vector, Matrix
from math import pi,cos,sin
import sculpt_kit as sk
from sculpt_kit import col,mix,grade,gauss,clamp,smooth,cat,path,mesh,ellipsoid

out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
rigs={r['creature']:r for r in scene.objects if r.type=='ARMATURE' and r.get('creature')}
assert len(rigs)==6
def parts(r):return [o for o in r.children_recursive if o.type=='MESH']
def bounds(objects):
 low=Vector((1e5,)*3);high=-low
 for o in objects:
  for v in o.data.vertices:
   p=o.matrix_local@v.co
   for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
 return low,high
def buffer(items,key,n,data='f'):
 a=array.array(data,[0])*(len(items)*n);items.foreach_get(key,a);return a.tobytes()
def digest(o,structure=False):
 m=o.data;h=hashlib.sha256()
 h.update(buffer(m.vertices,'co',3));h.update(buffer(m.loops,'vertex_index',1,'i'))
 h.update(buffer(m.polygons,'material_index',1,'i'))
 if not structure:
  for t in m.materials:h.update(t.name.encode())
 for a in m.uv_layers:h.update(buffer(a.data,'uv',2))
 if not structure:
  for a in m.color_attributes:h.update(buffer(a.data,'color',4))
 for v in m.vertices:
  for q in v.groups:h.update(array.array('f',[q.group,q.weight]).tobytes())
 return h.hexdigest()
def skeleton():
 return {k:[(b.name,b.parent.name if b.parent else '',tuple(tuple(v) for v in b.matrix_local)) for b in r.data.bones] for k,r in rigs.items()}
def tracks():
 return {k:[(t.name,tuple((s.action.name,tuple(s.action.frame_range),s.frame_start,s.frame_end) for s in t.strips)) for t in r.animation_data.nla_tracks] for k,r in rigs.items()}
def carve(species,key,previous,retained):
 global rig,kept,bb,bones,clips,other,stamp
 assert any(r.get(previous) for r in rigs.values()),previous
 rig=rigs[species];stamp=key
 assert rig.get('regular_finish_v1') and not rig.get(stamp)
 bpy.context.view_layer.update()
 old=parts(rig);bb=bounds(old);bones=skeleton();clips=tracks()
 assert all(len(c)==3 for c in clips.values())
 other={o.name:digest(o) for r in rigs.values() if r!=rig for o in parts(r)}
 kept={o.name:digest(o,True) for o in old if any(n in o.name for n in retained)}
 for o in old:
  if o.name not in kept:
   me=o.data;bpy.data.objects.remove(o,do_unlink=True)
   if not me.users:bpy.data.meshes.remove(me)
 sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PREFIX=species;sk.PARTS=[]
 sk.MATS.update({m.name:m for m in bpy.data.materials})
 return [bpy.data.objects[n] for n in kept]
def stain(o,material,pigment):
 me=o.data;me.materials[0]=material
 ca=me.color_attributes['Pigment'].data;uv=me.uv_layers.active.data
 coords=[None]*len(me.vertices)
 for l in me.loops:coords[l.vertex_index]=tuple(uv[l.index].uv)
 for v in me.vertices:
  u,t=coords[v.index];ca[v.index].color=(*col(pigment(v.co,u*2*pi,t)),1)
 me.update()
def seal(face_limit,labels):
 bpy.context.view_layer.update()
 created=list(sk.PARTS);actual=bounds(parts(rig));scales=[]
 # Keep the signed rest bounds. Only tighten freshly added crests, fur
 # and rim volumes where they would extend beyond the existing reach.
 for axis in range(3):
  lo=bb[0][axis];hi=bb[1][axis];a=actual[0][axis];b=actual[1][axis]
  assert lo<hi and a<b
  scales.append((min(1,lo/a) if a<0 else 1,min(1,hi/b) if b>0 else 1))
 for o in created:
  for vertex in o.data.vertices:
   for axis,(left,right) in enumerate(scales):
    x=vertex.co[axis];vertex.co[axis]=x*(left if x<0 else right)
  o.data.update()
 bpy.context.view_layer.update()
 bb2=bounds(parts(rig))
 drift=max(abs(a[i]-b[i]) for a,b in zip(bb,bb2) for i in range(3))
 print('FIELD EXTENTS',bb,bb2,actual,drift,flush=True)
 assert drift<.00001 and abs(bb[0].z-bb2[0].z)<.00001
 assert all(digest(bpy.data.objects[n])==d for n,d in other.items())
 assert all(digest(bpy.data.objects[n],True)==d for n,d in kept.items())
 assert clips==tracks() and bones==skeleton()
 face=0;total=0;reserve=0
 for o in created:
  m=o.data;bm=bmesh.new();bm.from_mesh(m)
  assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>1e-10,o.name
  bm.free()
  assert all(v.groups and abs(sum(q.weight for q in v.groups)-1)<.0002 for v in m.vertices),o.name
  assert all(g.name in rig.data.bones for g in o.vertex_groups)
  assert m.uv_layers.active and m.color_attributes.get('Pigment')
  tri=sum(len(p.vertices)-2 for p in m.polygons)
  if any(k in m.materials[0].name for k in ['polished eyes','dark recess and mouth','eye catchlight']):face+=tri
  if o.get('fitted_finish'):reserve+=tri
  total+=tri
 print('FIELD WORK',len(created),total,face,reserve,flush=True)
 assert face<=face_limit
 rig[stamp]=True
 audit=dict(creature=sk.PREFIX,preservedMeshes=len(kept),newClosedParts=len(created),newTriangles=total,
  newFaceTriangles=face,detailReserve=reserve,maxBoundsDrift=drift,originalFloorExact=True,originalSkeletonExact=True,
  armatureBones=len(bones[sk.PREFIX]),originalActions=[a.name for a in bpy.data.actions if a.name.startswith(sk.PREFIX+' • ')],
  untouchedSpecies=5,restOfBestiaryMeshes=len(other))
 for k,part in labels.items():audit[k]=sum(part in o.name for o in created)
 print('FIELD AUDIT '+json.dumps(audit),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

def S(a,b,v):return smooth((v-a)/(b-a))
def fitted(o):
 o['fitted_finish']=True
 return o
def lens(name,c,normal,w,h,depth,bone,s,shade,tip,core,tilt=.04,brow=.11,squint=0.,rings=32):
 """Lifted cornea with an iris, pupil and two actual raised catchlights."""
 c=Vector(c);n=Vector(normal).normalized();u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
 nn=rings;rad=[.006,.22,.436,.503,.533,.621,.729,.832,.884,.91,.964,1.,.94,.48,.017]
 verts=[];uv=[];colors=[];faces=[]
 for i,r in enumerate(rad):
  for j in range(nn):
   a=j*2*pi/nn;X=r*cos(a);Z=r*sin(a);drop=max(0,1-r*r)
   light=clamp(.40-.63*sin(a)+.12*cos(a*2-.38))
   x=w*(X-s*.080*drop)*(1-squint*drop)
   z=h*(Z+.088*drop+tilt*s*X-brow*max(0,Z)**2)*(1-.061*abs(X))
   dep=.09+drop**.77 if i<=11 else -.28 if i==12 else -.72
   verts.append(c+u*x+v*z+n*(depth*dep));uv.append((.5+.47*X,.5+.47*Z))
   if i<=3:ink=mix('#0b1020',core,light*.54)
   elif i<9:
    ink=mix(shade,tip,light)
    ink=mix(ink,'#fffba5',.59*gauss(r,.632,.141)*gauss(sin(a),-.95,.32))
    ink=mix(ink,core,.77*S(.71,.90,r))
    ink=grade(ink,.88+.13*cos(j*2.13)+.10*light)
   else:ink=col('#180d1c' if i<12 else '#161729')
   colors.append(ink)
   if i:
    k=(i-1)*nn+j;l=(i-1)*nn+(j+1)%nn;faces.append((k,l,l+nn,k+nn))
 last=(len(rad)-1)*nn;faces.extend([tuple(reversed(range(nn))),tuple(last+j for j in range(nn))])
 mesh(name+' lens '+str(s),verts,faces,sk.GLOSS(),bone,colors,uv)
 basis=Matrix((u,v,n)).transposed()
 for i,(x,z,r,tone) in enumerate([(-.241,.254,.237,'#fffce3'),(.182,-.242,.097,tip)]):
  dep=depth*(.09+(1-x*x-z*z)**.77)
  R=r*min(w,h)
  ellipsoid(name+' pearl %s.%s'%(s,i),c+u*(x*w)+v*(z*h)+n*(dep+depth*.057),(R,R*.93,depth*.197),
   sk.GLINT(),tone,bone,n=12,m=6,rot=basis)
 return c,u,v,n
def lock(name,stations,normal,hue,material,bone,shade='#101426',edge='#f8ce93',turn=.0,steps=11):
 """Closed folded lock, lifted leading edge and two uneven fur ridges."""
 p=[Vector(q[:3]) for q in stations];ww=[q[3] for q in stations];hh=[q[4] for q in stations]
 section=[(-1,0),(-.73,.55),(-.51,.46),(-.19,1.04),(.12,.91),(.33,.52),(.64,.75),(.86,.31),(1,0),(.61,-.46),(.03,-.74),(-.67,-.41)]
 nn=len(section);verts=[];uv=[];faces=[];colors=[];weights=[];prev=None
 for i in range(steps+1):
  t=i/steps;o=cat(p,t);d=(cat(p,min(1,t+.003))-cat(p,max(0,t-.003))).normalized()
  n=Vector(normal);n=(n-d*d.dot(n)).normalized();u=d.cross(n).normalized()
  if prev is not None and u.dot(prev)<0:u=-u;n=-n
  assert u.length>.86,name
  prev=u;w=max(.001,cat(ww,t));h=max(.001,cat(hh,t))
  for j,(a,b) in enumerate(section):
   split=gauss(t,.71,.09)*gauss(a,-.92,.16)+gauss(t,.84,.10)*gauss(a,.87,.17)
   x=w*(a*(1-.34*split)+.07*sin(t*5+turn))
   y=h*(b+.28*a*sin(t*5+turn)-.10*a*a)
   q=o+u*x+n*y
   verts.append(q);uv.append((j/nn,t));weights.append(bone(q,t) if callable(bone) else {bone:1})
   wave=.33+.26*b-.16*a+.24*sin(pi*(t-.15))+.09*cos(turn+4*t+a*4)
   ink=mix(shade,hue,clamp(wave))
   ink=mix(ink,edge,(.125*gauss(a,-.19,.16)+.091*gauss(a,.64,.15))*S(.20,.83,t))
   ink=grade(ink,(.75+.27*S(.16,.63,t))*(.47 if b<=0 else 1))
   colors.append(ink)
   if i:
    k=(i-1)*nn+j;l=(i-1)*nn+(j+1)%nn;faces.append((k,l,l+nn,k+nn))
 faces.extend([tuple(reversed(range(nn))),tuple(steps*nn+j for j in range(nn))])
 return mesh(name,verts,faces,material,weights,colors,uv)
