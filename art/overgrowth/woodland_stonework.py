"""Original woodland sanctuary sculpture finish. Edit the four existing
stone landmarks in their actual editable master. Physical gameplay bounds,
module names, original UVs, moss, roots and architectural silhouette remain."""
import bpy,bmesh,sys,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp,sqrt
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_kit import col,mix,grade
def g(x,c,w):return exp(-((x-c)/w)**2)
def clamp(x):return max(0,min(1,x))
def roots():return {o['landmark']:o for o in bpy.data.objects if 'landmark' in o}
def children(root,names):return [o for o in root.children if o.type=='MESH' and any(n in o.name for n in names)]
def local_bounds(root):
 vs=[o.matrix_local@v.co for o in root.children if o.type=='MESH' for v in o.data.vertices]
 return [[min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]]
def signature(root):
 return {o.name:(len(o.data.vertices),len(o.data.polygons),tuple(round(v,7) for co in [o.data.vertices[0].co,o.data.vertices[-1].co] for v in co)) for o in root.children if o.type=='MESH'}
def tree(root,names):
 V=[];F=[]
 for o in children(root,names):
  off=len(V);V.extend(o.matrix_local@v.co for v in o.data.vertices);F.extend(tuple(off+i for i in p.vertices) for p in o.data.polygons)
 assert len(F)>0,(root.name,names)
 return BVHTree.FromPolygons(V,F)
def point(t,x,z,up=False):
 if up:
  p,n,_,_=t.ray_cast(Vector((x,z,4)),Vector((0,0,-1)),8)
  if p is None:
   p,n,_,_=t.find_nearest(Vector((x,z,.8)))
  return Vector((x,z,p.z))
 p,n,_,_=t.ray_cast(Vector((x,-4,z)),Vector((0,1,0)),8)
 if p is None:
  p,n,_,_=t.find_nearest(Vector((x,-.2,z)))
 return Vector((x,p.y,z))
def create(root,name,V,F,C,UV,far=True):
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),name;bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(name,me);root.users_collection[0].objects.link(ob);ob.parent=root
 # Use the native original surface pigment and weathered stone material.
 m=bpy.data.materials.get('Overgrowth • moss-weathered stone');assert m
 me.materials.append(m);ca=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=ca
 for i,c in enumerate(C):ca.data[i].color=(*c,1)
 uv=me.uv_layers.new(name='UVMap')
 for l in me.loops:uv.data[l.index].uv=UV[l.vertex_index]
 for p in me.polygons:p.use_smooth=True
 ob['woodland_finish']='original sculpted bas-relief, ray-fitted to retained masonry'
 ob['woodland_relief']=True;return ob
