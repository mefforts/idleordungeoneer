"""Sculpt the first grove companion on its original articulated roots.
The previous torso, rear plates, shoulders, legs, feet, bind rig, clips and all
five other woodland sculptures survive. One-time edit of the Chitin master.
"""
import bpy,bmesh,sys,array,hashlib,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi,cos,sin,exp,sqrt
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sculpt_kit as sk
from sculpt_kit import col,mix,grade,gauss,clamp,smooth,cat,path,mesh,ellipsoid,loft
out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
rigs={r['creature']:r for r in scene.objects if r.type=='ARMATURE' and r.get('creature')}
assert len(rigs)==6
rig=rigs['mossling']
assert rig.get('regular_finish_v1') and not rig.get('warden_leaf_beard')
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
retained=('living root torso','arm muscle root','root leg','rear heel root','root toe','mantle bark lamella')
kept={o.name:digest(o) for o in old if any(n in o.name for n in retained)}
for o in old:
 if o.name not in kept:
  me=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if not me.users:bpy.data.meshes.remove(me)
sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PREFIX='mossling';sk.PARTS=[]
sk.MATS.update({m.name:m for m in bpy.data.materials})
# A single painted material for the face, wing scales, feet and leaf folds.
# Deep boughs keep their original bark maps. Eyes use the existing polished,
# dark recess and catchlight materials so their tessellation survives both LODs.
paint=sk.material('Overgrowth • Mossling lacquer and spring veins',.69,.012)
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
# The face widens into a soft owl mask. Pull in both orbital sockets,
# hollow the cheeks near the bill and raise a small central brow wedge.
def sculpt(x,y,z,a,t):
 f=max(0,-sin(a))**1.7
 y+=f*(.052*gauss(abs(x),.128,.079)*gauss(z,.714,.094)
    -.026*gauss(x,0,.061)*gauss(z,.720,.144)
    -.028*gauss(abs(x),.19,.098)*gauss(z,.607,.055)
    -.021*gauss(abs(x),.12,.109)*gauss(z,.828,.052))
 return x,y,z+.011*sin(a*3+.7)*gauss(z,.91,.068)
def pigment(p,a,t,g):
 x,y,z=p;v=gauss(abs(x),.138,.112)*gauss(z,.719,.092)
 base=mix('#643329','#eab170',clamp(.17+.82*t+.10*cos(a*5+t*4)))
 base=mix(base,'#6b3327',v*max(0,-sin(a))*.86)
 vein=gauss(abs(x)+.019*sin(12*z),.046,.007)*S(.735,.92,z)
 return grade(base,.84+.11*cos(a*11+2*t)-.38*vein+.10*max(0,-sin(a)))
