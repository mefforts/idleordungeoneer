"""Refine the existing connected hands, then fit actual weighted modular
gauntlet lames to their dorsal surface. Preserve all original digit bones."""
import sys,os,collections
sys.path.insert(0,os.path.dirname(__file__))
from core import *
from mathutils.bvhtree import BVHTree
tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rest()
bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
DIGITS=('index','middle','ring','little','thumb')
def groups(o,v):
 return {o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>0.000001}
def weights_top(w):
 q=sorted(w.items(),key=lambda z:z[1],reverse=True)[:4];total=sum(x[1] for x in q)
 assert total>.00001
 return {k:v/total for k,v in q}
def segment(p,a,b):
 v=b-a;t=clamp((p-a).dot(v)/max(1.e-10,v.length_squared),0,1)
 return a+v*t,t
def clamp(x,a,b):return min(b,max(a,x))
def axes(side):
 wrist=rig.data.bones['hand.'+side].head_local.copy()
 knuckles=[rig.data.bones[d+'.01.'+side].head_local.copy() for d in DIGITS[:4]]
 center=sum(knuckles,Vector())/4
 forward=center-wrist;forward.y=0
 L=forward.length;forward.normalize();cross=Vector((forward.z,0,-forward.x))
 return wrist,center,forward,cross,L
def sculpt(o,side):
 m=o.matrix_world.copy();inv=m.inverted();normalmat=m.to_3x3().inverted().transposed()
 wrist,center,forward,cross,L=axes(side)
 fingers={d:[rig.data.bones[d+'.0'+str(n)+'.'+side] for n in (1,2,3)] for d in DIGITS}
 o.data.update();moves=[];new=[]
 for v in o.data.vertices:
  p=m@v.co;normal=(normalmat@v.normal).normalized()
  w=groups(o,v);scores={d:sum(g for k,g in w.items() if k.startswith(d+'.')) for d in DIGITS}
  digit=max(scores,key=scores.get);amount=scores[digit];delta=0
  # Dorsal and palmar pads are sculpted as part of the continuous source
  # surface. Keep the original skinning weights, palm fan and finger sockets.
  if amount>.22:
   bones=fingers[digit];closest,bone,along=min(((segment(p,x.head_local,x.tail_local)[0],x,segment(p,x.head_local,x.tail_local)[1]) for x in bones),key=lambda q:(p-q[0]).length_squared)
   direction=(bone.tail_local-bone.head_local).normalized()
   n=Vector((0,1,0));n=(n-direction*n.dot(direction)).normalized()
   dorsal=clamp(normal.dot(n),-1,1)
   # Rounded knuckle prominence, subtle palmar flexion grooves and softer
   # flattened fingertips. The distal axis follows each original phalanx.
   joints=[bones[1].head_local,bones[2].head_local]
   joint=max(gauss((p-q).length,0,.0062) for q in joints)
   delta+=.00155*joint*max(0,dorsal)
   delta-=.00088*joint*max(0,-dorsal)
   if bone==bones[-1]:
    delta-=.00078*smooth((along-.53)/.47)
    delta+=.00032*gauss(along,.48,.25)*max(0,-dorsal)
   delta*=smooth((amount-.22)/.64)
  if amount<.76:
   local=p-wrist;t=local.dot(forward)/max(.001,L);u=local.dot(cross)
   dorsal=clamp(normal.y,-1,1)
   if dorsal>0:
    # Four low tendon planes follow the existing metacarpal fan.
    ridge=0
    for d in DIGITS[:4]:
     k=fingers[d][0].head_local;start=wrist+(k-wrist)*.18
     foot,_=segment(p,Vector((start.x,p.y,start.z)),Vector((k.x,p.y,k.z)))
     ridge=max(ridge,gauss((p-foot).length,0,.0055))
    delta+=.00110*ridge*max(0,dorsal)*gauss(t,.65,.36)
   else:
    # Thenar and hypothenar pad; broad, asymmetrical palm arch with
    # two shallow flexion folds. Small detail, not a flat palm block.
    thumb=fingers['thumb'][0].head_local
    pad=gauss((p-Vector((thumb.x,p.y,thumb.z))).length,0,.022)
    delta+=.00165*pad*max(0,-dorsal)*gauss(t,.47,.40)
    delta-=.00082*gauss(t+.11*(u/.035),.68,.045)*max(0,-dorsal)*gauss(u,0,.029)
    delta-=.00056*gauss(t-.16*(u/.035),.39,.041)*max(0,-dorsal)*gauss(u,0,.025)
   delta*=1.-.25*amount
  delta=clamp(delta,-.0016,.0022)
  new.append(inv@(p+normal*delta));moves.append(abs(delta))
 for v,p in zip(o.data.vertices,new):v.co=p
 o.data.update()
 print('HAND SCULPT',side,'vertices',len(new),'max',max(moves),'average',sum(moves)/len(moves),'materials',[(x.name if x else 'None') for x in o.data.materials],dict(collections.Counter(p.material_index for p in o.data.polygons)),flush=True)
 return o
