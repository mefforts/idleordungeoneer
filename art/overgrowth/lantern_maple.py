"""Carve the lantern maple on the existing walking sapling.
Edit once on the Mossling Warden master. Original toe fans, knuckles,
root limbs, trunk and all actions survive. Preserve the other five rigs.
"""
import bpy,bmesh,sys,array,hashlib,json
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi,cos,sin
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sculpt_kit as sk
from sculpt_kit import col,mix,grade,gauss,clamp,smooth,cat,path,mesh,ellipsoid,loft
out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
rigs={r['creature']:r for r in scene.objects if r.type=='ARMATURE' and r.get('creature')}
assert len(rigs)==6
assert rigs['mossling'].get('warden_leaf_beard')
rig=rigs['walking_sapling']
assert rig.get('regular_finish_v1') and not rig.get('lantern_maple')
def parts(r):return [o for o in r.children_recursive if o.type=='MESH']
def bounds(objects):
 low=Vector((1e5,)*3);high=-low
 for o in objects:
  for v in o.data.vertices:
   p=o.matrix_local@v.co
   for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
 return low,high
def buffer(items,key,n,data='f'):
 a=array.array(data,[0])*(len(items)*n);items.foreach_get(key,a);return a.tobytes()
def digest(o):
 m=o.data;h=hashlib.sha256()
 h.update(buffer(m.vertices,'co',3));h.update(buffer(m.loops,'vertex_index',1,'i'))
 h.update(buffer(m.polygons,'material_index',1,'i'))
 for t in m.materials:h.update(t.name.encode())
 for a in m.uv_layers:h.update(buffer(a.data,'uv',2))
 for a in m.color_attributes:h.update(buffer(a.data,'color',4))
 for v in m.vertices:
  for q in v.groups:h.update(array.array('f',[q.group,q.weight]).tobytes())
 return h.hexdigest()
def skeleton():
 return {k:[(b.name,b.parent.name if b.parent else '',tuple(tuple(v) for v in b.matrix_local)) for b in r.data.bones] for k,r in rigs.items()}
def tracks():
 return {k:[(t.name,tuple((s.action.name,tuple(s.action.frame_range),s.frame_start,s.frame_end) for s in t.strips)) for t in r.animation_data.nla_tracks] for k,r in rigs.items()}
bpy.context.view_layer.update()
old=parts(rig);bb=bounds(old);bones=skeleton();clips=tracks()
assert all(len(c)==3 for c in clips.values())
other={o.name:digest(o) for r in rigs.values() if r!=rig for o in parts(r)}
retained=('twisted contiguous trunk','interlocking trunk rib','black twisting hollow','long branch with flexed elbow','carved root claw','knotted articulated root leg','splayed root toe','small autumn fungi','moss weathering in shoulder crevices')
kept={o.name:digest(o) for o in old if any(n in o.name for n in retained)}
for o in old:
 if o.name not in kept:
  me=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if not me.users:bpy.data.meshes.remove(me)
sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PREFIX='walking_sapling';sk.PARTS=[]
sk.MATS.update({m.name:m for m in bpy.data.materials})
# A single painted material for the mask, elbow knots and maple leaves.
# Long roots keep their original bark maps. Eyes use the existing polished,
# dark recess and catchlight materials so their tessellation survives both LODs.
paint=sk.material('Overgrowth • Lantern maple heartwood',.69,.012)
def fitted(o):
 o['fitted_finish']=True;return o
