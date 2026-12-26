"""Paint and sculpt the existing connected glove surface in anatomical
coordinates. Preserve all original skinning; no replacement hands."""
import os,sys,math,collections
from mathutils import Vector
sys.path.insert(0,os.path.dirname(__file__))
from core import *
DIGITS=('index','middle','ring','little','thumb')
def clamp(x,a,b):return min(b,max(a,x))
def groups(o,v):return {o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>.000001}
def segment(p,a,b):
 v=b-a;t=clamp((p-a).dot(v)/max(1e-10,v.length_squared),0,1);return a+v*t,t
def axes(side):
 wrist=rig.data.bones['hand.'+side].head_local.copy()
 k=[rig.data.bones[d+'.01.'+side].head_local.copy() for d in DIGITS[:4]]
 center=sum(k,Vector())/4;forward=center-wrist;forward.y=0
 L=forward.length;forward.normalize();cross=Vector((forward.z,0,-forward.x))
 return wrist,center,forward,cross,L
orig=bpy.data.materials['Oathbound • supple worn black glove']
leather=orig.copy();leather.name='Oathbound • hand-dyed charcoal glove, polished palms';leather.use_nodes=True
nt=leather.node_tree;bs=nt.nodes.get('Principled BSDF')
for q in list(bs.inputs['Base Color'].links):nt.links.remove(q)
color=nt.nodes.new('ShaderNodeVertexColor');color.layer_name='Pigment';color.label='Hand-painted grain, dorsal panels, wear and flexion'
nt.links.new(color.outputs['Color'],bs.inputs['Base Color'])
leather.diffuse_color=(.075,.048,.029,1)
bs.inputs['Metallic'].default_value=0
for q in list(bs.inputs['Metallic'].links):nt.links.remove(q)
# Preserve original packed normal and roughness maps, if present and
# exportable. The actual leather pigment is now separately hand-authored.
if not bs.inputs['Roughness'].is_linked:bs.inputs['Roughness'].default_value=.73
print('GLOVE MATERIAL',[(n.name,n.type,getattr(getattr(n,'image',None),'name',None)) for n in nt.nodes],flush=True)
def colmix(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
def paint(o,side):
 o.data.update();M=o.matrix_world.copy();inv=M.inverted();normalMat=M.to_3x3().inverted().transposed()
 w,c,forward,cross,L=axes(side);fingerBones={d:[rig.data.bones[d+'.0'+str(i)+'.'+side] for i in (1,2,3)] for d in DIGITS}
 pigment=o.data.color_attributes.get('Pigment') or o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');assert len(pigment.data)==len(o.data.vertices)
 palette={'dorsal':(.064,.055,.044),'palmar':(.092,.059,.033),'wear':(.178,.113,.063),'seam':(.039,.027,.019),'thread':(.148,.093,.055)}
 updates=[];colors=[];deltas=[]
 for v in o.data.vertices:
  p=M@v.co;n=(normalMat@v.normal).normalized();weights=groups(o,v)
  strength={d:sum(g for k,g in weights.items() if k.startswith(d+'.')) for d in DIGITS}
  digit=max(strength,key=strength.get);amount=strength[digit]
  dorsal=smooth((n.y+.20)/.8);palmar=smooth((-n.y+.15)/.85)
  tone=colmix(palette['palmar'],palette['dorsal'],dorsal)
  local=p-w;t=local.dot(forward)/max(.001,L);u=local.dot(cross)
  wear=.16;crease=0;welt=0;delta=0
  if amount>.18:
   bones=fingerBones[digit]
   close,bone,along=min(((segment(p,b.head_local,b.tail_local)[0],b,segment(p,b.head_local,b.tail_local)[1]) for b in bones),key=lambda a:(p-a[0]).length_squared)
   axis=(bone.tail_local-bone.head_local).normalized();radial=(p-close)
   if radial.length>.0001:radial.normalize()
   # Slim side seam follows actual digit rather than the global Z axis.
   across=axis.cross(Vector((0,-1,0))).normalized();seamness=max(0,abs(radial.dot(across)))
   welt=gauss(seamness,1,.095)*smooth(amount)*(.48+.5*gauss(along,.50,.37))
   joint=0
   for b in bones[1:]:
    # Narrow flexion groove measured in bone-space along each phalanx;
    # irregular spacing and tapered width avoid ring-striped fingers.
    dist=(p-b.head_local).dot((b.tail_local-b.head_local).normalized())
    around=gauss((p-b.head_local).length,0,.011)
    fold=gauss(dist,.0009+.0008*sin(radial.dot(across)*1.7),.00135)*around
    crease=max(crease,fold*palmar)
    joint=max(joint,around*max(.0,n.y))
    delta-=.00065*fold*palmar
    delta+=.00054*gauss(dist,.0031,.00165)*around*palmar
   wear+=.46*(.6*palmar+.40*dorsal)*gauss(along,.57,.36)*(.65 if bone==bones[0] else 1)
   wear+=.30*joint
   wear*=.85+.15*amount
  else:
   # Thumb mound and opposite palm heel polish naturally on a wrapped
   # weapon handle; pressure folds spread outward from these pads.
   tb=fingerBones['thumb'][0].head_local;thumb=gauss((p-Vector((tb.x,p.y,tb.z))).length,0,.020)
   heel=gauss(t,.34,.23)*gauss(u,-.014 if side=='L' else .014,.020)
   wear+=palmar*(.39*thumb+.27*heel+.18*gauss(t,.73,.19))
   # Actual curved creases following palm tension and the thumb fan.
   for center,slope in [(.67,.12),(.42,-.15),(.82,.06)]:
    d=t-center+slope*(u/.035)+.025*sin(u*91)
    g=gauss(d,0,.023)*palmar*gauss(u,0,.032)
    crease=max(crease,g);delta-=.00062*g
    delta+=.00037*gauss(d,.044,.024)*palmar*gauss(u,0,.032)
   # Dorsal seam is an inset contour from wrist to knuckles.
   welt=gauss(abs(u),.021+.006*gauss(t,.7,.2),.00175)*dorsal*gauss(t,.51,.35)
  tone=colmix(tone,palette['wear'],clamp(wear,.0,.78))
  tone=colmix(tone,palette['seam'],clamp(.57*crease+.46*welt,0,.75))
  # Finely broken, not noisy highlights, following the actual finger and
  # seam geometry. A barely raised waxed thread runs beside the welt.
  stitch=welt*max(0,sin(2*pi*(t*14+u*42+(.12 if side=='L' else .0))))**7
  tone=colmix(tone,palette['thread'],stitch*.70)
  delta+=.00030*welt+.00022*stitch
  grain=1.+.05*sin(p.x*725+p.z*321)*sin(p.y*648-p.x*412)
  tone=tuple(clamp(q*grain,.015,.25) for q in tone)
  colors.append((*tone,1));updates.append(inv@(p+n*clamp(delta,-.0015,.0014)));deltas.append(abs(delta))
 for v,p,c in zip(o.data.vertices,updates,colors):v.co=p;pigment.data[v.index].color=c
 o.data.color_attributes.active_color=pigment;o.data.materials[0]=leather;o.data.update()
 print('HAND PIGMENT',side,'count',len(colors),'bounds',[(min(q[i] for q in colors),max(q[i] for q in colors)) for i in range(3)],'geometry delta',max(deltas),flush=True)
def audit_grip():
 # Log rest-space socket and posed digit clearances in actual grip space.
 # This records what the existing motion does, rather than asserting that
 # apparent contact in a single camera angle is physically correct.
 rig.animation_data.action=None
 for p in rig.pose.bones:p.matrix_basis.identity()
 scene.frame_set(0);bpy.context.view_layer.update()
 for side in ('L','R'):
  b=rig.data.bones['weapon.'+side];print('GRIP SOCKET',side,tuple(b.head_local),tuple(b.tail_local),flush=True)
 for action_name,side in [('Idle • drawn weapon','R'),('Attack • crescent slash','R'),('Armory • shield riposte','R'),('Armory • staff cast','R'),('Armory • bow draw','L'),('Armory • greatsword cleave','R'),('Armory • glaive thrust','R')]:
  a=bpy.data.actions.get(action_name)
  if not a:continue
  rig.animation_data.action=a
  if hasattr(a,'slots') and len(a.slots):rig.animation_data.action_slot=a.slots[0]
  lo,hi=a.frame_range;scene.frame_set(round(lo+(hi-lo)*.48));bpy.context.view_layer.update()
  weapon=rig.pose.bones['weapon.'+side];inv=weapon.matrix.inverted()
  print('GRIP POSE',action_name,side,[(d,[(tuple(round(q,4) for q in inv@rig.pose.bones[d+'.0'+str(k)+'.'+side].head),tuple(round(q,4) for q in inv@rig.pose.bones[d+'.0'+str(k)+'.'+side].tail)) for k in (1,2,3)]) for d in DIGITS],flush=True)
if __name__=='__main__':
 tracks=[(q,q.mute) for q in rig.animation_data.nla_tracks]
 for q,_ in tracks:q.mute=True
 rest();scene.frame_set(0);bpy.context.view_layer.update()
 for side in ('L','R'):
  o=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Sculpted carpus, thenar and metacarpal fan '+side))
  paint(o,side)
 audit_grip()
 rig.animation_data.action=None;rest()
 for q,was in tracks:q.mute=was
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--')+1]),compress=True)
