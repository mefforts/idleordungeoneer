"""Mortuary iconography for the existing Blackglass arch and mausoleum.
Closed, chiseled stone and chased bronze surfaces based on the original
native landmark dimensions. No new landmark, collision footprint or decals."""
import bpy,bmesh,math,sys,os
from mathutils import Vector
from math import sin,cos,pi,exp,sqrt
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','embervault'))
from forge_shapes import Forge
def G(x,c,r):return exp(-((x-c)/r)**2)
def sm(a,b,t):return a+(b-a)*t
def mat(name,color,roughness,metallic):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=roughness;n.inputs['Metallic'].default_value=metallic
 return m
def adapter(root):
 f=Forge.__new__(Forge);f.root=root;f.key=root['landmark'];f.c=root.users_collection[0]
 f.mat={'stone':bpy.data.materials['stone_mid'],'edge':bpy.data.materials['stone_hi'],'old':bpy.data.materials['Court • worn dark bronze'],
 'bronze':mat('Blackglass • chased sepulchral bronze',(.19,.105,.040),.52,.72),
 'gold':mat('Blackglass • worn gilt ridge',(.40,.255,.094),.48,.79),
 'patina':mat('Blackglass • recesses of verdigris',(.040,.076,.066),.75,.55),
 'recess':mat('Blackglass • calcified dark recess',(.05,.052,.062),.92,.0)}
 return f
def bounds(root):
 dg=bpy.context.evaluated_depsgraph_get();points=[]
 for o in root.children:
  if o.type!='MESH':continue
  ev=o.evaluated_get(dg);me=ev.to_mesh();points.extend(o.matrix_local@v.co for v in me.vertices);ev.to_mesh_clear()
 return [[min(p[k] for p in points) for k in range(3)],[max(p[k] for p in points) for k in range(3)]]
def smoothpath(poly,n=3):
 # Interpolate the authored outline along each edge, retaining deliberate
 # angular wing tips rather than smoothing them into anonymous ovals.
 return [tuple(sm(a[i],b[i],j/n) for i in range(2)) for a,b in zip(poly,poly[1:]+poly[:1]) for j in range(n)]
def shell(f,name,outline,center,height,position,front,back='old',detail=5,rings=5):
 # Radial quad strips with a single front/back pole, then a closed perimeter.
 # Raised form and intentional shallow engraving belong to the actual mesh.
 edge=smoothpath(outline,detail);N=len(edge);vs=[];fs=[];ids=[]
 for side in (False,True):
  start=len(vs);vs.append(position(center[0],center[1],side,height(0,center[0],center[1],0)))
  for j in range(1,rings+1):
   r=j/rings
   for i,(x,z) in enumerate(edge):
    u=sm(center[0],x,r);v=sm(center[1],z,r)
    vs.append(position(u,v,side,height(r,u,v,i/N)))
  for i in range(N):
   a=start+1+i;b=start+1+(i+1)%N;fs.append((start,a,b) if not side else (start,b,a));ids.append(0)
  for j in range(rings-1):
   for i in range(N):
    a=start+1+j*N+i;b=start+1+j*N+(i+1)%N
    fs.append((a,a+N,b+N,b) if side else (a,b,b+N,a+N));ids.append(0)
 size=len(vs)//2;last=1+(rings-1)*N
 for i in range(N):
  a=last+i;b=last+(i+1)%N;fs.append((a,b,b+size,a+size));ids.append(1)
 o=f.make(name,vs,fs,front,0,True,2.2);o.data.materials.append(f.mat[back])
 for p,k in zip(o.data.polygons,ids):p.material_index=k
 o['mortuary_finish']='chased closed relief';return o
