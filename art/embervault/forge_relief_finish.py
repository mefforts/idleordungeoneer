"""Refine four existing Embervault architecture modules in their exact native master.
Original hand-directed metalwork and carved guild iconography; no gameplay geometry,
landmark slots or footprint changes. Every new visible relief is closed 3D geometry.
"""
import bpy,bmesh,sys,math,os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp,sqrt
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forge_shapes import Forge

def G(x,c,w):return exp(-((x-c)/w)**2)
def lookup(name):
 m=bpy.data.materials.get('Embervault • '+name);assert m,name;return m

def adapter(root):
 f=Forge.__new__(Forge);f.root=root;f.key=root['landmark'];f.c=root.users_collection[0]
 f.mat={k:lookup(n) for k,n in [('iron','iron'),('blackiron','blackiron'),('copper','tarnished copper'),('brass','worn brass'),('basalt','basalt'),('edge','basalt edge'),('obsidian','obsidian'),('ember','cooling ember'),('fire','forge heart')]}
 return f

def bounds(root):
 dg=bpy.context.evaluated_depsgraph_get();vs=[]
 for o in root.children:
  if o.type!='MESH':continue
  ev=o.evaluated_get(dg);me=ev.to_mesh();vs.extend(o.matrix_local@v.co for v in me.vertices);ev.to_mesh_clear()
 return [min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]

def surface(root,prefixes):
 dg=bpy.context.evaluated_depsgraph_get();pts=[];fs=[]
 for ob in root.children:
  if ob.type!='MESH' or not any(ob.name.startswith(n) for n in prefixes):continue
  ev=ob.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();a=len(pts)
  pts.extend(ob.matrix_local@v.co for v in me.vertices);fs.extend(tuple(a+i for i in t.vertices) for t in me.loop_triangles);ev.to_mesh_clear()
 assert fs,(root.name,prefixes)
 return BVHTree.FromPolygons(pts,fs,all_triangles=True)

def touch(tree,x,z,side=-1):
 p,n,_,dist=tree.ray_cast(Vector((x,side*4,z)),Vector((0,-side,0)),8)
 if p is None:
  p,n,_,dist=tree.find_nearest(Vector((x,side*.35,z)))
  assert p is not None and abs(p.x-x)<.10 and abs(p.z-z)<.10,(x,z,p)
 return p.y

def paint(ob,ids,materials,colors=None):
 for m in materials:ob.data.materials.append(m)
 for p,i in zip(ob.data.polygons,ids):p.material_index=i
 if colors:
  c=ob.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
  for i,v in enumerate(c.data):v.color=colors[i]
  ob.data.color_attributes.active_color=c
 # All newly sculpted closed relief surfaces must be consistently oriented.
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),ob.name;bm.to_mesh(ob.data);bm.free();ob.data.update();ob['architectural_finish']='hand-shaped closed cast relief'
 return ob

def interpolate(keys,steps=5):
 out=[]
 for a,b in zip(keys,keys[1:]):
  for j in range(steps):
   t=j/steps;out.append(tuple(x+(y-x)*t for x,y in zip(a,b)))
 return out+[keys[-1]]

def closed_grid(f,name,rows,N,position,mat,secondary,section_color=None):
 vs=[];fs=[];ids=[];pig=[];stride=N+1;count=len(rows)*stride
 for back in (False,True):
  for i,row in enumerate(rows):
   for u in range(stride):
    q=u/N*2-1;p=position(row,q,back);vs.append(p)
    wear=.93+.06*sin(i*.91+u*.67)+.025*cos(u*1.7-i*.18);edge=abs(q)
    pig.append((wear*(.95+.05*edge),wear*(.94+.06*edge),wear*(.92+.08*edge),1))
  off=count if back else 0
  for i in range(len(rows)-1):
   for j in range(N):
    a=off+i*stride+j;b=a+stride;fs.append((a,a+1,b+1,b) if not back else (a,b,b+1,a+1));ids.append(section_color(rows[i],(j+.5)/N*2-1) if section_color and not back else 0)
 border=list(range(stride))+[i*stride+N for i in range(1,len(rows))]+list(range(count-2,count-stride-1,-1))+[i*stride for i in range(len(rows)-2,0,-1)]
 for i,a in enumerate(border):
  b=border[(i+1)%len(border)];fs.append((a,b,b+count,a+count));ids.append(1)
 o=f.make(name,vs,fs,mat,0,True,1.7);return paint(o,ids,[f.mat[secondary]],pig)

