"""Sovereign sculpture second finish: evolve the existing rigged boss.

Native landmarks, hand grips, old bind pose and animation channels remain
in place. Shape the actual porcelain skull, irregular crown branches,
rolled pauldrons, tapered funeral panels and forged blade. Paint the real
surface islands and keep the same source UV textures. Hand-authored
weathering paths follow the old material boundaries.
"""
import bpy,sys,math,json
from mathutils import Vector
from math import sin,cos,pi,exp
import numpy as np
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert rig.get('sovereign_finish_v1') and not rig.get('sovereign_sculpture_v2')
old=rig.animation_data.action
tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
parts=[o for o in rig.children_recursive if o.type=='MESH']
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
def clamp(x,a=0,b=1):return max(a,min(b,x))
def S(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def G(x,c,w):return exp(-((x-c)/w)**2)
def oval(x,z,cx,cz,wx,wz):return G(x,cx,wx)*G(z,cz,wz)
def seg(x,y,a,b):
 d=Vector((b[0]-a[0],b[1]-a[1]));p=Vector((x-a[0],y-a[1]))
 return (p-d*clamp(p.dot(d)/max(d.length_squared,1e-10))).length
def line(x,y,pts):return min(seg(x,y,a,b) for a,b in zip(pts,pts[1:]))
def worldpts(o):return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
def weight_signature(o):return tuple(tuple((g.group,g.weight) for g in v.groups) for v in o.data.vertices)
def materialsets(o):
 out=[set() for v in o.data.vertices]
 for p in o.data.polygons:
  m=o.data.materials[p.material_index].name.lower()
  for vi in p.vertices:out[vi].add(m)
 return out
def has(m,*words):return any(q in n for q in words for n in m)
# Original cold porcelain is given sculpted, dignified facial structure,
# not a human head replacement. Every old cut/gilt appliqué receives the
# same continuous facial transform and the horn pieces move coherently.
def mask(p):
 x,y,z=p;ax=abs(x);s=1 if x>=0 else -1
 f=(1-S(.080,.111,ax))*S(.008,.050,-y)*S(1.55,1.58,z)*(1-S(1.791,1.824,z))
 cheeks=oval(ax,z,.053,1.670,.027,.037)
 jaw=oval(ax,z,.040,1.602,.023,.036)
 bridge=oval(ax,z,0,1.684,.022,.045)
 orbit=oval(ax,z,.038,1.716,.027,.012)
 mouth=oval(ax,z,.015,1.617,.025,.011)
 dx=-s*.0060*jaw*f+s*.0042*cheeks*f
 dy=(-.0080*cheeks-.0085*bridge+.0044*orbit-.0041*mouth+.0035*oval(ax,z,.052,1.633,.017,.020))*f
 dz=.0036*jaw*f-.0040*oval(ax,z,0,1.581,.024,.012)*f
 # Existing original narrow crown antlers gain a root swell and swept,
 # asymmetrical, progressively opened curvature. All attached frost veins
 # follow the same curve, no independent floating line mesh.
 horn=S(.096,.146,ax)*S(1.728,1.838,z)
 u=S(1.74,2.017,z);sweep=sin(pi*u)**1.3
 dx+=s*(.017*sweep-.010*u*u+(s*.007*u))*horn
 dy+=(.030*u*u-.014*sweep+.006*s*u)*horn
 dz+=(.014*sweep-.012*s*u*u)*horn
 return Vector((x+dx,y+dy,z+dz))
def arm(p):
 x,y,z=p;ax=abs(x);s=1 if x>=0 else -1
 plate=S(.138,.200,ax)*S(1.405,1.478,z)
 # Irregular descending shell cusps, larger outer lip and lifted heel.
 u=S(.18,.39,ax);crest=sin(pi*u)**.85
 upper=G(z,1.595,.043);middle=G(z,1.543,.034);lower=G(z,1.493,.026)
 dx=s*(.014*upper+.009*middle-.004*lower)*u*plate
 dy=(-.019*crest*upper-.013*sin(pi*u)**2*middle-.008*lower*crest)*S(.025,.095,-y)*plate
 dz=(.023*upper*u+.008*middle*u-.010*lower*(1-u)+.004*s*crest)*plate
 return Vector((x+dx,y+dy,z+dz))
def cloth(p):
 x,y,z=p;ax=abs(x);s=1 if x>=0 else -1
 u=clamp((1.10-z)/1.04)
 # Curved thread direction follows the actual two separate front panels;
 # asymmetrical longer tension fold and shorter broken folds.
 inner=.030+.215*u**1.22;outer=.168+.235*u**.68
 t=clamp((ax-inner)/max(.06,outer-inner));front=S(.025,.068,-y)*S(.04,.11,ax)*S(.02,.16,u)
 # Deep, uneven front folds beneath the belt; edge and lower tails differ.
 ridge=G(t,.23+.09*u,.105)-.68*G(t,.48-.10*u,.13)+.74*G(t,.77+.045*sin(u*6+s),.105)
 dy=-.019*ridge*front*sin(pi*min(1,u*.87))+.008*G(t,.57,.21)*G(u,.70,.29)*front
 # Layered inner and outer panels weather differently; original hem is
 # retained, but its fabric silhouette droops organically at the tips.
 dx=s*(.009*sin(t*pi*1.7+s*.27)*sin(pi*u))*front
 dz=(.010*sin(t*7.4+s*.8)-.007*G(t,.65,.20))*S(.67,.96,u)*front
 back=S(.047,.105,y)*S(.025,.18,u)
 fold=(G(ax/(.19+.19*u),.23,.11)-G(ax/(.19+.19*u),.45,.12)+.74*G(ax/(.19+.19*u),.80,.14))
 dy+=.013*fold*back*sin(pi*u)*(.85+.15*s)
 dz+=.007*sin(ax*17+.5*s)*S(.65,.96,u)*back
 return Vector((x+dx,y+dy,z+dz))
def chest(p):
 x,y,z=p;ax=abs(x);s=1 if x>=0 else -1
 f=S(.08,.15,-y)*S(1.15,1.28,z)*(1-S(1.492,1.56,z))
 # The existing layered rib carapace has a more raised anatomical central
 # ridge and splayed lateral ribs, rather than repeated puffy plates.
 rib=G(z,1.390-.20*ax,.060)+.62*G(z,1.300-.20*ax,.042)
 dx=s*.010*G(ax,.14,.052)*f
 dy=-.014*G(ax,.080,.075)*rib*f
 dz=.008*G(ax,.14,.06)*G(z,1.38,.065)*f
 return Vector((x+dx,y+dy,z+dz))
def weapon(p):
 x,y,z=p
 # The old two-handed relic blade retains its full silhouette, old hilt,
 # root and grip. Curve its outer profile and deepen the actual steel
 # bevel with a fuller from the original blade's upper section.
 u=S(1.035,2.035,z);w=S(1.07,1.22,z)*(1-S(1.95,2.04,z))
 spine=-.425+.018*u+.085*u*u
 t=x-spine
 dx=.018*sin(pi*u)*S(1.08,1.28,z)
 dy=-.010*G(t,0,.045)*S(.018,.044,-y)*w
 return Vector((x+dx,y+dy,z))
forms={'mask':mask,'arms.L':arm,'arms.R':arm,'chest':chest,'body':cloth,'weapon':weapon}
count=0;shifts={};weights={};topologies={};ranges={}
for o in parts:
 slot=o['equip_slot'];inv=o.matrix_world.inverted();V=worldpts(o);weights[o.name]=weight_signature(o)
 topologies[o.name]=(len(o.data.vertices),len(o.data.polygons));ranges[o.name]=[V.min(axis=0).tolist(),V.max(axis=0).tolist()]
 msets=materialsets(o);delta=[]
 for v,p,m in zip(o.data.vertices,V,msets):
  # Only fabric patches of the mixed main body, plus existing weighted
  # appliqués, are altered. Black cuirass and hands stay untouched.
  allowed=slot!='body' or o.get('surface_fitted_relic') or has(m,'gravecloth','icecloth','textile','brass','silver')
  q=forms[slot](p) if allowed else Vector(p)
  delta.append((q-Vector(p)).length)
  v.co=inv@q
 o.data.update();assert weight_signature(o)==weights[o.name]
 shifts[o.name]=max(delta,default=0);count+=sum(d>1e-6 for d in delta)
 # The original fitted relief objects have their own uniform materials;
 # the main sculpt's existing corner pigment is revised on its own UVs.
 ca=o.data.color_attributes.get('Color')
 if ca is None or ca.domain!='CORNER' or o.get('surface_fitted_relic'):continue
 for p in o.data.polygons:
  mat=o.data.materials[p.material_index].name.lower()
  for li in p.loop_indices:
   vi=o.data.loops[li].vertex_index;x,y,z=V[vi];ax=abs(x);s=1 if x>=0 else -1
   c=np.array(ca.data[li].color);f=1.;t=np.ones(3)
   if 'porcelain' in mat:
    # Hand-placed old crack networks, faint oxide/cold ash at the edge,
    # and cheeks with warmer center light. Each line is individually drawn.
    if y<-.025:
     paths=[[(.076,1.744),(.056,1.719),(.062,1.693),(.043,1.672),(.051,1.649)],
            [(-.066,1.704),(-.048,1.686),(-.054,1.658),(-.035,1.641),(-.041,1.609)],
            [(.008,1.797),(-.008,1.776),(.006,1.755),(-.005,1.742)]]
     cut=max(G(line(x,z,q),0,.0022) for q in paths)*S(.026,.055,-y)
     warm=oval(ax,z,.037,1.665,.038,.051)
     jaw=oval(ax,z,.041,1.604,.027,.022)
     orbits=oval(ax,z,.039,1.720,.027,.013)
     f=(.93+.07*warm-.20*orbits-.10*jaw)*(1-.40*cut)
     t=np.array((1.04,1.02,.96))*(1-.12*cut)
   elif 'gravecloth' in mat:
    u=clamp((1.09-z)/1.03);inner=.030+.215*u**1.22;outer=.168+.235*u**.68;t0=clamp((ax-inner)/max(.06,outer-inner))
    # A broad funerary indigo border, pale worn center and muted ochre
    # brocade. The fabric remains parchment at the lit ridges.
    edge=max(G(t0,.10,.105),G(t0,.90,.10))
    fold=G(t0,.47-.1*u,.14);hem=S(.62,.99,u)
    brocade=G(t0,.18,.028)+G(t0,.82,.028)
    f=(.97-.15*fold-.24*hem)*(1-.42*edge)+.05*brocade
    t=np.array((1.04,1.01,.93))*(1-edge)+np.array((.50,.64,.83))*edge
   elif 'icecloth' in mat and slot=='body':
    f=.85+.15*G(ax,.24,.08)-.18*S(.65,.95,1-z);t=np.array((.66,.80,1.06))
   elif 'textile' in mat:
    u=clamp((1.49-z)/1.42);f=.90+.10*sin(ax*19+u*4)**2-.20*S(.78,.99,u)
    t=np.array((1.12,.76,.89))
   elif 'blackiron' in mat:
    if slot=='weapon' and z>1.07:
     u=S(1.07,2.03,z);spine=-.425+.018*u+.085*u*u
     f=.72+.28*G(x,spine,.05);t=np.array((.76,.92,1.15))
    elif slot.startswith('arms') and z>1.43:
     f=.87+.18*G(z,1.568,.085);t=np.array((.80,.93,1.08))
    elif slot=='chest':
     f=.91+.12*G(ax,.10,.055);t=np.array((.83,.95,1.09))
   elif 'silver' in mat and slot=='weapon' and z>1.10:
    # A silver bevel should read as old sharpened steel, not a flat
    # chalk-white stripe. Keep a narrow highlight on the end.
    f=.58+.20*S(1.52,2.03,z);t=np.array((.85,.96,1.14))
   elif 'phalanx' in mat:
    f=.82+.18*G(z,.94,.045);t=np.array((1.03,.98,.90))
   c[:3]=np.clip(c[:3]*f*t,.001,1);ca.data[li].color=c
 o.data.color_attributes.active_color=ca
# Ensure the source still owns the precise original bind skeleton,
# attachments, material islands, UV layers and all three actions.
assert all(topologies[o.name]==(len(o.data.vertices),len(o.data.polygons)) for o in parts)
assert all(weights[o.name]==weight_signature(o) for o in parts)
assert max(shifts.values())<.055 and count>10000,(shifts,count)
assert len(rest)==len(rig.data.bones) and max(abs(b.matrix_local[i][j]-rest[b.name][i][j]) for b in rig.data.bones for i in range(4) for j in range(4))==0
clips=[a for a in bpy.data.actions if a.name.startswith('Regent • ')];assert len(clips)==3
audit={'meshes':len(parts),'deformedVertices':count,'maxRestShift':max(shifts.values()),'shifts':shifts,'boneCount':len(rest),'boneRestDrift':0,'topologyUnchanged':True,'weightsUnchanged':True,'clips':{}}
for a in clips:
 rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 signatures=[]
 for f in np.linspace(*a.frame_range,7):
  scene.frame_set(round(float(f)));dg=bpy.context.evaluated_depsgraph_get()
  for o in parts:
   ev=o.evaluated_get(dg);m=ev.to_mesh()
   assert len(m.vertices)==len(o.data.vertices)
   V=np.array([tuple(ev.matrix_world@v.co) for v in m.vertices]);assert np.isfinite(V).all()
   signatures.append((o.name,float(V[:,2].min()),float(V[:,2].max())))
   ev.to_mesh_clear()
 audit['clips'][a.name]={'frames':7,'samples':len(signatures)}
rig.animation_data.action=old
if old and getattr(old,'slots',None):rig.animation_data.action_slot=old.slots[0]
for t,m in tracks:t.mute=m
scene.frame_set(0);bpy.context.view_layer.update()
rig['sovereign_sculpture_v2']=True
scene['sovereign_sculpture']='Hand-shaped original porcelain facial planes and old fracture paths; coherent curved diadem, layered shoulders, original folds and fitted metalwork; original joints and clips.'
print('SOVEREIGN SCULPTURE AUDIT',json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