def moth(f,name,x,y,z,w,h,d):
 # Two feathered, pointed wing lobes per side. The upper lobe has a long
 # arched leading edge, then a notched tail: a recognizable moth, not leaves.
 upper=[(.06,.12),(.18,.56),(.44,.93),(.74,.95),(1,.71),(.88,.46),(.70,.29),(.77,.05),(.49,-.05),(.33,.04)]
 lower=[(.08,.10),(.38,.11),(.65,-.07),(.79,-.34),(.70,-.56),(.50,-.74),(.30,-.90),(.22,-.53),(.09,-.34)]
 for side in (-1,1):
  def pos(u,v,back,depth):
   return (x+side*w*u,y+(.009 if back else -d*depth),z+h*v)
  def form(r,u,v,t):
   return .09+.62*(1-r**1.5)+.11*cos((u*3.0-v*1.8)*pi)**2*(1-r)+.09*G(u,.35,.2)*G(v,.25,.3)
  a=shell(f,name+' • swept forewing '+str(side),upper,(.46,.48),form,pos,'bronze','patina',3,5)
  shell(f,name+' • tapered hindwing '+str(side),lower,(.40,-.35),form,pos,'bronze','patina',3,5)
  # Hand-laid vein lines follow each loaded wing surface; broaden near
  # its root and taper before the engraved/scalloped tip.
  for keys in [[(.10,.08),(.31,.35),(.59,.63),(.89,.69)],[(.12,.08),(.24,.30),(.39,.61),(.48,.85)],[(.14,-.08),(.34,-.22),(.51,-.43),(.29,-.76)]]:
   pts=[];radii=[]
   for i,(u,v) in enumerate(keys):
    pts.append((x+side*w*u,y-d*(.65 if i in (1,2) else .36),z+h*v));radii.append((.009*(1-i/len(keys))+.002)*w/.38)
   f.sweep(name+' • chased wing vein',pts,radii,'gold',8)
 # Continuous spindle-shaped thorax and scalloped abdomen.
 f.loft(name+' • chased segmented abdomen',[(x,y-d*.4,z+h*v,w*rx,d*ry) for v,rx,ry in [(-.90,.016,.09),(-.65,.042,.27),(-.43,.064,.40),(-.20,.054,.45),(.03,.09,.54),(.26,.105,.57),(.43,.064,.41),(.58,.046,.26),(.64,.012,.08)]],'gold',24)
 for side in (-1,1):
  pts=[(x+side*w*.025,y-d*.54,z+h*.50),(x+side*w*.08,y-d*.52,z+h*.79),(x+side*w*.20,y-d*.40,z+h*.94),(x+side*w*.24,y-d*.24,z+h*.90)]
  f.sweep(name+' • slender antenna',pts,[w*.012,w*.009,w*.007,w*.004],'gold',7)
def grotesque(f,x,y,z,side):
 # Original angular bat-owl crypt guardian, carved into the existing
 # springing block. Large eye recesses and brow plates frame a tapered beak.
 outline=[(-.12,-1),(-.58,-.76),(-.91,-.38),(-.96,.15),(-1,.98),(-.52,.62),(0,.74),(.52,.62),(1,1),(.96,.15),(.91,-.38),(.58,-.76),(.12,-1)]
 w=.165;h=.205;d=.09
 def form(r,u,v,t):
  a=abs(u)
  return max(.02,(1-r**2)*(.35+.44*G(a,.08,.17)*G(v,-.25,.40)+.27*G(a,.49,.25)*G(v,.30,.17)-.25*G(a,.48,.25)*G(v,.10,.13)+.17*G(a,.58,.19)*G(v,-.35,.27)))
 def pos(u,v,back,depth):
  return(x+w*u,y+(.012 if back else -d*depth),z+h*v)
 o=shell(f,'Crypt sentinel • connected chiseled gargoyle '+str(side),outline,(0,.05),form,pos,'stone','edge',4,6)
 for s in (-1,1):
  # Upturned eyebrows and cut-ins at the carved eye recess.
  pts=[(x+s*w*.18,y-.041,z+h*.14),(x+s*w*.39,y-.044,z+h*.28),(x+s*w*.65,y-.036,z+h*.32),(x+s*w*.79,y-.026,z+h*.27)]
  f.sweep('Crypt sentinel • worn brow ridge',pts,[.009,.018,.020,.007],'edge',10)
  f.loft('Crypt sentinel • recessed bronze eye',[(x+s*w*.45,y-.024,z+h*v,.018*r,.012*r) for v,r in [(.02,.20),(.055,.80),(.10,1),(.15,.26)]],'patina',16)
 f.sweep('Crypt sentinel • tapered central beak',[(x,y-.052,z+.028),(x,y-.085,z-.018),(x,y-.060,z-.070),(x,y-.027,z-.118)],[.020,.033,.025,.003],'edge',12)