loft('Owl heart mask',[(.436,0,-.062,.091,.109),(.525,0,-.090,.244,.205),(.641,0,-.111,.318,.235),(.746,0,-.09,.321,.244),(.850,-.007,-.045,.290,.233),(.94,-.01,-.012,.222,.192),(.988,0,.015,.055,.071)],paint,'#a66e40','head',n=68,m=50,relief=.025,sculpt=sculpt,paint=pigment)
def eye(s):
 # A single closed optical surface. The pupil and iris share a dome;
 # darker high lid, bright lower caustic and two actual raised gleams.
 c=Vector((s*.138,-.317,.713+(.004 if s<0 else 0)))
 n=Vector((s*.234,-1,.295)).normalized();u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
 w=.112;h=.121
 rad=[.004,.29,.462,.495,.525,.602,.711,.827,.876,.902,.941,.969,1.,.958,.55,.01]
 nn=36;p=[];uv=[];colors=[];f=[]
 for i,r in enumerate(rad):
  for j in range(nn):
   a=j*2*pi/nn;X=r*cos(a);Z=r*sin(a)
   lit=clamp(.40-.58*sin(a)+.09*cos(a*2+.7));shift=max(0,1-r*r)
   x=w*(X-s*.105*shift);z=h*(Z+.125*shift+.08*X*s-.096*max(0,Z)**3)
   dep=.008+.056*(1-r*r)**.73 if i<=12 else -.016 if i==13 else -.035
   p.append(c+u*x+v*z+n*dep);uv.append((.5+.48*X,.5+.48*Z))
   fibre=.88+.11*cos(j*2.72+.5*sin(a*8))+.07*cos(j*1.76)
   if i<=3:q=mix('#06141d','#123739',lit*.64)
   elif i<10:
    hue=mix('#12635a','#bde448',lit)
    hue=mix(hue,'#ffe173',gauss(r,.66,.16)*gauss(sin(a),-.90,.29)*.47)
    hue=mix(hue,'#0f3431',S(.78,.902,r)*.86)
    q=grade(hue,fibre*(.80+.44*lit))
   else:q=col('#21191c' if i<13 else '#372126')
   colors.append(q)
   if i:
    b=(i-1)*nn+j;k=(i-1)*nn+(j+1)%nn;f.append((b,k,k+nn,b+nn))
 f.extend([tuple(reversed(range(nn))),tuple((len(rad)-1)*nn+j for j in range(nn))])
 mesh('Emerald cornea '+str(s),p,f,sk.GLOSS(),'head',colors,uv)
 basis=Matrix((u,v,n)).transposed()
 for i,(x,z,r,c0) in enumerate([(-.033,.041,.022,'#fffce1'),(.029,-.029,.009,'#b2f8e8')]):
  depth=.008+.056*(1-(x/w)**2-(z/h)**2)**.73
  ellipsoid('Pearl catchlight %s.%s'%(s,i),c+x*u+z*v+(depth+.004)*n,(r,r*.91,.007),sk.GLINT(),c0,'head',n=12,m=6,rot=basis)
 path('Dark upper lid '+str(s),[(s*.034,-.338,.755),(s*.077,-.349,.822),(s*.150,-.315,.835),(s*.214,-.289,.804),(s*.257,-.27,.746)],
  [.004,.014,.023,.017,.005],[.005,.015,.017,.015,.006],sk.MATTE(),'#2b1919','head',steps=14,n=8,relief=.01)
for s in (-1,1):eye(s)
# Short, hooked beak, swept lower bill and a celadon seam at the central ridge.
def billtone(p,a,t,g):
 return mix('#191925','#ac9272',(.20+.65*max(0,sin(a))**4)*(.94-.53*t))
path('Blackthorn hooked bill',[(0,-.319,.697),(0,-.369,.651),(0,-.427,.614),(.008,-.437,.566),(.004,-.422,.533)],
 [.022,.060,.052,.029,.002],[.021,.041,.044,.025,.003],sk.MATTE(),'#61432f','head',steps=16,n=13,normal=(0,-.82,.7),relief=.04,paint=billtone)
for s in (-1,1):
 vane('Heartwood brow '+str(s),[(s*.011,-.316,.811,.006,.008),(s*.081,-.296,.865,.044,.027),(s*.189,-.249,.855,.056,.034),(s*.308,-.176,.766,.012,.009)],(s*.15,-1,.55),'#c78b4c','head',phase=s*.8)
 vane('Carved cheek '+str(s),[(s*.206,-.228,.808,.013,.010),(s*.272,-.237,.746,.035,.025),(s*.286,-.225,.655,.044,.018),(s*.325,-.180,.568,.006,.004)],(s*.56,-1,.24),'#b0754d','head',phase=-s)
 vane('Lower orbital rim '+str(s),[(s*.039,-.318,.660,.009,.005),(s*.134,-.357,.604,.028,.017),(s*.215,-.301,.622,.021,.015),(s*.277,-.260,.683,.004,.006)],(s*.3,-1,.09),'#c58e5a','head',phase=s)
