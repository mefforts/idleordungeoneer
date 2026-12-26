"""Re-sculpt the existing Blackglass gravestones into weathered mourning reliefs.
The original plinth, lancet silhouettes, placement and collision bounds remain.
A closed sculpted face, hood and connected cloth folds replace flat bronze swords."""
import bpy,bmesh,sys,math,os
from mathutils import Vector,Matrix
from math import exp,sin,cos,pi
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mortuary_finish import adapter,shell,bounds,G,sm
def ellipse(cx,cz,rx,rz,n=24):
 return [(cx+rx*sin(2*pi*i/n),cz+rz*cos(2*pi*i/n)) for i in range(n)]
def shape(f):
 # Carved body relief: a bell-shaped mourning mantle. Narrow shoulders
 # open under a heavy hood; angular asymmetrical fabric channels are not decals.
 robe=[(-.125,.535),(-.139,.65),(-.116,.81),(-.075,.902),(0,.945),(.083,.902),(.121,.814),(.140,.667),(.127,.535),(.055,.515),(-.046,.515)]
 def rp(x,z,back,h):return (x,-.181 if back else -.184-h,z)
 def cloth(r,x,z,t):
  fz=max(0,min(1,(.91-z)/.39));flow=x+.045*fz*fz
  folds=.012*G(flow,-.076,.017)+.015*G(flow,.025,.019)+.010*G(flow,.092,.015)-.006*G(flow,-.035,.014)
  return .008+(1-r**1.3)*(.034+folds)
 shell(f,'Mourning mantle • connected carved cloth',robe,(0,.72),cloth,rp,'stone','recess',4,9)
 # Hood is a closed, tapered shape with an inset socket. The broad corrugated
 # lateral drapery meets the same robe at its shoulder seams.
 hood=[(-.145,.784),(-.136,.968),(-.101,1.084),(-.055,1.144),(0,1.172),(.058,1.143),(.109,1.078),(.139,.969),(.142,.806),(.088,.744),(0,.726),(-.086,.755)]
 def hooddepth(r,x,z,t):
  rim=exp(-((abs(x)-(.080+.019*G(z,1.05,.12)))/.025)**2)
  fold=.015*G(x,-.111,.019)*G(z,.92,.18)+.012*G(x,.109,.016)*G(z,.942,.18)
  crown=.025*G(z,1.108,.045)*G(x,0,.07)
  return .009+.035*(1-r**.9)+rim*.026+fold+crown-.019*G(x,0,.065)*G(z,.98,.15)
 shell(f,'Mourning hood • heavy carved folds',hood,(0,.95),hooddepth,rp,'stone','recess',4,10)
 # A single closed face mesh, deliberately sculpted with craniofacial
 # depth: brow arch, paired shallow eye sockets, bridge, cheekbones,
 # philtrum, lips, tapering lower jaw and chin. The downcast closed eyes
 # are carved lines sitting on the underlying anatomical surface.
 face=[(-.052,.844),(-.078,.883),(-.091,.942),(-.087,1.014),(-.068,1.057),(-.035,1.076),(0,1.079),(.039,1.073),(.071,1.050),(.088,1.007),(.085,.950),(.071,.890),(.041,.847),(0,.833)]
 def faceheight(r,x,z,t):
  edge=max(0,1-r**2);b=.020*edge
  eyes=-.013*G(abs(x),.042,.024)*G(z,.990,.019)
  brows=.012*G(abs(x),.040,.025)*G(z,1.024,.013)
  cheeks=.015*G(abs(x),.058,.024)*G(z,.951,.026)
  bridge=.026*G(x,0,.016)*G(z,.985,.044)
  tip=.026*G(x,0,.021)*G(z,.951,.017)
  muzzle=.007*G(x,0,.031)*G(z,.916,.020)
  lips=.005*G(x,0,.028)*(G(z,.907,.007)+G(z,.896,.007))
  chin=.012*G(x,0,.033)*G(z,.861,.017)
  return .016+b+edge*(eyes+brows+cheeks+bridge+tip+muzzle+lips+chin)
 def fp(x,z,back,h):return (x,-.205 if back else -.216-h,z)
 shell(f,'Mourner • continuous sculpted craniofacial relief',face,(0,.963),faceheight,fp,'edge','stone',5,15)
 # Short anatomically traced closed eyes have sharp inner and outer corners.
 for s in (-1,1):
  f.sweep('Mourner • carved downcast eyelid',[(s*.017,-.246,.990),(s*.034,-.245,.984),(s*.052,-.245,.982),(s*.074,-.236,.990)],[.0015,.0022,.0020,.0011],'recess',7)
  f.sweep('Hood • worn stone hem',[(s*.061,-.253,1.061),(s*.088,-.251,1.014),(s*.095,-.247,.946),(s*.078,-.238,.879),(s*.052,-.224,.824)],[.006,.007,.007,.006,.004],'edge',8)
 f.sweep('Mourner • restrained mouth crease',[(-.027,-.244,.903),(0,-.247,.901),(.027,-.244,.903)],[.0013,.0018,.0013],'recess',7)
 # Two original cut stems with pointed leaves. Thin bronze shapes imply
 # individual hand-laid memorial offerings without copying the soul moth.
 for s in (-1,1):
  f.sweep('Mortuary • eroded bronze cypress sprig',[(s*.12,-.204,.556),(s*.15,-.203,.662),(s*.152,-.201,.753),(s*.137,-.201,.805)],[.007,.005,.004,.0023],'old',8)
  for k in range(3):
   z=.600+k*.066;x=s*(.131+k*.005)
   leaf=[(x,z),(x-s*.034,z+.023),(x-s*.045,z+.051),(x-s*.014,z+.041)]
   shell(f,'Mortuary • surviving pointed leaf',leaf,(x-s*.017,z+.025),lambda r,x,z,t:.003+.008*(1-r),lambda x,z,b,d:(x,-.193 if b else -.204-d,z),'gold','old',2,3)
 # Distinct votive epitaph, non-linguistic original carved glyph forms.
 for j in range(3):
  x=(j-1)*.061;z=.465
  pts=[(x-.018,-.199,z+.012),(x,-.204,z+.032),(x+.018,-.199,z+.012),(x,-.204,z-.010),(x-.018,-.199,z+.012)]
  f.sweep('Mortuary • carved oath glyph',pts,[.003,.004,.003,.003,.003],'old',7)