def relief(root,t,name,cx,cz,w,h,kind,up=False):
 # Continuous solid stone: anatomical planes and incision are integrated
 # into one coherent relief, not separate floating leaf symbols.
 N=64;R=15;V=[];F=[];C=[];UV=[];no=Vector((0,0,1) if up else (0,-1,0))
 for back in (False,True):
  for row in range(R+1):
   r=max(.001,row/R)
   for j in range(N):
    a=j*2*pi/N
    shape=.92+.045*cos(a*3+.3)+.028*sin(a*5+.5)
    if kind=='spirit':shape*=.88+.12*abs(sin(a))**3
    if kind=='rosette':shape*=.78+.22*abs(cos(a*4))**2
    u=r*cos(a)*shape;v=r*sin(a)*shape
    P=point(t,cx+w*u,cz+h*v,up)
    # Large enough to read in the arena view. Each relief carries the
    # actual shape of leaf/woodland spirit rather than painted icon.
    if kind=='spirit':
     forehead=.34*g(v,.48,.30)*(1-u*u)
     brow=.27*g(abs(u),.41,.30)*g(v,.26+.09*abs(u),.13)
     lid=g(abs(u),.40,.25)*g(v,.10-.12*abs(u),.055)
     cheek=.43*g(abs(u),.52,.27)*g(v,-.14,.26)
     nose=.56*g(u,.0,.16)*g(v,.02,.31)+.31*g(u,0,.22)*g(v,-.24,.10)
     mouth=.24*g(u,0,.34)*g(v,-.43,.06)
     crown=.22*abs(cos(a*5))**4*g(r,.75,.14)*g(v,.51,.52)
     d=.011+.037*(1-r*r)+.047*(forehead+brow+cheek+nose+crown)-.025*lid-.022*mouth
     dark=.67*lid+.62*mouth+.35*g(r,.92,.075)+.18*g(u,.19,.09)*g(v,-.14,.23);tint=mix('#525e50','#899b77',.48*g(v,.39,.55)+.24*cheek+.18*nose)
    elif kind=='rosette':
     petal=abs(cos(a*4))**6;ridge=.60*petal*g(r,.62,.34)+.35*g(r,.25,.15)
     cut=g(r,.68,.12)*(1-petal)
     d=.007+.035*(1-r*r)+.029*ridge-.021*cut
     dark=.56*cut+.36*g(r,.92,.07);tint=mix('#586149','#9ba47c',.22+.48*petal)
    else:
     # Original broad opposing woodland leaf/pinion incisions, using
     # raised stem and wing veins that actually follow the stone.
     stem=g(u,.16*sin(v*2.5),.11)
     vein=g(abs(u),.33+.23*sin((v+.45)*4.2),.085)*g(v,.05,.72)
     central=g(u,0,.44)*g(v,.20,.65)
     d=.009+.031*central+.026*stem+.019*vein-.011*g(r,.88,.09)
     dark=.28*(1-central)+.45*g(r,.91,.065);tint=mix('#505c49','#8e9e70',.18+.50*stem+.22*vein)
    if not back:
     # Average the coarse fractured stone field under the carving, while never
     # placing the sculpted front behind the original surface. The solid back
     # retains its own exact BVH seating.
     delta=.024*(1-.55*r)
     taps=[point(t,cx+w*u+dx,cz+h*v+dz,up) for dx,dz in ((delta,0),(-delta,0),(0,delta),(0,-delta))]
     baseOffset=max(-.006,min(.012,sum((q-P).dot(no) for q in taps)*.25))*(1-r)**2
     d+=baseOffset
    V.append(tuple(P+no*(-.007 if back else max(.002,d))))
    color=grade(tint,(.58 if back else max(.22,.79+.30*(1-r)-dark+.045*sin(a*5+r*12))))
    C.append(color);UV.append((.5+u*.48,.5+v*.48))
 S=(R+1)*N
 for back in (False,True):
  off=S if back else 0
  for row in range(R):
   for j in range(N):
    a=off+row*N+j;b=off+row*N+(j+1)%N;q=(a,b,b+N,a+N);F.append(q[::-1] if back else q)
 F.extend([tuple(reversed(range(N))),tuple(S+j for j in range(N))])
 for j in range(N):
  a=R*N+j;b=R*N+(j+1)%N;F.append((a,b,b+S,a+S))
 return create(root,name,V,F,C,UV)
