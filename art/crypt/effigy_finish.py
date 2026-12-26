"""Repair the memorial artifact as a believable weathered stone sculpture.
The existing Oathbound-derived head/torso remain the source. Cut only the
selected statue planes, preserve untouched scenery and actual footprint."""
import bpy,bmesh,sys,math,os
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,exp
from collections import defaultdict
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','embervault'))
from forge_shapes import Forge
root=next(o for o in bpy.data.objects if o.get('landmark')=='fallen_effigy')
collection=root.users_collection[0]
stone=bpy.data.materials['stone_hi'];fracture=bpy.data.materials['stone_mid'];bronze=bpy.data.materials['Court • worn dark bronze']
f=Forge.__new__(Forge);f.root=root;f.c=collection;f.key='fallen_effigy';f.mat={'stone':stone,'fracture':fracture,'bronze':bronze}
def bounds():
 p=[o.matrix_local@v.co for o in root.children if o.type=='MESH' for v in o.data.vertices]
 return [min(q[i] for q in p) for i in range(3)],[max(q[i] for q in p) for i in range(3)]
def split_mesh(o,plane,n,gap=.005):
 """Real separated fracture surfaces; retain material/UV and normals.
 Cut both halfspaces, then cap only the freshly intersected boundaries."""
 mat=o.matrix_local.copy();im=mat.inverted();local=im@plane;normal=(mat.to_3x3().transposed()@n).normalized()
 pts=[v.co for v in o.data.vertices];signs=[(mat@p-plane).dot(n) for p in pts]
 if min(signs)>gap or max(signs)<-gap:return 0
 sides=[]
 for s in (-1,1):
  bm=bmesh.new();bm.from_mesh(o.data)
  if not bm.faces:bm.free();continue
  q=im@(plane+n*(s*gap*.5))
  result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=q,plane_no=normal,clear_outer=s<0,clear_inner=s>0)
  edges=[e for e in result.get('geom_cut',[]) if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
  cutverts=[v for v in result.get('geom_cut',[]) if isinstance(v,bmesh.types.BMVert) and v.is_valid]
  # The fracture is chipped and irregular, not a polished machine plane.
  # Both locations vary over the same original cut coordinate. Preserve
  # a gap throughout, with no displaced intersections.
  for v in cutverts:
   wp=mat@v.co;k=(.0014*sin(wp.y*117+wp.z*43)+.0010*sin(wp.z*181-wp.y*76))
   v.co=im@(wp+n*(k+s*.00065))
  if edges:
   # Fill real circular boundaries, including the craggy exposed stone
   # interior. Partial open original hair ribbons need no artificial face.
   cap=bmesh.ops.holes_fill(bm,edges=edges,sides=0).get('faces',[])
   for p in cap:p.material_index=1;p.smooth=False
   if cap:bmesh.ops.triangulate(bm,faces=cap)
  if not bm.faces:bm.free();continue
  me=o.data.copy();me.name=o.data.name+(' • fracture A' if s<0 else ' • fracture B')
  if len(me.materials)==1:me.materials.append(fracture)
  bm.to_mesh(me);bm.free();me.update();me.validate(verbose=False)
  ob=bpy.data.objects.new(o.name+(' • shattered A' if s<0 else ' • shattered B'),me);collection.objects.link(ob);ob.parent=root;ob.matrix_local=mat;ob['actual_fracture']=True;sides.append(ob)
 if len(sides)==2:
  bpy.data.objects.remove(o,do_unlink=True);return 1
 for ob in sides:bpy.data.objects.remove(ob,do_unlink=True)
 return 0
def shade(o,plane,n):
 # Broad dirt/marbling tint on the actual stone relief and around the
 # freshly fractured line; only the memorial receives this material.
 if o.type!='MESH':return
 pigment=o.data.color_attributes.get('Pigment') or o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
 if len(pigment.data)!=len(o.data.vertices):return
 M=o.matrix_local
 for v in o.data.vertices:
  p=M@v.co;dist=abs((p-plane).dot(n));seam=exp(-(dist/.018)**2)
  damp=exp(-max(0,p.z-.16)*8);broad=.5+.5*sin(p.x*16+p.y*10+p.z*5)*cos(p.z*21-p.y*9)
  t=max(.55,min(1,.94-.18*damp-.17*seam-.065*broad))
  pigment.data[v.index].color=(t*.99,t,t*1.015,1)
 o.data.color_attributes.active_color=pigment
def fitted_top(tree,x,y):
 p,_,i,_=tree.ray_cast(Vector((x,y,1.4)),Vector((0,0,-1)),2)
 assert p is not None,(x,y);return p.z
def main():
 before=bounds();head_tokens=('craniofacial','carved stone eye','sclera','__hair__','corneal eye','intent brow','upper lash margin','lower wetline','pinna','hair •','eyelid','lip')
 head=[o for o in root.children if o.type=='MESH' and o.name.startswith('Fallen effigy') and any(k in o.name.lower() for k in head_tokens)]
 assert len(head)>10
 # Cross the original forehead and cheek on a deliberate diagonal. The
 # visage still reads as a sculpted person, not a featureless rubble lump.
 plane=Vector((.577,-.01,.526));n=Vector((.94,.06,-.34)).normalized()
 split=0
 for o in head:split+=split_mesh(o,plane,n)
 assert split>=3,split
 # One distinct deeper break in the dislodged chest sculpture, aligned
 # across the original plate. Do not alter the pedestal or other landmarks.
 torso=[o for o in root.children if o.type=='MESH' and o.name.startswith('Fallen effigy') and not any(k in o.name.lower() for k in head_tokens)]
 print('EFFIGY TORSO',[(o.name,len(o.data.vertices)) for o in torso],flush=True)
 torso_plane=Vector((-.37,.06,.39));torso_n=Vector((.34,.89,.30)).normalized()
 tcut=0
 for o in torso:
  if 'cuirass' in o.name.lower() or '__body__' in o.name.lower():tcut+=split_mesh(o,torso_plane,torso_n,.006)
 # Add a relief pigment only to these native pieces. Copy existing stone
 # and retain all baked PBR maps. Connect vertex color in its shader so
 # both native rendering and glTF material retain weathered variation.
 faded=stone.copy();faded.name='Blackglass memorial • age-stained sculpted stone';nt=faded.node_tree;bs=nt.nodes.get('Principled BSDF')
 # Original stone texture remains. glTF export recognizes its vertex-color
 # multiplier via the explicit vertex-color material node. Use tint on
 # real weathered geometry without replacing any normal/roughness maps.
 vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Pigment'
 link=bs.inputs['Base Color'].links[0] if bs.inputs['Base Color'].links else None
 if link:
  source=link.from_socket;nt.links.remove(link)
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  nt.links.new(source,mix.inputs[1]);nt.links.new(vc.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs['Color'],bs.inputs['Base Color'])
 else:nt.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
 for o in root.children:
  if not o.name.startswith('Fallen effigy') or o.type!='MESH':continue
  is_head=any(k in o.name.lower() for k in head_tokens)
  shade(o,plane if is_head else torso_plane,n if is_head else torso_n)
  for i,m in enumerate(o.data.materials):
   if m==stone:o.data.materials[i]=faded
 # A modest hammered memorial seal is fitted to the existing pedestal.
 # Use actual surface ray casts from above, not a floating heraldic label.
 foundation=next(o for o in root.children if o.name.startswith('Cracked memorial foundation'))
 me=foundation.data;me.calc_loop_triangles();M=foundation.matrix_local
 tree=BVHTree.FromPolygons([M@v.co for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
 # Place the broken crescent medallion on the exposed front lip. It
 # remains within the original stone's footprint and is intentionally worn.
 cx,cy=.02,-.35;r=.115
 for a0,a1 in [(.10,2.55),(2.76,5.81)]:
  points=[]
  for j in range(25):
   a=a0+(a1-a0)*j/24;x=cx+r*cos(a);y=cy+r*.57*sin(a);z=fitted_top(tree,x,y)+.006
   points.append((x,y,z))
  f.sweep('Ancient bronze mourning seal • broken fitted rim',points,[.008]*len(points),'bronze',8)
 for s in [-1,1]:
  pts=[]
  for u,v in [(0,0),(.027,.019),(.075,.034),(.093,.074)]:
   x=cx+s*u;y=cy+v;z=fitted_top(tree,x,y)+.008;pts.append((x,y,z))
  f.sweep('Bronze memorial • opposing folded-wing relief',pts,[(.009,.005),(.016,.007),(.015,.006),(.002,.002)],'bronze',8)
 # Narrow irregular cracks in the bronze surround reflect the stone's age.
 bpy.context.view_layer.update();after=bounds()
 for k in range(3):assert after[0][k]>=before[0][k]-.025 and after[1][k]<=before[1][k]+.025,(before,after)
 print('ACTUAL MEMORIAL FRACTURES',split,'head parts',tcut,'torso parts','bounds',before,after,flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--')+1]),compress=True)
if __name__=='__main__':main()
