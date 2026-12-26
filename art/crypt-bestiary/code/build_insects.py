"""Genuine articulated insect anatomy for the graveyard's moth and scarab."""
from crypt_creature_kit import *
def insect_legs(bones,coords,body='body'):
 points={}
 for s,k in [(-1,'L'),(1,'R')]:
  for j,(a,b,c,d) in enumerate(coords):
   A,B,C,D=[(s*q[0],q[1],q[2]) for q in (a,b,c,d)];key=k+str(j)
   bones['leg'+key]=(A,B,body);bones['shin'+key]=(B,C,'leg'+key);bones['claw'+key]=(C,D,'shin'+key);points[key]=(A,B,C,D)
 return points
def sculpt_legs(points,large):
 for key,p in points.items():
  a,b,c,d=map(Vector,p);s=-1 if key[0]=='L' else 1;r=.048 if large else .024
  path('Coxa and sculpted articulated femur '+key,[a,a.lerp(b,.40)+Vector((s*.014,0,.025)),b],[r*.82,r*1.05,r*.64],[r*.68,r*.86,r*.64],CHITIN(),'#60505c' if not large else '#4d4953','leg'+key,steps=23,n=15,normal=(0,0,1),relief=.18)
  ellipsoid('Knee gliding joint '+key,b,(r*.84,r*.73,r*.70),CHITIN(),'#322e3c','shin'+key,n=18,m=10)
  path('Shaped tibial section '+key,[b,b.lerp(c,.46)+Vector((s*.025,0,.004)),c],[r*.70,r*.64,r*.37],[r*.65,r*.49,r*.32],CHITIN(),'#514952','shin'+key,steps=20,n=14,normal=(0,0,1),relief=.13)
  if large:
   leaf('Ivory tibial armor scute '+key,b.lerp(c,.11)+Vector((s*.018,0,.014)),c.lerp(b,.12)+Vector((s*.014,0,.008)),r*.76,BONE(),'#b9a58b','shin'+key,bend=(s*.019,-.004,.012),normal=(0,0,1),step=18,n=12,thickness=.011)
  path('Curving tarsal hooked claws '+key,[c,c.lerp(d,.58)+Vector((0,0,.011)),d],[r*.56,r*.38,.002],[r*.38,r*.32,.0015],BONE() if large else CHITIN(),'#b3a18c' if large else '#7c636d','claw'+key,steps=13,n=12,normal=(0,0,1),relief=.08)
  if large:
   end=d+Vector((s*.044,.013,-.002))
   path('Secondary tine '+key,[c.lerp(d,.45),d.lerp(end,.42)+Vector((0,0,.013)),end],[r*.32,r*.23,.001],[r*.29,r*.18,.001],BONE(),'#b4a084','claw'+key,steps=12,n=10)
