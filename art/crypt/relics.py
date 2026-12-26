"""Blackglass sepulchral kit. Extend the six restored architectural assets with
the remaining existing scenery types, and visual-only near-ground fragments.
Usage: blender -b Blackglass-Architecture-v2.blend -P relics.py -- GROVE.blend ARMORY.blend FINAL.blend LANDMARKS.glb
All meshes are original, derived from the project's source art or sculpted here.
"""
import bpy,math,sys,random
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi,sin,cos
sys.path.insert(0,str(Path(__file__).resolve().parent))
from skull_sculpt import mesh as raw_mesh, tube, skull, long_bone, candle, mat, activate
grove,armory,native,out=sys.argv[sys.argv.index('--')+1:]
scene=bpy.context.scene
library=next(c for c in bpy.data.collections if c.name.startswith('Blackglass •'))
library.name='Blackglass • restored crypt landmark library'
roots={o['landmark']:o for o in bpy.data.objects if o.get('landmark')}
for r in roots.values():r.location=(0,0,0)
stone=bpy.data.materials['stone_hi'];dark=bpy.data.materials['stone_mid'];bronze=bpy.data.materials['Court • worn dark bronze']
base=bpy.data.materials['Stone'];black=bpy.data.materials['Blackiron']
bone=mat('Crypt • warm dry bone',(.56,.49,.36))
rng=random.Random(81328)
def create(key):
 c=bpy.data.collections.new('Landmark • '+key);library.children.link(c)
 root=bpy.data.objects.new('landmark_'+key,None);c.objects.link(root);root['landmark']=key;roots[key]=root
 return root,c
def uv(ob):
 if not ob.data.uv_layers:
  layer=ob.data.uv_layers.new(name='Crypt material grain')
  for p in ob.data.polygons:
   n=p.normal
   for i in p.loop_indices:
    v=ob.data.vertices[ob.data.loops[i].vertex_index].co
    layer.data[i].uv=((v.x if abs(n.x)<.65 else v.y)*.92,(v.y if abs(n.z)>.7 else v.z)*.92)
def attach(root,ob,transform=None):
 ob.parent=root
 if transform is not None:ob.data.transform(transform)
 return ob
def mesh(root,c,name,vs,fs,material,bevel=0):
 o=raw_mesh(name,vs,fs,material,c,False);attach(root,o);uv(o)
 if bevel:
  m=o.modifiers.new('Chiseled timeworn edge','BEVEL');m.width=bevel;m.segments=2
  m=o.modifiers.new('Broad carved normals','WEIGHTED_NORMAL')
 return o
def prism(root,c,name,outline,y,depth,material,bevel=.016):
 vs=[(x,y+d,z) for d in [0,depth] for x,z in outline];n=len(outline)
 fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return mesh(root,c,name,vs,fs,material,bevel)
def block(root,c,name,x,y,z,w,d,h,m,bevel=.024,wear=.01,rz=0):
 # Eight irregular corners: bevel preserves shaped arris, varied erosion.
 vs=[]
 for a in [-1,1]:
  for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
   ox=u*w/2+rng.uniform(-wear,wear);oy=v*d/2+rng.uniform(-wear,wear)
   vs.append((x+ox*cos(rz)-oy*sin(rz),y+ox*sin(rz)+oy*cos(rz),z+a*h/2+rng.uniform(-wear,wear)))
 return mesh(root,c,name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,bevel)
def rod(root,c,name,points,radius,m):
 o=tube(name,points,[radius]*len(points),m,10,c);attach(root,o);uv(o);return o
def candles(root,c,arr):
 for i,(x,y,z,h,r) in enumerate(arr):
  for o in candle('Votive '+str(i),h,r,c):attach(root,o,Matrix.Translation((x,y,z)))
def transform_parts(parts,T):
 for o in parts:o.data.transform(T@o.matrix_local);o.matrix_local=Matrix.Identity(4)
def copy_parts(root,c,source,transform=Matrix.Identity(4),query=None):
 made=[]
 for src in source.children:
  if src.type!='MESH' or query and not query(src):continue
  o=src.copy();o.data=src.data.copy();c.objects.link(o);o.parent=root;o.matrix_local=transform@src.matrix_local;made.append(o)
 return made
