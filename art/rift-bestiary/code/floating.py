"""Three individually shaped original floating Rift inhabitants: a
star-bud familiar, a bell-bodied astral jelly and a fractured compass spirit."""
from rift_kit import *
def riftling():
 bones={'root':((0,0,0),(0,0,.18),None),'body':((0,0,.36),(0,0,.76),'root'),'head':((0,0,.67),(0,0,1.01),'body'),'armL':((-.22,0,.59),(-.38,-.06,.38),'body'),'armR':((.22,0,.59),(.38,-.06,.38),'body'),'footL':((-.11,0,.37),(-.19,-.025,.22),'body'),'footR':((.11,0,.37),(.19,-.025,.22),'body')}
 crest=[
 ((-.12,.13,.88),(-.34,.09,1.16),.095,.065,VIO),
 ((.01,.12,.94),(.07,.06,1.32),.116,.077,TEAL),
 ((.15,.13,.86),(.40,.055,1.10),.087,.074,BLUE),
 ((-.21,.12,.73),(-.44,.12,.75),.108,.060,BLUE),
 ((.20,.13,.72),(.41,.16,.68),.095,.052,VIO)]
 for i,(a,b,*_) in enumerate(crest):bones['crest'+str(i)]=(a,b,'head')
 rig=sk.make_rig('riftling',bones)
 def sc(x,y,z,a,t):
  # Soft asymmetric forehead, tapering waist, raised cheeks in one
  # continuous body; the front is not assembled from round primitives.
  f=max(0,-sin(a));x*=1+.035*sin(t*6+a)
  y-=.024*f*gauss(t,.64,.17)*(.5+.5*abs(cos(a)))
  return (x,y,z+.008*sin(a*2)*sin(pi*t))
 skin=loft('continuous midnight star-bud body',[(.25,0,.01,.025,.025),(.32,0,0,.12,.10),(.46,0,.015,.235,.18),(.61,0,.005,.30,.245),(.77,0,.015,.315,.254),(.91,0,.04,.25,.205),(1.01,.01,.068,.13,.11),(1.04,.018,.08,.016,.022)],
  SKIN(),NIGHT,lambda p,t:mixbone('body','head',smooth((p[2]-.52)/.29)),n=52,m=62,sculpt=sc,relief=.017,paint=lambda p,a,t,g:shaded(p,a,t,g,'#202843','#5e7294'))
 face=[(-.224,-.160,.807),(-.181,-.206,.887),(-.10,-.239,.914),(0,-.248,.879),(.102,-.241,.914),(.185,-.206,.874),(.231,-.157,.799),(.208,-.191,.672),(.13,-.233,.586),(0,-.252,.566),(-.133,-.234,.598),(-.218,-.188,.677)]
 mask=fitted_mask('seated original moonstone star-bud mask',skin,face,'head',base='#8a7289',edge='#c9b4b1',depth=.020,mat=PORCELAIN())
 for s,k in [(-1,'L'),(1,'R')]:
  eye('bright star-bud '+k,(s*.108,-.265,.756),.068,.046,'head',s*.12,'#e4b58b',skin=mask,iris_width=.68)
  face_curve('quiet curved eyebrow '+k,mask,[(s*.049,-.265,.833),(s*.114,-.251,.850),(s*.172,-.231,.832)],.006,'head','#39475e',INK())
  a=(s*.215,.005,.57);b=(s*.31,-.035,.43);c=(s*.37,-.075,.39)
  path('bent small floating forearm '+k,[a,(s*.285,.015,.51),b,c],[.075,.064,.049,.022],[.060,.049,.043,.019],SKIN(),SLATE,'arm'+k,steps=28,n=17,relief=.035)
  for j in range(2):
   path('tiny articulated finger '+k+str(j),[(s*(.34+j*.02),-.074,.41),(s*(.38+j*.015),-.11,.38),(s*(.393+j*.014),-.095,.35)],[.020,.017,.002],[.017,.013,.002],SKIN(),'#7083a6','arm'+k,steps=14,n=10)
  path('compact floating foot '+k,[(s*.105,.01,.33),(s*.14,-.012,.26),(s*.20,-.055,.22),(s*.225,-.078,.235)],[.055,.063,.057,.012],[.043,.046,.039,.008],SKIN(),SLATE,'foot'+k,steps=22,n=18)
  shard('small mineral foot tip '+k,(s*.178,-.035,.252),(s*.245,-.111,.214),.025,.021,'foot'+k,TEAL,seed=4+(s>0))
 for s,k in [(-1,'L'),(1,'R')]:
  face_curve('tiny star-fault cheek '+k,mask,[(s*.162,-.24,.706),(s*.147,-.26,.689),(s*.172,-.24,.67)],.0045,'head','#835c87',PORCELAIN(),raise_by=.004)
 mouth=[(-.065,-.261,.643),(-.038,-.279,.626),(0,-.282,.621),(.039,-.278,.628),(.064,-.260,.644)]
 face_curve('small curved dark mouth',mask,mouth,.008,'head','#17263b',INK())
 for i,(a,b,w,d,h) in enumerate(crest):
  shard('individually cut crown petal '+str(i),a,b,w,d,'crest'+str(i),h,seed=i,bend=(-.012*(i-2),.012,0))
  root=Vector(a);tip=Vector(b);q=root.lerp(tip,.55)
  filament('vein in crown gable '+str(i),[tuple(root+Vector((0,-.035,0))),tuple(q+Vector((.009,-.045,.004))),tuple(tip.lerp(root,.15)+Vector((0,-.012,0)))],.010,'crest'+str(i),TEAL if i==1 else BLUE,LUMEN() if i==1 else CHITIN())
 # Three asymmetrically set collar crystals, not an extra replicated ring.
 for i,(a,b,w) in enumerate([((-.18,.11,.50),(-.26,.16,.36),.042),((.05,.13,.43),(.11,.17,.28),.043),((.20,.10,.51),(.29,.12,.44),.037)]):
  shard('collar stone '+str(i),a,b,w,w*.65,'body',BLUE,seed=i+6)
 def idle(i,t):
  a=2*pi*t;pose(rig,'body',(.027*sin(a),0,.055*sin(a)),location=(0,0,.035*sin(a)));pose(rig,'head',(.035*sin(a-.3),-.052*cos(a),.045*cos(a)))
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'arm'+k,(.12*sin(a+s*.5),0,s*.08*cos(a)));pose(rig,'foot'+k,(.10*cos(a+s*.7),0,0))
  for j in range(5):pose(rig,'crest'+str(j),(.038*sin(a+j*.6),.04*cos(a+j),.025*sin(a-j*.7)))
 def travel(i,t):
  a=2*pi*t;pose(rig,'body',(.095+.06*sin(a),0,.035*sin(a)),location=(0,0,.045*cos(a)));pose(rig,'head',(-.052,0,.05*cos(a)))
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'arm'+k,(.24*s*sin(a),0,s*.13*cos(a)));pose(rig,'foot'+k,(.18*s*cos(a),0,0))
  for j in range(5):pose(rig,'crest'+str(j),(.12*sin(a+j*.9),0,.06*cos(a+j)))
 def attack(i,t):
  w=sin(pi*t);hit=sin(pi*clamp((t-.25)/.7));pose(rig,'body',(-.18*w+.31*hit,0,0),location=(0,-.05*hit,.06*w));pose(rig,'head',(.12*w-.18*hit,0,0))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(-.5*w+.63*hit,0,s*.35*w));pose(rig,'foot'+k,(.21*w,0,0))
  for j in range(5):pose(rig,'crest'+str(j),(.22*w-.32*hit,0,.09*w*(j-2)))
 tracks(rig,idle,travel,attack);return rig