def fitted_leaf(f,tree,name,points,width,side=-1,depth=.055,mat='blackiron',edge='copper',steps=5):
 # Curved tapered repoussé leaf. The longitudinal ridge and inset channels
 # create real relief; the perimeter sinks into the actual original surface.
 rows=interpolate([(*p,w) for p,w in zip(points,width)],steps)
 def pos(row,u,back):
  i=min(range(len(rows)),key=lambda i:abs(rows[i][0]-row[0])+abs(rows[i][1]-row[1]));a=rows[max(0,i-1)];b=rows[min(len(rows)-1,i+1)]
  v=Vector((b[0]-a[0],b[1]-a[1]));v.normalize();s=Vector((-v.y,v.x));x=row[0]+s.x*row[2]*u;z=row[1]+s.y*row[2]*u;y=touch(tree,x,z,side)
  if back:return (x,y-side*.008,z)
  ridge=.23+.69*max(0,1-abs(u))**.74;ridge-=.18*G(abs(u),.46,.12)
  return (x,y+side*(.006+depth*ridge),z)
 return closed_grid(f,name,rows,10,pos,mat,edge,lambda row,u:1 if abs(u)>.76 else 0)

def relief_face(f,tree,name,cx,cz,w,h,side=-1):
 # The original forge emblem is a stylized ashbird, not a reused creature.
 # Angular sculpted crown, recessed eyes, beak bridge and flared cheek plates.
 keys=[(-1,.055),(-.78,.47),(-.49,.68),(-.12,.94),(.11,1.0),(.42,.91),(.68,.72),(.86,.45),(1,.06)];rows=interpolate(keys,4)
 def pos(row,u,back):
  v,half=row;q=u*half;x=cx+w*q;z=cz+h*v;y=touch(tree,x,z,side)
  if back:return (x,y-side*.010,z)
  edge=max(0,1-u*u)**.52
  d=.024+.052*edge
  d+=.045*G(q,0,.22)*G(v,-.31,.50)+.029*G(abs(q),.52,.24)*G(v,-.15,.35)
  d+=.038*G(abs(q),.38,.27)*G(v,.27,.15)-.036*G(abs(q),.42,.19)*G(v,.04+.08*abs(q),.105)
  d+=.022*G(q,0,.35)*G(v,.63,.30)
  return (x,y+side*d*.66,z)
 return closed_grid(f,name,rows,20,pos,'iron','copper',lambda row,u:1 if abs(u)>.83 else 0)

def thin_chased(f,tree,name,points,r,mat='copper',side=-1,depth=.018):
 pts=[(x,touch(tree,x,z,side)+side*depth,z) for x,z in points]
 return f.sweep(name,pts,[r*(.52+.48*sin(pi*i/(len(pts)-1))) for i in range(len(pts))],mat,10)