def marker(root,c,x=0,y=0,s=1,angle=0):
 before=set(root.children)
 block(root,c,'Eroded stepped grave plinth',0,.03,.09,.85,.67,.18,dark,.034)
 block(root,c,'Beveled plinth upper course',0,.035,.22,.68,.51,.10,stone,.021)
 outline=[(-.29,.26),(.29,.26),(.285,1.10),(.20,1.32),(.05,1.44),(-.08,1.43),(-.24,1.26),(-.31,1.08)]
 prism(root,c,'Sculpted lancet gravestone',outline,-.115,.30,base,.038)
 # Stone border and recessed dark lancet: a single carved-looking face
 # framed by raised beveled arris, with bronze oath-lance relief.
 outer=[(-.225,.36),(.225,.36),(.216,1.06),(0,1.30),(-.216,1.06)]
 prism(root,c,'Weathered lancet rim',outer,-.153,.047,stone,.013)
 inner=[(-.173,.42),(.173,.42),(.164,1.03),(0,1.225),(-.164,1.03)]
 prism(root,c,'Dark memorial relief field',inner,-.171,.033,dark,.012)
 sword=[(-.017,.49),(.017,.49),(.024,1.00),(0,1.14),(-.024,1.00)]
 prism(root,c,'Cast bronze memorial sword',sword,-.192,.031,bronze,.007)
 prism(root,c,'Memorial crossguard',[(-.119,.65),(.119,.65),(.099,.70),(-.099,.70)],-.208,.025,bronze,.009)
 for sig in [-1,1]:
  rod(root,c,'Chiseled leaf-scroll',[(sig*.04,-.191,.50),(sig*.10,-.194,.55),(sig*.133,-.191,.68),(sig*.10,-.191,.83),(sig*.066,-.190,.91)],.012,stone)
 # Subtle chipped border; individually shaped rubble at its foot.
 for q in range(3):
  block(root,c,'Dislodged grave fragments',(-.32+q*.25),-.20-.085*(q%2),.033,.13+q*.024,.12,.074,stone,.021,.016,rz=.6*q)
 parts=list(set(root.children)-before);transform_parts(parts,Matrix.Translation((x,y,0))@Matrix.Rotation(angle,4,'Z')@Matrix.Scale(s,4))
 return parts
r,c=create('grave_marker');marker(r,c)
candles(r,c,[(-.50,-.22,0,.20,.043),(.37,-.30,0,.30,.056),(.48,-.18,0,.14,.04)])
r,c=create('grave_cluster')
marker(r,c,-.71,.08,.78,-.19);marker(r,c,.06,.12,1.0,.035);marker(r,c,.68,-.18,.62,.20)
candles(r,c,[(-.23,-.42,0,.22,.045),(.37,-.36,0,.15,.037)])
# Reuse the actual carved arch as the mausoleum portal rather than simulating
# a doorway with a featureless cube. Staggered blockwork and a closed forged
# gateway fill the chamber depth with physically modeled silhouette.
r,c=create('mausoleum');copy_parts(r,c,roots['arch'],Matrix.Scale(.57,4))
for j in range(8):
 z=.22+j*.285
 for s in [-1,1]:
  for q in range(3):
   block(r,c,'Mausoleum side wall ashlar',s*.89,.26+q*.42,z,.25,.40,.27,base if (j+q)%3 else dark,.018,.009)
 for q in range(5):
  block(r,c,'Staggered rear wall ashlar',-.77+q*.38+(j%2-.5)*.06,1.16,z,.369,.27,.27,base,.019,.006)
block(r,c,'Burial chamber threshold',0,.48,.105,1.97,1.95,.21,dark,.04)
for z,w,d,h,m in [(2.47,2.12,1.81,.15,stone),(2.62,1.94,1.65,.15,base),(2.78,1.70,1.46,.15,dark)]:
 block(r,c,'Layered mausoleum cornice',0,.49,z,w,d,h,m,.029,.012)
# A peaked roof with stepped end caps. Gate silhouette fills the portal but
# no artificial flat image or misleading transparent player opening.
roof=[(-.91,2.82),(.91,2.82),(.02,3.30)]
prism(r,c,'Carved pediment',roof,-.39,1.59,base,.038)
prism(r,c,'Pointed bronze pediment relief',[(-.20,2.91),(.20,2.91),(0,3.17)],-.435,.035,bronze,.01)
# Carved roof ribs follow the actual sloping planes and terminate in the
# traditional pointed pediment rather than sitting as disconnected pieces.
for y in [-.36,.025,.40,.78,1.15]:
 for sign in [-1,1]:
  rod(r,c,'Weathered raised roof stone seam',[(sign*.87,y,2.845),(sign*.58,y,3.006),(sign*.30,y,3.163),(.015,y,3.303)],.025,stone)
