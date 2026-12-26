"""Original Embervault sculpt vocabulary. Closed carved plates, weighted anatomy,
hand-directed warm pigment, and real separate molten channels."""
import os,sys,math,random,bpy,bmesh
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt,exp
here=Path(__file__).resolve().parent
candidate=(here.parent.parent/'overgrowth',here.parent/'game'/'art'/'overgrowth')
for p in candidate:
 if (p/'sculpt_kit.py').exists():sys.path.insert(0,str(p));break
import sculpt_kit as sk
from sculpt_kit import clamp,smooth,gauss,mix,grade,col,mesh,loft,path,ellipsoid,leaf,pose,anim,mixbone
def finish_material(name,rough,metal=0,texture='stone',strength=.12,influence=.26,asset=None):
 m=sk.material(name,rough,metal,texture=texture)
 # Dedicated original Embervault material image set. The source atlas is
 # unmodified and independently retained, while each runtime map is periodic.
 matdir=next((p for p in (here/'materials',here.parent/'materials') if (p/'coal-color.png').exists()),None)
 for n in m.node_tree.nodes:
  if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=strength
  if n.type=='MIX_RGB':n.inputs[0].default_value=1.0 if matdir and asset else influence
  if n.type=='TEX_IMAGE' and n.image and matdir and asset:
   suffix='-normal.png' if n.image.name.endswith('-normal.png') else '-color.png'
   file=matdir/(asset+suffix)
   if file.exists():
    n.image=bpy.data.images.load(str(file),check_existing=True)
    if suffix=='-normal.png':n.image.colorspace_settings.name='Non-Color'
    n.image.pack()
 return m
COAL=lambda:finish_material('Embervault bestiary • charcoal volcanic skin',.73,.02,strength=.32,influence=.30,asset='coal')
OBSIDIAN=lambda:finish_material('Embervault bestiary • quenched dark carapace',.49,.14,strength=.24,influence=.13,asset='obsidian')
BRONZE=lambda:finish_material('Embervault bestiary • hand chased antique bronze',.43,.48,strength=.15,influence=.15,asset='obsidian')
BONE=lambda:finish_material('Embervault bestiary • pale fired ceramic',.68,.035,texture='stone',strength=.20,influence=.16,asset='ceramic')
DARK=lambda:sk.material('Embervault bestiary • deep cut recess',.92)
GLOW=lambda:sk.material('Embervault bestiary • glowing furnace core',.48,.0,emission=.38)
HOT=lambda:sk.material('Embervault bestiary • white-hot ember',.41,.0,emission=.62)
CLOTH=lambda:finish_material('Embervault bestiary • burned oxblood leather',.87,texture='fiber',strength=.26,influence=.15,asset='leather')
EYE=lambda:sk.material('Embervault bestiary • molten glass optic',.31,.03,emission=.25)
def palette(v,a,t,g):
 # Dark volcanic anatomy with deliberate variegation from cooler outer skin
 # and warm tissue within the folds. Avoid the uniform sphere appearance.
 return grade(mix('#342a3a','#95625b',.16+.36*gauss(t,.32,.27)+.10*sin(a*2+t*7)),.75+.38*(1-g))