def S(a,b,v):return smooth((v-a)/(b-a))
def vane(name,stations,normal,tone,bone,leaf=False,vein=False,phase=0.,steps=13):
 # Sweep a rolled, split cross section. The narrow hem, displaced midrib
 # and alternating facets are readable at distance without a texture map.
 pp=[Vector(p[:3]) for p in stations];ww=[p[3] for p in stations];dd=[p[4] for p in stations]
 sections=[(-1,0),(-.91,.38),(-.66,.55),(-.39,.68),(-.12,.64),(0,1.04),(.09,.76),(.40,.52),(.66,.57),(.91,.27),(1,0),(.83,-.33),(.52,-.44),(0,-.80),(-.64,-.56),(-.90,-.32)]
 if leaf:sections=[(-1,0),(-.84,.24),(-.42,.53),(-.07,.87),(0,1.14),(.09,.81),(.49,.36),(.86,.12),(1,0),(.63,-.39),(0,-.52),(-.58,-.36)]
 count=len(sections);p=[];f=[];uv=[];colors=[];weights=[];prev=None
 for i in range(steps+1):
  t=i/steps;center=cat(pp,t);d=(cat(pp,min(1,t+.003))-cat(pp,max(0,t-.003))).normalized()
  n=Vector(normal);n=(n-d*d.dot(n)).normalized();side=d.cross(n).normalized()
  if prev is not None and side.dot(prev)<0:side=-side;n=-n
  assert side.length>.8,name
  prev=side;w=max(.001,cat(ww,t));h=max(.001,cat(dd,t))
  for j,(u,v) in enumerate(sections):
   ridge=gauss(u,0,.095);rim=abs(u)**5
   fork=gauss(t,.69,.135)*gauss(u,-.89,.14)+gauss(t,.82,.088)*gauss(u,.91,.10)
   offset=w*(u*(1-.22*fork)+.12*sin(pi*t)*sin(phase+t*3.1))
   fold=h*(v+.25*u*sin(t*4.6+phase)+.12*sin(pi*t)*u*u)
   q=center+side*offset+n*fold
   p.append(q);uv.append((j/count,t));weights.append(bone(q,t) if callable(bone) else {bone:1})
   light=clamp(.38+.30*sin(pi*(t-.125))+.22*v-.26*u+.06*sin(t*10+phase+u*3))
   ink=mix('#102c25' if leaf else '#391d20',tone,.14+.86*light)
   if leaf:
    ink=mix(ink,'#e8e275',(.38 if vein else .22)*ridge+.10*max(0,-u))
    ink=grade(ink,.67+.46*S(0,.52,t)+.13*S(.86,1,t))
   else:
    cut=gauss(u,.40,.11)*S(.27,.48,t)*(1-S(.72,.84,t))+.55*gauss(u,-.39,.10)*S(.46,.69,t)
    ink=mix(ink,'#f6b76c',.22*ridge+.16*gauss(u,-.66,.13))
    ink=grade(ink,(1-.56*cut)*(.78+.30*S(.08,.56,t)))
   colors.append(grade(ink,1-.55*rim if v>=0 else .36))
   if i:
    a=(i-1)*count+j;b=(i-1)*count+(j+1)%count;f.append((a,b,b+count,a+count))
 f.extend([tuple(reversed(range(count))),tuple(steps*count+j for j in range(count))])
 return mesh(name,p,f,paint,weights,colors,uv)
# Broad pith mask cut at a slant. The wood rises behind the ears and meets
# both boughs in an asymmetric V. This opens the mask to the ground camera.
def carve(x,y,z,a,t):
 u=x+.028;front=max(0,-sin(a))**1.7
 socket=gauss(abs(u),.11,.073)*gauss(z,1.198,.072)
 cheek=gauss(abs(u),.14,.061)*gauss(z,1.106,.041)
 y+=front*(.048*socket-.021*cheek-.028*gauss(u,0,.034)*gauss(z,1.18,.094))
 z+=front*.012*sin(a*4+.6)*gauss(z,1.337,.070)+.031*u
 return x,y,z
def maple(p,a,t,g):
 x,y,z=p;u=x+.028;front=S(.24,.72,-sin(a))
 cut=abs(u-.012*sin(16*z))+.036*sin(11*z)
 opening=front*(1-S(.168,.211,cut))*S(.984,1.06,z)*(1-S(1.303,1.421,z))
 grain=.055*cos(a*24+t*5.4)+.021*cos(a*44-t*16)
 base=mix('#4a2928','#b56b3b',.47+.35*t+.15*sin(a*7+t*5))
 base=mix(base,'#f9d99a',opening*(.65+.32*sin(t*3)))
 base=mix(base,'#311923',front*(.74*gauss(abs(u),.098,.083)*gauss(z,1.212,.086)))
 split=gauss(abs(u)+.014*cos(t*11),.053,.007)*S(1.278,1.381,z)
 return grade(base,(1-.42*split+grain-.18*g)*(.81+.25*S(.11,.52,t)))
