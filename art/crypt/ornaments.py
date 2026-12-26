"""Original Blackglass stone relief vocabulary, fitted to the existing modules.
Called from refine_landmarks.py before the native gallery and exports are saved.
"""
import bpy,math
from mathutils import Vector
def ornament(root,parts,collection,key):
 stone=bpy.data.materials['stone_hi'];dark=bpy.data.materials['stone_mid'];bronze=bpy.data.materials['Court • worn dark bronze']
 base=bpy.data.materials['Stone'];black=bpy.data.materials['Blackiron']
 def mesh(name,vertices,faces,material,bevel=0):
  me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.update();me.materials.append(material)
  uv=me.uv_layers.new(name='Material grain')
  for poly in me.polygons:
   for li in poly.loop_indices:
    v=me.vertices[me.loops[li].vertex_index].co
    uv.data[li].uv=(v.x*.81+v.y*.48,v.z*.88+v.y*.62)
  ob=bpy.data.objects.new(name,me);collection.objects.link(ob);ob.parent=root;parts.append(ob)
  if bevel:
   m=ob.modifiers.new('Hand-finished arris','BEVEL');m.width=bevel;m.segments=2
  return ob
 def prism(name,path,normal,depth,material,bevel=.006):
  # Fitted sculpted relief with a genuinely raised or diamond-profile ridge.
  normal=Vector(normal).normalized();a=[Vector(p) for p in path];b=[v+normal*depth for v in a];n=len(a)
  faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  return mesh(name,[*a,*b],faces,material,bevel)
 def moulding(name,x,y,z,w,d,h,material,bevel=.018):
  v=[(x+u*w/2,y+v*d/2,z+a*h/2) for a in [-1,1] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  return mesh(name,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material,bevel)
 def ring(name,z,r,h,material,N=32,angle0=0,arc=2*math.pi):
  # Convex chased metallic/stone ridge, with actual beveled cross-section.
  vs=[];profile=[(-h/2,r*.94),(-h*.28,r),(h*.28,r),(h/2,r*.94)]
  for dz,rr in profile:
   for i in range(N):a=angle0+arc*i/(N if arc>=6.27 else N-1);vs.append((rr*math.cos(a),rr*math.sin(a),z+dz))
  faces=[]
  for j in range(3):
   for i in range(N if arc>=6.27 else N-1):
    k=(i+1)%N;faces.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
  return mesh(name,vs,faces,material)
 if key=='arch':
  # Pier moldings bridge the visible seam between the original voussoirs and
  # stacked jambs. Each carries the same pointed narrow leaf language as the
  # armor and sarcophagus, readable from both gameplay sides.
  for x in [-1.301,1.301]:
   moulding('Weathered pier foot',x,.04,.13,.61,.76,.25,dark,.027)
   moulding('Raised plinth ogee',x,.04,.285,.51,.69,.09,stone,.014)
   moulding('Lancet arch impost',x,.04,3.445,.57,.77,.195,dark,.023)
   moulding('Pier collar carved shoulder',x,.04,3.34,.48,.70,.08,stone,.012)
   for side in [-1,1]:
    yy=-.27 if side<0 else .352;N=(0,side,0)
    # Continuous shallow pilaster balancing stacked horizontal joints, not a
    # freestanding decoration or additional obstacle.
    p=[(x-.10,yy,.42),(x+.10,yy,.42),(x+.10,yy,2.85),(x,yy,3.14),(x-.10,yy,2.85)]
    prism('Narrow carved jamb panel',p,N,.045,dark,.008)
    p=[(x-.028,yy+side*.05,.66),(x+.028,yy+side*.05,.66),(x+.028,yy+side*.05,2.74),(x,yy+side*.05,2.96),(x-.028,yy+side*.05,2.74)]
    prism('Oxidized lancet fillet',p,N,.016,bronze,.005)
    for sig in [-1,1]:
     p=[(x,yy+side*.058,2.75),(x+sig*.085,yy+side*.045,2.61),(x+sig*.080,yy+side*.045,2.43),(x+sig*.035,yy+side*.055,2.55)]
     prism('Carved leaf at upper lancet',p,N,.016,stone,.006)
  for side in [-1,1]:
   y=side*.382;N=(0,side,0)
   p=[(-.12,y,5.07),(0,y,5.29),(.12,y,5.07),(.082,y,4.92),(0,y,4.84),(-.082,y,4.92)]
   prism('Crown keystone pointed medallion',p,N,.05,dark,.012)
   p=[(-.025,y+side*.055,4.94),(0,y+side*.055,5.15),(.025,y+side*.055,4.94),(0,y+side*.055,4.90)]
   prism('Tarnished keystone lance relief',p,N,.015,bronze,.005)
 if key in ('column','ruin'):
  # The original carved capital leaves are more pronounced and irregular;
  # they are no longer hidden inside the square cornice. Mouldings wrap the
  # clustered shafts to tie them together without creating floating pieces.
  for ob in list(parts):
   if 'Capital carved leaf' in ob.name:
    for v in ob.data.vertices:v.co.x*=1.20;v.co.y*=1.20
  ring('Timeworn shaft belt',.79,.48,.09,bronze)
  if key=='column':
   ring('Carved capital neck ring',3.78,.48,.10,bronze)
   ring('Recessed band under capital',3.84,.50,.05,dark)
  else:
   ring('Broken collar fragment',2.43,.46,.075,bronze,N=17,angle0=-.9,arc=3.4)
  for a in [0,math.pi/2,math.pi,math.pi*1.5]:
   # Substantial hand-cut relief on the old fluted shaft. Local coordinates
   # are radial + tangential, so both front and side camera views carry it.
   N=Vector((math.cos(a),math.sin(a),0));T=Vector((-math.sin(a),math.cos(a),0));R=.431
   def pos(u,z,r=R):return tuple(N*r+T*u+Vector((0,0,z)))
   top=3.57 if key=='column' else 2.35
   p=[pos(-.045,1.03),pos(.045,1.03),pos(.045,top-.17),pos(0,top),pos(-.045,top-.17)]
   prism('Incised central shaft lancet',p,N,.021,stone,.005)
   for sig in [-1,1]:
    p=[pos(0,top-.20,R+.021),pos(sig*.115,top-.36),pos(sig*.13,top-.52),pos(sig*.035,top-.42,R+.016)]
    prism('Relief acanthus fork',p,N,.025,bronze,.004)
 if key=='tomb':
  # Replace the crude round-bar memorial sword by an actual tapered
  # sculpted relief mounted to the same original lid.
  for ob in list(parts):
   if ob.name.startswith(('Tomb memorial sword','Memorial cross-guard')):
    parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
  z=.696
  bl=[(-.027,-.21,z),(.027,-.21,z),(.034,.44,z),(0,.65,z),(-.034,.44,z)]
  prism('Forged memorial blade bas-relief',bl,(0,0,1),.039,dark,.008)
  p=[(-.007,-.17,z+.039),(.007,-.17,z+.039),(.011,.42,z+.039),(0,.57,z+.039),(-.011,.42,z+.039)]
  prism('Sculpted raised blade ridge',p,(0,0,1),.010,stone,.003)
  p=[(-.175,-.24,z),(-.143,-.20,z),(-.041,-.25,z),(.041,-.25,z),(.143,-.20,z),(.175,-.24,z),(.135,-.30,z),(-.135,-.30,z)]
  prism('Chased bronze crossguard relief',p,(0,0,1),.052,bronze,.010)
  prism('Memorial carved grip',[(-.027,-.30,z),(.027,-.30,z),(.027,-.46,z),(-.027,-.46,z)],(0,0,1),.037,dark,.008)
  prism('Diamond-shaped sword pommel',[(0,-.445,z),(.052,-.49,z),(0,-.55,z),(-.052,-.49,z)],(0,0,1),.043,bronze,.006)
  # Original side panels receive raised gothic lancets with recessed center.
  for side in [-1,1]:
   x=side*.422
   for y in [-.50,0,.50]:
    p=[(x,y-.135,.24),(x,y+.135,.24),(x,y+.135,.41),(x,y,.53),(x,y-.135,.41)]
    prism('Five-sided sepulchral carving',p,(side,0,0),.022,stone,.006)
    x2=x+side*.023;p=[(x2,y-.090,.265),(x2,y+.09,.265),(x2,y+.09,.39),(x2,y,.475),(x2,y-.09,.39)]
    prism('Deep carved side panel',p,(side,0,0),.006,dark,.005)
    x3=x2+side*.008;p=[(x3,y,.285),(x3,y+.041,.35),(x3,y,.445),(x3,y-.041,.35)]
    prism('Oxidized bronze memorial escutcheon',p,(side,0,0),.010,bronze,.004)
 if key=='brazier':
  # Actual forged bowl with a recessed charcoal center and a thick chased
  # rim. The original forged pedestal, petal arms and swept flame remain.
  ring('Recessed bowl blackened inner rim',1.436,.326,.085,black)
  ring('Chased bronze outer bowl lip',1.465,.385,.068,bronze)
  N=28;vs=[(0,0,1.473)]+[(.333*math.cos(i*2*math.pi/N),.333*math.sin(i*2*math.pi/N),1.473) for i in range(N)]
  faces=[(0,1+i,1+(i+1)%N) for i in range(N)];mesh('Blackened solid charcoal inset',vs,faces,black)
  for i in range(8):
   a=i*math.pi/4;rad=Vector((math.cos(a),math.sin(a),0));t=Vector((-math.sin(a),math.cos(a),0))
   def pos(u,z,r):return tuple(rad*r+t*u+Vector((0,0,z)))
   p=[pos(-.045,1.4,.366),pos(.045,1.4,.366),pos(.07,1.26,.353),pos(0,1.19,.326),pos(-.07,1.26,.353)]
   prism('Forged bowl petal escutcheon',p,rad,.014,bronze,.003)
  # Shift emissive tones to a deep, colored outer flame with a pale core.
  for name,col,e in [('soul',(.025,.28,.38,1),(.018,.25,.32,1)),('soulWhite',(.30,.78,.72,1),(.23,.65,.55,1))]:
   bs=bpy.data.materials[name].node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col;bs.inputs['Emission Color'].default_value=e;bs.inputs['Emission Strength'].default_value=1.35