rod(r,c,'Ridge crest',[(.02,-.40,3.32),(.02,.40,3.32),(.02,1.18,3.32)],.046,dark)
for i in range(9):
 x=(i-4)*.145;top=2.38-.83*(abs(x)/.61)**1.65
 rod(r,c,'Forged vertical grille',( (x,.025,.24),(x,.025,top-.08)),.023,bronze)
 prism(r,c,'Gate finial spear',[(x-.036,top-.10),(x+.036,top-.10),(x,top+.018)],0,.053,bronze,.005)
for z in [.45,1.06,1.64]:
 rod(r,c,'Gate crossbar',[(-.64,.016,z),(.64,.016,z)],.032,bronze)
candles(r,c,[(-.95,-.43,0,.34,.052),(.89,-.39,0,.25,.057),(.72,-.45,0,.16,.042)])
# Deadwood: original native twisted-oak trunk, crown, buttresses and roots;
# vegetation is omitted, and its painted bark is recolored as cold, desiccated
# deadwood. Parent-local matrices keep the authoring placement exact.
r,c=create('dead_tree')
with bpy.data.libraries.load(grove,link=False) as (f,t):
 t.objects=[n for n in f.objects if n.startswith('twisted_oak •') and any(part in n for part in ['ancient sculpted trunk','forked crown branch','major reaching bough','raised bark seam','sculpted spreading buttress','secondary exposed root','split hollow timber lip'])]
wood=mat('Crypt • winter-killed carved timber',(.24,.19,.19),.91)
vc=wood.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Pigment';wood.node_tree.links.new(vc.outputs['Color'],wood.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
blackwood=mat('Crypt • deadwood hollows',(.075,.065,.070),.98)
for src in t.objects:
 if src is None or src.type!='MESH':continue
 me=src.data.copy();T=src.matrix_local.copy();me.transform(T)
 ob=bpy.data.objects.new('Wraithwood • '+src.name.split('•',1)[-1].strip(),me);c.objects.link(ob);ob.parent=r
 for i,m in enumerate(me.materials):me.materials[i]=blackwood if m and ('recess' in m.name.lower()) else wood
 color=me.color_attributes.get('Pigment') or me.color_attributes.active_color
 if color and color.name!='Pigment':color.name='Pigment'
 if not color:color=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
 for i,p in enumerate(color.data):
  co=me.vertices[i].co if color.domain=='POINT' else me.vertices[me.loops[i].vertex_index].co
  a=math.atan2(co.y,co.x);groove=.5+.5*sin(a*24+co.z*6+sin(co.z*5)*.45)
  old=p.color;l=(old[0]*.32+old[1]*.55+old[2]*.13) if max(old[:3])>.01 else .22
  q=(.095+l*.55)*(.80+.27*groove+.09*sin(co.z*12+co.x*13))
  p.color=(q*1.10,q*.91,q*.95,1)
 if 'ancient sculpted trunk' in src.name:
  for v in me.vertices:
   x,y,z=v.co;a=math.atan2(y,x)
   v.co+=v.normal*(.005*sin(a*32+z*7+sin(z*5)*.55)+.0025*sin(a*63-z*11))
  me.update()
 print('deadwood',ob.name,len(me.vertices),flush=True)
# Native anatomy study, articulated teeth and skull cavities, two separate
# relics fallen naturally among fractured long bones.
def bones(root,c,scatter=True):
 for i,(x,y,a,l) in enumerate([(-.40,.28,.26,.79),(.32,.16,-.55,.70),(-.18,-.38,1.2,.62),(.32,-.37,.65,.58),(-.68,-.13,1.7,.68),(.65,.24,.84,.49)]):
  o=long_bone('Weathered clavicle/femur '+str(i),bone,c,l);attach(root,o,Matrix.Translation((x,y,.018+i%3*.019))@Matrix.Rotation(a,4,'Z'))
def skull_at(root,c,pos,s,angle,tilt):
 before=set(root.children);parts=skull(c)
 T=Matrix.Translation(pos)@Matrix.Rotation(angle,4,'Z')@Matrix.Rotation(tilt,4,'X')@Matrix.Scale(s,4)
 for o in parts:attach(root,o,T)
 # Place the whole skull down on its lowest point.
 low=min(v.co.z for o in parts for v in o.data.vertices)
 for o in parts:o.data.transform(Matrix.Translation((0,0,-low+pos[2])))
 return parts