# The wing scales follow the original elbow, wrist and striking action.
# Each row splits the overlapping edge above. Span, bend and tips are
# deliberately uneven, with a longer outermost flight feather.
for s,key in [(-1,'L'),(1,'R')]:
 def wing_skin(p,t):
  hand=1-S(.225,.445,p.z)
  return {'arm'+key:1-hand,'hand'+key:hand}
 flight=[
  [(.282,-.090,.67,.019,.021),(.333,-.178,.53,.081,.040),(.344,-.213,.355,.061,.032),(.296,-.21,.188,.006,.007)],
  [(.308,-.058,.70,.017,.018),(.393,-.136,.545,.089,.049),(.409,-.173,.308,.068,.045),(.396,-.172,.121,.004,.004)],
  [(.320,.011,.680,.030,.026),(.443,-.057,.514,.093,.054),(.463,-.10,.313,.059,.038),(.448,-.095,.181,.005,.006)],
  [(.305,.083,.675,.025,.016),(.418,.093,.484,.089,.043),(.451,.079,.314,.052,.038),(.411,.043,.161,.006,.006)],
  [(.254,.142,.635,.019,.016),(.361,.204,.450,.086,.046),(.380,.201,.290,.061,.032),(.344,.196,.166,.006,.006)],
  [(.211,-.044,.827,.024,.017),(.307,-.118,.723,.080,.050),(.349,-.170,.562,.065,.038),(.327,-.205,.410,.005,.009)],
  [(.214,.014,.860,.023,.022),(.348,-.042,.719,.098,.053),(.408,-.094,.563,.071,.040),(.409,-.111,.347,.008,.006)],
  [(.210,.119,.859,.025,.017),(.337,.102,.728,.106,.050),(.426,.044,.571,.081,.045),(.463,-.004,.408,.007,.004)],
  [(.233,.176,.798,.026,.024),(.342,.217,.677,.089,.057),(.380,.229,.511,.069,.048),(.407,.192,.368,.009,.007)]]
 for i,profile in enumerate(flight):
  side=[.54,.75,1.,1.,.71,.41,.7,.94,.84][i]
  face=[-.91,-.77,-.26,.23,.82,-1,-.8,-.39,.59][i]
  v=[(s*x,y,z+s*.010*sin(i+.50*index),w,d) for index,(x,y,z,w,d) in enumerate(profile)]
  vane('Cedar flight %s.%02d'%(key,i),v,(s*side,face,.09),['#96522f','#af6e43','#96532c','#935333','#a66033','#ce8e55','#d1985b','#af7540','#9e673e'][i],wing_skin,phase=s*1.7+i*.73,steps=19)
 # Small finger-like tips tie the folded wings into the palm when striking.
 for j in range(2):
  x=.369+.044*j
  vane('Folded wrist %s.%s'%(key,j),[(s*x,-.12,.334,.008,.017),(s*(x-.006),-.157,.245,.038,.022),(s*(x-.016),-.178,.178,.027,.019),(s*(x-.034),-.208,.13+.025*j,.005,.005)],(s*.25,-1,.3),'#955032','hand'+key,phase=j+.51*s)
 # Three weight-bearing knuckles and separate curved horn tips on the
 # original foot. Blunt pads support the character while each tip hooks.
 for j in (-1,0,1):
  x=.193+j*.058;toe=' %s.%s'%(key,j)
  y=-.272-.023*(j==0)
  vane('Knuckle'+toe,[(s*(x-.009*j),-.029,.107,.025,.025),(s*x,-.138,.126,.062,.050),(s*(x+j*.022),-.234,.091,.054,.039),(s*(x+j*.023),y,.058,.014,.018)],(0,-.38,1),'#dc9b56','foot'+key,phase=j*.4+s*.2,steps=15)
  tipx=s*(x+j*.022)
  def horn(p,a,t,g):return grade(mix('#352326','#b99265',.29+.57*max(0,sin(a))**3),.91-.37*t)
  fitted(path('Talon'+toe,[(tipx,y+.059,.096),(tipx,y+.005,.082),(tipx+s*.009*j,y-.036,.039),(tipx+s*.012*j,y-.042,.0093)],
    [.018,.026,.015,.0013],[.011,.023,.013,.001],paint,'#704122','foot'+key,steps=12,n=10,normal=(0,-.55,1),relief=.04,paint=horn))
