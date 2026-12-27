"""Open four flat fern crowns into a fan of curled bracken.
Edit the swept crown master once. Retain its oak sprays, the stone and
moss beneath the bracken, and every other landmark in the native gallery.
"""
import bpy,array,hashlib,sys,json
from pathlib import Path
from math import sin,cos,pi,radians
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_kit import mix,grade,clamp,smooth,material,cat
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
stand=roots['woodland_ferns']
assert not stand.get('moon_bracken')
assert sum(int(o.get('spray_groups',0)) for r in roots.values() for o in parts(r))==55
old=[o for o in parts(stand) if 'woodland fern stand' in o.name]
assert len(old)==532
original={o.name:sig(o) for r in roots.values() for o in parts(r) if o not in old}
def extrema(V):return [Vector(fn(v[i] for v in V) for i in range(3)) for fn in (min,max)]
lo,hi=extrema([o.matrix_local@v.co for o in old for v in o.data.vertices])
anchors=[]
for j in range(4):
 stem=next(o for o in old if 'woodland fern stand %d stem 0'%j in o.name)
 anchors.append(sum((stem.matrix_local@v.co for v in stem.data.vertices[:9]),Vector())/9)
for o in old:
 me=o.data;bpy.data.objects.remove(o,do_unlink=True)
 if not me.users:bpy.data.meshes.remove(me)
mat=material('Overgrowth • moonlit bracken',.87)
up=Vector((0,0,1));allparts=[]
# The four original root sites intentionally have different profiles. Long,
# open blades face the path. Shorter arched fronds close the back of the fan.
# Values are azimuth, reach, raised crest, trailing drop and lateral bend.
profiles=[
 [(186,.40,.28,.18,.08),(150,.41,.38,.13,-.04),(218,.29,.23,.12,.07),
  (104,.25,.35,.10,.07),(292,.28,.31,.21,-.06),(44,.29,.21,.12,.03),(326,.23,.30,.12,.05)],
 [(17,.58,.37,.22,.06),(61,.49,.44,.17,-.12),(112,.32,.53,.13,.13),
  (168,.34,.43,.21,-.04),(211,.31,.33,.18,-.06),(266,.26,.27,.12,.05),(333,.53,.33,.19,-.08)],
 [(66,.35,.31,.19,.05),(18,.27,.29,.14,.04),(320,.34,.21,.14,-.06),
  (148,.27,.36,.11,.03),(202,.19,.24,.12,.03),(264,.21,.20,.13,.04),(110,.28,.26,.14,.05)],
 [(150,.32,.32,.21,-.04),(99,.34,.37,.14,.03),(45,.29,.22,.14,.09),
  (18,.23,.26,.11,.05),(236,.20,.25,.11,-.02),(187,.26,.34,.08,.06),(302,.23,.21,.14,.02)]]
class Piece:
 def __init__(self,name,anchor,coil=False):
  self.name=name;self.anchor=anchor;self.coil=coil
  self.xyz=[];self.uv=[];self.pigment=[];self.faces=[]
  allparts.append(self)
 def vertex(self,p,c,u,v):
  self.xyz.append(p);self.uv.append((u,v));self.pigment.append(c)
 def stem(self,pts,sizes,side,colors):
  for i,p in enumerate(pts):
   tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
   ligament=tangent.cross(side).normalized()
   s=ligament.cross(tangent)
   for j in range(4):
    a=.5*pi*j+.42;d=cos(a)*s+sin(a)*ligament
    self.vertex(p+d*sizes[i],grade(colors[i],.81+.24*sin(a)),j/4,i/(len(pts)-1))
    if i:
     b=(i-1)*4+j;c=(i-1)*4+(j+1)%4
     self.faces.append((b,c,c+4,b+4))
  n=len(self.xyz);self.faces.extend(((3,2,1,0),(n-4,n-3,n-2,n-1)))
 def blade(self,base,axis,side,length,width,roll,tint,dip):
  b=len(self.xyz)
  # Slightly hooked distal tips and shallow, opposing sawteeth.
  for u,v,vein,light in [(0,0,0,.50),(.13,-.59,0,.77),(.34,-.93,.02,.93),(.46,-.72,.08,.87),
    (.63,-.96,-.02,1.07),(.76,-.46,.02,.96),(1,0,.04,1.06),(.72,.61,.01,.83),
    (.60,.96,0,.78),(.46,.72,.02,.74),(.28,.98,.01,.83),(.14,.68,.02,.71),(.46,0,.34,1.18)]:
   p=base+axis*(length*u)+side*(width*(v-.25*roll*u*u))
   p+=up*(length*(.14*sin(pi*u)-dip*u*u)+width*(vein+roll*v))
   q=mix(tint,'#98bc7f',max(-v,0)*.045)
   self.vertex(p,grade(q,light),.5+.5*v,u)
  for i in range(12):self.faces.append((b+i,b+(i+1)%12,b+12))