def shell_plate(name,outline,normal,bone,material=OBSIDIAN,base='#514047',depth=.035,trim=False,crest=None):
 """Chiseled closed metal/stone plate. Authored contour and multiple faceted
 bevel rings, a deliberately off-center raised ridge, and actual taper."""
 o=[Vector(p) for p in outline];N=len(o);no=Vector(normal).normalized();center=sum(o,Vector())/N
 peak=Vector(crest) if crest is not None else center+no*(depth*1.10)
 # Ring positions in authored plane plus thickness; the plate rim dips
 # into its host anatomy so there are no floating ornament sheets.
 outer=o
 bevel=[p.lerp(center,.085)+no*depth*.27 for p in o]
 mid=[p.lerp(center,.31)+no*(depth*.72) for p in o]
 back=[p-no*depth*.23 for p in o]
 vs=[peak,*mid,*bevel,*outer,*back,center-no*depth*.25];fs=[];cols=[]
 cols.append(grade(base,1.27))
 for ring,fac in [(mid,1.06),(bevel,.88),(outer,.56),(back,.42)]:
  for j,p in enumerate(ring):
   cols.append(grade(base,fac*(.93+.12*sin(j*1.7+p.z*13))))
 cols.append(grade(base,.40))
 for j in range(N):
  k=(j+1)%N;fs.append((0,1+j,1+k))
  for row in range(3):
   a=1+row*N;b=a+N;fs.append((a+j,b+j,b+k,a+k))
  fs.append((4*N+1,1+3*N+k,1+3*N+j))
 uv=[(p.x*.95+p.y*.15,p.z*.95+p.y*.25) for p in vs]
 ob=mesh(name,[tuple(p) for p in vs],fs,material(),[{bone:1} for _ in vs],cols,uv,closed=True,smooth_face=True)
 if hasattr(ob.data,'set_sharp_from_angle'):ob.data.set_sharp_from_angle(angle=math.radians(67))
 # Only selectively outlined plates have bronze chases, with breaks at
 # the angular tips rather than a ubiquitous gold border.
 if trim:
  for j in range(0,N,2):
   a=bevel[j]+no*.002;b=bevel[(j+1)%N]+no*.003
   if (a-b).length<.025:continue
   path(name+' • cast edge chase',[a,a.lerp(b,.52)+no*.002,b],[.004,.007,.003],[.003,.004,.002],BRONZE(),'#a6794b',bone,steps=9,n=8,normal=no,relief=.04)
 return ob
def rimmed_plate(name,outline,normal,bone,base='#65505a',depth=.035,accent='#bd8c60',rim=.12):
 # Real broad bronze outer frame, dark raised center. A separately chiseled
 # inset replaces the outline-only wire trim at leading armor edges.
 o=[Vector(p) for p in outline];no=Vector(normal).normalized();c=sum(o,Vector())/len(o)
 shell_plate(name+' • cast bronze rim',o,no,bone,material=BRONZE,base=accent,depth=depth*.63,trim=False)
 inset=[p.lerp(c,rim)+no*depth*.27 for p in o]
 shell_plate(name+' • obsidian face',inset,no,bone,base=base,depth=depth*.86,trim=False)
def rivet(name,point,normal,bone,r=.013):
 ellipsoid(name,Vector(point)+Vector(normal).normalized()*r*.2,(r,r,r),BRONZE(),'#bc895a',bone,n=14,m=8)
def vent(name,o,bone,scale=1):
 # Original golden vent frame with actual three cut-out gaps around the
 # molten interior. The rods are profiled metal, not black rectangles.
 x,y,z=o;s=scale
 for side in [-1,1]:
  path(name+' • side stile '+str(side),[(x+side*.052*s,y,z-.055*s),(x+side*.071*s,y-.006*s,z-.010*s),(x+side*.056*s,y,z+.055*s)],[.009*s,.012*s,.008*s],[.007*s,.009*s,.006*s],BRONZE(),'#a97b50',bone,steps=18,n=10)
 for level in [-1,1]:
  path(name+' • rim '+str(level),[(x-.055*s,y,z+level*.050*s),(x,y-.011*s,z+level*.061*s),(x+.055*s,y,z+level*.050*s)],[.007*s,.010*s,.007*s],[.005*s,.007*s,.005*s],BRONZE(),'#b58a55',bone,steps=18,n=9)
 for k in [-1,0,1]:
  path(name+' • grille rib '+str(k),[(x+k*.027*s,y-.006*s,z-.048*s),(x+k*.027*s,y-.010*s,z+.048*s)],[.0055*s,.0055*s],[.004*s,.004*s],BRONZE(),'#967048',bone,steps=7,n=8)
def hot_vein(name,points,width,bone,base='#f76b25'):
 # Real variable-width molten channel spine, drawn deliberately between
 # armor scutes rather than random speckles.
 pts=[Vector(p) for p in points];w=[width*(.45+.55*sin(pi*i/max(1,len(pts)-1))) for i in range(len(pts))]
 path(name,pts,w,[max(.001,v*.43) for v in w],GLOW(),base,bone,steps=max(14,len(pts)*7),n=10,normal=(0,0,1),relief=.09)