# The actual collar, throat and leaf groups move together with the chest.
# Six rows break into three large lobes, with shorter, curled silhouettes at
# the cheek and short tip leaves under the chin. The bill remains in front.
for row,(z0,span,count,length,depth) in enumerate([
 (.385,.146,4,.162,.335),(.437,.249,7,.177,.351),(.485,.287,6,.160,.361),
 (.529,.293,7,.164,.373),(.576,.274,6,.144,.38),(.593,.225,4,.095,.382)]):
 for j in range(count):
  u=j/(count-1)*2-1;x=span*u;dx=.051*u+.021*sin(1.67*j+.71*row)
  y=-depth+.108*(u*u)*span/.29;z=z0+.038*abs(u)+.011*cos(j*2.17+row)
  n=length*(.90+.17*cos(1.7*j+.62*row)-.17*abs(u))
  w=(.059-.007*abs(u))*(1+.10*cos(j*1.23+row))
  tone=['#456833','#627633','#849337','#829936','#a1ae3c','#adbd4d'][row]
  c=mix(tone,'#d6bf4a',.08+.13*(.5+.5*sin(row+2.6*j)))
  # Concave base paired with a convex tip, with one distinctly raised fold.
  stations=[(x*.88,y+.047,z-.015,.008,.003),(x+.18*dx,y-.007,z,w*.81,.016),
   (x+.51*dx,y-.031,z-n*.35,w,.025),(x+.82*dx,y-.038,z-n*.73,w*.48,.016),(x+dx,y-.039,z-n,.002,.002)]
  vane('Heart leaf %02d.%02d'%(row,j),stations,(u*.67,-1,.23),c,'body',leaf=True,vein=row>=3,phase=.7*j+row,steps=14)
# A low shelf of dark moss curls over the shoulders. Alternating bark
# scutes and small mosslets leave the top of the warm face plane visible.
for row in (0,1):
 for i in range(10-row):
  a=-.20+(pi+.40)*i/(9-row);x=cos(a);y=sin(a);z=.95-.111*row+.024*sin(i*1.4+.4)
  stations=[(x*(.101+row*.125),.014+y*(.108+.091*row),z,.013,.007),
   (x*(.19+.104*row),.026+y*(.176+.088*row),z-.006,.077,.034),
   (x*(.276+.080*row),.046+y*(.252+.085*row),z-.075,.069,.029),
   (x*(.326+.076*row),.044+y*(.295+.062*row),z-.163-.037*cos(i*.91),.003,.004)]
  vane('Shoulder moss %s.%02d'%(row,i),stations,(x,y,.66),['#596c38','#6a8534','#869436','#4b6633'][i%4],'body' if row else 'head',leaf=True,phase=i*.57+row)
# Widely staggered, lapped oak plates curl from the raised crown to the
# cheeks. A fine cleft is set into the edge of each of the two longest.
scutes=[
 [(-.094,.020,.965),(-.205,-.081,.921),(-.278,-.154,.843),(-.314,-.179,.758),.070],
 [(-.062,.024,.977),(-.122,-.095,.971),(-.198,-.157,.917),(-.264,-.194,.853),.075],
 [(-.035,-.020,.982),(-.067,-.132,.965),(-.103,-.203,.921),(-.166,-.273,.852),.065],
 [( .001,-.026,.987),(-.017,-.139,.958),( .018,-.223,.920),( .038,-.284,.805),.054],
 [( .078,-.013,.978),( .082,-.107,.962),( .136,-.191,.904),( .169,-.250,.846),.067],
 [( .133,.006,.948),( .209,-.098,.904),( .255,-.155,.846),( .289,-.206,.753),.062]]