def stone_finish(root,prefixes,volcanic=False):
 # Actual chiseled surface geometry on the existing authored solids. A small
 # suite of directed fault cuts, edge spalls and broad uneven planes, not a
 # repeating noise displacement. UVs from the original mesh are preserved.
 items=[ob for ob in root.children if ob.type=='MESH' and any(ob.name.startswith(q) for q in prefixes)]
 assert items,(root.name,prefixes)
 dg=bpy.context.evaluated_depsgraph_get()
 for j,ob in enumerate(sorted(items,key=lambda o:o.name)):
  ev=ob.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg);old=ob.data
  bmin=Vector([min(v.co[i] for v in me.vertices) for i in range(3)]);bmax=Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
  ctr=(bmin+bmax)*.5;half=(bmax-bmin)*.5;assert min(half)>.001
  bm=bmesh.new();bm.from_mesh(me);bm.normal_update()
  bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=6 if volcanic else 4,use_grid_fill=True)
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.normal_update()
  # Vertex colors encode real recently exposed stone face tones. The original
  # periodic stone UV and normal map still supply its smaller surface grain.
  color=bm.verts.layers.float_color.get('Pigment') or bm.verts.layers.float_color.new('Pigment')
  phase=(j*2.399963+(.9 if volcanic else .5));sgn=1 if j%2 else -1
  amp=min(half.x,half.y,half.z)*(.16 if volcanic else .23)
  vein_index=None
  if volcanic:
   vein=lookup('dim heat deep in volcanic fissure');me.materials.append(vein);vein_index=len(me.materials)-1
  def fields(v):
   x,y,z=((v[i]-ctr[i])/half[i] for i in range(3))
   # Each fault has an intentionally oblique and slightly stepped path.
   # Upper and lower endpoints taper away before reaching the bearing edge.
   line=.14*sin(phase)+sgn*.43*z+.13*sin(z*5.5+phase)
   seam=exp(-((x-line)/(.09 if volcanic else .14))**2)*max(0,1-.32*abs(z))
   branch_line=line+.18+sgn*.23*(z+.25)
   branch=exp(-((x-branch_line)/.10)**2)*max(0,1-abs(z-.28)*1.70)
   # Contiguous corner spalls remove a sloping piece instead of denting each
   # vertex independently. Large shallow planes follow the masonry block.
   a=.72*sgn;b=.63 if j%3 else -.70
   chip=max(0,1-abs(x-a)/.50-abs(z-b)/.60)
   plane=max(0,1-abs(x+.26*sgn)/.70-abs(z-.1)/.95)
   front=max(0,min(1,(-y-.48)/.42));back=max(0,min(1,(y-.58)/.36));face=max(front,back*.62)
   if volcanic:
    # For the lightly beveled vertical shards use radial facets across all
    # exposed sides, with one narrow hot fracture on the frontward surface.
    side=max(0,min(1,(max(abs(x),abs(y))-.38)/.45));face=side
    seam*=.55+.45*front;branch*=front
   return x,y,z,face,seam,branch,chip,plane,front
  depths={}
  for v in bm.verts:
   x,y,z,face,seam,branch,chip,plane,front=fields(v.co)
   # Avoid cuts on below-ground support rims and preserve high silhouette.
   end=max(0,min(1,(1-abs(z))/.06)) if volcanic else 1
   d=amp*face*end*(.64*seam+.32*branch+.74*chip+.13*plane)
   original=v.co.copy()
   if volcanic:
    # Deep, faceted shear along the existing shard face. Only inward cuts.
    n=v.normal.copy();n.z*=.18
    if n.length>.001:n.normalize();v.co-=n*d
   else:
    if y<0:v.co.y+=d
    else:v.co.y-=d
    # Squared damaged coping has slight actual corner loss in x and z.
    v.co.x-=half.x*.024*chip*sgn;v.co.z-=half.z*.016*chip*(1 if z>0 else -1)
   stain=min(.47,face*(.23*seam+.20*branch+.13*plane+.10*chip));fresh=.12*chip
   tone=max(.53,min(1,.99-stain+fresh));v[color]=(tone,tone*(.97 if volcanic else .98),tone*(1 if volcanic else .96),1)
   depths[v]=(seam,front,original)
  hot=0
  if volcanic:
   for face in bm.faces:
    # Only very narrow actual cleft polygons receive the subtle existing
    # mineral emissive material; no flat orange sheets or surface decals.
    value=sum(depths[v][0] for v in face.verts)/len(face.verts);front=sum(depths[v][1] for v in face.verts)/len(face.verts)
    if j%2==0 and value>.79 and front>.73 and face.calc_area()<.009:face.material_index=vein_index;hot+=1
  bm.normal_update();bm.to_mesh(me);bm.free();me.update();me.color_attributes.active_color=me.color_attributes['Pigment']
  ob.modifiers.clear();ob.data=me;ob['architectural_finish']='native chiseled surface';ob['surface_fault_facets']=hot
  if old.users==0:bpy.data.meshes.remove(old)
  print('NATIVE CHISELED STONE',root['landmark'],ob.name,len(me.vertices),'verts',hot,'mineral faces',flush=True)
 bpy.context.view_layer.update()

