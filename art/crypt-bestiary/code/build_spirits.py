"""Two distinct funerary spirits: articulated hands, open masks, weighted cloth."""
from crypt_creature_kit import *
def build_spirit(small=False):
 key='shroudling' if small else 'shade'
 h=1.08 if small else 1.66
 S=.80 if small else 1.0
 z=lambda q:q*h
 # The shroudling is broad, cheerful and compact; the shade is an emaciated
 # silhouette that trails into tattered suspended strips of funeral cloth.
 headz=z(.77);width=.275 if small else .184
 shoulders=.215 if small else .235
 bones={'body':((0,0,z(.26)),(0,0,z(.48)),None),
 'chest':((0,.035,z(.45)),(0,.025,z(.66)),'body'),
 'head':((0,.02,z(.64)),(0,0,z(.95)),'chest'),
 'tail1':((0,.03,z(.43)),(-.034,.08,z(.27)),'body'),
 'tail2':((-.034,.08,z(.27)),(.10,.14,z(.12)),'tail1'),
 'tail3':((.10,.14,z(.12)),(.19,.29,z(.035)),'tail2')}
 hands={}
 for s,k in [(-1,'L'),(1,'R')]:
  a=(s*shoulders,.018,z(.63));el=(s*(.40 if small else .44),-.016,z(.48));w=(s*(.43 if small else .53),-.20,z(.37 if small else .45))
  bones['arm'+k]=(a,el,'chest');bones['fore'+k]=(el,w,'arm'+k)
  bones['sleeve'+k]=(el,(s*.47,.08,z(.25)),'arm'+k)
  bones['sleeve'+k+'tip']=((s*.47,.08,z(.25)),(s*.39,.19,z(.09)),'sleeve'+k)
  hands[k]=(w,*hand_bones(bones,k,w,s,.062 if small else .102))
 rig=sk.make_rig(key,bones)
 base='#48465c' if small else '#292a43';edge='#7d7188' if small else '#565167'
 loft('Soft dark inner cloth core',[(z(.19),0,.08,.02,.02),(z(.30),0,.04,.11,.10),(z(.45),0,.03,.19,.13),(z(.62),0,.03,shoulders,.17),(z(.72),0,.03,.12,.10)],CLOTH(),base,lambda v,t:mixbone('body','chest',t),n=40,m=37,relief=.12)
 # Layered cowl is open in the front; its asymmetric crown turns backward.
 hood('Draped shoulder cowl',[(z(.41),0,.055,shoulders*.88,.17,.32,.017),(z(.50),0,.035,shoulders*1.31,.19,.37,.023),(z(.63),0,.005,shoulders*1.12,.18,.62,.016),(z(.73),0,.02,width*.81,.19,.61,.01)],'chest',edge,2,26,44)
 hood('Open funeral hood',[(z(.60),0,.025,width*.88,.20,.65,.015),(z(.70),0,.020,width*1.15,.23,.80,.018),(z(.82),.009,.025,width*1.18,.24,.91,.016),(z(.93),.035,.045,width*.99,.22,.60,.016),(z(1.01),.024,.105,width*.45,.15,.31,.010),(z(1.04),.01,.20,.018,.047,.05,.003)],'head',base,3,43,58)
 ellipsoid('Interior void behind actual mask',(0,.012,headz),(width*.94,.169,z(.21)),VOID(),'#141421','head',n=36,m=28)
 if small:
  profile=[(-.17,.035,.062),(-.135,.142,.125),(-.051,.218,.162),(.04,.231,.18),(.13,.191,.145),(.19,.104,.093),(.198,.017,.028)]
  ex,ez=.103,.025;ew,eh=.066,.065;cy=-.063
 else:
  profile=[(-.25,.015,.042),(-.195,.063,.094),(-.075,.125,.138),(.045,.177,.177),(.143,.172,.161),(.192,.106,.112),(.207,.019,.044)]
  ex,ez=.083,.058;ew,eh=.047,.030;cy=-.075
 mask('Individually carved ivory death mask',(0,cy,headz),profile,(ex,ez),(ew,eh),pigment='#d6c5ad' if small else '#c2b5a1',beak=.013 if small else .047)
 for s in [-1,1]:
  spirit_eye(s*ex,cy-(.146 if small else .142),headz+ez,ew,eh,'head','#ffe5a0' if small else '#8de8dc',small)
  # Separate raised brow motif and inscribed cheek.
  path('Carved funerary cheek accent',[(s*(ex+.046),cy-.090,headz+ez-.047),(s*(ex*.97),cy-.119,headz+ez-.104),(s*(ex*.55),cy-.094,headz+ez-.15)], [.009,.008,.003],[.004,.004,.002],BRONZE(),'#80624e','head',steps=13,n=7,relief=.04)
 if not small:
  # Sloped sides of the bridge, thin forehead crescent, and long cheek marks
  # sit on the actual carved convex shell rather than behind it.
  for s in [-1,1]:
   path('Mask inlaid bronze brow ridge',[(s*.018,-.235,headz+.123),(s*.070,-.246,headz+.104),(s*.122,-.213,headz+.091)],[.006,.007,.003],[.003,.003,.002],BRONZE(),'#b09874','head',steps=16,n=8,relief=.02)
   path('Mask painted dark cheek fissure',[(s*.118,-.208,headz-.018),(s*.091,-.229,headz-.082),(s*.052,-.205,headz-.155)],[.005,.005,.002],[.0025,.003,.0015],VOID(),'#65564e','head',steps=17,n=7)
 # Front and rear cloth panels: different contour and length, not mirrored cones.
 for i,(x0,x1,x2,x3,front,w,c) in enumerate([
  (-.13,-.19,-.12,.13,-.11,.13,base),(.11,.19,.12,.21,-.14,.12,edge),
  (-.045,-.02,.08,.29,.13,.18,base),(.16,.24,.17,.35,.10,.085,'#39324b'),
  (-.16,-.24,-.30,-.17,.07,.080,'#60556b')]):
  endz=z(.045 if i%3!=1 else .13)
  drape('Free hanging torn shroud panel '+str(i),[(x0,front,z(.52),w*.70,.027,.05),(x1,front+.03,z(.34),w,.042,.19),(x2,front+.10,z(.19),w*.79,.033,.40),(x3,front+.23,endz,w*.33,.021,.83)],['chest','body','tail1','tail2','tail3'],c,i+3,widthSteps=18,lengthSteps=34)
 for s,k in [(-1,'L'),(1,'R')]:
  a,el,w=[bones[q+k][0] for q in ['arm','fore','hand']]
  path('Upper arm beneath sleeve '+k,[a,el],[.060*S,.037*S],[.055*S,.034*S],CLOTH(),edge,'arm'+k,steps=15,n=18,relief=.20)
  path('Twisted cloth underarm '+k,[el,Vector(el).lerp(Vector(w),.43),w],[.089*S,.100*S,.046*S],[.062*S,.069*S,.040*S],CLOTH(),base,'fore'+k,steps=26,n=25,relief=.24)
  drape('Long split sleeve tail '+k,[(w[0],w[1]+.05,w[2],.074*S,.022,.32),(s*.48,.015,z(.30),.115*S,.052,.27),(s*.49,.135,z(.19),.085*S,.038,.82),(s*.34,.285,z(.075),.039*S,.015,1.0)],['fore'+k,'sleeve'+k,'sleeve'+k+'tip'],edge,seed=8+(s>0),widthSteps=16,lengthSteps=28)
  build_hand(k,*hands[k],.062 if small else .102)
  ring_trim('Hammered bronze sleeve cuff '+k,(w[0],w[1],w[2]),.046*S,'fore'+k,axis=(s*.35,-.55,-.65),thick=.009)
 ring_trim('Funerary neck clasp',(0,-.181,z(.57)),.042 if small else .053,'chest',base='#b49a74',thick=.009)
 leaf('Suspended antique brass pendant',(0,-.184,z(.565)),(.024,-.19,z(.46)),.026,BRONZE(),'#b59063','chest',bend=(.015,-.005,0),thickness=.009,step=14,n=12)
 def movement(rig,t,rate=1,power=1):
  a=2*pi*t
  pose(rig,'body',(0,.06*sin(a),.07*sin(a*.5)*sin(a*.5)),(0,.035*S*cos(a)*power,0))
  pose(rig,'chest',(.06*sin(a),.09*sin(a),-.045*sin(a)))
  pose(rig,'head',(.06*cos(a),.075*sin(a+.65),.047*cos(a)))
  for i,k in enumerate(['tail1','tail2','tail3']):
   p=a-i*.8;pose(rig,k,(.12*power*sin(p),.15*power*cos(p+.3),.13*power*cos(p)))
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'arm'+k,(.10*sin(a+s*.8)*power,.13*s*cos(a),.13*s*sin(a)))
   pose(rig,'fore'+k,(.14*sin(a+s*.65)*power,.13*cos(a),.12*s*cos(a)))
   pose(rig,'sleeve'+k,(.16*sin(a-.6),.2*s*cos(a),.16*s*sin(a)))
   pose(rig,'sleeve'+k+'tip',(.25*sin(a-1.5),.10*s*cos(a-1),.2*s*cos(a-1)))
   for i in range(4):
    pose(rig,'digit'+k+str(i),(.18+.13*sin(a+i*.45),0,0));pose(rig,'digit'+k+str(i)+'tip',(.17+.12*cos(a+i*.35),0,0))
 def idle(i,t):movement(rig,t,.75,.55)
 def travel(i,t):movement(rig,t,1,1.36);pose(rig,'body',(.135,0,.08*sin(2*pi*t)),(0,.060*cos(t*2*pi),0))
 def attack(i,t):
  movement(rig,t,1,.80)
  strike=sin(pi*clamp((t-.14)/.72))**2;wind=sin(pi*clamp(t/.37))
  pose(rig,'body',(.37*strike-.16*wind,0,0),(0,.07*strike,-.02*strike))
  pose(rig,'head',(-.18*strike,0,0))
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'arm'+k,(-.95*strike+.26*wind,s*.26*wind,s*.36*strike));pose(rig,'fore'+k,(.45*wind-.43*strike,0,s*.24*strike))
   for j in range(4):pose(rig,'digit'+k+str(j),(.78*strike,0,0));pose(rig,'digit'+k+str(j)+'tip',(.55*strike,0,0))
 tracks(rig,idle,travel,attack)
 return rig
def build_shade():return build_spirit(False)
def build_shroudling():return build_spirit(True)