def flame(name,points,widths,bone):
 pts=[Vector(p) for p in points];ds=[r*.39 for r in widths]
 path(name+' • molten flowing mantle',pts,widths,ds,GLOW(),'#ec3b05',bone,steps=42,n=22,normal=(0,0,1),relief=.20,paint=lambda v,a,t,g:grade(mix('#e93605','#ff9b0d',.48*gauss(t,.24,.33)+.24*max(0,cos(a))),.82+.28*(1-g)))
 n=len(pts);shift=[p+Vector((.0,-w*.24,w*.08)) for p,w in zip(pts,widths)]
 path(name+' • bright inner flame',shift,[w*.44 for w in widths],[w*.27 for w in widths],HOT(),'#ff9b16',bone,steps=38,n=16,normal=(0,0,1),relief=.13)
def optic(name,x,y,z,w,h,bone,slant=0):
 # Recessed almond-shaped molten eye with a genuine pupil and cast brow.
 eye=ellipsoid(name+' • sunk dark orbital hollow',(x,y+.012,z),(w*1.15,.022,h*1.16),DARK(),'#201b23',bone,n=24,m=12)
 ellipsoid(name+' • molten amber glass',(x,y-.002,z),(w,.022,h),EYE(),'#fba317',bone,n=28,m=16,paint=lambda v,a,t,g:grade(mix('#f24e04','#ffae16',.25+.48*gauss(t,.6,.24)),.85+.25*(1-g)))
 ellipsoid(name+' • narrow vertical pupil',(x,y-.025,z),(w*.18,.006,h*.77),DARK(),'#452021',bone,n=18,m=10)
 ellipsoid(name+' • small hot glint',(x-w*.22,y-.028,z+h*.29),(w*.12,.005,h*.12),HOT(),'#fff2c2',bone,n=14,m=8)
 brow=[(x-w*1.1,y+.007,z+h*.8-slant),(x-w*.3,y-.014,z+h*1.12),(x+w*.65,y-.009,z+h*.8+slant),(x+w*1.12,y+.007,z+h*.4+slant)]
 path(name+' • forged upper orbit',brow,[.007,.015,.014,.004],[.006,.011,.010,.003],OBSIDIAN(),'#49383d',bone,steps=19,n=12,normal=(0,0,1),relief=.05)
 return eye
def action_curves(action):
 # The native scene must work in Blender 4.x *and* layered Action 5.x.
 if hasattr(action,'fcurves'):return list(action.fcurves)
 slot=action.slots[0];curves=[]
 for layer in action.layers:
  for strip in layer.strips:
   bag=strip.channelbag(slot)
   if bag is not None:curves.extend(bag.fcurves)
 assert curves,action.name
 return curves

def native_anim(rig,name,frames,fn):
 if not rig.animation_data:rig.animation_data_create()
 a=bpy.data.actions.new(rig['creature']+' • '+name);a.use_fake_user=True;rig.animation_data.action=a
 for i in frames:
  for b in rig.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
  fn(i,i/frames[-1])
  for b in rig.pose.bones:
   for prop in ('rotation_euler','location','scale'):b.keyframe_insert(data_path=prop,frame=i,group=b.name)
 for fc in action_curves(a):
  for key in fc.keyframe_points:key.interpolation='BEZIER'
 rig.animation_data.action=None
 for b in rig.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
 return a

def tracks(rig,idle,travel,attack):
 for name,fn,frames in [('idle',idle,[0,8,16,24,32,40,48,56,64]),('travel',travel,[0,3,6,9,12,15,18,21,24,27,30]),('attack',attack,[0,3,6,9,12,15,18,21,24,27,30])]:native_anim(rig,name,frames,fn)

