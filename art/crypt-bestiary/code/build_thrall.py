"""A weathered, articulate human skeleton with hand-shaped axial anatomy."""
from crypt_creature_kit import *
def build_thrall():
 bones={'body':((0,.04,.91),(0,.045,1.09),None),
 'pelvis':((0,.035,.89),(0,.035,.99),'body'),
 'chest':((0,.045,1.07),(0,.05,1.42),'body'),
 'neck':((0,.04,1.40),(0,-.005,1.55),'chest'),
 'head':((0,-.005,1.55),(0,-.035,1.78),'neck'),
 'jaw':((0,-.015,1.56),(0,-.165,1.45),'head'),
 'loincloth':((0,-.125,.96),(.03,-.18,.67),'pelvis'),
 'loinclothTip':((.03,-.18,.67),(-.025,-.11,.50),'loincloth'),
 'backcloth':((-.12,.17,1.18),(-.21,.22,.83),'chest'),
 'backclothTip':((-.21,.22,.83),(-.30,.24,.58),'backcloth')}
 hands={};legs={};arms={}
 for s,k in [(-1,'L'),(1,'R')]:
  a=(s*.205,.025,1.39);e=(s*.294,-.028,1.145);w=(s*.365,-.17,1.005)
  bones['arm'+k]=(a,e,'chest');bones['fore'+k]=(e,w,'arm'+k);arms[k]=(a,e,w)
  hands[k]=(w,*hand_bones(bones,k,w,s,.091))
  h=(s*.112,.038,.91);knee=(s*.152,-.065,.52);ankle=(s*.18,.047,.10);toes=(s*.182,-.134,.044)
  bones['thigh'+k]=(h,knee,'pelvis');bones['shin'+k]=(knee,ankle,'thigh'+k);bones['foot'+k]=(ankle,toes,'shin'+k);bones['toes'+k]=(toes,(s*.18,-.224,.035),'foot'+k);legs[k]=(h,knee,ankle,toes)
 rig=sk.make_rig('bone_thrall',bones)
 # Lumbar and thoracic column is assembled from vertebral bodies, bony
 # lateral processes and actual intervertebral gaps.
 for i in range(15):
  z=.94+i*.036;x=.009*sin(i*.42);y=.048+.026*sin(i*.29);group='body' if i<5 else 'chest' if i<13 else 'neck'
  width=.046-.0019*i
  ellipsoid('Vertebral centrum '+str(i),(x,y,z),(width,.032,.019),BONE(),IVORY,group,n=20,m=10)
  path('Posterior spinous process '+str(i),[(x,y+.022,z),(x+.008,y+.054,z+.008),(x,y+.082,z-.01)],[width*.52,.021,.006],[.016,.012,.003],BONE(),DARK_BONE,group,steps=10,n=9,normal=(0,0,1))
  for s in [-1,1]:
   path('Transverse vertebral process',[(x+s*width*.53,y,z),(x+s*width*1.13,y+.006,z+.006),(x+s*width*1.37,y+.025,z-.006)],[.020,.013,.003],[.013,.008,.002],BONE(),IVORY,group,steps=8,n=9)
 # True rib hoops terminate at the sternum or floating rib tips. A painted
 # hollow chest would be fundamentally different from this open geometry.
 widths=[.099,.136,.171,.189,.197,.190,.176,.157,.132,.103]
 for n,w in enumerate(widths):
  z=1.405-n*.035;drop=.032+.007*n;front=-.115-.027*sin(n*pi/10);back=.073
  for s in [-1,1]:
   pts=[(s*.030,back,z),(s*w*.70,back+.017,z+.007),(s*w,.005,z-drop*.22),(s*w*.94,-.086,z-drop*.72),(s*w*.59,front,z-drop),(s*(.022 if n<7 else w*.34),front-.011,z-drop+.018)]
   r=.016-.00045*n
   path('Individually curved rib '+str(n)+str(s),pts,[r*.91,r,r*.93,r*.79,r*.68,r*.41],[r*.92,r*.88,r*.94,r*.86,r*.76,r*.43],BONE(),IVORY,'chest',steps=34,n=13,relief=.10)
 path('Sternum manubrium body and xiphoid',[(0,-.130,1.388),(0,-.147,1.35),(0,-.156,1.278),(0,-.147,1.205),(0,-.129,1.15)],[.043,.038,.026,.021,.004],[.022,.021,.017,.013,.004],BONE(),LIGHT_BONE,'chest',steps=32,n=20,relief=.09)
 for s,k in [(-1,'L'),(1,'R')]:
  # Each scapula is a broad tapering triangular bone with raised spine and
  # shaped acromion, not a spherical shoulder.
  leaf('Triangular shoulder blade '+k,(s*.164,.064,1.398),(s*.066,.104,1.235),.067,BONE(),IVORY,'chest',bend=(s*.025,.047,.0),normal=(0,1,.22),step=27,n=17,thickness=.014)
  path('Scapular spine and hooked acromion '+k,[(s*.065,.099,1.333),(s*.136,.105,1.366),(s*.226,.05,1.406),(s*.220,.004,1.384)],[.018,.023,.027,.015],[.012,.014,.018,.012],BONE(),LIGHT_BONE,'chest',steps=23,n=12)
  path('Clavicle S curve '+k,[(s*.019,-.128,1.395),(s*.072,-.127,1.413),(s*.144,-.070,1.427),(s*.206,-.011,1.395)],[.021,.018,.020,.017],[.018,.016,.015,.014],BONE(),IVORY,'chest',steps=22,n=12)
  a,e,w=arms[k];bone_segment('Humerus with deltoid ridge '+k,a,e,.034,'arm'+k,bow=s*.012)
  knuckle('Humeral elbow condyles '+k,e,.035,'arm'+k)
  av,ev,wv=map(Vector,(a,e,w))
  bone_segment('Separate radius '+k,ev+Vector((s*.020,-.005,0)),wv+Vector((s*.018,-.013,0)),.014,'fore'+k,bow=s*.012)
  bone_segment('Separate ulna '+k,ev+Vector((-s*.018,.014,.006)),wv+Vector((-s*.014,.004,-.004)),.017,'fore'+k,bow=-s*.009)
  build_hand(k,*hands[k],.091)
  h,knee,an,to=legs[k]
  # Open iliac crest, pubic arch and ischium frame the obturator foramen.
  leaf('Flared iliac wing '+k,(s*.030,.065,1.005),(s*.120,.051,.875),.084,BONE(),IVORY,'pelvis',bend=(s*.045,-.016,.02),normal=(s*.25,-.93,.1),step=29,n=18,thickness=.020)
  path('Pelvic bony ring with true opening '+k,[(s*.075,.021,.966),(s*.145,.008,.900),(s*.101,-.020,.846),(s*.032,-.118,.853),(s*.015,-.135,.908),(s*.052,-.064,.930),(s*.075,.021,.966)],[.027,.032,.020,.020,.020,.025,.027],[.021,.024,.020,.016,.017,.018,.021],BONE(),IVORY,'pelvis',steps=32,n=14)
  knuckle('Femur spherical head '+k,h,.047,'thigh'+k)
  bone_segment('Curved femur shaft '+k,h,knee,.043,'thigh'+k,bow=s*.023)
  knuckle('Paired distal femoral condyles '+k,(knee[0]+s*.015,knee[1]+.006,knee[2]+.006),.043,'thigh'+k)
  ellipsoid('Patella '+k,(knee[0],knee[1]-.034,knee[2]+.017),(.034,.023,.038),BONE(),LIGHT_BONE,'shin'+k,n=22,m=15)
  b,c=map(Vector,(knee,an))
  bone_segment('Heavy triangular tibia '+k,b,c,.033,'shin'+k,bow=s*.006)
  bone_segment('Independent fibula '+k,b+Vector((s*.033,.01,-.026)),c+Vector((s*.026,.010,0)),.0135,'shin'+k,bow=s*.012)
  knuckle('Talus ankle '+k,an,.036,'foot'+k)
  ellipsoid('Calcaneus heel '+k,(an[0],an[1]+.036,.048),(.043,.055,.043),BONE(),IVORY,'foot'+k,n=24,m=15)
  for i in range(5):
   x=to[0]+s*(i-2)*.026;y=to[1]+.015*abs(i-1);l=[.079,.071,.064,.054,.043][i]
   a=(x,an[1]-.025,.060);b=(x,y,.042);c=(x+s*.005,y-l,.035)
   bone_segment('Metatarsal '+k+str(i),a,b,.014,'foot'+k,steps=12,N=10)
   bone_segment('Independent toe '+k+str(i),b,c,.011,'toes'+k,shape='finger',steps=12,N=9)
 anatomical_skull((0,-.030,1.603),.360,tilt=-.07)
 for s in [-1,1]:spirit_eye(s*.054,-.139,1.620,.023,.021,'head','#c2c8b0')
 # Broken burial cloth is loosely tied around the hips and left shoulder.
 path('Funeral belt',[(.0,-.173,.962),(-.127,-.095,.961),(-.18,.025,.949),(0,.152,.956),(.153,.052,.973),(.117,-.105,.965),(0,-.173,.962)],[.027]*7,[.015]*7,CLOTH(),'#514052','pelvis',steps=42,n=14,normal=(0,0,1),relief=.22)
 drape('Long front burial apron',[(-.01,-.155,.953,.152,.034,.03),(.018,-.172,.81,.13,.036,.16),(.005,-.15,.65,.104,.040,.11),(-.05,-.095,.51,.071,.022,.25)],['pelvis','loincloth','loinclothTip'],'#4d3b55',4,20,35)
 drape('Split hip shroud',[(.13,.071,.95,.073,.021,.85),(.18,.103,.81,.079,.026,.92),(.19,.125,.64,.048,.016,1.02)],['pelvis','loincloth','loinclothTip'],'#635267',9,15,24)
 drape('Over-the-shoulder funeral mantle',[(-.12,-.085,1.40,.102,.024,0),(-.20,.035,1.33,.116,.032,.85),(-.19,.14,1.16,.105,.032,1.3),(-.21,.20,.96,.089,.026,1.45),(-.31,.23,.68,.057,.023,1.54)],['chest','chest','backcloth','backclothTip'],'#62546e',7,19,38)
 ring_trim('Tarnished shoulder brooch',(-.151,-.109,1.365),.037,'chest',thick=.009)
 ring_trim('Belt buckle',(0,-.198,.955),.034,'pelvis',thick=.010)
 def idle(i,t):
  a=t*2*pi;pose(rig,'body',(.022*sin(a),0,.022*sin(a)),(0,0,.009*cos(a)));pose(rig,'chest',(.035*cos(a),.04*sin(a),.045*cos(a)));pose(rig,'head',(.048*cos(a-.3),.10*sin(a),.05*sin(a)));pose(rig,'jaw',(.05*(1+sin(a)),0,0));pose(rig,'backcloth',(.06*sin(a),.1*cos(a),.08*sin(a)));pose(rig,'loinclothTip',(.12*sin(a-1),.06*cos(a-1),0))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.10*sin(a+s),.03*s,.06*s*cos(a)));pose(rig,'fore'+k,(.12*cos(a+s),0,.025*s))
 def travel(i,t):
  a=t*2*pi;pose(rig,'body',(.11,.045*cos(a),.035*sin(a)),(0,0,.023*abs(sin(a))));pose(rig,'chest',(.03,.04*sin(a),.09*sin(a)));pose(rig,'head',(-.06,.045*cos(a),-.07*sin(a)));pose(rig,'jaw',(.07,0,0))
  for s,k in [(-1,'L'),(1,'R')]:
   w=sin(a+(pi if s>0 else 0))
   pose(rig,'thigh'+k,(.64*w,0,.045*s*w));pose(rig,'shin'+k,(-.75*max(0,-w),0,0));pose(rig,'foot'+k,(.37*max(0,-w)-.14*max(0,w),0,0));pose(rig,'toes'+k,(.18*max(0,w),0,0))
   pose(rig,'arm'+k,(-.46*w,.08*s,.075*s));pose(rig,'fore'+k,(.28+.20*max(0,-w),0,0))
  pose(rig,'loincloth',(.15*sin(a+.5),.11*cos(a),.06*sin(a)));pose(rig,'loinclothTip',(.21*sin(a-.5),.12*cos(a-.5),.05*sin(a)));pose(rig,'backcloth',(.22,.14*cos(a),.13*sin(a)));pose(rig,'backclothTip',(.22+.18*sin(a-1),.12*cos(a),-.1*sin(a)))
 def attack(i,t):
  wind=sin(pi*clamp(t/.50));hit=sin(pi*clamp((t-.29)/.55));idle(i,t)
  pose(rig,'body',(-.11*wind+.25*hit,0,-.14*wind+.20*hit),(0,-.023*hit,.012*wind));pose(rig,'chest',(-.14*wind+.24*hit,0,.38*wind-.31*hit));pose(rig,'head',(.07,-.08*wind,0));pose(rig,'jaw',(.57*wind+.13*hit,0,0))
  pose(rig,'armR',(.48*wind-1.55*hit,.28*wind,.49*wind-.19*hit));pose(rig,'foreR',(.65*wind-.37*hit,0,0));pose(rig,'armL',(-.35*wind-.34*hit,0,-.2*wind));pose(rig,'foreL',(.42*wind,0,0))
  for q in range(4):
   pose(rig,'digitR'+str(q),(.58*hit,0,0));pose(rig,'digitR'+str(q)+'tip',(.54*hit,0,0))
  pose(rig,'loinclothTip',(.28*hit,.19*wind,0));pose(rig,'backcloth',(.12*hit,.26*wind,.25*hit));pose(rig,'backclothTip',(.25*hit,.21*wind,.25*hit))
 tracks(rig,idle,travel,attack)
 return rig