def sampler(o):
 m=o.matrix_world.copy()
 o.data.calc_loop_triangles()
 vertices=[m@v.co for v in o.data.vertices]
 triangles=[tuple(t.vertices) for t in o.data.loop_triangles]
 polys=[t.polygon_index for t in o.data.loop_triangles]
 tree=BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
 original=[groups(o,v) for v in o.data.vertices]
 def interpolate(q,idx):
  ids=triangles[idx];a,b,c=[vertices[i] for i in ids]
  ab=b-a;ac=c-a;ap=q-a;x=ab.dot(ab);y=ab.dot(ac);z=ac.dot(ac);d=x*z-y*y
  if abs(d)<1.e-14:coeff=(1.,0.,0.)
  else:
   j=(z*ap.dot(ab)-y*ap.dot(ac))/d;k=(x*ap.dot(ac)-y*ap.dot(ab))/d
   coeff=tuple(max(0,n) for n in (1-j-k,j,k))
   ss=sum(coeff);coeff=tuple(n/ss for n in coeff)
  w=collections.defaultdict(float)
  for i,p in zip(ids,coeff):
   for k,v in original[i].items():w[k]+=p*v
  return weights_top(w)
 def hit(q,direction,center=None):
  n=direction.normalized()
  for f in (0,.09,.20,.38,.58):
   p=q if center is None else q.lerp(center,f)
   pos,no,idx,dist=tree.ray_cast(p+n*.06,-n,.12)
   if pos is not None:
    if no.dot(n)<0:no=-no
    return pos,no,interpolate(pos,idx),o.data.materials[o.data.polygons[polys[idx]].material_index]
  raise RuntimeError('No fitted hand surface at '+str(tuple(q)))
 return hit
def shell(name,placement,hit,kit,slot,outer,edge,nu=12,nv=8,lift=.0013,thick=.0011):
 verts=[];uv=[];weights=[];faces=[];mat_ids=[];samples=[]
 for j in range(nv+1):
  for i in range(nu+1):
   t=j/nv;u=2*i/nu-1;q,d,center=placement(u,t)
   p,n,w,_=hit(q,d,center);samples.append((p,n,w));uv.append((i/nu,t))
 count=len(samples)
 for depth in (lift+thick,lift):
  for p,n,w in samples:verts.append(tuple(p+n*depth));weights.append(w)
 uv*=2
 for layer in (0,1):
  for j in range(nv):
   for i in range(nu):
    a=layer*count+j*(nu+1)+i;b=a+nu+1;f=(a,a+1,b+1,b)
    faces.append(f if layer==0 else f[::-1]);mat_ids.append(0)
 for j in range(nv):
  for i in (0,nu):
   a=j*(nu+1)+i;b=a+nu+1;faces.append((a,b,b+count,a+count));mat_ids.append(1)
 for j in (0,nv):
  for i in range(nu):
   a=j*(nu+1)+i;faces.append((a,a+1,a+1+count,a+count));mat_ids.append(1)
 ob=mesh(name,verts,faces,outer,kit,slot,weights,uv,closed=True);ob.data.materials.append(edge)
 for poly,index in zip(ob.data.polygons,mat_ids):poly.material_index=index
 ob['hand_finish']=True;ob['hand_side']=slot[-1] if slot.startswith('hands.') else name.split()[-1]
 return ob