loft('Pale mask carved in the round',[
 (.925,-.019,-.005,.071,.079),(.978,-.016,-.053,.133,.114),
 (1.075,-.018,-.064,.216,.141),(1.178,-.023,-.046,.256,.164),
 (1.267,-.030,-.014,.257,.155),(1.349,-.042,.014,.210,.141),
 (1.402,-.052,.019,.143,.122),(1.461,-.064,.035,.088,.071)],
 paint,'#be834f','head',n=72,m=48,relief=.062,sculpt=carve,paint=maple)
def eye(s):
 # Amber lenses taper toward the nose. Lift the outer canthi and carry
 # the caramel brow continuously into the raised temple ridges.
 c=Vector((-.026+s*.105,-.185,1.186+s*.004))
 n=Vector((s*.253,-1,.51)).normalized();u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
 w=.094;h=.088
 rad=[.005,.26,.406,.456,.488,.581,.681,.749,.811,.879,.899,.961,1.,.958,.55,.01]
 nn=30;p=[];uv=[];colors=[];f=[]
 for i,r in enumerate(rad):
  for j in range(nn):
   a=j*2*pi/nn;X=r*cos(a);Z=r*sin(a);e=X*s
   lit=clamp(.40-.61*sin(a)+.08*cos(a*3+.26));shift=max(0,1-r*r)
   x=w*(X-s*.073*shift)*(1-.12*shift)
   z=h*(Z+.085*shift+.171*e-.19*max(0,Z)**3+.063*e*e)*(1-.12*abs(e))
   depth=.007+.039*(1-r*r)**.72 if i<=12 else -.016 if i==13 else -.043
   p.append(c+u*x+v*z+n*depth);uv.append((.5+.48*X,.5+.48*Z))
   fibres=.915+.12*cos(j*1.86+.63*sin(a*7))+.061*cos(j*3.10)
   if i<=3:q=mix('#110f1c','#4a2130',lit*.63)
   elif i<10:
    hue=mix('#b8351e','#ffe257',lit)
    hue=mix(hue,'#fff7c6',gauss(r,.59,.16)*gauss(sin(a),-.93,.47)*.81)
    hue=mix(hue,'#4e1d25',S(.684,.886,r)*.82)
    q=grade(hue,fibres*(.78+.39*lit))
   else:q=col('#241219' if i<13 else '#371e25')
   colors.append(q)
   if i:
    a0=(i-1)*nn+j;b=(i-1)*nn+(j+1)%nn;f.append((a0,b,b+nn,a0+nn))
 f.extend([tuple(reversed(range(nn))),tuple((len(rad)-1)*nn+j for j in range(nn))])
 mesh('Amber lens '+str(s),p,f,sk.GLOSS(),'head',colors,uv)
 basis=Matrix((u,v,n)).transposed()
 for i,(x,z,r,c0) in enumerate([(-.022,.026,.021,'#fffce6'),(.024,-.022,.008,'#ffdb80')]):
  depth=.007+.039*(1-(x/w)**2-(z/h)**2)**.72
  ellipsoid('Spark %s.%s'%(s,i),c+x*u+z*v+(depth+.004)*n,(r,r*.95,.007),sk.GLINT(),c0,'head',n=12,m=6,rot=basis)
 path('Ink wing '+str(s),[(-.026+s*.018,-.197,1.204),(-.026+s*.062,-.176,1.245),(-.026+s*.131,-.154,1.251),
  (-.026+s*.191,-.134,1.229),(-.026+s*.236,-.093,1.256)],
  [.004,.013,.018,.016,.002],[.004,.014,.019,.014,.001],sk.MATTE(),'#281720','head',steps=15,n=8,relief=.022)