for i,(a,b,c,d,w) in enumerate(scutes):
 vane('Cleft of the crown '+str(i),[(*a,.012,.009),(*b,w*.99,.034),(*c,w,.038),(*d,.006,.009)],
   (c[0]*2.1,-.76,.81),['#96572a','#bd783a','#e29f57','#bf7239','#ce8246','#aa6937'][i],'head',phase=i*.76,steps=18)
for i,arc in enumerate([
 [(-.007,-.09,.997),(-.023,-.168,.970),(-.005,-.215,.953),(.008,-.266,.866)],
 [(-.163,-.09,.965),(-.205,-.124,.949),(-.219,-.169,.935),(-.249,-.196,.896)],
 [(.086,-.153,.968),(.119,-.196,.947),(.132,-.207,.917),(.158,-.236,.878)]]):
 path('Crown cleft '+str(i),arc,[.001,.007,.005,.001],[.001,.005,.004,.001],sk.MATTE(),'#532d24','head',steps=9,n=6,relief=.09)
# A few points of spring regrowth across the parting.
for i,(x,y,z,dx,dy,dz) in enumerate([(-.140,.07,.954,-.106,-.075,-.018),(-.197,0,.946,-.083,-.128,-.048),
    (-.103,.05,.964,-.074,-.087,.008),(.022,.055,.981,.129,-.034,.013),(.081,.038,.976,.093,-.051,-.021)]):
 vane('Crown mossleaf '+str(i),[(x,y,z,.005,.005),(x+dx*.33,y+dy*.33,z+dz*.24+.033,.042,.018),
  (x+dx*.72,y+dy*.72,z+dz*.60+.017,.037,.018),(x+dx,y+dy,z+dz,.002,.003)],(0,-.20,1),
  ['#689038','#7a9841','#aec64d','#a8aa3c','#758d2e'][i],'head',leaf=True,phase=i*.62)
fitted(path('Crowned seed stalk',[(0,.006,.94),(.004,-.014,1.006),(-.008,.001,1.061),(.002,.024,1.124)],
 [.043,.019,.010,.011],[.036,.019,.012,.009],paint,'#947736','sprout',steps=12,n=10,relief=.09))
for s in (-1,1):
 z=1.208 if s<0 else 1.244
 fitted(vane('Twin sprout '+str(s),[(.002,.021,1.095,.006,.005),(s*.063,.018,1.153,.054,.018),(s*.147,.027,z-.012,.057,.021),(s*.227,.038,z,.002,.002)],(.08,-.93,1.12),'#bdd638' if s<0 else '#cce847','sprout',leaf=True,vein=True,phase=s*.3,steps=19))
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
   if d>0 and b>hi:v.co[i]=d*hi/b
 o.data.update()
bpy.context.view_layer.update()
bb2=bounds(parts(rig))
drift=max(abs(k[i]-j[i]) for k,j in zip(bb,bb2) for i in range(3))
print('MOSS EXTENTS',bb,bb2,actual,drift,flush=True)
assert drift<.012 and abs(bb[0].z-bb2[0].z)<.00001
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
print('MOSS WORK',len(created),st,faceTris,flush=True)
assert faceTris<=4384
assert all(digest(bpy.data.objects[n])==d for n,d in {**kept,**other}.items())
assert clips==tracks() and bones==skeleton()
rig['warden_leaf_beard']=True
audit=dict(preservedRootsAndPlates=len(kept),newClosedParts=len(created),newTriangles=st,permanentFaceTriangles=faceTris,
 maxBoundsDrift=drift,originalFloorExact=True,originalSkeletonExact=True,armatureBones=len(bones['mossling']),
 originalActions=[a.name for a in bpy.data.actions if a.name.startswith('mossling • ')],untouchedSpecies=5,
 restOfBestiaryMeshes=len(other),leafBeard=sum('Heart leaf' in o.name for o in created),wingPlates=sum('Cedar flight' in o.name for o in created),
 talons=sum('Talon' in o.name for o in created),twinLeaves=sum('Twin sprout' in o.name for o in created))
print('MOSSLING WARDEN AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