def unify_anatomy(label,parts,voxel=.0075):
 """Hand-positioned separate anatomical volumes → one sculpted skin.
 Positive-volume voxel union and modest surface relaxation remove geometric
 joins. Transfer actual skin weights/pigment from original native surfaces
 to the continuous topology. Keep eyes, mouth, armor and claws separate."""
 from mathutils.kdtree import KDTree
 if not parts:return
 V=[];F=[];source=[]
 for ob in parts:
  ca=ob.data.color_attributes['Pigment']
  off=len(V)
  for v in ob.data.vertices:
   V.append(v.co.copy())
   w={ob.vertex_groups[g.group].name[len(sk.PREFIX)+1:]:g.weight for g in v.groups if g.weight>.0001}
   source.append((w,tuple(ca.data[v.index].color[:3])))
  F.extend(tuple(off+i for i in p.vertices) for p in ob.data.polygons)
 kd=KDTree(len(V))
 for i,v in enumerate(V):kd.insert(v,i)
 kd.balance()
 me=bpy.data.meshes.new('anatomical sculpt union temporary');me.from_pydata(V,[],F);me.update()
 ob=bpy.data.objects.new('sculpt union temp',me);sk.COL.objects.link(ob)
 bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 me.remesh_voxel_size=voxel;me.use_remesh_preserve_volume=True
 bpy.ops.object.voxel_remesh()
 bm=bmesh.new();bm.from_mesh(ob.data)
 for _ in range(4):bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.47,use_axis_x=True,use_axis_y=True,use_axis_z=True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
 Nv=[v.co.copy() for v in ob.data.vertices];Nf=[tuple(p.vertices) for p in ob.data.polygons]
 W=[];C=[];uv=[]
 for v in Nv:
  q=kd.find_n(v,5);a=[1/max(.0009,d)**2 for _,_,d in q];den=sum(a);weights={};pig=[0.,0.,0.]
  for (_,i,_),val in zip(q,a):
   val/=den;w,c=source[i]
   for k,t in w.items():weights[k]=weights.get(k,0)+t*val
   for j in range(3):pig[j]+=c[j]*val
  best=sorted(weights,key=weights.get,reverse=True)[:4]
  W.append({k:weights[k] for k in best});C.append(tuple(pig));uv.append((v.x*.65+v.y*.36,v.z*.81+v.y*.29))
 bpy.data.objects.remove(ob,do_unlink=True)
 for old in parts:
  sk.PARTS.remove(old);bpy.data.objects.remove(old,do_unlink=True)
 print('CONTINUOUS SCULPT',sk.PREFIX,'inputs',len(parts),'source verts',len(V),'union verts',len(Nv),flush=True)
 return mesh(label,Nv,Nf,COAL(),W,C,uv,closed=True)
def fitted_side_plate(name,skin,outline,side,bone,base='#77616a',depth=.050,accent='#c08b57',ridge=.75,edge=.17):
 """Project hand-authored side armor contour against the actual underlying
 sculpt. A single beveled closed plate contains a bronze edge and raised face.
 Unlike offset planar sheets, all perimeter vertices actually touch the skin."""
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons([v.co for v in skin.data.vertices],[tuple(p.vertices) for p in skin.data.polygons])
 center=Vector((sum(p[0] for p in outline)/len(outline),sum(p[1] for p in outline)/len(outline)))
 # Perimeter fallback uses an actual nearest point, never arbitrary offsets.
 def P(q):
  d=Vector((-side,0,0));origin=Vector((side*1.5,*q))
  h,n,i,dist=tree.ray_cast(origin,d,3)
  if h is None:
   h,n,i,dist=tree.find_nearest(Vector((side*.25,*q)))
  return h,n
 o=[Vector(p) for p in outline];N=len(o);V=[];C=[];W=[];UV=[]
 def append(v,c):
  V.append(tuple(v));C.append(c);W.append({bone:1});UV.append((v.y*.73+.2,v.z*.81+.2))
 h,n=P(center);append(h+Vector((side*depth*ridge,0,0)),grade(base,1.24))
 for inset,z,fac in [(edge+.19,.76,1.04),(edge,.51,.91),(.065,.22,1.15),(0,.025,.68),(0,-.12,.48)]:
  for j,p in enumerate(o):
   q=p.lerp(center,inset);h,n=P(q)
   append(h+Vector((side*depth*z,0,0)),grade(base if inset>=edge else accent,fac*(.93+.11*sin(j*1.7))))
 h,n=P(center);append(h-Vector((side*.007,0,0)),grade(base,.3))
 F=[];materials=[]
 for j in range(N):
  k=(j+1)%N;F.append((0,1+j,1+k));materials.append(0)
  for row in range(4):
   a=1+row*N;b=a+N;F.append((a+j,b+j,b+k,a+k));materials.append(0 if row==0 else 1)
  F.append((5*N+1,1+4*N+k,1+4*N+j));materials.append(1)
 ob=mesh(name,V,F,OBSIDIAN(),W,C,UV,closed=True,smooth_face=False);ob.data.materials.append(BRONZE())
 for p,i in zip(ob.data.polygons,materials):p.material_index=i
 return ob