for s in (-1,1):
 eye(s)
 vane('Arching temple '+str(s),[(-.026+s*.011,-.154,1.247,.005,.004),(-.026+s*.073,-.127,1.303,.038,.027),
  (-.026+s*.161,-.098,1.327,.053,.041),(-.026+s*.241,-.061,1.369,.034,.029),(-.026+s*.278,-.017,1.427,.003,.003)],(0,-1,.37),'#95422d','head',phase=1.4*s)
 vane('Pale cheek ridge '+str(s),[(-.019+s*.074,-.199,1.086,.003,.003),(-.019+s*.146,-.191,1.092,.024,.021),
  (-.019+s*.206,-.148,1.132,.033,.023),(-.019+s*.221,-.092,1.185,.006,.008)],(.26*s,-1,.1),'#f8cd82','head',phase=.4*s)
 vane('Split pointed ear '+str(s),[(-.024+s*.194,-.042,1.163,.014,.011),(-.024+s*.263,-.033,1.177,.075,.033),
  (-.024+s*.318,-.002,1.199,.061,.03),(-.024+s*.383,.045,1.282+.032*s,.004,.005)],(.34*s,-1,.27),'#bb6640','head',phase=.8*s)
 vane('Heart of ear '+str(s),[(-.024+s*.223,-.067,1.172,.008,.008),(-.024+s*.266,-.063,1.181,.044,.012),
  (-.024+s*.320,-.03,1.211,.022,.011),(-.024+s*.367,.032,1.261+.022*s,.002,.002)],(.22*s,-1,.22),'#efab5f','head',phase=.22*s)
path('Crooked smile',[(-.109,-.191,1.095),(-.071,-.207,1.071),(-.028,-.213,1.067),(.014,-.202,1.062),(.052,-.189,1.083)],
 [.003,.009,.011,.009,.002],[.004,.009,.009,.008,.002],sk.MATTE(),'#421b19','head',steps=16,n=8,relief=.01)
vane('Burnished ridge',[(-.037,-.134,1.342,.003,.003),(-.021,-.169,1.277,.023,.021),
 (-.020,-.209,1.165,.016,.019),(-.021,-.229,1.136,.021,.015),(-.022,-.207,1.116,.003,.004)],(0,-1,.31),'#e4a355','head')
# Rolled maple fan. Each point is pinned at the petiole and at the folded
# midrib. Rays taper from the sap line into a serrated perimeter. The tips
# cast real moving shadows. The leaf remains closed from beneath.
palette=['#d26424','#f8b338','#ec8a22','#ad3e22','#d88a24','#db5730']
def fan(i,p,q,w,shade,norm,roll=.0):
 a=Vector(p);b=Vector(q);d=b-a;axis=d.normalized()
 n=Vector(norm);n=(n-axis*n.dot(axis)).normalized();side=axis.cross(n).normalized()
 assert side.length>.98
 outline=[(0,0),(.26,.23),(.83,.16),(.62,.34),(1,.52),(.53,.53),(.68,.81),(.25,.67),(.12,.82),(0,1.04),
  (-.18,.79),(-.26,.68),(-.72,.84),(-.56,.54),(-1,.49),(-.64,.37),(-.86,.17),(-.21,.23)]
 coords=[];faces=[];colors=[];uv=[];nn=len(outline)
 def surface(x,t,rise):
  y=sin(pi*t)
  return a+d*t+side*w*(x+.124*y*roll)+n*(rise+w*(.39*y-.39*abs(x)+.09*x*roll+.095*sin(5*x+t*7.3)+.084*gauss(x,0,.13)*sin(pi*t)))
 tone=palette[shade]
 for layer,(fac,rise) in enumerate([(.018,.15),(.70,.075),(1,0),(.75,-.084),(.018,-.103)]):
  for j,(x0,t0) in enumerate(outline):
   x=x0*fac;t=.386+(t0-.386)*fac
   coords.append(surface(x,t,w*rise));uv.append((x*.45+.5,t*.94))
   vein=(1-.88*(j%2))*(.29 if layer==1 else .09)
   if j in [0,9]:vein=.48
   color=mix('#511325',tone,.21+.78*S(.03,.73,t))
   color=mix(color,'#ffdb66',vein*(1-.4*abs(x)))
   colors.append(grade(color,[.67,.87,.83,.55,.37][layer]*(.88-.13*x+.14*t)))
   if layer:
    k=(layer-1)*nn+j;l=(layer-1)*nn+(j+1)%nn;faces.append((k,l,l+nn,k+nn))
 faces.extend([tuple(reversed(range(nn))),tuple(4*nn+j for j in range(nn))])
 return mesh('Maple fan '+str(i),coords,faces,paint,'crown',colors,uv)
