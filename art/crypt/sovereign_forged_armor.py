"""Refit the three anterior pauldrons, leaving the original articulated
hands, upper arm core, rear crown-spines, armature and other equipment intact.
Each replacement is a closed forged shell with a curved ridge, folded
bevel, incised branching crease and painted oxide, rigidly bound to upper arm.
"""
import bpy,bmesh,sys,math,json
from collections import defaultdict,Counter
from mathutils import Vector
from math import sin,cos,pi,exp
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert rig.get('sovereign_sculpture_v2') and not rig.get('sovereign_forged_pauldron_v3')
oldaction=rig.animation_data.action; tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
parts=[o for o in rig.children_recursive if o.type=='MESH']
def S(a,b,x):
 q=max(0.,min(1.,(x-a)/(b-a)));return q*q*(3-2*q)
def G(x,c,w):return exp(-((x-c)/w)**2)
def signature(o,skip=set()):
 return Counter((tuple(round(float(x),7) for x in v.co),tuple(sorted((o.vertex_groups[g.group].name,round(g.weight,7)) for g in v.groups))) for v in o.data.vertices if v.index not in skip)
def tris(o):
 o.data.calc_loop_triangles();return len(o.data.loop_triangles)
def geometric_islands(o):
 V=[o.matrix_world@v.co for v in o.data.vertices];par=list(range(len(V)))
 def find(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 def union(a,b):
  a,b=find(a),find(b)
  if a!=b:par[max(a,b)]=min(a,b)
 weld={}
 for i,p in enumerate(V):
  k=tuple(round(x/.00004) for x in p)
  if k in weld:union(weld[k],i)
  else:weld[k]=i
 for p in o.data.polygons:
  for b in p.vertices[1:]:union(p.vertices[0],b)
 groups=defaultdict(list)
 for i in range(len(V)):groups[find(i)].append(i)
 return V,list(groups.values())
def front_shell_vertices(o,side):
 V,groups=geometric_islands(o);out=set();isles=[]
 for ids in groups:
  pp=[V[i] for i in ids];lo=[min(p[d] for p in pp) for d in range(3)];hi=[max(p[d] for p in pp) for d in range(3)]
  if not (lo[2]>1.34 and hi[2]<1.557 and hi[1]<-.020 and lo[1]>-.150):continue
  if not all(len(o.data.vertices[i].groups)==1 and
    o.vertex_groups[o.data.vertices[i].groups[0].group].name=='upper_arm.'+side and
    abs(o.data.vertices[i].groups[0].weight-1.)<1e-6 for i in ids):continue
  # Every affected island is actual anterior upper-arm metal, never a
  # contiguous body/cloth/skinned joint, even at a welded UV seam.
  out.update(ids);isles.append((min(ids),len(ids),lo,hi))
 assert 20<=len(isles)<=60 and 950<=len(out)<=2500,(side,len(isles),len(out))
 return out,isles
def forged_material(name,base,metal,roughness):
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*base,1)
 bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=roughness
 # The retained imported arm mesh has a legacy corner-color layout.
 # These particular forged lames use calibrated direct PBR factors so
 # the joined legacy attribute cannot inject erroneous RGB values.
 return mat
black=forged_material('Regent • tempered blacksteel lamellae',(.038,.048,.065),.68,.46)
edge_mat=forged_material('Regent • bevel of quenched silvery iron',(.13,.145,.16),.78,.38)
def grid(i,n):
 if i==0:return -1.
 if i==n-1:return 1.
 return -.94+1.88*(i-1)/(n-3)