# The source marker's raw face box: [-.173,.173], [-.171,-.138],
# [.42,1.225]. Recover the true per-instance transform from those vertices
# even though the existing gallery normalized each module's origin.
def marker_transform(o,angle,scale):
 A=Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4);I=A.inverted()
 p=[I@o.matrix_local@v.co for v in o.data.vertices]
 center=Vector([(min(q[i] for q in p)+max(q[i] for q in p))*.5 for i in range(3)])
 intended=Vector((0,-.1545,.8225))
 offset=A@(center-intended)
 return Matrix.Translation(offset)@A
def revise(root,styles):
 before=bounds(root);f=adapter(root)
 fields=sorted([o for o in root.children if o.name.startswith('Dark memorial relief field')],key=lambda o:sum((o.matrix_local@v.co).x for v in o.data.vertices)/len(o.data.vertices))
 assert len(fields)==len(styles),(root.name,len(fields))
 transforms=[marker_transform(o,*s) for o,s in zip(fields,styles)]
 for o in list(root.children):
  if o.name.startswith(('Cast bronze memorial sword','Memorial crossguard','Chiseled leaf-scroll')):
   bpy.data.objects.remove(o,do_unlink=True)
 # Construct once in clean local space; replicate only this existing model's
 # three smaller native variants. Transform the actual geometry, not a decal.
 original=set(root.children);shape(f);bpy.context.view_layer.update();new=list(set(root.children)-original)
 print('MARKER INSTANCE TRANSFORMS',[(list(T.translation),T.to_scale()[:]) for T in transforms],flush=True)
 for i,T in enumerate(transforms):
  for o in new:
   if i==0:continue
   q=o.copy();q.data=o.data.copy();f.c.objects.link(q);q.parent=root;q.matrix_parent_inverse=Matrix.Identity(4);q.matrix_basis=Matrix.Identity(4);q.data.transform(T)
 for o in new:
  o.matrix_parent_inverse=Matrix.Identity(4);o.matrix_basis=Matrix.Identity(4);o.data.transform(transforms[0])
 bpy.context.view_layer.update();after=bounds(root)
 assert all(after[0][k]>=before[0][k]-.045 and after[1][k]<=before[1][k]+.045 for k in range(3)),(root.name,before,after)
 print('SCULPTED MOURNING MARKER',root['landmark'],'reliefs',len(transforms),'bounds',before,after,flush=True)
 for o in root.children:
  if not o.get('mortuary_finish'):continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  assert all(e.is_manifold for e in bm.edges),o.name
  bm.to_mesh(o.data);bm.free();o.data.update()
if __name__=='__main__':
 for key,styles in [('grave_marker',[(0,1)]),('grave_cluster',[(-.19,.78),(.035,1),(.20,.62)])]:
  root=next(o for o in bpy.data.objects if o.get('landmark')==key);revise(root,styles)
 bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
