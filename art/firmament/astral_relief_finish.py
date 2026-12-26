"""Original Fractured Firmament masonry and astronomical relief finish.

Modify only the existing obelisk, dial and bridge. Preserve the old
architecture, texture UVs, physical module footprints and runtime slots.
The three astronomy symbols are individual closed sculpted reliefs.
"""
import bpy,bmesh,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp,sqrt
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here));sys.path.insert(0,str(here.parent/'embervault'))
from firmament_shapes import Firmament

def G(x,c,r):return exp(-((x-c)/r)**2)
def clamp(x,a=0,b=1):return max(a,min(b,x))
def getmat(key):
 name='Embervault • '+key.replace('_',' ');m=bpy.data.materials.get(name)
 assert m,name;return m
def adapter(root):
 f=Firmament.__new__(Firmament);f.root=root;f.key=root['landmark'];f.c=root.users_collection[0]
 f.mat={k:getmat(k) for k in ('slate','slate_edge','moonstone','moon_shadow','silver','aged_silver','crystal','violet','aqua','crystal_dark','crystal_edge')}
 return f
def parts(root,prefixes):
 a=[o for o in root.children if o.type=='MESH' and any(o.name.startswith(p) for p in prefixes)]
 assert a,(root.name,prefixes);return a
def bounds(root):
 dg=bpy.context.evaluated_depsgraph_get();v=[]
 for o in root.children:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg);m=e.to_mesh();v.extend(o.matrix_local@p.co for p in m.vertices);e.to_mesh_clear()
 return [[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]]
def surface(root,prefixes):
 dg=bpy.context.evaluated_depsgraph_get();V=[];F=[]
 for o in parts(root,prefixes):
  e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();off=len(V)
  V.extend(o.matrix_local@v.co for v in m.vertices);F.extend(tuple(off+i for i in p.vertices) for p in m.loop_triangles);e.to_mesh_clear()
 return BVHTree.FromPolygons(V,F,all_triangles=True)
def front_y(tree,x,z,side=-1):
 p,n,_,d=tree.ray_cast(Vector((x,side*4,z)),Vector((0,-side,0)),8)
 if p is None:
  p,n,_,d=tree.find_nearest(Vector((x,side*.30,z)))
  assert p is not None and abs(p.x-x)<.07 and abs(p.z-z)<.07,(x,z,p)
 return p.y
def top_z(tree,x,y):
 p,n,_,d=tree.ray_cast(Vector((x,y,4)),Vector((0,0,-1)),8);assert p is not None,(x,y)
 return p.z
def make_closed(f,name,vs,fs,tags,mats,colors,far=True):
 o=f.make(name,vs,fs,mats[0],0,True,1.8)
 for m in mats[1:]:o.data.materials.append(f.mat[m])
 assert len(tags)==len(o.data.polygons)
 for p,k in zip(o.data.polygons,tags):p.material_index=k
 c=o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
 for i,v in enumerate(c.data):v.color=colors[i]
 o.data.color_attributes.active_color=c
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),name;bm.to_mesh(o.data);bm.free();o.data.update()
 o['astral_finish']='closed cast surface, attached to original architecture'
 if not far:o['relief_far_skip']=True
 return o

def medallion(f,tree,name,cx,cz,w,h,kind,far=True):
 # Two joined polar surfaces form a solid relief with asymmetric broad
 # sculpted planes rather than a texture or a series of flat decals.
 N=48;R=9;vs=[];fs=[];tags=[];cols=[]
 def shape(a):
  if kind=='compass':
   # Eight coherent pointed petals; cardinal rays extend farther.
   petal=abs(cos(a*4))**3;card=.84+.16*abs(cos(a*2))
   return (.64+.36*petal)*card
  if kind=='eclipse':return .95+.032*cos(a*2)+.021*sin(a*3)
  return .90+.085*cos(a*2)
 def point(r,a,back):
  q=shape(a);u=r*q*cos(a);v=r*q*sin(a);x=cx+w*u;z=cz+h*v;y=front_y(tree,x,z)
  if back:return (x,y+.008,z)
  if kind=='compass':
   spoke=abs(cos(a*4))**7
   d=.007+.035*(1-r*r)**.6+.019*spoke*(r**.72)*(1-r)**.35
   d+=.012*G(r,.39,.075)-.008*G(r,.69,.08)
  else:
   # Actual two unequal lunar bowls and a shadowed terminator, with a
   # soft raised silver rim and a smaller recessed crater inside the crescent.
   term=u+.19+.18*v
   lunar=.5+.5*math.tanh(term/.085)
   d=.009+.027*G(r,.86,.115)+.019*lunar*(1-r*r)**.62
   d+=.012*G(u,-.26,.27)*G(v,.36,.24)-.008*G(u,.33,.15)*G(v,-.14,.17)
  return (x,y-d,z)
 for back in (False,True):
  vs.append(point(0,0,back));cols.append((.86,.89,.97,1))
  for j in range(1,R+1):
   r=j/R
   for i in range(N):
    a=i*2*pi/N;vs.append(point(r,a,back))
    wear=.91+.045*sin(a*3+r*7)+.024*cos(a*7-r*4)
    cols.append((wear*(.94+.06*r),wear,wear*(1.01-.03*r),1))
 S=1+N*R
 for back in (False,True):
  off=S if back else 0
  for i in range(N):
   q=off+1+i;k=off+1+(i+1)%N;fs.append((off,q,k) if not back else (off,k,q));tags.append(2 if not back else 0)
  for j in range(R-1):
   r=(j+1.5)/R
   for i in range(N):
    a=off+1+j*N+i;b=off+1+j*N+(i+1)%N
    fs.append((a,b,b+N,a+N) if not back else (a,a+N,b+N,b))
    ang=(i+.5)*2*pi/N;u=r*cos(ang);v=r*sin(ang)
    if back:tag=0
    elif r>.77:tag=1
    elif kind=='compass':tag=2 if abs(cos(ang*4))>.68 or r<.32 else 0
    else:tag=2 if u+.19+.18*v>0 else 0
    tags.append(tag)
 for i in range(N):
  a=1+(R-1)*N+i;b=1+(R-1)*N+(i+1)%N
  fs.append((a,b,b+S,a+S));tags.append(1)
 return make_closed(f,name,vs,fs,tags,['aged_silver','silver','moonstone'],cols,far)