def forge(o,side):
 sign=1 if side=='L' else -1
 inv=o.matrix_world.inverted();V=[];F=[];FM=[];UV=[];PIG=[]
 # hand-composed three overlapping lames, longest at the crown.
 # Width and lip pitch differ slightly left/right, like old forged armor.
 nu,nv=17,10
 for tier in range(3):
  centerX=[.218,.243,.268][tier]
  centerZ=[1.494,1.443,1.395][tier]
  halfW=[.112,.108,.105][tier]*(1.+sign*.025)
  baseY=[-.107,-.099,-.091][tier]
  scale=(1.0-.075*tier)
  base=len(V);N=nu*nv
  for back in (False,True):
   for j in range(nv):
    v=grid(j,nv)
    for i in range(nu):
     u=grid(i,nu)
     # Rounded, tapered planform with an offset outer point. The
     # silhouette is made by the actual surface, not painted outlines.
     taper=.74+.26*cos(v*pi*.5)-.055*S(.25,1.,-v)
     x=centerX+halfW*u*taper+.008*v+.013*G(v,0,.42)*S(.45,1.,u)
     # Taper both actual ends into narrow, swept leaf-like points;
     # the lower central edge hangs in a distinct divided chevron.
     h=.046*(.37+.63*(1-abs(u)**1.65))*scale
     z=centerZ+scale*(.013*u+.031*u**3)+v*h
     z+=.017*G(u,.68,.26)*S(.05,1.,v)-.018*G(u,.24,.33)*S(.0,1.,-v)
     z+=sign*.005*(1-u*u)*sin(v*2)
     # Concave saddle above the actual humerus, with a sharp central
     # forged ridge and two shallow branch grooves in the plate.
     roundoff=.034*u*u+.014*v*v
     spine=G(v+.16*u,.08,.24)*(.55+.45*G(u,.25,.65))
     crease1=G(v,.45+.22*u,.082)*S(-.7,.1,u)
     crease2=G(v,-.39-.20*u,.090)*S(-.55,.2,u)
     ridge=.017*spine-.0033*(crease1+crease2)
     lip=.0035*S(.75,.98,max(abs(u),abs(v)))
     y=baseY+roundoff-ridge-lip+(.011 if back else 0)
     V.append(tuple(inv@Vector((sign*x,y,z))))
     UV.append((.09+.81*(u+1)*.5,.11+.78*(v+1)*.5))
     oxide=.75+.15*sin(2.9*u+v*.8+tier*.73)**2+.10*G(v,.08,.27)
     shade=(1-.26*(crease1+crease2))*(.84+.16*(1-u*u))
     patina=oxide*shade*(.90+.12*G(v,.08,.17))*(.94+.06*sin(u*11+v*5+tier))
     PIG.append((.063*patina,.080*patina,.098*patina,1.))
  for back in (False,True):
   off=base+(N if back else 0)
   for j in range(nv-1):
    for i in range(nu-1):
     a=off+j*nu+i;q=(a,a+1,a+nu+1,a+nu)
     if back^(sign<0):q=q[::-1]
     F.append(q)
     # The outer row is the narrow physical folded lip, not a broad
     # chalk-colored band; the center remains blackened steel.
     FM.append(1 if not back and (i==0 or i==nu-2 or j==0 or j==nv-2) else 0)
  edge=list(range(nu))+[j*nu+nu-1 for j in range(1,nv)]+[(nv-1)*nu+i for i in range(nu-2,-1,-1)]+[j*nu for j in range(nv-2,0,-1)]
  for a,b in zip(edge,edge[1:]+edge[:1]):
   q=(base+a,base+N+a,base+N+b,base+b)
   if sign<0:q=q[::-1]
   F.append(q);FM.append(0)
 mesh=bpy.data.meshes.new('Sovereign • closed tempered lamellae '+side);mesh.from_pydata(V,[],F);mesh.update()
 mesh.materials.append(black);mesh.materials.append(edge_mat)
 uv=mesh.uv_layers.new(name=o.data.uv_layers[0].name if o.data.uv_layers else 'UVMap')
 ca=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
 for p,mi in zip(mesh.polygons,FM):
  p.material_index=mi;p.use_smooth=True
  if mi==1:p.use_smooth=False
  for li in p.loop_indices:
   vi=mesh.loops[li].vertex_index;uv.data[li].uv=UV[vi]
   c=PIG[vi];ca.data[li].color=(c[0]*1.9,c[1]*1.82,c[2]*1.72,1.) if mi else c
 mesh.color_attributes.active_color=ca
 # Validate connected oriented closed shells; no degenerate faces.
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and all(f.calc_area()>1e-9 for f in bm.faces)
 bm.to_mesh(mesh);bm.free();mesh.update()
 obj=bpy.data.objects.new('Regent • forged anterior shell '+side,mesh);scene.collection.objects.link(obj)
 obj.parent=rig;obj.matrix_world=o.matrix_world.copy();obj['equip_slot']=o['equip_slot'];obj['forged_pauldron']=True
 vg=obj.vertex_groups.new(name='upper_arm.'+side);vg.add(list(range(len(mesh.vertices))),1.,'REPLACE')
 m=obj.modifiers.new('Original Sovereign skeleton','ARMATURE');m.object=rig
 return obj
audit={'shoulders':{},'boneRestDrift':0,'clips':{},'otherPartsUnchanged':True}
untouched={o.name:signature(o) for o in parts if not o['equip_slot'].startswith('arms.')}
for side in ('L','R'):
 slot='arms.'+side;o=next(q for q in parts if q['equip_slot']==slot and not q.get('surface_fitted_relic'))
 remove,isles=front_shell_vertices(o,side);keep=signature(o,remove);oldtris=tris(o)
 shell=forge(o,side);newtris=tris(shell)
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.verts[i] for i in sorted(remove)],context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
 assert signature(o)==keep,(side,'retained vertex or bone weight drift')
 deleted=oldtris-tris(o);assert newtris<=deleted+450,(side,newtris,deleted)
 audit['shoulders'][side]={'removedIslands':len(isles),'removedVertices':len(remove),'removedTriangles':deleted,'newVertices':len(shell.data.vertices),'newTriangles':newtris,'otherVerticesAndWeightsExact':True}
 # Merge into the retained native arm so inspection and runtime slot are
 # identical. The original material layers, armature and all other
 # vertex groups are retained by using the original object as active.
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);shell.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.object.join();o.data.update()
 assert not (keep-signature(o)),(side,'retained vertex lost after join')
for o in parts:
 if o.name in untouched:assert signature(o)==untouched[o.name]
assert len(rest)==len(rig.data.bones) and all(b.matrix_local==rest[b.name] for b in rig.data.bones)
clips=[a for a in bpy.data.actions if a.name.startswith('Regent • ')];assert len(clips)==3
for a in clips:
 rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 samples=0
 for j in range(9):
  scene.frame_set(round(a.frame_range[0]+(a.frame_range[1]-a.frame_range[0])*j/8));dg=bpy.context.evaluated_depsgraph_get()
  for o in parts:
   ev=o.evaluated_get(dg);mesh=ev.to_mesh()
   assert len(mesh.vertices)==len(o.data.vertices) and all(math.isfinite(x) for v in mesh.vertices for x in v.co)
   ev.to_mesh_clear();samples+=1
 audit['clips'][a.name]={'frames':9,'samples':samples}
rig.animation_data.action=oldaction
if oldaction and getattr(oldaction,'slots',None):rig.animation_data.action_slot=oldaction.slots[0]
for t,m in tracks:t.mute=m
scene.frame_set(0);bpy.context.view_layer.update()
rig['sovereign_forged_pauldron_v3']=True
scene['sovereign_armor']='Original anterior plate islands replaced by closed, sculpted tempered lamellae; all retained vertices, weights, rig and three actions exact.'
print('SOVEREIGN FORGED ARMOR AUDIT',json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