def arch(root):
 f=adapter(root)
 # Existing lance medallion is replaced, not covered with multiple emblems.
 for o in list(root.children):
  if o.name=='Tarnished keystone lance relief':bpy.data.objects.remove(o,do_unlink=True)
 moth(f,'Sepulchral keystone • the soul moth',0,-.430,5.095,.225,.180,.042)
 for side in (-1,1):
  x=side*1.30
  grotesque(f,x,-.323,3.40,side)
  # Narrow lost-wax lancet trailing the guardian relief down the existing
  # jamb. The open design exposes the original carved masonry.
  pts=[(x,-.337,3.11),(x+side*.084,-.337,2.91),(x+side*.065,-.337,2.59),(x,-.337,2.40),(x-side*.065,-.337,2.59),(x-side*.084,-.337,2.91)]
  f.sweep('Jamb • cleft mourning pennant',pts,[.013,.012,.010,.008,.010,.012],'old',9,True,False)
  for off in (-1,1):
   f.sweep('Jamb • petal fold',[(x,-.346,2.63),(x+off*.045,-.343,2.77),(x+off*.053,-.340,2.91)],[.008,.009,.003],'gold',8)
 # Broad sympathetic curved relief follows the existing outer arch blocks.
 # It is not a glowing mechanic marker.
 for side in (-1,1):
  points=[(side*x,-.317,z) for x,z in [(1.42,3.72),(1.35,3.98),(1.21,4.27),(1.00,4.56),(.75,4.84),(.45,5.07),(.17,5.32)]]
  f.sweep('Archivolt • surviving bronze chape',points,[.012,.016,.016,.014,.013,.010,.005],'old',8)
def mausoleum(root):
 f=adapter(root)
 for o in list(root.children):
  if o.name.startswith('Pointed bronze pediment relief'):bpy.data.objects.remove(o,do_unlink=True)
 moth(f,'Mausoleum pediment • the departed soul',-.003,-.905,3.056,.375,.141,.055)
 # Gate locket suspended on original three horizontal crossbars, not a solid
 # panel. Open ironwork, almond-shaped wrought outlines and moth seal.
 x=-.003;y=-.504;z=1.305
 pts=[(x,y,z+.59),(x-.14,y,z+.43),(x-.27,y,z+.19),(x-.30,y,z),(x-.27,y,z-.19),(x-.14,y,z-.43),(x,y,z-.59),(x+.14,y,z-.43),(x+.27,y,z-.19),(x+.30,y,z),(x+.27,y,z+.19),(x+.14,y,z+.43)]
 f.sweep('Mausoleum wrought gate • almond of mourning',pts,[.017,.023,.021,.017,.021,.023,.017,.023,.021,.017,.021,.023],'gold',10,True,False)
 moth(f,'Mausoleum gate • cast bronze soul',x,y-.012,z,.241,.265,.052)
 for s in (-1,1):
  for v in (-1,1):
   p=[(x+s*.31,y,z+v*.06),(x+s*.43,y,z+v*.14),(x+s*.47,y,z+v*.30),(x+s*.37,y,z+v*.40),(x+s*.31,y,z+v*.32)]
   f.sweep('Gate • hand-forged inward curl',p,[.012,.014,.014,.012,.006],'old',9)
  # Original columns remain, now with tapered bronze spear leaves framing
  # the engraved entry and a sculpted capital face.
  grotesque(f,s*.744,-.642,1.916,s)
def main():
 target=sys.argv[sys.argv.index('--')+1]
 for key,fn in [('arch',arch),('mausoleum',mausoleum)]:
  root=next(o for o in bpy.data.objects if o.get('landmark')==key)
  a=bounds(root);n=len(root.children);fn(root);bpy.context.view_layer.update();b=bounds(root)
  assert all(b[0][k]>=a[0][k]-.065 and b[1][k]<=a[1][k]+.065 for k in range(3)),(key,a,b)
  for o in root.children:
   if not o.get('mortuary_finish'):continue
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),o.name
   bm.to_mesh(o.data);bm.free();o.data.update()
  print('MORTUARY NATIVE REFINEMENT',key,n,len(root.children),'bounds',a,b,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(target),compress=True)
if __name__=='__main__':main()
