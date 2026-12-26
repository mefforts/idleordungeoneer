"""Anatomically authored Sepulchral Court creature tools.

The original game sculpt toolkit supplies rigging and curved volumes. This
module adds connected carved bone imports, closed cloth panels and ragged
drape topology, genuine mask openings, articulated digits and wing membranes.
"""
import bpy,bmesh,math,random,sys,os
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt,exp
here=Path(__file__).resolve().parent
overgrowth=here.parent.parent/'overgrowth'
crypt=here.parent.parent/'crypt'
sys.path.insert(0,str(overgrowth));sys.path.insert(0,str(crypt))
import sculpt_kit as sk
import skull_sculpt as skull
from sculpt_kit import clamp,smooth,gauss,mix,grade,col,srgb,cat,sample,mesh,loft,path,ellipsoid,leaf,pose,anim,mixbone
sk.TEXDIR=str(here.parent/'materials')
BONE=lambda:sk.material('Sepulchral • ancient ivory',.82,.01,texture='bone')
CLOTH=lambda:sk.material('Sepulchral • funerary woven shroud',.93,texture='cloth')
SCALES=lambda:sk.material('Sepulchral • moth dust scales',.85,texture='scales')
CHITIN=lambda:sk.material('Sepulchral • dark arthropod chitin',.66,.055,texture='chitin')
BRONZE=lambda:sk.material('Sepulchral • hand burnished bronze',.48,.67)
VOID=lambda:sk.material('Sepulchral • occluded hollows',.94)
EYE=lambda:sk.material('Sepulchral • lustrous eye',.21,.08)
GLOW=lambda:sk.material('Sepulchral • small soul light',.29,.0,emission=.47)
IVORY='#c8b8a2';DARK_BONE='#827562';LIGHT_BONE='#ded1b9'
def activate(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def bone_segment(name,A,B,r,group,pigment=IVORY,bow=.0,shape='long',steps=20,N=14):
 # Variable diaphysis, flared epiphyses, actual head/neck differences.
 a,b=Vector(A),Vector(B);d=b-a;u=d.cross(Vector((0,1,0))).normalized()
 if u.length<.01:u=d.cross(Vector((1,0,0))).normalized()
 pts=[a+d*t+u*(bow*sin(t*pi)) for t in [0,.09,.20,.43,.69,.88,1]]
 if shape=='finger':wr=[.71,1.0,.76,.49,.58,.76,.33];dr=[.65,.88,.67,.49,.56,.70,.26]
 elif shape=='rib':wr=[.80,.95,.78,.68,.60,.55,.23];dr=[.74,.90,.68,.55,.50,.39,.22]
 else:wr=[.73,1.19,.90,.57,.64,1.06,.68];dr=[.72,1.05,.80,.57,.56,.96,.65]
 return path(name,[tuple(p) for p in pts],[r*x for x in wr],[r*x for x in dr],BONE(),pigment,group,steps=steps,n=N,relief=.11)
def knuckle(name,p,r,group,color=IVORY):
 return ellipsoid(name,p,(r*.92,r*.81,r*1.09),BONE(),color,group,n=22,m=12,paint=lambda v,a,t,g:grade(color,.84+.12*cos(a*3)**2+.14*(1-t)))
def tendon(name,A,B,r,group,pigment='#4b4044'):
 a,b=Vector(A),Vector(B);p=a.lerp(b,.46)+Vector((0,-r*.7,0))
 return path(name,[a,p,b],[r*.75,r,r*.37],[r*.45,r*.59,r*.30],CHITIN(),pigment,group,steps=11,n=10,relief=.10)
def bind_native(ob,bone,transform,mat=None):
 # The prior authored native skull is carved with genuine orbits, nasal
 # apertures and mandible. Scale its geometry and bind to the new anatomy,
 # retaining its original asymmetrical bone surfaces and tooth shapes.
 ob.data.transform(transform);ob.parent=sk.RIG
 if mat:
  ob.data.materials.clear();ob.data.materials.append(mat)
  if not ob.data.color_attributes.get('Pigment'):
   ca=ob.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
   for q in ca.data:q.color=(*srgb(LIGHT_BONE),1)
  ob.data.color_attributes.active_color=ob.data.color_attributes['Pigment']
  if not ob.data.uv_layers:
   uv=ob.data.uv_layers.new(name='UVMap')
   for p in ob.data.polygons:
    for li in p.loop_indices:
     v=ob.data.vertices[ob.data.loops[li].vertex_index].co;uv.data[li].uv=(v.x*2.5+v.y*.9,v.z*2)
 vg=ob.vertex_groups.new(name=sk.PREFIX+'_'+bone);vg.add(list(range(len(ob.data.vertices))),1.0,'REPLACE')
 md=ob.modifiers.new('Weighted creature skeleton','ARMATURE');md.object=sk.RIG;md.use_deform_preserve_volume=True;sk.PARTS.append(ob)
 return ob
def anatomical_skull(center,scale,head='head',jaw='jaw',tilt=0):
 parts=skull.skull(sk.COL);T=Matrix.Translation(Vector(center))@Matrix.Rotation(tilt,4,'X')@Matrix.Diagonal((scale,scale,scale,1))@Matrix.Translation(Vector((0,0,-.51)))
 for j,o in enumerate(parts):
  group=jaw if j==2 or o.name.startswith('Lower') else head
  bind_native(o,group,T,BONE());o['detail_face']=True
 return parts
def thick_surface(ob,thickness):
 # Bake solidify before the armature so thickness and frayed edge take
 # the existing skin weights; native mesh remains a real thick surface.
 activate(ob);m=ob.modifiers.new('Actual cloth edge and reverse surface','SOLIDIFY');m.thickness=thickness;m.offset=0;m.use_even_offset=False
 bpy.ops.object.modifier_move_up(modifier=m.name);bpy.ops.object.modifier_apply(modifier=m.name)
 return ob
def drape(name,sections,bones,pigment,seed=0,widthSteps=18,lengthSteps=30,holes=True):
 # Hand-authored sewn panels: sections are world centers, half-width,
 # normal bulge and roll. Cross section forms folds in the actual cloth.
 # This is weighted geometry, not animated UVs or cutout sprites.
 vs=[];fs=[];cs=[];uv=[];weights=[];pts=[Vector(s[:3]) for s in sections]
 widths=[s[3] for s in sections];bell=[s[4] for s in sections];tws=[s[5] if len(s)>5 else 0 for s in sections]
 for i in range(lengthSteps+1):
  t=i/lengthSteps;center=cat(pts,t);tangent=(cat(pts,min(1,t+.008))-cat(pts,max(0,t-.008))).normalized()
  normal=Vector((0,-1,0));normal=(normal-tangent*normal.dot(tangent)).normalized()
  if normal.length<.01:normal=Vector((0,0,1))
  side=tangent.cross(normal).normalized();angle=cat(tws,t);side=side*cos(angle)+normal*sin(angle);normal=side.cross(tangent).normalized()
  for j in range(widthSteps+1):
   u=j/widthSteps;v=2*u-1;w=max(.001,cat(widths,t))
   fold=cat(bell,t)*(.74*sin(u*4*pi+t*2.1+seed*.31)+.26*sin(u*9*pi-t*3.7))
   edge=(.014+.038*t)*sin(u*6*pi+seed)
   q=center+side*(w*v)+normal*(fold+edge*abs(v)**3)
   # Frayed edge develops deeper asymmetric scallops.
   if t>.83:q-=tangent*(.07*t*t*(.50+.50*sin(j*.72+seed))*smooth((t-.83)/.17))
   vs.append(tuple(q));uv.append((u,t));c=grade(pigment, .91+.18*sin(u*4*pi+t*2.1+seed*.31)-.13*abs(v)**5+.07*sin(t*15+u*4))
   cs.append(c)
   h=t*(len(bones)-1);k=min(len(bones)-2,max(0,int(h))) if len(bones)>1 else 0
   weights.append(mixbone(bones[k],bones[k+1],h-k) if len(bones)>1 else {bones[0]:1})
 for i in range(lengthSteps):
  for j in range(widthSteps):
   t=(i+.5)/lengthSteps;u=(j+.5)/widthSteps
   tear=(holes and t>.57 and ((abs(u-.20-.035*sin(t*20+seed))<.045 and .68<t<.81) or (abs(u-.69)<.028 and t>.82) or (abs(u-.43)<.035 and t>.94)))
   if not tear:
    a=i*(widthSteps+1)+j;fs.append((a,a+1,a+widthSteps+2,a+widthSteps+1))
 ob=mesh(name,vs,fs,CLOTH(),weights,cs,uv,closed=False);return thick_surface(ob,.005)
def hood(name,sections,group,pigment,seed=0,steps=35,n=55):
 # 3D open garment around mask or spirit head. Each profile gives z,
 # center x/y, radius, width of the opening at the front, and folds.
 zs=[s[0] for s in sections];fields=list(zip(*[s[1:] for s in sections]));vs=[];fs=[];cs=[];uv=[]
 for i in range(steps+1):
  t=i/steps;z=zs[0]+(zs[-1]-zs[0])*t;cx,cy,rx,ry,opening,fold=[sample(zs,q,z) for q in fields]
  for j in range(n+1):
   u=j/n;a=-pi/2+opening+(2*pi-2*opening)*u
   g=fold*(.67*sin(a*7+t*5+seed*.8)+.30*sin(a*13-t*6)+.18*sin(a*19+t*11))
   x=cx+(rx+g)*cos(a);y=cy+(ry+g)*sin(a);zz=z+.021*sin(a*5+t*6)*(1-t)
   vs.append((x,y,zz));uv.append((u,t));cs.append(grade(pigment,.91+.13*sin(a*7+t*5+seed*.8)+.07*sin(a*13-t*6)+.12*abs(2*u-1)**5))
 for i in range(steps):
  for j in range(n):
   t=(i+.5)/steps;u=(j+.5)/n
   if seed and t<.4 and (.13<u<.17 and .10<t<.24 or .81<u<.84 and .16<t<.35):continue
   a=i*(n+1)+j;fs.append((a,a+1,a+n+2,a+n+1))
 ob=mesh(name,vs,fs,CLOTH(),group,cs,uv,closed=False);thick_surface(ob,.007)
 # Physically rolled edges at both sides of the opening.
 for k in [0,n]:
  pts=[vs[i*(n+1)+k] for i in range(0,steps+1,5)]
  if (steps%5)!=0:pts.append(vs[steps*(n+1)+k])
  path(name+' fitted rolled edge',pts,[.010]*len(pts),[.007]*len(pts),CLOTH(),grade(pigment,1.23),group,steps=24,n=8,relief=.12)
 return ob
def mask(name,center,profile,eyeCenter,eyeAxes,group='head',pigment=LIGHT_BONE,beak=.02):
 # Carved mask as a continuous front shell, actual eye apertures with
 # individually sloped upper/lower rims. Nonrectangular authored profile.
 cx,cy,cz=center;zs=[p[0] for p in profile];fields=list(zip(*[p[1:] for p in profile]));n=58;m=54;vs=[];fs=[];cs=[];uv=[]
 ex,ez=eyeCenter;ew,eh=eyeAxes
 def surface(x,z):
  t=(z-zs[0])/(zs[-1]-zs[0]);w,depth=[sample(zs,f,z) for f in fields];u=x/max(.001,w)
  ridge=beak*exp(-(x/.036)**2)*(1-.65*t)
  y=cy-depth*(1-.66*u*u)-ridge-.015*exp(-((abs(x)-ex)/.07)**2-((z-ez-.09)/.05)**2)
  return (cx+x,y,cz+z)
 for i in range(m+1):
  z=zs[0]+(zs[-1]-zs[0])*i/m;w,dep=[sample(zs,f,z) for f in fields]
  for j in range(n+1):
   u=2*j/n-1;x=u*w;q=surface(x,z);vs.append(q);uv.append((j/n,i/m));e=exp(-((abs(x)-ex)/(ew*1.20))**2-((z-ez)/(eh*1.24))**2)
   cs.append(grade(pigment,.98+.12*abs(u)**2-.20*e+.08*sin(i*.31+j*.19)))
 for i in range(m):
  z=zs[0]+(zs[-1]-zs[0])*(i+.5)/m;w=sample(zs,fields[0],z)
  for j in range(n):
   x=(2*(j+.5)/n-1)*w
   if ((abs(x)-ex)/ew)**2+((z-ez-.16*(abs(x)-ex))/eh)**2<1:continue
   a=i*(n+1)+j;fs.append((a,a+1,a+n+2,a+n+1))
 ob=mesh(name,vs,fs,BONE(),group,cs,uv,closed=False);thick_surface(ob,.013);ob['detail_face']=True
 for s in [-1,1]:
  pts=[]
  for i in range(29):
   a=2*pi*i/28;px=s*(ex+ew*1.018*cos(a));pz=ez+eh*1.025*sin(a)+.16*(abs(px)-ex)
   x,y,z=surface(px,pz);pts.append((x,y-.008,z))
  q=path(name+' sculpted eyelid rim',pts,[.012]*len(pts),[.009]*len(pts),BONE(),pigment,group,steps=36,n=9,relief=.06);q['detail_face']=True
 return ob
def spirit_eye(x,y,z,w,h,group,light='#9ddfcf',pupil=False):
 q=ellipsoid('Deep warm-black actual orbital recess',(x,y+.007,z),(w*1.15,.038,h*1.13),VOID(),'#100e1c',group,30,18);q['detail_face']=True
 q=ellipsoid('Sculpted luminous pupil',(x,y-.023,z),(w*.61,.019,h*.69),GLOW(),light,group,28,16);q['detail_face']=True
 if pupil:ellipsoid('Deep central eye pupil',(x,y-.043,z),(w*.19,.008,h*.52),EYE(),'#141624',group,22,12)
 q=ellipsoid('Tiny eye reflection',(x-w*.20,y-.045,z+h*.28),(w*.12,.006,h*.12),GLOW(),'#fff0dc',group,16,10);q['detail_face']=True
def ring_trim(name,center,r,group,base='#b69868',axis=(0,1,0),thick=.012):
 p=Vector(center);n=Vector(axis).normalized();u=n.cross(Vector((0,0,1)))
 if u.length<.01:u=n.cross(Vector((0,1,0)))
 u.normalize();v=n.cross(u);pts=[p+r*(u*cos(2*pi*k/30)+v*sin(2*pi*k/30)) for k in range(31)]
 return path(name,pts,[thick]*31,[thick*.74]*31,BRONZE(),base,group,steps=35,n=8,relief=.10)
def hand_bones(bones,k,wrist,side,sz=.10,parent='fore'):
 # Side-specific crooked resting fingers of different lengths, four
 # individually articulated metacarpals plus a thumb.
 p=Vector(wrist);sgn=side;hand=p+Vector((sgn*.055*sz/.1,-.030*sz/.1,-.062*sz/.1))
 bones['hand'+k]=(tuple(p),tuple(hand),parent+k)
 fingers=[]
 for i in range(4):
  l=[.085,.112,.106,.083][i]*sz/.10
  base=hand+Vector((sgn*(i-1.5)*.020*sz/.1,-.012*sin(i)*sz/.1,-.012*sz/.1))
  mid=base+Vector((sgn*.015,-.020*sz/.1,-l*.56));tip=mid+Vector((-sgn*.018,-.026*sz/.1,-l*.44))
  j='digit'+k+str(i);bones[j]=(tuple(base),tuple(mid),'hand'+k);bones[j+'tip']=(tuple(mid),tuple(tip),j);fingers.append((j,base,mid,tip))
 base=hand+Vector((-sgn*.044*sz/.1,-.018*sz/.1,.025*sz/.1));mid=base+Vector((-sgn*.045*sz/.1,-.025*sz/.1,-.025*sz/.1));tip=mid+Vector((sgn*.022*sz/.1,-.030*sz/.1,-.034*sz/.1));j='thumb'+k;bones[j]=(tuple(base),tuple(mid),'hand'+k);bones[j+'tip']=(tuple(mid),tuple(tip),j);fingers.append((j,base,mid,tip))
 return hand,fingers
def build_hand(k,wrist,hand,fingers,sz=.10):
 wrist=Vector(wrist)
 for i,(j,a,b,c) in enumerate(fingers):
  bone_segment('Long carved metacarpal '+j,wrist.lerp(hand,.16),a,.010*sz/.1,'hand'+k,DARK_BONE,.002,steps=11,N=10)
  knuckle('Bony digit knuckle '+j,a,.013*sz/.1,j)
  bone_segment('Proximal finger phalanx '+j,a,b,.0095*sz/.1,j,IVORY,.001,shape='finger',steps=11,N=9)
  bone_segment('Curved distal finger phalanx '+j,b,c,.0075*sz/.1,j+'tip',LIGHT_BONE,.001,shape='finger',steps=10,N=9)
  knuckle('Middle finger articulation '+j,b,.0093*sz/.1,j+'tip',IVORY)
 tendon('Dorsal surviving wrist tendon '+k,wrist,hand,.019*sz/.1,'hand'+k)
def tracks(rig,idle,travel,attack):
 for name,fn,frames in [('idle',idle,[0,10,20,30,40,50,60]),('travel',travel,[0,4,8,12,16,20,24,28,32]),('attack',attack,[0,4,8,12,16,20,25,30])]:anim(rig,name,frames,fn)