def frond(k,j,profile):
 az,L,H,drop,bend=profile;a=radians(az);v=Vector((cos(a),sin(a),0));s=up.cross(v)
 center=anchors[k];o=Piece('woodland fern stand %d open frond %d'%(k,j),center)
 def point(t):
  return center+v*(L*t**1.38)+s*(bend*sin(t*pi*.83))+up*(H*sin(t*pi*.61)-drop*t**3)
 width=.014*(.73+.58*H)
 knots=[point(i/6) for i in range(7)]
 def at(t):
  n=min(5,int(t*6));return knots[n].lerp(knots[n+1],6*t-n)
 o.stem(knots,[width*(1-.77*i/6) for i in range(7)],s,[mix('#0a1f30','#84a55a',.08+.66*i/6) for i in range(7)])
 # The woodland stand enters on the right of the opening path. Give the
 # open inward tips more rim, leaving the outward and trailing blades blue.
 sun=clamp(.25+.47*(H-.19)/.35-.17*v.x+.12*v.y+.058*sin(k+.72*j))
 for row in range(7):
  terminal=row==6
  for sign in ((0,) if terminal else (-1,1)):
   t=1. if terminal else (.17,.31,.46,.60,.74,.87)[row]+.017*sign
   p=at(t)
   tangent=(at(min(1,t+.045))-at(t-.045)).normalized()
   sidelong=up.cross(tangent).normalized()
   reach=(.067+.11*L+.073*H)*(.58 if terminal else .56+.53*sin(pi*t**.85))
   span=.035+.077*L+.032*H
   heading=(tangent*(.45+.74*t)+sidelong*sign).normalized();left=up.cross(heading).normalized()
   lift=clamp(.16+.42*sun+.32*sin(pi*.73*t)+.089*sign+.04*sin(j+t*9))
   c=mix('#0c2239','#194652',smooth((lift-.16)/.40))
   c=mix(c,'#357971',smooth((lift-.55)/.30)*.84)
   c=mix(c,'#8ea769',smooth((lift-.81)/.19)*.55)
   o.blade(p,heading,left,reach,span*(.26+.23*sin(pi*t)),sign*.28+.16*sin(7*t+k),
           c,.07+.18*t-.08*sign)
def coil(k,a,h,curl):
 v=Vector((cos(a),sin(a),0));side=up.cross(v);anchor=anchors[k]
 o=Piece('unfurling bracken %d'%k,anchor,True)
 p=[];r=[];ink=[]
 # A naked young fiddlehead uncurls with a tapering spiral. The bronze
 # tips are confined to the larger woodland stands.
 for i in range(25):
  t=i/24
  if i<=8:
   q=i/8;loc=anchor+v*(curl*(q*q-.22*sin(pi*q)))+up*(q*h)
  else:
   q=(i-8)/16;angle=pi*2.14*q;radius=.065*(1-.73*q)
   loc=anchor+v*(curl+.065-radius*cos(angle))+up*(h+radius*sin(angle))
  p.append(loc);r.append(.014+.007*t-.009*smooth((t-.87)/.13))
  ink.append(mix(mix('#0e3840','#638455',t),'#b57843',smooth((t-.31)/.44)*(.83+.10*cos(t*19))))
 o.stem(p,r,side,ink)
for k,group in enumerate(profiles):
 for j,profile in enumerate(group):frond(k,j,profile)
for k,a,h,curl in [(0,2.95,.316,.081),(1,-.53,.393,.063),(3,3.18,.267,.056)]:coil(k,a,h,curl)
# Refit the original envelope around the four immovable base points.
pts=[(q,o.anchor) for o in allparts for q in o.xyz]
neg=[min((lo[i]-h[i])/(q[i]-h[i]) for q,h in pts if q[i]<h[i]) for i in range(3)]
pos=[min((hi[i]-h[i])/(q[i]-h[i]) for q,h in pts if q[i]>h[i]) for i in range(3)]
for q,h in pts:
 for i in range(3):q[i]=h[i]+(q[i]-h[i])*(neg[i] if q[i]<h[i] else pos[i])
for piece in allparts:
 me=bpy.data.meshes.new(piece.name);me.from_pydata(piece.xyz,[],piece.faces);me.update()
 assert not me.validate(verbose=True)
 me.materials.append(mat);attr=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=attr
 for i,c in enumerate(piece.pigment):attr.data[i].color=(*c,1)
 layer=me.uv_layers.new(name='UVMap')
 for loop in me.loops:layer.data[loop.index].uv=piece.uv[loop.vertex_index]
 for poly in me.polygons:poly.use_smooth=True
 me.update();assert all(p.area>1e-9 for p in me.polygons)
 ob=bpy.data.objects.new(piece.name,me);stand.users_collection[0].objects.link(ob);ob.parent=stand;ob['folded_fern']=True
 ob['fiddleheads']=int(piece.coil)
 assert sum(len(p.vertices)-2 for p in me.polygons)==(196 if piece.coil else 208)
bpy.context.view_layer.update()
stand['moon_bracken']=True
drift=max(abs(bounds0[k][j][i]-bounds(r)[j][i]) for k,r in roots.items() for j in range(2) for i in range(3))
assert drift<1e-5 and all(sig(bpy.data.objects[k])==v for k,v in original.items())
audit={'otherMeshes':len(original),'boundDrift':drift,'rootSites':len(anchors),
 'fronds':sum(not p.coil for p in allparts),'fiddleheads':sum(p.coil for p in allparts),
 'openLeaflets':sum((len(p.faces)-26)//12 for p in allparts if not p.coil)}
print('MOON BRACKEN AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