def wing(sign,key,upper=True):
 # Outer contour and root contour sampled as continuous cloth-like membrane.
 # Each has a distinctive outline. Forewing elongated; hindwing scalloped.
 if upper:
  contour=[(.10,-.24,.77),(.34,-.49,.83),(.76,-.54,.93),(1.12,-.38,.98),(1.23,-.04,.87),(1.02,.19,.73),(.72,.30,.70),(.44,.26,.68),(.18,.14,.68)]
  root=[(.084,-.17,.70),(.115,-.03,.70),(.103,.14,.68)]
 else:
  contour=[(.11,.04,.65),(.35,.22,.65),(.64,.27,.67),(.86,.50,.66),(.80,.74,.60),(.56,.86,.50),(.31,.71,.57),(.17,.53,.60),(.10,.35,.60)]
  root=[(.09,.03,.65),(.091,.18,.64),(.075,.32,.60)]
 contour=[Vector((sign*x,y,z)) for x,y,z in contour];root=[Vector((sign*x,y,z)) for x,y,z in root]
 nu=61;nv=35;vs=[];fs=[];cs=[];uv=[];weights=[]
 def surface(t,u):
  a=cat(root,t);b=cat(contour,t);edge=(.014 if upper else .030)*sin(t*17*pi)*sin(t*pi)
  b+=Vector((sign*edge,edge*.5,-edge*.3))
  v=a.lerp(b,u)+Vector((0,0,(.037*sin(u*pi)+.023*sin(t*7*pi+.7)*sin(u*pi)**2)))
  return v
 def paint(t,u):
  # Longitudinal bands and concentric eyespots are painted into actual
  # material, with warm ivory outer margins and mauve charcoal pattern.
  c=mix('#7f676f' if upper else '#6e596b','#b8a7a2',.33+.31*sin(t*5*pi+u*6.0)**2)
  dark=exp(-((u-(.69+.09*sin(t*9.1)))/.074)**2)
  c=mix(c,'#3e3049',dark*.90)
  edge=smooth((u-.83)/.13);c=mix(c,'#d6c6b0',edge*.72)
  ring=sqrt(((t-(.45 if upper else .56))/.128)**2+((u-(.69 if upper else .71))/.15)**2)
  c=mix(c,'#372d43',.95*exp(-((ring-.76)/.23)**2));c=mix(c,'#c19a69',.84*exp(-((ring-.46)/.14)**2));c=mix(c,'#443848',.93*exp(-(ring/.29)**2))
  c=mix(c,'#50435a',.45*exp(-((u-.24)/.065)**2));return grade(c,.87+.19*sin(t*22+u*19)**2)
 for i in range(nv+1):
  t=i/nv
  for j in range(nu+1):
   u=j/nu;v=surface(t,u);vs.append(tuple(v));cs.append(paint(t,u));uv.append((u,t));weights.append(mixbone('wing'+key,'wingtip'+key,(u-.44)/.42))
 for i in range(nv):
  for j in range(nu):
   t=(i+.5)/nv;u=(j+.5)/nu
   # Real split and notched damage at the leading distal edge.
   if u>.83 and ((.21<t<.235 and u>.91) or (not upper and .64<t<.68 and u>.86) or (upper and .58<t<.6 and u>.96)):continue
   a=i*(nu+1)+j;fs.append((a,a+1,a+nu+2,a+nu+1))
 ob=mesh('Individually sculpted veined wing '+key,vs,fs,SCALES(),weights,cs,uv,closed=False);thick_surface(ob,.0045)
 # Structural raised wing veins follow the shape continuously and share the
 # membrane's changing root-to-tip weights, no floating painted grid.
 for j,t in enumerate([.12,.25,.39,.52,.66,.81,.93]):
  us=[.035,.18,.41,.68,.84,.975]
  pts=[surface(t+.016*sin(u*5+j)*u,u)+Vector((0,0,.004)) for u in us]
  path('Pale wing vein '+key+str(j),pts,[.010,.009,.007,.005,.003,.0015],[.005,.004,.0035,.003,.002,.001],SCALES(),'#aa918d',lambda q,u:mixbone('wing'+key,'wingtip'+key,(u-.44)/.42),steps=27,n=8,normal=(0,0,1),relief=.06)
 return ob
