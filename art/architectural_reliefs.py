"""Original sculpted architectural iconography, fitted to existing native
landmarks. The Night Archivists guard the broken astral arch. The Embervault
forge carries the cast mask of its nameless firekeeper. No new world modules."""
import bpy,bmesh,sys,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp,sqrt
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'embervault'))
from forge_shapes import Forge
from pathlib import Path

def G(x,c,r):return exp(-((x-c)/r)**2)
def lookup(key):
 matches=[m for m in bpy.data.materials if m.name=='Embervault • '+key]
 assert len(matches)==1,(key,[m.name for m in bpy.data.materials])
 return matches[0]
def adapter(root,keys):
 f=Forge.__new__(Forge);f.root=root;f.key=root['landmark'];f.c=root.users_collection[0]
 f.mat={k:lookup(k) for k in keys};return f
def local_bounds(root):
 deps=bpy.context.evaluated_depsgraph_get();pts=[]
 for o in root.children:
  if o.type!='MESH':continue
  ev=o.evaluated_get(deps);me=ev.to_mesh()
  pts.extend(o.matrix_local@v.co for v in me.vertices);ev.to_mesh_clear()
 return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
def surface(root,names):
 deps=bpy.context.evaluated_depsgraph_get();pts=[];faces=[]
 for o in root.children:
  if o.type!='MESH' or not any(o.name.startswith(n) for n in names):continue
  ev=o.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles()
  a=len(pts);pts.extend(o.matrix_local@v.co for v in me.vertices)
  faces.extend(tuple(a+v for v in t.vertices) for t in me.loop_triangles);ev.to_mesh_clear()
 assert len(faces)>0,names
 return BVHTree.FromPolygons(pts,faces,all_triangles=True)
def hit(tree,x,z):
 p,n,idx,d=tree.ray_cast(Vector((x,-3,z)),Vector((0,1,0)),6)
 if p is None:
  p,n,idx,d=tree.find_nearest(Vector((x,0,z)))
  assert p is not None and abs(p.x-x)<.14 and abs(p.z-z)<.16,(x,z,p)
 return p.y
def rowmesh(f,name,rows,n,position,frontmat,edgemat,paint=None):
 # Ordered artistic cross-sections. Create closed front/back surfaces
 # with coherent cheek/brow and robe topology, not stacked primitives.
 vs=[];fs=[];ids=[]
 for back in (False,True):
  for i,(z,w,c) in enumerate(rows):
   for j in range(n+1):
    u=j/n*2-1;vs.append(position(z,w,c,u,back))
 size=len(vs)//2
 for k in (0,1):
  for i in range(len(rows)-1):
   for j in range(n):
    a=k*size+i*(n+1)+j;b=a+n+1
    fs.append((a,a+1,b+1,b) if not k else (a,b,b+1,a+1))
    ids.append(paint((rows[i][0]+rows[i+1][0])*.5,(j+.5)/n*2-1) if not k and paint else 0)
 border=list(range(n+1))+[i*(n+1)+n for i in range(1,len(rows))]+list(range(size-2,size-n-2,-1))+[i*(n+1) for i in range(len(rows)-2,0,-1)]
 for i,a in enumerate(border):
  b=border[(i+1)%len(border)];fs.append((a,b,b+size,a+size));ids.append(1)
 o=f.make(name,vs,fs,frontmat,0,True,1.5);o.data.materials.append(f.mat[edgemat])
 for p,i in zip(o.data.polygons,ids):p.material_index=i
 o['architectural_finish']='figurative relief';return o
def profile(keys,n):
 rows=[]
 for k in range(len(keys)-1):
  a,b=keys[k:k+2]
  for j in range(n):
   t=j/n;rows.append(tuple(x+(y-x)*t for x,y in zip(a,b)))
 return rows+[keys[-1]]
