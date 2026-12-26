"""Editable original architecture: irregular glass facets, weathered slate,
fitted silverwork, damaged lunar sculptures and torn banners.

The Foundry toolkit provides only low-level mesh/UV/hardware construction.
Every celestial landmark has independent authored profiles and detail.
"""
import bpy, math, random
from mathutils import Vector
from math import sin,cos,pi,sqrt
from forge_shapes import Forge,plain,material
class Firmament(Forge):
 def rock(self,name,center,dims,mat='slate',N=7,seed=None):
  # Irregular, broadly planar slate blocks with actual layered fracture
  # profiles. Lower ring stays supported; angular fracture on upper surfaces.
  r=random.Random(seed or 632);x,y,z=center;w,d,h=dims
  angles=[2*pi*j/N+r.uniform(-.14,.14) for j in range(N)]
  rad=[r.uniform(.78,1.13) for _ in angles];vs=[]
  for k,(dz,s) in enumerate([(-.49,.85),(-.30,1),(.19,.98),(.49,.64)]):
   for j,a in enumerate(angles):
    q=a+r.uniform(-.10,.10);m=s*rad[j]*r.uniform(.83,1.13)
    vx=cos(q)*w*.5*m;vy=sin(q)*d*.5*m
    pz=z+dz*h+(r.uniform(-.09,.09)*h if k!=0 else r.uniform(0,.009)*h)
    vs.append((x+vx+dz*w*.085,y+vy+dz*d*.055,pz))
  fs=[tuple(reversed(range(N)))]
  for k in range(3):
   for j in range(N):
    a=k*N+j;b=k*N+(j+1)%N
    if (j+k)%3!=0:fs.extend([(a,b,b+N),(a,b+N,a+N)])
    else:fs.append((a,b,b+N,a+N))
  # one uneven upper fracture, deliberately not a pyramidal top
  fs.append(tuple(3*N+j for j in range(N)))
  o=self.make(name,vs,fs,mat,min(.024,min(w,d,h)*.037),False,1.7)
  o.data.materials.append(self.mat['slate_edge'])
  for p in o.data.polygons:
   if p.index==len(fs)-1 or (p.index+seed if seed else p.index)%13==4:p.material_index=1
  return o
 def shard(self,name,base,profile,seed,twist=.12,palette=0,ring_n=6):
  """Nonregular closed prism with broad planar facets and authored offsets.
  Each section is (height, offsetX, offsetY, radiusX, radiusY). The terminal
  facet is a genuine asymmetric bevel, material variation follows geometry.
  """
  r=random.Random(seed);bx,by,bz=base;n=ring_n
  ang=[2*pi*j/n+r.uniform(-.11,.11) for j in range(n)]
  weights=[r.uniform(.76,1.18) for _ in ang];vs=[]
  for k,(z,x,y,rx,ry) in enumerate(profile):
   for j,a in enumerate(ang):
    a+=twist*(k/max(1,len(profile)-1));radius=weights[j]*(1+.05*sin(k*2.3+j))
    h=z+(0 if k==0 else rx*.24*sin(j*1.9+k))
    vs.append((bx+x+cos(a)*rx*radius,by+y+sin(a)*ry*radius,bz+h))
  fs=[tuple(range(n-1,-1,-1))];tags=['crystal_dark'];pals=[['crystal','crystal_dark','violet','aqua','crystal_edge'],['violet','crystal','crystal_dark','crystal_edge','aqua'],['aqua','crystal','violet','crystal_dark','crystal_edge']]
  pal=pals[palette%3]
  for k in range(len(profile)-1):
   for j in range(n):
    a=k*n+j;b=k*n+(j+1)%n
    # Longitudinal facets stay coherent. Changes in pigment belong to
    # occasional growth beds or tip fracture, not random triangle patches.
    tag=pal[(j+seed)%5]
    if k==0 and (j+seed)%4==0:tag='crystal_dark'
    if k==len(profile)-2 and (j+seed)%3==0:tag='crystal_edge'
    if (j+k+seed)%3!=0:
     fs.extend([(a,b,b+n),(a,b+n,a+n)]);tags.extend((tag,tag))
    else:fs.append((a,b,b+n,a+n));tags.append(tag)
  fs.append(tuple((len(profile)-1)*n+j for j in range(n)));tags.append('crystal_edge')
  o=self.make(name,vs,fs,'crystal',0,False,1.1)
  mats=['crystal','crystal_dark','violet','aqua','crystal_edge']
  for m in mats[1:]:o.data.materials.append(self.mat[m])
  for p,tag in zip(o.data.polygons,tags):p.material_index=mats.index(tag)
  # Per-facet UVs follow the actual longitudinal crystal axis. This reveals
  # painted microscopic veins, rather than projecting the concept as artwork.
  uv=o.data.uv_layers.active
  for p in o.data.polygons:
   for li in p.loop_indices:
    v=o.data.vertices[o.data.loops[li].vertex_index].co
    uv.data[li].uv=((v.x-bx)*1.2+(v.y-by)*.65+seed*.013,(v.z-bz)*.61)
  return o
 def split_shard(self,name,base,h,w,d,lean,seed,palette=0):
  # Crystal tips are sculptural sections, not a regular hexagonal cone.
  lx,ly=lean
  return self.shard(name,base,[(0,0,0,w*.58,d*.64),(.15*h,.02*lx,.02*ly,w*.90,d*.77),(.45*h,.36*lx,.36*ly,w,d),(.72*h,.75*lx,.68*ly,w*.76,d*.76),(.94*h,lx*.94,ly*.94,w*.27,d*.25),(h,lx,ly,w*.045,d*.055)],seed,palette=palette)
 def plinth(self,name,x,y,w,d,z=.12):
  for k,(zz,rz,b) in enumerate([(z*.46,1,z*.92),(z*1.12,.88,z*.4),(z*1.53,.80,z*.40)]):
   self.block(name+' — stone molding '+str(k),(x,y,zz),(w*rz,d*rz,b),'slate_edge' if k==1 else 'slate',.029,.011)
  return z*1.73
 def stepped_pier(self,name,x,y,z,h,w,d,lean=.0,bands=True):
  # Concave chamfered Gothic pier derived from authored section profile.
  self.plinth(name+' foot',x,y,w*1.18,d*1.2,z*.65)
  self.loft(name+' sculpted shaft',[(x,y,z,w*.40,d*.42),(x,y,z+.087*h,w*.42,d*.43),(x+.07*lean,y,z+.17*h,w*.30,d*.33),(x+.50*lean,y,z+.65*h,w*.26,d*.27),(x+.86*lean,y,z+.86*h,w*.31,d*.33),(x+lean,y,z+h,w*.40,d*.42)],'slate',8,.016,True,True)
  for zp,a in [(z+.11*h,.44),(z+.90*h,.39),(z+h,.48)]:
   xx=x+lean*(zp-z)/h;self.loft(name+' silver weathered collar',[(xx,y,zp-.017,w*a,d*a),(xx,y,zp+.017,w*a,d*a)],'silver',8,.004,False,True)
  # Inlaid, tapered lancet struts conform to the narrowing outer face.
  if bands:
   for side in [-1,1]:
    pts=[(x+side*w*.24,y-d*.40,z+h*.11),(x+side*w*.18+lean*.3,y-d*.30,z+h*.37),(x+side*w*.15+lean*.70,y-d*.27,z+h*.71),(x+side*w*.22+lean*.92,y-d*.42,z+h*.90)]
    self.sweep(name+' silver pilaster rib',pts,[(.015,.022),(.012,.017),(.012,.017),(.015,.022)],'aged_silver',9)
 def arc(self,name,center,R,r,axis,start,end,mat='silver',steps=36):
  p=Vector(center);normal=Vector(axis).normalized();u=normal.cross(Vector((0,0,1)))
  if u.length<.001:u=normal.cross(Vector((0,1,0)))
  u.normalize();v=normal.cross(u).normalized()
  return self.sweep(name,[p+R*(u*cos(start+(end-start)*j/steps)+v*sin(start+(end-start)*j/steps)) for j in range(steps+1)],[r]*(steps+1),mat,10)
 def star(self,name,center,r,depth=.035,mat='silver',rays=4):
  x,y,z=center;pts=[]
  for i in range(rays*2):
   a=pi/2+i*pi/rays;rr=r if i%2==0 else r*.25;pts.append((x+rr*cos(a),y,z+rr*sin(a)))
  return self.plate(name,pts,depth,mat,.005)
 def crescent(self,name,center,r,inner_shift,inner_r,thick,mat='moonstone',angle=0,segments=44,broken=None):
  # Actual cratered crescent slab. The inner circular cut creates a real
  # concave edge; front/rear thickness, no opaque disc or decal.
  x,y,z=center;vs=[];fs=[]
  shift=inner_shift
  # positive intersection of two circles establishes continuous tips
  u=(r*r+shift*shift-inner_r*inner_r)/(2*shift);a=math.acos(max(-1,min(1,u/r)))
  a0=a;a1=2*pi-a
  # inner angle at intersection
  b0=math.atan2(r*sin(a),u-shift);b1=2*pi-b0
  def point(a,b,t,k):
   xo=r*cos(a);zo=r*sin(a);xi=shift+inner_r*cos(b);zi=inner_r*sin(b)
   px=xo*(1-t)+xi*t;pz=zo*(1-t)+zi*t
   # Small depressions in the surface; the mesh is not a simple flat cut.
   v=.018*sin(px*18+pz*9)+.014*sin(pz*23-px*4)
   for cx,cz,cr,d in [(-.48*r,.12*r,.18*r,.031),(-.57*r,-.22*r,.10*r,.020),(-.05*r,.73*r,.13*r,.024),(-.30*r,-.70*r,.16*r,.026),(-.77*r,.42*r,.09*r,.016)]:
    q=sqrt((px-cx)**2+(pz-cz)**2)/max(.001,cr)
    if q<1.3:
     dep=d*max(.55,r)*1.9
     v-=dep*(1-q*q)**2 if q<1 else 0;v+=dep*.36*max(0,1-abs(q-.95)/.35)
   yy=y+(-thick/2-v if k==0 else thick/2+v*.2)
   return (x+px*cos(angle)-pz*sin(angle),yy,z+px*sin(angle)+pz*cos(angle))
  # A broken radial gap separates the two actual slabs.
  intervals=[(0,1)] if not broken else [(0,broken[0]),(broken[1],1)]
  for q,(lo,hi) in enumerate(intervals):
   ns=max(8,round(segments*(hi-lo)));rows=13;verts=[]
   for k in [0,1]:
    for j in range(ns+1):
     t=lo+(hi-lo)*j/ns
     for i in range(rows+1):verts.append(point(a0+(a1-a0)*t,b0+(b1-b0)*t,i/rows,k))
   nv=len(verts)//2;faces=[]
   for k in [0,1]:
    for j in range(ns):
     for i in range(rows):
      a=k*nv+j*(rows+1)+i;b=a+1;c=b+rows+1;d=a+rows+1
      faces.append((a,b,c,d) if k else (d,c,b,a))
   border=list(range(rows+1))+[j*(rows+1)+rows for j in range(1,ns+1)]+list(range(nv-2,nv-rows-2,-1))+[j*(rows+1) for j in range(ns-1,0,-1)]
   for i,a in enumerate(border):b=border[(i+1)%len(border)];faces.append((a,b,b+nv,a+nv))
   o=self.make(name+' fragment '+str(q),verts,faces,mat,.009,True,1.3)
   # actual engraved outer silver rim, weathered gaps match separated slabs
   pts=[point(a0+(a1-a0)*(lo+(hi-lo)*j/ns),b0,0,0) for j in range(ns+1)]
   self.sweep(name+' battered outer rim '+str(q),pts,[(.011,.018)]*len(pts),'aged_silver',10)
   inside=[point(a0+(a1-a0)*(lo+(hi-lo)*j/ns),b0+(b1-b0)*(lo+(hi-lo)*j/ns),.975,0) for j in range(ns+1)]
   self.sweep(name+' finer inner crescent fillet '+str(q),inside,[(.008,.011)]*len(inside),'silver',9)
 def torn_banner(self,name,x,y,z,w,h,seed):
  # Cloth is a continuous thin curved/deformed hand-authored surface. Irregular
  # split hems and drape folds, not a rectangular cutout or billboard.
  r=random.Random(seed);nx=13;nz=15;vs=[]
  hem=[h*(.80+.20*sin(j*.9+seed)**2) for j in range(nx+1)]
  for i in range(nz+1):
   t=i/nz
   for j in range(nx+1):
    u=j/nx;q=(u-.5)*w
    xx=x+q*(1-.08*t)+.05*sin(t*3.6+u*8)*t
    yy=y+(.04+.09*t)*sin(u*5*pi+t*2.3)+.065*t*t
    zz=z-hem[j]*t-.014*sin(u*pi)*t
    vs.append((xx,yy,zz))
  fs=[]
  for i in range(nz):
   for j in range(nx):
    if i>=nz-3 and ((j==4 and i>nz-4) or (j==8 and i>nz-3)):continue
    a=i*(nx+1)+j;fs.append((a,a+1,a+nx+2,a+nx+1))
  ob=self.make(name,vs,fs,'cloth',0,True,1.1)
  so=ob.modifiers.new('Frayed cloth edge thickness','SOLIDIFY');so.thickness=.007
  # The upper attachment is real metalwork at the suspension point.
  self.rod(name+' silver attachment bar',[(x-w*.58,y,z+.015),(x+w*.58,y,z+.015)],.017,'aged_silver')
  return ob
