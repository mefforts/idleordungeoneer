"""Rest the oak leaves on slender branches in real folded sprays.
One-time native edit of the Lantern Arch master. The new growth follows
all fifty-five original sprouting sites and keeps both oaks' exact extents.
"""
from pathlib import Path
import bpy,array,hashlib,json,sys,random
from math import pi,cos,sin,atan2,sqrt
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_kit import mix,grade,clamp,material,smooth,gauss
out=Path(sys.argv[sys.argv.index('--')+1])
roots={r['landmark']:r for r in bpy.data.objects if r.get('landmark')}
assert len(roots)==12 and roots['weathered_shrine'].get('votive_ironwork')
def parts(r):return [o for o in r.children if o.type=='MESH']
def vecbuf(c,a,n):
 b=array.array('f',[0])*(len(c)*n);c.foreach_get(a,b);return b.tobytes()
def sig(o,paint=True):
 m=o.data;h=hashlib.sha256()
 h.update(vecbuf(m.vertices,'co',3));h.update(vecbuf(m.loops,'vertex_index',1))
 for l in m.uv_layers:h.update(vecbuf(l.data,'uv',2))
 for mat in m.materials:h.update(mat.name.encode())
 if paint:
  for a in m.color_attributes:h.update(vecbuf(a.data,'color',4))
 return h.hexdigest()
def bounds(r):
 lo=Vector((1e6,)*3);hi=-lo
 for o in parts(r):
  for v in o.bound_box:
   q=o.matrix_local@Vector(v)
   for j in range(3):
    lo[j]=min(lo[j],q[j]);hi[j]=max(hi[j],q[j])
 return lo,hi
bpy.context.view_layer.update()
bounds0={k:bounds(r) for k,r in roots.items()}
old={o.name:sig(o) for r in roots.values() for o in parts(r)}
changed=set();audit={}
# The crown is viewed from above at less than an inch wide in combat.
# A restrained two-tone fold reads at that size, a bark normal map does not.
mat=material('Overgrowth • autumn and jade oak sprays',.86)
profiles=[ # angle off the mother branch, reach, rise, bend, leaves
 (.08,1.00,-.22,.04,7),(-.87,.83,-.32,-.08,7),(.76,.79,.12,.07,7),
 (1.59,.60,.52,-.1,5),(-1.62,.79,.20,.08,7),(2.63,.65,.18,.04,5),
 (-2.63,.59,.51,-.1,5),(-.55,.48,.92,.06,7)]
zaxis=Vector((0,0,1))
def extrema(points):return [Vector(fn(q[j] for q in points) for j in range(3)) for fn in (min,max)]
def tones(tw,lift,warm):
 if tw:
  dark,half,lit,rim='#132135','#622e39','#b6492f','#dc943f'
 else:
  dark,half,lit,rim='#0b2336','#144056','#2d7468','#8bac63'
 c=mix(dark,half,smooth((lift-.12)/.46))
 c=mix(c,lit,smooth((lift-.50)/.27)*(.58+.42*warm))
 return mix(c,rim,smooth((lift-.73)/.23)*warm)