# Deliberately clear the central eye line. Upper sprays bend back towards
# the light. Left spray droops, right forks into two taller upright palms.
boughs=[
 [(-.044,.013,1.307),(-.164,.051,1.436),(-.254,.085,1.505),(-.374,.083,1.465)],
 [(-.035,.027,1.337),(.058,.076,1.467),(.198,.122,1.531),(.287,.128,1.541)],
 [(-.060,.008,1.349),(-.094,-.014,1.501),(-.049,.024,1.601),(.002,.052,1.681)],
 [(-.021,.080,1.337),(.027,.179,1.451),(-.031,.232,1.524),(-.108,.241,1.554)]]
for j,points in enumerate(boughs):
 path('Twining russet bough '+str(j),points,[.069,.049,.031,.007],[.051,.038,.027,.006],paint,'#9e4926','crown',steps=19,n=12,relief=.17)
fans=[
 # socket, station, bent tip, width, ink, turn
 (0,.48,(-.317,-.083,1.453),.115,3,-.45),
 (0,.63,(-.363,.046,1.682),.142,1,.33),
 (0,.72,(-.366,.251,1.589),.114,2,.38),
 (0,.78,(-.497,-.062,1.444),.138,2,-.5),
 (0,.87,(-.532,.128,1.644),.165,4,.22),
 (0,.93,(-.489,.184,1.321),.119,3,.83),
 (0,.57,(-.224,-.060,1.742),.132,0,-.31),
 (1,.41,(.135,-.047,1.462),.111,3,.28),
 (1,.57,(.274,-.081,1.551),.114,2,-.24),
 (1,.66,(.224,.097,1.828),.154,4,.62),
 (1,.74,(.344,.303,1.687),.143,3,.41),
 (1,.82,(.404,.181,1.381),.141,0,-.44),
 (1,.89,(.463,.096,1.733),.169,1,.27),
 (1,.95,(.492,-.004,1.470),.127,2,-.78),
 (2,.37,(.061,-.135,1.495),.098,0,-.27),
 (2,.44,(-.204,-.107,1.546),.101,4,.39),
 (2,.58,(-.159,.083,1.766),.149,3,.20),
 (2,.67,(.070,-.101,1.744),.133,1,.32),
 (2,.78,(-.205,-.006,1.824),.166,2,-.10),
 (2,.84,(.049,.117,1.937),.166,1,-.44),
 (2,.91,(.184,.162,1.842),.145,5,.84),
 (3,.45,(.124,.342,1.463),.160,3,.33),
 (3,.57,(.129,.296,1.651),.169,2,.42),
 (3,.75,(-.062,.406,1.725),.164,1,.15),
 (3,.89,(-.217,.352,1.420),.142,3,.57),
 (3,.97,(-.259,.253,1.712),.144,0,-.58)]
for i,(k,t,b,w,tone,r) in enumerate(fans):
 a=cat([Vector(p) for p in boughs[k]],t)
 fan(i,a,b,w,tone,(r,-1 if k!=3 else .9,.73),r)