def build_moth():
 bones={'root':((0,0,0),(0,0,.20),None),'body':((0,.09,.63),(0,-.17,.67),'root'),'head':((0,-.17,.67),(0,-.39,.72),'body'),'abd1':((0,.12,.63),(0,.42,.57),'body'),'abd2':((0,.42,.57),(0,.69,.44),'abd1')}
 legs=insect_legs(bones,[((.10,-.09,.61),(.19,-.19,.49),(.22,-.28,.31),(.22,-.36,.27)),((.13,.075,.58),(.25,.12,.46),(.28,.06,.27),(.31,.01,.25)),((.11,.21,.57),(.24,.31,.44),(.22,.42,.28),(.25,.46,.25))])
 for s,k in [(-1,'L'),(1,'R')]:
  for p in ['F','B']:
   y=-.09 if p=='F' else .18;z=.68 if p=='F' else .64;key=k+p
   a=(s*.09,y,z);b=(s*.57,y+.11,z+.07);c=(s*(1.16 if p=='F' else .87),y+.14,z+.05)
   bones['wing'+key]=(a,b,'body');bones['wingtip'+key]=(b,c,'wing'+key)
  bones['antenna'+k]=((s*.08,-.34,.80),(s*.18,-.51,1.04),'head')
 rig=sk.make_rig('grave_moth',bones)
 path('Furry thorax',[(0,-.25,.68),(0,-.16,.70),(0,.02,.67),(0,.17,.64)],[.11,.172,.20,.125],[.11,.19,.175,.085],SCALES(),'#7a6878','body',steps=40,n=38,normal=(0,0,1),relief=.16)
 path('Tapered gently segmented abdomen',[(0,.08,.65),(0,.23,.64),(0,.40,.59),(0,.57,.51),(0,.72,.44)],[.12,.168,.147,.092,.012],[.10,.14,.124,.067,.01],SCALES(),'#735c71',lambda q,t:mixbone('abd1','abd2',(t-.35)/.50),steps=43,n=34,normal=(0,0,1),relief=.20)
 for j in range(6):
  y=.16+j*.084;z=.645-.022*j;r=.145-.015*j
  pts=[(r*cos(a*2*pi/30),y,z+r*.65*sin(a*2*pi/30)) for a in range(31)]
  path('Abdominal scale ridge '+str(j),pts,[.013]*31,[.009]*31,SCALES(),['#b6a4a3','#958399','#867081'][j%3], 'abd1' if j<3 else 'abd2',steps=36,n=8,normal=(0,1,0),relief=.16)
 ellipsoid('Distinct head capsule',(0,-.284,.70),(.146,.137,.137),CHITIN(),'#574856','head',n=32,m=24)
 for s,k in [(-1,'L'),(1,'R')]:
  # Oversized black compound eyes hold a rendered violet glint; their
  # small hex-like pigmentation suggests facets without a plastic ball look.
  q=ellipsoid('Compound eye with subtle repeated facets '+k,(s*.103,-.377,.73),(.082,.068,.090),EYE(),'#201d32','head',n=42,m=29,paint=lambda v,a,t,g:grade('#2c263c',.60+.26*cos(a*17+t*12)**2+.30*sin(t*pi)+.12*sin(a*7+t*19)**2));q['detail_face']=True
  q=ellipsoid('Lustre of moth compound eye '+k,(s*.077,-.436,.769),(.025,.008,.022),EYE(),'#9bb1c5','head',n=20,m=14);q['detail_face']=True
  leaf('Soft feathered orbital brow '+k,(s*.035,-.35,.83),(s*.17,-.30,.78),.048,SCALES(),'#b4a09f','head',bend=(s*.015,-.015,.02),normal=(0,-1,.6),step=18,n=13,thickness=.014)
  a=Vector((s*.076,-.316,.81));b=Vector((s*.230,-.54,1.06));pts=[a,a.lerp(b,.42)+Vector((s*.025,-.025,.015)),a.lerp(b,.80)+Vector((s*.036,-.018,.007)),b]
  path('Feathery antenna support '+k,pts,[.018,.015,.010,.0025],[.014,.012,.007,.002],CHITIN(),'#806b77','antenna'+k,steps=29,n=12)
  for j in range(10):
   t=.20+.073*j;p=cat(pts,t)
   for side in [-1,1]:
    d=Vector((s*(.038+.036*sin(t*pi)),side*.048-.014,.031));q=p+d
    path('True paired antenna filament '+k+str(j)+str(side),[p,p.lerp(q,.6)+Vector((0,-.008,.007)),q],[.0075,.0045,.001],[.005,.003,.0009],SCALES(),'#b39b9d','antenna'+k,steps=9,n=6,relief=.08)
  wing(s,k+'F',True);wing(s,k+'B',False)
 # Sculpted overlapping tufts on body, in the correct direction of growth.
 for j in range(32):
  a=j*2.399;t=.15+.75*(j%8)/7;x=.145*cos(a)*(.87+.13*sin(t*pi));y=-.21+t*.43;z=.66+.15*sin(a)
  leaf('Individual chest ruff tuft '+str(j),(x,y,z),(x*1.33,y+.08,z+.045*sin(a)),.034+.012*sin(j)**2,SCALES(),['#cab6b0','#a995a5','#948393','#77687f'][j%4],'body',bend=(x*.15,-.018,.016),normal=(cos(a),0,sin(a)),step=13,n=8,thickness=.009)
 sculpt_legs(legs,False)
 def flutter(t,power):
  a=2*pi*t;pose(rig,'root',(0,.055*sin(a),.05*cos(a)),(0,.05*cos(a),0));pose(rig,'body',(.09*sin(a),0,0));pose(rig,'abd1',(.09*cos(a-.5),0,0));pose(rig,'abd2',(.13*cos(a-1),0,0))
  for s,k in [(-1,'L'),(1,'R')]:
   for j,p in enumerate(['F','B']):
    ph=a-.55*j;pose(rig,'wing'+k+p,(.16+.83*power*sin(ph),-s*.17*cos(ph),s*.055*cos(ph)));pose(rig,'wingtip'+k+p,(.26*power*sin(ph-1),-s*.08*cos(ph-1),0))
   pose(rig,'antenna'+k,(.11*cos(a+.4),.14*s*sin(a),0))
   for j in range(3):pose(rig,'leg'+k+str(j),(.12*cos(a+j),.14*s*sin(a+j*.6),0));pose(rig,'shin'+k+str(j),(.10*sin(a+j),0,0))
 def idle(i,t):flutter(t,.53)
 def travel(i,t):flutter(t*2,1.06)
 def attack(i,t):
  flutter(t*2,.80);h=sin(pi*clamp((t-.2)/.65));pose(rig,'root',(.32*h,0,0),(0,.12*h,0));pose(rig,'head',(-.15*h,0,0))
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'wing'+k+'F',(.96*h,-s*.16*h,s*.29*h));pose(rig,'wingtip'+k+'F',(.34*h,0,0))
 tracks(rig,idle,travel,attack);return rig
