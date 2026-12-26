"""Embervault native sculpture toolkit: actual profiled metalwork, fitted
sheathing, hollow flues, peened fasteners, irregular masonry and fracture.
All dimensions and construction choices are authored per existing landmark.
"""
import bpy,math,random
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt
rng=random.Random(73218)
def activate(ob):
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
def material(key,folder):
 name='Embervault • '+key.replace('_',' ')
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
 for role,socket in [('base','Base Color'),('normal','Normal'),('orm','')]:
  im=bpy.data.images.load(str(folder/(key+'-'+role+'.png')),check_existing=False);im.colorspace_settings.name='sRGB' if role=='base' else 'Non-Color';im.pack();im.filepath='//textures/'+im.name
  t=n.new('ShaderNodeTexImage');t.image=im;t.label=role
  if role=='base':l.new(t.outputs['Color'],bs.inputs[socket])
  elif role=='normal':
   q=n.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.76;l.new(t.outputs['Color'],q.inputs['Color']);l.new(q.outputs['Normal'],bs.inputs[socket])
  else:
   q=n.new('ShaderNodeSeparateColor');l.new(t.outputs['Color'],q.inputs[0]);l.new(q.outputs['Green'],bs.inputs['Roughness']);l.new(q.outputs['Blue'],bs.inputs['Metallic'])
 return m
def plain(name,col,rough=.65,metal=0,em=None):
 m=bpy.data.materials.new('Embervault • '+name);m.use_nodes=True;m.diffuse_color=(*col,1);b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if em:b.inputs['Emission Color'].default_value=(*em[0],1);b.inputs['Emission Strength'].default_value=em[1]
 return m