def jelly():
 bones={'root':((0,0,0),(0,0,.15),None),'body':((0,0,.44),(0,0,.90),'root'),'bell':((0,0,.75),(0,0,1.19),'body')}
 tent=[]
 for j in range(8):
  a=j*2*pi/8+.12;q=(.31*cos(a),.26*sin(a),.59);r=(.36*cos(a+.09),.31*sin(a+.09),.35);s=(.31*cos(a+.24),.32*sin(a+.24),.13+.045*sin(j*2))
  tent.append((q,r,s));bones['t'+str(j)+'a']=(q,r,'body');bones['t'+str(j)+'b']=(r,s,'t'+str(j)+'a')
 rig=sk.make_rig('astral_jelly',bones)
 # Bell is a continuous double-wall radial anatomy, with scalloped
 # translucent-looking mantle folds and a hollow lower rim.
 N=56;profile=[(.015,1.204),(.12,1.193),(.25,1.16),(.36,1.095),(.43,1.00),(.475,.89),(.49,.77),(.46,.68),(.415,.635),(.365,.66),(.36,.74),(.32,.82),(.22,.90),(.11,.93),(.016,.945)]
 V=[];F=[];C=[];UV=[];W=[]
 for i,(r,z) in enumerate(profile):
  for j in range(N):
   a=j*2*pi/N;lobes=.043*cos(a*8+.24)+.016*sin(a*3)
   q=1+lobes*gauss(z,.76,.35)
   vv=(r*cos(a)*q,.87*r*sin(a)*q,z+.047*cos(a*8+.4)*gauss(z,.66,.085))
   V.append(vv);UV.append((j/N,i/(len(profile)-1)));W.append(mixbone('body','bell',smooth((z-.72)/.37)))
   color=mix('#28374d','#7eafbf',gauss(z,1.04,.29)*(.72+.19*sin(a*3)))
   color=mix(color,VIO,.47*gauss(z,.84,.15)*(.5+.5*cos(a*4+.8)))
   color=mix(color,'#29405b',.27*gauss(z,.9,.25)*(0.5+0.5*cos(a*8+.4))**4)
   if i>7:color=mix('#364367',TEAL,.37*gauss(z,.71,.12))
   C.append(grade(color,.74+.26*(1-abs(cos(a*8)))+.16*cos(a+.6)))
 for i in range(len(profile)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;F.append((a,b,b+N,a+N))
 F.extend([tuple(reversed(range(N))),tuple((len(profile)-1)*N+j for j in range(N))])
 skin=mesh('continuous scalloped open-lip bell anatomy',V,F,MEMBRANE(),W,C,UV)
 # Flowing eight curved internal ridge lines define the living structure;
 # the rim is deliberately broken by shaded actual mantle bands.
 for j in range(8):
  a=j*2*pi/8+.4
  pts=[(.18*cos(a),.16*sin(a),1.167),(.35*cos(a+.025),.30*sin(a+.025),1.08),(.455*cos(a+.04),.40*sin(a+.04),.89),(.456*cos(a+.045),.397*sin(a+.045),.705)]
  filament('bell meridian ridge '+str(j),pts,.010,'bell',mix(BLUE,TEAL,.22),MEMBRANE())
  # Small actual luminous glands sit beneath the rim, not over the whole bell.
  p=(.348*cos(a),.302*sin(a),.643+.020*cos(a*8))
  ellipsoid('underbell luminous organ '+str(j),p,(.043,.032,.024),LUMEN(),TEAL,'body',n=14,m=10)
 for j,(q,r,s) in enumerate(tent):
  a=j*2*pi/8+.12;tail=(.34*cos(a+.39),.31*sin(a+.39),.095+.052*cos(j*1.5))
  funcs=lambda p,t,j=j:mixbone('t'+str(j)+'a','t'+str(j)+'b',smooth((t-.29)/.45))
  points=[q,(q[0]*1.13,q[1]*1.08,.49),r,s,tail]
  path('long shaped tentacle '+str(j),points,[.038,.035,.028,.017,.002],[.030,.027,.022,.013,.002],MEMBRANE(),VIO if j%2 else BLUE,funcs,steps=42,n=14,relief=.04,
   paint=lambda p,a,t,g:grade(mix('#343d63',VIO if j%2 else TEAL,.25+.52*gauss(t,.66,.33)),.71+.29*(1-g)))
  if j in (1,3,5,7):
   strip('delicate weighted bell veil '+str(j),[q,r,s,tail],[.054,.046,.028,.003],funcs,base='#444870',highlight=TEAL,twist=[.2,-.5,.7,1.4])
 # An alert, gentle face is seated into the front of the real mantle.
 face=[(-.20,-.34,.935),(-.12,-.38,1.003),(0,-.397,1.019),(.12,-.38,1.003),(.20,-.34,.935),(.194,-.37,.79),(.10,-.41,.746),(0,-.418,.733),(-.10,-.41,.746),(-.194,-.37,.79)]
 mask=skin # Jelly has no porcelain face plate: optics and expression follow living mantle.
 for s,k in [(-1,'L'),(1,'R')]:eye('astral jelly '+k,(s*.113,-.416,.897),.058,.043,'bell',s*.10,'#eac7a2',skin=mask,sclera_colors=('#a2c6c3','#648c9e'),iris_width=.66)
 face_curve('small jelly mouth',mask,[(-.034,-.433,.803),(0,-.442,.795),(.034,-.433,.803)],.006,'bell','#273453',INK())
 for s,k in [(-1,'L'),(1,'R')]:
  for j in range(3):
   x=s*(.165+.024*j);z=.835-.013*j
   face_curve('small bioluminescent mantle freckle '+k+str(j),skin,[(x-.007,-.43,z),(x+.007,-.43,z+.006)],.0045,'bell','#a2d8c8',LUMEN(),raise_by=.005)
 def idle(i,t):
  a=t*2*pi;pose(rig,'body',(.024*sin(a),0,.034*cos(a)),location=(0,0,.038*sin(a)));pose(rig,'bell',(.026*cos(a),0,0),scale=(1+.025*sin(a),1+.025*sin(a),1-.028*sin(a)))
  for j in range(8):
   pose(rig,'t'+str(j)+'a',(.12*sin(a+j*.7),0,.08*cos(a+j)));pose(rig,'t'+str(j)+'b',(.18*sin(a+j*.7+.5),0,.15*cos(a+j*.9)))
 def travel(i,t):
  a=t*2*pi;pose(rig,'body',(.085+.045*sin(a),0,.075*sin(a)),location=(0,0,.055*cos(a)));pose(rig,'bell',(.045*cos(a),0,0),scale=(1+.08*sin(a),1+.08*sin(a),1-.08*sin(a)))
  for j in range(8):
   pose(rig,'t'+str(j)+'a',(.18*sin(a+j*.6),0,.13*cos(a+j)));pose(rig,'t'+str(j)+'b',(.24*sin(a+j*.6+.55),0,.20*cos(a+j*.8)))
 def attack(i,t):
  w=sin(pi*t);hit=sin(pi*clamp((t-.28)/.65));pose(rig,'bell',(.17*w-.29*hit,0,0),scale=(1+.21*w-.12*hit,1+.21*w-.12*hit,1-.17*w+.12*hit));pose(rig,'body',(.13*w+.22*hit,0,0),location=(0,-.04*hit,.09*w))
  for j in range(8):
   pose(rig,'t'+str(j)+'a',(.44*w-.36*hit,0,.10*sin(j)*w));pose(rig,'t'+str(j)+'b',(-.46*w+.36*hit,0,.20*cos(j)*w))
 tracks(rig,idle,travel,attack);return rig
def wisp():
 bones={'root':((0,0,0),(0,0,.15),None),'body':((0,0,.40),(0,0,.92),'root'),'mask':((0,0,.68),(0,0,1.04),'body'),'ribbonA':((0,.015,.39),(.08,.02,.21),'body'),'ribbonB':((.08,.02,.21),(.17,.09,.10),'ribbonA'),
  'arcL':((-.19,.15,.68),(-.30,.15,.93),'body'),'arcR':((.19,.15,.68),(.30,.15,.93),'body'),'arcBack':((0,.26,.70),(0,.26,1.08),'body')}
 fragments=[((- .42,.11,.63),(-.46,.055,.87),VIO),((.41,.13,.74),(.49,.075,.94),TEAL),((-.25,.05,1.11),(-.31,.035,1.30),BLUE),((.26,.18,.44),(.36,.12,.27),VIO)]
 for j,(a,b,_) in enumerate(fragments):bones['shard'+str(j)]=(a,b,'body')
 rig=sk.make_rig('rift_wisp',bones)
 skin=loft('shaped wisplike obsidian lumen',[(.31,0,.03,.015,.016),(.39,0,.02,.11,.085),(.53,0,.025,.23,.176),(.72,0,.02,.28,.205),(.89,.01,.04,.247,.19),(1.02,.025,.055,.139,.11),(1.08,.04,.06,.02,.023)],
  SKIN(),NIGHT,'body',n=48,m=44,relief=.018,paint=lambda p,a,t,g:shaded(p,a,t,g,'#24263e','#4a6884'))
 face=[(-.204,-.15,.865),(-.13,-.192,.969),(0,-.21,.997),(.12,-.194,.978),(.203,-.15,.871),(.19,-.195,.705),(.11,-.22,.598),(0,-.233,.56),(-.11,-.22,.598),(-.19,-.195,.705)]
 mask=fitted_mask('seated fractured ivory compass mask',skin,face,'mask',base='#8a8589',edge='#b1bab5',depth=.027,mat=PORCELAIN())
 face_curve('asymmetric fractured moonstone forehead',mask,[(-.065,-.25,.974),(-.024,-.25,.932),(-.058,-.25,.899),(.003,-.25,.864)],.005,'mask','#5b526e',CHITIN(),raise_by=.005)
 for s,k in [(-1,'L'),(1,'R')]:
  eye('compass spirit '+k,(s*.095,-.239,.804),.063,.034,'mask',s*.23,'#ac87d2',skin=mask,predatory=True,sclera_colors=('#a1a5b4','#656b9d'))
  face_curve('mask etched cheek '+k,mask,[(s*.15,-.222,.729),(s*.108,-.250,.701),(s*.137,-.220,.658)],.005,'mask',VIO,CHITIN())
 face_curve('tiny spirit mouth',mask,[(-.045,-.248,.660),(0,-.258,.660),(.045,-.248,.660)],.006,'mask','#182c3e',INK())
 strip('curled trailing star-silk ribbon',[(0,.01,.43),(-.035,.01,.34),(.08,.02,.21),(.19,.08,.10),(.27,.17,.18)],[.13,.115,.072,.038,.003],lambda p,t:mixbone('ribbonA','ribbonB',smooth((t-.35)/.43)),base='#232c50',highlight=VIO,twist=[.1,-.4,.7,1.6,2.1])
 # The old orbit-ring idea becomes solid broken cast crescents. Their
 # centers and skew differ; all remain behind the little mask.
 crescent('left broken meridian',(-.01,.19,.75),.392,pi*.53,pi*1.45,'arcL',base=BLUE,twist=.27,thick=.040)
 crescent('right broken meridian',(.015,.20,.76),.40,-pi*.43,pi*.46,'arcR',base=VIO,twist=-.40,thick=.038)
 crescent('rear tilted celestial meridian',(0,.30,.70),.35,.04,pi*1.63,'arcBack',base=BLUE,twist=1.05,thick=.025)
 for j,(a,b,h) in enumerate(fragments):
  shard('suspended compass fracture '+str(j),a,b,.057,.040,'shard'+str(j),h,seed=j+2)
  if j<2:
   q=Vector(a).lerp(Vector(b),.65);filament('luminous mineral interior '+str(j),[Vector(a)+Vector((0,-.026,0)),q+Vector((.006,-.034,0)),Vector(b).lerp(Vector(a),.15)+Vector((0,-.008,0))],.009,'shard'+str(j),TEAL,LUMEN())
 # The star is an individual little cut crystal in a cast setting.
 shard('small crown compass point',(0,.02,1.02),(.016,-.012,1.23),.064,.048,'mask',TEAL,seed=6)
 def idle(i,t):
  a=t*2*pi;pose(rig,'body',(.03*sin(a),.04*cos(a),.046*sin(a)),location=(0,0,.035*sin(a)));pose(rig,'mask',(.028*sin(a),0,.045*cos(a)));pose(rig,'ribbonA',(.10*sin(a),0,.21*cos(a)));pose(rig,'ribbonB',(.14*sin(a-.6),0,.24*cos(a-.5)))
  for j,k in enumerate(('arcL','arcR','arcBack')):pose(rig,k,(.055*sin(a+j),.13*cos(a+j),.10*sin(a+j*.8)))
  for j in range(4):pose(rig,'shard'+str(j),(.08*sin(a+j),.12*cos(a+j),.14*sin(a+j*.8)),location=(.012*sin(a+j),0,.018*cos(a+j)))
 def travel(i,t):
  a=t*2*pi;pose(rig,'body',(.10+.045*sin(a),0,.07*sin(a)),location=(0,0,.05*cos(a)));pose(rig,'mask',(-.05,0,.04*cos(a)));pose(rig,'ribbonA',(.23*sin(a),0,.30*cos(a)));pose(rig,'ribbonB',(.30*sin(a-.7),0,.40*cos(a-.7)))
  for j,k in enumerate(('arcL','arcR','arcBack')):pose(rig,k,(.09*sin(a+j),.24*cos(a+j),.13*sin(a+j*.8)))
  for j in range(4):pose(rig,'shard'+str(j),(.15*sin(a+j),.20*cos(a+j),.22*sin(a+j*.8)),location=(.021*sin(a+j),0,.029*cos(a+j)))
 def attack(i,t):
  w=sin(pi*t);hit=sin(pi*clamp((t-.30)/.65));pose(rig,'body',(-.14*w+.25*hit,0,.12*w),location=(0,-.04*hit,.06*w));pose(rig,'mask',(.15*w-.16*hit,0,0));pose(rig,'ribbonA',(.23*w,0,.41*w));pose(rig,'ribbonB',(-.20*hit,0,.42*w))
  for j,k in enumerate(('arcL','arcR','arcBack')):pose(rig,k,(.2*w,(-1)**j*.50*w,.20*hit),location=(.018*(-1)**j*w,0,.032*w))
  for j in range(4):pose(rig,'shard'+str(j),(.21*w,.40*w,.22*hit),location=(.07*(-1)**j*w,0,.055*w))
 tracks(rig,idle,travel,attack);return rig