def build_scarab():
 bones={'root':((0,0,0),(0,0,.15),None),'body':((0,.11,.30),(0,-.15,.36),'root'),'head':((0,-.24,.30),(0,-.48,.29),'body')}
 coords=[((.20,-.24,.30),(.39,-.34,.38),(.50,-.49,.085),(.59,-.53,.018)),((.24,.03,.30),(.44,.036,.43),(.58,.045,.085),(.65,.012,.018)),((.21,.28,.29),(.39,.42,.39),(.51,.58,.073),(.57,.59,.014))]
 legs=insect_legs(bones,coords)
 for s,k in [(-1,'L'),(1,'R')]:
  bones['jaw'+k]=((s*.10,-.48,.27),(s*.17,-.69,.25),'head');bones['antenna'+k]=((s*.07,-.40,.37),(s*.19,-.56,.49),'head')
 rig=sk.make_rig('bone_scarab',bones)
 path('Continuous deep insect abdomen',[(0,-.28,.30),(0,-.12,.34),(0,.14,.36),(0,.40,.32),(0,.60,.25)],[.15,.275,.34,.27,.035],[.115,.21,.24,.21,.027],CHITIN(),'#36343e','body',steps=47,n=46,normal=(0,0,1),relief=.08)
 # A split carapace is molded as two thick, independently contoured shells
 # and layered with bony plates. It retains the seam and insect segmentation.
 for s,k in [(-1,'L'),(1,'R')]:
  ys=[-.265,-.18,.00,.20,.39,.54,.61];ww=[.06,.24,.322,.335,.265,.145,.025];tops=[.36,.49,.62,.64,.56,.39,.25];sides=[.31,.32,.32,.30,.27,.235,.23]
  vs=[];fs=[];cs=[];uv=[];rows=46;cols=32
  def shell(t,u):
   y=ys[0]+t*(ys[-1]-ys[0]);r=sample(ys,ww,y);z=sample(ys,tops,y);e=sample(ys,sides,y);a=u*pi*.50
   return Vector((s*(.013+r*sin(a)),y+.016*sin(a)*sin(t*11+s),e+(z-e)*cos(a)**.83+.007*sin(a*17+t*9)))
  for i in range(rows+1):
   t=i/rows
   for j in range(cols+1):
    u=j/cols;v=shell(t,u);vs.append(tuple(v));uv.append((u,t));cs.append(grade(mix('#d0bda0','#786a5d',.22+.35*u+.22*sin(t*7*pi)**2),.92+.12*cos(t*28+u*8)))
  for i in range(rows):
   for j in range(cols):
    a=i*(cols+1)+j;fs.append((a,a+1,a+cols+2,a+cols+1))
  ob=mesh('Divided bony elytron '+k,vs,fs,BONE(),'body',cs,uv,closed=False);thick_surface(ob,.022)
  # Rib-like raised lamellae follow actual arcs over each wing case,
  # showing mineral-dark gaps and asymmetric stress cracks.
  for i in range(1,7):
   t=.11+i*.115
   pts=[shell(t-.035*cos(u*pi),u)+Vector((0,0,.010)) for u in [0,.13,.34,.58,.79,.98]]
   path('Carapace raised bony growth band '+k+str(i),pts,[.012,.017,.019,.017,.013,.007],[.006,.009,.011,.008,.006,.004],BONE(),'#d0c0ab','body',steps=29,n=10,normal=(0,0,1),relief=.075)
  for i in range(3):
   t=.21+.24*i+.03*s;pts=[shell(t+.025*sin(u*8+i),u)+Vector((0,0,.014)) for u in [.24,.35,.44,.56]]
   path('Tiny dark age fissure '+k+str(i),pts,[.002,.004,.004,.001],[.002,.003,.003,.001],VOID(),'#685448','body',steps=14,n=6)
  for j in range(4):
   y=-.13+j*.15
   path('Lateral exposed abdomen segment '+k+str(j),[(s*.25,y,.21),(s*.318,y+.03,.27),(s*.29,y+.065,.33)],[.024,.035,.014],[.021,.028,.013],CHITIN(),'#73626b','body',steps=17,n=13,relief=.14)
 path('Broad beetle pronotum and collar',[(0,-.42,.31),(0,-.34,.38),(0,-.20,.40),(0,-.13,.38)],[.14,.238,.27,.198],[.10,.158,.19,.13],BONE(),'#c0b198','body',steps=39,n=40,normal=(0,0,1),relief=.12)
 path('Skull-like head of beetle',[(0,-.23,.34),(0,-.39,.33),(0,-.51,.28),(0,-.57,.26)],[.16,.158,.116,.065],[.11,.105,.084,.04],CHITIN(),'#524957','head',steps=33,n=35,normal=(0,0,1),relief=.14)
 for s,k in [(-1,'L'),(1,'R')]:
  leaf('Asymmetric armored skull cheek '+k,(s*.044,-.38,.460),(s*.145,-.506,.347),.061,BONE(),'#c4b69f','head',bend=(s*.025,-.032,.027),normal=(s*.45,-.4,1),step=22,n=14,thickness=.023)
  path('Carved bronze head crest '+k,[(s*.026,-.470,.375),(s*.071,-.516,.354),(s*.075,-.562,.280),(s*.032,-.575,.260)],[.016,.019,.015,.005],[.012,.013,.009,.003],BONE(),'#ac957a','head',steps=20,n=12,relief=.12)
  leaf('Ridged dorsal brow '+k,(s*.049,-.406,.448),(s*.152,-.510,.381),.038,BONE(),'#e0c9a5','head',bend=(s*.025,-.017,.016),normal=(s*.40,-.65,.7),step=21,n=12,thickness=.014)
  q=ellipsoid('Amber compound eye recess '+k,(s*.131,-.486,.334),(.052,.037,.048),VOID(),'#231f2b','head',n=24,m=17);q['detail_face']=True
  q=ellipsoid('Warm amber glimmer '+k,(s*.138,-.514,.341),(.027,.019,.029),GLOW(),'#d3a66b','head',n=22,m=15);q['detail_face']=True
  path('Huge bony curved mandible '+k,[(s*.11,-.46,.27),(s*.205,-.57,.258),(s*.223,-.69,.234),(s*.162,-.78,.227),(s*.051,-.799,.25)],[.045,.065,.053,.033,.002],[.037,.046,.035,.021,.002],BONE(),'#cfb99b','jaw'+k,steps=31,n=20,normal=(0,0,1),relief=.13)
  for j in range(3):
   a=(s*(.185+.023*sin(j)), -.59-j*.060,.25)
   path('Inward serrated mandible tooth '+k+str(j),[a,(a[0]-s*.038,a[1]-.013,a[2]+.015),(a[0]-s*.063,a[1]-.025,a[2]+.011)],[.020,.013,.002],[.015,.011,.001],BONE(),LIGHT_BONE,'jaw'+k,steps=13,n=9)
  path('Bent articulated antenna '+k,[(s*.07,-.397,.37),(s*.15,-.48,.444),(s*.17,-.54,.48),(s*.21,-.57,.49)],[.015,.014,.012,.003],[.013,.011,.01,.002],CHITIN(),'#9a8170','antenna'+k,steps=20,n=10)
 path('Pointed center forehead carina',[(0,-.345,.477),(.004,-.429,.472),(0,-.49,.391),(0,-.552,.287)],[.036,.033,.021,.005],[.015,.019,.014,.004],BONE(),'#d1b69a','head',steps=28,n=14,normal=(0,-1,.4),relief=.07)
 # A single small inset jewel is attached to the foreplate, not a glowing orb
 # in place of anatomy. It suggests the creature was entombed with ornaments.
 q=ellipsoid('Tarnished embedded funerary cabochon',(0,-.459,.421),(.022,.014,.027),BRONZE(),'#7b5545','head',n=22,m=15);q['detail_face']=True
 sculpt_legs(legs,True)
 def idle(i,t):
  a=2*pi*t;pose(rig,'body',(.025*sin(a),0,.025*cos(a)),(0,0,.007*cos(a)));pose(rig,'head',(.03*cos(a),.04*sin(a),0))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'jaw'+k,(0,0,s*.12*sin(a)));pose(rig,'antenna'+k,(.13*sin(a-.5),s*.07*cos(a),0))
 def travel(i,t):
  idle(i,t);a=2*pi*t;pose(rig,'body',(.035*sin(a*2),0,.045*sin(a)),(0,0,.024*abs(sin(a))))
  for s,k in [(-1,'L'),(1,'R')]:
   for j in range(3):
    u=sin(a+(pi if (j%2==0)==(s>0) else 0));q=k+str(j);pose(rig,'leg'+q,(.24*u,0,s*.24*u));pose(rig,'shin'+q,(-.48*max(0,u),0,s*.1*cos(a)));pose(rig,'claw'+q,(.19*max(0,u),0,0))
 def attack(i,t):
  idle(i,t);wind=sin(pi*clamp(t/.48));hit=sin(pi*clamp((t-.28)/.65));pose(rig,'body',(-.17*wind+.26*hit,0,0),(0,-.025*hit,.03*wind));pose(rig,'head',(.12*hit-.11*wind,0,0))
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'jaw'+k,(0,0,s*(.72*wind-.45*hit)));pose(rig,'leg'+k+'0',(.31*wind-.26*hit,0,s*.12*wind));pose(rig,'antenna'+k,(.25*hit,.15*s*wind,0))
 tracks(rig,idle,travel,attack);return rig