# Growth rings follow each sawn face around its own grain centre. Thick
# outer bark rolls over the sapwood and into the dark pith in the middle.
def knot(name,c,n,w,h,bone,orientation=0.,small=False):
 c=Vector(c);n=Vector(n).normalized();u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
 nn=13 if small else 21 if name=="nape" else 12
 rings=[(.023,.02,'#4b2220'),(.181,.088,'#c4653e'),(.283,.111,'#f2b063'),(.337,.031,'#642122'),
   (.372,.135,'#ffc677'),(.532,.148,'#de8448'),(.561,.103,'#773325'),(.616,.158,'#f1b664'),
   (.754,.182,'#e19053'),(.790,.133,'#8f3d22'),(.820,.221,'#ffce78'),(.86,.13,'#62301f'),
   (.935,.194,'#762b21'),(1.,-.127,'#9e5534'),(.907,-.517,'#6e3324'),(.652,-1.11,'#44252a')]
 verts=[];uv=[];faces=[];colors=[]
 for i,(r,z,tone) in enumerate(rings):
  for j in range(nn):
   a=j*2*pi/nn;wave=a+orientation
   grain=.034*sin(wave*5+r)+.087*cos(3*wave+r*.5)+.071*cos(2*wave-r*2)
   outer=max(0,(r-.74)/.26);irregular=.045*cos(7*wave+z)+.064*sin(4*wave-z*2.4)
   x=r*cos(a)*(1+grain+outer*irregular)-.11*(1-r)
   y=r*sin(a)*(1+grain+outer*irregular)+.12*(1-r)
   shear=.068*cos(2*a+r)*r+.09*sin(8*wave)*r*r+outer*.091*sin(4*a)
   verts.append(c+u*(w*x)+v*(h*y)+n*(w*(z+shear)));uv.append((.5+.39*x,.5+.39*y))
   crack=(j in (3,14,16) and r>(.68 if j==14 else .46))
   colors.append(grade(tone,(.55 if crack else 1)*(.90+.14*cos(3*a)-.09*x)))
   if i:
    k=(i-1)*nn+j;l=(i-1)*nn+(j+1)%nn;faces.append((k,l,l+nn,k+nn))
 last=nn*(len(rings)-1);faces.extend([tuple(reversed(range(nn))),tuple(last+j for j in range(nn))])
 o=mesh('Cut end grain '+name,verts,faces,paint,bone,colors,uv)
 # Reserve 1,964 triangles of the existing near budget so the
 # growth rings on the collar, knees and elbows remain separate after reduction.
 return o if name=='nape' else fitted(o)