r,c=create('bone_heap');bones(r,c)
skullparts=skull_at(r,c,(-.24,.13,.07),.57,.20,.47)
# Second skull is a separate aged relic, derived from the same actual sculpt.
for src in skullparts:
 o=src.copy();o.data=src.data.copy();c.objects.link(o);o.parent=r
 o.data.transform(Matrix.Translation((.46,-.26,.02))@Matrix.Rotation(-.72,4,'Z')@Matrix.Scale(.78,4))
for i in range(5):
 block(r,c,'Chipped crypt rubble',(-.73+i*.35),.48-.13*(i%2),.04,.16,.19,.10,dark,.024,.026,.45*i)
# Sculptural votive shrine, with saturated amber souls and irregular cold wax.
r,c=create('votive_candles')
block(r,c,'Chiseled votive plinth',0,0,.12,.97,.78,.24,dark,.04)
block(r,c,'Carved altar top',0,0,.29,.84,.66,.11,stone,.029)
candles(r,c,[(-.26,.08,.355,.36,.055),(.01,.12,.355,.46,.060),(.25,.08,.355,.31,.051),(-.27,-.15,.355,.23,.048),(.03,-.12,.355,.27,.05),(.27,-.15,.355,.15,.044),(-.48,-.18,0,.21,.041),(.45,.21,0,.16,.046)])
# The broken effigy is a memorial relief of the actual Oathbound sculpt.
# Stone is carved from the original hero's head, hand-shaped cuirass and
# shoulder armor, transformed as one sculpture with a fallen diagonal pose.
r,c=create('fallen_effigy')
block(r,c,'Cracked memorial foundation',0,0,.10,1.72,.91,.20,dark,.05,.022)
block(r,c,'Dislodged carved statue base',-.47,.06,.23,.70,.66,.15,stone,.027,.025,.11)
with bpy.data.libraries.load(armory,link=False) as (f,t):
 t.objects=[n for n in f.objects if ('continuous craniofacial sculpture' in n or 'single anatomically forged cupped cuirass' in n or n.startswith('BASE__base__body__00') or n.startswith('EQ__oathbound__neck__00') or n.startswith('EQ__oathbound__shoulders.') and ('Overlapping shoulder lame' in n or 'Oathbound asymmetric raised gua' in n) or n.startswith('BASE__base__hair__') and any(k in n.lower() for k in ['lock','swept','fringe','sculpt','strand']) or any(k in n.lower() for k in ['corneal eye','intent brow','upper lash margin','lower wetline','pinna','hair •','sclera']))]
statue=[]
for src in t.objects:
 if not src or src.type!='MESH':continue
 me=src.data.copy();ob=bpy.data.objects.new('Fallen effigy • '+src.name,me);c.objects.link(ob);ob.parent=r
 for a in list(me.color_attributes):me.color_attributes.remove(a)
 me.materials.clear();me.materials.append(stone)
 for p in me.polygons:p.material_index=0
 uv(ob);statue.append(ob)
# Eyes are sealed carved stone rather than a lived expression. Fill the
# recessed eyes with small stone ovals only when the original sclera absent.
from skull_sculpt import ellipsoid
# Place the stone eyes within the sculpted orbital geometry, not protruding
# out of the face. A narrow soft-lidded closed carving is intentionally quiet.
if not any(k in o.name.lower() for o in statue for k in ['sclera','corneal eye']):
 for s in [-1,1]:
  o=ellipsoid('Carved stone eye',(s*.035,-.057,1.693),(.019,.013,.008),stone,20,12,c);attach(r,o);uv(o);statue.append(o)
# A broken memorial head and torso are separate fallen stone fragments,
# each with actual ground contact (no suspended head or levitating armor).
head=[o for o in statue if any(k in o.name.lower() for k in ('craniofacial','carved stone eye','sclera','__hair__','corneal eye','intent brow','upper lash margin','lower wetline','pinna','hair •'))]
torso=[o for o in statue if o not in head]
T=Matrix.Translation((-.46,-.11,.22))@Matrix.Rotation(math.radians(-56),4,'Z')@Matrix.Rotation(math.radians(-87),4,'X')@Matrix.Scale(1.68,4)@Matrix.Translation((0,0,-1.13))
transform_parts(torso,T)
low=min(v.co.z for ob in torso for v in ob.data.vertices)
for ob in torso:ob.data.transform(Matrix.Translation((0,0,.21-low)))
T=Matrix.Translation((.59,.00,.22))@Matrix.Rotation(math.radians(14),4,'Z')@Matrix.Rotation(math.radians(-24),4,'X')@Matrix.Scale(1.68,4)@Matrix.Translation((0,0,-1.565))
transform_parts(head,T)
low=min(v.co.z for ob in head for v in ob.data.vertices)
for ob in head:ob.data.transform(Matrix.Translation((0,0,.21-low)))
for i,(x,y,z) in enumerate([(.53,.23,.09),(.75,-.11,.065),(.32,-.36,.07)]):
 block(r,c,'Broken memorial stone',x,y,z,.27,.26,z*2,stone,.034,.027,.5*i)
