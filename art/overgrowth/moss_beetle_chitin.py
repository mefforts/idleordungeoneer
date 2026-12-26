"""Native Moss Beetle sculpture: layered dark jade chitin, asymmetric
elytron channels, tendon-like limb contours and weathered ivory mandibles.
The six existing woodland creatures, original rig and all clips survive."""
import bpy,sys,math,json,hashlib,array
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_kit import mix,grade,smooth
def sat(t):return max(0.,min(1.,t))
def S(a,b,t):return smooth(sat((t-a)/(b-a)))
def G(t,c,w):return exp(-((t-c)/w)**2)
def parts(r):return sorted((o for o in r.children_recursive if o.type=='MESH'),key=lambda o:o.name)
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

def uv_for(o):
 if not o.data.uv_layers.active:return {}
 uv=o.data.uv_layers.active.data;mapping={}
 for q in o.data.loops:mapping.setdefault(q.vertex_index,tuple(uv[q.index].uv))
 return mapping
rigs={r['creature']:r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')}
assert len(rigs)==6;rig=rigs['moss_beetle'];assert len(rig.data.bones)==24 and not rig.get('moss_beetle_chitin_v1')
P0=parts(rig);oldBounds=bounds(P0)
shell=[o for o in P0 if 'sculpted divided elytron' in o.name]
scutes=[o for o in P0 if 'laminated chitin shield' in o.name]
leg=[o for o in P0 if 'articulated leg' in o.name]
head=[o for o in P0 if any(k in o.name.lower() for k in ('sculpted armored stag head','sloping head brow','cheek plate'))]
jaw=[o for o in P0 if any(k in o.name.lower() for k in ('curved carved mandible','inner tooth'))]
details=[o for o in P0 if any(k in o.name.lower() for k in ('carved elytron edge','leg dorsal shield','tibia blade','abdominal interlocking rib'))]
moss=[o for o in P0 if 'elytron moss' in o.name.lower() or 'small dorsum fern' in o.name.lower()]
assert len(shell)==2 and len(scutes)==16 and len(leg)==6 and len(head)>=5 and len(jaw)>=8,(len(shell),len(scutes),len(leg),len(head),len(jaw),len(details),len(moss))
target=set(shell+scutes+leg+head+jaw+details+moss)
intact={o.name:digest(o) for o in P0 if o not in target}
others={o.name:digest(o) for r in rigs.values() if r!=rig for o in parts(r)}
top={o.name:digest(o,False) for o in target}
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
clips={a.name:tuple(a.frame_range) for a in bpy.data.actions if a.name.startswith('moss_beetle • ')}
assert len(clips)==3
carved=0;scuteCount=0;limbs=0;headCount=0;colored=0;maxMove=0.
for o in sorted(target,key=lambda q:q.name):
 m=o.data;pg=m.color_attributes.get('Pigment')
 if not pg:continue
 lo,hi=bounds([o]);center=(lo+hi)*.5;uv=uv_for(o);m.update()
 old=[v.co.copy() for v in m.vertices];normal=[v.normal.copy() for v in m.vertices]
 for v,p,n in zip(m.vertices,old,normal):
  x,y,z=p;u,t=uv.get(v.index,(sat((abs(x)-min(abs(lo.x),abs(hi.x)))/max(.001,hi.x-lo.x)),sat((y-lo.y)/max(.001,hi.y-lo.y))))
  u=sat(u);t=sat(t);sgn=1 if x>=0 else -1;delta=Vector((0,0,0))
  prev=tuple(pg.data[v.index].color[:3]);shade=sat(.5+.45*n.z);border=sin(pi*u)**.72*sin(pi*t)**.72
  if o in shell:
   # The outer and inner skin use the same original UV and exact displacement,
   # retaining the closed carapace thickness without faked texture geometry.
   sweep=.040*sin(4.6*t+sgn*.54)+.025*t*t
   groove=max(G(u,.21+sweep,.031),.87*G(u,.46+sweep*.72,.038),.77*G(u,.72-sweep*.53,.046))
   ridge=max(.66*G(u,.12+sweep,.065),G(u,.34+sweep*.85,.07),.73*G(u,.61-sweep*.4,.088))
   cross=G(t,.57+.095*sin(8*u+sgn*.45),.040)*G(u,.72,.23)
   dr=border*(.0092*ridge-.0072*groove-.0032*cross)
   # A curved, tapered keel and separate side plane rather than a uniform dome.
   delta=Vector((sgn*dr*.31,0,dr*(.97-.29*u)))
   col=mix('#132f2b','#4f815a',.25+.42*shade+.18*ridge)
   col=mix(col,'#102725',.58*groove+.12*cross)
   col=mix(col,'#a3b080',.24*ridge*shade+.13*G(t,.85,.14)*u)
   col=mix(col,'#887555',.09+.13*G(u,.91,.085)*(.7+.3*sin(t*9)))
   col=mix(prev,col,.74)
   carved+=delta.length>.00015
  elif o in scutes:
   keel=G(u,.48+.08*sin(5*t+sgn*.6),.18)
   notch=G(t,.57+.14*(u-.5),.042)
   dr=border*(.0042*keel-.0028*notch)
   # Preserve seated edge and near/far skin continuity of every small plate.
   delta=n*dr*max(0.,n.z)
   col=mix('#163a32','#65916b',.24+.48*shade+.12*keel)
   col=mix(col,'#23312d',.29*notch);col=mix(col,'#a89351',.21*G(t,.85,.17)*shade)
   col=mix(prev,col,.70);scuteCount+=delta.length>.00012
  elif o in leg:
   name=o.name[-2:];b=rig.data.bones.get('moss_beetle_leg'+name)
   if b is not None:
    axis=(b.tail_local-b.head_local).normalized();h=(p-b.head_local).dot(axis)
    along=sat(h/max(.001,b.length))
   else:along=t
   compression=G(along,.52,.27)*S(.11,.22,z)*S(.02,.13,t)*(1-S(.82,.98,t))
   # Joint collars and the side tendon taper with the original leg bones.
   band=G(along,.64,.09);dr=compression*(.0043*max(0,abs(n.x))-.0031*band+.0018*max(0,n.z))
   delta=n*dr;col=mix(prev,'#253b35',.48);col=mix(col,'#718568',.28*compression*shade)
   limbs+=delta.length>.00010
  elif o in head:
   brow=G(z,.42,.09)*G(abs(x),.13,.095)*max(0,n.z)
   cheek=G(z,.29,.09)*G(abs(x),.18,.07)*abs(n.x)
   delta=n*(.0038*brow-.0029*cheek)*S(.23,.34,z)*(1-S(.51,.56,z))
   col=mix(prev,'#355148',.46);col=mix(col,'#99a16f',.22*brow)
   headCount+=delta.length>.00012
  elif o in jaw:
   tip=S(.64,.90,t);wear=G(t,.57,.23)*(.5+.5*abs(n.x))
   col=mix('#5c553c','#e3cb90',.36+.45*tip+.16*shade)
   col=mix(col,'#a28955',.20*wear);col=mix(prev,col,.65)
  elif o in details:
   col=mix(prev,'#a39057' if 'edge' in o.name else '#425e48',.56+.12*shade)
  else:
   leafTip=S(.62,.96,t);col=mix(prev,'#54784c',.42);col=mix(col,'#acb771',.20*leafTip)
  if delta.length:
   v.co+=delta;maxMove=max(maxMove,delta.length)
  pg.data[v.index].color=(*grade(col,.86+.18*shade),1);colored+=1
 m.update()
assert carved>650 and scuteCount>300 and limbs>120 and headCount>70 and maxMove<.012 and maxMove>.003 and colored>4500,(carved,scuteCount,limbs,headCount,maxMove,colored)
assert all(digest(bpy.data.objects[n])==h for n,h in intact.items())
assert all(digest(bpy.data.objects[n])==h for n,h in others.items())
assert all(digest(bpy.data.objects[n],False)==h for n,h in top.items())
assert all(b.matrix_local==rest[b.name] for b in rig.data.bones)
assert all(tuple(bpy.data.actions[n].frame_range)==r for n,r in clips.items())
newBounds=bounds(P0);drift=max(abs(a[k]-b[k]) for a,b in zip(oldBounds,newBounds) for k in range(3));assert abs(oldBounds[0].z-newBounds[0].z)<1e-6 and drift<.014,(oldBounds,newBounds)
rig['moss_beetle_chitin_v1']=True
audit=dict(originalClosedElytra=len(shell),sculptedElytronVertices=carved,originalScutes=len(scutes),sculptedScuteVertices=scuteCount,sculptedLimbVertices=limbs,sculptedHeadVertices=headCount,paintedChitinAndFoliageVertices=colored,maxSculptMotion=maxMove,originalFittedPartsExact=len(intact),otherCreaturesExact=5,originalWeightsUVTopologyExact=True,originalFloorExact=True,maxBoundDrift=drift,bones=len(rest),clips=list(clips))
print('MOSS BEETLE CHITIN AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