def main():
 sources={}
 for side in ('L','R'):
  o=next(o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='base' and o.name.startswith('Sculpted carpus, thenar and metacarpal fan '+side))
  sources[side]=sculpt(o,side)
 # Remove former flat front plate and decorative seams from the bare surface:
 # the new armor sits on the anatomical dorsal side and flexes with the digits.
 plates={}
 for kit in ('wayfarer','oathbound','riftwarden'):
  for side in ('L','R'):
   slot='hands.'+side
   matches=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')==kit and o.get('equip_slot')==slot and ('dorsal glove plate' in o.name.lower() or 'dorsal hand plate' in o.name.lower())]
   if matches:
    base=max(matches,key=lambda o:len(o.data.vertices)).data.materials[0]
    plates[(kit,side)]=base
    for o in matches:bpy.data.objects.remove(o,do_unlink=True)
 erase(lambda o:o.get('asset_set')=='base' and o.name.startswith('Glove inset seam'))
 leather=bpy.data.materials.get('Darkleather') or mat('Hand dark leather',(.065,.042,.027),.72)
 steel=bpy.data.materials.get('Blackiron') or mat('Hand blackiron',(.17,.20,.22),.39,.76)
 silver=bpy.data.materials.get('Silver') or mat('Hand silver',(.36,.42,.47),.31,.7)
 brass=bpy.data.materials.get('Brass') or mat('Hand brass',(.30,.19,.070),.47,.65)
 stitch=mat('Wayfarer hand • umber leather stitch',(.16,.095,.044),.69)
 for side,o in sources.items():
  hit=sampler(o);wrist,center,forward,cross,L=axes(side);dorsal=Vector((0,1,0))
  def pane(t0,t1,width,offset=0,point=.0):
   def place(u,t):
    k=t0+(t1-t0)*t+point*(1-u*u)*sin(pi*t)
    c=wrist+forward*(L*k)+cross*offset
    half=width*(.88+.12*sin(pi*t))*(1.-.10*abs(u)**4)
    return c+cross*(u*half),dorsal,c
   return place
  # Leather quilt and split raised metal lames. All actual source bone
  # weights are sampled; the finger caps are not rigidly attached to the wrist.
  slot='hands.'+side
  shell('Wayfarer • fitted dorsal leather hand '+side,pane(.13,.91,.025,point=.03),hit,'wayfarer',slot,leather,stitch,16,12,.00055,.0011)
  for q in (-1,1):
   shell('Wayfarer • tapered sewn leather welt '+side+str(q),pane(.23,.82,.0018,q*.017,.018),hit,'wayfarer',slot,stitch,leather,4,12,.00155,.0005)
  for kit in ('oathbound','riftwarden'):
   coremat=plates.get((kit,side),steel);edge=brass if kit=='oathbound' else silver
   if kit=='oathbound':
    pieces=[(.12,.48,.022,.04),(.37,.72,.027,.035),(.62,.94,.030,.065)]
   else:
    pieces=[(.10,.62,.024,.07),(.48,.96,.030,.11)]
   for n,(t0,t1,w,point) in enumerate(pieces):
    shell(kit+' • curved dorsal gauntlet lame '+side+str(n),pane(t0,t1,w,point=point),hit,kit,slot,coremat,edge,14,8,.0015+n*.00015,.0015)
   for d in DIGITS[:4]:
    bone=rig.data.bones[d+'.01.'+side];direction=(bone.tail_local-bone.head_local).normalized()
    dn=dorsal-direction*dorsal.dot(direction);dn.normalize();across=direction.cross(dn).normalized()
    def cap(u,t,bone=bone,across=across,dn=dn,d=d):
     c=bone.head_local.lerp(bone.tail_local,.12+t*.65)
     width=(.0037 if d!='little' else .0029)*(.84+.16*sin(pi*t))
     return c+across*u*width,dn,c
    shell(kit+' • articulated finger knuckle cap '+d+' '+side,cap,hit,kit,slot,coremat,edge,8,6,.0012,.0010)
  # Small sculpted nail beds only on genuinely exposed skin; retain a glove
  # surface where the original material is leather.
  for d in DIGITS:
   bone=rig.data.bones[d+'.03.'+side];axis=(bone.tail_local-bone.head_local).normalized()
   dn=dorsal-axis*dorsal.dot(axis);dn.normalize();across=axis.cross(dn).normalized();p=bone.head_local.lerp(bone.tail_local,.55)
   _,_,_,skin=hit(p,dn,p)
   if not skin or ('skin' not in skin.name.lower() and 'complexion' not in skin.name.lower()):continue
   c=tuple(skin.diffuse_color[:3]);nail=mat('Hand • nail complexion',tuple(min(.8,x*1.05+.018) for x in c),.51)
   def nail_place(u,t,bone=bone,dn=dn,across=across,d=d):
    center=bone.head_local.lerp(bone.tail_local,.27+t*.58)
    width=(.0027 if d not in ('little','thumb') else .0022)*(.70+.30*sin(pi*t))
    return center+across*u*width,dn,center
   shell('Sculpted nail bed '+d+' finger '+side,nail_place,hit,'base','body',nail,nail,8,7,.00022,.00022)
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.get('hand_finish'):continue
  for v in o.data.vertices:
   assert 1<=len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.001,(o.name,v.index)
   assert all(o.vertex_groups[g.group].name in rig.data.bones for g in v.groups)
  print('HAND FITTED',o.name,len(o.data.vertices),flush=True)
 for tr,was in tracks:tr.mute=was
 rig.animation_data.action=None
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--')+1]))
if __name__=='__main__':main()