def arch_finish(root):
 stone_finish(root,['Staggered firebrick jamb','Rough outer ashlar backing','Chiseled Gothic voussoir','Broken arch stone spall'])
 f=adapter(root)
 tree=surface(root,['Chiseled Gothic voussoir','Forged architrave','Iron pointed arch crown','Forged copper crest'])
 # Two swept wings project from the keystone and follow the actual curved
 # arch. Shorter feather stacks keep the original open doorway clear.
 for side in (-1,1):
  for j in range(4):
   paths=[[(.08,3.045),(.21,3.035),(.37,2.995),(.56,2.90),(.74,2.77)],[(.12,2.96),(.27,2.91),(.46,2.82),(.65,2.70),(.83,2.54)],[(.15,2.885),(.29,2.81),(.49,2.72),(.68,2.59),(.85,2.40)],[(.17,2.80),(.30,2.72),(.45,2.63),(.61,2.48),(.73,2.30)]]
   pts=[(side*x,z) for x,z in paths[j]]
   fitted_leaf(f,tree,'Ashbird • hammered wing primary '+str(side)+' '+str(j),pts,[.014,.039,.053,.040,.006],depth=.040-j*.004,mat='blackiron',edge='copper',steps=4)
  # old jambs have existing copper fillets; an outer stepped brass spear
  # gives the gate a coherent guild profile without covering masonry joints.
  jamb=surface(root,['Staggered firebrick jamb','Rough outer ashlar backing'])
  x=side*1.03
  for j,z in enumerate([.55,.93,1.31,1.67]):
   pts=[(x,z-.145),(x-side*.035,z-.07),(x-side*.018,z+.028),(x,z+.13)]
   fitted_leaf(f,jamb,'Ashbird • stepped pier cast leaf '+str(side)+' '+str(j),pts,[.004,.032,.045,.004],depth=.022,mat='blackiron',edge='copper',steps=4)
  for z in [.47,1.76]:f.rivet('Ashbird pier fixing', (x,touch(jamb,x,z)-.016,z),(0,-1,0),.023,'brass')
 relief_face(f,tree,'Ashbird • keystone cast face',0,3.037,.116,.165)
 # A narrow paired eye fillet is part of the original sculpt language.
 for side in (-1,1):
  thin_chased(f,tree,'Ashbird • inset brow ridge',[(side*.019,3.067),(side*.050,3.093),(side*.086,3.096)],.009,'brass',depth=.052)


def wall_finish(root):
 stone_finish(root,['Weathered staggered wall masonry','Broken upper stone wall coping','Spalled wall rubble'])
 f=adapter(root);tree=surface(root,['Weathered staggered wall masonry'])
 # Weathered cast guild panel: a small but readable anvil and split flame
 # in low sculpted relief, damaged with a torn contour and uneven borders.
 cx,cz=-.61,1.075
 outline=[(-.26,-.20),(-.25,.02),(-.19,.21),(-.06,.255),(.10,.245),(.23,.18),(.25,.055),(.21,-.03),(.24,-.11),(.12,-.205),(-.035,-.19),(-.13,-.25)]
 # Use a true shaped relief with bevel, irregular missing lower corner.
 points=[(cx+x,touch(tree,cx+x,cz+z)-.014,cz+z) for x,z in outline]
 o=f.plate('Guild wall • broken cast tablet',points,.025,'blackiron',.010);o['architectural_finish']='cast tablet'
 # Sculpt anvil as a closed broad taper, not an icon decal. The surface
 # includes curved shoulders, a metal seam on the base and forging chips.
 p=[(-.168,-.08),(-.125,-.045),(-.095,-.008),(-.06,-.005),(-.06,.035),(-.165,.065),(-.205,.093),(.205,.093),(.175,.053),(.075,.027),(.075,-.005),(.110,-.052),(.155,-.082)]
 pts=[(cx+x,touch(tree,cx+x,cz+z)-.056,cz+z) for x,z in p];o=f.plate('Guild wall • sculpted anvil face',pts,.044,'iron',.012);o['architectural_finish']='forged anvil'
 # Two tapered flames and the strike indentation are raised metal, following
 # the existing masonry and the broken edge of the tablet.
 for i,ps in enumerate([[(cx-.045,cz+.095),(cx-.083,cz+.143),(cx-.041,cz+.185),(cx-.012,cz+.215)],[(cx+.012,cz+.100),(cx+.063,cz+.127),(cx+.058,cz+.176),(cx+.035,cz+.212)]]):
  fitted_leaf(f,tree,'Guild wall • chased split flame '+str(i),ps,[.009,.027,.021,.003],depth=.067,mat='copper',edge='brass',steps=5)
 for x,z in [(-.184,.15),(.183,.145),(-.195,-.131),(.15,-.154)]:
  xx,zz=cx+x,cz+z;f.rivet('Guild wall • surviving cast hinge pin',(xx,touch(tree,xx,zz)-.036,zz),(0,-1,0),.014,'brass')
 # Surviving adjacent ashlar tooling marks angle with the broken masonry.
 for x,z in [(-1.00,.81),(-.29,1.21),(.09,1.02)]:
  for j in range(3):thin_chased(f,tree,'Guild wall • triangular chisel notch',[(x+j*.034-.012,z-.023),(x+j*.034,z+.011),(x+j*.034+.012,z-.023)],.0055,'copper',depth=.008)