def face(f,tree,name,x,z,w,h,depth,kind):
 # Profile is chin, jaw, cheek, temple, brow, forehead, crown. A continuous
 # sculpt with defined nasal bridge, eyelids, upper lip and cheek planes.
 keys=[(-1,.12,0),(-.83,.52,0),(-.64,.73,0),(-.34,.94,.01),(-.05,1,.0),(.24,.93,0),(.47,.85,0),(.68,.79,.015),(.87,.57,.01),(1,.19,.01)]
 rows=profile(keys,4)
 def position(v,width,c,u,back):
  xx=x+w*(u*width+c);zz=z+h*v
  y=hit(tree,xx,zz)
  # Sculpted shell sinks slightly into the existing masonry.
  if back:return (xx,y+.012,zz)
  q=u*width;side=abs(q);edge=max(0,1-u*u)**.63
  form=.38+.17*G(v,-.43,.24)+.11*G(v,.65,.30)
  form+=.40*G(q,0,.18)*G(v,-.12,.32)+.19*G(q,0,.11)*G(v,-.29,.12)
  form+=.19*G(side,.48,.22)*G(v,-.27,.21)
  form+=.20*G(side,.42,.28)*G(v,.25,.105)
  form-=.19*G(side,.43,.22)*G(v,.065,.09)
  form+=.09*G(q,0,.40)*G(v,-.58,.09)-.08*G(q,0,.44)*G(v,-.68,.04)
  if kind=='fire':
   form+=.11*G(side,.66,.20)*G(v,.31,.22)
   form-=.13*G(side,.40,.17)*G(v,.03+side*.10,.057)
  else:
   form+=.07*G(q,0,.25)*G(v,.72,.15)
  return (xx,y-.004-depth*edge*form,zz)
 def paint(v,u):
  return 1 if (.22<abs(u)<.72 and -.01<v<.10 and kind!='fire') or (.22<abs(u)<.72 and .04<v<.15 and kind=='fire') or (abs(u)<.38 and -.70<v<-.65) else 0
 return rowmesh(f,name,rows,28,position,'silver' if kind=='night' else 'copper','aged silver' if kind=='night' else 'blackiron',paint)
def robe(f,tree,x,z,name,lean):
 keys=[(-1,.13,0),(-.88,.80,-.10),(-.64,.74,-.05),(-.30,.67,.03),(.15,.58,.08),(.37,.81,.03),(.62,1,.00),(.82,.62,0),(1,.21,0)]
 rows=profile(keys,3)
 def p(v,w,c,u,back):
  q=u*w;xx=x+.095*(q+c)+lean*(v+1)*.5;zz=z+.43*v
  y=hit(tree,xx,zz)
  if back:return (xx,y+.012,zz)
  # Long radial gilded robe folds with paired arms crossing over a seal.
  edge=(max(0,1-u*u)**.7)
  pleat=(.004+.010*cos(q*14+v*.8)**2)*G(v,-.23,.75)
  shoulder=.025*G(v,.56,.24)*G(abs(q),.49,.35)
  clasp=.016*G(v,.22,.14)*G(q,.0,.40)
  return(xx,y-.004-edge*(.018+pleat+shoulder+clasp),zz)
 return rowmesh(f,name,rows,20,p,'aged silver','slate edge')
def path_fit(f,tree,name,points,r,mat):
 pts=[]
 for x,z,offset in points:pts.append((x,hit(tree,x,z)-offset,z))
 o=f.sweep(name,pts,[r]*len(pts),mat,8);o['architectural_finish']='fitted contour';return o