candles(r,c,[(-.65,-.30,.19,.18,.04)])
# Select from and re-scale the same sculpted pieces for low ground detail.
r,c=create('crypt_cover_0')
for i in range(5):
 x=-.42+i*.20;a=.25*i
 rod(r,c,'Withered twig',[ (x,.1,0),(x+.06,-.02,.12),(x+.15*cos(a),-.09,.26),(x+.23*cos(a),-.14,.34)],.018,blackwood)
 block(r,c,'Weathered slate fragment',x,.18-.06*i,.03,.13,.17,.07,dark,.022,.016,i*.4)
r,c=create('crypt_cover_1')
for i,(x,y,a) in enumerate([(-.17,.19,.4),(.15,-.13,-.8),(-.2,-.19,.9)]):
 attach(r,long_bone('Dispersed long bone',bone,c,.55+i*.05),Matrix.Translation((x,y,.01*i))@Matrix.Rotation(a,4,'Z'))
r,c=create('crypt_cover_2')
for i,(x,y,w,d,h,a) in enumerate([(-.23,-.1,.35,.21,.09,.25),(.20,.03,.28,.21,.11,-.4),(-.02,.22,.22,.18,.06,.8),(.37,-.17,.19,.16,.08,.7)]):
 block(r,c,'Fractured stone spall',x,y,h/2,w,d,h,base if i%2 else dark,.033,.025,a)
r,c=create('crypt_cover_3')
block(r,c,'Broken votive tile',0,0,.035,.62,.43,.071,dark,.018,.016)
candles(r,c,[(-.16,.04,.07,.25,.051),(.0,-.06,.07,.16,.045),(.18,.06,.07,.33,.052)])
r,c=create('crypt_cover_4')
block(r,c,'Chipped memorial fragment',0,0,.12,.57,.46,.24,base,.038,.039,.2)
prism(r,c,'Broken bronze inscription',[(-.12,.19),(.14,.19),(.09,.28),(-.11,.28)],-.235,.02,bronze,.006)
r,c=create('crypt_cover_5')
for src in skullparts:
 o=src.copy();o.data=src.data.copy();c.objects.link(o);o.parent=r
 o.data.transform(Matrix.Translation((.18,-.09,-.06)))
# Normalize all new landmark ground contact and origin; retain source shape.
for key,root in roots.items():
 if key in ('arch','column','ruin','tomb','brazier','rime'):continue
 bpy.context.view_layer.update()
 pts=[o.matrix_local@v.co for o in root.children if o.type=='MESH' for v in o.data.vertices]
 mi=Vector([min(p[i] for p in pts) for i in range(3)]);ma=Vector([max(p[i] for p in pts) for i in range(3)])
 offset=Vector(((mi.x+ma.x)/2,(mi.y+ma.y)/2,mi.z))
 for o in root.children:o.matrix_local=Matrix.Translation(-offset)@o.matrix_local
 print('Module',key,'parts',len(root.children),'size',tuple(round(i,3) for i in ma-mi),flush=True)
# Remove unlinked imported rigs/materials and maintain clean, portable source.
keep={o for r in roots.values() for o in [r,*r.children]}
for ob in list(bpy.data.objects):
 if ob not in keep and ob.type not in ('LIGHT','CAMERA'):bpy.data.objects.remove(ob,do_unlink=True)
for _ in range(3):
 for blocktype in [bpy.data.meshes,bpy.data.materials,bpy.data.images,bpy.data.armatures,bpy.data.actions,bpy.data.collections]:
  for ob in list(blocktype):
   if ob.users==0:blocktype.remove(ob)
for im in bpy.data.images:
 if im.source=='FILE':
  if not im.packed_file:im.pack()
  im.filepath='//textures/'+Path(im.filepath).name
for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
for i,(key,r) in enumerate(roots.items()):r.location=((i%5-2)*4.8,(i//5-1.5)*5.5,0)
scene.camera.location=(13,-23,17);scene.camera.rotation_euler=(Vector((0,0,1.2))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.ortho_scale=30
bpy.ops.wm.save_as_mainfile(filepath=native,compress=True)
if out=='native-only':sys.exit(0)
from export_gallery import export_gallery
export_gallery(roots,out)