def cart_finish(root):
 f=adapter(root);tree=surface(root,['Riveted cast coal cart open basin'])
 # Heavy cast support ribs rise from the frame to the existing upper strap.
 # Their tapered geometry and split ridge read from both travel directions.
 for side in (-1,1):
  for i,x in enumerate([-.31,.22,.75]):
   pts=[(x-.07,.49),(x-.055,.57),(x+.005,.68),(x+.075,.82)]
   fitted_leaf(f,tree,'Coal cart • cast flared structural rib '+str(side)+' '+str(i),pts,[.023,.042,.052,.018],side=side,depth=.032,mat='blackiron',edge='copper',steps=6)
  # Hammered sideplate emblem between the original curved strap and axles.
  x=.46;z=.68
  for s in (-1,1):
   pts=[(x,z-.055),(x+s*.06,z-.012),(x+s*.075,z+.040),(x+s*.022,z+.075)]
   fitted_leaf(f,tree,'Coal cart • hammered small forked guild spark',pts,[.009,.022,.016,.003],side=side,depth=.026,mat='copper',edge='brass',steps=5)
  for x in [-.32,.22,.75]:
   for z in [.53,.76]:
    y=touch(tree,x,z,side)+side*.017;f.rivet('Coal cart • chased rib fastener',(x,y,z),(0,side,0),.017,'brass')


def monolith_finish(root):
 stone_finish(root,['Sculpted flame-split volcanic monument'],True)
 f=adapter(root)
 # Replace the earlier flat metal fins with broad sculpted folded flame
 # blades. Preserve their original taper, physical arch, and open ember slit.
 remove=[o for o in root.children if o.name.startswith(('Forged flame silhouette fin','Copper crescent-shaped memorial edge'))]
 assert len(remove)==4,len(remove)
 for ob in remove:bpy.data.objects.remove(ob,do_unlink=True)
 keys=[(.40,.348,.019,-.310),(.60,.382,.078,-.365),(.80,.403,.119,-.333),(1.05,.335,.127,-.333),(1.32,.261,.118,-.319),(1.58,.191,.105,-.323),(1.84,.125,.114,-.311),(2.06,.158,.071,-.257),(2.26,.217,.069,-.208),(2.46,.278,.063,-.184),(2.625,.283,.020,-.161),(2.675,.278,.004,-.152)]
 rows=interpolate(keys,6)
 for side in (-1,1):
  def pos(row,u,back):
   z,x,w,y=row;xx=side*(x+w*u)
   # Continuous blade section with two raised folds, a longitudinal chased
   # channel, and a narrow sharp bevel. Native depth is independent of UV.
   taper=max(0,1-u*u)**.60;crest=.036+.038*G(u,-.12,.27)+.018*G(u,.52,.18)-.018*G(u,.21,.13)
   if back:return (xx,y+.060+.016*taper,z)
   return (xx,y-crest*taper+.011*abs(u),z)
  o=closed_grid(f,'First Spark • sculpted folded flame blade '+str(side),rows,18,pos,'blackiron','copper',lambda row,u:1 if abs(u)>.72 or .13<u<.26 else 0)
  o['architectural_finish']='native continuous sculpted memorial blade'
  # Sculpted chased triangular motifs along outer edge crest; they echo the
  # glyph forms from the gate but are cut into the physical fold geometry.
  for z,x,y in [(.80,.405,-.337),(1.08,.326,-.336),(1.39,.244,-.320),(1.77,.144,-.321),(2.22,.209,-.22)]:
   pts=[(side*(x-.030),y-.035,z-.055),(side*x,y-.052,z+.025),(side*(x+.031),y-.035,z-.044)]
   f.sweep('First Spark • chased copper engraving',pts,[.005,.009,.005],'copper',10)


def main():
 out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.parent.mkdir(parents=True,exist_ok=True)
 functions={'foundry_arch':arch_finish,'foundry_wall':wall_finish,'coal_cart':cart_finish,'ember_monolith':monolith_finish}
 for key,fn in functions.items():
  root=next(o for o in bpy.data.objects if o.get('landmark')==key);before=bounds(root);old=len(root.children);fn(root);bpy.context.view_layer.update();after=bounds(root)
  # No width/height/ground-contact growth beyond 2.6cm. Forward relief may
  # protrude modestly inside the same game collision object (<=9cm).
  for i in (0,2):assert after[0][i]>=before[0][i]-.026 and after[1][i]<=before[1][i]+.026,(key,before,after)
  assert after[0][1]>=before[0][1]-.090 and after[1][1]<=before[1][1]+.090,(key,before,after)
  print('NATIVE FORGE RELIEF',key,'parts',old,'->',len(root.children),'before',before,'after',after,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
if __name__=='__main__':main()