def leaf(f,tree,name,ctrl,width,mat='aged_silver',edge='silver',depth=.026,far=True):
 rows=[]
 for j in range(len(ctrl)-1):
  for i in range(5):
   t=i/5;rows.append((ctrl[j][0]*(1-t)+ctrl[j+1][0]*t,ctrl[j][1]*(1-t)+ctrl[j+1][1]*t,width[j]*(1-t)+width[j+1]*t))
 rows.append((*ctrl[-1],width[-1]))
 N=8;L=N+1;S=L*len(rows);vs=[];fs=[];tags=[];cols=[]
 for back in (False,True):
  for i,(x,z,w) in enumerate(rows):
   a=rows[max(0,i-1)];b=rows[min(len(rows)-1,i+1)];d=Vector((b[0]-a[0],b[1]-a[1])).normalized();n=Vector((-d.y,d.x))
   for j in range(L):
    u=j/N*2-1;px=x+n.x*w*u;pz=z+n.y*w*u;py=front_y(tree,px,pz)
    ridge=.19+.78*(1-abs(u))**.8-.14*G(abs(u),.46,.13)
    vs.append((px,py+(.007 if back else -.005-depth*ridge),pz))
    c=.91+.04*cos(i*.4+j*.6);cols.append((c,c*.98,c,1))
 for back in (False,True):
  off=S if back else 0
  for i in range(len(rows)-1):
   for j in range(N):
    a=off+i*L+j;b=a+L;fs.append((a,a+1,b+1,b) if not back else (a,b,b+1,a+1));tags.append(1 if not back and j in (0,N-1) else 0)
 border=list(range(L))+[i*L+N for i in range(1,len(rows))]+list(range(S-2,S-L-1,-1))+[i*L for i in range(len(rows)-2,0,-1)]
 for i,a in enumerate(border):
  b=border[(i+1)%len(border)];fs.append((a,b,b+S,a+S));tags.append(1)
 return make_closed(f,name,vs,fs,tags,[mat,edge],cols,far)

def chisel(root,prefix,kind):
 # Material and UVs remain on the original evaluated solids. Add coherent
 # edge spalls and separate stepped fault planes to the actual top surface.
 for index,o in enumerate(sorted(parts(root,(prefix,)),key=lambda q:q.name)):
  dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg)
  me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg);old=o.data
  lo=Vector([min(v.co[i] for v in me.vertices) for i in range(3)])
  hi=Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
  center=(lo+hi)*.5;half=(hi-lo)*.5;assert min(half)>.002
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces))
  bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2 if kind=='dial' else 3,use_grid_fill=True)
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.normal_update()
  pigment=bm.verts.layers.float_color.get('Pigment') or bm.verts.layers.float_color.new('Pigment')
  phase=index*2.3999+.7;side=-1 if index%2 else 1
  for v in bm.verts:
   x,y,z=((v.co[i]-center[i])/half[i] for i in range(3))
   upper=clamp((z-.35)/.58);rim=max(0,(max(abs(x),abs(y))-.4)/.60)
   fault=.27*side+side*.36*y+.13*sin(y*4.9+phase)
   cut=G(x,fault,.10)*max(0,1-.42*abs(y))
   branch=G(x,fault+.21+side*.23*y,.11)*G(y,.35,.62)
   chip=max(0,1-abs(x-.71*side)/.57-abs(y+.69)/.60)
   plane=max(0,1-abs(x+.25*side)/.75-abs(y-.23)/.93)
   amount=min(half.z*.54,.030 if kind=='bridge' else .020)*upper*(.75*cut+.44*branch+.72*chip+.12*plane)
   v.co.z-=amount
   if rim>.65 and z>.40:
    v.co.x=center.x+(v.co.x-center.x)*(1-.025*chip*upper)
    v.co.y=center.y+(v.co.y-center.y)*(1-.035*chip*upper)
   stain=min(.37,.26*cut+.16*branch+.18*chip)*upper
   fresh=.06*G(x,fault+.08,.10)*upper
   v[pigment]=(.97-stain+fresh,.98-stain*.90+fresh,1.-stain*.72+fresh,1)
  bm.normal_update();bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bm.to_mesh(me);bm.free();me.update()
  for p in me.polygons:p.use_smooth=False
  o.modifiers.clear();o.data=me;me.color_attributes.active_color=me.color_attributes['Pigment']
  o['astral_finish']='original UVs with actual chipped, stepped stone relief'
  if old.users==0:bpy.data.meshes.remove(old)
 bpy.context.view_layer.update()