def sculpt(r):
 tw=r['landmark']=='twisted_oak'
 rng=random.Random(1358 if tw else 447)
 ob=next(o for o in parts(r) if 'densely sculpted leaf canopy' in o.name)
 assert not ob.get('spray_groups') and not ob.data.shape_keys
 changed.add(ob.name);oldmesh=ob.data
 V=[v.co.copy() for v in oldmesh.vertices];lo,hi=extrema(V)
 groups=len(V)//(113*9);assert groups==(25 if tw else 30)
 # Find the terminal rings of the original branch meshes in crown space.
 # Closest-point guesses are unsafe where two branches overlap.
 tips={}
 for o in parts(r):
  if not any(label in o.name for label in ('major reaching bough','forked crown branch','ancient sculpted trunk')):continue
  n=13 if 'forked' in o.name else 29 if 'major' in o.name else 64
  T=ob.matrix_local.inverted()@o.matrix_local
  # Carving the hollow reordered the trunk vertices.
  ring=sorted(o.data.vertices,key=lambda v:v.co.z)[-n:] if n==64 else o.data.vertices[-n:]
  tips[o.name.split(' • ')[-1]]=sum((T@v.co for v in ring),Vector())/n
 growth=[]
 for i in range(6 if tw else 7):
  for j in range(3):
   if not (tw and i==1 and j==2):growth.append(tips['forked crown branch %s.%s'%(i,j)])
  growth.append(tips['major reaching bough '+str(i)])
 growth.extend([tips['ancient sculpted trunk']]*2)
 assert len(growth)==groups
 xyz=[];colors=[];faces=[];uv=[];anchors=[];junctions=[]
 def append(p,tint,s,t):
  xyz.append(p);colors.append(tint);uv.append((s,t))
 # Grouped sprays use real stems, each ending inside the crown cluster.
 def spray(hub,orient,j,scale,sunlit,base_warm,seed):
  rotation,reach,rise,drift,n=profiles[j]
  direction=orient+rotation+rng.uniform(-.22,.22)
  axis=Vector((cos(direction),sin(direction),0))
  side=zaxis.cross(axis)
  length=(reach+rng.uniform(-.11,.13))*.37*scale
  bend=drift*scale
  tip=hub+axis*length+zaxis*(rise+rng.uniform(-.08,.12))*.29*scale
  knot=hub.lerp(tip,.54)+side*bend*.38+zaxis*.063*scale
  ups=(tip-hub).normalized().cross(side)
  k=len(xyz);junctions.append((k,hub))
  for h,(p,l) in enumerate(((hub,.017),(knot,.011),(tip,.005))):
   for i in range(4):
    a=pi*.5*i+.6
    append(p+l*scale*(cos(a)*side+sin(a)*ups),mix('#152033','#815235',(.48+.42*sin(a))*sunlit),i/4,h/2)
    if h:
     b=k+4*(h-1)+i;c=k+4*(h-1)+(i+1)%4
     faces.append((b,c,c+4,b+4))
  faces.extend(((k+3,k+2,k+1,k),(k+8,k+9,k+10,k+11)))
  lift=clamp(sunlit+.22*rise+.10*cos(direction+1.54)+.06*sin(seed*1.46+j))
  warmth=clamp(base_warm+.12*sin(j*2.8+seed))
  for i in range(n):
   end=i==n-1;s=1 if i%2==0 else -1
   t=1. if end else .17+.61*(i//2)/(n//2-1)+rng.uniform(-.05,.06)
   p=hub.lerp(knot,t/.54) if t<.54 else knot.lerp(tip,(t-.54)/.46)
   # Keep paired blades independent. Shorter blades open on either
   # side of the spine. Broader terminal blades pull with the wind.
   delta=rng.uniform(-.16,.16) if end else s*(1.27-.48*t+rng.uniform(-.12,.13))
   forward=axis*cos(delta)+side*sin(delta)
   lateral=zaxis.cross(forward)
   m=scale*rng.uniform(.81,1.16)
   L=(.216 if end else .172+.034*t)*m
   w=L*(.36+rng.uniform(-.045,.065))
   curl=s*rng.uniform(.022,.12)
   roll=rng.uniform(-.32,.30)+s*.16
   fall=.097+.22*t-.24*rise+rng.uniform(-.18,.22)
   tone=tones(tw,clamp(lift+.07*t+rng.uniform(-.057,.052)),warmth)
   b=len(xyz)
   scallop=.17+.11*sin(i+seed+j*2)
   for u,v,rib,light in [(0,0,0,.48),(.235,-.84,.05,.75),(.408,-.81+scallop,.11,.95),(.60,-1,.07,1.06),
      (.67,-.48+.34*scallop,-.02,.92),(1.,0,.02,1.04),(.67,.42,-.04,.86),(.52,.94,0,.83),
      (.39,.86-.88*scallop,.01,.76),(.25,.73,.04,.66),(.51,0,.31,1.14)]:
    q=p+forward*L*u+lateral*(w*v+curl*L*u*u)
    q+=zaxis*(L*(.21*sin(pi*u)-fall*u*u)+w*(rib+roll*v))
    ink=mix(tone,'#ffcf60' if tw else '#c0d481',smooth((lift-.63)/.34)*warmth*.23*max(0,-v))
    append(q,grade(ink,light),.5+.5*v,u)
   for j0 in range(10):
    a0=b+j0;a1=b+(j0+1)%10
    assert (xyz[a0]-xyz[b+10]).cross(xyz[a1]-xyz[b+10]).z>0
    faces.append((a0,a1,b+10))
 for k in range(groups):
  src=V[k*113*9:(k+1)*113*9:9]
  hub=growth[k];offset=sum(src,Vector())/len(src)-hub
  assert offset.length<(.13 if k<groups-2 else .46),(r.name,k,offset,hub)
  start=len(xyz)
  scale=clamp(sqrt(sum((q-hub).length_squared for q in src)/len(src))/.345,.81,1.22)
  orient=atan2(hub.y,hub.x+.19)+.27*sin(.77*k) if k<groups-2 else atan2(offset.y,offset.x)
  lift=clamp(.35+.44*(hub.z-1.94)-.092*hub.y-.061*hub.x+.11*sin(3.93*k))
  warm=.62+.32*cos(k*.93-hub.x+hub.y)
  for j in range(len(profiles)):spray(hub,orient,j,scale,lift,warm,k)
  anchors.extend([hub]*(len(xyz)-start))
 # Fit along the growing direction. Scaling from each attachment site
 # keeps all twig bases planted on the original sawn ends.
 neg=[min((lo[i]-h[i])/(q[i]-h[i]) for q,h in zip(xyz,anchors) if q[i]<h[i]) for i in range(3)]
 pos=[min((hi[i]-h[i])/(q[i]-h[i]) for q,h in zip(xyz,anchors) if q[i]>h[i]) for i in range(3)]
 for q,h in zip(xyz,anchors):
  for i in range(3):q[i]=h[i]+(q[i]-h[i])*(neg[i] if q[i]<h[i] else pos[i])
 assert all((sum(xyz[k:k+4],Vector())/4-h).length<.006 for k,h in junctions)
 me=bpy.data.meshes.new(r['landmark']+' folded leaves and living stems')
 me.from_pydata(xyz,[],faces);me.update();me.materials.append(mat)
 assert not me.validate(verbose=True)
 assert all(t.area>1e-9 for t in me.polygons)
 pv=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=pv
 for i,c in enumerate(colors):pv.data[i].color=(*c,1)
 lay=me.uv_layers.new(name='UVMap')
 for loop in me.loops:lay.data[loop.index].uv=uv[loop.vertex_index]
 for poly in me.polygons:poly.use_smooth=True
 me.update()
 assert sum(len(p.vertices)-2 for p in me.polygons)==660*groups
 ob.data=me;ob['spray_groups']=groups
 if not oldmesh.users:bpy.data.meshes.remove(oldmesh)
 audit[r['landmark']]={'groups':groups,'sprays':groups*8,'leaves':groups*50,'near':groups*660,'far':groups*312}
for k in ('ancient_oak','twisted_oak'):sculpt(roots[k])
bpy.context.view_layer.update()
for name,v in old.items():
 if name not in changed:assert sig(bpy.data.objects[name])==v,name
drift=max(abs(bounds0[k][j][i]-bounds(r)[j][i]) for k,r in roots.items() for j in range(2) for i in range(3))
assert drift<1e-5 and len(changed)==2
audit.update(untouched=len(old)-len(changed),maxBoundsDrift=drift)
print('SWEPT CROWN AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