# Bilateral roots, asymmetric height. Knee stumps wrap onto the shin
# rather than straddling a moving joint. Preserve the original toe pivots.
for s,k in [(-1,'L'),(1,'R')]:
 z=.46+.06*s;h=.69+.035*s
 knot('elbow '+k,(s*.448,-.097,h-.036),(s*.81,-.78,.46),.086,.101,'fore'+k,.18*s)
 knot('knee '+k,(s*.16,-.101,.214),(s*.38,-1,.26),.067,.068,'shin'+k,.47*s,True)
 for j in range(2):
  x=s*(.41-.061*j)
  vane('Birch sleeve '+k+str(j),[(s*.34,-.021,h-.013,.023,.019),
   (x,-.105+.040*j,h-.067,.078,.039),
   (s*(.474-.08*j),-.147+.021*j,z+.034,.056,.037),
   (s*(.481-.066*j),-.159+.026*j,z-.019,.008,.012)],(.39*s,-1,.33),
   '#af542d' if j==0 else '#e9863b','fore'+k,phase=.45*j)
  vane('Flaring greave '+k+str(j),[(s*.156,-.036,.228,.012,.014),
   (s*(.197-.092*j),-.053,.191,.065,.052),
   (s*(.229-.074*j),-.024,.116,.054,.047),
   (s*(.237-.066*j),-.025,.073,.015,.016)],(.52*s,-1,.32),
   '#8d3923' if j==0 else '#c56b31','shin'+k,phase=-.51*j)
  vane('Wrist scale '+k+str(j),[(s*.419,-.105,z+.032,.031,.018),
   (s*(.461-.042*j),-.132,z-.021,.062,.039),
   (s*(.523-.062*j),-.175,z-.057,.055,.037),
   (s*(.54-.029*j),-.215,z-.083,.014,.007)],(.24*s,-1,.35),
   '#cb733a' if j==0 else '#d78032','hand'+k,phase=.37*j)
 # Additional hooked root opposing the original four fingertips.
 path('Hook thumb '+k,[(s*.455,-.139,z-.031),(s*.411,-.166,z-.065),(s*.388,-.202,z-.106),(s*.401,-.23,z-.139)],
  [.029,.033,.019,.003],[.026,.027,.015,.003],paint,'#e79a4f','hand'+k,steps=14,n=9,relief=.12)
 for j in range(4):
  x=(j-1.5)
  vane('Amber toe '+k+str(j),[(s*(.19+x*.018),.047,.071,.014,.019),
   (s*(.196+x*.034),-.024,.093,.043,.036),
   (s*(.203+x*.054),-.122,.063,.031,.023),
   (s*(.207+x*.054),-.184+.013*sin(j*2),.033,.017,.009),
   (s*(.207+x*.056),-.201+.014*sin(j*2),.027,.003,.002)],(.14*s,-.05,1),'#efaa56' if j in (1,2) else '#c8793d','foot'+k,phase=.26*j,steps=12)
  vane('Hand shear '+k+str(j),[(s*(.47+x*.016),-.130,z-.052,.013,.01),
   (s*(.492+x*.018),-.187,z-.072,.022,.021),
   (s*(.533+x*.023),-.203-j*.012,z-.123+j*.009,.018,.012),
   (s*(.513+x*.023),-.237-j*.011,z-.16+j*.009,.003,.002)],(0,-1,.72),'#e6a957','hand'+k,phase=.33*j,steps=10)
 # A dark leaf short cloak counterbalances the warm crown. Two strands
 # turn under the chin, one with its stem trailing down from the left.
 for j in range(4):
  dy=(j-1.5)*.067
  vane('Teal mantle '+k+str(j),[(s*.068,dy*.68,.986,.009,.008),
   (s*(.188+.023*j),dy,.967,.077,.039),
   (s*(.248+.038*j),dy-.028,.892+.024*j,.078,.031),
   (s*(.23+.061*j),dy-.057,.784+.059*j,.006,.008)],
   (s*.4,-.62+.35*j,1),['#00767b','#549977','#86a333','#47733b'][j],'arm'+k,leaf=True,phase=.73*j)
 for j in range(2):
  l=.043*j
  vane('Tucked collar '+k+str(j),[(s*(.179-.031*j),-.028,.982,.019,.015),
   (s*(.201-.035*j),-.137,.898+.021*j,.065,.047),
   (s*(.074+.018*j),-.169,.801+l,.075,.038),
   (-s*(.038-.043*j),-.165,.739+.086*j+.035*s,.005,.008)],
   (.32*s,-1,.29),'#285447' if j==0 else '#47826b','body',leaf=True,phase=.42*j)
 for j in range(3):
  z=.473+.104*j
  vane('Split bark at waist '+k+str(j),[(s*.014,-.091,z+.117,.013,.02),
   (s*.067+.023,-.161,z+.076,.046,.031),(s*.114+.021,-.143,z+.021,.038,.025),
   (s*.143+.02,-.059,z-.043,.006,.003)],(.24*s,-1,.17),
   ['#b8622d','#df8d49','#cd6933'][j],'body',phase=s*.53+j)
# A snipped central trunk on the reverse, framed by the living sprays.
knot('nape',(-.031,.151,1.204),(.14,1,.46),.114,.128,'head',.26)
knot('collar',(-.007,-.212,.807),(.08,-1,.35),.056,.064,'body',-.62)