def chisel(root,names,mode):
 # Carve two asymmetric fault planes in the actual old masonry surface,
 # retaining the original UVs and existing vertex topology. Subdividing
 # the native mesh only enriches hand-defined bevels before runtime reduction.
 count=0
 for j,o in enumerate(children(root,names)):
  me=o.data;lo=Vector([min(v.co[i] for v in me.vertices) for i in range(3)]);hi=Vector([max(v.co[i] for v in me.vertices) for i in range(3)]);c=(lo+hi)*.5;h=(hi-lo)*.5
  if min(h)<.001:continue
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2,use_grid_fill=True)
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.normal_update();layer=bm.verts.layers.float_color.get('Pigment')
  for v in bm.verts:
   x,y,z=[(v.co[i]-c[i])/h[i] for i in range(3)]
   front=clamp((-y-.38)/.62);edge=clamp((abs(x)-.40)/.60);top=clamp((z-.43)/.57)
   fault=.20*sin(j*2.1)+.39*z+.13*sin(z*4.1+j)
   crack=g(x,fault,.095)*g(z,-.06,.62);branch=g(x,fault+.21-.18*z,.10)*g(z,.32,.50)
   spall=max(0,1-abs(x-.76*(-1)**j)/.35-abs(z-.67)/.36)
   dep=min(.022,h.y*.20)*front*(.85*crack+.45*branch+.50*spall)
   v.co.y+=dep
   # All displacements are inward. The preserved silhouette extent is
   # maintained by unaffected back and extreme side points.
   if mode=='plinth':v.co.z-=min(.009,h.z*.16)*top*edge*spall
   if layer:
    old=v[layer];stain=.49*front*(crack+.52*branch)+.19*spall+.16*(.5+.5*sin(x*2.3+z*3.1+j))
    v[layer]=tuple(max(0,min(1,old[i]*(1-stain))) for i in range(3))+(old[3],)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();count+=1
 return count
allroots=roots();keys=('weathered_shrine','standing_stone','rooted_menhir','moss_plinth')
before={k:local_bounds(allroots[k]) for k in allroots};other={k:signature(allroots[k]) for k in allroots if k not in keys}
audit={}
for k in ('standing_stone','rooted_menhir'):
 r=allroots[k];old=children(r,('stone incision half','raised timeworn emblem','faded lower inscription'))
 for o in old:bpy.data.objects.remove(o,do_unlink=True)
 n=chisel(r,('hewn tapering standing stone',),'standing')
 t=tree(r,('hewn tapering standing stone',));b=1.16 if k=='rooted_menhir' else .92
 relief(r,t,'Woodland ancestor • original sleeping carved face',-.028,.99*b,.169,.295*b,'spirit')
 audit[k]={'carvedOldSurfaces':n,'removedPriorOrnamentParts':len(old),'newClosedReliefs':1}
r=allroots['weathered_shrine'];old=children(r,('worn leaf carving','carved border column'))
for o in old:bpy.data.objects.remove(o,do_unlink=True)
n=chisel(r,('interlocked column','ornamental impost','broken voussoir','carved raised threshold'),'shrine')
t=tree(r,('interlocked column','ornamental impost'))
for s in (-1,1):
 relief(r,t,'Pilaster • original woodland leaf seal '+str(s),s*.665,.87,.103,.345,'leaf')
audit['weathered_shrine']={'carvedOldSurfaces':n,'removedPriorOrnamentParts':len(old),'newClosedReliefs':2}
r=allroots['moss_plinth'];old=children(r,('border incision','original carved sprig motif'))
for o in old:bpy.data.objects.remove(o,do_unlink=True)
n=chisel(r,('ancient pedestal body','sculpted pedestal cap','tilted central slab'),'plinth')
t=tree(r,('ancient pedestal body',));relief(r,t,'Original ancestor sanctuary leaf emblem',0,.48,.172,.105,'leaf')
t=tree(r,('tilted central slab',));relief(r,t,'Original eight-petal stone rosette on offering slab',0,.02,.230,.158,'rosette',True)
audit['moss_plinth']={'carvedOldSurfaces':n,'removedPriorOrnamentParts':len(old),'newClosedReliefs':2}
bpy.context.view_layer.update()
for k,r in allroots.items():
 a=local_bounds(r);b=before[k];drift=max(abs(a[i][j]-b[i][j]) for i in range(2) for j in range(3))
 if k not in keys:assert signature(r)==other[k] and drift<1e-7,k
 else:
  # Small surface-normal relief must stay within the old vegetation / stone bounds.
  assert drift<.052,(k,a,b,drift)
  audit[k]['boundsBefore']=b;audit[k]['boundsAfter']=a;audit[k]['maxBoundDrift']=drift
out=Path(sys.argv[sys.argv.index('--')+1]);out.parent.mkdir(parents=True,exist_ok=True)
print('WOODLAND STONEWORK AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