def front_tile(name,skin,outline,bone,base,depth=.023,material=OBSIDIAN):
 # Surface-fitted angular front tile, with a true closed chiseled bevel.
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons([v.co for v in skin.data.vertices],[tuple(p.vertices) for p in skin.data.polygons])
 o=[Vector(p) for p in outline];c=sum(o,Vector((0,0)))/len(o);N=len(o)
 def P(q,y):
  h,n,i,d=tree.ray_cast(Vector((q.x,-1.8,q.y)),Vector((0,1,0)),3)
  if h is None:h,n,i,d=tree.find_nearest(Vector((q.x,-.15,q.y)))
  return h+Vector((0,-y,0))
 V=[P(c,depth*.81)];C=[grade(base,1.18)];F=[]
 for r,d,fac in [(.28,.69,1.08),(.055,.27,.88),(0,.02,.61),(0,-.10,.42)]:
  for j,q in enumerate(o):
   V.append(P(q.lerp(c,r),depth*d));C.append(grade(base,fac*(.95+.10*sin(j*2.2))))
 V.append(P(c,-depth*.13));C.append(grade(base,.35))
 for j in range(N):
  k=(j+1)%N;F.append((0,1+j,1+k))
  for r in range(3):
   a=1+r*N;b=a+N;F.append((a+j,b+j,b+k,a+k))
  F.append((4*N+1,1+3*N+k,1+3*N+j))
 ob=mesh(name,V,F,material(),[{bone:1} for _ in V],C,[(v.x,v.z) for v in V],closed=True,smooth_face=True)
 if hasattr(ob.data,'set_sharp_from_angle'):ob.data.set_sharp_from_angle(angle=math.radians(59))
 return ob
def almond_optic(name,w,h,bone,angle=0):
 # Deliberately tapered lens at both ends rather than an oval eyeball.
 def lens(label,w,h,depth,mat,base):
  V=[(0,-depth,0)];F=[];C=[grade(base,1.12)];N=32
  for i in range(N):
   a=2*pi*i/N;x=w*cos(a);z=h*sin(a)*(.58+.42*abs(sin(a)))+x*angle
   V.append((x,0,z));C.append(grade(base,.76+.2*abs(sin(a))))
  V.append((0,.006,0));C.append(grade(base,.54))
  for j in range(N):
   k=(j+1)%N;F.extend([(0,1+j,1+k),(N+1,1+k,1+j)])
  return mesh(label,V,F,mat,[{bone:1} for _ in V],C,[(x,z) for x,y,z in V],closed=True,smooth_face=True)
 lens(name+' • carved socket',w*1.16,h*1.32,.013,DARK(),'#291b24')
 lens(name+' • molten almond glass',w,h,.022,EYE(),'#ff8f0c')
 ellipsoid(name+' • dark slit pupil',(0,-.022,0),(w*.13,.005,h*.72),DARK(),'#682818',bone,n=14,m=9)
 ellipsoid(name+' • amber eye gleam',(-w*.28,-.022,h*.24),(w*.095,.004,h*.17),HOT(),'#ffda48',bone,n=12,m=8)
 # Strong brow follows visible lens and covers the center of upper dome.
 path(name+' • carved aggressive brow',[(-w*1.12,.001,-w*angle*.95),(-w*.37,-.009,h*.84-w*angle*.37),(w*.34,-.011,h*.92+w*angle*.34),(w*1.15,.0,w*angle*1.10)],[.003,.013,.012,.003],[.003,.009,.008,.002],OBSIDIAN(),'#5b3c47',bone,steps=24,n=14,normal=(0,-1,0),relief=.02)
def warp_rig_geometry(rig,fn):
 # The anatomical profile can be tuned symmetrically after fitting details.
 # Apply one continuous deformation to every mesh and to the true rest skeleton.
 for ob in sk.PARTS:
  for v in ob.data.vertices:v.co=fn(v.co)
  ob.data.update()
 bpy.context.view_layer.objects.active=rig;bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for b in rig.data.edit_bones:
  h=b.head.copy();t=b.tail.copy();b.head=fn(h);b.tail=fn(t)
 bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