def top_line(f,tree,name,pts,rad,mat='silver'):
 ps=[(x,y,top_z(tree,x,y)+.009) for x,y in pts]
 o=f.sweep(name,ps,[rad]*(len(ps)),mat,8);o['relief_far_skip']=True;return o

roots={o['landmark']:o for o in bpy.data.objects if o.get('landmark')}
keys=('astral_obelisk','star_dais','broken_bridge');before={k:bounds(roots[k]) for k in keys}
# The three repeated crescents are replaced by three distinct sky symbols,
# fitted to the original slab rather than floated in front of the spire.
r=roots['astral_obelisk'];f=adapter(r)
tree=surface(r,('Long shaped broken observatory spire','Spire shallow carved face field'))
for o in list(r.children):
 if o.type=='MESH' and o.name.startswith(('Carved small astronomical crescent','Quartz glint in lunette')):bpy.data.objects.remove(o,do_unlink=True)
medallion(f,tree,'Astronomers’ eight-direction compass • chased silver',.018,1.06,.165,.168,'compass',False)
medallion(f,tree,'Astronomers’ eclipse seal • two unequal lunar bowls',.032,1.60,.168,.179,'eclipse',True)
leaf(f,tree,'Upper observatory seal • first sweeping celestial comet',[(.10,2.33),(.15,2.22),(.11,2.12),(.03,2.04),(-.045,2.01)],[.009,.040,.046,.029,.004],depth=.030,far=False)
leaf(f,tree,'Upper observatory seal • second crossing celestial comet',[(-.05,2.35),(-.105,2.24),(-.075,2.15),(.005,2.10),(.085,2.08)],[.006,.032,.038,.023,.004],mat='silver',depth=.022,far=False)
# The actual original dial top gains fracture relief and a calibrated
# sky-locus design fitted to its separate surviving wedges.
r=roots['star_dais'];f=adapter(r);chisel(r,'Individual radial carved star dial slab','dial')
tree=surface(r,('Individual radial carved star dial slab',))
for j in (0,4,6,9,11,14):
 a=(j+.5)*2*pi/16;u=Vector((cos(a),.90*sin(a)));v=Vector((-sin(a),.90*cos(a)))
 def at(R,t):p=u*R+v*t;return (p.x,p.y)
 top_line(f,tree,'Inlaid calibrated sky-locus arrow '+str(j),[at(.46,0),at(.57,.035),at(.70,0),at(.57,-.035),at(.46,0)],.011,'silver')
 top_line(f,tree,'Short celestial measuring bar '+str(j),[at(.72,-.035),at(.72,.035)],.009,'aged_silver')
# Actual original bridge treads: broken load-bearing stone, not a flat
# texture. Three retained rail piers carry fitted comet-leaf ornaments.
r=roots['broken_bridge'];f=adapter(r);chisel(r,'Actual chipped bridge tread','bridge')
tree=surface(r,('Bridge damaged rail pier',))
for j,x in enumerate((-1.04,-.32,.39)):
 z=.10+j*.19
 leaf(f,tree,'Surviving bridge rail • carved silver leaf '+str(j),[(x+.001,z+.19),(x+.010,z+.24),(x+.018,z+.31),(x+.014,z+.37)],[.003,.012,.013,.003],mat='aged_silver',depth=.012,far=False)
bpy.context.view_layer.update()
for k in keys:
 a,b=before[k],bounds(roots[k]);print('ASTRAL FOOTPRINT',k,a,b,flush=True)
 assert all(abs(a[u][i]-b[u][i])<(.10 if i==1 else .06) for u in (0,1) for i in (0,1,2)),(k,a,b)
bpy.context.scene['astral_relief_finish']='Original cast compass/eclipsing moon/comet artwork, actual chiseled dial and bridge stones, surviving rail silverwork, retained native module footprint.'
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