def night(root):
 f=adapter(root,['slate','slate edge','silver','aged silver'])
 tree=surface(root,['Tall divided gateway pilaster sculpted shaft'])
 for ob in list(root.children):
  if ob.name.startswith('Gate pier celestial boss'):bpy.data.objects.remove(ob,do_unlink=True)
 for x,s in [(-.878,-1),(.791,1)]:
  # Silvercarved Watchers: the surviving faces and long folded robes are
  # part of the original piers, centered between existing fluted ribs.
  face(f,tree,'Night Archivist • chased lunar visor '+str(s),x,1.515,.083,.145,.074,'night')
  robe(f,tree,x,0.94,'Night Archivist • folded memorial robes '+str(s),s*.009)
  for k in [-1,1]:
   path_fit(f,tree,'Archivist swept shoulder mantle',[(x+k*.024,1.42,.035),(x+k*.076,1.37,.038),(x+k*.089,1.26,.040),(x+k*.057,1.12,.024)],.009,'silver')
   path_fit(f,tree,'Archivist tapered crown crest',[(x+k*.025,1.61,.038),(x+k*.045,1.68,.033),(x+k*.076,1.72,.018)],.008,'silver')
   path_fit(f,tree,'Weathered robe hem fillet',[(x+k*.014,.54,.013),(x+k*.055,.62,.022),(x+k*.054,.78,.022)],.0055,'silver')
  path_fit(f,tree,'Raised headpiece ridge',[(x,1.63,.051),(x+.006*s,1.72,.043),(x+.011*s,1.76,.017)],.010,'silver')
  # Slender seal held between real folded forearms.
  yy=hit(tree,x,1.155)-.050
  f.ring('Archivist oath seal',(x,yy,1.155),(0,1,0),.032,.007,'silver',20,8)
  f.rod('Archivist seal clasp',[(x,yy-.006,1.116),(x,yy-.008,1.193)],.005,'silver',8)
 # A real articulated open silver lodestar wraps the previous tiny planar
 # pendant. Its pivot carries a faceted central lens, not a billboard.
 for ob in list(root.children):
  if ob.name.startswith('Gate hanging lodestar'):bpy.data.objects.remove(ob,do_unlink=True)
 c=(-.048,.112,2.673)
 f.ring('Suspended celestial instrument • exterior meridian',c,(0,1,.0),.152,.013,'silver',40,8)
 f.ring('Suspended celestial instrument • inclined inner meridian',c,(.8,.5,.3),.119,.010,'aged silver',32,8)
 f.ring('Suspended celestial instrument • polar meridian',c,(.1,.5,.85),.087,.008,'silver',28,8)
 vs=[(c[0],c[1],c[2]+.115),(c[0]-.053,c[1],c[2]),(c[0],c[1]-.060,c[2]),(c[0]+.053,c[1],c[2]),(c[0],c[1]+.060,c[2]),(c[0],c[1],c[2]-.115)]
 fs=[(0,2,1),(0,3,2),(0,4,3),(0,1,4),(5,1,2),(5,2,3),(5,3,4),(5,4,1)]
 f.make('Suspended celestial instrument • actual cut silver lens',vs,fs,'silver',0,False,1)
 for s in [-1,1]:
  f.rod('Lodestar axis finial',[(c[0],c[1],c[2]+s*.12),(c[0],c[1],c[2]+s*.19)],.012,'aged silver',8)
def fire(root):
 f=adapter(root,['iron','blackiron','tarnished copper','worn brass'])
 f.mat['copper']=f.mat['tarnished copper'];f.mat['brass']=f.mat['worn brass']
 tree=surface(root,['Overlapping hand-forged furnace hood panel','Forged flame-like crest lobe'])
 # A firekeeper cast into the surviving domed hood: angular anime-style
 # deep brows, cheekbones/forged ridges, and narrow split flame crown.
 face(f,tree,'Embervault • cast firekeeper face',0,1.822,.166,.235,.102,'fire')
 for s in [-1,1]:
  path_fit(f,tree,'Firekeeper • sweeping carved eyebrow',[(s*.045,1.86,.053),(s*.105,1.90,.054),(s*.18,1.96,.035),(s*.27,2.015,.015)],.018,'brass')
  path_fit(f,tree,'Firekeeper • tapered cheek strap',[(s*.055,1.66,.029),(s*.14,1.71,.047),(s*.225,1.80,.037),(s*.37,1.84,.020)],.013,'copper')
  path_fit(f,tree,'Firekeeper • forked molten crest',[(s*.06,1.98,.034),(s*.115,2.05,.038),(s*.165,2.075,.021),(s*.20,2.09,.012)],.012,'copper')
 # Better readable original heraldry using one bold repoussé brow profile,
 # actual edge fillets and hammer pins rather than another noisy texture.
 for s in [-1,1]:
  for x,z in [(s*.21,1.93),(s*.30,1.84),(s*.17,2.06)]:
   f.rivet('Firekeeper • chased copper fixing pin',(x,hit(tree,x,z)-.012,z),(0,-1,0),.018,'brass')
def main():
 kind,out=sys.argv[sys.argv.index('--')+1:];key='astral_gateway' if kind=='night' else 'iron_furnace'
 root=next(o for o in bpy.data.objects if o.get('landmark')==key)
 before=local_bounds(root);n=len(root.children);(night if kind=='night' else fire)(root)
 bpy.context.view_layer.update();after=local_bounds(root)
 # Ground footprint and landmark height are deliberately preserved.
 for k in range(3):
  assert after[0][k]>=before[0][k]-.12 and after[1][k]<=before[1][k]+.12,(key,before,after)
 for o in root.children:
  if not o.get('architectural_finish') or o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  assert all(e.is_manifold for e in bm.edges),o.name
  bm.to_mesh(o.data);bm.free();o.data.update()
 print('NATIVE ARCHITECTURAL RELIEF',key,'parts',n,len(root.children),'old bounds',before,'new bounds',after,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
if __name__=='__main__':main()
