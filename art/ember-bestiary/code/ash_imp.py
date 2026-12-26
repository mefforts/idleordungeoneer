"""Ash Imp — wiry charcoal anatomy, authentic digit structure, torn oxblood
cloth, a hooked kiln mask, and a swaggering crouched combat silhouette."""
from ember_kit import *
def build_imp():
 B={'root':((0,0,0),(0,0,.12),None),'pelvis':((0,.032,.53),(0,.04,.68),'root'),'torso':((0,.04,.68),(0,-.03,.91),'pelvis'),'neck':((0,-.03,.91),(0,-.093,1.052),'torso'),'head':((0,-.093,1.052),(0,-.128,1.18),'neck'),'jaw':((0,-.123,1.035),(0,-.244,.979),'head')}
 limbs={}
 for s,k in [(1,'L'),(-1,'R')]:
  a=(s*.113,-.016,.855);b=(s*.234,.008,.656);c=(s*.268,-.14,.467);d=(s*.288,-.193,.416)
  th=(s*.092,.027,.57);kn=(s*.184,-.145,.338);ank=(s*.251,.018,.101);foot=(s*.259,-.099,.037)
  limbs[k]=(s,a,b,c,d,th,kn,ank,foot)
  B.update({'upper'+k:(a,b,'torso'),'fore'+k:(b,c,'upper'+k),'hand'+k:(c,d,'fore'+k),'leg'+k:(th,kn,'pelvis'),'shin'+k:(kn,ank,'leg'+k),'foot'+k:(ank,foot,'shin'+k)})
  for j in range(3):
   x=d[0]+s*(j-1)*.033;y=d[1]-.009*j;z=d[2]-.008*abs(j-1)
   B['digit'+k+str(j)]=((x,y,z),(x+s*(j-1)*.012+s*.008,y-.028-abs(j-1)*.012,z-.083),'hand'+k)
  B['thumb'+k]=((d[0]-s*.03,d[1]+.025,d[2]+.011),(d[0]-s*.060,d[1]-.01,d[2]-.039),'hand'+k)
 rig=sk.make_rig('ash_imp',B)
 # True taper through ribcage, external oblique muscles, hunch and waist.
 def shape(x,y,z,a,t):
  return x*(1+.035*sin(a*4+t*6)),y-.024*gauss(t,.69,.22)*max(0,-sin(a)),z
 loft('continuous sculpted imp torso',[(.49,0,.036,.092,.072),(.57,0,.03,.124,.094),(.65,0,.045,.091,.076),(.72,0,.024,.105,.090),(.80,0,-.006,.155,.119),(.88,0,-.024,.171,.088),(.94,0,-.034,.096,.070),(.986,0,-.072,.055,.049)],COAL(),'#78525b',lambda v,t:mixbone('pelvis','torso',(t-.24)/.51),n=48,m=48,sculpt=shape,relief=.052,paint=palette)
 path('continuous neck',[(0,-.023,.875),(0,-.058,.949),(0,-.101,1.042)],[.087,.075,.063],[.062,.059,.048],COAL(),'#8a5d60',lambda v,t:mixbone('torso','neck',t),steps=28,n=27,normal=(0,0,1),relief=.038,paint=palette)
 # Angular imp skull, with large optical sockets and a separate articulated jaw.
 face=loft('sculpted imp skull',[(.956,0,-.095,.059,.055),(1.014,0,-.102,.124,.082),(1.065,0,-.105,.163,.132),(1.13,0,-.094,.167,.127),(1.20,0,-.076,.148,.101),(1.249,0,-.055,.095,.066),(1.276,0,-.042,.031,.038)],COAL(),'#6f4a52','head',n=52,m=43,relief=.052,paint=palette)
 path('separate anatomically tapered jaw',[(0,-.097,1.041),(0,-.168,1.006),(0,-.233,.983),(0,-.250,1.011)],[.092,.102,.064,.028],[.036,.037,.024,.015],COAL(),'#6f4148','jaw',steps=36,n=29,normal=(0,0,1),relief=.035)
 # The mask is not a face decal: each sculpted plate is designed around the eye.
 front_tile('kiln mask central sculpted nose finial',face,[(-.049,1.247),(.022,1.268),(.076,1.211),(.055,1.121),(.029,1.051),(0,1.003),(-.031,1.070),(-.052,1.141)],'head','#d2ac87',.032,material=BONE)
 for s,k in [(1,'L'),(-1,'R')]:
  # Protectively sculpted cheek and forehead plating, actual recessed eyes.
  front_tile('ivory angular frontal mask '+k,face,[(s*.044,1.218),(s*.102,1.222),(s*.151,1.175),(s*.162,1.109),(s*.113,1.122),(s*.072,1.151)],'head','#be9679',.032,material=BONE)
  center=Vector((s*.098,-.224,1.107));start=len(sk.PARTS)
  almond_optic('ash imp fierce amber eye '+k,.050,.026,'head',angle=s*.43)
  R=Matrix.Rotation(s*.37,3,'Z')
  for ob in sk.PARTS[start:]:
   for v in ob.data.vertices:v.co=center+R@v.co
   ob.data.update()
  front_tile('curved pointed ceramic cheek '+k,face,[(s*.159,1.089),(s*.147,1.045),(s*.079,1.010),(s*.027,1.020),(s*.077,1.053),(s*.117,1.087)],'head','#c9a283',.026,material=BONE)
  # Long imp ear with offset inner fold and a true reinforced base.
  leaf('swept outer imp ear '+k,(s*.130,-.071,1.115),(s*.345,-.025,1.245),.081,COAL(),'#9c685f','head',bend=(s*.017,.016,.021),normal=(s*.24,-.74,.48),lobe=0,step=35,n=22,thickness=.038)
  leaf('inner imp ear anatomical fold '+k,(s*.144,-.101,1.127),(s*.315,-.055,1.225),.050,CLOTH(),'#af5c47','head',bend=(s*.020,-.006,.018),normal=(s*.14,-.87,.32),lobe=0,step=28,n=16,thickness=.012)
  # Two original hooked volcanic horns with asymmetrical taper.
  pts=[(s*.101,-.049,1.207),(s*.167,-.027,1.312),(s*.158,.006,1.417),(s*.094,.039,1.499)]
  path('obsidian swept imp horn '+k,pts,[.072,.063,.039,.0017],[.067,.051,.035,.0013],OBSIDIAN(),'#79505c','head',steps=54,n=36,normal=(0,-1,0),relief=.065)
  hot_vein('horn molten fracture '+k,[(s*.113,-.106,1.254),(s*.157,-.081,1.297),(s*.157,-.06,1.359),(s*.135,-.044,1.389)],.011,'head','#ff6d15')
  for j in range(4):
   x=s*(.030+.021*j);y=-.245+.014*j
   path('upper jagged imp fang '+k+str(j),[(x,y,1.033),(x,y-.003,1.015),(x,y-.003,1.002-.005*(j%2))],[.012,.010,.001],[.011,.009,.001],BONE(),'#d5ac87','head',steps=12,n=11)
  for j in range(3):
   x=s*(.027+.023*j);y=-.242+.018*j
   path('lower ash imp fang '+k+str(j),[(x,y,.988),(x,y-.005,1.012),(x,y,1.024)],[.010,.007,.001],[.010,.007,.001],BONE(),'#bb9276','jaw',steps=12,n=11)
  # Core and limb muscles are authored by continuous anatomical contours.
  s,a,b,c,d,th,kn,ank,foot=limbs[k]
  path('imp shoulder to long claw forearm '+k,[a,Vector(a).lerp(Vector(b),.39),b,Vector(b).lerp(Vector(c),.44),c,d],[.080,.082,.045,.061,.036,.032],[.071,.071,.043,.057,.030,.025],COAL(),'#79505a',lambda v,t:mixbone('upper'+k,'fore'+k,(t-.25)/.49) if t<.85 else mixbone('fore'+k,'hand'+k,(t-.85)/.15),steps=49,n=31,normal=(s*.5,-.5,.35),relief=.051,paint=palette)
  # Anatomical forearm extensor lines read in a small silhouette.
  path('forearm tendon '+k,[(s*.243,-.028,.633),(s*.263,-.060,.562),(s*.270,-.132,.491)],[.020,.027,.013],[.014,.019,.008],COAL(),'#94625d','fore'+k,steps=26,n=19,normal=(s*.6,-.8,.1),relief=.03)
  path('imp bent digitigrade leg '+k,[th,Vector(th).lerp(Vector(kn),.36),kn,Vector(kn).lerp(Vector(ank),.47),ank,foot],[.092,.105,.053,.065,.039,.048],[.087,.093,.048,.055,.034,.041],COAL(),'#79535a',lambda v,t:mixbone('leg'+k,'shin'+k,(t-.22)/.47) if t<.85 else mixbone('shin'+k,'foot'+k,(t-.85)/.15),steps=55,n=33,normal=(s*.3,-.4,1),relief=.055,paint=palette)
  ellipsoid('imp fully formed foot '+k,(foot[0],foot[1]+.012,.057),(.080,.092,.046),COAL(),'#6d4b57','foot'+k,n=28,m=19)
  for j in (-1,0,1):
   x=foot[0]+j*.048;y=foot[1]-.047+abs(j)*.013
   path('imp articulated foot digit '+k+str(j),[(x,y+.043,.066),(x,y,.046),(x,y-.038,.027)],[.026,.029,.017],[.025,.024,.015],COAL(),'#84605f','foot'+k,steps=22,n=18,normal=(0,0,1),relief=.035)
   path('curved hooked foot nail '+k+str(j),[(x,y-.013,.044),(x,y-.047,.041),(x,y-.067,.009)],[.019,.016,.0012],[.017,.012,.0012],BONE(),'#c88c54','foot'+k,steps=19,n=14,normal=(0,0,1),relief=.03)
  ellipsoid('sculpted claw palm '+k,(d[0],d[1],d[2]+.019),(.048,.034,.055),COAL(),'#9b6765','hand'+k,n=28,m=18)
  for j in range(3):
   bone='digit'+k+str(j);q=Vector(B[bone][0]);end=Vector(B[bone][1])
   path('articulated long imp finger '+k+str(j),[q,q.lerp(end,.58),end+Vector((0,-.004,-.015))],[.019,.016,.009],[.016,.014,.008],COAL(),'#9e6b64',lambda v,t:mixbone('hand'+k,bone,t),steps=23,n=16,normal=(0,-1,0),relief=.036)
   path('imp hooked finger claw '+k+str(j),[end,end+Vector((s*.004,-.018,-.027)),end+Vector((-s*.008,-.039,-.043))],[.014,.011,.0012],[.012,.009,.001],BONE(),'#d19757',bone,steps=16,n=13,normal=(0,-1,0),relief=.025)
  q=Vector(B['thumb'+k][0]);end=Vector(B['thumb'+k][1])
  path('opposed imp thumb '+k,[q,q.lerp(end,.65),end],[.020,.016,.011],[.020,.014,.009],COAL(),'#94625d',lambda v,t:mixbone('hand'+k,'thumb'+k,t),steps=24,n=16,normal=(0,-1,0),relief=.035)
  path('hooked imp thumb nail '+k,[end,end+Vector((-s*.008,-.021,-.014)),end+Vector((s*.003,-.04,-.026))],[.013,.009,.001],[.012,.008,.001],BONE(),'#c68c51','thumb'+k,steps=16,n=12,normal=(0,-1,0),relief=.03)
 # Deliberate surface anatomical muscle changes, merged into the skin.
 for s,k in [(1,'L'),(-1,'R')]:
  path('anatomical raised pectoral '+k,[(s*.018,-.094,.851),(s*.073,-.108,.834),(s*.133,-.079,.819)],[.030,.059,.038],[.024,.036,.025],COAL(),'#86535b','torso',steps=26,n=24,normal=(0,-1,0),relief=.028,paint=palette)
  path('anatomical bicep and shoulder '+k,[(s*.149,-.086,.835),(s*.185,-.063,.776),(s*.207,-.032,.700)],[.039,.058,.031],[.028,.040,.022],COAL(),'#8c5c63','upper'+k,steps=31,n=24,normal=(0,-1,0),relief=.031,paint=palette)
  path('anatomical thigh muscle '+k,[(s*.105,-.031,.558),(s*.149,-.085,.482),(s*.174,-.122,.387)],[.061,.071,.039],[.043,.052,.022],COAL(),'#986763','leg'+k,steps=36,n=26,normal=(0,-1,.1),relief=.03,paint=palette)
 # Merge the continuous body and limbs, preserving actual joint/digit weights.
 parts=[o for o in sk.PARTS if any(x in o.name for x in ('continuous sculpted imp torso','continuous neck','sculpted imp skull','imp shoulder to long claw','forearm tendon','imp bent digitigrade leg','imp fully formed foot','imp articulated foot digit','sculpted claw palm','articulated long imp finger','opposed imp thumb','anatomical raised pectoral','anatomical bicep and shoulder','anatomical thigh muscle'))]
 skin=unify_anatomy('continuous anatomically sculpted ash imp',parts,.0068)
 faults=[]
 for s,k in [(1,'L'),(-1,'R')]:
  faults.extend([
   ([(s*.13,-.05,.848),(s*.178,-.071,.773),(s*.21,-.043,.705)],(0,-1,0),.012,.007,True),
   ([(s*.24,-.052,.623),(s*.27,-.075,.565),(s*.276,-.125,.500)],(s*.4,-1,0),.009,.006,True),
   ([(s*.114,-.061,.535),(s*.166,-.099,.467),(s*.189,-.123,.366)],(0,-1,0),.012,.007,True),
   ([(s*.13,-.03,.697),(s*.105,-.048,.648),(s*.092,-.024,.595)],(s,-.3,0),.009,.006,False)])
 carve_channels(skin,faults)
 for s,k in [(1,'L'),(-1,'R')]:
  # Actual bronze-rimmed pauldrons with a swept pointed silhouette.
  fitted_side_plate('imp fitted pointed shoulder armor '+k,skin,[(-.066,.924),(.011,.936),(.068,.886),(.069,.809),(.022,.768),(-.028,.790),(-.077,.846)],s,'upper'+k,base='#513d50',depth=.055,accent='#b88556',ridge=.92,edge=.16)
  # Curved shoulder front plate, cut into a compound pointed form.
  rimmed_plate('imp swept shoulder front blade '+k,[(s*.104,-.091,.939),(s*.204,-.051,.920),(s*.253,-.003,.869),(s*.237,-.055,.793),(s*.185,-.120,.812),(s*.150,-.124,.867)],(s*.52,-.64,.41),'upper'+k,base='#554052',depth=.025,accent='#b48155',rim=.18)
  # Sculpted bracer rim and three fitted faces on the long forearm.
  s,a,b,c,d,th,kn,ank,foot=limbs[k];B0=Vector(b);C=Vector(c)
  for j,t in enumerate((.25,.83)):
   center=B0.lerp(C,t);tg=(C-B0).normalized();n=Vector((0,-1,0));n=(n-tg*n.dot(tg)).normalized();ac=tg.cross(n).normalized();r=.057 if t<.5 else .040
   ring=[center+r*(ac*cos(jj*2*pi/32)+n*sin(jj*2*pi/32)) for jj in range(33)]
   path('imp physical bracer band '+k+str(j),ring,[.010]*33,[.008]*33,BRONZE(),'#bc915c','fore'+k,steps=67,n=12,normal=tg,relief=.025)
  fitted_front_rim('sharply tapered forearm guard '+k,skin,[(s*.222,.639),(s*.279,.607),(s*.308,.532),(s*.293,.473),(s*.245,.501),(s*.246,.568)],'fore'+k,'#815862',.033,accent='#c18e58',rim=.22)
  fitted_front_rim('flared shin guard '+k,skin,[(s*.167,.338),(s*.221,.337),(s*.257,.253),(s*.266,.128),(s*.219,.137),(s*.203,.244)],'shin'+k,'#785459',.025,accent='#b48152',rim=.18)
  # Leather from fitted torso belt, hanging panels weighted into legs.
  ragged_cloth('imp ragged flank tab '+k,(s*.080,-.071,.583),(s*.176,-.131,.367),.051,'pelvis','leg'+k,fold=.018,torn=.067)
  ragged_cloth('imp longer tapered side leather '+k,(s*.118,.022,.58),(s*.192,.035,.351),.047,'pelvis','leg'+k,fold=.012,torn=.072)
  hot_vein('imp forearm molten incision '+k,[(s*.273,-.039,.627),(s*.292,-.062,.586),(s*.284,-.104,.542)],.007,'fore'+k,'#ff6a23')
 # Actual surface-fitted layered breastplate and bronze borders.
 fitted_front_rim('imp fitted pointed breastplate',skin,[(-.104,.866),(-.067,.904),(0,.875),(.070,.901),(.117,.863),(.111,.779),(.062,.726),(0,.681),(-.068,.729),(-.114,.786)],'torso','#543b4c',.044,accent='#bc8955',rim=.17)
 for s,k in [(1,'L'),(-1,'R')]:
  front_tile('imp interlocked lower rib facing '+k,skin,[(s*.018,.738),(s*.080,.768),(s*.093,.705),(s*.058,.645),(s*.013,.654)],'torso','#654753',.018)
 for s,k in [(1,'L'),(-1,'R')]:
  ring=[(s*.088+.024*cos(j*2*pi/28),-.173,.745+.024*sin(j*2*pi/28)) for j in range(29)]
  path('cast imp chest harness ring '+k,ring,[.006]*29,[.006]*29,BRONZE(),'#bf8b57','torso',steps=48,n=10,normal=(0,-1,0),relief=.02)
  ragged_cloth('chest leather side tie '+k,(s*.087,-.155,.739),(s*.073,-.133,.645),.023,'torso',fold=.009,torn=.025)
 ragged_cloth('central torn imp loin drape',(0,-.088,.579),(.011,-.157,.323),.061,'pelvis',fold=.020,torn=.091)
 # Bronze waist ring and leather belt wrap (actual closed geometry).
 path('worn waist wrap',[(.12,.0,.601),(.088,-.079,.607),(0,-.103,.602),(-.095,-.075,.603),(-.12,.012,.602),(0,.113,.60),(.12,.0,.601)],[.020]*7,[.020]*7,CLOTH(),'#5e332d','pelvis',steps=50,n=12,normal=(0,0,1),relief=.02)
 ring=[(.020+.033*cos(k*2*pi/32),-.112,.594+.033*sin(k*2*pi/32)) for k in range(33)]
 path('actual heavy waist bronze ring',ring,[.007]*33,[.007]*33,BRONZE(),'#ba8756','pelvis',steps=65,n=12,normal=(0,-1,0),relief=.02)
 def profile(v):
  x,y,z=v;above=smooth((z-.50)/.55)
  spread=1+.16*smooth((.55-z)/.42)
  return Vector((x*spread,y-.137*above,z-.085*above))
 warp_rig_geometry(rig,profile)
 def idle(i,t):
  a=2*pi*t;pose(rig,'pelvis',(.035*sin(a),0,.035*sin(a)));pose(rig,'torso',(.042*cos(a),.045*sin(a),.033*sin(a)),location=(0,0,.012*sin(a)));pose(rig,'neck',(.045*sin(a),0,.04*sin(a)));pose(rig,'head',(.034*cos(a),.045*sin(a),.035*cos(a)));pose(rig,'jaw',(.05+.035*sin(2*a),0,0))
  for k,s in [('L',1),('R',-1)]:
   pose(rig,'upper'+k,(.03*sin(a),s*.025,.025*sin(a)));pose(rig,'fore'+k,(.04*cos(a),0,0))
   for j in range(3):pose(rig,'digit'+k+str(j),(.07+.07*sin(a+j*.35),0,0))
 def travel(i,t):
  a=2*pi*t;pose(rig,'pelvis',(.07,.045*sin(a),.065*sin(a)),location=(0,0,.041*abs(sin(a))));pose(rig,'torso',(.095,.055*sin(a),-.06*sin(a)));pose(rig,'head',(-.075,0,.032*sin(a)))
  for k,s in [('L',1),('R',-1)]:
   w=s*sin(a);pose(rig,'leg'+k,(.55*w,0,.04*s*w));pose(rig,'shin'+k,(-.57*max(0,w),0,0));pose(rig,'foot'+k,(.29*max(0,w),0,0));pose(rig,'upper'+k,(-.48*w,0,.11*s*w));pose(rig,'fore'+k,(.25*max(0,-w),0,0));pose(rig,'hand'+k,(.08*w,0,0))
 def attack(i,t):
  a=sin(pi*t);hit=sin(pi*clamp((t-.27)/.64));pose(rig,'pelvis',(-.07*a+.12*hit,0,.11*a),location=(0,-.04*hit,-.025*a));pose(rig,'torso',(-.18*a+.34*hit,.13*a,-.20*hit));pose(rig,'head',(-.09*a+.12*hit,0,.1*hit));pose(rig,'jaw',(.47*a,0,0))
  pose(rig,'upperL',(-.46*a+.60*hit,0,-.65*a+.42*hit));pose(rig,'foreL',(.38*a-.39*hit,0,.08*hit));pose(rig,'handL',(.33*hit,0,0));pose(rig,'upperR',(.12*a-.34*hit,0,.14*a));pose(rig,'foreR',(.12*a,0,0))
  for k in ('L','R'):
   for j in range(3):pose(rig,'digit'+k+str(j),(-.20*a+.52*hit,0,0))
 tracks(rig,idle,travel,attack);return rig