class Forge:
 def __init__(self,key,library,materials):
  self.c=bpy.data.collections.new('Landmark • '+key);library.children.link(self.c);self.root=bpy.data.objects.new('landmark_'+key,None);self.c.objects.link(self.root);self.root['landmark']=key;self.key=key;self.mat=materials
 def make(self,name,vs,fs,mat='iron',bevel=0,smooth=False,uv_scale=1):
  me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.validate(clean_customdata=False);me.update();me.materials.append(self.mat[mat] if isinstance(mat,str) else mat)
  uv=me.uv_layers.new(name='Painted surface UV')
  for p in me.polygons:
   n=p.normal;p.use_smooth=smooth
   # choose planar UV according to actual surface orientation; all materials
   # are periodic and have no baked highlights to contradict real geometry.
   for li in p.loop_indices:
    v=me.vertices[me.loops[li].vertex_index].co
    uv.data[li].uv=((v.y if abs(n.x)>.70 else v.x)*uv_scale,(v.y if abs(n.z)>.70 else v.z)*uv_scale)
  ob=bpy.data.objects.new(name,me);self.c.objects.link(ob);ob.parent=self.root
  if bevel:
   m=ob.modifiers.new('Hammered and chiseled bevel','BEVEL');m.width=bevel;m.segments=2;m.limit_method='ANGLE'
   m=ob.modifiers.new('Weighted face planes','WEIGHTED_NORMAL');m.keep_sharp=True
  return ob
 def block(self,name,center,dims,mat='basalt',bevel=.035,wear=.009,rotation=0):
  x,y,z=center;w,d,h=dims;vs=[]
  for s in [-1,1]:
   for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    a=u*w/2+rng.uniform(-wear,wear);b=v*d/2+rng.uniform(-wear,wear)
    vs.append((x+a*cos(rotation)-b*sin(rotation),y+a*sin(rotation)+b*cos(rotation),z+s*h/2+rng.uniform(-wear,wear)))
  return self.make(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,bevel,False,1.2)
 def plate(self,name,path,depth,mat='iron',bevel=.012):
  # A closed hand-drawn outline in X/Z with front and rear Y surface values.
  vs=[(x,y+dy,z) for dy in [0,depth] for x,y,z in path];n=len(path);fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
  return self.make(name,vs,fs,mat,bevel)
 def loft(self,name,sections,mat='iron',N=40,bevel=0,cap=True,faceted=False):
  # Horizontal elliptical rings, arbitrary centre and radii. Preserve the
  # actual curved profile rather than stacking featureless primitives.
  vs=[];fs=[]
  for x,y,z,rx,ry in sections:
   for j in range(N):a=2*pi*j/N;vs.append((x+rx*cos(a),y+ry*sin(a),z))
  for i in range(len(sections)-1):
   for j in range(N):a=i*N+j;b=i*N+(j+1)%N;fs.append((a,b,b+N,a+N))
  if cap:fs+=[tuple(range(N-1,-1,-1)),tuple((len(sections)-1)*N+j for j in range(N))]
  return self.make(name,vs,fs,mat,bevel,not faceted,1.35)
 def sweep(self,name,points,radii,mat='iron',N=20,closed=False,cap=True):
  # Parallel transported cross-section. Smooth bent tubes have an actual
  # circular surface and consistent radius at their elbows.
  pts=[Vector(p) for p in points];vs=[];fs=[];u=None
  for i,(p,r) in enumerate(zip(pts,radii)):
   t=(pts[(i+1)%len(pts)]-pts[(i-1)%len(pts)] if closed else pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
   if u is None:
    u=t.cross(Vector((0,0,1)))
    if u.length<.01:u=t.cross(Vector((0,1,0)))
   u=(u-t*u.dot(t)).normalized();v=t.cross(u).normalized()
   rx,ry=r if isinstance(r,(tuple,list)) else (r,r)
   for j in range(N):a=2*pi*j/N;vs.append(tuple(p+u*(rx*cos(a))+v*(ry*sin(a))))
  for i in range(len(pts) if closed else len(pts)-1):
   ni=(i+1)%len(pts)
   for j in range(N):k=(j+1)%N;fs.append((i*N+j,i*N+k,ni*N+k,ni*N+j))
  if cap and not closed:fs+=[tuple(range(N-1,-1,-1)),tuple((len(pts)-1)*N+j for j in range(N))]
  return self.make(name,vs,fs,mat,0,True,1.4)
 def rod(self,name,points,r,mat='copper',N=12):
  return self.sweep(name,points,[r]*len(points),mat,N)
 def ring(self,name,center,axis,R,r,mat='copper',N=38,M=10):
  p=Vector(center);n=Vector(axis).normalized();u=n.cross(Vector((0,0,1)))
  if u.length<.01:u=n.cross(Vector((0,1,0)))
  u.normalize();v=n.cross(u).normalized();pts=[p+R*(u*cos(j*2*pi/N)+v*sin(j*2*pi/N)) for j in range(N)]
  return self.sweep(name,pts,[r]*N,mat,M,True,False)
 def rivet(self,name,p,axis,r=.032,mat='brass'):
  n=Vector(axis).normalized();p=Vector(p);return self.sweep(name,[p-n*r*.16,p+n*r*.08,p+n*r*.48,p+n*r*.63],[r*.82,r,r*.72,.002],mat,10)
 def flange(self,name,p,axis,r,thickness=.075,mat='copper',count=8):
  n=Vector(axis).normalized();p=Vector(p);self.sweep(name,[p-n*thickness*.5,p-n*thickness*.36,p+n*thickness*.36,p+n*thickness*.5],[r*.94,r,r,r*.94],mat,28)
  u=n.cross(Vector((0,0,1)))
  if u.length<.01:u=n.cross(Vector((0,1,0)))
  u.normalize();v=n.cross(u)
  for j in range(count):a=j*2*pi/count;q=p+(u*cos(a)+v*sin(a))*(r*.79)+n*thickness*.53;self.rivet(name+' • peened bolt',q,n,r*.105,'brass')
 def valve(self,name,p,axis,r=.22):
  n=Vector(axis).normalized();p=Vector(p);u=n.cross(Vector((0,0,1)))
  if u.length<.01:u=n.cross(Vector((0,1,0)))
  u.normalize();v=n.cross(u)
  self.sweep(name+' spindle',[p-n*.12,p+n*.02],[r*.22,r*.24],'blackiron',16)
  self.ring(name+' hand-forged rim',p,n,r,r*.10,'brass')
  for j in range(5):
   a=j*2*pi/5;q=p+r*(u*cos(a)+v*sin(a));self.rod(name+' radial spoke',[p,p+(q-p)*.5+n*.02,q],r*.073,'copper')
  self.rivet(name+' hemispherical hub',p,n,r*.26,'brass')
 def rock(self,name,center,dims,mat='basalt',N=7,seed=None):
  # Authored angular hexagonal-to-heptagonal geology. Vary ring cross
  # sections, upper fracture slopes and striated surfaces, retain broad planes.
  r=random.Random(seed) if seed is not None else rng;x,y,z=center;w,d,h=dims;angles=[2*pi*j/N+r.uniform(-.10,.10) for j in range(N)]
  rad=[r.uniform(.68,1.17) if mat in ('slag','coal','ember','obsidian') else r.uniform(.79,1.10) for _ in angles];vs=[]
  for k,(dz,scale) in enumerate([(-.48,.84),(-.33,1),(.25,.96),(.49,.78)]):
   for j,a in enumerate(angles):
    aa=a+r.uniform(-.20,.20) if mat in ('slag','coal','ember','obsidian') else a
    ss=scale*r.uniform(.75,1.18) if mat in ('slag','coal','ember','obsidian') else scale
    vx=cos(aa)*w*.5*rad[j]*ss;vy=sin(aa)*d*.5*rad[j]*ss
    jagged=mat in ('slag','coal','ember','obsidian')
    pz=z+dz*h+r.uniform(-.17 if jagged else -.06,.17 if jagged else .06)*h+(vx*(.32 if jagged else .27) if k==3 else 0)
    # Ground bearing ring is deliberately almost planar; the upper three
    # rings retain varying fracture slopes and cuts.
    if k==0:pz=z-h*.49+r.uniform(0,.012)*h
    vs.append((x+vx+dz*w*.09,y+vy+dz*d*.06,pz))
  fs=[tuple(reversed(range(N))),tuple(3*N+j for j in range(N))]
  for k in range(3):
   for j in range(N):
    a=k*N+j;b=k*N+(j+1)%N
    if mat in ('slag','coal','ember','obsidian') and (j+k)%3!=0:fs.extend([(a,b,b+N),(a,b+N,a+N)])
    else:fs.append((a,b,b+N,a+N))
  o=self.make(name,vs,fs,mat,min(w,d,h)*.035,False,1.5)
  if 'basalt_edge' in self.mat and mat=='basalt':
   o.data.materials.append(self.mat['basalt_edge']);o.data.polygons[1].material_index=1
  return o
 def embers(self,x,y,z,scale=1):
  for j in range(9):
   a=j*2.399;r=(.03+.12*(j%3))*scale
   self.rock('Cooling clinker and live ember',(x+cos(a)*r,y+sin(a)*r,z+(j%3)*.018*scale),(.095*scale,.075*scale,.075*scale),'ember' if j%3==0 else 'slag',5)
 def foundation(self,w,d,z=.15):
  self.block('Dark basalt foundation',(0,0,z/2),(w,d,z),'basalt',.042,.018)
  self.block('Hammered bearing sill',(0,0,z+.045),(w*.92,d*.92,.09),'blackiron',.028,.007)
 def normalize(self):
  pts=[o.matrix_local@v.co for o in self.root.children for v in o.data.vertices]
  a=Vector([min(p[i] for p in pts) for i in range(3)]);b=Vector([max(p[i] for p in pts) for i in range(3)])
  q=Vector(((a.x+b.x)/2,(a.y+b.y)/2,a.z))
  for o in self.root.children:o.matrix_local=Matrix.Translation(-q)@o.matrix_local
  return tuple(round(x,3) for x in b-a)