def ragged_cloth(name,top,bottom,width,bone,secondary=None,fold=.016,torn=.07):
 # Actual double-sided hem with uneven hand-cut tears; each row follows a
 # directed curve with woven folds, and optionally blends onto a limb.
 top,bottom=Vector(top),Vector(bottom);V=[];C=[];W=[];uv=[];F=[];nx=22;ny=30;stride=(nx+1)*(ny+1)
 for sign in (-1,1):
  for j in range(ny+1):
   t=j/ny
   for i in range(nx+1):
    u=-1+2*i/nx
    tear=torn*(.50+.5*sin(u*8+1.2))**2*(t**9)
    q=top.lerp(bottom,t);q.x+=u*width*(.79+.27*sin(t*pi)-.16*t);q.z+=tear
    q.y+=fold*(cos(u*6.2+t*1.8)*.70+sin(u*13-t*2.6)*.22)*sin(pi*t*.84)+sign*.0027
    V.append(q);uv.append((i/nx,t));C.append(grade(mix('#56292a','#a45138',.20+.55*(1-t)),.85+.27*cos(u*7+t*2)+.08*sin(t*19)))
    W.append(mixbone(bone,secondary,.43*t) if secondary else {bone:1})
 for side in (0,1):
  for j in range(ny):
   for i in range(nx):
    a=side*stride+j*(nx+1)+i;b=a+nx+1;f=(a,a+1,b+1,b);F.append(f if side==0 else f[::-1])
 for j in range(ny):
  for i in (0,nx):
   a=j*(nx+1)+i;b=a+nx+1;F.append((a,b,b+stride,a+stride))
 for j in (0,ny):
  for i in range(nx):
   a=j*(nx+1)+i;F.append((a,a+1,a+1+stride,a+stride))
 return mesh(name,V,F,CLOTH(),W,C,uv,closed=True)
def fitted_front_rim(name,skin,outline,bone,base,depth=.035,accent='#c08c5a',rim=.20):
 o=[Vector(p) for p in outline];c=sum(o,Vector((0,0)))/len(o)
 front_tile(name+' • broad bronze edge',skin,o,bone,accent,depth*.75,material=BRONZE)
 front_tile(name+' • raised dark plate',skin,[p.lerp(c,rim) for p in o],bone,base,depth,material=OBSIDIAN)
def carve_channels(skin,specs):
 """Carve authored fault paths into real solid geometry and tint the exposed
 cut. Each path is projected onto the actual native sculpt using a BVH.
 There are no billboard cracks or arbitrary surface-floating line overlays."""
 from mathutils.bvhtree import BVHTree
 from mathutils.kdtree import KDTree
 m=skin.data;m.update()
 tree=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
 allpts=[];params=[]
 for points,out,width,depth,glow in specs:
  out=Vector(out).normalized();pts=[Vector(p) for p in points];hits=[]
  for i in range(max(30,len(pts)*20)):
   q=sk.cat(pts,i/(max(30,len(pts)*20)-1));p,n,idx,dist=tree.ray_cast(q+out*.36,-out,.73)
   if p is not None and (p-q).length<.18:
    hits.append(p)
  for h in hits:allpts.append(h);params.append((width,depth,glow))
 if not allpts:return
 kd=KDTree(len(allpts))
 for i,v in enumerate(allpts):kd.insert(v,i)
 kd.balance()
 ca=m.color_attributes['Pigment'];near={}
 for v in m.vertices:
  q,i,d=kd.find(v.co);width,dep,glow=params[i]
  if d>=width:continue
  f=1-d/width
  # A sharper inner trench with bevel shoulders. Displace the mesh inward
  # along its actual local surface normal, preserving genuine attachment.
  strength=smooth(f);v.co-=v.normal*(dep*strength)
  old=tuple(ca.data[v.index].color[:3]);paint=mix(old,'#25151f',.58*smooth(f*1.5))
  if glow:paint=mix(paint,'#f76a14',smooth((f-.43)/.57)*.88)
  ca.data[v.index].color=(*paint,1)
  near[v.index]=(f,glow)
 emissive=GLOW()
 if emissive.name not in [a.name for a in m.materials if a]:m.materials.append(emissive)
 matidx=next(i for i,a in enumerate(m.materials) if a==emissive)
 n=0
 for p in m.polygons:
  vals=[near.get(i,(0,False)) for i in p.vertices]
  if sum(f for f,g in vals if g)/max(1,len(vals))>.58 and max((f for f,g in vals if g),default=0)>.68:
   p.material_index=matidx;n+=1
 m.update()
 print('AUTHORED GEOMETRIC FAULTS',skin.name,'vertices',len(near),'exposed ember faces',n,flush=True)