# Reverse view at spawn. Pull the curved shoulder leaves down across the
# shoulder blades into two asymmetrical streamer leaves, clear of the shins.
for s,k in [(-1,'L'),(1,'R')]:
 for j in range(2):
  dx=s*.052*j
  vane('Crossing leaf mantle '+k+str(j),[(s*.17,.056,.973,.013,.011),
    (s*.147+dx,.114,.931,.074,.033),
    (s*.061+dx,.168,.833+.031*j,.079,.041),
    (-s*.039+dx,.184,.694+.073*j-.037*s,.008,.007)],
    (s*.27,1,.4),'#136861' if j==0 else '#54843c','body',leaf=True,phase=.05*s+j*.54)
 vane('Streamer leaf '+k,[(.003,.151,.789,.022,.014),
  (-s*.032,.198,.733,.051,.024),(-s*.058,.179,.625,.048,.023),
  (-s*.105,.135,.525+s*.063,.006,.005)],(0,1,.31),'#3a8c67' if s>0 else '#488940',
  'body',leaf=True,phase=.17*s)
 # Root caps close the curved tendons into one foot.
 vane('Splayed heel '+k,[(s*.177,.049,.115,.020,.020),(s*.187,.066,.092,.067,.039),
  (s*.196,.081,.048,.053,.029),(s*.198,.108,.034,.012,.007)],
  (.07*s,1,.22),'#bb6737','foot'+k,phase=.27*s)
bpy.context.view_layer.update()
# Preserve the old native extremities. Confine only the new surfaces to
# bounds already established by the original rig. Recheck original roots.
created=list(sk.PARTS)
actual=bounds(parts(rig))
for o in created:
 for v in o.data.vertices:
  for i in range(3):
   a,b=actual[0][i],actual[1][i];d=v.co[i];lo=bb[0][i];hi=bb[1][i]
   if d<0 and a<lo:v.co[i]=d*lo/a
   if i==1 and d>.15:v.co[i]=.15+(d-.15)*(hi-.15)/(b-.15)
   if i==2 and d>1.58:v.co[i]=1.58+(d-1.58)*(hi-1.58)/(b-1.58)
   if i==0 and b>hi and d>0:v.co[i]=d*hi/b
 o.data.update()
bpy.context.view_layer.update()
bb2=bounds(parts(rig))
drift=max(abs(k[i]-j[i]) for k,j in zip(bb,bb2) for i in range(3))
print('MAPLE EXTENTS',bb,bb2,actual,drift,flush=True)
assert drift<.00001 and abs(bb[0].z-bb2[0].z)<.00001
faceTris=0;st=0
for o in created:
 m=o.data;bm=bmesh.new();bm.from_mesh(m)
 assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>1e-10,o.name
 bm.free()
 assert all(v.groups and abs(sum(q.weight for q in v.groups)-1)<.0002 for v in m.vertices),o.name
 assert all(g.name in rig.data.bones for g in o.vertex_groups)
 assert m.uv_layers.active and m.color_attributes.get('Pigment')
 if m.materials[0]!=paint:faceTris+=sum(len(p.vertices)-2 for p in m.polygons)
 st+=sum(len(p.vertices)-2 for p in m.polygons)
print('MAPLE WORK',len(created),st,faceTris,flush=True)
assert faceTris<=3200
assert all(digest(bpy.data.objects[n])==d for n,d in {**kept,**other}.items())
assert clips==tracks() and bones==skeleton()
rig['lantern_maple']=True
audit=dict(preservedTrunkAndRoots=len(kept),newClosedParts=len(created),newTriangles=st,permanentFaceTriangles=faceTris,
 maxBoundsDrift=drift,originalFloorExact=True,originalSkeletonExact=True,armatureBones=len(bones['walking_sapling']),
 originalActions=[a.name for a in bpy.data.actions if a.name.startswith('walking_sapling • ')],untouchedSpecies=5,
 restOfBestiaryMeshes=len(other),mapleLeaves=sum('Maple fan' in o.name for o in created),
 endGrain=sum('Cut end grain' in o.name for o in created),toeShields=sum('Amber toe' in o.name for o in created),
 fireEyes=sum('Amber lens' in o.name for o in created))
print('MAPLE AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
